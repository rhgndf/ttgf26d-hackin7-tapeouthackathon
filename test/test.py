# SPDX-FileCopyrightText: © 2026 Hackin7
# SPDX-License-Identifier: Apache-2.0
#
# System tests of the fractional-N PLL: TT top + pll_dig (RTL, or its netlist with GATES=yes;
# the PFD is built from standard-cell models either way) + pll_analog behavioral model.
#   f_vco = 2 * f_ref * N   (pll_analog divides the VCO by 2: ckv = f_vco / 2)

import os
import re

import cocotb
from cocotb.clock import Clock
from cocotb.handle import Force, Release
from cocotb.triggers import ClockCycles, ReadOnly, RisingEdge, Timer, with_timeout
from cocotb.utils import get_sim_time

I2C_BASE = 0x30  # address = 0x30 | {A1, A0}, A1/A0 = ui[7:6]

# register map
R_CTRL, R_NINT, R_FRAC0, R_FRAC1, R_LOOP_A, R_LOOP_B = 0x00, 0x01, 0x02, 0x03, 0x04, 0x05
R_GATE, R_TOL, R_FCNT, R_STATUS, R_CFG2, R_ID = 0x06, 0x07, 0x08, 0x0C, 0x0D, 0x0F
R_CH_CFG = (0x10, 0x12, 0x14, 0x16)  # CHn_CFG   {EN, HALF, K[2:0]}
R_CH_PH = (0x11, 0x13, 0x15, 0x17)  # CHn_PHASE  PHASE[6:0]
R_CLKCTRL = 0x18  # {UPDN_OUT, MON_EN, MULTI_OUT, SYNC}
CHIP_ID = 0xA7  # value of the read-only ID register

CTRL_PLL_EN, CTRL_I2C_MODE, CTRL_DITHER, CTRL_REF_DBL = 0x01, 0x02, 0x10, 0x20
CFG2_AUTO_RECOVER, CFG2_AUTOBAND, CFG2_FORCE_UP, CFG2_FORCE_DN = 0x04, 0x08, 0x10, 0x20
CH_EN, CH_HALF = 0x10, 0x08
CLK_SYNC, CLK_MULTI_OUT, CLK_MON_EN, CLK_UPDN_OUT = 0x01, 0x02, 0x04, 0x08
LOOPB_DUAL, LOOPB_CLAMP_DIS = 0x01, 0x20


def loop_a(icp, r1sel, r3byp=1):
    """LOOP_A = {R3_BYP, R1SEL[2:0], ICP[3:0]}"""
    return (r3byp << 7) | ((r1sel & 7) << 4) | (icp & 15)


def loop_b(dual=0, cp_offset=0, pfd_dly=0, clamp_dis=0):
    """LOOP_B = {CLAMP_DIS, PFD_DLY[1:0], CP_OFFSET[1:0], DUAL}"""
    return (clamp_dis << 5) | ((pfd_dly & 3) << 3) | ((cp_offset & 3) << 1) | dual


# pin-mode loop presets (uio[3:2]) = LOOP_A values; preset 0 is also the reset value
PRESET = {0: loop_a(11, 1), 1: loop_a(15, 0), 2: loop_a(7, 3), 3: loop_a(3, 4)}


def model_params():
    """Numbers of the analog model (pll_analog_params.vh, made by gen_analog_model.py from
    the post-layout VCO data): F_FORCE_UP_Bn, F_START_Bn, VSG_START_Bn, VSG_MAX, ..."""
    path = os.path.join(os.path.dirname(os.path.abspath(__file__)), "pll_analog_params.vh")
    txt = open(path).read()
    return {m[1]: float(m[2]) for m in re.finditer(r"localparam real (\w+)\s*=\s*([-+0-9.eE]+);", txt)}


MODEL = model_params()


def ctrl_order(order):
    return (order & 3) << 2


def now_ns():
    return get_sim_time(unit="ns")


class Pins:
    """Input pins: ui[5:0] = N_INT (pin mode), ui[7:6] = I2C address A1/A0,
    uio[3:2] = loop preset, uio[6:4] = CH0 K, uio[7] = REF_DBL (pin mode), uio[1:0] = SCL/SDA."""

    def __init__(self, dut):
        self.dut = dut
        self.n = 0
        self.addr = 0
        self.preset = 0
        self.k = 0
        self.dbl = 0
        self.scl = 1
        self.sda = 1

    def apply(self):
        self.dut.ui_in.value = ((self.addr & 3) << 6) | (self.n & 0x3F)
        self.dut.uio_in.value = (
            (self.dbl << 7) | ((self.k & 7) << 4) | ((self.preset & 3) << 2) | (self.scl << 1) | self.sda
        )


class I2CMaster:
    """Bit-banged I2C master on uio[1] (SCL) / uio[0] (SDA, open drain via tb.sda_line)."""

    def __init__(self, dut, pins, freq_hz=1_000_000, addr=None):
        self.dut = dut
        self.pins = pins
        self.q = 1e9 / freq_hz / 4  # quarter period, ns
        self.addr = addr  # None: follow the address pins

    @property
    def a(self):
        return I2C_BASE | self.pins.addr if self.addr is None else self.addr

    async def _wait(self, quarters=1):
        await Timer(self.q * quarters, unit="ns", round_mode="round")

    def _set(self, scl=None, sda=None):
        if scl is not None:
            self.pins.scl = scl
        if sda is not None:
            self.pins.sda = sda
        self.pins.apply()

    async def start(self):
        self._set(sda=1)
        await self._wait()
        self._set(scl=1)
        await self._wait(2)
        self._set(sda=0)
        await self._wait(2)
        self._set(scl=0)
        await self._wait()

    async def stop(self):
        self._set(sda=0)
        await self._wait()
        self._set(scl=1)
        await self._wait(2)
        self._set(sda=1)
        await self._wait(4)

    async def _bit(self, b):
        """Clock one bit (SCL low on entry/exit); returns the sampled line."""
        self._set(sda=b)
        await self._wait()
        self._set(scl=1)
        await self._wait()
        v = int(self.dut.sda_line.value)
        await self._wait()
        self._set(scl=0)
        await self._wait()
        return v

    async def write_byte(self, byte):
        for i in range(7, -1, -1):
            await self._bit((byte >> i) & 1)
        return await self._bit(1) == 0  # ACK

    async def read_byte(self, ack):
        v = 0
        for _ in range(8):
            v = (v << 1) | await self._bit(1)
        await self._bit(0 if ack else 1)
        return v

    async def write_regs(self, reg, data):
        await self.start()
        assert await self.write_byte(self.a << 1), "no ACK on address (write)"
        assert await self.write_byte(reg), "no ACK on register pointer"
        for d in data:
            assert await self.write_byte(d), "no ACK on data"
        await self.stop()

    async def read_regs(self, reg, n):
        await self.start()
        assert await self.write_byte(self.a << 1), "no ACK on address (write)"
        assert await self.write_byte(reg), "no ACK on register pointer"
        await self.start()  # repeated START
        assert await self.write_byte((self.a << 1) | 1), "no ACK on address (read)"
        res = [await self.read_byte(ack=(i < n - 1)) for i in range(n)]
        await self.stop()
        return res

    async def read_reg(self, reg):
        return (await self.read_regs(reg, 1))[0]

    async def probe(self, a, read=False):
        """Address-only transfer; returns True if the address byte was ACKed."""
        await self.start()
        ack = await self.write_byte((a << 1) | int(read))
        await self.stop()
        return ack


