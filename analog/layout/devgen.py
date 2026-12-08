#!/usr/bin/env python3
"""
Row-based analog device generator for GF180MCU (3.3 V devices), using klayout.db.

Every cell is one row high (ROW_H).  Two row flavours:

  N row : bottom rail = vss  (M1 + p-tap),  top rail = vdd (M1 only)
  P row : bottom rail = vdd  (M1 + n-tap, whole cell in Nwell), top rail = vss (M1 only)

Rows are stacked N,P,N,P,... without flipping, so abutting rails are always the
same net (vss|vss or vdd|vdd) and merge into 1.2 um wide straps.

MOS cell (y grows upward, all units um):
    [0,0.6]            bottom rail (bulk / source supply)
    [0.83,1.17]        S bar (M1)          -- omitted when the source goes to the rail
    [A0, A0+wf]        active, nf poly fingers, alternating S/D contact strips
    [a1+.22,a1+.56]    D bar (M1) over the poly gate bar [a1+.22,a1+.58]
    gate pad (M1+poly contact) at the left end of the poly bar
    [H-0.6,H]          top rail
Pins (Metal1): G, S, D  (S/D omitted when tied to a rail).
"""
import math
import klayout.db as db

DBU = 0.001
ROW_H = 7.28
RAIL = 0.6
SITE = 0.56
A0 = 1.40
WF_MAX = ROW_H - RAIL - 0.79 - A0          # 4.49

L = dict(comp=(22, 0), nwell=(21, 0), poly=(30, 0), pplus=(31, 0), nplus=(32, 0),
         cont=(33, 0), m1=(34, 0), m1lbl=(34, 10), via1=(35, 0), m2=(36, 0), m2lbl=(36, 10),
         via2=(38, 0), m3=(42, 0), m3lbl=(42, 10), sab=(49, 0), res=(62, 0), resmk=(110, 5),
         bnd=(0, 0))


def snap(v, g=0.005):
    return round(round(v / g) * g, 4)


def up(v, g=SITE):
    return round(math.ceil(v / g - 1e-6) * g, 4)


