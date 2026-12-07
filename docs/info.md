<!---

This file is used to generate your project datasheet. Please fill in the information below and delete any unused
sections.

You can also include images in this folder and reference them in the markdown. Each image must be less than
512 kb in size, and the combined size of all images must be less than 1 MB.
-->

## How it works

This project is a **fractional-N phase-locked loop (PLL)**, a **frequency synthesizer**. It takes the Tiny Tapeout
clock `clk` (up to 50 MHz, typically 25 MHz) as its **reference clock** and generates a much faster clock, about
300 MHz to 1.2 GHz on typical silicon, set in steps of 763 Hz. Up to four output clocks are divided down from it,
each with its own frequency and a programmable **phase offset**. A host configures everything over **I2C**, or for
simple use through the input pins.

The chip is also meant as a platform for PLL experiments. The settings that a PLL designer normally fixes at
design time can be changed from software while the chip runs: the charge-pump current, the loop-filter resistors,
the filter order, the VCO control path, the phase-detector reset delay, a reference doubler and the VCO frequency
clamp. An on-chip frequency counter, lock detector and open-loop test modes help to measure the effect of each
setting.

Terms in **bold** are standard names that you can look up in a textbook or online; most of them also appear in the
*Glossary* section at the end. A datasheet in the format of commercial clock-synthesizer parts, with
electrical characteristics and bit-level register descriptions, is in [datasheet.md](datasheet.md).

### What a PLL does

A chip cannot get a 1 GHz clock from outside easily, but an on-chip oscillator can run that fast. The catch is that
an oscillator on its own is not accurate: its frequency drifts with temperature, supply voltage and manufacturing
variation. A PLL fixes this with **negative feedback**, much like cruise control in a car:

```
            ┌─────┐  up/dn   ┌──────────┐  current  ┌─────────────┐  Vc   ┌─────┐
 f_ref ───► │ PFD │ ───────► │  charge  │ ────────► │ loop filter │ ────► │ VCO │ ───┬──► f_vco (output)
            └─────┘          │   pump   │           └─────────────┘       └─────┘    │
               ▲             └──────────┘                                            │
               │                          ┌───────────────┐                          │
               └───────── f_vco / N ◄──── │ divider  ÷ N  │ ◄────────────────────────┘
                                          └───────────────┘
```

1. The **voltage-controlled oscillator (VCO)** makes the fast clock. Its frequency depends on a control voltage Vc.
2. The **feedback divider** divides the VCO clock by N, so that it can be compared with the slow reference.
3. The **phase-frequency detector (PFD)** compares the rising edges of the reference and the divided clock. If the
   divided clock is late (the VCO is too slow), it outputs an `up` pulse; if it is early, a `dn` (down) pulse. The
   pulse width equals the timing difference.
4. The **charge pump (CP)** turns each pulse into a small packet of charge, pushed into or pulled out of the loop
   filter.
5. The **loop filter**, made of resistors and capacitors, integrates and smooths these charge packets into the steady
   control voltage Vc.

The loop settles when both edges arrive at the PFD at the same time. The PLL is then **locked**:
f_vco = N * f_ref, with the accuracy of the reference clock. How quickly the loop corrects errors is the
**loop bandwidth**. How calmly it settles, without overshoot or ringing, is set by the **phase margin**.

**Integer-N versus fractional-N.** With a plain divider, N is a whole number, so the output can only move in steps of
f_ref (25 MHz here). A **fractional-N** PLL switches the divider between neighbouring integers, for example 15 and
16, so that N is fractional on average. The sequence of N values comes from a **sigma-delta modulator (SDM)**, here a
third-order **MASH-1-1-1**. The SDM pushes the error caused by the switching (**quantization noise**) to high
frequencies (**noise shaping**), where the loop filter removes most of it. This chip has a 16-bit fractional word,
so N can be set in steps of 1/65536.

In this chip the VCO output is first divided by 2 inside the analog block (the result is called `ckv`), and the
feedback divider counts `ckv`. The PFD compares at f_pfd, which is f_ref, or 2 * f_ref with the **reference
doubler** (REF_DBL) on. That gives:

```
f_vco = 2 * f_pfd * (N_INT + N_FRAC / 2^16)        f_pfd = f_ref (REF_DBL = 0) or 2 * f_ref (REF_DBL = 1)
f_CHn = f_ckv / 2^K = f_vco / 2^(K+1)
```

Example: f_ref = 25 MHz, REF_DBL = 0, N_INT = 16 and N_FRAC = 0 give f_vco = 800 MHz. Output channel CH0 with
K = 4 then runs at 800 MHz / 32 = 25 MHz.

### How the chip is organized

The tile holds three blocks. Two of them are **hard macros**: blocks that are laid out separately, checked on their
own, and then placed into the tile as fixed pieces of layout.

* **`hackin7_pll_analog`** is a **full-custom** analog block: every transistor was sized and placed individually.
  It holds the VCO, the divide-by-2, the charge pump and the loop filter, with switches for the loop settings.
* **`hackin7_pll_dig`** is the fast digital part, built from **standard cells** (pre-designed logic gates and
  flip-flops). It is hardened on its own with the faster 3.3 V `gf180mcu_as_sc_mcu7t3v3` cells, so that its timing
  can be met at 714 MHz. It holds the feedback divider, the SDM, the PFD with its reference doubler and the four
  output channels.
* The **TT top** is ordinary synthesized logic running from `clk` with the default `gf180mcu_fd_sc_mcu7t5v0`
  cells. It holds the I2C interface, the registers, the pin-mode presets, a frequency counter, lock detection and
  automatic recovery.

```
 clk (f_ref) ─┬────────────────────────────────────────────────────────────────────────┐ ref_clk
              │ TT top (5 V cells, clk domain)                                         │
 ui/uio pins ─┤ I2C target + registers ── N, SDM, REF_DBL, PFD_DLY, channels ──► hackin7_pll_dig ◄─┘
              │ pin-mode logic and loop presets                       (hard macro, 3.3 V cells)
              │ frequency counter ◄─ ck_mon (f_vco/1024)                   │ up/dn  ▲ ckv
              │ lock detect, AUTOBAND, AUTO_RECOVER ── loop settings, band, en ──► hackin7_pll_analog
              └── uo[0..7]: CH0..CH3, LOCK, monitors, status             (CP, loop filter, VCO, /2)

 hackin7_pll_dig:
   ref_clk ─► (x2) ─► PFD ─up/dn─► (analog) ─ckv─┬─► /2/3 prescaler ─PRE─► pulse-swallow counter ─FB─┐
                       ▲                         │        ▲ MC                    ▲ P, S             │
                       └──── FB retimed by ckv ◄─┤        └──── MASH-1-1-1 SDM ◄──┴── fbclk ◄────────┘
                                                 └─► ckv/2 timebase + 4 clock channels ─► CH0..CH3, ck_mon
```

Signals that cross between blocks running from different clocks (**clock domains**) pass through
**synchronizers**, so that they are sampled safely. This is called **clock-domain crossing (CDC)**.

### Fast digital (hackin7_pll_dig hard macro)

At 714 MHz a clock period is only 1.4 ns, about the delay of a handful of gates, so this block is designed so
that very little logic sits between flip-flops at the full rate.

* **Dual-modulus prescaler /2 /3**, clocked by `ckv` (timed at 714 MHz in the typical corner). It is a tiny divider
  that divides by 2 or by 3, chosen by a mode-control signal MC. It uses three flip-flops with at most one gate
  between them and starts itself from any state.
* **Pulse-swallow counter**, clocked by the prescaler output PRE (up to 357 MHz). It runs at half speed and decides
  how many /2 and /3 cycles make up one feedback period. Each frame divides by N_k = 2P + S ckv cycles: P prescaler
  cycles, one of which is a /3 cycle when S = 1. Together the two blocks form a **programmable divider** for any
  N_k from 4 to 511.
