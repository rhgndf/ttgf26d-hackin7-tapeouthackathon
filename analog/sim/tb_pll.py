#!/usr/bin/env python3
"""Closed-loop transistor-level PLL transient (integer-N, ideal XSPICE /N divider)."""
import sys, os, json, time
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
from spicelib import header, run, bits, STDCELLS
HERE = os.path.dirname(os.path.abspath(__file__))
SP = os.path.join(HERE, '..', 'spice')
PROBES = "v(ckv) v(XA.vcv) v(ref) v(fb) v(up) v(dn) i(Vdd)"   # columns read by analyze_pll.py

def net(N=32, fref=25e6, band=1, icp=3, off=0, rs=4, r3byp=0, dual=1, clamp_dis=0, vc0=1.55, tstop=8e-6, corner='typical', temp=27, vdd=3.3, out='w_pll.dat', tstep=10e-12):
    T = 1 / fref
    return header(corner, temp) + f"""
.include {SP}/pll_analog.spice
.include {SP}/pll_pfd.spice
.include {STDCELLS}
Vdd vdd 0 {vdd}
Vref ref 0 pulse(0 {vdd} 2n 100p 100p {T/2-100e-12} {T})
Ven en 0 {vdd}
XA vdd 0 up dn en i0 i1 i2 i3 o0 o1 b0 b1 rs0 rs1 rs2 rs3 rs4 rs5 r3b dual cd ckv pll_analog
{bits(["i0", "i1", "i2", "i3"], icp, vdd)}{bits(["o0", "o1"], off, vdd)}{bits([f"rs{k}" for k in range(6)], 1 << rs, vdd)}Vr3b r3b 0 {r3byp*vdd}
Vdual dual 0 {dual*vdd}
Vcd cd 0 {clamp_dis*vdd}
{bits(["b0", "b1"], band, vdd)}XP vdd 0 ref fb up dn pll_pfd
abr [ckv] [ckd] adc1
.model adc1 adc_bridge(in_low={vdd*1.5/3.3:.4g} in_high={vdd*1.8/3.3:.4g} rise_delay=1e-12 fall_delay=1e-12)
adiv ckd fbd fdiv1
.model fdiv1 d_fdiv(div_factor={N} high_cycles={N//2} i_count=0 rise_delay=1e-12 fall_delay=1e-12)
adac [fbd] [fb] dac1
.model dac1 dac_bridge(out_low=0 out_high={vdd} t_rise=60p t_fall=60p)
.ic v(XA.vcp)={vdd-vc0} v(XA.vcv)={vdd-vc0} v(XA.XLF.r1m)={vdd-vc0} v(XA.vcc)={vdd-vc0}
.option method=gear reltol=1e-3 
.control
set wr_singlescale
save {PROBES.lower()}
tran {tstep} {tstop} 0 {tstep}
wrdata {os.path.abspath(out)} {PROBES}
.endc
.end
"""

if __name__ == '__main__':
    kw = json.loads(sys.argv[1]) if len(sys.argv) > 1 else {}
    t0 = time.time()
    v, out = run(net(**kw), timeout=36000)
    print("sim time %.0f s" % (time.time() - t0))
    errs = [l for l in out.splitlines() if 'rror' in l]
    if errs: print(errs[:5])
