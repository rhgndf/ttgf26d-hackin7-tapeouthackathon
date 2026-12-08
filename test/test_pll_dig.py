# SPDX-FileCopyrightText: © 2026 Hackin7
# SPDX-License-Identifier: Apache-2.0
#
# Standalone unit test of the hackin7_pll_dig hard macro (fast digital part of the PLL)
# with an ideal ckv clock (ckv = f_vco / 2 in the real chip). Run with:
#   make -f Makefile.pll_dig

import random

import cocotb
from cocotb.clock import Clock
from cocotb.triggers import ClockCycles, FallingEdge, First, ReadOnly, RisingEdge, Timer, with_timeout
from cocotb.utils import get_sim_time

T_CKV_PS = 1000  # ideal 1 GHz ckv clock
T = T_CKV_PS
ckv_t0 = 0  # time of a ckv rising edge (set by reset(); ckv rises at ckv_t0 + n * T)


def now_ps():
    return int(get_sim_time(unit="ps"))


def n_ch(dut):
    """Number of implemented clock channels (parameter NCH of the clock generator)."""
    try:
        return int(dut.u_ckg.NCH.value)
    except Exception:  # pragma: no cover - simulator without parameter access
        return 4


def chan(dut, i):
    return dut.u_ckg.g_ch[i].g_on.u_ch


# ---------------------------------------------------------------------------
# Clock channel configuration
# ---------------------------------------------------------------------------
class ChCfg:
    """Per channel: (en, half, k, phase)."""

    def __init__(self, chans):
        self.ch = [tuple(c) for c in chans] + [(0, 0, 0, 0)] * (4 - len(chans))

    def apply(self, dut):
        en = half = k = ph = 0
        for i, (e, h, kk, p) in enumerate(self.ch):
            en |= (e & 1) << i
            half |= (h & 1) << i
            k |= (kk & 7) << (3 * i)
            ph |= (p & 0x7F) << (7 * i)
        dut.ch_en.value = en
        dut.ch_half.value = half
        dut.ch_k.value = k
        dut.ch_phase.value = ph

    def __repr__(self):
        return " ".join(f"CH{i}(en={e} half={h} K={k} PH={p})" for i, (e, h, k, p) in enumerate(self.ch))


def ch_period_ps(k):
    return (1 << k) * T


def ch_offset_ps(k, ph, half):
    """Expected delay of the rising edges: (PHASE mod 2^K) + HALF/2 ckv cycles."""
    return (ph % (1 << k)) * T + half * T // 2


async def sync(dut):
    """Toggle ch_sync at a deterministic point: the ckv falling edge after the ckv rising
    edge on which the clock generator's q became 1 (= an hck rising edge). Returns the
    time of the toggle (ps)."""
    for _ in range(4):
        await RisingEdge(dut.ckv)
        await ReadOnly()
        if int(dut.u_ckg.q.value) == 1:
            break
    await FallingEdge(dut.ckv)
    dut.ch_sync.value = 1 - int(dut.ch_sync.value)
    return now_ps()


class EdgeRec:
    """Records the rising / falling edge times of the 4 ch_out bits (exact times, also
    for the K = 0 outputs that are gated copies of ckv). Zero-width glitches would show
    up as a rise and a fall at the same time and are reported as an error."""

    def __init__(self, dut):
        self.dut = dut
        self.rise = [[] for _ in range(4)]
        self.fall = [[] for _ in range(4)]
        self.task = cocotb.start_soon(self._run())

    async def _run(self):
        prev = int(self.dut.ch_out.value)
        while True:
            await self.dut.ch_out.value_change
            v = int(self.dut.ch_out.value)
            t = now_ps()
            for i in range(4):
                b0, b1 = (prev >> i) & 1, (v >> i) & 1
                if b0 != b1:
                    (self.rise if b1 else self.fall)[i].append(t)
            prev = v

    def stop(self):
        self.task.cancel()
        for i in range(4):
            same = set(self.rise[i]) & set(self.fall[i])
            assert not same, f"CH{i}: zero-width glitch at {sorted(same)} ps"