* **Sigma-delta modulator**: a pipelined 16-bit MASH-1-1-1 with selectable order (0 = integer-N, 1, 2 or 3) and an
  optional LSB **dither** (input N_FRAC | 1), which breaks up repeating patterns that would otherwise show up as
  **spurs** (unwanted tones next to the output frequency). The frame clock updates it once per feedback period,
  and N_k = N_INT + y_k with y_k in 0..1 (order 1), -1..+2 (order 2) or -3..+4 (order 3). Higher orders shape the
  noise more steeply but use a wider range of N values. The configuration is loaded atomically: the TT top flips
  `cfg_toggle`, which is synchronized into the frame-clock domain before N_INT, N_FRAC, the order and the dither
  are copied.
* **Feedback retiming**: a `ckv` flip-flop re-samples the frame flag, so the feedback edge at the PFD is aligned to
  a `ckv` edge and the frames are exactly N_k ckv cycles long. This removes the varying delay of the counter logic
  from the feedback path.
* **PFD**: a **tri-state phase-frequency detector** made of two set/reset flip-flops with D = 1 and a NAND reset
  path. When both outputs are high, the reset path clears them after a short delay, so both always produce a short
  pulse; this avoids the **dead zone**, where tiny phase errors would produce no correction at all. PFD_DLY selects
  this **reset delay** from four taps: both outputs then overlap for about 0.4, 0.7, 1.0 or 1.2 ns at lock. A
  shorter overlap lets less charge-pump noise into the loop; a longer one gives the charge pump more time to switch
  fully on and keeps it further from the dead zone. `up` and `dn` are taken directly from the flip-flop outputs,
  with no gate in between. FORCE_UP and FORCE_DN act on the asynchronous set/clear pins of these flip-flops.
* **Reference doubler** (REF_DBL): an XOR of `clk` with a delayed copy of itself makes a short pulse on every
  rising and every falling edge of `clk`, so the PFD compares twice per reference period (f_pfd = 2 * f_ref). A
  higher f_pfd allows a wider loop and divides the charge-pump and reference noise by a smaller N. The doubled
  reference is only as even as the duty cycle of `clk`: a reference that is not 50 % high and 50 % low makes every
  second comparison early, which shows up as a spur at f_ref.
* **Clock channels** (CH0..CH3, see below): a shared ckv/2 timebase and, per channel, a phase compare plus a short
  `ckv` output pipeline with one negative-edge flip-flop for the half-cycle step.
* **Monitors**: `ck_mon` = f_ckv / 512 = f_vco / 1024 and `fb_mon` = FB / 2. These are slow copies of internal
  clocks for the frequency counter and for viewing on an oscilloscope. The PFD outputs are also copied to two pins
  (UPDN_OUT). All monitors run only while MON_EN = 1.
* **Reset**: asserted asynchronously and released synchronously in each clock domain (**reset synchronizer**). The
  dividers start as soon as the VCO runs.

### Clock channels

The four output channels divide `ckv` down to a usable frequency and can be shifted in time against each other,
for example to generate **quadrature clocks** (four copies 90 degrees apart). Each channel has EN, K (3 bits),
PHASE (7 bits) and HALF:

* **Frequency**: f_CHn = f_ckv / 2^K with 50 % **duty cycle**. K = 0 gives `ckv` itself (f_vco / 2), and K = 7
  gives f_vco / 256.
* **Phase**: every output edge is retimed to a `ckv` edge. PHASE delays the channel by PHASE mod 2^K ckv cycles,
  so only the low K bits are used. HALF adds half a ckv cycle (1 / f_vco) through a negative-edge flip-flop.
  For K = 0, HALF inverts `ckv`. The finest phase step is therefore 1 / f_vco, about 1.25 ns at 800 MHz.
* **SYNC** (write CLKCTRL bit 0 = 1) restarts every channel at the same `ckv` edge. Measured from a common
  reference edge, the rising edges of channel n are then at

  `t = t0 + (PHASE_n mod 2^K_n) + HALF_n / 2 + m * 2^K_n` (in ckv cycles, for all channels and all K),

  so the relative phases are deterministic and the same after every SYNC. For example, four channels with K = 3
  and PHASE = 0, 2, 4, 6 give quadrature clocks at f_vco / 16. Reset also acts as a SYNC.
* **EN**: setting EN (0 to 1) starts the channel in phase at the next SYNC. Clearing EN (1 to 0) stops the
  channel at once: its counter state is held, its output stays low and nothing in it toggles.
* K, HALF and PHASE take effect as soon as they are written. The phase relationship is defined again only after
  the next SYNC, and a SYNC can shorten one pulse of a running channel while it jumps to the new phase. Write
  CHn_CFG and CHn_PHASE first, then SYNC.
* When no channel is enabled and MON_EN = 0, the ckv/2 timebase stops as well. Only the feedback divider then
  switches in the `ckv` domain. Logic that does not switch draws no current spikes, so it adds no noise.

### Slow digital (TT top, clk domain)

This part handles everything that does not need to be fast: configuration, measurement and housekeeping.

* **Pin mode** (the default after reset, CTRL.I2C_MODE = 0): the PLL runs in integer-N mode with
  N_INT = ui[5:0], REF_DBL = uio[7], the loop preset selected by uio[3:2] (see *Loop settings*) and only CH0
  running with K = uio[6:4] and no HALF. MON_EN = 1, MULTI_OUT = 0, and VCO band search and runaway recovery are
  enabled. The registers follow the pins, so reading them shows the configuration in use. A change of the N_INT or
  REF_DBL pins is applied within 256 clk cycles with a `cfg_toggle`.
* **I2C mode** (CTRL.I2C_MODE = 1): the configuration comes from the registers, which drive the macros directly.
  In pin mode the pin-controlled registers (CTRL, N_INT, LOOP_A, LOOP_B, CONFIG2, CHn_CFG, CLKCTRL bits 3:1) ignore
  I2C writes, with one exception: a CTRL write that sets I2C_MODE. **So switch to I2C mode first** (or start a
  burst write at CTRL). The registers keep the values they had in pin mode, so the PLL keeps running undisturbed
  through the switch. FRAC, GATE, TOL, CHn_PHASE and SYNC can be written in both modes.
* **Commits**: N_INT, N_FRAC, the SDM order, the dither and REF_DBL reach the fast macro only on a commit, which is
  a write to CTRL (0x00) or FRAC1 (0x03). A host can therefore write 0x01..0x03 in one burst, and the PLL never
  sees a half-written value. Commits are paced to one every 256 clk cycles, so the frame-clock domain cannot miss a
  `cfg_toggle`. All other fields act immediately.
* **Frequency counter**: it counts edges of `ck_mon` during a **gate window** of known length to measure the VCO
  frequency on chip. `ck_mon` is synchronized (2 flip-flops plus an edge detect) and counted over a window of
  2^(10+GATE) clk cycles (GATE = 0..7, so 1024 to 131072 cycles). Each edge adds 2^(7-GATE-REF_DBL), so that the
  result is the measured divide ratio in **fixed point** with 8 fractional bits, independent of GATE:

  `FCNT = 256 * f_vco / (2 * f_pfd)`, which is 256 * (N_INT + N_FRAC/2^16) when locked.

  A longer window is more precise but slower: one `ck_mon` edge is worth 2^(7-GATE-REF_DBL) / 256 in N. With
  REF_DBL = 1, GATE = 7 is not usable (FCNT stays 0).
  * A window during which the configuration changed (commit or pin change), or a register at 0x00..0x07 or 0x0D
    was written, is discarded.
  * FCNT is not updated while an I2C read is in progress, so a 2-byte read of 0x08/0x09 is always consistent. The
    lock detector skips such a window.
  * The counter stops while MON_EN = 0. FCNT_VALID and LOCK are then 0, and AUTOBAND and AUTO_RECOVER are frozen.
* **Lock detect**: LOCK = 1 after two consecutive windows with |FCNT - 256 * N| <= 4 * TOL, where N_FRAC is
  truncated to 8 bits for the comparison (and ignored in integer-N mode). The first window outside the tolerance
  clears LOCK, and every configuration change restarts the detector.
* **AUTOBAND**: the VCO has four overlapping frequency **bands** (see the *Analog design* section). If there is
  no lock after 4 windows in the current band, the search moves to the next band in the order 1, 2, 0, 3, 1, ...
  and stops when lock is achieved.