async def setup(dut, n=16, addr=0, preset=0, k=3, clk_ns=40, dbl=0):
    """Start the reference clock, set pins and reset. Defaults: N=16, I2C 0x30, loop preset 0
    (f_pfd 18-35 MHz), CH0 K=3."""
    pins = Pins(dut)
    pins.n, pins.addr, pins.preset, pins.k, pins.dbl = n, addr, preset, k, dbl
    cocotb.start_soon(Clock(dut.clk, clk_ns, unit="ns").start())
    dut.ena.value = 1
    pins.apply()
    dut.rst_n.value = 0
    await ClockCycles(dut.clk, 10)
    dut.rst_n.value = 1
    await ClockCycles(dut.clk, 5)
    return pins, I2CMaster(dut, pins)


async def wait_lock(dut, timeout_us):
    t0 = now_ns()
    while int(dut.lock.value) != 1:
        await Timer(2, unit="us")
        assert now_ns() - t0 < timeout_us * 1000, f"no lock within {timeout_us} us"
    dut._log.info(f"locked after {(now_ns() - t0) / 1000:.1f} us")


async def measure_freq(sig, n_periods, timeout_us=2000):
    """Average frequency [Hz] over n_periods rising-edge to rising-edge intervals."""

    async def _m():
        await RisingEdge(sig)
        t0 = get_sim_time(unit="ps")
        for _ in range(n_periods):
            await RisingEdge(sig)
        return n_periods / ((get_sim_time(unit="ps") - t0) * 1e-12)

    return await with_timeout(_m(), timeout_us, "us")


def check_freq(dut, name, f, f_exp, tol):
    err = f / f_exp - 1
    dut._log.info(f"{name}: {f / 1e6:.6f} MHz (expected {f_exp / 1e6:.6f} MHz, err {err * 1e6:+.0f} ppm)")
    assert abs(err) < tol, f"{name} frequency error {err * 100:.3f} % > {tol * 100} %"


async def read_fcnt(i2c):
    """FCNT = 256 * N, the measured divider ratio f_vco / (2 f_pfd) (8.8 fixed point)."""
    b = await i2c.read_regs(R_FCNT, 2)
    return b[0] | (b[1] << 8)


async def wait_window(dut, n=2):
    """Wait for n FCNT updates (used gate windows; uo[7] toggles once per window).
    upd_q (the lock-evaluation strobe) is a flip-flop, so the gate-level netlist keeps its name."""
    for _ in range(n):
        await with_timeout(RisingEdge(dut.user_project.upd_q), 2000, "us")


@cocotb.test()
async def test_pin_mode_integer_n(dut):
    """Pin mode, integer-N 16 @ 25 MHz -> f_vco = 800 MHz; outputs, lock, FCNT, pin change."""
    pins, i2c = await setup(dut, n=16, k=3)
    f_ref = 25e6
    # short FCNT window 2^10 (one count = 128 FCNT units) and TOL 32 (+-128 units);
    # register writes are immediate and the configuration stays in pin mode
    await i2c.write_regs(R_GATE, [0, 32])
    assert int(dut.uo_out.value) & 0x20 == 0, "i2c_mode must be 0 in pin mode"
    await wait_lock(dut, 400)

    f_vco = 2 * 16 * f_ref
    check_freq(dut, "ck_mon", await measure_freq(dut.ck_mon, 16), f_vco / 1024, 1e-3)
    check_freq(dut, "fb_mon", await measure_freq(dut.fb_mon, 100), f_ref / 2, 1e-3)
    check_freq(dut, "CH0", await measure_freq(dut.ch0, 200), f_vco / 16, 1e-3)
    check_freq(dut, "ref_mon", await measure_freq(dut.ref_mon, 20), f_ref / 2, 1e-6)

    st = await i2c.read_reg(R_STATUS)
    dut._log.info(f"STATUS = 0x{st:02x}")
    assert st & 0x01, "STATUS.lock"
    assert st & 0x02, "STATUS.fcnt_valid"
    assert not st & 0x04, "STATUS.i2c_mode"
    assert (st >> 4) & 3 == 1, "pin mode should lock in VCO band 1"
    fcnt = await read_fcnt(i2c)
    dut._log.info(f"FCNT = {fcnt} = {fcnt / 256:.3f} * 256 (expected N = 16)")
    assert abs(fcnt - 16 * 256) <= 128
    assert int(dut.uo_out.value) & 0x40, "fcnt_valid output"

    # the pin-controlled registers read back the pin configuration; I2C writes to them
    # are ignored in pin mode; the loop preset pins switch LOOP_A at once
    assert await i2c.read_regs(R_CTRL, 6) == [CTRL_PLL_EN, 16, 0, 0, PRESET[0], 0]
    await i2c.write_regs(R_NINT, [20])
    await i2c.write_regs(R_LOOP_A, [0x12, 0x3F])
    await i2c.write_regs(R_CTRL, [CTRL_PLL_EN | ctrl_order(3)])   # I2C_MODE = 0: ignored
    assert await i2c.read_regs(R_CTRL, 6) == [CTRL_PLL_EN, 16, 0, 0, PRESET[0], 0]
    assert await i2c.read_regs(R_CFG2, 1) == [0x0D]
    assert await i2c.read_regs(R_CH_CFG[0], 3) == [CH_EN | 3, 0, 0]
    pins.preset = 2
    pins.apply()
    await ClockCycles(dut.clk, 4)
    assert await i2c.read_reg(R_LOOP_A) == PRESET[2]
    assert int(dut.lock.value) == 1, "lock kept after a loop-preset change"
    pins.preset = 0
    pins.apply()

    # pin change -> new config applied (cfg_toggle), relock at N = 12 (600 MHz)
    pins.n = 12
    pins.apply()
    await Timer(12, unit="us")  # pin debounce (255 clk cycles)
    assert int(dut.lock.value) == 0, "lock must drop after a config change"
    await wait_lock(dut, 400)
    check_freq(dut, "ck_mon @N=12", await measure_freq(dut.ck_mon, 16), 2 * 12 * f_ref / 1024, 1e-3)


