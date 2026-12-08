#!/usr/bin/env python3
"""VCO + D2S tuning curve per band (open loop, vc forced)."""
import sys, json, os
from multiprocessing import Pool
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
from spicelib import header, run, freq, bits
HERE = os.path.dirname(os.path.abspath(__file__))
LIB = os.environ.get('LIB', os.path.join(HERE, '..', 'spice', 'pll_analog.spice'))

def net(vc, band, corner='typical', temp=27, vdd=3.3, tstop=40, cload=40):
    return header(corner, temp) + f"""
.include {LIB}
Vdd vdd 0 {vdd}
Vc vc 0 {vdd - vc}
{bits(["b0", "b1"], band, vdd)}Venb enb 0 0
XV vdd 0 vc vc b0 b1 enb p0 n0 vbn vco
XD vdd 0 p0 n0 vc enb ckv d2s
Cl ckv 0 {cload}f
.ic v(XV.p1)={vdd} v(XV.n1)={vdd-1}
.control
set wr_singlescale
save v(ckv) i(vdd) v(p0) v(n0)
tran 5p {tstop}n 0
wrdata w.dat v(ckv) i(Vdd) v(p0) v(n0)
.endc
.end
"""

def measure(vsg, band, **kw):
    d, _ = run(net(vsg, band, **kw), data='w.dat')
    t, ck, i = d[:, 0], d[:, 1], d[:, 2]
    n = len(t); sl = slice(n // 2, n)
    vdd = kw.get('vdd', 3.3)
    f = freq(t, ck, vdd / 2)
    if f is None:
        return None, None, None
    hi = (ck[sl] > vdd / 2).mean()
    return f, -i[sl].mean(), hi

def _job(args):
    band, vsg, kw = args
    return measure(vsg, band, **kw)


if __name__ == '__main__':
    kw = json.loads(sys.argv[1]) if len(sys.argv) > 1 else {}
    bands = json.loads(sys.argv[2]) if len(sys.argv) > 2 else [0, 1, 2, 3]
    vsgs = json.loads(sys.argv[3]) if len(sys.argv) > 3 else [1.0, 1.3, 1.6, 1.9, 2.2]
    jobs = [(band, vsg, kw) for band in bands for vsg in vsgs]
    with Pool(int(os.environ.get("NPROC", os.cpu_count() // 2))) as p:
        for (band, vsg, _), (f, i, duty) in zip(jobs, p.imap(_job, jobs)):
            if f: print(f"band={band} VDD-vc={vsg:.2f} f={f/1e6:7.1f} MHz I={i*1e3:.2f} mA duty={duty:.2f}", flush=True)
            else: print(f"band={band} VDD-vc={vsg:.2f} no oscillation", flush=True)