class Cell:
    """Thin wrapper collecting shapes + pins, writes into a klayout Layout and a LEF macro."""

    def __init__(self, lib, name, width, height=ROW_H):
        self.lib, self.name, self.w, self.h = lib, name, snap(width), snap(height)
        self.kc = lib.ly.create_cell(name)
        self.pins = {}          # pin -> list of (layer, box)
        self.box("bnd", 0, 0, self.w, self.h)

    def box(self, layer, x0, y0, x1, y1):
        li = self.lib.li[layer]
        b = db.DBox(snap(min(x0, x1)), snap(min(y0, y1)), snap(max(x0, x1)), snap(max(y0, y1)))
        self.kc.shapes(li).insert(b)
        return b

    def pin(self, name, layer, x0, y0, x1, y1):
        b = self.box(layer, x0, y0, x1, y1)
        self.pins.setdefault(name, []).append((layer, b))
        return b

    def label(self, name, layer, x, y):
        self.kc.shapes(self.lib.li[layer]).insert(db.DText(name, db.DTrans(db.DVector(x, y))))

    def contacts_row(self, x0, x1, y0, y1, pitch=0.47, size=0.22, layer="cont", minspace=0.25):
        """place a single row/column of contacts centred inside [x0,x1]x[y0,y1]."""
        n_x = max(1, int((x1 - x0 + minspace) // (size + minspace + 1e-9)))
        n_y = max(1, int((y1 - y0 + minspace) // (size + minspace + 1e-9)))
        span_x = n_x * size + (n_x - 1) * minspace
        span_y = n_y * size + (n_y - 1) * minspace
        cx0 = (x0 + x1 - span_x) / 2
        cy0 = (y0 + y1 - span_y) / 2
        for i in range(n_x):
            for j in range(n_y):
                xx = snap(cx0 + i * (size + minspace))
                yy = snap(cy0 + j * (size + minspace))
                self.box(layer, xx, yy, xx + size, yy + size)
        return n_x * n_y


class Lib:
    def __init__(self):
        self.ly = db.Layout()
        self.ly.dbu = DBU
        self.li = {k: self.ly.layer(*v) for k, v in L.items()}
        self.cells = {}

    # ------------------------------------------------------------------ rails
    def _rails(self, c, kind, taps=True):
        w, h = c.w, c.h
        c.box("m1", 0, 0, w, RAIL)
        c.box("m1", 0, h - RAIL, w, h)
        if kind == "n":
            if taps:
                c.box("comp", 0.16, 0.16, w - 0.16, 0.52)
                c.box("pplus", 0, 0, w, 0.84)
        else:
            c.box("nwell", 0, 0, w, h)
            if taps:
                c.box("comp", 0.16, 0.16, w - 0.16, 0.52)
                c.box("nplus", 0, 0, w, 0.84)
        if taps:
            k = 0
            while 0.23 + k * SITE + 0.22 <= w - 0.23 + 1e-6:
                x = 0.23 + k * SITE
                c.box("cont", x, 0.23, x + 0.22, 0.45)
                k += 1

    # ------------------------------------------------------------------ MOS
    def mos(self, name, kind, w, l, nf=1, s_rail=False, d_rail=False, gd=False, sd_rail=False,
            gate_bar=False, wf=None, height=ROW_H, g_rail=False, cell_w=None):
        """kind 'n' or 'p'.  s_rail: source strips to bottom rail.  d_rail: drain strips to top rail.
        sd_rail: all S/D strips to bottom rail (MOS capacitor).  gd: gate shorted to drain.
        g_rail (with sd_rail + gate_bar): gate bar strapped to the top rail -> supply decap.
        cell_w: pad the cell to this width (rails/taps run across it)."""
        if wf is None:
            wf = w / nf
        wf = snap(wf)
        assert wf <= height - RAIL - 0.79 - A0 + 1e-9, (name, wf)
        assert wf >= 0.36, (name, wf)
        ax = 0.72
        lact = snap(nf * l + (nf - 1) * 0.52 + 0.88)
        right = 0.43 if kind == "p" else 0.30
        cw = up(ax + lact + right)
        if cell_w is not None:
            assert cell_w >= cw - 1e-6, (name, cell_w, cw)
            cw = up(cell_w)
        c = Cell(self, name, cw, height)
        self._rails(c, kind)
        h = c.h
        a0, a1 = A0, snap(A0 + wf)
        # implants
        imp, other = ("nplus", "pplus") if kind == "n" else ("pplus", "nplus")
        c.box(imp, 0, 0.84, cw, h)
        # active
        c.box("comp", ax, a0, ax + lact, a1)
        # poly fingers + gate bar
        fingers = []
        for k in range(nf):
            fx = snap(ax + 0.44 + k * (l + 0.52))
            fingers.append(fx)
            c.box("poly", fx, a0 - 0.22, fx + l, a1 + 0.58)
        c.box("poly", ax - 0.555, a1 + 0.22, fingers[-1] + l, a1 + 0.58)
        # gate contact pad
        c.box("cont", ax - 0.485, a1 + 0.29, ax - 0.265, a1 + 0.51)
        gpad = (ax - 0.585, a1 + 0.20, ax - 0.165, a1 + 0.56)
        # S/D strips
        strips = []
        for j in range(nf + 1):
            cx = snap(ax + 0.18 + j * (l + 0.52))
            strips.append(cx)
        ys0, ys1 = a0 + 0.07, a1 - 0.07
        ncy = max(1, int((ys1 - ys0 + 0.25) // 0.47))
        span = ncy * 0.22 + (ncy - 1) * 0.25
        cy0 = snap((ys0 + ys1 - span) / 2)
        cbot, ctop = cy0, snap(cy0 + span)
        for j, cx in enumerate(strips):
            for i in range(ncy):
                yy = snap(cy0 + i * 0.47)
                c.box("cont", cx - 0.11, yy, cx + 0.11, yy + 0.22)
        sbar = (ax + 0.065, 0.83, ax + lact - 0.065, 1.17)
        dbar = (ax + 0.065, a1 + 0.22, ax + lact - 0.065, a1 + 0.56)
        for j, cx in enumerate(strips):
            is_s = (j % 2 == 0)
            x0, x1 = cx - 0.115, cx + 0.115
            if sd_rail or (is_s and s_rail):
                c.box("m1", x0, 0.3, x1, ctop + 0.06)
            elif is_s:
                c.box("m1", x0, sbar[1], x1, ctop + 0.06)
            elif d_rail:
                c.box("m1", x0, cbot - 0.06, x1, h - 0.3)
            else:
                c.box("m1", x0, cbot - 0.06, x1, dbar[3])
        if not (sd_rail or s_rail):
            c.pin("S", "m1", *sbar)
        if gate_bar and g_rail:
            c.box("m1", gpad[0], a1 + 0.22, ax + lact - 0.065, h - 0.3)
            c.box("m1", *gpad)
            for fx in fingers:
                c.contacts_row(fx + 0.07, fx + l - 0.07, a1 + 0.29, a1 + 0.51)
            assert sd_rail
        elif gate_bar:
            # M1 gate strap along the poly bar with contacts over every finger
            c.pin("G", "m1", gpad[0], a1 + 0.22, ax + lact - 0.065, a1 + 0.56)
            c.box("m1", *gpad)
            for fx in fingers:
                c.contacts_row(fx + 0.07, fx + l - 0.07, a1 + 0.29, a1 + 0.51)
            assert sd_rail
        elif gd:
            c.pin("D", "m1", gpad[0], dbar[1], dbar[2], dbar[3])
            c.box("m1", *gpad)
        else:
            c.pin("G", "m1", *gpad)
            if not (d_rail or sd_rail):
                c.pin("D", "m1", *dbar)
        c.kind = kind
        self.cells[name] = c
        return c

    # ------------------------------------------------------------------ decap
    def decap(self, name, kind, width, l=2.0):
        """vdd-vss MOS decoupling capacitor filling a row gap of the given width
        (N row: NMOS, gate = vdd; P row: PMOS, gate = vss).  Falls back to a plain
        filler when the gap is too narrow."""
        width = up(width)
        right = 0.43 if kind == "p" else 0.30
        nf = int((width - 0.72 - right - 0.88 + 0.52) // (l + 0.52))
        if nf < 1:
            c = self.filler(name, kind, width)
            c.decap = None
            return c
        wf = snap(ROW_H - RAIL - 0.79 - A0 - 0.005)
        c = self.mos(name, kind, wf * nf, l, nf, sd_rail=True, gate_bar=True, g_rail=True,
                     wf=wf, cell_w=width)
        c.decap = (nf, wf, l)
        return c

    # ------------------------------------------------------------------ filler
    def filler(self, name, kind, width, taps=True, height=ROW_H):
        c = Cell(self, name, up(width), height)
        self._rails(c, kind, taps)
        if kind == "n":
            c.box("nplus", 0, 0.84, c.w, c.h)
        else:
            c.box("pplus", 0, 0.84, c.w, c.h)
        c.kind = kind
        self.cells[name] = c
        return c

    # ------------------------------------------------------------------ resistor
    def res(self, name, lengths, w=1.0, links=(), kind="p"):
        """Up to two horizontal ppolyf_u_1k resistors in a row cell (P row: over Nwell).
        lengths: [l_top, l_bot].  Pins: R<i>A (left head), R<i>B (right head).
        links: pairs of pin names joined inside the cell with M1 (e.g. ('R0B','R1B'))."""
        lmax = max(lengths)
        body = lmax + 2 * 0.61            # poly length incl. contact heads
        cw = up(body + 2 * 0.40 + 2 * 0.30 + 0.6)
        c = Cell(self, name, cw)
        self._rails(c, kind)
        ys = [4.95, 2.55][:len(lengths)]       # resistor centre lines
        heads = {}
        for i, (ln, yc) in enumerate(zip(lengths, ys)):
            xc = cw / 2
            hl = ln / 2
            hw = w / 2
            # layers replicated from the PDK magic generator (rotated by 90 deg)
            c.box("resmk", xc - hl, yc - (hw + 0.28), xc + hl, yc + (hw + 0.28))
            c.box("sab", xc - hl - 0.1, yc - (hw + 0.28), xc + hl + 0.1, yc + (hw + 0.28))
            c.box("poly", xc - hl - 0.61, yc - hw, xc + hl + 0.61, yc + hw)
            c.box("res", xc - hl - 1.01, yc - (hw + 0.4), xc + hl + 1.01, yc + (hw + 0.4))
            for s in (-1, 1):
                x_in, x_out = xc + s * hl, xc + s * (hl + 0.81)
                c.box("pplus", x_in, yc - (hw + 0.2), x_out, yc + (hw + 0.2))
                # two contacts across the width
                xa = xc + s * (hl + 0.43)
                for yy in (yc - 0.345, yc + 0.125):
                    c.box("cont", xa - 0.11, yy, xa + 0.11, yy + 0.22)
                # M1 head pad (wider than the PDK's 0.23 um strip so via1 can land)
                xp0, xp1 = sorted((xa - 0.115 - (0.2 if s < 0 else 0), xa + 0.115 + (0.2 if s > 0 else 0)))
                heads[f"R{i}{'A' if s < 0 else 'B'}"] = (xp0, yc - 0.49, xp1, yc + 0.49)
        joined = set()
        for a, b in links:
            ba, bb = heads[a], heads[b]
            # the joined node keeps one pin (named after its first head): a tap of the string
            c.pin(a, "m1", min(ba[0], bb[0]), min(ba[1], bb[1]), max(ba[2], bb[2]), max(ba[3], bb[3]))
            joined |= {a, b}
        for pn, bx in heads.items():
            if pn in joined:
                c.box("m1", *bx)
            else:
                c.pin(pn, "m1", *bx)
        c.kind = "r"
        self.cells[name] = c
        return c

    # ------------------------------------------------------------------ LEF
    def write_lef(self, fn, names=None):
        out = ["VERSION 5.7 ;", 'BUSBITCHARS "[]" ;', 'DIVIDERCHAR "/" ;', ""]
        m1 = self.li["m1"]
        for name, c in self.cells.items():
            if names and name not in names:
                continue
            out += [f"MACRO {name}", "  CLASS BLOCK ;", "  ORIGIN 0 0 ;", f"  FOREIGN {name} 0 0 ;",
                    f"  SIZE {c.w:.3f} BY {c.h:.3f} ;", "  SYMMETRY X Y ;"]
            pin_reg = db.Region()
            for pn, shapes in c.pins.items():
                out += [f"  PIN {pn}", "    DIRECTION INOUT ;", "    USE SIGNAL ;", "    PORT"]
                for layer, b in shapes:
                    lname = {"m1": "Metal1", "m2": "Metal2", "m3": "Metal3"}[layer]
                    out.append(f"      LAYER {lname} ;")
                    out.append(f"        RECT {b.left:.3f} {b.bottom:.3f} {b.right:.3f} {b.top:.3f} ;")
                    pin_reg.insert(b.to_itype(DBU))
                out += ["    END", f"  END {pn}"]
            # obstructions: all metal1 that is not a pin
            r = db.Region(c.kc.begin_shapes_rec(m1)).merged() - pin_reg.merged()
            out += ["  OBS", "    LAYER Metal1 ;"]
            for t in r.decompose_convex_to_region().each():
                bb = t.bbox()
                out.append(f"      RECT {bb.left*DBU:.3f} {bb.bottom*DBU:.3f} {bb.right*DBU:.3f} {bb.top*DBU:.3f} ;")
            out += ["  END", f"END {name}", ""]
        out.append("END LIBRARY")
        with open(fn, "w") as f:
            f.write("\n".join(out) + "\n")
