#!/usr/bin/env python3
"""
Place & route of the pll_analog macro.

  1. device cells are generated from the flattened netlist (devgen.py)
  2. rows are packed in the hand-written order below; loop-filter capacitors
     go into a separate all-Nwell capacitor block on top
  3. the power grid is drawn here: M1 rails (in the cells), M2 straps at both
     ends, M3 stripes over the rails (= macro power pins for the TT PDN)
  4. OpenROAD (LibreLane docker image) routes all signal nets on Metal2/Metal3
  5. KLayout merges routed DEF + device GDS -> build/pll_analog.gds

usage: pnr.py [--no-route]
"""
import json
import os
import subprocess
import sys

import klayout.db as db

HERE = os.path.dirname(os.path.abspath(__file__))
sys.path.insert(0, HERE)
import devgen  # noqa: E402
from devgen import ROW_H, SITE, snap, up  # noqa: E402
from flat import flatten  # noqa: E402

BUILD = os.path.join(HERE, "build")
PDK = os.environ.get("PDK_ROOT", "/root/pdk")
TLEF = f"{PDK}/gf180mcuD/libs.ref/gf180mcu_as_sc_mcu7t3v3/techlef/gf180mcu_as_sc_mcu7t3v3__nom.tlef"
IMAGE = "ghcr.io/librelane/librelane:3.0.14"
TOP = "pll_analog"          # design (schematic) name
MACRO = "hackin7_pll_analog"  # GDS/LEF/Verilog macro name; every GDS cell gets this prefix
EDGE = 5.6            # end filler width (holds the M2 power straps)
CAP_H = 14.56         # capacitor block row height
CAP_WF = 11.7         # capacitor finger width
DBU = 2000            # DEF units / um

lib = devgen.Lib()
DEV = {d["path"]: d for d in flatten()}
used = set()
insts = []            # dict(name, cell, x, y, pins={pin: net})


def iname(path):
    return path.replace("/", "_")


# ----------------------------------------------------------------------------- cells
def mos_cell(path):
    d = DEV[path]
    prm, pins = d["prm"], dict(d["pins"])
    kind = "n" if d["model"] == "nfet_03v3" else "p"
    bulk, other = ("vss", "vdd") if kind == "n" else ("vdd", "vss")
    assert pins["b"] == bulk, path
    dn, g, s = pins["d"], pins["g"], pins["s"]
    if dn == bulk and s != bulk:
        dn, s = s, dn
    s_rail, d_rail = s == bulk, dn == other
    gd = (g == dn) and not d_rail
    assert g not in ("vdd", "vss") and s != other, path
    w, l, nf = prm["w"], prm["l"], prm.get("nf", 1)
    name = (f"{kind}_w{w:g}_l{l:g}_f{nf}" + ("_s" if s_rail else "") + ("_d" if d_rail else "")
            + ("_g" if gd else "")).replace(".", "p")
    if name not in lib.cells:
        lib.mos(name, kind, w, l, nf, s_rail=s_rail, d_rail=d_rail, gd=gd)
    pm = {}
    if gd:
        pm["D"] = dn
    else:
        pm["G"] = g
        if not d_rail:
            pm["D"] = dn
    if not s_rail:
        pm["S"] = s
    return name, pm


def res_cell(paths):
    """one or two equal-length resistors; shared nets on the same side are linked in-cell"""
    rs = [DEV[p] for p in paths]
    ls = [r["prm"]["l"] for r in rs]
    assert len(set(ls)) == 1, paths
    side = []                                    # (A net, B net) per resistor
    a0, b0 = rs[0]["pins"]["p"], rs[0]["pins"]["m"]
    side.append((a0, b0))
    if len(rs) == 2:
        p1, m1 = rs[1]["pins"]["p"], rs[1]["pins"]["m"]
        if p1 == b0 or m1 == a0:
            side.append((m1, p1))
        else:
            side.append((p1, m1))
    links, pm = [], {}
    if len(rs) == 2:
        for k, sd in ((0, "A"), (1, "B")):
            if side[0][k] == side[1][k]:
                links.append((f"R0{sd}", f"R1{sd}"))
    for i, (a, b) in enumerate(side):
        for sd, net in (("A", a), ("B", b)):
            if not any(f"R{i}{sd}" in lk for lk in links):
                pm[f"R{i}{sd}"] = net
            elif i == 0:
                pm[f"R{i}{sd}"] = net            # keep one pin of a linked pair
    name = f"res_l{ls[0]:g}_n{len(rs)}_" + "".join("".join(x) for x in links).lower()
    name = name.replace(".", "p").rstrip("_")
    if name not in lib.cells:
        lib.res(name, [ls[0]] * len(rs), links=links)
    # a linked pair keeps its pin on R0 only (M1 joins both heads)
    return name, pm


