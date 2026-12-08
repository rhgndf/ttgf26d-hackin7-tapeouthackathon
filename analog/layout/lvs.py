#!/usr/bin/env python3
"""Magic extraction + netgen LVS of a layout against the xschem netlist.
usage: lvs.py [gds] [top]          LVS: extract without parasitics, compare with netgen
       lvs.py --pex [gds] [top]    parasitic extraction only -> build/pex/<top>_pex.spice
netgen runs inside the LibreLane image (newer netgen than the distro one)."""
import os
import subprocess
import sys

HERE = os.path.dirname(os.path.abspath(__file__))
ANALOG = os.path.dirname(HERE)
REPO = os.path.dirname(ANALOG)
PDK = os.environ.get("PDK_ROOT", "/root/pdk")
IMAGE = os.environ.get("LIBRELANE_IMAGE", "ghcr.io/librelane/librelane:3.0.14")


def extract(gds, top, out, pex):
    """Magic extraction of cell top in gds into the SPICE netlist out (pex: with parasitic C)."""
    work = os.path.dirname(out)
    os.makedirs(work, exist_ok=True)
    if os.path.exists(out):
        os.remove(out)
    env = dict(os.environ, PDK_ROOT=PDK, GDS=gds, TOP=top, OUT=out, PEX="1" if pex else "0")
    r = subprocess.run(["magic", "-dnull", "-noconsole", "-rcfile", f"{PDK}/gf180mcuD/libs.tech/magic/gf180mcuD.magicrc",
                        os.path.join(HERE, "extract.tcl")], cwd=work, env=env, capture_output=True, text=True)
    with open(os.path.join(work, "magic.log"), "w") as f:
        f.write(r.stdout + r.stderr)
    if not os.path.exists(out):
        print(r.stdout[-3000:], r.stderr[-2000:])
        sys.exit(2)


args = [a for a in sys.argv[1:] if a != "--pex"]
pex = "--pex" in sys.argv
top = args[1] if len(args) > 1 else "hackin7_pll_analog"
if pex:
    gds = os.path.abspath(args[0] if args else os.path.join(HERE, "build", "hackin7_pll_analog_pex.gds"))
    out = os.path.join(HERE, "build", "pex", f"{top}_pex.spice")
    extract(gds, top, out, pex=True)
    print("PEX netlist:", os.path.relpath(out, HERE))
    sys.exit(0)
gds = os.path.abspath(args[0] if args else os.path.join(HERE, "build", "hackin7_pll_analog.gds"))
work = os.path.join(HERE, "build", "lvs")
ext = os.path.join(work, f"{top}_ext.spice")
# schematic netlist straight from xschem
sch = os.path.join(ANALOG, "spice", "xschem", "pll_analog.spice")
subprocess.run(["xschem", "--rcfile", "xschemrc", "-n", "-s", "-q", "-x", "--tcl", "set lvs_netlist 1",
                "-o", os.path.dirname(sch), os.path.join(ANALOG, "xschem", "pll_analog.sch")],
               cwd=os.path.join(ANALOG, "xschem"), env=dict(os.environ, PWD=os.path.join(ANALOG, "xschem")),
               capture_output=True, timeout=120, check=True)
extract(gds, top, ext, pex=False)
rep = os.path.join(work, "lvs.report")
if os.path.exists(rep):
    os.remove(rep)
cmd = (f"netgen -batch lvs '{ext} {top}' '{sch} pll_analog' "
       f"{PDK}/gf180mcuD/libs.tech/netgen/gf180mcuD_setup.tcl {rep}")
r = subprocess.run(["docker", "run", "--rm", "-v", f"{REPO}:{REPO}", "-v", f"{PDK}:{PDK}", "-w", work,
                    IMAGE, "bash", "-lc", cmd], capture_output=True, text=True)
txt = open(rep).read() if os.path.exists(rep) else ""
for ln in r.stdout.splitlines()[-12:]:
    print(ln)
ok = ("Circuits match uniquely" in txt and "Netlists do not match" not in txt
      and "failed pin matching" not in txt and "property errors" not in txt)
print("LVS", "PASS" if ok else "FAIL", "->", rep)
sys.exit(0 if ok else 1)