@cocotb.test()
async def test_i2c_registers_and_fractional(dut):
    """I2C address pins (0x30..0x33, NACK otherwise), register access (ID, burst, auto-increment,
    RO, raw fields without clamps); fractional N = 15.25 MASH-3 -> 762.5 MHz."""
    pins, i2c = await setup(dut, addr=0)
    # address 0x30 (A1 A0 = 00): ACK; other addresses NACK
    assert await i2c.probe(0x30), "0x30 must ACK"
    for a in (0x31, 0x33, 0x52, 0x10):
        assert not await i2c.probe(a), f"0x{a:02x} must NACK"
        assert not await i2c.probe(a, read=True), f"0x{a:02x} (read) must NACK"
    # register mode with the PLL off (fast simulation of the register checks)
    await i2c.write_regs(R_CTRL, [CTRL_I2C_MODE])
    assert await i2c.read_reg(R_ID) == CHIP_ID
    assert int(dut.uo_out.value) & 0x20, "i2c_mode output"
    # address pins 11 -> 0x33 (sampled continuously, the pin-mode N_INT pins are unaffected)
    pins.addr = 3
    pins.apply()
    await ClockCycles(dut.clk, 4)
    for a in (0x30, 0x31, 0x32):
        assert not await i2c.probe(a), f"0x{a:02x} must NACK with A1 A0 = 11"
    assert await i2c.probe(0x33), "0x33 must ACK"
    assert await i2c.read_reg(R_ID) == CHIP_ID
    pins.addr = 2
    pins.apply()
    await ClockCycles(dut.clk, 4)
    assert not await i2c.probe(0x33)
    assert await I2CMaster(dut, pins, addr=0x32).read_reg(R_ID) == CHIP_ID
    # standard (100 kHz) and fast mode (400 kHz)
    for f_scl in (100_000, 400_000):
        slow = I2CMaster(dut, pins, f_scl)
        await slow.write_regs(R_TOL, [0x5A])
        assert await slow.read_regs(R_GATE, 2) == [6, 0x5A], f"I2C @ {f_scl} Hz"
        assert await slow.read_reg(R_ID) == CHIP_ID
    await i2c.write_regs(R_TOL, [4])
    assert await i2c.read_regs(R_NINT, 7) == [16, 0, 0, PRESET[0], 0, 6, 4], "reset values"
    assert await i2c.read_reg(R_CFG2) == 0x0D, "CONFIG2 reset value"
    # clock channel registers, as loaded from the pins in pin mode: CH0 EN, K = uio[6:4] = 3;
    # CH1..CH3 off; CLKCTRL MON_EN = 1
    assert await i2c.read_regs(R_CH_CFG[0], 9) == [CH_EN | 3, 0, 0, 0, 0, 0, 0, 0, CLK_MON_EN], "channel values"

    # burst write with auto-increment + burst read back (LOOP_B is 6 bits wide)
    await i2c.write_regs(R_NINT, [0x55, 0x12, 0x34, 0x56, 0xFF])
    assert await i2c.read_regs(R_NINT, 5) == [0x55, 0x12, 0x34, 0x56, 0x3F]
    await i2c.write_regs(R_LOOP_A, [PRESET[0], 0])
    # channel registers: field widths, SYNC reads 0; then back to the reset values
    await i2c.write_regs(R_CH_CFG[0], [0xFF] * 8)
    await i2c.write_regs(R_CLKCTRL, [0xFE])
    nch = n_ch(dut)  # CH3 registers read 0 when only 3 channels are implemented
    assert await i2c.read_regs(R_CH_CFG[0], 9) == [0x1F, 0x7F] * nch + [0, 0] * (4 - nch) + [0x0E]
    await i2c.write_regs(R_CH_CFG[0], [0x14, 0, 0, 0, 0, 0, 0, 0, CLK_MON_EN])
    # single writes / reads
    await i2c.write_regs(R_TOL, [9])
    assert await i2c.read_reg(R_TOL) == 9
    # no range clamps: fields are stored raw (only masked to their width)
    for w, r in ((3, 3), (200, 200 & 7), (7, 7), (2, 2)):
        await i2c.write_regs(R_GATE, [w])
        assert await i2c.read_reg(R_GATE) == r
    for w in (0, 1, 255):
        await i2c.write_regs(R_NINT, [w])
        assert await i2c.read_reg(R_NINT) == w
    await i2c.write_regs(R_CFG2, [0xC0])
    assert await i2c.read_reg(R_CFG2) == 0x00
    await i2c.write_regs(R_CFG2, [0x0D])
    # read-only registers
    await i2c.write_regs(R_ID, [0x00])
    assert await i2c.read_reg(R_ID) == CHIP_ID
    # 0x0F -> 0x10 (CH0_CFG), pointer wraps 0x1F -> 0x00, unused addresses read 0
    assert await i2c.read_regs(R_ID, 2) == [CHIP_ID, 0x14]
    assert await i2c.read_regs(0x19, 8) == [0] * 7 + [CTRL_I2C_MODE]
    # STATUS: i2c_mode set, PLL off -> no lock
    st = await i2c.read_reg(R_STATUS)
    assert st & 0x05 == 0x04, f"STATUS 0x{st:02x}"

    # fractional N = 15.25, MASH-1-1-1, loop preset 0, CH0 K = 4 (reset value), gate 2^10, TOL 32
    f_ref = 25e6
    n = 15.25
    frac = int(0.25 * (1 << 16))
    await i2c.write_regs(R_GATE, [0, 32])
    await i2c.write_regs(R_NINT, [15, frac & 0xFF, frac >> 8, PRESET[0], 0])
    await i2c.write_regs(R_CTRL, [CTRL_PLL_EN | CTRL_I2C_MODE | ctrl_order(3)])
    await wait_lock(dut, 400)

    f_vco = 2 * n * f_ref
    f = await measure_freq(dut.ck_mon, 150)  # ~200 us window
    check_freq(dut, "ck_mon (avg f_vco/1024)", f, f_vco / 1024, 2e-3)
    dut._log.info(f"average f_vco = {f * 1024 / 1e6:.4f} MHz (ideal {f_vco / 1e6:.4f} MHz)")
    check_freq(dut, "CH0", await measure_freq(dut.ch0, 1000), f_vco / 32, 2e-3)

    fcnt = await read_fcnt(i2c)
    dut._log.info(f"FCNT = {fcnt} (expected {n * 256:.0f} +- 128 for G=10)")
    assert abs(fcnt - n * 256) <= 128
    st = await i2c.read_reg(R_STATUS)
    dut._log.info(f"STATUS = 0x{st:02x}")
    assert st & 0x07 == 0x07, "lock, fcnt_valid, i2c_mode"
    # registers read back the written values
    assert await i2c.read_regs(R_CTRL, 6) == [
        CTRL_PLL_EN | CTRL_I2C_MODE | ctrl_order(3), 15, frac & 0xFF, frac >> 8, PRESET[0], 0
    ]
    # finer FCNT resolution with a longer window: G=12 -> one count = 32 units
    await i2c.write_regs(R_GATE, [2])
    await wait_window(dut, 2)
    fcnt = await read_fcnt(i2c)
    dut._log.info(f"FCNT(G=12) = {fcnt} -> N = {fcnt / 256:.4f}, f_vco = {2 * 25 * fcnt / 256:.2f} MHz")
    assert abs(fcnt - n * 256) <= 32

    # same N with LSB dither and charge-pump offset current (CP_OFFSET = 2) enabled
    await i2c.write_regs(R_GATE, [0])
    await i2c.write_regs(R_LOOP_B, [loop_b(cp_offset=2)])
    await i2c.write_regs(R_CTRL, [CTRL_PLL_EN | CTRL_I2C_MODE | ctrl_order(3) | CTRL_DITHER])
    await ClockCycles(dut.clk, 20)
    assert int(dut.lock.value) == 0, "lock must restart after a commit"
    await wait_lock(dut, 400)
    f = await measure_freq(dut.ck_mon, 100)
    check_freq(dut, "ck_mon (dither + cp_offset)", f, f_vco / 1024, 2e-3)


