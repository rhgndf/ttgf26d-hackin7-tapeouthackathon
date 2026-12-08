#!/usr/bin/env python3
"""Compare two SPICE netlists subckt-by-subckt (instances, nodes, model, W/L/nf/m)."""
import re
import sys


def units(v):
    v = v.lower().strip("'\"")
    mult = {"u": 1e-6, "n": 1e-9, "p": 1e-12, "f": 1e-15, "m": 1e-3, "k": 1e3}
    m = re.match(r"^([-+0-9.e]+)([a-z]*)$", v)
    if not m:
        return v
    x = float(m.group(1))
    if m.group(2)[:1] in mult:
        x *= mult[m.group(2)[0]]
    return round(x, 15)


def parse(fn):
    lines, cur = [], ""
    for ln in open(fn):
        ln = ln.rstrip("\n")
        if ln.startswith("+"):
            cur += " " + ln[1:]
            continue
        lines.append(cur)
        cur = ln
    lines.append(cur)
    subs, sc = {}, None
    for ln in lines:
        t = ln.split()
        if not t or t[0].startswith("*"):
            continue
        if t[0].lower() == ".subckt":
            sc = t[1]
            subs[sc] = {"ports": t[2:], "inst": {}}
        elif t[0].lower().startswith(".ends"):
            sc = None
        elif sc and t[0][0] in "Xx":
            nodes = [x for x in t[1:] if "=" not in x]
            prm = {k.lower(): units(v) for k, v in (x.split("=", 1) for x in t[1:] if "=" in x)}
            keep = {k: prm[k] for k in ("w", "l", "nf", "m", "r_width", "r_length") if k in prm}
            keep.setdefault("m", 1.0)
            subs[sc]["inst"][t[0]] = (tuple(nodes[:-1]), nodes[-1], tuple(sorted(keep.items())))
    return subs


if __name__ == "__main__":
    a, b = parse(sys.argv[1]), parse(sys.argv[2])
    bad = 0
    for name in sorted(set(a) | set(b)):
        if name not in a or name not in b:
            print("missing subckt", name, "in", sys.argv[1] if name not in a else sys.argv[2])
            bad += 1
            continue
        if a[name]["ports"] != b[name]["ports"]:
            print(name, "port mismatch", a[name]["ports"], b[name]["ports"])
            bad += 1
        ia, ib = a[name]["inst"], b[name]["inst"]
        for i in sorted(set(ia) | set(ib)):
            if ia.get(i) != ib.get(i):
                print(name, i, ia.get(i), "!=", ib.get(i))
                bad += 1
        print(f"{name:12s} {len(ia):3d} / {len(ib):3d} instances")
    print("MATCH" if bad == 0 else f"{bad} MISMATCHES")
    sys.exit(bad != 0)