def filler(kind, w, height=ROW_H):
    w = up(w)
    name = f"fill_{kind}_{int(round(w / SITE))}" + ("" if height == ROW_H else f"_h{int(height * 100)}")
    if name not in lib.cells:
        lib.filler(name, kind, w, height=height)
    return name


def decap(kind, w):
    """gap filler that is also a vdd-vss decoupling capacitor"""
    w = up(w)
    name = f"decap_{kind}_{int(round(w / SITE))}"
    if name not in lib.cells:
        lib.decap(name, kind, w)
    return name


def cap_cell(net_path, nf, l=10.0):
    d = DEV[net_path]
    name = f"cap_l{l:g}_f{nf}".replace(".", "p")
    if name not in lib.cells:
        lib.mos(name, "p", CAP_WF * nf, l, nf, sd_rail=True, gate_bar=True, wf=CAP_WF, height=CAP_H)
    return name, {"G": d["pins"]["g"]}


# ----------------------------------------------------------------------------- floorplan
def dcell_n(x):
    p = f"XVCO/X{x}/"
    return [p + k for k in ("MC1p", "MS1p", "MC0p", "MS0p", "M2", "MT", "M1", "MS0n", "MC0n", "MS1n", "MC1n")]


def dcell_p(x):
    p = f"XVCO/X{x}/"
    return [p + k for k in ("MLpc", "MLpf", "MLpa", "MLna", "MLnf", "MLnc")]


RB = [f"XCPB/RB{k}" for k in range(8)]
R1 = [("R", ["XLF/R100", "XLF/R110"]), ("R", ["XLF/R120"]), ("R", ["XLF/R130", "XLF/R131"]),
      ("R", ["XLF/R140", "XLF/R141"]), ("R", ["XLF/R150", "XLF/R151"]), ("R", ["XLF/R152", "XLF/R153"])]
