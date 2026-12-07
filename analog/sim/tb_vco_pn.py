#!/usr/bin/env python3
"""VCO phase noise from a transient-noise simulation (schematic netlist, open loop).

ngspice has no transistor noise in transient analysis, so this testbench adds it.
Every transistor of the four ring cells and of the replica bias gets a drain-source
thermal-noise current with one-sided density

    S_i = 4 k T gamma (gm + gds),   gamma = 1,

taken at the balanced operating point (the ring's DC equilibrium, from .op).  During the
oscillation the density follows the drain current as sqrt(|Id| / Id0) (square law), so a
device that switches off stops adding noise (cyclostationary noise).  Each source is an
independent ngspice `trnoise` (white, band-limited by its sample interval NT).  Flicker
noise is not included, so the close-in (1/f^3) part of the spectrum is missing.

Vc comes from an ideal source, so only the VCO's own noise is present.  The zero
crossings of v(p0) - v(n0) give the period of each cycle.  With white noise the timing
error is a random walk whose variance grows by c per second, c = sigma_T^2 / T0 (sigma_T:
the rms period jitter), and the phase noise is white FM:

    L(df) = f0^2 c / df^2        (dBc/Hz, single sideband)

`noise` scales the noise amplitude.  A noise-free run (noise = 0) still shows a period
spread from the time step and the slow settling after start-up; it is the same in every run
(same netlist, same time grid), so the noise part is the increase of the period variance
over that floor, and it must grow as noise^2:

    c = sum_a a^2 (sigma_T(a)^2 - sigma_T(0)^2) / (T0 sum_a a^4)      (least-squares fit)

Each run appends a line (f_vco, sigma_T, and c_acc, the slope of the accumulated jitter,
which the settling dominates) to pn_vco.txt, which pll_phase_noise.py reads; with noise = 0
among the scales the fit is printed at the end.

usage: tb_vco_pn.py [vsg] [band] [tstop_us] [noise ...]
"""
import os
import re
import sys

import numpy as np

sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
from spicelib import header, run, crossings, bits

HERE = os.path.dirname(os.path.abspath(__file__))
LIB = os.path.join(HERE, '..', 'spice', 'pll_analog.spice')
KT = 1.380649e-23 * 300.15
NT = 5e-12                      # noise sample interval: white up to ~1/(2 NT) = 100 GHz
DEV = re.compile(r'^(XM\w+)\s+(\S+)\s+(\S+)\s+(\S+)\s+(\S+)\s+([np]fet_03v3)\b(.*)$')
NOISY = {'vco_dcell': ('XM1', 'XM2', 'XMT', 'XMLpa', 'XMLpf', 'XMLpc', 'XMLna', 'XMLnf', 'XMLnc'),
         'vco_bias': ('XMB1f', 'XMB1c', 'XMB2')}


def subckts():
    """The vco_dcell, vco_bias and vco subcircuits, verbatim from the generated netlist."""
    text = open(LIB).read()
    return {name: re.search(rf'^\.subckt {name} .*?^\.ends {name}\n', text, re.M | re.S)[0]
            for name in ('vco_dcell', 'vco_bias', 'vco')}


def bench(vsg, band, body):
    return header() + f"""
Vdd vdd 0 3.3
Vc vc 0 {3.3 - vsg}
{bits(["b0", "b1"], band, 3.3)}Venb enb 0 0
XV vdd 0 vc vc b0 b1 enb p0 n0 vbn vco
{body}"""


def op_point(vsg, band, sub):
    """gm + gds and |Id| of each noisy device at the balanced point (cell X0, bias XB)."""
    paths = {d: f'@m.xv.x0.{d.lower()}.m0' for d in NOISY['vco_dcell']}
    paths.update({d: f'@m.xv.xb.{d.lower()}.m0' for d in NOISY['vco_bias']})
    probes = ' '.join(f'{p}[{q}]' for p in paths.values() for q in ('gm', 'gds', 'id'))
    vals, _ = run(bench(vsg, band, ''.join(sub.values()) +
                        f'.control\nop\nprint {probes}\n.endc\n.end\n'), timeout=300)
    return {d: (vals[f'{p}[gm]'] + vals[f'{p}[gds]'], abs(vals[f'{p}[id]']))
            for d, p in paths.items()}


