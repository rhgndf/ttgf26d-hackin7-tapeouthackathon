#!/bin/bash
# Harden the pll_dig macro with LibreLane (docker) and copy the views to macros/hackin7_pll_dig/.
#
# The gf180mcuD PDK pinned by LibreLane 3.0.14 ships an incomplete LibreLane setup for the
# 3.3 V gf180mcu_as_sc_mcu7t3v3 cells (no no_synth.cells, no TIMING_VIOLATION_CORNERS),
# so this script builds a symlinked PDK overlay that adds the two missing pieces.
set -e
HERE="$(cd "$(dirname "$0")" && pwd)"
ROOT="$(cd "$HERE/../.." && pwd)"
PDK_ROOT=$(readlink -f "${PDK_ROOT:-/root/pdk}")
IMAGE=${LIBRELANE_IMAGE:-ghcr.io/librelane/librelane:3.0.14}
SCL=gf180mcu_as_sc_mcu7t3v3
OV="$HERE/pdk_overlay"
SRC=$(readlink -f "$PDK_ROOT/gf180mcuD")

rm -rf "$OV"; mkdir -p "$OV/gf180mcuD/libs.tech/openlane/$SCL"
for f in "$SRC"/*; do [ "$(basename "$f")" = libs.tech ] || ln -s "$f" "$OV/gf180mcuD/"; done
for f in "$SRC"/libs.tech/*; do [ "$(basename "$f")" = openlane ] || ln -s "$f" "$OV/gf180mcuD/libs.tech/"; done
for f in "$SRC"/libs.tech/openlane/*; do [ "$(basename "$f")" = "$SCL" ] || ln -s "$f" "$OV/gf180mcuD/libs.tech/openlane/"; done
cp "$SRC/libs.tech/openlane/$SCL"/* "$OV/gf180mcuD/libs.tech/openlane/$SCL/"
cp "$SRC/libs.tech/openlane/$SCL/synth_exclude.cells" "$OV/gf180mcuD/libs.tech/openlane/$SCL/no_synth.cells"
sed -i "s#libs.tech/librelane/#libs.tech/openlane/#" "$OV/gf180mcuD/libs.tech/openlane/$SCL/config.tcl"
cat >> "$OV/gf180mcuD/libs.tech/openlane/$SCL/config.tcl" <<'TCL'

# added by hard/pll_dig/harden.sh (missing in this PDK version)
set ::env(TIMING_VIOLATION_CORNERS) "*tt* *ff*"
TCL

docker run --rm -v "$ROOT:$ROOT" -v "$PDK_ROOT:$PDK_ROOT" -v "$SRC:$SRC" -w "$HERE" "$IMAGE" \
  librelane --pdk-root "$OV" --manual-pdk --pdk gf180mcuD --run-tag latest --overwrite config.json "$@"

OUT="$ROOT/macros/hackin7_pll_dig"
FIN="$HERE/runs/latest/final"
DN=$(python3 -c "import json;print(json.load(open('$HERE/config.json'))['DESIGN_NAME'])")
mkdir -p "$OUT"
cp "$FIN/gds/$DN.gds" "$FIN/lef/$DN.lef" "$FIN/pnl/$DN.pnl.v" "$FIN/nl/$DN.nl.v" "$OUT/"
cp "$FIN"/lib/nom_tt_025C_3v30/*.lib "$OUT/$DN.lib" 2>/dev/null || true
echo "copied views to $OUT"