class ToggleCounter:
    """Counts value changes of a list of (name, handle) signals."""

    def __init__(self, sigs):
        self.cnt = {name: 0 for name, _ in sigs}
        self.tasks = [cocotb.start_soon(self._run(name, h)) for name, h in sigs]

    async def _run(self, name, h):
        while True:
            await h.value_change
            self.cnt[name] += 1

    def stop(self):
        for t in self.tasks:
            t.cancel()
        return self.cnt


def chan_sigs(dut, i):
    c = chan(dut, i)
    return [(f"CH{i}.{n}", getattr(c, n)) for n in ("run", "o", "qs", "fa", "fb", "r", "rn")]


# ---------------------------------------------------------------------------
# Reset / feedback helpers
# ---------------------------------------------------------------------------
async def reset(dut, ch=None):
    dut.rst_n.value = 0
    dut.ref_clk.value = 0
    dut.n_int.value = 20
    dut.n_frac.value = 0
    dut.sdm_order.value = 0
    dut.sdm_dither.value = 0
    dut.cfg_toggle.value = 0
    dut.force_up.value = 0
    dut.force_dn.value = 0
    dut.ref_dbl.value = 0
    dut.pfd_dly.value = 0
    dut.ch_sync.value = 0
    dut.mon_en.value = 1
    (ch or ChCfg([(1, 0, 4, 0)])).apply(dut)  # CH0 = ckv / 16 (TT reset default)
    global ckv_t0
    ckv_t0 = now_ps()
    cocotb.start_soon(Clock(dut.ckv, T_CKV_PS, unit="ps").start())
    await ClockCycles(dut.ckv, 10)
    dut.rst_n.value = 1
    await ClockCycles(dut.ckv, 200)


async def set_cfg(dut, n_int, frac=0, order=0, dither=0, settle_frames=8):
    dut.n_int.value = n_int
    dut.n_frac.value = frac
    dut.sdm_order.value = order
    dut.sdm_dither.value = dither
    dut.cfg_toggle.value = 1 - int(dut.cfg_toggle.value)
    # toggle resync (3 frames) + load + next frame
    for _ in range(settle_frames):
        await RisingEdge(dut.fb_rt)


