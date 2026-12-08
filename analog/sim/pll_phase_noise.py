#!/usr/bin/env python3
"""Closed-loop phase-noise budget of the PLL and the datasheet phase-noise figure.

Operating point: f_vco = 800 MHz in band 1 (typical corner) from a 25 MHz reference, with
the phase/frequency detector (PFD) at f_pfd = 25 MHz (N = 16) or, with REF_DBL, 50 MHz
(N = 8).  N_tot = f_vco / f_pfd (the divider counts ckv = f_vco / 2, so N_tot = 2 N).
Every contributor is referred to the VCO output and shaped by the linear loop model
(loop_model.py) of the chosen LOOP_A / LOOP_B setting:

  VCO           simulated: transient noise of the schematic VCO (tb_vco_pn.py -> pn_vco.txt),
                white FM, high-passed by the loop: 1 / |1 + G|^2
  loop filter   4kT/R of R1 and R3 (Norton currents), through the filter network to the
                VCO control voltage, then Kv / f
  charge pump   simulated: ngspice .noise of the charge pump and its bias with both switches
                on (per ICP code), times the fraction of each PFD period the pump conducts
  modulator     MASH-3 quantization (fractional-N only), low-passed by the loop
  reference     an assumed 25 MHz crystal oscillator (XO), times (f_vco / f_ref)^2,
                low-passed (the reference doubler does not change this product)

G = Icp Kv T(s) / (s N_tot) (with the PFD's zero-order hold) is the open-loop gain and
H = G / (1 + G).  Kv is the post-layout tuning slope at 800 MHz (pex_vco_sweep.txt).  Noise
powers add (the sources are uncorrelated).  L(f) is the single-sideband phase noise in
dBc/Hz; the rms jitter integrates 2 L(f) from 12 kHz to 20 MHz, the band commercial clock
data sheets use.  Not modelled: flicker noise in the VCO (the close-in VCO noise is
optimistic), the D2S, divide-by-2 and digital divider noise, the reference input path of
the Tiny Tapeout chip, the duty-cycle error of the reference doubler, supply noise and
reference spurs.

Cases: the pin-mode loop presets 0 (f_pfd 25 MHz) and 1 (REF_DBL, f_pfd 50 MHz), and the
lowest-jitter register setting at each f_pfd (search over ICP, R1SEL, R3_BYP, DUAL with
>= 45 deg phase margin, >= 38 deg with Kv x0.65 / x1.35, <= 3 dB peaking).
usage: pll_phase_noise.py            (prints the jitter tables and writes the figure)
"""
import itertools
import os
import re
import sys

import numpy as np

sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
from loop_model import PRESETS, R1_TAPS, filter_noise, icp_amps, lf, loop  # noqa: E402
from spicelib import header, run, bits  # noqa: E402

HERE = os.path.dirname(os.path.abspath(__file__))
LIB = os.path.join(HERE, '..', 'spice', 'pll_analog.spice')
OUT = os.path.join(HERE, '..', '..', 'docs', 'images', 'phase_noise.png')
KT = 1.380649e-23 * 300.15
FREF, FVCO = 25e6, 800e6
VSG, BAND = 1.75, 1                 # operating point of the (schematic) VCO noise run
T_RESET = 0.405e-9                  # PFD reset overlap (PFD_DLY = 0): UP and DN both on
MASH = 3                            # modulator order in fractional mode
JIT_BAND = (12e3, 20e6)
F = np.logspace(3, 8, 2001)         # 1 kHz .. 100 MHz offset


def kv_post_layout():
    """Kv (Hz/V) at FVCO in BAND: slope of the post-layout sweep between the points around it."""
    pts = sorted((float(m[1]), float(m[2]) * 1e6) for m in re.finditer(
        rf'typical\s.*band={BAND} VDD-vc=(\S+)\s+f_vco=\s*(\S+) MHz', open(os.path.join(HERE, 'pex_vco_sweep.txt')).read()))
    for (v0, f0), (v1, f1) in zip(pts, pts[1:]):
        if f0 <= FVCO <= f1:
            return (f1 - f0) / (v1 - v0)
    raise ValueError('f_vco outside the sweep')