@cocotb.test()
async def test_ch0_divider(dut):
    """CH0 = f_ckv / 2^K = f_vco / 2^(K+1) (K = 0: ckv = f_vco/2 itself), K from the pins
    uio[6:4] in pin mode and from CH0_CFG in register mode."""
    pins, i2c = await setup(dut, n=16, k=0)
    f_vco = 2 * 16 * 25e6
    await i2c.write_regs(R_GATE, [0, 32])
    await wait_lock(dut, 400)
    for k, periods in ((0, 800), (1, 400), (2, 200), (5, 40), (7, 20)):
        pins.k = k
        pins.apply()
        await Timer(2, unit="us")
        check_freq(dut, f"CH0 K={k} (pins)", await measure_freq(dut.ch0, periods), f_vco / 2 ** (k + 1), 3e-3)
    # register mode, same N (the registers hold the pin configuration at the switch):
    # CH0_CFG K = 7 -> f_vco / 256, the K pins are ignored
    await i2c.write_regs(R_CTRL, [CTRL_PLL_EN | CTRL_I2C_MODE])
    assert await i2c.read_regs(R_NINT, 1) == [16]
    await i2c.write_regs(R_CH_CFG[0], [CH_EN | 7])
    pins.k = 1
    pins.apply()
    await Timer(5, unit="us")
    check_freq(dut, "CH0 K=7 (I2C)", await measure_freq(dut.ch0, 20), f_vco / 256, 3e-3)


@cocotb.test()
async def test_autoband(dut):
    """AUTOBAND (pin mode default): 1.04 GHz (N=13 @ 40 MHz) is above the FORCE_UP limit of
    bands 1 and 2 (by more than the lock tolerance) -> search 1 -> 2 -> 0, lock in band 0."""
    f_ref = 40e6
    f_vco = 2 * 13 * f_ref
    assert MODEL["F_FORCE_UP_B1"] * 1.1 < f_vco < MODEL["F_FORCE_UP_B0"] * 0.95
    pins, i2c = await setup(dut, n=13, preset=1, k=7, clk_ns=25)
    await i2c.write_regs(R_GATE, [0, 32])
    await wait_lock(dut, 700)
    st = await i2c.read_reg(R_STATUS)
    dut._log.info(f"STATUS = 0x{st:02x}")
    assert (st >> 4) & 3 == 0, "should have locked in band 0"
    check_freq(dut, "ck_mon", await measure_freq(dut.ck_mon, 20), f_vco / 1024, 1e-3)


