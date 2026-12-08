#!/usr/bin/env python3
"""Run the GF180MCU KLayout DRC deck exactly like the Tiny Tapeout precheck and summarise.
usage: drc.py file.gds TOPCELL [decks] [report.xml]"""
import collections
import os
import subprocess
import sys

import klayout.rdb as rdb

PDK = os.environ.get("DRC_PDK_ROOT", "/root/pdk_pre")
gds, top = sys.argv[1], sys.argv[2]
decks = sys.argv[3] if len(sys.argv) > 3 else "all,-density,-antenna"
rep = sys.argv[4] if len(sys.argv) > 4 else os.path.splitext(gds)[0] + "_drc.xml"
cmd = ["klayout", "-b", "-r", f"{PDK}/gf180mcuD/libs.tech/klayout/tech/drc/gf180mcu.drc",
       "-rd", f"input={gds}", "-rd", f"topcell={top}", "-rd", "variant=gf180mcuD",
       "-rd", "run_mode=deep", "-rd", "threads=2", "-rd", f"decks={decks}", "-rd", f"report={rep}"]
r = subprocess.run(cmd, capture_output=True, text=True)
if r.returncode:
    print(r.stdout[-3000:], r.stderr[-3000:])
    sys.exit(2)
db = rdb.ReportDatabase("DRC")
db.load(rep)
cnt = collections.Counter()
where = collections.defaultdict(list)
for it in db.each_item():
    cat = db.category_by_id(it.category_id()).name()
    cnt[cat] += 1
    if len(where[cat]) < 3:
        for v in it.each_value():
            where[cat].append(str(v)[:120])
            break
for k, v in sorted(cnt.items()):
    print(f"{v:6d}  {k}")
    for w in where[k]:
        print("          ", w)
print("TOTAL", sum(cnt.values()))
sys.exit(1 if cnt else 0)
