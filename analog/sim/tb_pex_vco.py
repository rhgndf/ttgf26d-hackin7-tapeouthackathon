#!/usr/bin/env python3
"""Post-layout VCO tuning curves: the Magic-extracted pll_analog (with parasitic C) with the
control voltage vcv forced from outside.  Reports f_vco (from the full-rate D2S output ckf)
and checks that ckv = f_vco/2.
usage: tb_pex_vco.py [corners-json] [bands-json] [vsg-json]"""
import sys, os, json, re
import numpy as np
from multiprocessing import Pool
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
from spicelib import header, run, crossings, rate, bits
HERE = os.path.dirname(os.path.abspath(__file__))
PEX = os.path.join(HERE, '..', 'layout', 'build', 'pex', 'hackin7_pll_analog_pex.spice')
PEXP = os.path.join(HERE, 'pll_analog_pex_ports.spice')
NPROC = int(os.environ.get("NPROC", os.cpu_count() // 2))

# static controls tied to "0" / "vdd": ICP 0, no offset, R1 tap 0, R3 in, single path, clamp on
CONN = dict(band0="band0", band1="band1", ckv="ckv", dn="dn", up="up", pll_en="en", vss="0", vdd="vdd",
            vcv="vc", ckf="ckf", icp0="0", icp1="0", icp2="0", icp3="0", cpoff0="0", cpoff1="0",
            rs0="vdd", rs1="0", rs2="0", rs3="0", rs4="0", rs5="0", r3byp="0", dual="0", clamp_dis="0")


def _subckt_header(text):
    """(match, ports) of the extracted .subckt line, including its '+' continuation lines."""
    m = re.search(r'^\.subckt \S+ (.*(?:\n\+.*)*)', text, flags=re.M)
    return m, m.group(1).replace('\n+', ' ').split()


def ports():
    """Ports of pll_analog_pex_ports.spice: the extracted ports plus the internal vcv and ckf."""
    with open(PEX) as f:
        return _subckt_header(f.read())[1] + ["vcv", "ckf"]


def make_ports():
    """Write pll_analog_pex_ports.spice: the extracted netlist with vcv and ckf as extra ports."""
    with open(PEX) as f:
        s = f.read()
    m, _ = _subckt_header(s)
    with open(PEXP, 'w') as f:
        f.write(s[:m.start()] + ".subckt pll_analog " + " ".join(ports()) + s[m.end():])


RAMP = os.environ.get("RAMP", "0") == "1"


def vc_src(vsg, vdd):
    """forced control voltage; RAMP=1 starts the ring at Vsg = 1.6 V and ramps to the target
    within 8 ns (as the loop does), instead of starting from the DC point at the target."""
    if RAMP:
        return f"PWL(0 {vdd - 1.6} 2n {vdd - 1.6} 8n {vdd - vsg})"
    return f"{vdd - vsg}"


def net(band, corner='typical', temp=27, vdd=3.3, tstop=30e-9, vsg=None, conn=None, probes=('ckf', 'ckv')):
    """Extracted macro in a band.  vsg forces Vc = VDD - vsg on vcv; with vsg=None the loop
    filter keeps vcv (conn can then reconnect ports, e.g. for FORCE_UP)."""
    c = dict(CONN, **(conn or {}))
    vc = f"Vc vc 0 {vc_src(vsg, vdd)}\n" if vsg is not None else ""
    v = " ".join(f"v({p})" for p in probes)
    return header(corner, temp) + f"""
.include {PEXP}
Vdd vdd 0 {vdd}
{vc}XA {" ".join(c[p] for p in ports())} pll_analog
{bits(["band0", "band1"], band, vdd)}Ven en 0 {vdd}
Vup up 0 0
Vdn dn 0 0
Cl ckv 0 30f
.option method=gear reltol=1e-3
.control
set wr_singlescale
save {v}
tran 5p {tstop} 0 20p
wrdata w.dat {v}
.endc
.end
"""


def simulate(netlist):
    """Run; returns (time, columns) over the last 60 % of the run, or (None, log tail)."""
    try:
        d, _ = run(netlist, data='w.dat')
    except RuntimeError as e:
        return None, str(e)[-500:]
    sl = d[:, 0] > d[-1, 0] * 0.4
    return d[sl, 0], d[sl, 1:]


def measure(args):
    vsg, band, corner, temp, vdd = args
    t, d = simulate(net(band, corner, temp, vdd, vsg=vsg))
    if t is None:
        return args, None, None, d
    cf = crossings(t, d[:, 0], vdd / 2)
    cv = crossings(t, d[:, 1], vdd / 2)
    if len(cf) < 4 or len(cv) < 3:
        return args, None, None, ""
    return args, rate(cf), rate(cv), ""


if __name__ == '__main__':
    corners = json.loads(sys.argv[1]) if len(sys.argv) > 1 else [["typical", 27, 3.3]]
    bands = json.loads(sys.argv[2]) if len(sys.argv) > 2 else [0, 1, 2, 3]
    vsgs = json.loads(sys.argv[3]) if len(sys.argv) > 3 else [1.0, 1.3, 1.6, 1.9, 2.2, 2.5]
    make_ports()
    jobs = [(v, b, c, t, vd) for c, t, vd in corners for b in bands for v in vsgs]
    with Pool(NPROC) as p:
        for (vsg, band, corner, temp, vdd), f, fv, err in p.imap(measure, jobs):
            if f:
                print(f"{corner:7s} {temp:4d}C {vdd:.1f}V band={band} VDD-vc={vsg:.2f}  f_vco={f/1e6:7.1f} MHz  "
                      f"ckv={fv/1e6:6.1f} MHz (x2 {2*fv/f:.3f})", flush=True)
            else:
                print(f"{corner:7s} {temp:4d}C {vdd:.1f}V band={band} VDD-vc={vsg:.2f}  no oscillation {err}", flush=True)