@cocotb.test()
async def test_auto_recover_and_manual_band(dut):
    """AUTO_RECOVER: a runaway (up held high at the analog macro, as if the feedback divider
    had stopped) drives the VCO to its maximum, 2.5x the 500 MHz target -> 'too fast' ->
    PLL disabled for one window (VCO stops), then re-enabled: locks at 500 MHz in band 0.
    Then manual band 3 locks at the same frequency."""
    f_ref = 25e6
    pins, i2c = await setup(dut)
    top = dut.user_project
    # 82 us window (G=11): longer than an I2C STATUS poll (~36 us @ 1 MHz)
    await i2c.write_regs(R_GATE, [1, 16])
    # register mode first (in pin mode the pin-controlled registers ignore writes)
    await i2c.write_regs(R_CTRL, [CTRL_I2C_MODE])
    await i2c.write_regs(R_CFG2, [CFG2_AUTO_RECOVER])  # AUTOBAND=0, VCO_BAND=0
    await i2c.write_regs(R_NINT, [10, 0, 0])
    top.up.value = Force(1)
    try:
        await i2c.write_regs(R_CTRL, [CTRL_PLL_EN | CTRL_I2C_MODE])
        t0 = now_ns()
        while True:
            st = await i2c.read_reg(R_STATUS)
            if st & 0x08:
                break
            assert now_ns() - t0 < 400_000, "recovery not triggered"
    finally:
        top.up.value = Release()
    dut._log.info(f"recovery active after {(now_ns() - t0) / 1000:.0f} us, STATUS=0x{st:02x}")
    assert (st >> 4) & 3 == 0 and not st & 0x01
    # PLL off: the loop filter is at VDD, the VCO and ck_mon stop
    v0, n_tog = int(dut.ck_mon.value), 0
    for _ in range(10):
        await Timer(1, unit="us")
        n_tog += int(dut.ck_mon.value) != v0
    assert n_tog == 0, "ck_mon still toggling while recovery holds pll_en low"
    # re-enabled after one window: the loop restarts from a stopped VCO and locks
    t1 = now_ns()
    while (await i2c.read_reg(R_STATUS)) & 0x08:
        assert now_ns() - t1 < 100_000, "recovery did not end"
    await wait_lock(dut, 400)
    check_freq(dut, "ck_mon band 0", await measure_freq(dut.ck_mon, 20), 2 * 10 * f_ref / 1024, 1e-3)

    # manual band 3 also covers 500 MHz
    assert MODEL["F_START_B3"] < 2 * 10 * f_ref < MODEL["F_FORCE_UP_B3"]
    await i2c.write_regs(R_CFG2, [0x03])
    await wait_lock(dut, 400)
    st = await i2c.read_reg(R_STATUS)
    assert (st >> 4) & 3 == 3 and st & 0x09 == 0x01, f"STATUS 0x{st:02x}"
    check_freq(dut, "ck_mon band 3", await measure_freq(dut.ck_mon, 20), 2 * 10 * f_ref / 1024, 1e-3)


async def ck_mon_static(dut, us=10):
    v0, n_tog = int(dut.ck_mon.value), 0
    for _ in range(us):
        await Timer(1, unit="us")
        n_tog += int(dut.ck_mon.value) != v0
    return n_tog == 0


@cocotb.test()
async def test_force_up_dn(dut):
    """Open-loop FORCE_UP / FORCE_DN (CONFIG2 bits 4/5): up/dn held; FORCE_UP drives Vsg to
    its clamp (band maximum), both bits idle the pump (Vc and f_vco hold), FORCE_DN pulls
    the loop filter to VDD and stops the VCO. With CLAMP_DIS = 1, FORCE_UP drives Vc to
    VSS, where the VCO stops. FCNT and CK_MON measure it (no lock, no AUTO_RECOVER).
    Released -> the VCO restarts and the loop relocks."""
    f_ref = 25e6
    pins, i2c = await setup(dut)
    top = dut.user_project
    await i2c.write_regs(R_GATE, [0, 32])
    await i2c.write_regs(R_CTRL, [CTRL_PLL_EN | CTRL_I2C_MODE])  # N = 16 -> 800 MHz
    await wait_lock(dut, 400)

    f_max = MODEL["F_FORCE_UP_B1"]  # band 1, Vsg at the clamp (post-layout)
    await i2c.write_regs(R_GATE, [2])  # 164 us window: one count = 32 FCNT units (6.25 MHz)

    async def check_state(name, updn, f_exp, rtol=2e-3):
        assert (int(top.up.value), int(top.dn.value)) == updn, f"{name}: up/dn to pll_analog"
        await wait_window(dut, 2)
        fcnt = await read_fcnt(i2c)
        exp = 256 * f_exp / (2 * f_ref)
        dut._log.info(f"{name}: FCNT = {fcnt} -> f_vco = {2 * f_ref * fcnt / 256 / 1e6:.1f} MHz "
                      f"(expected {f_exp / 1e6:.1f} MHz)")
        assert abs(fcnt - exp) <= 32 + rtol * exp, f"{name}: FCNT"
        if f_exp:
            check_freq(dut, f"ck_mon {name}", await measure_freq(dut.ck_mon, 20), f_exp / 1024, rtol)
        else:
            assert await ck_mon_static(dut), f"{name}: ck_mon still toggling"
        st = await i2c.read_reg(R_STATUS)
        assert st & 0x0B == 0x02, f"{name}: STATUS 0x{st:02x} (fcnt_valid, no lock, no recovery)"
        assert (st >> 4) & 3 == 1, "band field (1) used while forcing"

    # FORCE_UP: Vsg rises to the clamp in ~2 us
    await i2c.write_regs(R_CFG2, [CFG2_FORCE_UP | CFG2_AUTOBAND | CFG2_AUTO_RECOVER | 0x01])
    await Timer(4, unit="us")
    await check_state("FORCE_UP", (1, 0), f_max)
    # both bits: up = dn = 0, Vc (and f_vco) hold
    await i2c.write_regs(R_CFG2, [CFG2_FORCE_UP | CFG2_FORCE_DN | 0x01])
    await Timer(2, unit="us")
    await check_state("FORCE_UP + FORCE_DN (hold)", (0, 0), f_max)
    # FORCE_DN: the pump pulls Vc to VDD (Vsg = 0) in ~6 us, the ring stops
    await i2c.write_regs(R_CFG2, [CFG2_FORCE_DN | CFG2_AUTOBAND | CFG2_AUTO_RECOVER | 0x01])
    await Timer(10, unit="us")
    await check_state("FORCE_DN", (0, 1), 0.0)

    # CLAMP_DIS = 1: FORCE_UP runs past the clamp to the charge-pump compliance (Vc at
    # VSS), where the ring stops (post-layout: above ~3.25 V Vsg); FORCE_DN still pulls
    # Vc to VDD
    assert MODEL["F_FORCE_UP_NC_B1"] == 0.0
    await i2c.write_regs(R_LOOP_B, [loop_b(clamp_dis=1)])
    await i2c.write_regs(R_CFG2, [CFG2_FORCE_UP | 0x01])
    await Timer(6, unit="us")
    await check_state("FORCE_UP, CLAMP_DIS", (1, 0), 0.0)
    await i2c.write_regs(R_CFG2, [CFG2_FORCE_DN | 0x01])
    await Timer(10, unit="us")
    await check_state("FORCE_DN, CLAMP_DIS", (0, 1), 0.0)

    # release: closed loop again (clamp off, then on), the VCO restarts and relocks at 800 MHz
    await i2c.write_regs(R_GATE, [0])
    await i2c.write_regs(R_CFG2, [CFG2_AUTOBAND | CFG2_AUTO_RECOVER | 0x01])
    await wait_lock(dut, 400)
    check_freq(dut, "ck_mon relocked (CLAMP_DIS)", await measure_freq(dut.ck_mon, 16), 2 * 16 * f_ref / 1024, 1e-3)
    await i2c.write_regs(R_LOOP_B, [loop_b()])
    await wait_lock(dut, 400)
    check_freq(dut, "ck_mon relocked", await measure_freq(dut.ck_mon, 16), 2 * 16 * f_ref / 1024, 1e-3)