async def fb_periods(dut, k):
    """Return k consecutive periods of the retimed FB, in ckv cycles."""
    await RisingEdge(dut.fb_rt)
    t0 = now_ps()
    res = []
    for _ in range(k):
        await RisingEdge(dut.fb_rt)
        t1 = now_ps()
        dt = t1 - t0
        assert dt % T_CKV_PS == 0, f"FB edge not aligned to ckv: {dt} ps"
        res.append(dt // T_CKV_PS)
        t0 = t1
    return res


async def mon_period(sig):
    await RisingEdge(sig)
    t0 = now_ps()
    await RisingEdge(sig)
    return now_ps() - t0


async def check_frame_prescaler(dut, n):
    """Check one feedback frame cycle by cycle: P = N >> 1 prescaler cycles; MC = S = N & 1
    in cycle 0 only, which makes cycle 1 a /3 cycle; all other cycles are /2."""
    p, s = n >> 1, n & 1
    # find a frame start (first = 1 right after a PRE rising edge)
    while True:
        await RisingEdge(dut.pre)
        await ReadOnly()
        if int(dut.u_swc.first.value) == 1:
            break
    cycles = []  # (length, mc launched at the start of the cycle)
    t0 = now_ps()
    mc = int(dut.u_swc.mc.value)
    while True:
        await RisingEdge(dut.pre)
        t1 = now_ps()
        cycles.append(((t1 - t0) // T_CKV_PS, mc))
        t0 = t1
        await ReadOnly()
        mc = int(dut.u_swc.mc.value)
        if int(dut.u_swc.first.value) == 1:
            break
    assert len(cycles) == p, f"N={n}: {len(cycles)} PRE cycles, expected P={p}"
    for i, (ln, m) in enumerate(cycles):
        assert m == (s if i == 0 else 0), f"N={n}: MC wrong in PRE cycle {i}: {cycles}"
        assert ln == (2 + s if i == 1 else 2), f"N={n}: PRE cycle {i} length {ln}: {cycles}"
    assert sum(c[0] for c in cycles) == n
    await FallingEdge(dut.ckv)  # leave the ReadOnly phase


# ---------------------------------------------------------------------------
# Feedback divider / SDM / PFD
# ---------------------------------------------------------------------------
@cocotb.test()
async def test_integer_n_sweep(dut):
    """Integer-N: every N = 4..255 gives FB period N (ckv cycles); prescaler P/S/MC correct.
    N < 4 is out of range (not clamped): the P counter wraps, and the next valid N recovers."""
    await reset(dut)
    for n in range(4, 256):
        await set_cfg(dut, n, settle_frames=6)
        per = await fb_periods(dut, 3)
        assert per == [n, n, n], f"N={n}: FB periods {per}"
        await check_frame_prescaler(dut, n)
    for n in (0, 1, 2, 3):
        await set_cfg(dut, n, settle_frames=4)
        per = await fb_periods(dut, 2)
        dut._log.info(f"out-of-range N={n}: FB periods {per} (wrapped P counter)")
        await set_cfg(dut, 9, settle_frames=6)
        assert await fb_periods(dut, 3) == [9, 9, 9], f"no recovery after N={n}"
    dut._log.info("integer-N sweep 4..255 OK")


@cocotb.test()
async def test_fractional_average(dut):
    """Fractional-N: average division ratio = n_int + n_frac/2^16 for several orders
    (with dither the modulator input is n_frac | 1)."""
    await reset(dut)
    cases = [
        # n_int, frac (float), order, dither
        (15, 0.25, 3, 0),
        (15, 0.25, 1, 0),
        (10, 0.5, 2, 0),
        (7, 0.5, 3, 0),
        (23, 0.123456, 3, 0),
        (50, 0.999, 3, 1),
        (8, 0.01, 3, 1),
        (32, 0.75, 2, 1),
        (12, 0.333333, 1, 0),
    ]
    rng = {1: (0, 1), 2: (-1, 2), 3: (-3, 4)}
    k = 2000
    for n_int, f, order, dither in cases:
        frac = int(round(f * (1 << 16)))
        await set_cfg(dut, n_int, frac, order, dither, settle_frames=10)
        per = await fb_periods(dut, k)
        total = sum(per)
        ideal = k * (n_int + (frac | dither) / (1 << 16))
        err = total - ideal
        lo, hi = rng[order]
        dut._log.info(
            f"N={n_int}+{f} order={order} dither={dither}: mean={total / k:.6f} "
            f"err={err:+.2f} cycles over {k} frames, N_k in [{min(per)},{max(per)}]"
        )
        assert abs(err) <= 8, f"average ratio error too large: {err}"
        assert n_int + lo <= min(per) and max(per) <= n_int + hi, "SDM output range"
        if order == 3:
            assert max(per) - min(per) >= 3, "MASH-1-1-1 should produce multiple values"


async def overlaps(dut, k):
    """Widths (ps) of the next k intervals in which up and dn are both high (the PFD reset
    pulse: nand2 -> [pfd_dly taps] -> nor2 -> nor2 -> RN -> Q of the PFD flops)."""
    res = []
    while len(res) < k:
        await First(RisingEdge(dut.up), RisingEdge(dut.dn))
        await ReadOnly()
        if int(dut.up.value) and int(dut.dn.value):
            t0 = now_ps()
            await First(FallingEdge(dut.up), FallingEdge(dut.dn))
            res.append(now_ps() - t0)
        await Timer(1, unit="ps")
    return res


async def pulse_widths(sig, k):
    res = []
    for _ in range(k):
        await RisingEdge(sig)
        t0 = now_ps()
        await FallingEdge(sig)
        res.append(now_ps() - t0)
    return res


@cocotb.test()
async def test_pfd(dut):
    """PFD (standard-cell gates): up/dn pulse width follows the ref/fb phase error in both
    directions; up and dn overlap once per period for the reset delay only, and the
    overlap grows with pfd_dly (0..3)."""
    await reset(dut)
    n = 40  # FB = 25 MHz
    await set_cfg(dut, n)
    for step, lead in ((-50, dut.up), (+50, dut.dn)):
        # reference faster (slower) than FB: phase error grows -> up (dn) pulses widen
        clk = cocotb.start_soon(Clock(dut.ref_clk, n * T_CKV_PS + step, unit="ps").start())
        await Timer(200, unit="ns")
        widths = await pulse_widths(lead, 20)
        diffs = [b - a for a, b in zip(widths, widths[1:])]
        # phase error changes by 50 ps per reference period (wrap-around allowed once)
        assert sum(1 for x in diffs if abs(x - 50) <= 2) >= len(diffs) - 2, f"{lead._name} widths {widths}"
        ovs = []
        for d in range(4):
            dut.pfd_dly.value = d
            await Timer(100, unit="ns")
            ov = await overlaps(dut, 8)
            assert max(ov) - min(ov) <= 2, f"pfd_dly={d}: overlap not constant {ov} ps"
            ovs.append(ov[0])
        dut.pfd_dly.value = 0
        # reset delay of the gates (typical corner): ~0.5 ns at pfd_dly = 0, each step longer
        assert 250 <= ovs[0] <= 900, f"overlap {ovs} ps"
        assert all(b - a >= 80 for a, b in zip(ovs, ovs[1:])), f"overlap vs pfd_dly {ovs} ps"
        dut._log.info(f"ref {'leads' if step < 0 else 'lags'}: {lead._name} pulses widen by 50 ps per "
                      f"period, up/dn overlap for pfd_dly 0..3: {ovs} ps")
        clk.kill()
        dut.ref_clk.value = 0
        await Timer(200, unit="ns")


@cocotb.test()
async def test_ref_doubler(dut):
    """ref_dbl = 1: the up flop is clocked on both edges of ref_clk, so a reference at half
    the FB frequency is in lock (no frequency error: up/dn widths stay constant and both
    flops fire once per FB period). With ref_dbl = 0 the same reference is too slow and
    dn pulses dominate. A ref_clk duty-cycle error shows up as alternating phase errors."""
    await reset(dut)
    n = 20  # FB = 50 MHz
    await set_cfg(dut, n)
    tref = 2 * n * T_CKV_PS  # 25 MHz reference
    clk = cocotb.start_soon(Clock(dut.ref_clk, tref, unit="ps").start())
    await Timer(500, unit="ns")
    # ref_dbl = 0: f_ref = f_fb / 2 -> dn high most of the time
    t0 = now_ps()
    hi = 0
    for _ in range(400):
        await Timer(97, unit="ps")
        hi += int(dut.dn.value) - int(dut.up.value)
    assert hi > 200, f"ref_dbl=0: dn should dominate ({hi})"
    dut.ref_dbl.value = 1
    await Timer(500, unit="ns")
    cnt = ToggleCounter([("up", dut.up), ("dn", dut.dn)])
    t0 = now_ps()
    wu = await pulse_widths(dut.up, 16)
    wd = await pulse_widths(dut.dn, 16)
    c = cnt.stop()
    nper = (now_ps() - t0) / (n * T_CKV_PS)
    # the up and dn flops each fire once per FB period
    assert abs(c["up"] / 2 - c["dn"] / 2) <= 2 and abs(c["up"] / 2 - nper) <= 3, f"{c} in {nper:.1f} periods"
    # in lock: no drift (constant widths); the 50 % duty Clock gives equal spacing
    assert max(wu) - min(wu) <= 2 and max(wd) - min(wd) <= 2, f"up {wu} dn {wd}"
    dut._log.info(f"ref_dbl=1, f_ref = f_fb/2: up {wu[0]} ps, dn {wd[0]} ps every FB period")
    clk.kill()
    # 45 % duty: the PFD events from the falling edges move by 0.05 T_ref = 2 ns relative
    # to those from the rising edges -> the up-vs-dn edge offset alternates by 2 ns
    async def ref45():
        while True:
            dut.ref_clk.value = 1
            await Timer(tref * 45 // 100, unit="ps")
            dut.ref_clk.value = 0
            await Timer(tref * 55 // 100, unit="ps")

    async def rises(sig, k, out):
        for _ in range(k):
            await RisingEdge(sig)
            out.append(now_ps())

    clk = cocotb.start_soon(ref45())
    await Timer(500, unit="ns")
    tu, td = [], []
    ju = cocotb.start_soon(rises(dut.up, 12, tu))
    await rises(dut.dn, 14, td)
    await ju
    err = [u - min(td, key=lambda d: abs(d - u)) for u in tu]
    swing = max(err) - min(err)
    assert abs(swing - tref * 5 // 100) <= 100, f"up-dn offsets {err} ps"
    dut._log.info(f"ref_dbl=1, 45 % duty: phase error alternates by {swing} ps")
    clk.kill()
    dut.ref_clk.value = 0
    dut.ref_dbl.value = 0


@cocotb.test()
async def test_dmp_self_start(dut):
    """DMP: from each of the 8 states of its flops (a, b, c) the prescaler falls back into
    the /2 (/3) cycle within a few ckv cycles."""
    await reset(dut)
    await set_cfg(dut, 23)  # S = 1: one /3 cycle in every frame
    dmp = dut.u_dmp
    for st in range(8):
        await FallingEdge(dut.ckv)
        dmp.a.value = st & 1
        dmp.b.value = (st >> 1) & 1
        dmp.c.value = (st >> 2) & 1
        await ReadOnly()
        forced = [int(dmp.a.value), int(dmp.b.value), int(dmp.c.value)]
        assert forced == [(st >> i) & 1 for i in range(3)], "state not forced"
        await ClockCycles(dut.ckv, 4)
        assert not (int(dmp.a.value) and int(dmp.c.value)), f"illegal state after {st:03b}"
        assert await mon_period(dut.pre) // T_CKV_PS in (2, 3), f"PRE period wrong after start state {st:03b}"
    # the feedback division is exact again after the disturbances
    for _ in range(4):
        await RisingEdge(dut.fb_rt)
    assert await fb_periods(dut, 4) == [23] * 4


@cocotb.test()
async def test_force(dut):
    """Open-loop force: force_up -> up=1/dn=0, force_dn -> up=0/dn=1, both -> up=dn=0
    (static, PFD overridden, up/dn straight from the PFD flops); released -> PFD pulses
    again. Dividers keep running."""
    await reset(dut)
    n = 40
    await set_cfg(dut, n)
    cocotb.start_soon(Clock(dut.ref_clk, n * T_CKV_PS + 300, unit="ps").start())
    await Timer(500, unit="ns")
    for fu, fd, exp in ((1, 0, (1, 0)), (0, 1, (0, 1)), (1, 1, (0, 0))):
        dut.force_up.value = fu
        dut.force_dn.value = fd
        await Timer(3, unit="ns")
        for _ in range(500):  # 2 us at random sampling points
            await Timer(random.randint(1, 8000) + random.choice([137, 391, 613]), unit="ps")
            assert (int(dut.up.value), int(dut.dn.value)) == exp, f"force_up={fu} force_dn={fd}"
            assert (int(dut.up_mon.value), int(dut.dn_mon.value)) == exp, "up_mon / dn_mon"
        # dividers unaffected: FB period and ck_mon period exact
        assert await fb_periods(dut, 3) == [n] * 3
        assert await mon_period(dut.ck_mon) == 512 * T_CKV_PS
    # monitors off: up_mon / dn_mon static 0
    dut.force_dn.value = 0
    dut.mon_en.value = 0
    await Timer(3, unit="ns")
    assert (int(dut.up.value), int(dut.up_mon.value), int(dut.dn_mon.value)) == (1, 0, 0)
    dut.mon_en.value = 1
    dut.force_up.value = 0
    # PFD active again: ref slower than FB -> dn pulses (also on dn_mon)
    for _ in range(3):
        await with_timeout(RisingEdge(dut.dn_mon), 200, "ns")
        await with_timeout(FallingEdge(dut.dn_mon), 200, "ns")


# ---------------------------------------------------------------------------
# Clock channels
# ---------------------------------------------------------------------------
@cocotb.test()
async def test_channel_division(dut):
    """Every channel and every K = 0..7: f_ch = f_ckv / 2^K with 50 % duty; edges on ckv
    rising edges (HALF = 0) or ckv falling edges (HALF = 1). Monitors: ck_mon = ckv / 512,
    fb_mon = FB / 2."""
    await reset(dut)
    nch = n_ch(dut)
    await set_cfg(dut, 37)
    for base in range(8):
        for half in (0, 1):
            cfg = ChCfg([(1, half, (base + 3 * i) % 8, random.randrange(128)) for i in range(nch)])
            cfg.apply(dut)
            await sync(dut)
            await ClockCycles(dut.ckv, 40)
            rec = EdgeRec(dut)
            await Timer(3 * 128 * T + 40 * T + 250, unit="ps")
            rec.stop()
            for i in range(nch):
                _, h, k, _ = cfg.ch[i]
                per, hi = ch_period_ps(k), ch_period_ps(k) // 2
                r, f = rec.rise[i], rec.fall[i]
                assert len(r) >= 3, f"CH{i} K={k}: only {len(r)} rising edges"
                assert all(b - a == per for a, b in zip(r, r[1:])), f"CH{i} K={k}: periods {r}"
                fa = [x for x in f if x > r[0]]
                assert all(b - a == hi for a, b in zip(r, fa)), f"CH{i} K={k}: duty (rise {r} fall {f})"
                assert all((x - ckv_t0) % T == h * T // 2 for x in r + f if k > 0), f"CH{i} K={k}: not ckv aligned"
                if k == 0:
                    assert (r[0] - ckv_t0) % T == h * T // 2, f"CH{i} K=0 HALF={h}: wrong edge"
        dut._log.info(f"K = {[(base + 3 * i) % 8 for i in range(nch)]}: periods / duty / alignment OK")
    assert await mon_period(dut.ck_mon) == 512 * T
    assert await mon_period(dut.fb_mon) == 2 * 37 * T


@cocotb.test()
async def test_channel_phase_sync(dut):
    """PHASE / HALF after SYNC: rising edges of channel i at t_sync + L + (PHASE_i mod 2^K_i)
    + HALF_i/2 ckv cycles (same constant L for all channels and K), exact periods, only the
    low K bits of PHASE matter, and the relative phases are the same after every SYNC."""
    await reset(dut)
    nch = n_ch(dut)
    await set_cfg(dut, 20)

    async def run_case(cfg, lat=None):
        """Apply cfg, SYNC, record; check the edges of all channels against the expected
        waveform from t_sync + L on. Returns (L in ps, edges relative to t_sync)."""
        cfg.apply(dut)
        await ClockCycles(dut.ckv, 20)  # disabled channels settle (static, low)
        t_sync = await sync(dut)
        rec = EdgeRec(dut)
        t_end = t_sync + 30 * T + 3 * 128 * T + 250
        await Timer(t_end - now_ps(), unit="ps")
        rec.stop()
        if lat is None:
            # reference: CH0 enabled at this SYNC (was disabled), K = 7, PHASE = 0
            lat = rec.rise[0][0] - t_sync
        a = t_sync + lat  # anchor: from here on all outputs follow the new settings
        rel = []
        for i in range(4):
            e, h, k, p = cfg.ch[i] if i < nch else (0, 0, 0, 0)
            rises = [x for x in rec.rise[i] if x >= a]
            falls = [x for x in rec.fall[i] if x >= a]
            if not e:
                assert not rec.rise[i] and not rec.fall[i], f"CH{i} disabled but toggles"
                assert int(dut.ch_out.value) >> i & 1 == 0, f"CH{i} disabled but high"
                rel.append(None)
                continue
            per = ch_period_ps(k)
            off = ch_offset_ps(k, p, h)
            exp_r = list(range(a + off, t_end, per))
            exp_f = [x for x in range(a + off + per // 2 - per, t_end, per) if x >= a]
            assert rises == exp_r, (
                f"CH{i} K={k} PH={p} HALF={h}: rising edges (rel. to anchor) "
                f"{[(x - a) / T for x in rises[:6]]} expected {[(x - a) / T for x in exp_r[:6]]}"
            )
            assert falls == exp_f, f"CH{i} K={k} PH={p} HALF={h}: falling edges"
            rel.append([x - t_sync for x in rises])
        return lat, rel

    # reference case, CH0 starts from the disabled state
    ChCfg([(0, 0, 7, 0)]).apply(dut)
    await ClockCycles(dut.ckv, 20)
    ref_cfg = ChCfg([(1, 0, 7, 0), (1, 1, 7, 1), (1, 0, 7, 37), (1, 1, 7, 127)][:nch])
    lat, ref_rel = await run_case(ref_cfg)
    dut._log.info(f"SYNC -> first rising edge latency L = {lat / T} ckv cycles")
    assert 8 * T <= lat <= 20 * T, f"unexpected SYNC latency {lat / T}"

    cases = [
        ChCfg([(1, 0, 7, 0), (1, 0, 3, 5), (1, 1, 2, 6), (1, 0, 1, 1)]),
        ChCfg([(1, 0, 6, 0), (1, 0, 5, 100), (1, 1, 4, 15), (1, 1, 0, 0)]),
        ChCfg([(1, 0, 3, 0x7D), (1, 0, 3, 5), (1, 1, 3, 0x45), (0, 0, 3, 5)]),  # PHASE bits >= K ignored
        ChCfg([(1, 0, 0, 0), (1, 1, 1, 0), (1, 0, 1, 1), (1, 1, 6, 63)]),
        ChCfg([(1, 0, 2, 0), (1, 0, 2, 1), (1, 0, 2, 2), (1, 0, 2, 3)]),  # quadrature
    ]
    for _ in range(6):
        cases.append(
            ChCfg([(random.randrange(4) > 0, random.randrange(2), random.randrange(8), random.randrange(128))
                   for _ in range(4)])
        )
    for cfg in cases:
        cfg.ch = [c if i < nch else (0, 0, 0, 0) for i, c in enumerate(cfg.ch)]
        await run_case(cfg, lat)
        dut._log.info(f"OK: {cfg}")

    # repeatability: the reference case again gives the same edges relative to SYNC
    _, rel2 = await run_case(ref_cfg, lat)
    assert rel2 == ref_rel, "relative phases not repeatable after SYNC"
    dut._log.info("phase offsets after SYNC exact and repeatable")


@cocotb.test()
async def test_channel_disable_static(dut):
    """EN = 0: channel counter / output stage held static, output low (also across a
    SYNC); EN 0 -> 1 only starts the channel at the next SYNC. All channels off and
    mon_en = 0: the whole clock generator (hck, timebase) and the monitors are static."""
    await reset(dut)
    nch = n_ch(dut)
    on = ChCfg([(1, 0, 3, 0), (1, 0, 0, 0), (1, 1, 2, 1), (1, 0, 5, 9)][:nch])
    on.apply(dut)
    await sync(dut)
    await ClockCycles(dut.ckv, 50)

    # disable CH1 (K = 0: gated ckv) and CH3 at once, without SYNC
    off = [1, 3] if nch > 3 else [1]
    ChCfg([(0,) + c[1:] if i in off else c for i, c in enumerate(on.ch)]).apply(dut)
    await ClockCycles(dut.ckv, 10)
    sigs = [s for i in off for s in chan_sigs(dut, i)]
    tc = ToggleCounter(sigs + [("ch_out", dut.ch_out)])
    rec = EdgeRec(dut)
    await ClockCycles(dut.ckv, 300)
    await sync(dut)  # a SYNC does not start a disabled channel
    await ClockCycles(dut.ckv, 300)
    rec.stop()
    cnt = tc.stop()
    for i in off:
        assert not rec.rise[i] and not rec.fall[i], f"CH{i} disabled but output toggles"
        assert (int(dut.ch_out.value) >> i) & 1 == 0, f"CH{i} disabled but output high"
        bad = {n: c for n, c in cnt.items() if n.startswith(f"CH{i}.") and c}
        assert not bad, f"CH{i} disabled but internal flops toggle: {bad}"
    for i in range(nch):
        if i not in off:
            assert len(rec.rise[i]) > 10, f"CH{i} should still run"
    dut._log.info(f"disabled channels {off}: output low, no internal toggles")

    # EN 0 -> 1 is applied at the next SYNC only
    on.apply(dut)
    tc = ToggleCounter(sigs)
    await ClockCycles(dut.ckv, 200)
    assert not any(tc.stop().values()), "channel started without SYNC"
    await sync(dut)
    await ClockCycles(dut.ckv, 100)
    assert int(chan(dut, off[0]).run.value) == 1, "channel not started by SYNC"

    # mon_en = 0 with channels running: monitors static, channels unaffected
    dut.mon_en.value = 0
    await ClockCycles(dut.ckv, 20)
    tc = ToggleCounter([("ck_mon", dut.ck_mon), ("fb_mon", dut.fb_mon), ("tm", dut.u_ckg.tm)])
    rec = EdgeRec(dut)
    await ClockCycles(dut.ckv, 2000)
    rec.stop()
    cnt = tc.stop()
    assert not any(cnt.values()), f"monitors toggle with mon_en = 0: {cnt}"
    assert all(len(rec.rise[i]) > 10 for i in range(nch)), "channels stopped by mon_en = 0"

    # everything off: the clock generator does not toggle at all
    ChCfg([]).apply(dut)
    await ClockCycles(dut.ckv, 20)
    u = dut.u_ckg
    gen = [("q", u.q), ("qn", u.qn), ("hck", u.hck), ("t", u.t), ("ld", u.ld), ("tm", u.tm),
           ("ch_out", dut.ch_out), ("ck_mon", dut.ck_mon), ("fb_mon", dut.fb_mon)]
    gen += [s for i in range(nch) for s in chan_sigs(dut, i)]
    tc = ToggleCounter(gen)
    await ClockCycles(dut.ckv, 1000)
    await sync(dut)
    await ClockCycles(dut.ckv, 200)
    cnt = tc.stop()
    assert not any(cnt.values()), f"clock generator not static with all channels off: {cnt}"
    assert int(dut.ch_out.value) == 0
    dut._log.info("all channels + monitors off: clock generator fully static")

    # and it restarts cleanly (reference CH0 = ckv / 16); the channels that stay disabled
    # do not see a single toggle (no stale state from the stop)
    tc = ToggleCounter([s for i in range(1, nch) for s in chan_sigs(dut, i)])
    dut.mon_en.value = 1
    ChCfg([(1, 0, 4, 0)]).apply(dut)
    await ClockCycles(dut.ckv, 10)
    await sync(dut)
    await ClockCycles(dut.ckv, 40)
    rec = EdgeRec(dut)
    await ClockCycles(dut.ckv, 100)
    rec.stop()
    cnt = tc.stop()
    assert not any(cnt.values()), f"disabled channels toggle at the restart: {cnt}"
    r = rec.rise[0]
    assert len(r) >= 5 and all(b - a == 16 * T for a, b in zip(r, r[1:])), f"restart: {r}"
    assert not any(rec.rise[1:]), "disabled channel output toggles after the restart"
    assert await mon_period(dut.ck_mon) == 512 * T
