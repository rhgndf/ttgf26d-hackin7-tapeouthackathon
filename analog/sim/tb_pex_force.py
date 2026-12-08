#!/usr/bin/env python3
"""Post-layout 'FORCE_UP' test: charge pump held up at maximum current, so the control
voltage sits at the loop-filter clamp and the VCO runs at its real maximum for the band.
This is what the FORCE_UP register bit measures on silicon (counter / CK_MON).
With the clamp on (CLAMP_DIS = 0) the MCL / MCL2 source followers hold Vsg = VDD - vcv
at the clamp level, which shifts a little with the charge-pump current they must supply;
with CLAMP_DIS = 1 the control voltage runs to the charge-pump compliance.
usage: tb_pex_force.py [corners-json] [bands-json] [icp-codes-json] [clamp_dis-json]"""
import sys, os, json
from multiprocessing import Pool
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
from spicelib import crossings, rate
import tb_pex_vco as P



def force_up(icp, clamp_dis):
    """UP held on at charge-pump code icp; vcv renamed so it can be probed."""
    c = dict(up="vdd", vcv="vcf", clamp_dis="vdd" if clamp_dis else "0")
    c.update({f"icp{k}": "vdd" if icp >> k & 1 else "0" for k in range(4)})
    return c


def measure(args):
    band, corner, temp, vdd, icp, cd = args
    t, d = P.simulate(P.net(band, corner, temp, vdd, tstop=60e-9, conn=force_up(icp, cd),
                            probes=('ckf', 'ckv', 'vcf')))
    if t is None:
        return args, None, None, d
    cf = crossings(t, d[:, 0], vdd / 2)
    return args, rate(cf) if len(cf) > 3 else None, d[:, 2].mean(), ""


if __name__ == '__main__':
    corners = json.loads(sys.argv[1]) if len(sys.argv) > 1 else [["typical", 27, 3.3]]
    bands = json.loads(sys.argv[2]) if len(sys.argv) > 2 else [0, 1, 2, 3]
    icps = json.loads(sys.argv[3]) if len(sys.argv) > 3 else [7]
    cds = json.loads(sys.argv[4]) if len(sys.argv) > 4 else [0, 1]
    P.make_ports()
    jobs = [(b, c, t, v, i, cd) for c, t, v in corners for b in bands for i in icps for cd in cds]
    with Pool(P.NPROC) as p:
        for (band, corner, temp, vdd, icp, cd), f, vc, err in p.imap(measure, jobs):
            fs = f"{f/1e6:7.1f} MHz" if f else "no oscillation"
            vs = f"{vc:.3f} V (VDD-vc {vdd-vc:.2f})" if vc is not None else err
            print(f"{corner:7s} {temp:4d}C {vdd:.1f}V band={band} ICP={icp:2d} CLAMP_DIS={cd}  FORCE_UP: f_vco={fs}  "
                  f"vcv={vs}", flush=True)