@cocotb.test()
async def test_loop_settings(dut):
    """LOOP_A / LOOP_B reach the analog macro (one-hot R1 tap, R3 bypass, dual path, ICP,
    CP offset, clamp) and pll_dig (PFD reset delay); the loop locks at 800 MHz with several
    settings, a write restarts the lock detection. UPDN_OUT puts up / dn on uo[5] / uo[6]."""
    f_ref = 25e6
    pins, i2c = await setup(dut)
    top = dut.user_project
    ana = top.u_pll_analog
    await i2c.write_regs(R_GATE, [0, 32])
    await i2c.write_regs(R_CTRL, [CTRL_PLL_EN | CTRL_I2C_MODE])  # N = 16 -> 800 MHz
    await wait_lock(dut, 400)
    # (LOOP_A, LOOP_B): ICP ranges, every R1 tap, R3 in / bypassed, dual path, offsets,
    # PFD reset delays (stable settings for f_pfd = 25 MHz)
    cases = [(loop_a(4, 3, 0), loop_b(pfd_dly=1)),
             (loop_a(15, 0), loop_b(cp_offset=1, pfd_dly=3)),
             (loop_a(12, 1), loop_b(pfd_dly=2)),
             (loop_a(9, 2), loop_b(dual=1, cp_offset=3)),
             (loop_a(1, 4), loop_b(dual=1)),
             (loop_a(0, 5), loop_b(dual=1, cp_offset=2))]
    for la, lb in cases:
        await i2c.write_regs(R_LOOP_A, [la, lb])
        await ClockCycles(dut.clk, 20)
        assert int(dut.lock.value) == 0, "lock must restart after a LOOP write"
        r1 = (la >> 4) & 7
        rs = [int(getattr(ana, f"rs{i}").value) for i in range(6)]
        assert rs == [int(i == r1) for i in range(6)], f"R1 tap pins {rs}"
        icp = [int(getattr(ana, f"icp{i}").value) for i in range(4)]
        assert icp == [(la >> i) & 1 for i in range(4)], f"ICP pins {icp}"
        assert int(ana.r3byp.value) == la >> 7
        assert int(ana.dual.value) == lb & 1
        assert [int(ana.cpoff0.value), int(ana.cpoff1.value)] == [(lb >> 1) & 1, (lb >> 2) & 1]
        assert int(ana.clamp_dis.value) == 0
        assert int(top.u_pll_dig.pfd_dly.value) == (lb >> 3) & 3
        await wait_lock(dut, 600)
        check_freq(dut, f"ck_mon LOOP_A=0x{la:02x} LOOP_B=0x{lb:02x}", await measure_freq(dut.ck_mon, 16),
                   2 * 16 * f_ref / 1024, 1e-3)
    # R1SEL = 6 / 7: no tap (C1 disconnected, for demonstration only)
    for r1 in (6, 7):
        await i2c.write_regs(R_LOOP_A, [loop_a(4, r1)])
        await ClockCycles(dut.clk, 4)
        assert [int(getattr(ana, f"rs{i}").value) for i in range(6)] == [0] * 6
    await i2c.write_regs(R_LOOP_A, [PRESET[0], loop_b()])
    await wait_lock(dut, 600)

    # UPDN_OUT: uo[5] / uo[6] = up / dn (static while forcing), then back to I2C_MODE / FCNT_VALID.
    # A narrow loop (12.5 uA, R1 40k) re-acquires slowly enough after FORCE_DN for wide up pulses;
    # the wide preset 0 is back in lock within a microsecond, where the pulses are sub-ns.
    await i2c.write_regs(R_LOOP_A, [loop_a(4, 3)])
    await i2c.write_regs(R_CLKCTRL, [CLK_MON_EN | CLK_UPDN_OUT])
    for cfg2, exp in ((CFG2_FORCE_UP | 0x01, (1, 0)), (CFG2_FORCE_DN | 0x01, (0, 1))):
        await i2c.write_regs(R_CFG2, [cfg2])
        await Timer(1, unit="us")
        u = int(dut.uo_out.value)
        assert ((u >> 5) & 1, (u >> 6) & 1) == exp, f"UPDN_OUT pins 0x{u:02x}"
    await i2c.write_regs(R_CFG2, [CFG2_AUTOBAND | CFG2_AUTO_RECOVER | 0x01])
    # closed loop again: the VCO was stopped by FORCE_DN, so the PFD sends up pulses (uo[5])
    seen = 0
    for _ in range(2000):
        await Timer(3, unit="ns")
        seen |= int(dut.uo_out.value) & 0x60
    assert seen & 0x20, "no up pulses on uo[5]"
    await i2c.write_regs(R_CLKCTRL, [CLK_MON_EN])
    await wait_lock(dut, 600)
    assert int(dut.uo_out.value) & 0x60 == 0x60, "uo[5] / uo[6] = I2C_MODE / FCNT_VALID again"