* **AUTO_RECOVER**: if the PLL is not locked and FCNT exceeds 1.25 * expected (integer resolution) for 2
  consecutive windows, the PLL is disabled for one full window and then re-enabled. Disabling the PLL also resets
  the dividers. This catches a VCO that runs faster than the dividers can follow, as long as the counter still
  sees the high frequency (see CLAMP_DIS below).
* **FORCE_UP / FORCE_DN** (CONFIG2, I2C mode) run the loop **open**, that is with the feedback ignored: up = 1 or
  dn = 1 continuously, or with both bits set up = dn = 0 so that Vc holds. Lock detect, AUTOBAND and AUTO_RECOVER
  are off while forcing, and the VCO_BAND field selects the band. Use this to measure the top of each VCO band with
  FCNT.
  * FORCE_DN pulls Vc to VDD, which stops the VCO (a ring oscillator does not run below a start-up frequency,
    about 300 MHz in band 0); FCNT then reads 0. This is the same with CLAMP_DIS = 0 and 1.
  * FORCE_UP with CLAMP_DIS = 0 (the default) drives Vc down to its clamp: the highest frequency of the band, about
    1.1 GHz (ICP = 7) to 1.2 GHz (ICP = 15) in band 0 for typical silicon. The clamp gives a little under a larger
    charge-pump current. On slow silicon at 125 C this is only about 0.7 GHz, on fast silicon at -40 C about
    1.95 GHz.
  * FORCE_UP with CLAMP_DIS = 1 drives Vc as low as the charge pump can pull it, to VSS. On the way the VCO passes
    its highest frequencies (about 1.5 GHz in band 0, typical), but at Vc = VSS the ring oscillator does not keep
    running: in the post-layout simulation it stops in bands 1 to 3, and in band 0 it either stops or runs at about
    1.65 GHz. FCNT then reads 0 (or a wrong value).
  * Above f_vco = 1.43 GHz (ckv = 714 MHz, the timing limit of the dividers) the prescaler can miscount, and FCNT
    then reads low or garbage. Nothing in the loop pulls the VCO back down while a force bit is set. To recover,
    clear FORCE_UP and set FORCE_DN (Vc ramps back to VDD), or set PLL_EN = 0: this pulls both loop-filter nodes
    to VDD, which stops the VCO, and resets the dividers. The same applies to any "unlimited" register setting that
    asks for more than the hardware can do.

### Loop settings

The loop is set by two registers, LOOP_A and LOOP_B, plus REF_DBL in CTRL. In pin mode LOOP_A comes from one of
four presets and LOOP_B is 0; in I2C mode every field can be written freely.

| setting | field | values | what it does |
|---|---|---|---|
| ICP | LOOP_A[3:0] | Icp = 2.5 uA * (ICP[2:0] + 1), times 8 when ICP[3] = 1: 2.5-20 uA or 20-160 uA | charge-pump current. The loop gain, and with it the loop bandwidth, grows with Icp |
| R1SEL | LOOP_A[6:4] | 0..5: R1 = 5, 10, 20, 40, 80, 160 kOhm. 6, 7: C1 disconnected | the **zero** of the loop filter, f_z = 1 / (2 pi R1 C1) = 1.25 MHz (5 kOhm) to 41 kHz (160 kOhm). R1 also sets how much the pulses of the pump move Vc directly |
| R3_BYP | LOOP_A[7] | 0: R3 = 20 kOhm in, 1: R3 bypassed | 0 adds a third pole (about 16 MHz) that filters the reference spurs further, at the cost of some phase margin |
| DUAL | LOOP_B[0] | 0: single path, 1: dual path | 1 connects half of the VCO's control gates to the C1 node, which only carries the slow (integrated) part of the control. Above the zero, the VCO gain seen by R1 and R3, and by their noise, is halved |
| CP_OFFSET | LOOP_B[2:1] | 0, 7.5, 15, 22.5 % of 2.5 uA * (ICP[2:0] + 1) | a constant sink current. The loop cancels it with a steady `dn` pulse, which moves the PFD and charge pump away from the dead zone and the up/down mismatch, where fractional-N noise folds down. It costs some **reference spur** |
| PFD_DLY | LOOP_B[4:3] | overlap 0.4 / 0.7 / 1.0 / 1.2 ns | PFD reset delay, see the PFD above |
| CLAMP_DIS | LOOP_B[5] | 0: clamps on, 1: clamps off | removes the upper frequency limit of the VCO, for overclocking. See below |
| REF_DBL | CTRL[5] | f_pfd = f_ref or 2 * f_ref | reference doubler, see the PFD above |

