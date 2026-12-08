#!/usr/bin/env python3
# SPDX-FileCopyrightText: © 2026 Hackin7
# SPDX-License-Identifier: Apache-2.0
"""Write pll_analog_params.vh, the numbers of the behavioral analog model
(pll_analog_model.v), from the analog design data:

  loop filter   every setting of R1SEL (6 taps + "no tap"), R3_BYP and DUAL, element
                values of analog/sim/loop_model.py (lf()), as an exact modal solution:
                x = V z, dz_k/dt = L_k z_k + G_k i_cp, W = V^-1 (x = Vsg at vcp, r1m, vcv)
  VCO           f_vco(Vsg) per band, typical corner, post-layout: the PEX sweep
                analog/sim/pex_vco_sweep.txt (vcv forced, single path). The ring stops
                above the highest Vsg that oscillates (midway to the next point that does
                not, or to the FORCE_UP end point with the clamp off).
  clamp         analog/sim/pex_force_sweep.txt: FORCE_UP with the clamp on (Vsg of vcv
                held by MCL / MCL2) and off (CLAMP_DIS = 1: Vsg runs to the charge-pump
                compliance, where the ring stops)
  charge pump   Icp = (ICP[2:0] + 1) x 2.5 uA, x ICP_HI with ICP[3] (analog/sim/tb_cp_dc.py);
                CP_OFFSET sinks CP_OFFSET x IOFF_UNIT x (ICP[2:0] + 1) x 2.5 uA (the offset
                transistors mirror the low-range bias, so it does not scale with ICP[3])

Vsg = VDD - Vc is the model's state variable: UP (sink current) raises it and raises the
VCO frequency.  usage: gen_analog_model.py
"""
import os
import re
import sys

import numpy as np

HERE = os.path.dirname(os.path.abspath(__file__))
SIM = os.path.join(HERE, '..', 'analog', 'sim')
sys.path.insert(0, SIM)
from loop_model import lf  # noqa: E402

OUT = os.path.join(HERE, 'pll_analog_params.vh')
ICP_UNIT, ICP_HI, IOFF_UNIT = 2.5e-6, 7.94, 0.0725
CORNER = 'typical'
ICP_REF = 7          # FORCE_UP reference charge-pump code (clamp level)


def vco_table():
    """{band: [(vsg, f_vco or None)]} of the forced-vcv sweep."""
    pts = {b: [] for b in range(4)}
    for line in open(os.path.join(SIM, 'pex_vco_sweep.txt')):
        m = re.match(rf'{CORNER}\s.*band=(\d) VDD-vc=(\S+)\s+(?:f_vco=\s*(\S+) MHz|no oscillation)', line)
        if m:
            pts[int(m[1])].append((float(m[2]), float(m[3]) * 1e6 if m[3] else None))
    return {b: sorted(p) for b, p in pts.items()}


def force_table():
    """{(band, clamp_dis): (vsg of vcv, f_vco or None)} of FORCE_UP at ICP_REF."""
    res = {}
    for line in open(os.path.join(SIM, 'pex_force_sweep.txt')):
        m = re.match(rf'{CORNER}\s.*band=(\d) ICP=\s*(\d+) CLAMP_DIS=(\d)\s+FORCE_UP: '
                     r'f_vco=\s*(?:(\S+) MHz|no oscillation)\s+vcv=(\S+) V', line)
        if m and int(m[2]) == ICP_REF:
            res[(int(m[1]), int(m[3]))] = (3.3 - float(m[5]), float(m[4]) * 1e6 if m[4] else None)
    return res


def osc_range(table, force, b):
    """(lowest Vsg that oscillates, Vsg above which the ring stops) of band b."""
    pts = sorted(table[b] + [force[(b, 1)]])
    osc = [i for i, (v, f) in enumerate(pts) if f]
    hi = osc[-1]
    stop = (pts[hi][0] + pts[hi + 1][0]) / 2 if hi + 1 < len(pts) else 9.9
    return pts[osc[0]][0], stop