def vco_noise():
    """White-FM coefficient c (s) from the runs in pn_vco.txt (see tb_vco_pn.py), the period
    variance above the noise-free floor; also each scale's own estimate and the floor (s)."""
    from tb_vco_pn import white_fm
    runs = {}
    for line in open(os.path.join(HERE, 'pn_vco.txt')):
        m = re.search(rf'band={BAND} VDD-vc={VSG:.2f} noise=(\S+) f_vco=\s*(\S+) MHz cycles=\d+ '
                      r'sigma_period=\s*(\S+) fs', line)
        if m:
            runs[float(m[1])] = (float(m[2]) * 1e6, float(m[3]) * 1e-15)
    f0, c = white_fm(runs)
    cs = {a: white_fm({0.0: runs[0.0], a: runs[a]})[1] for a in runs if a}
    return f0, c, cs, runs[0.0][1]


def cp_noise(code, vsg=2.0):
    """One-sided output-current noise density (A^2/Hz) of the charge pump with UP and DN on
    at ICP[3:0] = code, vcp held at VDD - vsg, from an ngspice .noise analysis (includes
    flicker noise and the bias circuit)."""
    sub = open(LIB).read()
    cells = ''.join(re.search(rf'^\.subckt {c} .*?^\.ends {c}\n', sub, re.M | re.S)[0]
                    for c in ('cp_bias', 'cp'))
    f, v = run(header() + cells + f"""
Vdd vdd 0 3.3
Ven en 0 3.3
Venb enb 0 0
{bits(["i0", "i1", "i2", "hi"], code, 3.3)}Vup up 0 3.3
Vdn dn 0 3.3
Vo0 o0 0 0
Vo1 o1 0 0
Vcd cd 0 0
XB vdd 0 en enb i0 i1 i2 cd vbncp vbpcp vclg cp_bias
XC vdd 0 up dn hi vbncp vbpcp o0 o1 vcp cp
Vm vcp vm 0
Vfix vm 0 dc {3.3 - vsg} ac 1
Hs out 0 Vm 1
.control
noise v(out) Vfix dec 20 100 1e9
setplot noise1
set wr_singlescale
wrdata w.dat onoise_spectrum
.endc
.end
""", timeout=600, data='w.dat')[0].T
    return np.interp(np.log(F), np.log(f), v ** 2)


def xo(f):
    """Assumed 25 MHz XO: -135 dBc/Hz at 1 kHz, -150 at 10 kHz, -157 dBc/Hz floor."""
    pts = np.array([[1e2, -110], [1e3, -135], [1e4, -150], [1e5, -155], [1e6, -157], [1e9, -157]])
    return 10 ** (np.interp(np.log10(f), np.log10(pts[:, 0]), pts[:, 1]) / 10)


