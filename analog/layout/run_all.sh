#!/bin/bash
# Full analog macro flow: place & route, netlists, DRC, LVS, parasitic extraction.
set -e
cd "$(dirname "$0")"
python3 pnr.py
# simulation netlist and schematics, both generated from analog/scripts/pll_design.py
python3 ../scripts/gen_spice.py
python3 ../scripts/gen_xschem.py
python3 drc.py build/hackin7_pll_analog.gds hackin7_pll_analog
python3 lvs.py
# the simulation netlist must be the circuit LVS checked (the xschem netlist)
python3 ../scripts/gen_spice.py build/lvs/pll_analog_lvs.spice --lvs
python3 ../scripts/cmp_netlists.py build/lvs/pll_analog_lvs.spice ../spice/xschem/pll_analog.spice
python3 lvs.py --pex
# views used by the Tiny Tapeout top-level flow (src/config.json MACROS)
OUT=../../macros/hackin7_pll_analog
mkdir -p $OUT
cp build/hackin7_pll_analog.gds build/hackin7_pll_analog.lef $OUT/
echo "copied views to macros/hackin7_pll_analog"