def interp(osc, v):
    """f_vco at Vsg v from the oscillating points (linear, extrapolated at the ends)."""
    v_, f_ = zip(*osc)
    i = min(max(int(np.searchsorted(v_, v)) - 1, 0), len(v_) - 2)
    return f_[i] + (v - v_[i]) * (f_[i + 1] - f_[i]) / (v_[i + 1] - v_[i])


def expm(M):
    """Matrix exponential (scaling and squaring of a Taylor series)."""
    k = max(0, int(np.ceil(np.log2(max(np.abs(M).sum(axis=1).max(), 1e-30)))) + 2)
    M = M / 2 ** k
    E, term = np.eye(len(M)), np.eye(len(M))
    for n in range(1, 25):
        term = term @ M / n
        E = E + term
    for _ in range(k):
        E = E @ E
    return E


def filter_modes(R1, C1, C2, R3, C3, alpha):
    """State x = (Vsg at vcp, at r1m, at vcv): dx/dt = A x + b i. Returns L, V, W, G."""
    g1, g3 = (0.0 if np.isinf(R1) else 1 / R1), 1 / R3
    A = np.array([[-(g1 + g3) / C2, g1 / C2, g3 / C2],
                  [g1 / C1, -g1 / C1, 0],
                  [g3 / C3, 0, -g3 / C3]])
    b = np.array([1 / C2, 0, 0])
    lam, V = np.linalg.eig(A)
    assert np.all(np.abs(lam.imag) < 1e-6 * np.abs(lam).max()), 'complex filter modes'
    lam, V = lam.real, V.real
    order = np.argsort(-lam)
    lam, V = lam[order], V[:, order]
    lam[np.abs(lam) < 1e-6 * np.abs(lam).max()] = 0.0     # charge integrator(s)
    W = np.linalg.inv(V)
    G = W @ b
    # self-check against the matrix exponential: 10 uA for 2 ns and for 1 us
    for dt in (2e-9, 1e-6):
        i = 10e-6
        exact = expm(np.block([[A, b[:, None]], [np.zeros((1, 4))]]) * dt)[:3, 3] * i
        z = np.array([g * i * (dt if l == 0 else (np.exp(l * dt) - 1) / l) for l, g in zip(lam, G)])
        assert np.allclose(V @ z, exact, rtol=1e-6, atol=1e-9), (dt, V @ z, exact)
    return lam, V, W, G


def lf_case(r1sel, r3byp, dual):
    p = lf(min(r1sel, 6), r3byp, dual)
    lam, V, W, G = filter_modes(**p)
    vals = [('L', lam)] + [(f'V{r}', V[r]) for r in range(3)] + [(f'W{r}', W[r]) for r in range(3)] + [('G', G)]
    body = ' '.join(f'LF_{n}{c} = {v[c]:.9e};' for n, v in vals for c in range(3))
    r1 = 'open' if r1sel == 6 else f'{p["R1"] / 1e3:.1f}k'
    return f"      5'd{(r1sel << 2) | (r3byp << 1) | dual:<2d}: begin  // R1 {r1}, R3 {p['R3'] / 1e3:g}k, DUAL {dual}\n" \
           f"        {body}\n      end\n"