def budget(setting, fpfd, frac, kv, c_vco, s_cp, kv_scale=1.0):
    """Each contributor's L(f) at the VCO output (linear, per Hz), bandwidth, phase margin and
    closed-loop peaking (dB) of setting = (ICP, R1SEL, R3_BYP, DUAL)."""
    code, r1, r3, dual = setting
    icp, filt, ntot = icp_amps(code), lf(r1, r3, dual), FVCO / fpfd
    _, G, H, fc, pm = loop(icp, kv * kv_scale, ntot, filt, F, fpfd=fpfd)
    E = 1 / (1 + G)
    vc = (kv / F) ** 2 * np.abs(E) ** 2                      # control-voltage noise -> phase
    # charge pump: conducts during the reset overlap; in fractional mode also for the
    # modulator's phase error (mean |e| ~ 0.56 ckv periods for MASH-3), one source at a time
    duty = T_RESET * fpfd + (0.5 * 0.56 * 2 / FVCO * fpfd if frac else 0)
    L = {
        'VCO': FVCO ** 2 * c_vco / F ** 2 * np.abs(E) ** 2,
        'loop filter': 0.5 * sum(4 * KT / r * np.abs(t) ** 2 for r, t in filter_noise(F, filt)
                                 if np.isfinite(r)) * vc,
        'charge pump': 0.5 * duty * s_cp[code] * (2 * np.pi / icp) ** 2 * ntot ** 2 * np.abs(H) ** 2,
        'reference': xo(F) * (FVCO / FREF) ** 2 * np.abs(H) ** 2,
    }
    if frac:
        # MASH-m: two-sided density = L; x4 because the divider counts ckv = f_vco / 2
        L['modulator'] = (4 * (2 * np.pi) ** 2 / (12 * fpfd) *
                          (2 * np.sin(np.pi * F / fpfd)) ** (2 * (MASH - 1)) * np.abs(H) ** 2)
    return L, fc, pm, 20 * np.log10(np.abs(H).max())


def jitter(L):
    m = (F >= JIT_BAND[0]) & (F <= JIT_BAND[1])
    return np.sqrt(2 * np.trapezoid(L[m], F[m])) / (2 * np.pi * FVCO)


def robust(setting, fpfd, kv, c_vco, s_cp):
    """Phase margin >= 45 deg and peaking <= 3 dB nominally, >= 38 deg with Kv x0.65 / x1.35."""
    _, fc, pm, pk = budget(setting, fpfd, False, kv, c_vco, s_cp)
    if pm < 45 or pk > 3:
        return False
    return all(budget(setting, fpfd, False, kv, c_vco, s_cp, k)[2] >= 38 for k in (0.65, 1.35))


def setting_name(s):
    code, r1, r3, dual = s
    return (f'ICP {code} ({icp_amps(code) * 1e6:g} uA), R1 {R1_TAPS[r1] / 1e3:g}k, '
            f'R3 {"bypassed" if r3 else "20k"}{", DUAL" if dual else ""}')


def plot(cases, c_vco):
    import matplotlib
    matplotlib.use('Agg')
    import matplotlib.pyplot as plt
    COL = {'VCO': '#257de0', 'loop filter': '#f47230', 'charge pump + reference': '#00b894',
           'modulator': '#f2a600'}
    INK, INK2, GRID = '#191919', '#666666', '#e6e6e6'
    fig, axs = plt.subplots(1, len(cases), figsize=(10, 4.4), dpi=150, sharey=True)
    for ax, (title, L, fc, pm, tj) in zip(axs, cases):
        parts = {'VCO': L['VCO'], 'loop filter': L['loop filter'],
                 'charge pump + reference': L['charge pump'] + L['reference']}
        if 'modulator' in L:
            parts['modulator'] = L['modulator']
        ax.semilogx(F, 10 * np.log10(FVCO ** 2 * c_vco / F ** 2), color='#bbbbbb', lw=1.2, ls='--',
                    label='free-running VCO')
        for k, v in parts.items():
            ax.semilogx(F, 10 * np.log10(v), color=COL[k], lw=1.6, label=k)
        ax.semilogx(F, 10 * np.log10(sum(L.values())), color=INK, lw=2.4, label='total')
        ax.axvspan(*JIT_BAND, color='#f6f6f6', zorder=0, lw=0)
        ax.set_title(f'{title}\nloop bandwidth {fc / 1e6:.2f} MHz, PM {pm:.0f} deg, '
                     f'jitter {tj * 1e12:.2f} ps rms', color=INK, fontsize=9.5, loc='left')
        ax.set_xlim(F[0], F[-1])
        ax.set_ylim(-170, -60)
        ax.set_xlabel('offset frequency (Hz)', color=INK)
        ax.grid(True, which='major', color=GRID, lw=0.8)
        ax.set_axisbelow(True)
        for sp in ('top', 'right'):
            ax.spines[sp].set_visible(False)
        for sp in ('left', 'bottom'):
            ax.spines[sp].set_color('#bbbbbb')
        ax.tick_params(colors=INK2)
    axs[0].set_ylabel('L(f)  (dBc/Hz) at f_vco = 800 MHz', color=INK)
    axs[-1].text(1.4e4, -166, 'jitter integration band\n12 kHz - 20 MHz', color=INK2, fontsize=7.5)
    h, lab = axs[-1].get_legend_handles_labels()
    fig.legend(h, lab, loc='lower center', ncol=6, frameon=False, fontsize=8.5, labelcolor=INK2)
    fig.tight_layout(rect=(0, 0.07, 1, 1))
    fig.savefig(OUT)
    try:   # palette PNG keeps the datasheet images within the 1 MB budget
        from PIL import Image
        Image.open(OUT).convert('RGB').quantize(64, dither=Image.Dither.NONE).save(OUT, optimize=True)
    except ImportError:
        pass
    print('wrote', os.path.normpath(OUT), os.path.getsize(OUT), 'bytes')