R1SEL = 6 or 7 leaves the loop with no zero. Such a loop has no phase margin and does not settle; it is only
useful for open-loop experiments. The loop-filter capacitors are fixed: C1 = 24 pF, C2 = 0.5 pF and C3 = 0.5 pF
(0.2 pF plus the VCO's control gates; 0.35 pF with DUAL = 1).

**Choosing a setting.** A good starting point keeps the phase margin between 45 and 60 degrees. The loop gain is
proportional to Icp * Kv / N_tot = Icp * (Kv / f_vco) * f_pfd, and Kv / f_vco is nearly the same in every band
(about 0.75 / V), so the best setting depends mainly on f_pfd, not on f_vco. `analog/sim/loop_model.py` prints the
loop bandwidth, phase margin and closed-loop **peaking** of any setting, for example
`python3 loop_model.py 0x9B 0x00 25` for LOOP_A = 0x9B, LOOP_B = 0 at f_pfd = 25 MHz. In pin mode, uio[3:2]
selects one of four presets for a range of f_pfd (f_ref, or 2 * f_ref with REF_DBL):

| uio[3:2] | f_pfd | setting | LOOP_A | loop bandwidth | phase margin |
|---|---|---|---|---|---|
| 0 | 17.5-35 MHz (25 MHz clk) | R1 10 kOhm, Icp 80 uA, R3 bypassed | 0x9B | 1.7-3.3 MHz | 46-51 deg |
| 1 | 35-50 MHz (REF_DBL with 25 MHz) | R1 5 kOhm, Icp 160 uA, R3 bypassed | 0x8F | 3.5-4.9 MHz | 46-49 deg |
| 2 | 8.5-17.5 MHz | R1 40 kOhm, Icp 20 uA, R3 bypassed | 0xB7 | 0.8-1.5 MHz | 48-51 deg |
| 3 | 4-8.5 MHz | R1 80 kOhm, Icp 10 uA, R3 bypassed | 0xC3 | 0.4-0.7 MHz | 48-51 deg |

The bandwidth and phase margin are for the nominal Kv at both ends of the f_pfd range. Every preset keeps at least
39 degrees and at most 3.5 dB of peaking with Kv 35 % lower or higher. The presets are the integer-N settings with
the lowest jitter in their range (`analog/sim/loop_opt.py`); the reset value of LOOP_A is preset 0.

**CLAMP_DIS (overclocking).** Two **source-follower** clamps normally stop Vc, and the C1 node with it, from going
below about 0.9 to 1.07 V (the clamp gives a little under a larger charge-pump current). That caps the VCO
frequency of each band at a value the dividers can count (about 1.1 to 1.2 GHz in band 0 for typical silicon).
CLAMP_DIS = 1 switches both clamps off together, and the VCO can then be pushed further, to about 1.5 GHz in band 0
(typical). Use it with care:

* With the clamp off, the VCO can exceed the timing limits of the prescaler and the dividers (ckv = 714 MHz,
  f_vco = 1.43 GHz, in the typical corner; less on slow silicon or when hot). The divide-by-2 itself stops
  following at about 1.5 GHz.
* If the dividers miscount, the feedback clock looks too slow, the PFD keeps asking for a higher frequency, and the
  loop can **stick at the maximum frequency**.
* Near Vc = VSS the ring oscillator stops (post-layout simulation). If the loop pushes Vc that far, the VCO stops,
  there are no feedback edges at all, and the PFD keeps pumping up: the loop **sticks with the VCO stopped**.
* AUTO_RECOVER may not detect either case: the frequency counter counts the same divided clock, so it may read a
  low, wrong or zero frequency instead of "too fast".
* PLL_EN = 0 (or a reset) recovers it: the loop filter is pulled to VDD, the VCO stops and the dividers are reset.
  A reset also sets CLAMP_DIS back to 0.
* FORCE_UP stays defined in both settings: with the clamp on Vc stops at the clamp (the band maximum), with the
  clamp off Vc goes to VSS, where the VCO stops (see FORCE_UP above).

### Frequency plan and limits

| quantity | value |
|---|---|
| reference f_ref (`clk`) | up to 50 MHz (the Tiny Tapeout clock limit), 25 MHz typical. f_pfd = f_ref, or 2 * f_ref with REF_DBL. The control logic meets timing at 50 MHz over -40 to 125 C and 3.0 to 3.6 V |
| N = N_INT + N_FRAC/2^16 | N_k = N_INT + y_k must stay in 4..511: N_INT >= 4 for integer-N, N_INT >= 7 for MASH-3. FCNT reads N up to 255.99. Not clamped: out-of-range values give wrong or wrapped divisions, but nothing locks up |
| f_vco | typical silicon: 300 MHz-1.2 GHz in four overlapping bands, see the *Analog design* section. The upper end is set by the Vc clamp (CLAMP_DIS = 0), and the dividers are timed to f_vco = 1.43 GHz |
| frequency resolution | 2 * f_pfd / 2^16 (763 Hz at f_pfd = 25 MHz) |
| clock channels | f_vco / 2^(K+1), K = 0..7, phase step 1 / f_vco (PHASE in 2/f_vco steps plus HALF) |
| FCNT | 16 bit, 8.8 fixed point, = 256 * N |

The registers apply no range clamps: every field goes to the hardware as written. This is deliberate, so that the
chip can be pushed beyond its specified range for experiments.

### Loop bandwidth and jitter

**Jitter** is the random wobble of the clock edges around their ideal positions, given here as an rms value in
picoseconds. Looked at in the frequency domain, the same thing is called **phase noise**, given in dBc/Hz at an
offset from the carrier frequency. The noise sources of this PLL fall into two groups:

* Noise that enters **at the input** of the loop: the charge pump, the loop-filter resistors and the reference.
  The loop passes it to the output inside the loop bandwidth, multiplied by N_tot = f_vco / f_pfd, and removes it
  above. The SDM **quantization noise** of fractional-N mode belongs to this group, and it rises steeply with
  frequency.
* The **VCO's own phase noise**. The loop corrects it, but only for slow wander inside the loop bandwidth. A wider
  loop corrects more of it.

The best loop bandwidth balances the two groups. In integer-N mode there is no quantization noise, and a wide loop
(a few MHz) gives the lowest jitter. In fractional-N mode the quantization noise needs a much narrower loop.
`analog/sim/pll_phase_noise.py` adds up all sources with the linear loop model (`analog/sim/loop_model.py`):

* the VCO from a **transient-noise simulation** of the VCO schematic (`analog/sim/tb_vco_pn.py`, thermal noise of
  every transistor; flicker noise is not included, so the close-in part is optimistic),
* the charge pump from an ngspice `.noise` analysis of the charge-pump schematic, scaled by the fraction of each
  reference period during which the pump is on (the PFD overlap),
* the thermal noise of R1 and R3,
* the MASH-1-1-1 quantization noise in fractional-N mode,
* a typical 25 MHz crystal oscillator module as the reference,
* the post-layout VCO gain, Kv = 632 MHz/V at 800 MHz in band 1.

The jitter is integrated from 12 kHz to 20 MHz at f_vco = 800 MHz:

| mode | f_pfd | loop setting | loop bandwidth | phase margin | jitter (rms) |
|---|---|---|---|---|---|
| integer-N | 25 MHz | pin-mode preset 0 (LOOP_A = 0x9B) | 2.5 MHz | 49 deg | 3.0 ps |
| integer-N | 50 MHz (REF_DBL) | pin-mode preset 1 (LOOP_A = 0x8F) | 5.1 MHz | 48 deg | 1.9 ps |
| fractional-N | 25 MHz | LOOP_A = 0x30 | 0.34 MHz | 56 deg | 28 ps |
| fractional-N | 25 MHz | LOOP_A = 0x40, LOOP_B = 0x01 (DUAL) | 0.34 MHz | 53 deg | 21 ps |
| fractional-N | 50 MHz (REF_DBL) | LOOP_A = 0x40, LOOP_B = 0x01 (DUAL) | 0.61 MHz | 57 deg | 12 ps |

![phase noise](images/phase_noise.png)

* The free-running VCO has about -104 dBc/Hz at 1 MHz offset from 800 MHz, a typical value for a ring
  oscillator. This is why the integer-N presets use a wide loop: the loop removes the VCO noise below its
  bandwidth. The simulation has a numerical floor (the period varies by 1.6 ps rms even without noise), so the
  noise is taken from the increase of the period variance with the noise switched on, at two noise levels. The two
  levels give -108 and -104 dBc/Hz; the larger value is used.
* In integer-N mode the VCO, the loop filter and the charge pump each add about the same amount (preset 0: 1.8,
  1.6 and 1.7 ps).
* In fractional-N mode the modulator's quantization noise dominates (19 of the 21 ps at f_pfd = 25 MHz), so the
  loop has to be narrow. The wide pin-mode presets would give several hundred ps here: for fractional-N, set
  LOOP_A (and LOOP_B) over I2C.

* A phase margin of 45 to 60 degrees is the usual target. Lower values make the loop overshoot and ring after a
  frequency change, and they raise the noise near the loop bandwidth (peaking).
* CP_OFFSET moves the PFD away from its dead zone and away from the point where `up` and `dn` overlap. In
  fractional-N mode this keeps the mismatch of the up and down currents from mixing the quantization noise down to
  low frequencies, at the cost of slightly higher **reference spurs**.
* Keep the chip outputs slow and few (see below). Fast edges on the pads couple into the VCO supply.

### Output pins and noise

Every time an output pin switches, it draws a burst of current from the supply. This disturbs the supply voltage,
and the VCO turns supply disturbance into jitter (**supply noise coupling**). The Tiny Tapeout output pads and the
output multiplexer are also slow and cannot pass very fast clocks cleanly.

**Keep every clock that leaves the chip at or below about 50 MHz.** For example, use K >= 3 on CH0..CH3 for f_vco
up to 800 MHz, and K >= 4 above that. Higher channel frequencies (K = 0..2) are meant for on-chip use and
characterization only. Enable only the outputs you need. MULTI_OUT = 0 together with MON_EN = 0 leaves uo[2..4]
static, and disabled channels are completely static.

The `up` and `dn` copies (UPDN_OUT = 1) are as narrow as the PFD pulses, which at lock are shorter than the pads
can pass. They are meant for watching the loop acquire lock, for FORCE_UP / FORCE_DN, and with CP_OFFSET, which
widens the `dn` pulse at lock to the offset fraction of the reference period (for example 3 ns for 7.5 % at
25 MHz).

### Pin map

| pin | function |
|---|---|
| ui[5:0] | N_INT in pin mode (N = 4..63) |
| ui[6] | I2C address bit A0 |
| ui[7] | I2C address bit A1 (I2C address = 0x30 \| {A1, A0}) |
| uio[0] | SDA (open drain; needs an external pull-up) |
| uio[1] | SCL (input) |
| uio[3:2] | loop preset in pin mode (see *Loop settings*) |
| uio[6:4] | CH0 K in pin mode (CH0 = f_vco / 2^(K+1)) |
| uio[7] | REF_DBL in pin mode (1: f_pfd = 2 * f_ref) |
| uo[0] | CH0 |
| uo[1] | LOCK |
| uo[2] | FB_MON (feedback / 2 = f_pfd / 2 when locked), or CH1 when MULTI_OUT = 1 |
| uo[3] | CK_MON (f_vco / 1024), or CH2 when MULTI_OUT = 1 |
| uo[4] | REF_MON (f_ref / 2), or CH3 when MULTI_OUT = 1 |
| uo[5] | I2C_MODE (register configuration active), or UP_MON (PFD `up`) when UPDN_OUT = 1 |
| uo[6] | FCNT_VALID, or DN_MON (PFD `dn`) when UPDN_OUT = 1 |
| uo[7] | FCNT_TICK (toggles at the end of every gate window) |

FB_MON, CK_MON, REF_MON, UP_MON and DN_MON are static while MON_EN = 0. Comparing FB_MON with REF_MON on a
two-channel oscilloscope shows the loop locking: when locked (REF_DBL = 0), both run at f_ref / 2 with a fixed
phase relationship.

### Register map (I2C address 0x30 to 0x33)

The chip is an **I2C target** (slave) device. A host writes a register address, then one or more data bytes; reads
work the same way after a repeated start. The register pointer is 5 bits wide and auto-increments on every byte
written or read, wrapping from 0x1F to 0x00. Reserved addresses (0x0A, 0x0B, 0x0E, 0x19-0x1F) read 0.

| addr | name | access | reset | description |
|---|---|---|---|---|
| 0x00 | CTRL | R/W, commits | 0x01 | bit0 PLL_EN, bit1 I2C_MODE, bits3:2 SDM_ORDER (0 int-N, 1..3 MASH order), bit4 DITHER, bit5 REF_DBL |
| 0x01 | N_INT | R/W | 0x10 | integer part of N |
| 0x02 | FRAC0 | R/W | 0x00 | N_FRAC[7:0] |
| 0x03 | FRAC1 | R/W, commits | 0x00 | N_FRAC[15:8] |
| 0x04 | LOOP_A | R/W | 0x9B | bits3:0 ICP, bits6:4 R1SEL, bit7 R3_BYP |
| 0x05 | LOOP_B | R/W | 0x00 | bit0 DUAL, bits2:1 CP_OFFSET, bits4:3 PFD_DLY, bit5 CLAMP_DIS |
| 0x06 | GATE | R/W | 0x06 | bits2:0 GATE, window = 2^(10+GATE) clk cycles |
| 0x07 | TOL | R/W | 0x04 | lock tolerance: \|FCNT - 256 N\| <= 4 * TOL |
| 0x08 | FCNT0 | R | - | FCNT[7:0] (8.8 fixed point, = 256 * f_vco / (2 f_pfd)) |
| 0x09 | FCNT1 | R | - | FCNT[15:8] |
| 0x0C | STATUS | R | - | bit0 LOCK, bit1 FCNT_VALID, bit2 I2C_MODE, bit3 RECOVER_ACTIVE, bits5:4 active VCO band |
| 0x0D | CONFIG2 | R/W | 0x0D | bits1:0 VCO_BAND, bit2 AUTO_RECOVER, bit3 AUTOBAND, bit4 FORCE_UP, bit5 FORCE_DN |
| 0x0F | ID | R | 0xA7 | chip ID |
| 0x10, 0x12, 0x14, 0x16 | CH0_CFG .. CH3_CFG | R/W | 0x14, 0, 0, 0 | bit4 EN, bit3 HALF, bits2:0 K |
| 0x11, 0x13, 0x15, 0x17 | CH0_PHASE .. CH3_PHASE | R/W | 0x00 | bits6:0 PHASE (delay in ckv cycles, mod 2^K) |
| 0x18 | CLKCTRL | R/W | 0x04 | bit0 SYNC (write 1, reads 0), bit1 MULTI_OUT, bit2 MON_EN, bit3 UPDN_OUT |

In pin mode, CTRL, N_INT, LOOP_A, LOOP_B, CONFIG2, CHn_CFG and CLKCTRL bits 3:1 follow the pins and ignore I2C
writes, except a CTRL write that sets I2C_MODE. They read back the values in use: for example N_INT = ui[5:0],
LOOP_A = the selected preset, CH0_CFG = 0x10 | uio[6:4]. FRAC0/1, GATE, TOL, CHn_PHASE and SYNC work in both
modes.

## Analog design

`hackin7_pll_analog` is a **full-custom** 124.32 x 152.88 um macro built from 3.3 V transistors on metal layers
Metal1 to Metal3. "Full custom" means the circuit was designed transistor by transistor, instead of being
assembled from a standard-cell library by software.

The usual analog design flow, and the files for each step:

1. **Schematic**: the circuit diagram, in `analog/xschem` (open with [xschem](https://xschem.sourceforge.io)). A
   single Python description, `analog/scripts/pll_design.py`, generates the schematics and the **SPICE netlists**
   (`analog/spice`), so the two always match.
2. **Simulation**: ngspice runs the netlists with the foundry's **transistor models** from the GF180MCU **PDK**
   (process design kit).
3. **Layout**: the physical drawing of every transistor and wire on each mask layer. Here it is generated by
   `analog/layout/pnr.py`, a row-based device generator, placer and router.
4. **Verification**: **DRC** (design rule check, with the KLayout GF180MCU rule deck) checks that the drawing can
   be manufactured. **LVS** (layout versus schematic, with Netgen) checks that the drawing is the same circuit as the
   schematic.
5. **Parasitic extraction (PEX)** with Magic adds the capacitance of the real wires to the netlist. Simulating that
   netlist is called **post-layout simulation**, and it shows how the finished circuit will really behave.

![hackin7_pll_analog layout](images/pll_analog.png)

The picture shows the loop-filter capacitor C1 at the top (48 unit MOS capacitors), the resistor strings of R1 and
R3 below it, and the rows of transistors at the bottom.

The blocks inside the macro:

* **VCO**: a **ring oscillator**, a loop of delay stages that keeps toggling because the loop inverts the signal
  once. The frequency is set by how fast each stage switches. Here it is a 4-stage **differential** ring (every
  signal is a pair of opposite wires, which rejects common noise) of **Maneatis symmetric-load** cells. Each load is
  a diode-connected PMOS in parallel with a PMOS biased by Vc. A **replica bias** circuit sets the NMOS tail
  current so that the swing runs from VDD down to Vc. The control is referenced to VDD (the VCO is tuned by
  Vsg = VDD - Vc), and the loop filter is also referenced to VDD, so supply noise appears as common mode, which
  the differential stages reject. Two band bits switch **MOS capacitors** (about 24 fF and 48 fF) onto every ring
  node. More capacitance slows the ring, which gives four overlapping **bands**: band 0 is the fastest (no
  capacitor switched in) and band 3 the slowest. Bands keep the VCO gain small, which lowers noise, while still
  covering a wide range.
* **Dual-path control**: the Vc-biased PMOS of every load is split into two equal halves. The fine half always
  follows Vc. The coarse half follows Vc too (DUAL = 0), or the C1 node of the loop filter (DUAL = 1). Both nodes
  sit at the same voltage in steady state, so the tuning curve does not change, but above the loop-filter zero
  only the fine half sees the fast part of the control.
* **Differential to single-ended converter**: turns the small differential ring signal into a full-swing logic
  clock. It is a PMOS differential pair with a Vc-gated tail and an NMOS current-mirror load, followed by two
  inverters. The differential sensing keeps the duty cycle near 50 %.
* **Divide-by-2**: a **TSPC** (true single-phase clock) flip-flop, a fast dynamic flip-flop design, toggling on every
  VCO edge. `ckv` = f_vco / 2 goes to the digital macro, so the standard cells never see the full VCO frequency.
* **Charge pump**: a **current-steering** pump with a 2.5 uA unit current derived from a poly-resistor reference.
  The output current sources are 8 equal slices: slice 0 sets the low range, Icp = 2.5 uA * (ICP[2:0] + 1), and
  ICP[3] switches the other 7 slices on for 8 times the current. The current-source transistors are long
  (L = 2 um), because a larger, longer transistor has less **flicker noise**. A unity-gain buffer holds the idle
  current-source drains at the output voltage, which removes **charge sharing** (a small error kick each time a
  switch turns on). The CP_OFFSET sink uses two even longer transistors (L = 8 um). UP sinks current, which lowers
  Vc and raises the frequency.
* **Loop filter**: a **third-order passive** filter referenced to VDD. R1 in series with C1 = 24 pF holds Vc and
  makes the loop stable (R1 adds a **zero**, which provides the phase margin). C2 = 0.5 pF at the charge-pump
  output, then R3 = 20 kOhm and C3, smooth the charge-pump pulses (extra **poles** that lower the reference spurs).
  R1 is a string of resistors with six taps; a **transmission gate** (an NMOS and a PMOS switch in parallel)
  connects C1 to the tap chosen by R1SEL. Another transmission gate bypasses R3 (R3_BYP). The capacitors are PMOS
  transistors in inversion (MOS capacitors), and the resistors are `ppolyf_u_1k` polysilicon segments.
* **Vc clamps**: two NMOS source followers, one on Vc and one on the C1 node, stop both nodes from going lower
  than about 0.86 V, which caps the VCO frequency in each band. Both share one bias: 2.5 uA into two stacked diodes.
  CLAMP_DIS = 1 pulls that bias to ground, which turns both followers off.
* **Enable**: PLL_EN = 0 pulls the loop-filter nodes to VDD, which stops the VCO. After PLL_EN = 1 the loop always
  starts from the lowest frequency and ramps up.
* **Decoupling**: every free slot in the device rows is filled with VDD-VSS MOS capacitors (**decaps**). They act
  as a local charge reservoir that steadies the supply.

### Post-layout simulation

Transistors vary from chip to chip and with temperature and supply voltage. Designers therefore simulate at
**process corners**: **tt** (typical), **ss** (slow NMOS and PMOS) and **ff** (fast), combined with extreme
temperatures and supply voltages. A design that works at all corners will very likely work on real silicon.

The VCO was simulated on the extracted netlist (`analog/sim/tb_pex_vco.py`, `tb_pex_force.py`; results in
`analog/sim/pex_*.txt`). The table gives f_vco in MHz, from the frequency at Vsg = 1.5 V up to the clamp-limited
maximum that FORCE_UP reaches:

| band | typical (27 C, 3.3 V) | ss (125 C, 3.0 V) | ff (-40 C, 3.6 V) |
|---|---|---|---|
| 0 | 565 - 1224 | 368 - 694 | 891 - 1950 |
| 1 | 454 - 1020 | 449* - 582 | 709 - 1618 |
| 2 | 375 - 860 | 380* - 495 | 582 - 1361 |
| 3 | 321 - 744 | 329* - 431 | 494 - 1174 |

\* at Vsg = 1.8 V: on slow silicon these bands do not oscillate at Vsg = 1.5 V. The upper end is the FORCE_UP end
point with ICP = 15; with ICP = 7 the clamp holds Vc about 0.17 V higher and the top of each band is about 9 % lower
(typical: 1121, 930, 782 and 675 MHz). Band 0 also runs below Vsg = 1.5 V, down to 297 MHz at Vsg = 1.2 V
(typical).

![VCO tuning curves](images/vco_tuning.png)

### Closed-loop simulation

The complete loop was also simulated at transistor level (`analog/sim/tb_pll.py`). The simulation uses the
schematic netlist of the analog macro (VCO, divide-by-2, charge pump, loop filter and clamps), the PFD built from
the standard cells of the fast digital macro, and an ideal divide-by-N in place of the prescaler and the modulator.
It starts with Vc = VDD - 1.75 V, above the target frequency, and a 25 MHz reference. With both integer-N pin-mode
presets the loop locks f_vco to 800 MHz in band 1 (`analog/sim/plot_lock.py` draws the figure and prints the
numbers):

![closed-loop lock](images/pll_lock.png)

| | preset 0: f_pfd = 25 MHz, N = 16 | preset 1: REF_DBL, f_pfd = 50 MHz, N = 8 |
|---|---|---|
| f_vco within 0.4 % of the target (the default lock tolerance) | after 0.17 us | after 0.08 us |
| f_vco within 0.1 % | after 0.45 us | after 0.16 us |
| frequency error over the last 0.25 us of the run | +9 ppm | -87 ppm |
| ripple on the VCO control node | 6 mV peak-to-peak | 11 mV peak-to-peak |
| static phase offset (feedback edge minus reference edge) | -0.12 ns | -0.14 ns |
| supply current (analog macro and PFD) | 4.5 mA | 4.8 mA |

* The loop itself settles within a microsecond. The LOCK flag takes longer: the frequency counter needs two
  windows inside the tolerance, so LOCK rises after two to three windows of 2^16 clk cycles (2.6 ms each at
  25 MHz) with the reset value GATE = 6.
* A type-2 loop like this one has no frequency error once it has settled. The remaining error is the slow end of
  the settling (set by the zero of R1 and C1), still visible because the runs are short.
* The **static phase offset** comes from the charge pump: its up and down currents are not exactly equal while
  both are on (the 0.4 ns PFD overlap). The loop settles where the charge per period adds up to zero, which takes
  a small phase offset. It does not change the frequency.
* The ripple on Vc repeats at f_pfd and causes the **reference spurs**.
* This simulation has no device noise; the jitter estimate is in *Loop bandwidth and jitter* above.

## Layout

![tile layout](images/chip.png)

The picture shows the finished **GDS** (the layout file sent to the foundry) of the whole tile. The design uses a
1x2 tile.

* **Floorplan**: `hackin7_pll_dig` sits in the bottom-left corner, mirrored so that its `up`, `dn` and `ckv`
  pins face `hackin7_pll_analog` on its right. These pins are level with the matching pins of the analog macro, so
  the three sensitive nets cross the gap as short straight wires. The gap also carries the 21 control signals of
  the analog macro. The TT-side logic (I2C, registers, frequency counter and lock detect) fills the band above the
  macros, between the control pins on top of `hackin7_pll_dig` and the TT input pins at the top right. This
  spreads the wiring evenly over the tile.
* **Power distribution network (PDN)**: the top-level Metal4 power straps connect through vias to the Metal3 power
  stripes of both macros.

The flow that builds the tile, which you can rerun:

* `analog/layout/run_all.sh` generates, checks and extracts the analog macro and copies its GDS and **LEF**
  (an abstract view with only the outline and pins, used by the placement tools) to `macros/hackin7_pll_analog`.
* `hard/pll_dig/harden.sh` **hardens** the fast digital macro with [LibreLane](https://librelane.readthedocs.io),
  an open-source RTL-to-GDS flow (**synthesis**, **placement**, **clock-tree synthesis**, **routing**), using the
  3.3 V `gf180mcu_as_sc_mcu7t3v3` cells with ckv constrained at 1.40 ns. The result goes to `macros/hackin7_pll_dig`.
* The tile is hardened with the standard Tiny Tapeout flow. `src/config.json` places the two macros and keeps the
  timing-repair buffers small (no delay cells as buffers, fanout limit 16), which leaves enough room to route the
  tile with only one horizontal routing layer (Metal3) above the cells. The standard cells fill about 80 % of the
  free area, so whether the tile routes well depends on how the placer arranges them. Routability-driven placement
  (which spreads the cells in crowded regions) is switched off: at this fill level it only moves the congestion
  around. With the synthesis strategy `AREA 1`, Metal3 is about 62 % used. After an RTL change, check the Metal3
  usage in the global-routing log (`runs/wokwi/*-openroad-globalrouting/openroad-globalrouting.log`); above about
  70 %, try another `SYNTH_STRATEGY`. `src/project.sdc` adds the timing exceptions: the lock evaluation samples
  FCNT 4 clk cycles after each update, and the I2C byte engine changes state only on SCL edges, which are at least
  13 clk cycles apart at clk = 50 MHz (1 MHz I2C), so those paths are **multicycle paths**.

The tile hardens in about 3 to 5 minutes on a 4-core machine. The sign-off results
(`runs/wokwi/final/metrics.json` and the Tiny Tapeout precheck):

| check | result |
|---|---|
| **DRC** (design rule check: Magic, and KLayout in the precheck) | clean |
| **LVS** (layout versus schematic: the layout matches the netlist) | clean |
| antenna check (long wires that collect charge during manufacturing) | clean |
| standard cells | 1801 cells, 81 % of the area the macros leave free |
| **setup slack** at clk = 50 MHz (time left before the next clock edge), register to register | +10.4 ns typical (25 C, 3.3 V), +0.4 ns slow (125 C, 3.0 V) |
| **hold slack** (data must not change too soon after a clock edge) | at least +0.03 ns at every corner |
| power of the control logic | 6.0 mW typical (default switching activity) |

The only timing warning is on an output pin: the I2C_MODE flag on uo_out[5] (a configuration bit, which only an I2C
write changes) reaches the pin 0.5 ns after the default 4 ns output budget at 125 C and 3.0 V. This does not
matter for a status flag. The slow corner also reports **slew** warnings (slow signal edges on long wires), which
add delay that the setup slack already includes.

## How to test

### Pin mode (no software needed)

1. Feed a 25 MHz clock into `clk`. Hold `rst_n` low for a few cycles, then release it.
2. Set ui[5:0] = N_INT, for example 16 for f_vco = 2 * 25 MHz * 16 = 800 MHz. Set uio[3:2] = 00 (the preset for
   f_pfd = 17.5 to 35 MHz), uio[7] = 0 and uio[6:4] = K, for example 4 for CH0 = 800 MHz / 32 = 25 MHz.
3. When locked, CK_MON (uo[3]) is f_vco / 1024 = 781.25 kHz and FB_MON (uo[2]) is 12.5 MHz.
4. LOCK (uo[1]) uses the default 2^16-cycle gate window (2.6 ms), so it rises about 8 ms after power-up.
5. For a wider loop, set uio[7] = 1 (REF_DBL, f_pfd = 50 MHz), uio[3:2] = 01 and halve N: ui[5:0] = 8 gives
   f_vco = 4 * 25 MHz * 8 = 800 MHz again.

### I2C (register mode)

The bus is standard I2C at 100 kHz, 400 kHz, or up to 1 MHz with clk >= 25 MHz. SDA is **open drain** (the chip
can only pull the line low), so uio[0] and uio[1] need pull-up resistors. With ui[7:6] = 00 the address is 0x30
(write byte 0x60, read byte 0x61).

Example: f_ref = 25 MHz and f_vco = 756.25 MHz, so N = 15.125, N_INT = 15 and N_FRAC = 0.125 * 2^16 = 0x2000.
Use MASH-3 with a narrow fractional-N loop setting and four quadrature clocks at f_vco / 16 = 47.27 MHz. The first
write switches to I2C mode; until then the pin-controlled registers ignore writes. In the listing, S is a start
condition, Sr a repeated start and P a stop:

```
S 0x60 0x00 0x03 P                               CTRL: PLL_EN | I2C_MODE (commits)
S 0x60 0x06 0x02 P                               GATE = 2 (2^12 cycles, 164 us window at 25 MHz)
S 0x60 0x01 0x0F 0x00 0x20 0x30 P                N_INT = 15, N_FRAC = 0x2000 (FRAC1 commits), LOOP_A
S 0x60 0x00 0x0F P                               CTRL: PLL_EN | I2C_MODE | SDM_ORDER = 3 (commits)
S 0x60 0x10 0x13 0x00 0x13 0x02 0x13 0x04 0x13 0x06 P
                                                 CH0..CH3: EN, K = 3, PHASE = 0 / 2 / 4 / 6
S 0x60 0x18 0x07 P                               CLKCTRL: MON_EN | MULTI_OUT | SYNC
S 0x60 0x0C Sr 0x61 [STATUS] P                   wait for bit0 (LOCK)
S 0x60 0x08 Sr 0x61 [F0] [F1] P                  FCNT = 256 * 15.125 = 3872
```

MicroPython (for example on the demo-board RP2040, with SDA/SCL wired to uio[0]/uio[1]):

```python
from machine import I2C
A = 0x30
i2c = I2C(0, freq=400_000)                       # use the pins connected to uio[1:0]
assert i2c.readfrom_mem(A, 0x0F, 1)[0] == 0xA7   # ID
i2c.writeto_mem(A, 0x00, bytes([0x03]))          # PLL_EN | I2C_MODE: registers take writes from now on
f_ref, f_vco = 25e6, 756.25e6
n = f_vco / (2 * f_ref)
frac = round((n % 1) * (1 << 16))
i2c.writeto_mem(A, 0x06, bytes([2]))             # GATE = 2: 2^12-cycle window
# N_INT, FRAC0, FRAC1 (commit), LOOP_A: narrow loop for fractional-N
i2c.writeto_mem(A, 0x01, bytes([int(n), frac & 0xFF, frac >> 8, 0x30]))
i2c.writeto_mem(A, 0x00, bytes([0x0F]))          # PLL_EN | I2C_MODE | MASH-3, commit
# CH0 = f_vco/16, CH1 = CH0 delayed by 1/f_vco (HALF), CH2 = f_vco/32 delayed 3 ckv cycles
i2c.writeto_mem(A, 0x10, bytes([0x13, 0, 0x1B, 0, 0x14, 3, 0x00, 0]))
i2c.writeto_mem(A, 0x18, bytes([0x07]))          # MON_EN | MULTI_OUT | SYNC
status = i2c.readfrom_mem(A, 0x0C, 1)[0]         # bit0 lock, bits5:4 band
fcnt = int.from_bytes(i2c.readfrom_mem(A, 0x08, 2), "little")
print("f_vco ~", 2 * f_ref * fcnt / 256 / 1e6, "MHz")
```

To go back to pin mode, write CTRL with I2C_MODE = 0, for example `S 0x60 0x00 0x01 P`. The pin-controlled
registers then follow the pins again.

**Experimenting with the loop.** In I2C mode, LOOP_A and LOOP_B can be changed while the PLL runs; each write
restarts the lock detector. A simple experiment compares the jitter of CH0 on an oscilloscope, or the lock time
from a frequency step, for a few R1SEL and ICP values. FORCE_UP with VCO_BAND = 0..3 and FCNT measure the top of
every band. Use a short gate window (GATE = 0..2) for fast steps, and a long one for precise readings.

### Simulation

The digital tests use [cocotb](https://www.cocotb.org) (Python testbenches) with the Icarus Verilog simulator.
`cd test && make` runs the 9 system tests: the TT top with the `hackin7_pll_dig` **RTL** (register-transfer-level
Verilog source) and a **behavioral model** of `hackin7_pll_analog` that imitates the charge pump, the loop filter
in every setting, the clamps and the VCO with real numbers. They cover:

* pin-mode integer-N, the I2C registers including the address pins, fractional N = 15.25, and the CH0 divider
* the loop settings: every LOOP_A / LOOP_B field reaches the macros, the loop locks with several settings, and the
  UP/DN monitor
* the reference doubler in pin mode and in register mode
* AUTOBAND, AUTO_RECOVER and FORCE_UP/DN, with CLAMP_DIS = 0 and 1
* the four clock channels: MULTI_OUT, PHASE/HALF offsets after SYNC measured in ckv cycles, EN, and MON_EN

`make -f Makefile.pll_dig` runs the macro unit tests with an ideal `ckv`:

* every N from 4 to 255, fractional averages, the PFD with every PFD_DLY, the reference doubler, prescaler
  self-start, and force
* channel division for every K on every channel
* PHASE/HALF edge timing after SYNC, checked to the exact edge and repeatable
* EN = 0 and all-off staying fully static

`make DUMP_ALL=1` also dumps the macro internals to `tb.fst`. `make GATES=yes` runs the system tests as a
**gate-level simulation**: on the routed tile netlist (copy
`runs/wokwi/final/pnl/tt_um_hackin7_tapeouthackathon.pnl.v` to `test/gate_level_netlist.v`), with the
`hackin7_pll_dig` RTL and the analog model standing in for the two macros. All 9 system tests pass on the final
netlist.

The analog testbenches in `analog/sim` run ngspice with the GF180MCU models:

* `tb_vco.py`, `tb_cp_dc.py` and `tb_div2.py`: VCO tuning and bands, charge-pump DC matching in both current
  ranges, and the divide-by-2 over the corners
* `tb_pll.py` and `analyze_pll.py`: the closed-loop transient
* `tb_pex_vco.py` and `tb_pex_force.py`: post-layout VCO sweeps and FORCE_UP (with and without the clamp) on the
  extracted macro
* `tb_vco_pn.py`: VCO phase noise from a transient-noise simulation
* `loop_model.py`, `loop_opt.py` and `pll_phase_noise.py`: the linear loop model, the pin-mode presets and the
  phase-noise and jitter budget

## External hardware

* A reference clock on `clk` (the TT clock, 25 MHz typical). For the lowest jitter, use a crystal oscillator
  module (see below). With REF_DBL, its duty cycle should be close to 50 %.
* An I2C host with pull-ups on uio[0] (SDA) and uio[1] (SCL), for example the demo-board RP2040. In pin mode only
  the DIP switches are needed.
* An oscilloscope or frequency counter on CH0..CH3, CK_MON and FB_MON. Keep the observed outputs at or below
  ~50 MHz (see "Output pins and noise").

### Reference clock: use an oscillator module, not a bare crystal

The PLL copies the quality of its reference. Phase noise of the reference that lies inside the loop bandwidth
appears at the output multiplied by f_vco / f_ref, which is 20 * log10(f_vco / f_ref) in decibels: about 30 dB at
800 MHz from 25 MHz. A clean reference therefore matters as much as the PLL itself. If the RP2040 on the demo
board generates `clk`, its jitter will probably dominate the few picoseconds of the PLL.

**Recommended: a crystal oscillator module** (**XO**, or a temperature-compensated **TCXO**) driving `clk`. Such a
module is a crystal together with a matched oscillator circuit in one small package, and it outputs a ready-made
logic-level clock. It needs no change to the chip.

**Not supported: a bare crystal.** A bare crystal is only a resonator. It needs an amplifier next to it, the
**crystal oscillator** circuit (usually a **Pierce oscillator**: an inverting amplifier with a feedback resistor,
and the crystal plus two load capacitors in the feedback path). This chip has no such amplifier, and adding one
through either kind of Tiny Tapeout pin has drawbacks:

* **Through the digital pins** (crystal from a `uo` output back to a `ui` input, a so-called gate oscillator):
  not workable. On the way between the pad and the design, every Tiny Tapeout pin passes through the pad buffer
  and the multiplexer that selects the active project. This adds a delay that is a noticeable part of a crystal's
  period, and an amplifier gain and phase that the designer cannot control or simulate. The digital input also has
  no way to be biased at mid-supply, which a Pierce amplifier needs. Such a loop is likely to oscillate at a wrong
  frequency, set by the delay instead of the crystal, or not to start at all. On top of that, a large sine wave on
  a digital input causes slow, noisy switching that adds jitter and couples into neighbouring pins.
* **Through analog pins** (an on-chip Pierce amplifier on two `ua` pins): possible in principle, since the GF180
  Tiny Tapeout flow offers analog pins, but not worth it for this design:
  * Analog pins reach the design through switches with series resistance and capacitance. On earlier Tiny Tapeout
    shuttles this was a few hundred ohms and several pF per pin; the GF180 values would have to be checked. With
    the crystal's load capacitors on the board, the resistance forms a low-pass filter inside the oscillator loop:
    500 Ohm with 20 pF has its corner at 16 MHz, below a 25 MHz crystal. This costs gain and phase, so the
    amplifier needs much more current, and it can fail to start on slow silicon.
  * Analog pins cost extra, and they require the analog tile template and a different power setup.
  * The frequency counter and lock detector measure against `clk`. With a separate crystal reference their gate
    timing would have to move to the reference clock domain.
  * An on-chip oscillator built behind lossy pins is unlikely to reach the phase noise of a commercial XO, so it
    would save one part on the board but give a worse reference.

## Glossary

| term | meaning |
|---|---|
| PLL (phase-locked loop) | A feedback loop that locks an oscillator to a reference clock, so that the oscillator's frequency is an exact multiple of the reference |
| Reference clock (f_ref) | The slow, accurate input clock the PLL locks to; here `clk` |
| f_pfd | The rate at which the phase detector compares: f_ref, or 2 * f_ref with the reference doubler |
| Reference doubler | A circuit that makes one reference edge from each rising and each falling clock edge, doubling the comparison rate |
| VCO (voltage-controlled oscillator) | An oscillator whose frequency is set by a control voltage (Vc) |
| VCO gain (Kv) | How much the VCO frequency changes per volt of control voltage, in Hz/V |
| Feedback divider, prescaler, pulse-swallow counter | Counters that divide the VCO clock down to the reference frequency; a dual-modulus prescaler divides by 2 or 3 at full speed |
| PFD (phase-frequency detector) | Compares the edges of two clocks and outputs up/down pulses as wide as their timing difference |
| Dead zone, reset delay | A range of tiny phase errors that a PFD fails to correct; avoided by a reset delay that gives every comparison a short minimum pulse |
| Charge pump (CP) | Converts PFD pulses into current pulses into the loop filter |
| Loop filter, zero, pole | The resistor-capacitor network that turns charge-pump pulses into a smooth control voltage; its zero (from R1) makes the loop stable, its extra poles filter out the pulses |
| Dual-path control | Splitting the VCO control so that part of it only sees the slow, integrated control voltage |
| Clamp, source follower | A transistor that keeps a voltage from passing a limit; a source follower copies its gate voltage (minus a threshold) to its source |
| Loop bandwidth | How fast the loop corrects errors; noise slower than this is suppressed, faster noise is not |
| Phase margin, peaking | A measure of loop stability; 45 to 60 degrees settles cleanly, lower values overshoot, ring and amplify noise near the loop bandwidth (peaking) |
| Lock | The state where the divided VCO clock matches the reference in frequency and phase |
| Integer-N / fractional-N | Whether the divide ratio N can only be a whole number, or can also have a fractional part |
| Sigma-delta modulator (SDM), MASH | The circuit that picks the sequence of integer divide values whose average is the fractional N; MASH-1-1-1 is a common third-order structure |
| Quantization noise, noise shaping | The error from using whole-number divide values, and the SDM's trick of moving that error to high frequencies |
| Dither | A small random input added to break up repeating patterns that cause spurs |
| Spur | An unwanted tone near the output frequency, for example at the reference frequency (reference spur) |
| Jitter, phase noise | Random timing wobble of clock edges (in ps rms), and the same thing described in the frequency domain (in dBc/Hz) |
| Flicker noise | Transistor noise that grows towards low frequencies (1/f noise); larger transistors have less of it |
| Ring oscillator, Maneatis cell, replica bias | A VCO made of a loop of delay stages; the Maneatis symmetric-load stage and its replica bias give a VCO with good supply-noise rejection |
| TSPC flip-flop | True single-phase clock flip-flop, a fast dynamic flip-flop often used in high-speed dividers |
| Transmission gate | An NMOS and a PMOS transistor in parallel, used as an analog switch |
| Clock domain, CDC, synchronizer | Logic clocked by one clock; passing signals between clocks; flip-flops that pass them safely |
| Hard macro | A block laid out separately and placed in the design as fixed layout |
| Standard cell | A pre-designed logic gate or flip-flop from a library, used by synthesis tools |
| Full custom | Analog or high-speed circuits designed transistor by transistor |
| PDK | Process design kit: the foundry's transistor models, design rules and libraries (here GF180MCU) |
| DRC, LVS, PEX | Design rule check, layout versus schematic, and parasitic extraction: the main layout verification steps |
| Process corners (tt, ss, ff) | Typical, slow and fast transistor variants used to check that a design works on every chip |
| STA (static timing analysis), multicycle path | Checks that every digital signal arrives before the next clock edge; a multicycle path is allowed several clock cycles |
| GDS, LEF | The full layout file, and an abstract view with only the outline and pins |
| PDN | Power distribution network: the grid of wires that carries the supply across the chip |
| Decap | A capacitor between the supply rails that steadies the supply voltage |
| Antenna rule | A manufacturing rule limiting long wires connected to transistor gates |
| Open drain | An output that can only pull low; an external pull-up resistor makes the high level |
