#!/usr/bin/env python3
"""Charge pump DC: sink (UP) and source (DN) currents vs vcp for each icp code (both ranges)."""
import sys, os, json
import numpy as np
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
from spicelib import header, run, bits
HERE = os.path.dirname(os.path.abspath(__file__))
LIB = os.path.join(HERE, '..', 'spice', 'pll_analog.spice')
def net(icp, up, dn, off=0, hi=0, corner='typical', temp=27, vdd=3.3):
    return header(corner, temp) + f"""
.include {LIB}
Vdd vdd 0 {vdd}
Ven en 0 {vdd}
Venb enb 0 0
{bits(["i0", "i1", "i2"], icp, vdd)}Vup up 0 {up*vdd}
Vdn dn 0 {dn*vdd}
{bits(["o0", "o1"], off, vdd)}Vhi hi 0 {hi*vdd}
Vcd cd 0 0
XB vdd 0 en enb i0 i1 i2 cd vbncp vbpcp vclg cp_bias
XC vdd 0 up dn hi vbncp vbpcp o0 o1 vcp cp
Vcp vcp 0 1.5
.control
dc Vcp 0.6 2.8 0.2
wrdata w.dat i(Vcp)
.endc
.end
"""

def sweep(*args, **kw):
    """i(Vcp) over the vcp sweep."""
    return run(net(*args, **kw), data='w.dat')[0][:, 1]


if __name__ == '__main__':
    kw = json.loads(sys.argv[1]) if len(sys.argv) > 1 else {}
    vs = np.arange(0.6, 2.81, 0.2)
    for icp in [0, 3, 7, 8, 11, 15]:
        c = dict(kw, hi=icp >> 3)
        up, dn, of = sweep(icp & 7, 1, 0, **c), sweep(icp & 7, 0, 1, **c), sweep(icp & 7, 0, 0, off=2, **c)
        print(f"icp={icp}")
        for v, a, b, c in zip(vs, up, dn, of):
            # i(Vcp) positive = current flowing into the source's + terminal from the circuit
            print(f"  vcp={v:.1f}  UP(sink)={a*1e6:7.2f}uA  DN(source)={-b*1e6:7.2f}uA  mismatch={(a+b)/max(abs(a),1e-12)*100:6.1f}%  offset={c*1e6:6.2f}uA")
