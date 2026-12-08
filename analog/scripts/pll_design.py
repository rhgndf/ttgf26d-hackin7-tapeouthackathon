"""
Single source of truth for the transistor-level design of the PLL analog macro
(GF180MCU-D, 3.3 V devices).  From this description we generate:

  * SPICE subcircuits used by the ngspice testbenches  (gen_spice.py)
  * xschem schematics (.sch) + symbols (.sym)          (gen_xschem.py)
  * the layout                                         (../layout/pnr.py)

Every device is (name, model, pins, params).  Pin order per model:
  nfet / pfet : d g s b       (w, l in um, nf fingers)
  res         : p m b         (w, l in um, model ppolyf_u_1k)
"""
import json
import math
import os


NF = "nfet_03v3"
PF = "pfet_03v3"
RH = "ppolyf_u_1k"

# Port lists ----------------------------------------------------------------
SUBCKTS = {}


def subckt(name, ports, devices, insts=()):
    SUBCKTS[name] = dict(ports=ports, devices=devices, insts=list(insts))


WF_MAX = 4.4      # max finger width that fits the 7.28 um layout row


def _nf(w, nf):
    """use more fingers if a finger would not fit into a layout row"""
    return max(nf, math.ceil(w / WF_MAX - 1e-9))


def _mos(model, name, d, g, s, b, w, l, nf, m, auto_nf):
    """auto_nf=False for MOS capacitors, which live in the taller cap block"""
    return (name, model, dict(d=d, g=g, s=s, b=b), dict(w=w, l=l, nf=_nf(w, nf) if auto_nf else nf, m=m))


def n(name, d, g, s, b="vss", w=1.0, l=0.28, nf=1, m=1, auto_nf=True):
    return _mos(NF, name, d, g, s, b, w, l, nf, m, auto_nf)


def p(name, d, g, s, b="vdd", w=1.0, l=0.28, nf=1, m=1, auto_nf=True):
    return _mos(PF, name, d, g, s, b, w, l, nf, m, auto_nf)


def r(name, pp, m, b="vss", w=1.0, l=10.0):
    return (name, RH, dict(p=pp, m=m, b=b), dict(w=w, l=l))


def inv(name, a, y, wp, wn, l=0.28, vdd="vdd", vss="vss"):
    return [p(name + "p", y, a, vdd, vdd, wp, l), n(name + "n", y, a, vss, vss, wn, l)]


# ---------------------------------------------------------------------------
# VCO delay cell: Maneatis-style symmetric-load differential stage.
#   loads  : diode PMOS || controlled PMOS (swing VDD .. vc, VDD referenced).  The
#            controlled PMOS is split in two equal halves: the fine half is gated by vc
#            (vcv, after R3), the coarse half by vcc (dual path, see lf / pll_analog: vcc is
#            the C1 node r1m when DUAL = 1, or vcv when DUAL = 0).  At DC vcc = vc, so the
#            tuning curve is that of one load of the full width; above the loop-filter zero
#            only the fine half follows vc, i.e. Kv seen by the R1 / R3 noise is halved.
#   tail   : NMOS biased by vbn from the replica bias
#   band   : switched MOS capacitors on both outputs (b0 ~24 fF, b1 ~48 fF); long, narrow
#            gates keep the switch-side junction small, so a switched-off cap loads the ring less
# ---------------------------------------------------------------------------
VCO = dict(win=8.0, lin=0.28, nfin=2, wt=16.0, lt=0.5, nft=4,
           wl=8.0, ll=0.35, nfl=2, wc0=2.0, lc0=4.4, wc1=4.0, lc1=4.4, wsw0=3.0, wsw1=6.0)
d = []
d += [n("M1", "outn", "inp", "tail", w=VCO["win"], l=VCO["lin"], nf=VCO["nfin"]),
      n("M2", "outp", "inn", "tail", w=VCO["win"], l=VCO["lin"], nf=VCO["nfin"]),
      n("MT", "tail", "vbn", "vss", w=VCO["wt"], l=VCO["lt"], nf=VCO["nft"])]