def with_noise(sub, op, scale):
    """Copy of the subcircuits with a sense source and a noise current on each noisy device."""
    out = dict(sub)
    for name, devs in NOISY.items():
        lines = []
        for line in sub[name].splitlines():
            m = DEV.match(line)
            if not m or m[1] not in devs:
                lines.append(line)
                continue
            dev, d, g, s, b, model, rest = m.groups()
            g0, i0 = op[dev]
            # I_n = k |Id|^(1/4) x, x unit-variance white: one-sided density 2 NT k^2 sqrt|Id|
            k = scale * np.sqrt(4 * KT * g0 / (2 * NT)) / i0 ** 0.25
            lines += [f'{dev} {dev}_d {g} {s} {b} {model}{rest}',
                      f'Vs{dev} {d} {dev}_d 0',
                      f'Vz{dev} z{dev} 0 dc 0 trnoise(1 {NT} 0 0)',
                      f'Bn{dev} {d} {s} I={k:.6e}*v(z{dev})*pow(abs(i(Vs{dev}))+1e-12,0.25)']
        out[name] = '\n'.join(lines) + '\n'
    return out


def simulate(vsg, band, tstop, scale, op, sub):
    body = ''.join(with_noise(sub, op, scale).values()) + f"""
.ic v(XV.p1)=3.3 v(XV.n1)=2.3
.option method=gear reltol=1e-4
.control
set wr_singlescale
save v(p0) v(n0)
tran {NT} {tstop} 0 {NT}
let d = v(p0) - v(n0)
wrdata w.dat d
.endc
.end
"""
    t, d = run(bench(vsg, band, body), timeout=6 * 3600, data='w.dat')[0].T
    tc = crossings(t, d)
    tc = tc[tc > 20e-9]                     # skip the start-up
    per = np.diff(tc)
    T0 = per.mean()
    # accumulated jitter: variance of the k-cycle timing error, linear in k for white noise
    ks = np.arange(1, 21)
    acc = [np.var(tc[k:] - tc[:-k] - k * T0) for k in ks]
    slope = np.polyfit(ks * T0, acc, 1)[0]  # c, s^2 per s
    return 1 / T0, per.std(), slope, len(per)


def white_fm(runs):
    """f0 and c (s) from {noise scale: (f0, sigma_T)}, which includes the noise-free run (0)."""
    f0, s0 = runs[0.0]
    a = np.array([k for k in runs if k])
    dv = np.array([runs[k][1] ** 2 - s0 ** 2 for k in a])
    return f0, (a ** 2 * dv).sum() / (a ** 4).sum() * f0


if __name__ == '__main__':
    vsg = float(sys.argv[1]) if len(sys.argv) > 1 else 1.75
    band = int(sys.argv[2]) if len(sys.argv) > 2 else 1
    tstop = float(sys.argv[3]) * 1e-6 if len(sys.argv) > 3 else 2.5e-6
    scales = [float(a) for a in sys.argv[4:]] or [0.0, 1.0, 2.0]
    sub = subckts()
    op = op_point(vsg, band, sub)
    for dev, (g, i) in op.items():
        print(f'{dev:6s} gm+gds={g * 1e3:6.3f} mS  Id={i * 1e6:7.1f} uA')
    runs = {}
    with open(os.path.join(HERE, 'pn_vco.txt'), 'a') as log:
        for a in scales:
            f0, sp, c, n = simulate(vsg, band, tstop, a, op, sub)
            runs[a] = (f0, sp)
            line = (f'typical 27C 3.3V band={band} VDD-vc={vsg:.2f} noise={a:g} f_vco={f0 / 1e6:7.2f} MHz '
                    f'cycles={n} sigma_period={sp * 1e15:7.2f} fs c_acc={c:.4e} s')
            print(line, flush=True)
            log.write(line + '\n')
    if 0.0 in runs and len(runs) > 1:
        f0, c = white_fm(runs)
        print(f'c = {c:.3e} s, L(1 MHz) = {10 * np.log10(f0 ** 2 * c / 1e12):.1f} dBc/Hz at {f0 / 1e6:.1f} MHz')
