#!/usr/bin/env python3
"""Render a GDS to PNG with the GF180MCU KLayout layer colours.
usage: render.py in.gds out.png [width_px] [--hide=layer/dt,...]"""
import os
import sys

import klayout.db as db
import klayout.lay as lay

PDK = os.environ.get("PDK_ROOT", "/root/pdk")
LYP = f"{PDK}/gf180mcuD/libs.tech/klayout/tech/gf180mcu.lyp"


def render(gds, png, width=2000, hide=()):
    v = lay.LayoutView()
    v.set_config("background-color", "#ffffff")
    v.set_config("grid-visible", "false")
    v.set_config("text-visible", "false")
    v.load_layout(gds, True)
    v.load_layer_props(LYP)
    v.max_hier()
    it = v.begin_layers()
    while not it.at_end():
        lp = it.current()
        if (lp.source_layer, lp.source_datatype) in hide:
            lp.visible = False
        it.next()
    v.zoom_fit()
    bb = v.active_cellview().layout().top_cell().dbbox()
    h = int(width * bb.height() / bb.width())
    v.save_image_with_options(png, width, h, 0, 0, 0, db.DBox(), False)
    print("wrote", png, width, "x", h)


if __name__ == "__main__":
    args = [a for a in sys.argv[1:] if not a.startswith("--")]
    hide = set()
    for a in sys.argv[1:]:
        if a.startswith("--hide="):
            for t in a[7:].split(","):
                ln, dt = t.split("/")
                hide.add((int(ln), int(dt)))
    render(args[0], args[1], int(args[2]) if len(args) > 2 else 2000, hide)
