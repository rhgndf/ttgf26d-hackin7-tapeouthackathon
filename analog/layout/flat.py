"""Flatten pll_design.SUBCKTS into a device list with hierarchical instance/net names."""
import os
import sys

sys.path.insert(0, os.path.join(os.path.dirname(os.path.abspath(__file__)), "..", "scripts"))
from pll_design import SUBCKTS, NF, PF, RH  # noqa: E402

GLOBAL = {"vdd", "vss"}


def flatten(cell="pll_analog", prefix="", conn=None):
    sc = SUBCKTS[cell]
    conn = conn or {p: p for p in sc["ports"]}

    def netname(n):
        if n in conn:
            return conn[n]
        if n in GLOBAL:
            return n
        return prefix + n

    out = []
    for name, model, pins, prm in sc["devices"]:
        out.append(dict(path=prefix + name, model=model,
                        pins={k: netname(v) for k, v in pins.items()}, prm=dict(prm)))
    for iname, sub, c in sc["insts"]:
        out += flatten(sub, prefix + iname + "/", {k: netname(v) for k, v in c.items()})
    return out


if __name__ == "__main__":
    devs = flatten()
    print(len(devs), "devices")
    for d in devs:
        print(d["path"], d["model"], d["pins"], d["prm"])
