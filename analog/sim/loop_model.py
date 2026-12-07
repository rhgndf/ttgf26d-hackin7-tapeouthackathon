#!/usr/bin/env python3
"""Linear (small-signal) model of the PLL loop for every loop-filter setting.

Loop filter (analog/scripts/pll_design.py, all capacitors to VDD): the charge pump drives
node vcp (C2). R1 (one of six taps, selected by R1SEL through a transmission gate) leads
to the C1 node r1m; R3 (or the transmission gate that bypasses it, R3_BYP) leads to vcv
(C3, which includes the VCO's fine-control gates). The VCO's coarse-control gates follow
vcv (DUAL = 0) or the C1 node (DUAL = 1), so the VCO sees

    v_ctl = alpha v(vcv) + (1 - alpha) v(r1m),   alpha = 1 (DUAL = 0) or 0.5 (DUAL = 1)

The open-loop gain, with the zero-order hold of the PFD / charge pump at f_pfd:

    G(s) = Icp Kv T(s) / (s N_tot) * exp(-s T/2) sinc(f T),   T = 1 / f_pfd

T(s) = transimpedance from the charge-pump current (into vcp) to v_ctl, Kv in Hz/V (the DC
tuning slope; v_ctl = Vc at DC in both modes), N_tot = f_vco / f_pfd.

usage: loop_model.py                            bandwidth and phase margin of the pin-mode presets
       loop_model.py LOOP_A LOOP_B F_PFD_MHZ     the same for one register setting, e.g. 0x9B 0 25
"""
import numpy as np

R1_TAPS = (5e3, 10e3, 20e3, 40e3, 80e3, 160e3)   # R1SEL = 0..5 (6, 7: no tap, C1 open)
R_ON = 300.0                  # transmission-gate on resistance (estimate)
R3 = 20e3
C1, C2 = 48 * 0.5e-12, 0.5e-12
C3_SINGLE, C3_DUAL = 0.5e-12, 0.35e-12   # 0.2 pF + VCO gates on vcv (both halves / fine half)
C_COARSE = C3_SINGLE - C3_DUAL           # coarse gates, on r1m when DUAL = 1
KT = 1.380649e-23 * 300.15


def icp_amps(code):
    """Charge-pump current of ICP[3:0]: (ICP[2:0] + 1) x 2.5 uA, x8 when ICP[3] = 1."""
    return 2.5e-6 * ((code & 7) + 1) * (8 if code & 8 else 1)


def lf(r1sel=3, r3byp=1, dual=0):
    """Loop-filter element values of a LOOP_A / LOOP_B setting (R1 = inf: no tap)."""
    return dict(R1=R1_TAPS[r1sel] + R_ON if r1sel < 6 else np.inf,
                C1=C1 + (C_COARSE if dual else 0.0), C2=C2,
                R3=R_ON if r3byp else R3, C3=C3_DUAL if dual else C3_SINGLE,
                alpha=0.5 if dual else 1.0)


LF = lf()       # register reset value = pin-mode preset 0


def nodes(f, R1, C1, C2, R3, C3, alpha):
    """t[:, j] = v_ctl per unit current injected into node j (vcp, r1m, vcv), V/A."""
    s = 2j * np.pi * np.asarray(f, float)
    g1, g3 = 1 / R1, 1 / R3
    Y = np.zeros((len(s), 3, 3), complex)
    Y[:, 0, 0] = s * C2 + g1 + g3
    Y[:, 0, 1] = Y[:, 1, 0] = -g1
    Y[:, 0, 2] = Y[:, 2, 0] = -g3
    Y[:, 1, 1] = s * C1 + g1
    Y[:, 2, 2] = s * C3 + g3
    w = np.array([0, 1 - alpha, alpha])
    return np.einsum('fij,i->fj', np.linalg.inv(Y), w)


def filter_noise(f, lf=LF):
    """[(R, T)]: thermal noise of R1 and R3 as Norton currents (4kT/R, A^2/Hz) and their
    transimpedance to v_ctl (V/A)."""
    t = nodes(f, **lf)
    return [(lf['R1'], t[:, 0] - t[:, 1]), (lf['R3'], t[:, 0] - t[:, 2])]


def loop(Icp, Kv, N, lf=LF, f=np.logspace(3, 9, 6000), fpfd=None):
    """Open-loop gain G, closed-loop H = G / (1 + G), bandwidth (|G| = 1) and phase margin.
    fpfd: include the PFD / charge-pump zero-order hold."""
    s = 2j * np.pi * f
    G = Icp * Kv / N * nodes(f, **lf)[:, 0] / s
    if fpfd:
        G = G * np.exp(-s / (2 * fpfd)) * np.sinc(f / fpfd)
    ph = np.degrees(np.unwrap(np.angle(G)))
    ph -= 360 * np.round((ph[0] + 180) / 360)   # two integrators: -180 deg at low f
    i = np.argmax(np.abs(G) < 1)
    return f, G, G / (1 + G), f[i], 180 + ph[i]


# pin-mode presets (src/project.v, uio[3:2]): (f_pfd range, R1SEL, R3_BYP, ICP)
PRESETS = {0: ((17.5e6, 35e6), 1, 1, 11), 1: ((35e6, 50e6), 0, 1, 15),
           2: ((8.5e6, 17.5e6), 3, 1, 7), 3: ((4e6, 8.5e6), 4, 1, 3)}

def report(Icp, setting, fpfd, tag=""):
    """Print bandwidth, phase margin and peaking at Kv / f_vco = 0.75 / V x 0.65 / 1 / 1.35."""
    for k in (0.65, 1.0, 1.35):
        f, G, H, fc, pm = loop(Icp, 0.75 * k, 1 / fpfd, setting, fpfd=fpfd)
        print(f"{tag}f_pfd={fpfd / 1e6:5.1f} MHz Kv/f={0.75 * k:.2f}/V: fc={fc / 1e6:5.2f} MHz "
              f"PM={pm:5.1f} deg peaking={20 * np.log10(np.abs(H).max()):4.2f} dB")


if __name__ == '__main__':
    import sys
    # Kv / f_vco ~ 0.75 (Hz/V per Hz): the loop gain Icp Kv / N_tot = Icp (Kv / f_vco) f_pfd
    # depends on f_pfd only
    if len(sys.argv) == 4:
        a, b = int(sys.argv[1], 0), int(sys.argv[2], 0)
        r1sel = (a >> 4) & 7
        print(f"ICP {a & 15} ({icp_amps(a & 15) * 1e6:g} uA), R1SEL {r1sel}, R3_BYP {a >> 7 & 1}, "
              f"DUAL {b & 1} (CP_OFFSET, PFD_DLY and CLAMP_DIS are not modelled)")
        report(icp_amps(a & 15), lf(min(r1sel, 6), a >> 7 & 1, b & 1), float(sys.argv[3]) * 1e6)
    else:
        for p, ((lo, hi), r1, r3, code) in PRESETS.items():
            for fpfd in (lo, hi):
                report(icp_amps(code), lf(r1, r3, 0), fpfd, f"preset {p} ")