@cocotb.test()
async def test_ref_doubler(dut):
    """REF_DBL: the PFD runs at 2 f_ref (both clk edges), f_vco = 4 f_ref N_INT; FCNT is
    still 256 N (the gate window counts with half the increment). Pin mode (uio[7], loop preset 1 for f_pfd = 50 MHz) and register mode."""
    f_ref = 25e6
    pins, i2c = await setup(dut, n=8, preset=1, dbl=1)
    await i2c.write_regs(R_GATE, [0, 32])
    await wait_lock(dut, 400)
    f_vco = 4 * 8 * f_ref
    check_freq(dut, "ck_mon (pins, REF_DBL)", await measure_freq(dut.ck_mon, 16), f_vco / 1024, 1e-3)
    assert await i2c.read_regs(R_CTRL, 2) == [CTRL_PLL_EN | CTRL_REF_DBL, 8]
    fcnt = await read_fcnt(i2c)
    dut._log.info(f"FCNT = {fcnt} (expected {256 * 8})")
    assert abs(fcnt - 256 * 8) <= 96
    # REF_DBL pin off -> new configuration (N = 8 at 25 MHz): lock detection restarts
    pins.dbl = 0
    pins.apply()
    await Timer(12, unit="us")
    assert await i2c.read_reg(R_CTRL) == CTRL_PLL_EN
    assert int(dut.lock.value) == 0
    # register mode: N = 7.5 with the doubler -> 750 MHz, preset-1 loop (f_pfd = 50 MHz)
    # (one burst from CTRL: I2C_MODE is set by the first byte, so the pin-controlled
    # registers that follow accept the writes)
    frac = 0x8000
    await i2c.write_regs(R_CTRL, [CTRL_PLL_EN | CTRL_I2C_MODE | CTRL_REF_DBL | ctrl_order(3),
                                  7, frac & 0xFF, frac >> 8, PRESET[1], 0])
    await wait_lock(dut, 400)
    check_freq(dut, "ck_mon (I2C, REF_DBL, N = 7.5)", await measure_freq(dut.ck_mon, 100), 4 * 7.5 * f_ref / 1024,
               2e-3)
    fcnt = await read_fcnt(i2c)
    assert abs(fcnt - 256 * 7.5) <= 96, f"FCNT {fcnt}"


# ---------------------------------------------------------------------------
# Clock channels (MULTI_OUT, SYNC, PHASE / HALF, EN, MON_EN)
# ---------------------------------------------------------------------------
CH_PIN = (0, 2, 3, 4)  # uo bit of CH0..CH3 (CH1..CH3 with MULTI_OUT = 1)


def n_ch(dut):
    """Number of implemented clock channels (localparam NCH of the top; 3 or 4)."""
    try:
        return int(dut.user_project.NCH.value)
    except Exception:  # pragma: no cover - simulator without parameter access
        return 4


def gate_level(dut):
    """True for the GL run (pll_dig is its flat netlist there)."""
    try:
        dut.user_project.u_pll_dig.u_ckg._handle  # noqa: B018
        return False
    except AttributeError:
        return True


class Edges:
    """Rising-edge times (ps) of ckv and of the uo_out channel pins over a time span."""

    def __init__(self, dut):
        self.dut = dut
        self.ckv, self.pin = [], {b: [] for b in range(8)}
        self.uo = []  # (time, uo_out) after every change

    async def record(self, ns):
        tasks = [cocotb.start_soon(self._ckv()), cocotb.start_soon(self._uo())]
        await Timer(ns, unit="ns")
        for t in tasks:
            t.cancel()
        return self

    async def _ckv(self):
        while True:
            await RisingEdge(self.dut.user_project.ckv)
            self.ckv.append(get_sim_time(unit="ps"))

    async def _uo(self):
        prev = int(self.dut.uo_out.value)
        while True:
            await self.dut.uo_out.value_change
            v, t = int(self.dut.uo_out.value), get_sim_time(unit="ps")
            for b in range(8):
                if not (prev >> b) & 1 and (v >> b) & 1:
                    self.pin[b].append(t)
            self.uo.append((t, v))
            prev = v

    @property
    def period(self):
        return (self.ckv[-1] - self.ckv[0]) / (len(self.ckv) - 1)


async def write_channels(i2c, cfg):
    """cfg: per channel (en, half, k, phase) -> CH0_CFG .. CH3_PHASE (one burst)."""
    data = []
    for en, half, k, ph in cfg:
        data += [(CH_EN if en else 0) | (CH_HALF if half else 0) | k, ph]
    await i2c.write_regs(R_CH_CFG[0], data)


def check_channel_edges(dut, ed, cfg, tag):
    """Every enabled channel: exact period 2^K ckv cycles, and the delay to CH0,
    (PHASE_i - PHASE_0 + (HALF_i - HALF_0)/2) mod 2^K_i in ckv cycles. In RTL the edges
    are also checked to fall on ckv rising (HALF = 0) / falling (HALF = 1) edges, exactly.
    At gate level the output paths add delay: a gated ckv (K = 0) reaches the pin earlier
    than a flip-flop output, so the delays to CH0 get a tolerance of 0.3 cycles."""
    T = ed.period
    gl = gate_level(dut)
    tol = 0.3 if gl else 0.02
    r0 = ed.pin[CH_PIN[0]]
    en0, h0, k0, p0 = cfg[0]
    for i, (en, half, k, ph) in enumerate(cfg[: n_ch(dut)]):
        r = ed.pin[CH_PIN[i]]
        if not en:
            assert not r, f"{tag}: CH{i} disabled but toggles"
            continue
        assert len(r) >= 3, f"{tag}: CH{i} only {len(r)} rising edges"
        per = [(b - a) / T for a, b in zip(r, r[1:])]
        assert all(abs(x - (1 << k)) < 0.02 for x in per), f"{tag}: CH{i} periods {per[:8]} ckv cycles"
        if not gl:
            ph_ckv = ((r[0] - ed.ckv[0]) / T) % 1
            assert min(abs(ph_ckv - half / 2), 1 - abs(ph_ckv - half / 2)) < tol, \
                f"{tag}: CH{i} edge at {ph_ckv:.3f} of a ckv period, expected {half / 2}"
        if i and k <= k0:
            d = ((r[0] - r0[0]) / T) % (1 << k)
            exp = ((ph % (1 << k)) - (p0 % (1 << k0)) + (half - h0) / 2) % (1 << k)
            err = (d - exp + (1 << k) / 2) % (1 << k) - (1 << k) / 2
            dut._log.info(f"{tag}: CH{i} - CH0 = {d:.3f} ckv cycles (expected {exp})")
            assert abs(err) < tol, f"{tag}: CH{i} relative phase {d:.3f}, expected {exp}"