if __name__ == '__main__':
    kv = kv_post_layout()
    f0, c_vco, cs, floor = vco_noise()
    print(f'Kv = {kv / 1e6:.0f} MHz/V at {FVCO / 1e6:.0f} MHz (band {BAND}, post-layout)')
    print(f'VCO: f0 = {f0 / 1e6:.1f} MHz, c = {c_vco:.3e} s (noise scale -> c: '
          + ', '.join(f'{a:g}: {c:.3e}' for a, c in cs.items()) + f'; noise-free period spread {floor * 1e15:.0f} fs)')
    print(f'  free-running L(1 MHz) = {10 * np.log10(FVCO ** 2 * c_vco / 1e12):.1f} dBc/Hz at 800 MHz')
    s_cp = {code: cp_noise(code) for code in range(16)}
    rows, cases = [], {}
    for fpfd in (FREF, 2 * FREF):
        preset = next(p for p, ((lo, hi), *_) in PRESETS.items() if lo <= fpfd <= hi)
        _, r1, r3, code = PRESETS[preset]
        cand = [s for s in itertools.product(range(16), range(6), (0, 1), (0, 1))
                if robust(s, fpfd, kv, c_vco, s_cp)]
        for frac in (False, True):
            best = min(cand, key=lambda s: jitter(sum(budget(s, fpfd, frac, kv, c_vco, s_cp)[0].values())))
            for label, s in ((f'preset {preset}', (code, r1, r3, 0)), ('best', best)):
                L, fc, pm, pk = budget(s, fpfd, frac, kv, c_vco, s_cp)
                tj = jitter(sum(L.values()))
                parts = '  '.join(f'{k} {jitter(v) * 1e12:5.2f}' for k, v in L.items())
                rows.append(f'f_pfd {fpfd / 1e6:2.0f} MHz {"frac" if frac else "int "} {label:8s} '
                            f'[{setting_name(s)}]: fc={fc / 1e6:4.2f} MHz PM={pm:4.1f} peak={pk:3.1f} dB  '
                            f'total {tj * 1e12:5.2f} ps  ({parts})')
                cases[(fpfd, frac, label[:6])] = (s, L, fc, pm, tj)
    print('\n'.join(rows))
    p0, p1 = cases[(FREF, False, 'preset')], cases[(2 * FREF, False, 'preset')]
    plot([(f'integer-N, f_pfd 25 MHz, pin-mode preset 0\n{setting_name(p0[0])}', *p0[1:]),
          (f'integer-N, f_pfd 50 MHz (REF_DBL), pin-mode preset 1\n{setting_name(p1[0])}', *p1[1:])], c_vco)