for side in ("p", "n"):
    o = "out" + side
    d += [p("ML%sa" % side, o, o, "vdd", w=VCO["wl"], l=VCO["ll"], nf=VCO["nfl"]),
          p("ML%sf" % side, o, "vc", "vdd", w=VCO["wl"] / 2, l=VCO["ll"], nf=VCO["nfl"] // 2),
          p("ML%sc" % side, o, "vcc", "vdd", w=VCO["wl"] / 2, l=VCO["ll"], nf=VCO["nfl"] // 2)]
    for bit, (wc, lc, ws) in enumerate([(VCO["wc0"], VCO["lc0"], VCO["wsw0"]), (VCO["wc1"], VCO["lc1"], VCO["wsw1"])]):
        x = "x%d%s" % (bit, side)
        d += [n("MC%d%s" % (bit, side), x, o, x, w=wc, l=lc, nf=1),
              n("MS%d%s" % (bit, side), x, "b%d" % bit, "vss", w=ws, l=0.28)]
subckt("vco_dcell", ["vdd", "vss", "inp", "inn", "outp", "outn", "vbn", "vc", "vcc", "b0", "b1"], d)

# Replica bias: I_tail = 2 * I(load PMOS @ Vsg = VDD - vc), split like the loads
subckt("vco_bias", ["vdd", "vss", "vc", "vcc", "vbn", "enb"], [
    p("MB1f", "vbn", "vc", "vdd", w=VCO["wl"], l=VCO["ll"], nf=VCO["nfl"]),
    p("MB1c", "vbn", "vcc", "vdd", w=VCO["wl"], l=VCO["ll"], nf=VCO["nfl"]),
    n("MB2", "vbn", "vbn", "vss", w=VCO["wt"], l=VCO["lt"], nf=VCO["nft"]),
    n("MBEN", "vbn", "enb", "vss", w=2.0, l=0.28),
])

# Ring of VCO_STAGES differential cells, last stage crossed (one net inversion).
VCO_STAGES = 4
_ring = []
for k in range(VCO_STAGES):
    last = k == VCO_STAGES - 1
    _ring.append((f"X{k}", "vco_dcell", dict(vdd="vdd", vss="vss", inp=f"p{k}", inn=f"n{k}",
                                            outp="n0" if last else f"p{k+1}", outn="p0" if last else f"n{k+1}",
                                            vbn="vbn", vc="vc", vcc="vcc", b0="b0", b1="b1")))
subckt("vco", ["vdd", "vss", "vc", "vcc", "b0", "b1", "enb", "p0", "n0", "vbn"], [], insts=[
    ("XB", "vco_bias", dict(vdd="vdd", vss="vss", vc="vc", vcc="vcc", vbn="vbn", enb="enb")), *_ring])

# ---------------------------------------------------------------------------
# Differential (VDD..vc swing) to CMOS converter.
# PMOS differential pair (inputs sit near VDD, so a PMOS pair keeps its tail
# in saturation) whose tail PMOS is gated by vc, i.e. its current tracks the
# VCO current/frequency.  NMOS mirror load -> single-ended node "a" that
# swings ~0 .. tail, squared up by a 2-inverter buffer driving CKV.
# Differential sensing keeps the duty cycle near 50 % and rejects
# common-mode / supply noise.  A matched dummy inverter loads node "b".
# ---------------------------------------------------------------------------
D2S = dict(wt=8.0, lt=0.5, nft=2, wpa=4.0, wna=2.0, lna=0.5, wb1p=3.0, wb1n=1.5, wb2p=8.0, wb2n=4.0)
d = [p("MPT", "ts", "vc", "vdd", w=D2S["wt"], l=D2S["lt"], nf=D2S["nft"]),
     p("MPA", "a", "inp", "ts", w=D2S["wpa"]), p("MPB", "b", "inn", "ts", w=D2S["wpa"]),
     n("MNB", "b", "b", "vss", w=D2S["wna"], l=D2S["lna"]), n("MNA", "a", "b", "vss", w=D2S["wna"], l=D2S["lna"]),
     n("MENA", "a", "enb", "vss", w=0.5)]
d += inv("XO1", "a", "c", D2S["wb1p"], D2S["wb1n"])
d += inv("XO2", "c", "out", D2S["wb2p"], D2S["wb2n"])
subckt("d2s", ["vdd", "vss", "inp", "inn", "vc", "enb", "out"], d)

# ---------------------------------------------------------------------------
# Charge-pump bias: poly resistor reference -> I0 = 2.5 uA unit,
# I_set = (1 + icp[2:0]) * I0, vbncp / vbpcp mirror gates.
# vclg: gate bias of the Vc clamps (2.5 uA into two stacked diodes); clamp_dis pulls it
# to vss, which turns both clamp followers off.
# ---------------------------------------------------------------------------
CPB = dict(rb_n=8, rb_l=96.0, rb_w=1.0)
d = [p("MSWR", "rtop", "enb", "vdd", w=2.0),
     # bias resistor split into CPB["rb_n"] equal series segments (layout-friendly)
     *[r(f"RB{k}", "rtop" if k == 0 else f"rb{k}", "nr" if k == CPB["rb_n"] - 1 else f"rb{k+1}", "vdd",
         w=CPB["rb_w"], l=CPB["rb_l"] / CPB["rb_n"]) for k in range(CPB["rb_n"])],
     n("MNR", "nr", "nr", "vss", w=4.0, l=2.0),
     n("MNM", "pb0", "nr", "vss", w=0.5, l=2.0),
     p("MP0", "pb0", "pb0", "vdd", w=2.0, l=2.0),
     p("MPU0", "vbncp", "pb0", "vdd", w=2.0, l=2.0),
     p("MPU1", "i1", "pb0", "vdd", w=2.0, l=2.0),
     p("MPS1", "vbncp", "icpb0", "i1", w=1.0),
     p("MPU2", "i2", "pb0", "vdd", w=4.0, l=2.0, nf=2),
     p("MPS2", "vbncp", "icpb1", "i2", w=1.0),
     p("MPU4", "i4", "pb0", "vdd", w=8.0, l=2.0, nf=4),
     p("MPS4", "vbncp", "icpb2", "i4", w=1.0),
     n("MNCP", "vbncp", "vbncp", "vss", w=4.0, l=2.0),
     n("MNP", "vbpcp", "vbncp", "vss", w=4.0, l=2.0),
     p("MPP", "vbpcp", "vbpcp", "vdd", w=8.0, l=2.0, nf=2),
     n("MOFF1", "vbncp", "enb", "vss", w=0.5),
     n("MOFF2", "nr", "enb", "vss", w=0.5),
     p("MOFF3", "vbpcp", "en", "vdd", w=0.5),
     p("MOFF4", "pb0", "en", "vdd", w=0.5),
     # Vc clamp bias: 2.5 uA into two stacked diodes; clamp_dis = 1 shorts it to vss
     p("MPCL", "vclg", "pb0", "vdd", w=2.0, l=2.0),
     n("MD1", "vclg", "vclg", "m1", w=1.0, l=2.0),
     n("MD2", "m1", "m1", "vss", w=1.0, l=2.0),
     n("MCD", "vclg", "clamp_dis", "vss", w=1.0),
     ]
for i in range(3):
    d += inv("XI%d" % i, "icp%d" % i, "icpb%d" % i, 1.0, 0.5)
subckt("cp_bias", ["vdd", "vss", "en", "enb", "icp0", "icp1", "icp2", "clamp_dis", "vbncp", "vbpcp", "vclg"], d)

# ---------------------------------------------------------------------------
# Charge pump: current-steering switches + unity-gain buffer (keeps the idle
# current-source drains at vcp -> no charge sharing), optional constant offset sink
# current (linearises the PFD/CP for fractional-N).
#   UP -> sink current (raises frequency: lower vc), DN -> source current.
#   Icp = I_set (hi = 0) or 8 * I_set (hi = 1): the output sources are 8 equal slices
#   (L = 2 um); slice 0 is always on, slices 1..7 get their gates (vbnh / vbph) from the
#   bias through a transmission gate when hi = 1 and are parked off otherwise.  The
#   buffer's tail is sliced the same way (2 * I_set + 7 * I_set when hi = 1, i.e. about
#   Icp), so it can absorb the steered current.
#   Offset sink: two long devices (L = 8 um, low flicker), 0.075 and 0.15 * I_set,
#   enabled by cpoff0 / cpoff1 (0 / 7.5 / 15 / 22.5 % of I_set).
# ---------------------------------------------------------------------------
CP = dict(wn=4.0, wp=8.0, l=2.0, nhi=7)
d = []
d += inv("XU1", "up", "upb", 1.0, 0.5) + inv("XU2", "upb", "upd", 2.0, 1.0)
d += inv("XD1", "dn", "dnb", 1.0, 0.5) + inv("XD2", "dnb", "dnd", 2.0, 1.0)
d += inv("XH1", "hi", "hib", 1.0, 0.5)
d += [n("MNS", "ns", "vbncp", "vss", w=CP["wn"], l=CP["l"]),
      n("MNSH", "ns", "vbnh", "vss", w=CP["wn"] * CP["nhi"], l=CP["l"], nf=CP["nhi"]),
      n("MNSW1", "vcp", "upd", "ns", w=4.0, nf=2),
      n("MNSW2", "vbuf", "upb", "ns", w=4.0, nf=2),
      p("MPS", "ps", "vbpcp", "vdd", w=CP["wp"], l=CP["l"], nf=2),
      p("MPSH", "ps", "vbph", "vdd", w=CP["wp"] * CP["nhi"], l=CP["l"], nf=2 * CP["nhi"]),
      p("MPSW1", "vcp", "dnb", "ps", w=8.0, nf=2),
      p("MPSW2", "vbuf", "dnd", "ps", w=8.0, nf=2),
      # high-range slice gates: follow the bias (hi = 1) or parked off (hi = 0)
      n("MHN1", "vbnh", "hi", "vbncp", w=4.0),
      p("MHN2", "vbnh", "hib", "vbncp", w=8.0, nf=2),
      n("MHN3", "vbnh", "hib", "vss", w=1.0),
      n("MHP1", "vbph", "hi", "vbpcp", w=4.0),
      p("MHP2", "vbph", "hib", "vbpcp", w=8.0, nf=2),
      p("MHP3", "vbph", "hi", "vdd", w=2.0),
      # offset sink (cpoff1:0)
      n("MNO0", "no0", "vbncp", "vss", w=1.2, l=8.0),
      n("MNOSW0", "vcp", "cpoff0", "no0", w=1.0),
      n("MNO1", "no1", "vbncp", "vss", w=2.4, l=8.0),
      n("MNOSW1", "vcp", "cpoff1", "no1", w=1.0),
      # unity gain buffer (5T OTA, NMOS input), tail ~ Icp
      n("MU1", "u1", "vcp", "ut", w=8.0, l=1.0, nf=2),
      n("MU2", "vbuf", "vbuf", "ut", w=8.0, l=1.0, nf=2),
      p("MPU1", "u1", "u1", "vdd", w=8.0, l=1.0, nf=2),
      p("MPU2", "vbuf", "u1", "vdd", w=8.0, l=1.0, nf=2),
      n("MUT", "ut", "vbncp", "vss", w=2 * CP["wn"], l=CP["l"], nf=2),
      n("MUTH", "ut", "vbnh", "vss", w=CP["wn"] * CP["nhi"], l=CP["l"], nf=CP["nhi"]),
      ]
subckt("cp", ["vdd", "vss", "up", "dn", "hi", "vbncp", "vbpcp", "cpoff0", "cpoff1", "vcp"], d)

# ---------------------------------------------------------------------------
# Loop filter (referenced to VDD for supply rejection of the PMOS-controlled VCO).
#   vcp (charge-pump node): C2 to VDD, R1 to the C1 node r1m, R3 to vcv (VCO fine gates, C3).
#   R1: series string vcp - 5k - t0 - 5k - t1 - 10k - t2 - 20k - t3 - 40k - t4 - 80k - t5,
#       C1 (r1m) is connected to ONE tap t<k> by a transmission gate (rs<k>, one-hot from the
#       digital): R1 = 5k, 10k, 20k, 40k, 80k, 160k (+ ~0.3k switch).
#   R3: 20k, or bypassed by a transmission gate (r3byp = 1, ~0.3k): 3rd-order pole on / off.
#   Dual path (VCO coarse-load gates on vcc): dual = 1 -> vcc = r1m (C1 node: integral path
#   only, Kv of vcv halved), dual = 0 -> vcc = vcv (single path, full Kv on vcv).
#   Clamps (max frequency): source followers MCL (vcv) and MCL2 (r1m) from vclg; both are off
#   when clamp_dis = 1 (vclg = 0).
#   C1 = 48 x 0.5 pF, C2 = 1 x 0.5 pF, C3 = 0.2 pF (+ VCO fine gates) - analog/sim/loop_model.py
# MOS capacitors: PMOS in inversion, gate = node, S/D/B = VDD, drawn as 11.7 x 10 um unit
# fingers in a dedicated all-Nwell capacitor block.
# Resistors: ppolyf_u_1k segments in series, laid out over Nwell (bulk = vdd).
# ---------------------------------------------------------------------------
LF = dict(n_c1=48, n_c2=1, n_c3=1, cu_w=11.7, cu_l=10.0, c3_l=4.0,
          r1_taps=[5.0, 5.0, 10.0, 20.0, 40.0, 80.0],   # kOhm between successive taps
          r3=20.0)
R1_SEG = {5.0: (1, 5.0), 10.0: (1, 10.0), 20.0: (2, 10.0), 40.0: (2, 20.0), 80.0: (4, 20.0)}  # n x l(um)


def rchain(name, a, b, nseg, l):
    nodes = [a] + [f"{name.lower()}_{k}" for k in range(1, nseg)] + [b]
    return [r(f"{name}{k}", nodes[k], nodes[k + 1], "vdd", w=1.0, l=l) for k in range(nseg)]


def tgate(name, a, b, en, enb, wn=2.0, wp=4.0):
    return [n(name + "n", a, en, b, w=wn), p(name + "p", a, enb, b, w=wp, nf=max(1, round(wp / 4)))]


d = []
prev = "vcp"
for k, rk in enumerate(LF["r1_taps"]):
    nseg, l = R1_SEG[rk]
    d += rchain(f"R1{k}", prev, f"t{k}", nseg, l)
    prev = f"t{k}"
    d += inv(f"XS{k}", f"rs{k}", f"rsb{k}", 1.0, 0.5)
    d += tgate(f"MT{k}", f"t{k}", "r1m", f"rs{k}", f"rsb{k}", wn=4.0, wp=8.0)
d += rchain("R3", "vcp", "vcv", 2, LF["r3"] / 2)
d += inv("XR3", "r3byp", "r3bb", 1.0, 0.5)
d += tgate("MR3", "vcp", "vcv", "r3byp", "r3bb", wn=4.0, wp=8.0)
d += inv("XDP", "dual", "dualb", 1.0, 0.5)
d += tgate("MDA", "vcc", "r1m", "dual", "dualb", wn=4.0, wp=8.0)     # dual path
d += tgate("MDB", "vcc", "vcv", "dualb", "dual", wn=4.0, wp=8.0)     # single path
# arrays of identical unit capacitors (m = number of unit fingers)
d.append(p("MC1", "vdd", "r1m", "vdd", w=LF["cu_w"], l=LF["cu_l"], m=LF["n_c1"], auto_nf=False))
d.append(p("MC2", "vdd", "vcp", "vdd", w=LF["cu_w"], l=LF["cu_l"], m=LF["n_c2"], auto_nf=False))
d.append(p("MC3", "vdd", "vcv", "vdd", w=LF["cu_w"], l=LF["c3_l"], m=LF["n_c3"], auto_nf=False))
d += [p("MRSTA", "vcp", "en", "vdd", w=2.0), p("MRSTB", "vcv", "en", "vdd", w=2.0),
      p("MRSTC", "r1m", "en", "vdd", w=2.0),
      n("MCL", "vdd", "vclg", "vcv", w=4.0, l=1.0),          # Vc lower clamps (max frequency)
      n("MCL2", "vdd", "vclg", "r1m", w=8.0, l=1.0, nf=2)]
subckt("lf", ["vdd", "vss", "en", "vclg", "rs0", "rs1", "rs2", "rs3", "rs4", "rs5", "r3byp", "dual",
              "vcp", "vcv", "vcc"], d)

# ---------------------------------------------------------------------------
# Divide-by-2 between the D2S and the CKV output: a TSPC (true single-phase
# clock) flip-flop with its inverted output fed back to D.  The digital
# prescaler then only sees f_vco/2 at ~50 % duty.
#   stage 1 (p-latch, transparent while ck=0): x = ~qb
#   stage 2 (precharged high while ck=0, evaluates on ck=1): y = ~x
#   stage 3 (n-latch, transparent while ck=1): qb = ~y   -> qb toggles every rising edge
# ---------------------------------------------------------------------------
DIV2 = dict(wp=3.0, wn=2.0, wb1p=2.0, wb1n=1.0, wb2p=6.0, wb2n=3.0)
d = [p("MP1", "a", "qb", "vdd", w=DIV2["wp"]), p("MP2", "x", "ck", "a", w=DIV2["wp"]),
     n("MN1", "x", "qb", "vss", w=DIV2["wn"]),
     p("MP3", "y", "ck", "vdd", w=DIV2["wp"]), n("MN2", "y", "x", "b", w=DIV2["wn"]),
     n("MN3", "b", "ck", "vss", w=DIV2["wn"]),
     p("MP4", "qb", "y", "vdd", w=DIV2["wp"]), n("MN4", "qb", "ck", "c", w=DIV2["wn"]),
     n("MN5", "c", "y", "vss", w=DIV2["wn"])]
d += inv("XB1", "qb", "o1", DIV2["wb1p"], DIV2["wb1n"])
d += inv("XB2", "o1", "out", DIV2["wb2p"], DIV2["wb2n"])
subckt("div2", ["vdd", "vss", "ck", "out"], d)

# ---------------------------------------------------------------------------
# Top: pll_analog
# ---------------------------------------------------------------------------
d = inv("XEN1", "pll_en", "enb", 2.0, 1.0) + inv("XEN2", "enb", "en", 2.0, 1.0)
# Supply decoupling: the layout fills every free row slot with vdd-vss MOS capacitors
# (NMOS gate=vdd in N rows, PMOS gate=vss in P rows).  analog/layout/pnr.py records
# their totals in decap.json so that LVS and the simulations include them.
_DCJ = os.path.join(os.path.dirname(os.path.abspath(__file__)), "decap.json")
DECAP = {}
if os.path.exists(_DCJ):
    with open(_DCJ) as f:
        DECAP = json.load(f)
for kind, mos, name, gate, rail in (("n", n, "DCN", "vdd", "vss"), ("p", p, "DCP", "vss", "vdd")):
    if DECAP.get(kind):
        dc = DECAP[kind]
        d.append(mos(name, rail, gate, rail, rail, w=dc["w"], l=dc["l"], nf=dc["nf"], auto_nf=False))
subckt("pll_analog",
       ["vdd", "vss", "up", "dn", "pll_en", "icp0", "icp1", "icp2", "icp3", "cpoff0", "cpoff1",
        "band0", "band1", "rs0", "rs1", "rs2", "rs3", "rs4", "rs5", "r3byp", "dual", "clamp_dis", "ckv"],
       d,
       insts=[
           ("XCPB", "cp_bias", dict(vdd="vdd", vss="vss", en="en", enb="enb", icp0="icp0", icp1="icp1", icp2="icp2",
                                     clamp_dis="clamp_dis", vbncp="vbncp", vbpcp="vbpcp", vclg="vclg")),
           ("XCP", "cp", dict(vdd="vdd", vss="vss", up="up", dn="dn", hi="icp3", vbncp="vbncp", vbpcp="vbpcp",
                              cpoff0="cpoff0", cpoff1="cpoff1", vcp="vcp")),
           ("XLF", "lf", dict(vdd="vdd", vss="vss", en="en", vclg="vclg", **{f"rs{k}": f"rs{k}" for k in range(6)},
                              r3byp="r3byp", dual="dual", vcp="vcp", vcv="vcv", vcc="vcc")),
           ("XVCO", "vco", dict(vdd="vdd", vss="vss", vc="vcv", vcc="vcc", b0="band0", b1="band1", enb="enb",
                                p0="p0", n0="n0", vbn="vbn")),
           ("XD2S", "d2s", dict(vdd="vdd", vss="vss", inp="p0", inn="n0", vc="vcc", enb="enb", out="ckf")),
           ("XDIV", "div2", dict(vdd="vdd", vss="vss", ck="ckf", out="ckv")),
       ])

ORDER = ["vco_dcell", "vco_bias", "vco", "d2s", "div2", "cp_bias", "cp", "lf", "pll_analog"]