def main():
    table, force = vco_table(), force_table()
    vmax = float(np.mean([force[(b, 0)][0] for b in range(4)]))
    vcp_max = float(np.mean([force[(b, 1)][0] for b in range(4)]))
    stops = {b: osc_range(table, force, b)[1] for b in range(4)}
    fup = {b: interp([p for p in table[b] if p[1]], vmax) for b in range(4)}
    fup_nc = {b: 0.0 if vcp_max >= stops[b] else interp([p for p in table[b] if p[1]], vcp_max)
              for b in range(4)}
    o = [f"""// SPDX-FileCopyrightText: © 2026 Hackin7
// SPDX-License-Identifier: Apache-2.0
//
// SIMULATION ONLY - generated by gen_analog_model.py for pll_analog_model.v. Do not edit.

// charge pump
localparam real ICP_UNIT   = {ICP_UNIT:.4g};   // A: Icp = (ICP[2:0] + 1) * ICP_UNIT (* ICP_HI with ICP[3])
localparam real ICP_HI     = {ICP_HI:.4g};
localparam real IOFF_UNIT  = {IOFF_UNIT:.4g};   // CP_OFFSET sink per step / ((ICP[2:0] + 1) * ICP_UNIT)
localparam real VSG_MAX    = {vmax:.4f};   // V, clamp of Vsg = VDD - Vc on vcv / r1m (FORCE_UP, PEX)
localparam real VSG_CP_MAX = {vcp_max:.4f};   // V, charge-pump compliance (FORCE_UP with CLAMP_DIS = 1, PEX)

// loop filter, per setting idx = {{R1 tap (0..5, 6 = none), R3_BYP, DUAL}}:
// x = (Vsg at vcp, Vsg at r1m, Vsg at vcv) = V z, dz_k/dt = L_k z_k + G_k i (L_k = 0: integrator),
// z = W x
real LF_L0, LF_L1, LF_L2, LF_V00, LF_V01, LF_V02, LF_V10, LF_V11, LF_V12, LF_V20, LF_V21, LF_V22;
real LF_W00, LF_W01, LF_W02, LF_W10, LF_W11, LF_W12, LF_W20, LF_W21, LF_W22, LF_G0, LF_G1, LF_G2;
task lf_load(input [4:0] idx);
  begin
    case (idx)
"""]
    for r1sel in range(7):
        for r3byp in (0, 1):
            for dual in (0, 1):
                o.append(lf_case(r1sel, r3byp, dual))
    o.append("""      default: ;
    endcase
  end
endtask

// per band (also read by test.py): start-up Vsg and frequency, Vsg above which the ring
// stops, model frequency at the end of FORCE_UP with the clamp on (Vsg = VSG_MAX) and off
// (CLAMP_DIS = 1, Vsg = VSG_CP_MAX; 0 = the ring has stopped)
""")
    for b in range(4):
        osc = [(v, f) for v, f in table[b] if f]
        o.append(f'localparam real VSG_START_B{b} = {osc[0][0]:.3f};\n'
                 f'localparam real F_START_B{b}   = {osc[0][1]:.4e};\n'
                 f'localparam real VSG_STOP_B{b}  = {stops[b]:.3f};\n'
                 f'localparam real F_FORCE_UP_B{b} = {fup[b]:.4e};\n'
                 f'localparam real F_FORCE_UP_NC_B{b} = {fup_nc[b]:.4e};\n')
    o.append("""
// VCO frequency (Hz) of band b at Vsg = VDD - Vc (V), post-layout typical corner: linear
// between the simulated points; 0 below the lowest Vsg that oscillates in that band and
// above VSG_STOP (the ring stops).
function real vco_freq(input [1:0] b, input real v);
  begin
    case (b)
""")
    for b in range(4):
        osc = [(v, f) for v, f in table[b] if f]
        o.append(f"      2'd{b}:\n        if (v < {osc[0][0]:.3f} || v >= {stops[b]:.3f}) vco_freq = 0.0;\n")
        for (v0, f0), (v1, f1) in zip(osc, osc[1:]):
            last = (v1, f1) == osc[-1]
            cond = '        else' + ('                ' if last else f' if (v < {v1:.3f})')
            o.append(f'{cond} vco_freq = {f0:.4e} + (v - {v0:.3f}) * {(f1 - f0) / (v1 - v0):.5e};\n')
    o.append("""      default: vco_freq = 0.0;
    endcase
  end
endfunction
""")
    with open(OUT, 'w') as f:
        f.write(''.join(o))
    print(f'wrote {OUT}')
    print(f'  Vsg clamp {vmax:.3f} V, charge-pump compliance {vcp_max:.3f} V')
    for b in range(4):
        osc = [(v, f) for v, f in table[b] if f]
        nc = force[(b, 1)][1]
        print(f'  band {b}: starts at Vsg {osc[0][0]:.2f} V ({osc[0][1] / 1e6:.0f} MHz), stops above '
              f'{stops[b]:.2f} V; FORCE_UP {fup[b] / 1e6:.1f} MHz (PEX {force[(b, 0)][1] / 1e6:.1f}), '
              f'clamp off {fup_nc[b] / 1e6:.1f} MHz (PEX ' + (f'{nc / 1e6:.1f} MHz)' if nc else 'stopped)'))


if __name__ == '__main__':
    main()