@cocotb.test()
async def test_multi_channel(dut):
    """4 clock channels on uo[0], uo[2..4] (MULTI_OUT): division, PHASE / HALF offsets after
    SYNC in ckv cycles (repeatable), EN = 0 static low, MULTI_OUT = 0 -> monitors,
    MON_EN = 0 -> monitors static, FCNT / lock off."""
    f_ref = 25e6
    pins, i2c = await setup(dut)
    await i2c.write_regs(R_GATE, [0, 32])
    await i2c.write_regs(R_CTRL, [CTRL_PLL_EN | CTRL_I2C_MODE])  # N = 16 -> 800 MHz
    await wait_lock(dut, 400)
    f_vco = 2 * 16 * f_ref

    # phases: CH1 +3, CH2 +5.5 (HALF), CH3 (K = 2) +1 ckv cycles relative to CH0
    cfg = [(1, 0, 3, 0), (1, 0, 3, 3), (1, 1, 3, 5), (1, 0, 2, 1)]
    await write_channels(i2c, cfg)
    await i2c.write_regs(R_CLKCTRL, [CLK_MON_EN | CLK_MULTI_OUT | CLK_SYNC])
    await Timer(1, unit="us")
    check_channel_edges(dut, await Edges(dut).record(64 * 2.5), cfg, "SYNC 1")
    # SYNC again (after a phase change and back): same relative phases
    await i2c.write_regs(R_CH_PH[1], [6])
    await i2c.write_regs(R_CLKCTRL, [CLK_MON_EN | CLK_MULTI_OUT | CLK_SYNC])
    await i2c.write_regs(R_CH_PH[1], [3])
    await i2c.write_regs(R_CLKCTRL, [CLK_MON_EN | CLK_MULTI_OUT | CLK_SYNC])
    await Timer(1, unit="us")
    check_channel_edges(dut, await Edges(dut).record(64 * 2.5), cfg, "SYNC 2")
    check_freq(dut, "CH0 K=3", await measure_freq(dut.ch0, 100), f_vco / 16, 1e-3)

    # other dividers: K = 0 (ckv) with HALF (inverted ckv), K = 1, K = 7, K = 5 PHASE 0x67
    cfg = [(1, 0, 7, 0), (1, 1, 0, 0), (1, 0, 1, 1), (1, 1, 5, 0x67)]
    await write_channels(i2c, cfg)
    await i2c.write_regs(R_CLKCTRL, [CLK_MON_EN | CLK_MULTI_OUT | CLK_SYNC])
    await Timer(1, unit="us")
    check_channel_edges(dut, await Edges(dut).record((4 * 128 + 4) * 2.5), cfg, "K mix")
    for i, (en, half, k, ph) in enumerate(cfg[: n_ch(dut)]):
        sig = (dut.ch0, dut.ch1, dut.ch2, dut.ch3)[i]
        check_freq(dut, f"CH{i} K={k}", await measure_freq(sig, 20), f_vco / 2 ** (k + 1), 1e-3)

    # EN = 0: CH1 / CH3 static low at once (no SYNC needed)
    cfg = [(1, 0, 3, 0), (0, 0, 0, 0), (1, 0, 4, 2), (0, 1, 5, 0x67)]
    await write_channels(i2c, cfg)
    await Timer(1, unit="us")
    ed = await Edges(dut).record(200 * 2.5)
    for i in (1, 3)[: n_ch(dut) - 2]:
        assert all(not (u >> CH_PIN[i]) & 1 for _, u in ed.uo), f"CH{i} not static low with EN = 0"
        assert not (int(dut.uo_out.value) >> CH_PIN[i]) & 1, f"CH{i} not low with EN = 0"
    assert ed.pin[CH_PIN[2]], "CH2 should keep running"

    # MULTI_OUT = 0: uo[2..4] = FB_MON / CK_MON / REF_MON again
    await i2c.write_regs(R_CLKCTRL, [CLK_MON_EN])
    check_freq(dut, "ck_mon", await measure_freq(dut.ck_mon, 16), f_vco / 1024, 1e-3)
    check_freq(dut, "fb_mon", await measure_freq(dut.fb_mon, 50), f_ref / 2, 1e-3)
    check_freq(dut, "ref_mon", await measure_freq(dut.ref_mon, 20), f_ref / 2, 1e-6)

    # MON_EN = 0: monitor outputs static, FCNT_VALID / LOCK cleared; CH0 keeps running
    await i2c.write_regs(R_CLKCTRL, [0])
    await Timer(2, unit="us")
    v0 = int(dut.uo_out.value) & 0x1C
    for _ in range(200):
        await Timer(97, unit="ns")
        assert int(dut.uo_out.value) & 0x1C == v0, "monitor pins toggle with MON_EN = 0"
    st = await i2c.read_reg(R_STATUS)
    assert st & 0x03 == 0, f"STATUS 0x{st:02x}: lock / fcnt_valid with MON_EN = 0"
    check_freq(dut, "CH0 (MON_EN = 0)", await measure_freq(dut.ch0, 50), f_vco / 16, 1e-3)
    await i2c.write_regs(R_CLKCTRL, [CLK_MON_EN])
    await wait_lock(dut, 400)