LF_N = [f"XLF/{k}{i}n" for i in range(6) for k in ("XS", "MT")] + [f"XLF/{k}n" for k in ("XR3", "MR3", "XDP", "MDA", "MDB")]
LF_P = [f"XLF/{k}{i}p" for i in range(6) for k in ("XS", "MT")] + [f"XLF/{k}p" for k in ("XR3", "MR3", "XDP", "MDA", "MDB")]
# VCO stages: X0 (row 0, left) -> X1 (row 0, right) -> X2 (row 2, right) -> X3 (row 2, left) -> X0
# PMOS loads sit in the P row between them, centred on their stage (x = 22.96 / 83.44).
XL, XR = 22.96, 83.44
ROWS = [  # bottom -> top; kinds alternate n, p, n, ...; the last main row must be 'n'
    ("n", dcell_n(0) + ["XVCO/XB/MB2", "XVCO/XB/MBEN"] + [65.92] + dcell_n(1)),
    ("p", [("R", RB[0:2]), XL] + dcell_p(0) + ["XVCO/XB/MB1f", "XVCO/XB/MB1c", "XD2S/MPT", "XD2S/MPA", "XD2S/MPB",
                                               "XD2S/XO1p", "XD2S/XO2p"]
     + [XR] + dcell_p(1) + [("R", RB[2:4])]),
    ("n", dcell_n(3) + ["XD2S/MNB", "XD2S/MNA", "XD2S/MENA", "XD2S/XO1n", "XD2S/XO2n"] + dcell_n(2)),
    ("p", [("R", RB[4:6]), XL] + dcell_p(3) + ["XEN1p", "XEN2p", "XLF/MRSTA", "XLF/MRSTB", "XLF/MRSTC"]
     + [f"XCPB/{k}" for k in ("XI0p", "XI1p", "XI2p", "MP0", "MOFF4", "MPCL", "MSWR")]
     + [XR] + dcell_p(2) + [("R", RB[6:8])]),
    ("n", ["XEN1n", "XEN2n", "XLF/MCL", "XLF/MCL2", "XCPB/MCD"] + [f"XCP/{k}" for k in (
        "XU1n", "XU2n", "XD1n", "XD2n", "MNSW2", "MNSW1", "MNS", "MNSH", "MNO0", "MNOSW0", "MNO1", "MNOSW1",
        "XH1n", "MHN1", "MHN3", "MHP1")]
     + [f"XCPB/{k}" for k in ("XI0n", "XI1n", "XI2n", "MOFF1", "MNCP", "MNP")]),
    ("p", [f"XCP/{k}" for k in ("XU1p", "XU2p", "XD1p", "XD2p", "MPSW2", "MPSW1", "MPS", "MPSH",
                                "XH1p", "MHN2", "MHP2", "MHP3", "MPU1", "MPU2")]
     + [f"XCPB/{k}" for k in ("MPP", "MOFF3", "MPU0", "MPS1", "MPU1", "MPS2")]),
    ("n", [f"XCP/{k}" for k in ("MU1", "MU2", "MUT", "MUTH")] + LF_N
     + [f"XCPB/{k}" for k in ("MOFF2", "MNR", "MNM", "MD2", "MD1")]),
    ("p", [f"XCPB/{k}" for k in ("MPU2", "MPS4", "MPU4")] + LF_P + [("R", ["XLF/R30", "XLF/R31"])]
     + [f"XDIV/{k}" for k in ("MP1", "MP2", "MP3", "MP4", "XB1p", "XB2p")]),
    ("n", [f"XDIV/{k}" for k in ("MN1", "MN2", "MN3", "MN4", "MN5", "XB1n", "XB2n")]),
    ("p", R1),
    ("n", []),    # supply decoupling only
]

CAP_ROWS = [
    [("XLF/MC1", 5), ("XLF/MC1", 5)],
    [("XLF/MC1", 5), ("XLF/MC1", 5)],
    [("XLF/MC1", 5), ("XLF/MC1", 5)],
    [("XLF/MC1", 5), ("XLF/MC1", 5)],
    [("XLF/MC2", 1), ("XLF/MC1", 4), ("XLF/MC1", 4), ("XLF/MC3", 1, 4.0)],
]


def item_cell(it):
    if isinstance(it, tuple) and it[0] == "R":
        for p in it[1]:
            used.add(p)
        return res_cell(it[1]), iname(it[1][0]) + ("_" + iname(it[1][1]).split("_")[-1] if len(it[1]) > 1 else "")
    used.add(it)
    return mos_cell(it), iname(it)


def build_rows():
    # first pass: widths
    rows = []
    for kind, items in ROWS:
        seq, x = [], EDGE
        for it in items:
            if isinstance(it, float):
                if it > x:
                    seq.append(("fill", up(it - x)))
                    x = up(it)
                continue
            (cell, pm), nm = item_cell(it)
            seq.append((nm, cell, pm))
            x += lib.cells[cell].w
        rows.append((kind, seq, x))
    wmain = up(max(r[2] for r in rows) + EDGE)
    y = 0.0
    for kind, seq, x in rows:
        xx = 0.0
        insts.append(dict(name=f"fe_{len(insts)}", cell=filler(kind, EDGE), x=xx, y=y, pins={}))
        xx += EDGE
        for e in seq:
            if e[0] == "fill":
                insts.append(dict(name=f"fg_{len(insts)}", cell=decap(kind, e[1]), x=xx, y=y, pins={}))
                xx += e[1]
                continue
            nm, cell, pm = e
            insts.append(dict(name=nm, cell=cell, x=xx, y=y, pins=pm))
            xx += lib.cells[cell].w
        rest = up(wmain - xx)
        assert rest >= EDGE - 1e-6, (kind, rest)
        insts.append(dict(name=f"fe_{len(insts)}", cell=decap(kind, rest), x=xx, y=y, pins={}))
        y = snap(y + ROW_H)
    ymain = y
    # capacitor block
    cnt = {}
    for crow in CAP_ROWS:
        xx = 0.0
        insts.append(dict(name=f"ce_{len(insts)}", cell=filler("p", EDGE, CAP_H), x=xx, y=y, pins={}))
        xx += EDGE
        for c in crow:
            path, nf = c[0], c[1]
            l = c[2] if len(c) > 2 else 10.0
            used.add(path)
            cell, pm = cap_cell(path, nf, l)
            cnt[path] = cnt.get(path, 0) + nf
            insts.append(dict(name=f"{iname(path)}_{cnt[path]}", cell=cell, x=xx, y=y, pins=pm))
            xx += lib.cells[cell].w
        rest = up(wmain - xx)
        assert rest >= EDGE - 1e-6, ("cap", rest)
        insts.append(dict(name=f"ce_{len(insts)}", cell=filler("p", rest, CAP_H), x=xx, y=y, pins={}))
        y = snap(y + CAP_H)
    sync_decaps()
    for path in ("XLF/MC1", "XLF/MC2", "XLF/MC3"):
        assert cnt[path] == DEV[path]["prm"]["m"], (path, cnt[path], DEV[path]["prm"]["m"])
    missing = set(DEV) - used
    assert not missing, missing
    return wmain, ymain, y


def sync_decaps():
    """total up the decap fillers; if the design netlist does not carry the same totals,
    update analog/scripts/decap.json and regenerate the SPICE + xschem netlists."""
    tot = {}
    for it in insts:
        c = lib.cells[it["cell"]]
        if getattr(c, "decap", None):
            nf, wf, l = c.decap
            t = tot.setdefault(c.kind, dict(w=0.0, nf=0, l=l))
            t["w"] = round(t["w"] + nf * wf, 4)
            t["nf"] += nf
    for k, dev in (("n", "DCN"), ("p", "DCP")):
        used.add(dev)
    cur = {k: (DEV[d]["prm"]["w"], DEV[d]["prm"]["nf"]) for k, d in (("n", "DCN"), ("p", "DCP")) if d in DEV}
    new = {k: (v["w"], v["nf"]) for k, v in tot.items()}
    if cur != new:
        scripts = os.path.join(HERE, "..", "scripts")
        with open(os.path.join(scripts, "decap.json"), "w") as f:
            json.dump(tot, f, indent=1)
            f.write("\n")
        for g in ("gen_spice.py", "gen_xschem.py"):
            subprocess.run([sys.executable, os.path.join(scripts, g)], check=True, capture_output=True)
        print("decap totals changed -> updated decap.json and regenerated netlists:", tot)
    else:
        print("decaps:", tot)


# ----------------------------------------------------------------------------- power
def power_grid(W, YM, H):
    """returns (shapes, specialnet wires).  shapes: list of (layer, box, net)"""
    shapes = []
    # rail y positions in the main block: boundary k at k*ROW_H, net by the row above (or below)
    rails = []
    nrow = len(ROWS)
    for k in range(nrow + 1):
        y = k * ROW_H
        if k < nrow:
            net = "vss" if ROWS[k][0] == "n" else "vdd"
        else:
            net = "vdd"
        rails.append((snap(y), net))
    # M2 straps at both ends: vss outer, vdd inner
    straps = {"vss": [(0.6, 2.2), (W - 2.2, W - 0.6)], "vdd": [(2.9, 4.9), (W - 4.9, W - 2.9)]}
    for net, xs in straps.items():
        for x0, x1 in xs:
            top = YM if net == "vss" else H
            shapes.append(("m2", (x0, 0.0, x1, top), net))
    # M3 stripes over every rail of the main block (1.2 um, full width) + vias
    for y, net in rails:
        y0, y1 = max(0.0, y - 0.6), min(H, y + 0.6)
        if y1 - y0 < 0.59:
            continue
        shapes.append(("m3", (0.0, y0, W, y1), net))
        for x0, x1 in straps[net]:
            shapes.append(("via1", (x0, y0, x1, y1), net))
            shapes.append(("via2", (x0, y0, x1, y1), net))
    # capacitor block rails (all vdd) connect to the vdd straps
    y = YM
    while y <= H + 1e-6:
        y0, y1 = max(0.0, y - 0.6), min(H, y + 0.6)
        for x0, x1 in straps["vdd"]:
            shapes.append(("via1", (x0, y0, x1, y1), "vdd"))
        y = snap(y + CAP_H)
    return shapes


def via_array(cell, li, box, size=0.26, space=0.36, encl=0.1):
    x0, y0, x1, y1 = box
    x0, y0, x1, y1 = x0 + encl, y0 + encl, x1 - encl, y1 - encl
    nx = max(1, int((x1 - x0 + space) // (size + space)))
    ny = max(1, int((y1 - y0 + space) // (size + space)))
    sx = (x1 - x0 - (nx * size + (nx - 1) * space)) / 2
    sy = (y1 - y0 - (ny * size + (ny - 1) * space)) / 2
    for i in range(nx):
        for j in range(ny):
            xx = snap(x0 + sx + i * (size + space))
            yy = snap(y0 + sy + j * (size + space))
            cell.shapes(li).insert(db.DBox(xx, yy, xx + size, yy + size))


# ----------------------------------------------------------------------------- I/O pins
PINS = {  # name: (direction, side, approx y or x)
    "band0": ("INPUT", "W", 3.6), "band1": ("INPUT", "W", 5.3), "pll_en": ("INPUT", "W", 24.0),
    "clamp_dis": ("INPUT", "W", 30.0), "up": ("INPUT", "W", 32.0), "dn": ("INPUT", "W", 33.7),
    "cpoff0": ("INPUT", "W", 35.4), "cpoff1": ("INPUT", "W", 37.1), "icp3": ("INPUT", "W", 38.8),
    "icp0": ("INPUT", "W", 40.5), "icp1": ("INPUT", "W", 42.2), "icp2": ("INPUT", "W", 43.9),
    "rs0": ("INPUT", "W", 46.0), "rs1": ("INPUT", "W", 47.7), "rs2": ("INPUT", "W", 49.4),
    "rs3": ("INPUT", "W", 51.1), "rs4": ("INPUT", "W", 52.8), "rs5": ("INPUT", "W", 54.5),
    "r3byp": ("INPUT", "W", 56.2), "dual": ("INPUT", "W", 57.9), "ckv": ("OUTPUT", "W", 64.0),
}


def pin_rects(W, H):
    """west-edge Metal3 pins on free M3 tracks (clear of the 1.2 um power stripes at k*ROW_H)"""
    out, taken = {}, set()
    for name, (dr, side, pos) in PINS.items():
        best = None
        for n in range(int(H / SITE)):
            y = snap(0.28 + n * SITE)
            k = round(y / ROW_H)
            if y > len(ROWS) * ROW_H or abs(y - k * ROW_H) < 0.6 + 0.28 + 0.14 or n in taken \
                    or (n - 1) in taken or (n + 1) in taken:
                continue
            if best is None or abs(y - pos) < abs(best[1] - pos):
                best = (n, y)
        taken.add(best[0])
        y = best[1]
        out[name] = (dr, (0.0, y - 0.14, 1.0, y + 0.14))
    return out


# ----------------------------------------------------------------------------- outputs
def write_def(fn, W, H, pwr, pins):
    u = lambda v: int(round(v * DBU))  # noqa: E731
    nets = {}
    for it in insts:
        for pin, net in it["pins"].items():
            nets.setdefault(net, []).append((it["name"], pin))
    out = ["VERSION 5.8 ;", 'DIVIDERCHAR "/" ;', 'BUSBITCHARS "[]" ;', f"DESIGN {TOP} ;",
           f"UNITS DISTANCE MICRONS {DBU} ;", f"DIEAREA ( 0 0 ) ( {u(W)} {u(H)} ) ;"]
    out.append(f"COMPONENTS {len(insts)} ;")
    for it in insts:
        out.append(f"- {it['name']} {it['cell']} + FIXED ( {u(it['x'])} {u(it['y'])} ) N ;")
    out.append("END COMPONENTS")
    out.append(f"PINS {len(pins)} ;")
    for name, (dr, (x0, y0, x1, y1)) in pins.items():
        cx, cy = (x0 + x1) / 2, (y0 + y1) / 2
        out.append(f"- {name} + NET {name} + DIRECTION {dr} + USE SIGNAL + LAYER Metal3 "
                   f"( {u(x0 - cx)} {u(y0 - cy)} ) ( {u(x1 - cx)} {u(y1 - cy)} ) + FIXED ( {u(cx)} {u(cy)} ) N ;")
    out.append("END PINS")
    sp = [s for s in pwr if s[0] in ("m2", "m3")]
    out.append("SPECIALNETS 2 ;")
    for net in ("vdd", "vss"):
        segs = []
        for layer, (x0, y0, x1, y1), n in sp:
            if n != net:
                continue
            lname = {"m2": "Metal2", "m3": "Metal3"}[layer]
            if layer == "m2":
                w, xc = x1 - x0, (x0 + x1) / 2
                segs.append(f"{lname} {u(w)} + SHAPE STRIPE ( {u(xc)} {u(y0)} ) ( {u(xc)} {u(y1)} )")
            else:
                w, yc = y1 - y0, (y0 + y1) / 2
                segs.append(f"{lname} {u(w)} + SHAPE STRIPE ( {u(x0)} {u(yc)} ) ( {u(x1)} {u(yc)} )")
        out.append(f"- {net} + USE {'POWER' if net == 'vdd' else 'GROUND'}")
        out.append("  + ROUTED " + "\n    NEW ".join(segs) + " ;")
    out.append("END SPECIALNETS")
    sig = {n: p for n, p in nets.items() if n not in ("vdd", "vss")}
    for name in pins:
        sig.setdefault(name, [])
    sig = {n: p for n, p in sig.items() if len(p) + (1 if n in pins else 0) >= 2}
    out.append(f"NETS {len(sig)} ;")
    for net, plist in sorted(sig.items()):
        conn = " ".join(f"( {i} {p} )" for i, p in plist)
        if net in pins:
            conn = f"( PIN {net} ) " + conn
        out.append(f"- {net.replace('/', '.')} {conn} ;")
    out.append("END NETS")
    out.append("END DESIGN")
    open(fn, "w").write("\n".join(out) + "\n")
    single = [n for n, p in nets.items() if n not in ("vdd", "vss") and len(p) == 1 and n not in pins]
    return sig, single


OR_SCRIPT = """
read_lef {tlef}
read_lef {lef}
read_def {defin}
make_tracks
set_routing_layers -signal Metal2-Metal3
set_global_routing_layer_adjustment Metal2-Metal3 0.2
global_route -allow_congestion -verbose
detailed_route -output_drc {drc} -droute_end_iter 64 -verbose 1
write_def {defout}
"""

MAPFILE = """\
Metal1 NET,SPNET,PIN,LEFPIN,VIA,FILL,LEFOBS,BLOCKAGE 34 0
Metal2 NET,SPNET,PIN,LEFPIN,VIA,FILL 36 0
Metal3 NET,SPNET,PIN,LEFPIN,VIA,FILL 42 0
Via1 NET,SPNET,VIA 35 0
Via2 NET,SPNET,VIA 38 0
NAME Metal3/PIN 42 10
"""


def main():
    os.makedirs(BUILD, exist_ok=True)
    W, YM, H = build_rows()
    print(f"macro {W:.2f} x {H:.2f} um  (main rows {YM:.2f} um, {len(insts)} instances, {len(lib.cells)} cells)")
    pwr = power_grid(W, YM, H)
    pins = pin_rects(W, H)
    lef = os.path.join(BUILD, "cells.lef")
    lib.write_lef(lef)
    cells_gds = os.path.join(BUILD, "cells.gds")
    lib.ly.write(cells_gds)
    sig, single = write_def(os.path.join(BUILD, "place.def"), W, H, pwr, pins)
    print(f"{len(sig)} routed nets; single-pin nets (in-cell only): {single}")
    if "--merge-only" in sys.argv:
        pass
    elif "--no-route" not in sys.argv:
        open(os.path.join(BUILD, "route.tcl"), "w").write(OR_SCRIPT.format(
            tlef="/pdk_tlef/" + os.path.basename(TLEF), lef="/work/cells.lef", defin="/work/place.def",
            drc="/work/drt.rpt", defout="/work/routed.def"))
        cmd = ["docker", "run", "--rm", "-v", f"{BUILD}:/work", "-v", f"{os.path.dirname(TLEF)}:/pdk_tlef:ro",
               "-w", "/work", IMAGE, "openroad", "-exit", "/work/route.tcl"]
        r = subprocess.run(cmd, capture_output=True, text=True)
        open(os.path.join(BUILD, "route.log"), "w").write(r.stdout + r.stderr)
        if r.returncode:
            print(r.stdout[-4000:], r.stderr[-2000:])
            sys.exit(1)
        tail = [ln for ln in r.stdout.splitlines() if "violation" in ln.lower() or "Total wire length" in ln]
        print("\n".join(tail[-6:]))
    merge(W, H, pwr, pins)


def merge(W, H, pwr, pins):
    routed = os.path.join(BUILD, "routed.def")
    ly = db.Layout()
    ly.dbu = 0.001
    if os.path.exists(routed) and "--no-route" not in sys.argv:
        opt = db.LoadLayoutOptions()
        cfg = opt.lefdef_config
        cfg.lef_files = [TLEF, os.path.join(BUILD, "cells.lef")]
        open(os.path.join(BUILD, "layers.map"), "w").write(MAPFILE)
        cfg.map_file = os.path.join(BUILD, "layers.map")
        cfg.read_lef_with_def = False
        cfg.macro_resolution_mode = 2
        cfg.macro_layouts = [lib.ly]
        cfg.produce_cell_outlines = False
        cfg.dbu = 0.001
        cfg.net_property_name = "net"
        opt.lefdef_config = cfg
        ly.read(routed, opt)
        top = ly.top_cells()[0]
        top.name = TOP
    else:
        top = ly.create_cell(TOP)
        src = lib.ly
        for it in insts:
            c = lib.cells[it["cell"]].kc
            tc = ly.cell(c.name) or ly.create_cell(c.name)
            if tc.bbox().empty():
                tc.copy_tree(c)
            top.insert(db.DCellInstArray(tc.cell_index(), db.DTrans(db.DVector(it["x"], it["y"]))))
        del src
    L = devgen.L
    li = {k: ly.layer(*v) for k, v in L.items()}
    for layer, box, net in pwr:
        if layer in ("via1", "via2"):
            via_array(top, li[layer], box)
        else:
            top.shapes(li[layer]).insert(db.DBox(*box))
    # power labels on every M3 stripe (at the end straps)
    for layer, (x0, y0, x1, y1), net in pwr:
        if layer == "m3":
            for xl in (x0 + 4.0, x1 - 4.0):
                top.shapes(li["m3lbl"]).insert(db.DText(net, db.DTrans(db.DVector(xl, (y0 + y1) / 2))))
    # signal pin labels (if not produced by the DEF reader)
    for name, (dr, (x0, y0, x1, y1)) in pins.items():
        top.shapes(li["m3"]).insert(db.DBox(x0, y0, x1, y1))
        top.shapes(li["m3lbl"]).insert(db.DText(name, db.DTrans(db.DVector((x0 + x1) / 2, (y0 + y1) / 2))))
    top.shapes(li["bnd"]).insert(db.DBox(0, 0, W, H))
    # net-name labels (drawing datatype -> Magic "noport" labels) for post-layout simulation
    labelled = set()
    lab = []
    for lname in ("m2", "m3"):
        for sh in top.shapes(li[lname]).each():
            net = sh.property("net")
            if net is None or net in labelled or net in ("vdd", "vss") or net in pins:
                continue
            labelled.add(net)
            b = sh.dbbox()
            lab.append((li[lname], str(net).replace(".", "/"), b.center()))
    # strip the routing net properties from the delivered GDS
    for lname in ("m1", "m2", "m3", "via1", "via2"):
        for sh in top.shapes(li[lname]).each():
            if sh.prop_id:
                sh.prop_id = 0
    # unique cell names: the shuttle merges many projects' GDS
    top.name = MACRO
    for c in ly.each_cell():
        if c.cell_index() != top.cell_index() and not c.name.startswith(MACRO + "_"):
            c.name = f"{MACRO}_{c.name}"
    out = os.path.join(BUILD, f"{MACRO}.gds")
    ly.write(out)
    print("wrote", out)
    for layer, net, c in lab:
        top.shapes(layer).insert(db.DText(net, db.DTrans(db.DVector(c.x, c.y))))
    ly.write(os.path.join(BUILD, f"{MACRO}_pex.gds"))
    write_macro_lef(os.path.join(BUILD, f"{MACRO}.lef"), W, H, pwr, pins)


def write_macro_lef(fn, W, H, pwr, pins, clear=0.3):
    """abstract for the top-level flow: Metal3 signal pins on the west edge, Metal3 power
    stripes as vdd/vss pins (the top-level Metal4 grid drops Via3 on them), and obstructions
    covering Metal1/Metal2 and all of Metal3 except the pins (no routing through the macro
    below Metal4)."""
    f = lambda v: f"{v:.3f}"  # noqa: E731
    box = db.DBox(0, 0, W, H)
    keep = db.Region()
    for layer, b, net in pwr:
        if layer == "m3":
            keep.insert(db.Box(db.DBox(*b).enlarged(clear, clear).to_itype(0.001)))
    for name, (dr, b) in pins.items():
        keep.insert(db.Box(db.DBox(*b).enlarged(clear, clear).to_itype(0.001)))
    m3obs = (db.Region(box.to_itype(0.001)) - keep).merged()
    rects = []
    for poly in m3obs.each():
        for t in poly.decompose_trapezoids():
            bb = t.bbox()
            rects.append(db.DBox(bb.left * 0.001, bb.bottom * 0.001, bb.right * 0.001, bb.top * 0.001))
    o = [f"VERSION 5.7 ;", 'BUSBITCHARS "[]" ;', 'DIVIDERCHAR "/" ;', f"MACRO {MACRO}",
         "  CLASS BLOCK ;", f"  FOREIGN {MACRO} ;", "  ORIGIN 0.000 0.000 ;", f"  SIZE {f(W)} BY {f(H)} ;",
         "  SYMMETRY X Y ;"]
    for name, (dr, (x0, y0, x1, y1)) in pins.items():
        o += [f"  PIN {name}", f"    DIRECTION {dr} ;", "    USE SIGNAL ;", "    PORT",
              "      LAYER Metal3 ;", f"        RECT {f(x0)} {f(y0)} {f(x1)} {f(y1)} ;", "    END", f"  END {name}"]
    for net, use in (("vdd", "POWER"), ("vss", "GROUND")):
        o += [f"  PIN {net}", "    DIRECTION INOUT ;", f"    USE {use} ;", "    PORT", "      LAYER Metal3 ;"]
        for layer, (x0, y0, x1, y1), n in pwr:
            if layer == "m3" and n == net:
                o.append(f"        RECT {f(x0)} {f(y0)} {f(x1)} {f(y1)} ;")
        o += ["    END", f"  END {net}"]
    o += ["  OBS", "    LAYER Metal1 ;", f"      RECT 0.000 0.000 {f(W)} {f(H)} ;",
          "    LAYER Metal2 ;", f"      RECT 0.000 0.000 {f(W)} {f(H)} ;", "    LAYER Metal3 ;"]
    o += [f"      RECT {f(b.left)} {f(b.bottom)} {f(b.right)} {f(b.top)} ;" for b in rects]
    o += ["  END", f"END {MACRO}", "END LIBRARY", ""]
    open(fn, "w").write("\n".join(o))
    print("wrote", fn)


if __name__ == "__main__":
    main()
