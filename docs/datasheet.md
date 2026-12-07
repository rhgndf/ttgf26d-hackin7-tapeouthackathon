# tt_um_hackin7_tapeouthackathon

## 300 MHz to 1.2 GHz Fractional-N Frequency Synthesizer with Programmable Loop, Four Phase-Adjustable Outputs and I2C Interface

**PRELIMINARY.** This datasheet describes a design that has not yet been fabricated. All performance figures
come from simulation: post-layout (extracted) simulation for the VCO, transistor-level simulation for the
charge pump and the closed loop, static timing analysis for the digital logic, and a linear model for the loop
dynamics and jitter. Silicon measurements will replace them. The source of every number is listed in the
[Electrical characteristics](#53-electrical-characteristics).

---

## 1 Features

* Integrated VCO, charge pump and loop filter: **no external components** besides the reference clock (a crystal
  oscillator module is recommended; a bare crystal is not supported, see 7.5)
* Output frequency range (VCO, typical silicon): **300 MHz to 1.2 GHz** in four overlapping bands
* **Fractional-N** feedback divider with a 16-bit fractional word
  * 763 Hz frequency resolution at f_pfd = 25 MHz
  * Third-order **MASH-1-1-1 sigma-delta modulator**, order selectable 1 to 3, plus integer-N mode
  * Optional LSB dither and charge-pump offset current for low fractional spurs
* **Programmable loop**, changeable while running:
  * charge-pump current 2.5 uA to 160 uA in two ranges
  * loop-filter zero resistor R1 from 5 kOhm to 160 kOhm, third pole on or off
  * single-path or dual-path VCO control
  * PFD reset delay, charge-pump offset current, reference doubler
  * VCO frequency clamp that can be switched off for overclocking
* Four **pin-selectable loop presets** for f_pfd from 4 MHz to 50 MHz
* Estimated integrated jitter (linear model with simulated noise sources, 12 kHz to 20 MHz, see 5.3):
  3.0 ps rms integer-N at f_pfd = 25 MHz, 1.9 ps rms with the reference doubler, about 21 ps rms fractional-N
* **Four clock outputs**, each with:
  * an independent divider: f_vco / 2 to f_vco / 256 (divide by 2^(K+1), K = 0 to 7)
  * a programmable phase offset with a resolution of one VCO period (1.25 ns at 800 MHz)
  * deterministic phase alignment of all outputs on a SYNC command
* On-chip **frequency counter** and **lock detector**, readable over I2C
* **Automatic VCO band selection** and automatic recovery from VCO overrange
* Open-loop **test modes** (FORCE_UP, FORCE_DN) to measure the top of each VCO band, and PFD up/down monitor outputs
* **I2C target interface**, 100 kHz to 1 MHz; address 0x30 to 0x33, selected with two pins
* **Pin-programmable mode** for integer-N operation without software
* 3.3 V supply, GF180MCU 180 nm CMOS, 2 Tiny Tapeout tiles (346.64 um x 325.36 um)

## 2 Applications

* Teaching and characterization of PLLs, VCOs and sigma-delta modulators, including loop-dynamics experiments
* Clock generation for experiments with high-speed logic, ADCs and SerDes test structures
* Multi-phase and quadrature clock generation
* Frequency synthesis from a low-cost crystal oscillator

## 3 Description

The device is a fractional-N phase-locked loop (PLL) frequency synthesizer. It multiplies the reference clock on
`clk` (up to 50 MHz) up to a VCO frequency of 300 MHz to 1.2 GHz, set in steps of 2 * f_pfd / 65536, where the
phase-detector frequency f_pfd is f_ref or, with the reference doubler, 2 * f_ref. The VCO, charge pump and
third-order loop filter are on chip, and the loop parameters can be programmed.

The VCO output is divided by 2 (`ckv`) and drives the feedback divider and four output channels. Each channel
divides `ckv` by a power of two and can be delayed in steps of one VCO period, so the outputs can be set up as
in-phase, quadrature or arbitrarily skewed clocks. A SYNC command restarts all channels from the same edge.

An I2C interface gives access to all settings and to an on-chip frequency counter, so the VCO frequency can be read
back without a frequency counter instrument. Without a host, the device starts in pin mode, where the input pins
select the integer multiplier, the loop preset, the reference doubler and the output divider.

**Device information**

| item | value |
|---|---|
| design | `tt_um_hackin7_tapeouthackathon` (Tiny Tapeout, GF180MCU shuttle) |
| process | GlobalFoundries GF180MCU (180 nm CMOS), 3.3 V devices |
| area | 2 tiles (1x2), 346.64 um x 325.36 um |
| supply | 3.3 V nominal (3.0 V to 3.6 V) |

**Simplified block diagram**

```
                 ┌──────────────────────────── hackin7_pll_analog ─────────────────────────────┐
 clk ──┬► (x2) ► PFD ─up/dn─► charge pump ──► loop filter ──Vc──► VCO (4 bands) ──► ÷2 ───────┐ │
       │  REF_DBL  ▲ PFD_DLY     ▲ ICP, CP_OFFSET  ▲ R1SEL, R3_BYP  ▲ band, DUAL, CLAMP_DIS     │ │
       │           │                                                                          │ ┘
       │           │                                                                   ckv    │
       │           └── ÷ N_k  (prescaler /2/3 + counter) ◄── MASH-1-1-1 (N_INT, N_FRAC) ◄─────┤
       │                                                                                      │
       │          4 output channels: ÷ 2^K, PHASE, HALF, SYNC  ◄──────────────────────────────┘
       │               └──► CH0 (uo[0]), CH1..CH3 (uo[2..4])
       │
       └──► I2C registers ── frequency counter ── lock detect ── AUTOBAND / AUTO_RECOVER ──► LOCK (uo[1])
```

## 4 Pin configuration and functions

The pins are the standard Tiny Tapeout project pins.

| pin | name | type | description |
|---|---|---|---|
| clk | CLK | I | Reference clock input (f_ref), up to 50 MHz |
| rst_n | RST_N | I | Active-low reset. Resets all registers and dividers |
| ena | ENA | I | Tiny Tapeout design enable (always 1 when the design is selected) |
| ui[5:0] | N_INT[5:0] | I | Pin mode: integer multiplier N_INT (4 to 63). Ignored in I2C mode |
| ui[6] | A0 | I | I2C address bit 0 |
| ui[7] | A1 | I | I2C address bit 1 |
| uio[0] | SDA | I/O, open drain | I2C data. Needs an external pull-up |
| uio[1] | SCL | I | I2C clock. Needs an external pull-up |
| uio[3:2] | PRESET[1:0] | I | Pin mode: loop preset, see 6.3.3 |
| uio[6:4] | K0[2:0] | I | Pin mode: CH0 divider exponent K (CH0 = f_vco / 2^(K+1)) |
| uio[7] | REF_DBL | I | Pin mode: 1 = reference doubler on (f_pfd = 2 * f_ref) |
| uo[0] | CH0 | O | Output channel 0 |
| uo[1] | LOCK | O | Lock indicator (high when locked) |
| uo[2] | FB_MON / CH1 | O | Feedback divider output / 2, or CH1 when MULTI_OUT = 1 |
| uo[3] | CK_MON / CH2 | O | VCO frequency / 1024, or CH2 when MULTI_OUT = 1 |
| uo[4] | REF_MON / CH3 | O | Reference / 2, or CH3 when MULTI_OUT = 1 |
| uo[5] | I2C_MODE / UP_MON | O | High when the registers control the device, or the PFD up output when UPDN_OUT = 1 |
| uo[6] | FCNT_VALID / DN_MON | O | High when the frequency counter holds a valid result, or the PFD down output when UPDN_OUT = 1 |
| uo[7] | FCNT_TICK | O | Toggles at the end of every frequency-counter gate window |

## 5 Specifications

### 5.1 Absolute maximum ratings

The absolute maximum ratings (supply voltage, input voltage, ESD, storage temperature) are those of the Tiny
Tapeout GF180MCU chip and its carrier board. Refer to the Tiny Tapeout documentation.

### 5.2 Recommended operating conditions

| parameter | min | nom | max | unit | notes |
|---|---|---|---|---|---|
| supply voltage | 3.0 | 3.3 | 3.6 | V | |
| junction temperature | -40 | 27 | 125 | C | the VCO range narrows at high temperature, see 5.3 |
| reference frequency f_ref | 4 | 25 | 50 | MHz | 50 MHz is the Tiny Tapeout clock limit. The control logic meets timing at 50 MHz over the full temperature and supply range |
| phase-detector frequency f_pfd | 4 | 25 | 50 | MHz | f_ref, or 2 * f_ref with REF_DBL |
| reference duty cycle with REF_DBL = 1 | 45 | 50 | 55 | % | a duty-cycle error gives a spur at f_ref |
| I2C clock frequency f_SCL | | | 1000 | kHz | f_SCL = 1 MHz needs f_ref >= 25 MHz |

### 5.3 Electrical characteristics

Typical values at 27 C, VDD = 3.3 V, f_ref = 25 MHz. Minimum and maximum values are the extremes of the slow
(ss, 125 C, 3.0 V) and fast (ff, -40 C, 3.6 V) process corners. Source: **PEX** = post-layout simulation of the
extracted analog macro, **SCH** = transistor-level schematic simulation, **STA** = static timing analysis,
**MOD** = linear loop model, **DES** = by design.

#### Reference input and phase detector

| parameter | conditions | min | typ | max | unit | source |
|---|---|---|---|---|---|---|
| PFD frequency f_PFD | f_ref (REF_DBL = 0) or 2 * f_ref (REF_DBL = 1) | 4 | 25 | 50 | MHz | DES |
| PFD type | tri-state, with selectable reset delay | | | | | DES |
| up/down overlap at lock | PFD_DLY = 0 / 1 / 2 / 3, typical corner | | 0.40 / 0.72 / 0.97 / 1.22 | | ns | STA |

#### Charge pump and loop filter

| parameter | conditions | min | typ | max | unit | source |
|---|---|---|---|---|---|---|
| charge-pump current Icp, low range | Icp = 2.5 uA * (ICP[2:0] + 1), ICP[3] = 0 | 2.5 | | 20 | uA | DES |
| charge-pump current Icp, high range | 8 * low range, ICP[3] = 1 | 20 | | 160 | uA | DES |
| high-range current ratio | ICP[3] = 1 versus 0, same ICP[2:0] | | 7.94 | | | SCH |
| offset sink current | CP_OFFSET = 0 / 1 / 2 / 3, as a fraction of 2.5 uA * (ICP[2:0] + 1) | | 0 / 7.25 / 14.5 / 21.75 | | % | SCH |
| R1 | R1SEL = 0 to 5 (plus about 0.3 kOhm switch) | | 5 / 10 / 20 / 40 / 80 / 160 | | kOhm | DES |
| R3 | R3_BYP = 0 / 1 (switch) | | 20 / 0.3 | | kOhm | DES |
| C1, C2 | MOS capacitors | | 24, 0.5 | | pF | DES |
| C3 | 0.2 pF plus the VCO control gates; DUAL = 0 / 1 | | 0.5 / 0.35 | | pF | DES |
| loop bandwidth | preset 0, f_pfd = 25 MHz, nominal Kv | | 2.4 | | MHz | MOD |
| phase margin | preset 0, f_pfd = 25 MHz, nominal Kv | | 49 | | deg | MOD |

The loop bandwidth is proportional to Icp * Kv / N_tot = Icp * (Kv / f_vco) * f_pfd. Kv / f_vco is about 0.75 / V
in every band, so for a given loop setting the bandwidth depends on f_pfd. See 6.3.3 for the presets and
`analog/sim/loop_model.py` for any other setting.

#### VCO

| parameter | conditions | min | typ | max | unit | source |
|---|---|---|---|---|---|---|
| VCO frequency, all bands | typical silicon, clamp on, ICP = 15 | | 0.30 to 1.22 | | GHz | PEX |
| VCO maximum frequency (band 0, at the Vc clamp, ICP = 15) | ss, 125 C, 3.0 V / typical / ff, -40 C, 3.6 V | 0.69 | 1.22 | 1.95 | GHz | PEX |
| VCO maximum frequency (band 0, at the Vc clamp, ICP = 7) | typical | | 1.12 | | GHz | PEX |
| VCO frequency at Vsg = 3.0 V (band 0, CLAMP_DIS = 1) | typical | | 1.53 | | GHz | PEX |
| VCO at Vc = VSS (FORCE_UP, CLAMP_DIS = 1) | typical / ff, -40 C, 3.6 V | | stops | | | PEX |
| VCO gain Kv | band 1 at 800 MHz, typical | | 0.63 | | GHz/V | PEX |
| VCO gain Kv | band 0, typical, Vsg = 1.2 V to the clamp | | 0.62 to 0.90 | | GHz/V | PEX |
| VCO gain Kv | band 3, typical, Vsg = 1.5 V to the clamp | | 0.45 to 0.52 | | GHz/V | PEX |
| number of bands | selected by VCO_BAND or AUTOBAND | | 4 | | | DES |

VCO frequency range per band (MHz), from the frequency at Vsg = VDD - Vc = 1.5 V up to the Vc clamp:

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

#### Dividers and modulator

| parameter | conditions | min | typ | max | unit | source |
|---|---|---|---|---|---|---|
| ckv frequency (= f_vco / 2), divider timing limit | typical corner | | | 714 | MHz | STA |
| divide-by-2 input frequency | typical corner, post-layout | | | 1.5 | GHz | PEX |
| instantaneous divide ratio N_k | N_k = N_INT + y_k | 4 | | 511 | | DES |
| integer part N_INT | integer-N / MASH-3 | 4 / 7 | | 255 | | DES |
| fractional word N_FRAC | | 0 | | 65535 | | DES |
| frequency resolution | 2 * f_pfd / 2^16, f_pfd = 25 MHz | | 763 | | Hz | DES |
| modulator output range y_k | order 1 / 2 / 3 | | 0..1 / -1..2 / -3..4 | | | DES |

#### Closed-loop performance

f_vco = 800 MHz in band 1, f_ref = 25 MHz. Jitter integrated from 12 kHz to 20 MHz (MOD, with the simulated noise of
the VCO and the charge pump; VCO flicker noise not included). Lock: transistor-level simulation of the analog macro
and the PFD with an ideal divider, starting at Vc = VDD - 1.75 V (SCH, no device noise).

| parameter | conditions | min | typ | max | unit | source |
|---|---|---|---|---|---|---|
| VCO phase noise, free-running | 1 MHz offset, thermal noise | | -104 | | dBc/Hz | SCH |
| integrated jitter, integer-N | preset 0, f_pfd = 25 MHz | | 3.0 | | ps rms | MOD |
| integrated jitter, integer-N | preset 1, REF_DBL, f_pfd = 50 MHz | | 1.9 | | ps rms | MOD |
| integrated jitter, fractional-N | LOOP_A = 0x30, f_pfd = 25 MHz | | 28 | | ps rms | MOD |
| integrated jitter, fractional-N | LOOP_A = 0x40, LOOP_B = 0x01, f_pfd = 25 / 50 MHz | | 21 / 12 | | ps rms | MOD |
| settling to 0.4 % (default lock tolerance) | preset 0 / preset 1 | | 0.17 / 0.08 | | us | SCH |
| settling to 0.1 % | preset 0 / preset 1 | | 0.45 / 0.16 | | us | SCH |
| Vc ripple at lock | preset 0 / preset 1 | | 6 / 11 | | mV pk-pk | SCH |
| static phase offset | feedback minus reference edge, preset 0 / preset 1 | | -0.12 / -0.14 | | ns | SCH |
| supply current, analog macro and PFD | at lock, preset 0 / preset 1 | | 4.5 / 4.8 | | mA | SCH |

The LOCK flag follows the frequency counter and rises two to three gate windows after the loop has settled (see
*Frequency counter and lock detector*).

#### Output channels

| parameter | conditions | min | typ | max | unit | source |
|---|---|---|---|---|---|---|
| channel frequency | f_vco / 2^(K+1), K = 0 to 7 | f_vco / 256 | | f_vco / 2 | | DES |
| recommended frequency at an output pin | to limit supply noise and pad distortion | | | 50 | MHz | DES |
| duty cycle | all K | | 50 | | % | DES |
| phase step | HALF = 1 | | 1 / f_vco | | | DES |
| phase range | PHASE = 0 to 2^K - 1 ckv cycles, plus HALF | 0 | | 2^(K+1) - 1 | VCO periods | DES |
| output levels and drive | Tiny Tapeout GPIO pad | | | | | |

#### Frequency counter and lock detector

| parameter | conditions | min | typ | max | unit | source |
|---|---|---|---|---|---|---|
| gate window | 2^(10+GATE) clk cycles, GATE = 0 to 7 | 2^10 | 2^16 | 2^17 | cycles | DES |
| FCNT format | 256 * f_vco / (2 * f_pfd), 8.8 fixed point (= 256 * N in lock) | | | | | DES |
| N resolution per window | 2^(7-GATE-REF_DBL) / 256 | 1/256 | | 1/2 | | DES |
| f_vco resolution per window | f_ref = 25 MHz, GATE = 7 | | 195 | | kHz | DES |
| lock tolerance | \|FCNT - 256 * N\| <= 4 * TOL | | | | | DES |
| lock indication delay | 2 consecutive windows inside the tolerance | | 2 | 3 | windows | DES |

#### Power (estimates)

| parameter | conditions | min | typ | max | unit | source |
|---|---|---|---|---|---|---|
| fast digital macro power | ckv = 714 MHz, default switching activity | | 30 | | mW | STA |
| control logic power | f_ref = 50 MHz, default switching activity | 4.9 | 6.0 | 7.4 | mW | STA |

The digital power figures assume a default switching activity for every net and should be read as upper-bound
estimates. The fast digital macro scales roughly with f_vco.

### 5.4 I2C timing

The I2C interface follows the I2C-bus specification for 7-bit addressing in Standard-mode (100 kHz), Fast-mode
(400 kHz) and Fast-mode Plus (1 MHz). SCL and SDA are sampled with `clk` through two-stage synchronizers and a
two-sample glitch filter. The device never stretches the clock.

| parameter | min | max | unit | notes |
|---|---|---|---|---|
| f_SCL | | 1000 | kHz | verified in simulation with f_ref = 25 MHz and 50 MHz |
| target address | 0x30 | 0x33 | | 0x30 \| {A1, A0} |

### 5.5 Typical characteristics

![VCO tuning curves](images/vco_tuning.png)

*Figure 1. VCO frequency versus control voltage, post-layout, typical corner. The diamonds mark the highest
frequency of each band, set by the Vc clamp.*

![Phase noise](images/phase_noise.png)

*Figure 2. Estimated phase noise at f_vco = 800 MHz (MOD) with the pin-mode presets 0 (f_pfd = 25 MHz) and 1
(reference doubler, f_pfd = 50 MHz), with the contribution of each noise source.*

![Lock transient](images/pll_lock.png)

*Figure 3. Simulated lock transient (SCH) to f_vco = 800 MHz from a 25 MHz reference with the pin-mode presets 0
and 1: f_vco averaged over one reference period, and the VCO control node.*

## 6 Detailed description

### 6.1 Overview

The device is a type-II charge-pump PLL. A tri-state phase-frequency detector (PFD) compares the reference, or the
doubled reference, with the divided VCO clock and drives a charge pump. A passive third-order loop filter
converts the charge-pump current into the VCO control voltage Vc. A differential ring VCO generates f_vco, which
is divided by 2 to `ckv`. A dual-modulus prescaler and a pulse-swallow counter divide `ckv` by N_k, and a
MASH-1-1-1 sigma-delta modulator changes N_k every PFD cycle so that the average divide ratio is
N_INT + N_FRAC / 2^16. In lock:

```
f_vco = 2 * f_pfd * (N_INT + N_FRAC / 2^16),     f_pfd = f_ref * (1 + REF_DBL)
f_CHn = f_vco / 2^(K_n + 1)
```

The design is split into three blocks: a full-custom analog macro (charge pump, loop filter, VCO, divide-by-2), a
fast digital macro running from `ckv` (PFD, dividers, modulator, channels), and the control logic running from
`clk`. See `info.md` for the circuit-level description.

### 6.2 Functional block diagram

```
 clk (f_ref) ─┬────────────────────────────────────────────────────────────────────────┐ ref_clk
              │ control logic (clk domain)                                             │
 ui/uio pins ─┤ I2C target + registers ── N, SDM, REF_DBL, PFD_DLY, channels ──► fast digital macro ◄─┘
              │ pin-mode logic and loop presets                        (ckv domain)
              │ frequency counter ◄─ ck_mon (f_vco/1024)                   │ up/dn  ▲ ckv
              │ lock detect, AUTOBAND, AUTO_RECOVER ── loop settings, band, en ──► analog macro
              └── uo[0..7]: CH0..CH3, LOCK, monitors, status             (CP, loop filter, VCO, /2)

 fast digital macro:
   ref_clk ─► (x2) ─► PFD ─up/dn─► (analog) ─ckv─┬─► /2/3 prescaler ─PRE─► pulse-swallow counter ─FB─┐
                       ▲                         │        ▲ MC                    ▲ P, S             │
                       └──── FB retimed by ckv ◄─┤        └──── MASH-1-1-1 SDM ◄──┴── fbclk ◄────────┘
                                                 └─► ckv/2 timebase + 4 clock channels ─► CH0..CH3, ck_mon
```

### 6.3 Feature description

#### 6.3.1 Phase-frequency detector and reference doubler

The PFD is built from two flip-flops with a common reset. Its reset path has a delay, so both outputs pulse
briefly on every cycle, which keeps the charge pump out of the dead zone. PFD_DLY selects the delay from four taps;
the resulting overlap of `up` and `dn` at lock is given in 5.3. The feedback edge is retimed by a `ckv` flip-flop
before it reaches the PFD, so the feedback period is an exact number of `ckv` cycles.

With REF_DBL = 1, an XOR of `clk` and a delayed copy produces a reference edge on every rising and every falling
edge of `clk`, so f_pfd = 2 * f_ref. Any deviation of the `clk` duty cycle from 50 % makes alternate comparisons
early and late, which appears as a spur at f_ref.

#### 6.3.2 Charge pump

The charge pump steers Icp into or out of the loop filter: UP sinks current (raises f_vco), DN sources it. The
output current sources are eight equal slices with long channels (L = 2 um) for low flicker noise: one slice
gives the low range, Icp = 2.5 uA * (ICP[2:0] + 1), and ICP[3] adds the other seven. A unity-gain buffer keeps the
inactive current sources at the loop-filter voltage, which avoids charge sharing when a switch turns on.

CP_OFFSET adds a constant sink current of 0, 7.5, 15 or 22.5 % of the low-range current 2.5 uA * (ICP[2:0] + 1)
(7.25 % per step in simulation), from long (L = 8 um) devices. The loop then settles with a constant `dn` pulse
that cancels it, so the PFD and charge pump always operate away from zero phase error and away from the point
where up and down overlap. This keeps the up/down current mismatch from folding the modulator's quantization noise
down to low frequencies, at the cost of a higher reference spur. In the high range (ICP[3] = 1) the same absolute
offset is 1/8 of the relative value.

#### 6.3.3 Loop filter and presets

The loop filter is a third-order passive network referenced to VDD: R1 + C1 (main integrator and stabilizing
zero), C2 (first pole) and R3 + C3 (second pole, attenuates reference ripple). It is fully integrated. R1 is
selected from six taps of a resistor string through transmission gates (R1SEL); R1SEL = 6 or 7 disconnects C1,
which leaves the loop without a zero (unstable; for open-loop experiments only). R3_BYP bypasses R3, which turns
the filter into a second-order one with C3 in parallel with C2.

In pin mode, uio[3:2] selects LOOP_A from four presets, each for a range of f_pfd; LOOP_B is 0. Loop bandwidth
and phase margin are given for the nominal Kv at both ends of the range (MOD):

| PRESET | f_pfd | R1 | Icp | R3 | LOOP_A | loop bandwidth | phase margin |
|---|---|---|---|---|---|---|---|
| 0 | 17.5 to 35 MHz | 10 kOhm | 80 uA | bypassed | 0x9B | 1.7 to 3.3 MHz | 46 to 51 deg |
| 1 | 35 to 50 MHz | 5 kOhm | 160 uA | bypassed | 0x8F | 3.5 to 4.9 MHz | 46 to 49 deg |
| 2 | 8.5 to 17.5 MHz | 40 kOhm | 20 uA | bypassed | 0xB7 | 0.8 to 1.5 MHz | 48 to 51 deg |
| 3 | 4 to 8.5 MHz | 80 kOhm | 10 uA | bypassed | 0xC3 | 0.4 to 0.7 MHz | 48 to 51 deg |

Every preset keeps at least 39 deg of phase margin and at most 3.5 dB of closed-loop peaking with Kv 35 % below or
above nominal. Within these limits the presets are the settings with the lowest integer-N jitter (5.3). The presets
are integer-N settings; fractional-N needs a narrower loop (see 7.1).

#### 6.3.4 VCO, band selection, dual path and clamp

The VCO is a four-stage differential ring oscillator with symmetric loads and replica bias. It is tuned by
Vsg = VDD - Vc: a lower Vc gives a higher frequency. Switched capacitors split the range into four overlapping
bands; band 0 is the fastest. The band is chosen by VCO_BAND (CONFIG2[1:0]) or, with AUTOBAND = 1, by a search
(see 6.3.9).

The Vc-controlled half of each load is split in two. With DUAL = 0 both halves follow Vc. With DUAL = 1 one half
follows the C1 node instead, which carries only the integrated part of the control; above the loop-filter zero
the VCO gain seen by R1, R3 and their noise is then halved, while the tuning curve stays the same.

Two NMOS source followers clamp Vc and the C1 node at about 0.86 V, which sets the top frequency of each band (see
the VCO table and Figure 1) below the divider timing limit. CLAMP_DIS = 1 turns both clamps off (see 6.3.10).

#### 6.3.5 Divide-by-2

A true single-phase clock (TSPC) flip-flop divides the VCO by 2. Its output `ckv` has close to 50 % duty cycle and
is the clock for everything downstream.

#### 6.3.6 Feedback divider and sigma-delta modulator

The feedback divider is a /2 /3 dual-modulus prescaler followed by a pulse-swallow counter. Together they divide
`ckv` by any integer N_k from 4 to 511.

The MASH-1-1-1 modulator adds a sequence y_k to N_INT so that the average of N_k equals N_INT + N_FRAC / 2^16:

| SDM_ORDER | mode | y_k range | N_INT range for N_k in 4..511 |
|---|---|---|---|
| 0 | integer-N | 0 | 4 to 255 |
| 1 | first order | 0 to 1 | 4 to 255 |
| 2 | second order (MASH-1-1) | -1 to 2 | 5 to 255 |
| 3 | third order (MASH-1-1-1) | -3 to 4 | 7 to 255 |

Higher orders push the quantization noise further out in frequency, where the loop filter removes it, but use a
wider spread of divide ratios. DITHER = 1 sets the LSB of the fractional input, which breaks up periodic patterns
(idle tones) for fractions with few set bits.

N_INT, N_FRAC, SDM_ORDER, DITHER and REF_DBL are **double-buffered**: they are loaded together at a feedback-cycle
boundary after a commit (a write to CTRL or FRAC1). The other registers act immediately.

#### 6.3.7 Output channels

Each of the four channels divides `ckv` by 2^K (K = 0 to 7), with 50 % duty cycle. PHASE delays the channel by
PHASE mod 2^K `ckv` cycles, and HALF adds a further half `ckv` cycle (one VCO period) through a falling-edge
flip-flop. After a SYNC (CLKCTRL bit 0), the rising edges of channel n are at

```
t = t0 + (PHASE_n mod 2^K_n) + HALF_n / 2 + m * 2^K_n      (in ckv cycles)
```

for every channel and every K, so the phase relationships are repeatable. Write the channel settings first, then
SYNC. A disabled channel holds its state and its output stays low. When all channels and the monitors are off,
the channel timebase stops as well, which removes its switching noise.

CH0 is always on uo[0]. CH1 to CH3 appear on uo[2] to uo[4] when MULTI_OUT = 1; otherwise these pins carry the
monitor clocks. With UPDN_OUT = 1, uo[5] and uo[6] carry copies of the PFD `up` and `dn` outputs.

#### 6.3.8 Frequency counter and lock detector

The frequency counter counts edges of CK_MON (f_vco / 1024) during a gate window of 2^(10+GATE) reference cycles,
each edge weighted by 2^(7-GATE-REF_DBL), and reports FCNT = 256 * f_vco / (2 * f_pfd), so that FCNT = 256 * N in
lock (8.8 fixed point). A window in which the configuration changed is discarded. FCNT_VALID shows that FCNT holds
a valid result, and FCNT_TICK toggles at the end of every window. FCNT does not change during an I2C read, so the
two FCNT bytes always belong together. With REF_DBL = 1, GATE = 7 is not usable (FCNT stays 0).

LOCK goes high after two consecutive windows with |FCNT - 256 * N| <= 4 * TOL and low after the first window
outside the tolerance. The comparison uses N_FRAC truncated to 8 bits (ignored for SDM_ORDER = 0). This is a
frequency lock detector: it confirms the average frequency, not the phase.

#### 6.3.9 AUTOBAND and AUTO_RECOVER

* **AUTOBAND** (CONFIG2[3]): if LOCK does not go high within 4 windows, the next band is tried, in the order 1,
  2, 0, 3. The search stops at the first band that locks. STATUS[5:4] shows the band in use.
* **AUTO_RECOVER** (CONFIG2[2]): if the loop is not locked and FCNT stays above 1.25 times the target for two
  windows, the PLL is disabled for one window and then restarted. This recovers from a VCO that runs faster than
  the dividers can follow, as long as the counter still reads the high frequency. STATUS[3] is high during
  recovery.

#### 6.3.10 Open-loop test modes and clamp disable

FORCE_UP (CONFIG2[4]) holds the charge pump on in the up direction, and FORCE_DN (CONFIG2[5]) in the down
direction. Setting both holds Vc at its present value. The frequency counter keeps measuring, so the maximum
frequency of each band can be read out, and a band's frequency at any Vc on the way up by clearing FORCE_UP early
(both bits set). Lock detection, AUTOBAND and AUTO_RECOVER are paused while a force bit is set. The force bits work
in I2C mode only.

| mode | CLAMP_DIS = 0 (default) | CLAMP_DIS = 1 |
|---|---|---|
| FORCE_UP | Vc falls to the clamp: the top of the band, about 1.1 GHz (ICP = 7) to 1.2 GHz (ICP = 15) in band 0 (typical) | Vc falls to VSS (the charge-pump limit). On the way the VCO passes its highest frequencies (about 1.5 GHz in band 0, typical); at VSS the ring stops in bands 1 to 3 and may stop in band 0, and FCNT then reads 0 |
| FORCE_DN | Vc rises to VDD and the VCO stops (it does not run below its start-up frequency, about 300 MHz in band 0); FCNT reads 0 | the same |

CLAMP_DIS (LOOP_B[5]) switches off the clamps on Vc and on the C1 node together, so that the VCO can be
overclocked beyond the band maximum.

> **Caution: CLAMP_DIS = 1.**
> * The VCO can exceed the timing limits of the prescaler and dividers (ckv = 714 MHz, f_vco = 1.43 GHz, typical
>   corner; lower on slow silicon), and the divide-by-2 stops following at about 1.5 GHz.
> * If the dividers miscount, the loop sees a feedback clock that is too slow and can **stick at the maximum
>   frequency**.
> * Near Vc = VSS the ring oscillator stops. If the loop pushes Vc that far, there are no feedback edges and the
>   loop **sticks with the VCO stopped**.
> * **AUTO_RECOVER may not detect either case**, because the frequency counter then reads a low, wrong or zero
>   value instead of a too-high one.
> * **PLL_EN = 0, or a reset, recovers it**: the loop filter is pulled to VDD, the VCO stops and the dividers are
>   reset. A reset also clears CLAMP_DIS.
>
> The same caution applies to FORCE_UP on fast silicon at low temperature, which can reach about 1.95 GHz even
> with the clamp on. To recover from FORCE_UP, set FORCE_DN instead, or clear and set PLL_EN.

### 6.4 Device functional modes

| mode | entered by | behaviour |
|---|---|---|
| **pin mode** | reset; CTRL.I2C_MODE = 0 | Integer-N. N_INT = ui[5:0], REF_DBL = uio[7], LOOP_A = preset uio[3:2], LOOP_B = 0, CH0 with K = uio[6:4], monitors on, AUTOBAND and AUTO_RECOVER on. A change of ui[5:0] or uio[7] is applied within 256 clk cycles. The pin-controlled registers read back these values and ignore writes, except a CTRL write that sets I2C_MODE |
| **I2C mode** | CTRL.I2C_MODE = 1 | All settings from the registers. On entry, the registers hold the pin-mode values, so the PLL keeps running unchanged |
| **power-down** | CTRL.PLL_EN = 0 (I2C mode) | Loop filter pulled to VDD, VCO stopped, dividers held in reset. Registers and I2C stay active |
| **open loop** | CONFIG2.FORCE_UP or FORCE_DN = 1 (I2C mode) | Charge pump forced, see 6.3.10 |

### 6.5 Programming

The device is an I2C target with the 7-bit address 0x30 | {A1, A0} (0x30 to 0x33), set by ui[7:6].

* **Write**: START, address + W, register pointer, data, data, ..., STOP. The pointer increments after every byte.
* **Read**: START, address + W, register pointer, repeated START, address + R, data, data, ..., NACK, STOP. A read
  without a pointer write starts at the current pointer.
* The pointer is 5 bits wide and wraps from 0x1F to 0x00. Reserved addresses read 0 and ignore writes.
* **Write CTRL with I2C_MODE = 1 first.** In pin mode, writes to CTRL (unless they set I2C_MODE), N_INT, LOOP_A,
  LOOP_B, CONFIG2, CHn_CFG and CLKCTRL bits 3:1 are ignored. A burst write starting at CTRL works, because the CTRL
  byte is applied before the following bytes.
* Writing CTRL (0x00) or FRAC1 (0x03) **commits** N_INT, N_FRAC, SDM_ORDER, DITHER and REF_DBL. Commits are
  applied at most once per 256 clk cycles; a later commit is held until then. A burst write to 0x01 to 0x03
  therefore updates N in one step.
* A write to any register from 0x00 to 0x07, or to 0x0D, restarts the lock detector and discards the current gate
  window.

### 6.6 Register map

| addr | name | access | reset | bit 7 | bit 6 | bit 5 | bit 4 | bit 3 | bit 2 | bit 1 | bit 0 |
|---|---|---|---|---|---|---|---|---|---|---|---|
| 0x00 | CTRL | R/W | 0x01 | - | - | REF_DBL | DITHER | SDM_ORDER[1] | SDM_ORDER[0] | I2C_MODE | PLL_EN |
| 0x01 | N_INT | R/W | 0x10 | N_INT[7:0] | | | | | | | |
| 0x02 | FRAC0 | R/W | 0x00 | N_FRAC[7:0] | | | | | | | |
| 0x03 | FRAC1 | R/W | 0x00 | N_FRAC[15:8] | | | | | | | |
| 0x04 | LOOP_A | R/W | 0x9B | R3_BYP | R1SEL[2] | R1SEL[1] | R1SEL[0] | ICP[3] | ICP[2] | ICP[1] | ICP[0] |
| 0x05 | LOOP_B | R/W | 0x00 | - | - | CLAMP_DIS | PFD_DLY[1] | PFD_DLY[0] | CP_OFFSET[1] | CP_OFFSET[0] | DUAL |
| 0x06 | GATE | R/W | 0x06 | - | - | - | - | - | GATE[2] | GATE[1] | GATE[0] |
| 0x07 | TOL | R/W | 0x04 | TOL[7:0] | | | | | | | |
| 0x08 | FCNT0 | R | - | FCNT[7:0] | | | | | | | |
| 0x09 | FCNT1 | R | - | FCNT[15:8] | | | | | | | |
| 0x0C | STATUS | R | - | - | - | BAND[1] | BAND[0] | RECOVER | I2C_MODE | FCNT_VALID | LOCK |
| 0x0D | CONFIG2 | R/W | 0x0D | - | - | FORCE_DN | FORCE_UP | AUTOBAND | AUTO_RECOVER | VCO_BAND[1] | VCO_BAND[0] |
| 0x0F | ID | R | 0xA7 | ID[7:0] | | | | | | | |
| 0x10 | CH0_CFG | R/W | 0x14 | - | - | - | EN | HALF | K[2] | K[1] | K[0] |
| 0x11 | CH0_PHASE | R/W | 0x00 | - | PHASE[6:0] | | | | | | |
| 0x12 | CH1_CFG | R/W | 0x00 | as CH0_CFG | | | | | | | |
| 0x13 | CH1_PHASE | R/W | 0x00 | as CH0_PHASE | | | | | | | |
| 0x14 | CH2_CFG | R/W | 0x00 | as CH0_CFG | | | | | | | |
| 0x15 | CH2_PHASE | R/W | 0x00 | as CH0_PHASE | | | | | | | |
| 0x16 | CH3_CFG | R/W | 0x00 | as CH0_CFG | | | | | | | |
| 0x17 | CH3_PHASE | R/W | 0x00 | as CH0_PHASE | | | | | | | |
| 0x18 | CLKCTRL | R/W | 0x04 | - | - | - | - | UPDN_OUT | MON_EN | MULTI_OUT | SYNC |

Addresses 0x0A, 0x0B, 0x0E and 0x19 to 0x1F are reserved. No register clamps its value: settings outside the
ranges in section 5 are passed to the hardware unchanged, which allows experiments beyond the specified range.
The reset values are those of pin mode with all pins low; in pin mode, the pin-controlled registers read back the
values set by the pins.

#### 6.6.1 CTRL (0x00), reset 0x01

Writing this register commits N_INT, N_FRAC, SDM_ORDER, DITHER and REF_DBL. In pin mode, a write is accepted only
if it sets I2C_MODE.

| bit | field | description |
|---|---|---|
| 7:6 | - | Reserved, read 0 |
| 5 | REF_DBL | 1 = reference doubler on: f_pfd = 2 * f_ref. Pin mode: uio[7] |
| 4 | DITHER | 1 = set the LSB of the modulator input to break up idle tones |
| 3:2 | SDM_ORDER | 0 = integer-N, 1 = first order, 2 = MASH-1-1, 3 = MASH-1-1-1 |
| 1 | I2C_MODE | 0 = pin mode, 1 = I2C mode (registers control the device) |
| 0 | PLL_EN | 1 = PLL running. 0 = power-down: loop filter to VDD, VCO stopped, dividers in reset (I2C mode only) |

#### 6.6.2 N_INT (0x01), reset 0x10

| bit | field | description |
|---|---|---|
| 7:0 | N_INT | Integer part of N. Valid range 4 to 255 (7 to 255 for SDM_ORDER = 3). Applied on commit. Pin mode: ui[5:0] |

#### 6.6.3 FRAC0 (0x02) and FRAC1 (0x03), reset 0x00

| bit | field | description |
|---|---|---|
| 7:0 | N_FRAC[7:0] (FRAC0), N_FRAC[15:8] (FRAC1) | Fractional part of N, N_FRAC / 65536. Writing FRAC1 commits |

#### 6.6.4 LOOP_A (0x04), reset 0x9B

| bit | field | description |
|---|---|---|
| 7 | R3_BYP | 0 = R3 (20 kOhm) in the loop filter, third-order filter. 1 = R3 bypassed |
| 6:4 | R1SEL | R1 = 5, 10, 20, 40, 80, 160 kOhm for R1SEL = 0 to 5. 6, 7 = C1 disconnected (no zero, unstable) |
| 3:0 | ICP | Charge-pump current: Icp = 2.5 uA * (ICP[2:0] + 1), times 8 when ICP[3] = 1 |

Pin mode: the preset selected by uio[3:2] (6.3.3). The reset value is preset 0.

#### 6.6.5 LOOP_B (0x05), reset 0x00

| bit | field | description |
|---|---|---|
| 7:6 | - | Reserved, read 0 |
| 5 | CLAMP_DIS | 1 = both VCO control clamps off (overclocking). See the caution in 6.3.10 |
| 4:3 | PFD_DLY | PFD reset delay: up/down overlap 0.40 / 0.72 / 0.97 / 1.22 ns |
| 2:1 | CP_OFFSET | Offset sink current: 0 / 7.5 / 15 / 22.5 % of 2.5 uA * (ICP[2:0] + 1) |
| 0 | DUAL | 1 = dual-path VCO control: half of the VCO control on the C1 node |

Pin mode: 0x00.

#### 6.6.6 GATE (0x06), reset 0x06

| bit | field | description |
|---|---|---|
| 7:3 | - | Reserved, read 0 |
| 2:0 | GATE | Frequency-counter gate window = 2^(10+GATE) clk cycles (1024 to 131072). With REF_DBL = 1, use GATE <= 6 |

#### 6.6.7 TOL (0x07), reset 0x04

| bit | field | description |
|---|---|---|
| 7:0 | TOL | Lock tolerance: LOCK requires \|FCNT - 256 * N\| <= 4 * TOL. One unit of TOL is 1/64 of N, which is 781 kHz of f_vco at f_pfd = 25 MHz |

#### 6.6.8 FCNT0 (0x08) and FCNT1 (0x09), read only

| bit | field | description |
|---|---|---|
| 15:0 | FCNT | Measured divide ratio, FCNT = 256 * f_vco / (2 * f_pfd) (8.8 fixed point; equals 256 * N in lock). Read both bytes in one transfer |

#### 6.6.9 STATUS (0x0C), read only

| bit | field | description |
|---|---|---|
| 7:6 | - | Reserved, read 0 |
| 5:4 | BAND | VCO band in use |
| 3 | RECOVER | 1 = AUTO_RECOVER is restarting the PLL |
| 2 | I2C_MODE | Copy of CTRL.I2C_MODE |
| 1 | FCNT_VALID | 1 = FCNT holds a valid measurement |
| 0 | LOCK | 1 = frequency within the lock tolerance |

#### 6.6.10 CONFIG2 (0x0D), reset 0x0D

| bit | field | description |
|---|---|---|
| 7:6 | - | Reserved, read 0 |
| 5 | FORCE_DN | 1 = force the charge pump down: Vc goes to VDD and the VCO stops. I2C mode only |
| 4 | FORCE_UP | 1 = force the charge pump up (highest frequency, see 6.3.10). Both FORCE bits = 1: hold Vc. I2C mode only |
| 3 | AUTOBAND | 1 = search the VCO band automatically |
| 2 | AUTO_RECOVER | 1 = restart the PLL when the VCO runs too fast |
| 1:0 | VCO_BAND | VCO band when AUTOBAND = 0, and starting band of the search. 0 = fastest, 3 = slowest |

#### 6.6.11 ID (0x0F), read only

| bit | field | description |
|---|---|---|
| 7:0 | ID | Always 0xA7 |

#### 6.6.12 CHn_CFG (0x10, 0x12, 0x14, 0x16), reset 0x14 for CH0, 0x00 for CH1 to CH3

| bit | field | description |
|---|---|---|
| 7:5 | - | Reserved, read 0 |
| 4 | EN | 1 = channel enabled. A newly enabled channel starts at the next SYNC |
| 3 | HALF | 1 = delay by half a ckv cycle (one VCO period). With K = 0 this inverts the output |
| 2:0 | K | Divider exponent: f_CHn = f_vco / 2^(K+1) |

Pin mode: CH0_CFG = 0x10 | uio[6:4], CH1_CFG to CH3_CFG = 0.

#### 6.6.13 CHn_PHASE (0x11, 0x13, 0x15, 0x17), reset 0x00

| bit | field | description |
|---|---|---|
| 7 | - | Reserved, read 0 |
| 6:0 | PHASE | Delay in ckv cycles (two VCO periods each), modulo 2^K |

#### 6.6.14 CLKCTRL (0x18), reset 0x04

| bit | field | description |
|---|---|---|
| 7:4 | - | Reserved, read 0 |
| 3 | UPDN_OUT | 1 = PFD up / down copies on uo[5] / uo[6] (while MON_EN = 1). 0 = I2C_MODE and FCNT_VALID on these pins |
| 2 | MON_EN | 1 = enable the frequency counter and the monitor clocks. 0 = counter, LOCK, AUTOBAND and AUTO_RECOVER stop |
| 1 | MULTI_OUT | 1 = CH1 to CH3 on uo[2] to uo[4]. 0 = FB_MON, CK_MON and REF_MON on these pins |
| 0 | SYNC | Write 1 to restart all channels in phase. Always reads 0. Works in pin mode too |

Pin mode: bits 3:1 = 0, 1, 0 (MON_EN only).

## 7 Application and implementation

### 7.1 Frequency planning

1. **Choose f_vco.** It must lie inside one band at the expected temperature (see 5.3). For the full temperature
   range keep f_vco between about 0.4 GHz and 0.7 GHz; at room temperature 0.3 GHz to 1.2 GHz is available.
   If an output frequency below 300 MHz is needed, choose a higher f_vco and divide it with the output channel.
2. **Choose f_pfd.** A higher f_pfd allows a wider loop and lowers the in-band noise. With f_ref <= 25 MHz and a
   clean 50 % duty cycle, REF_DBL = 1 doubles f_pfd.
3. **Compute N** = f_vco / (2 * f_pfd). Then N_INT = floor(N) and N_FRAC = round((N - N_INT) * 65536). The actual
   frequency is f_vco = 2 * f_pfd * (N_INT + N_FRAC / 65536).
4. **Choose the mode.** If N_FRAC = 0, use SDM_ORDER = 0 (integer-N). Otherwise use SDM_ORDER = 3, and try
   DITHER = 1 or CP_OFFSET if spurs appear.
5. **Choose the loop.** For integer-N, the preset for your f_pfd (6.3.3) is the low-jitter choice. For
   fractional-N, use a narrow loop: LOOP_A = 0x30 (ICP = 2.5 uA, R1 = 40 kOhm, R3 in the filter) gives about 340 kHz
   at f_pfd = 25 MHz with 56 deg phase margin and about 28 ps rms jitter. With DUAL (LOOP_A = 0x40, LOOP_B = 0x01)
   the estimate drops to about 21 ps (5.3). `analog/sim/loop_model.py` gives the bandwidth and phase margin of any
   setting; aim for 45 to 60 deg.
6. **Choose the output dividers.** f_CHn = f_vco / 2^(K+1). Keep outputs that leave the chip at or below 50 MHz.
7. **Choose the phases.** Delay in VCO periods = 2 * (PHASE mod 2^K) + HALF.

Example: f_ref = 25 MHz, f_vco = 756.25 MHz. N = 15.125, N_INT = 15 (0x0F), N_FRAC = 8192 (0x2000), fractional
mode. Four quadrature outputs at 47.27 MHz use K = 3 and PHASE = 0, 2, 4 and 6.

### 7.2 Typical application

```
                 3.3 V
                   │
               ┌───┴───┐  pull-ups, e.g. 2.2 kOhm
               │       │
 ┌────────┐    │       │    ┌──────────────────────────────┐
 │  host  │────┴── SDA ┼───►│ uio[0] SDA       CH0  uo[0]  ├──► clock out, 50 MHz or less
 │ (I2C)  │─────── SCL ┴───►│ uio[1] SCL       LOCK uo[1]  ├──► LED or host
 └────────┘                 │                  CH1..CH3    ├──► uo[2..4]
 ┌────────┐                 │                  uo[2..4]    │
 │ 25 MHz │────────────────►│ clk                          │
 │ clock  │                 │ ui[7:6] A1, A0  ◄── strap low for address 0x30
 └────────┘                 └──────────────────────────────┘
```

On the Tiny Tapeout demo board, the RP2040 can act as the I2C host and as the clock source.

Initialization sequence (I2C), for the example in 7.1:

```
1. write 0x00 = 0x03        PLL_EN | I2C_MODE: leave pin mode first
2. write 0x06 = 0x02        GATE = 2 (2^12 cycles, 164 us window), for faster lock indication
3. write 0x01..0x04 = 0x0F 0x00 0x20 0x30     N_INT = 15, N_FRAC = 0x2000 (commits), LOOP_A
4. write 0x00 = 0x0F        PLL_EN | I2C_MODE | SDM_ORDER = 3 (commits)
5. write 0x10..0x17 = 0x13 0x00 0x13 0x02 0x13 0x04 0x13 0x06    CH0..CH3: EN, K = 3, PHASE 0/2/4/6
6. write 0x18 = 0x07        MON_EN | MULTI_OUT | SYNC
7. poll 0x0C until bit 0 (LOCK) = 1
8. read 0x08..0x09          FCNT = 3872 (= 256 * 15.125)
```

### 7.3 Power-up and reset

After reset the device is in pin mode with the PLL enabled. In pin mode, LOCK uses the default gate window of
2^16 clk cycles (2.6 ms at 25 MHz) and rises after two to three windows. A shorter gate (GATE = 2, writable in pin
mode too) gives a lock indication within about 0.5 ms.

The loop always starts from the lowest frequency after reset or PLL_EN, because the loop filter is pulled to VDD
while the PLL is disabled.

### 7.4 Board and system recommendations

* Use a clean reference: reference phase noise inside the loop bandwidth is multiplied by 20 log10(f_vco / f_ref)
  at the output.
* Route fast outputs as short traces with a series resistor near the chip, and enable only the outputs you need.
  Static outputs add no noise.
* Do not leave FORCE_UP or CLAMP_DIS set on unknown silicon; see the caution in 6.3.10.

### 7.5 Reference clock source

Drive `clk` with a crystal oscillator module (XO or TCXO) with a logic-level output. Reference phase noise inside
the loop bandwidth reaches the output raised by 20 log10(f_vco / f_ref), about 30 dB at 800 MHz from 25 MHz, so the
reference usually sets the close-in phase noise. A clock generated by a microcontroller, such as the demo-board
RP2040, is adequate for functional tests but will dominate the jitter. With REF_DBL, the duty cycle of the
reference matters as well.

The device has **no crystal oscillator** and does not support a bare crystal:

| connection | status | reason |
|---|---|---|
| crystal between a digital output and a digital input (gate oscillator) | not workable | The Tiny Tapeout pad buffers and project multiplexer add a delay that is a noticeable part of the crystal period, and a gain and phase that cannot be controlled or simulated. The input cannot be biased at mid-supply. The loop is likely to oscillate at a delay-set frequency or not start, and the slow sine edges on a digital input add jitter and crosstalk |
| crystal on two analog pins with an on-chip Pierce amplifier | not implemented | The series resistance and capacitance of the analog pin path form a low-pass filter inside the oscillator loop (for example 500 Ohm with a 20 pF load capacitor: corner at 16 MHz), which costs loop gain and phase and needs a much larger amplifier current. Analog pins also cost extra, need the analog tile template, and would move the frequency counter timebase to a new clock domain. The result would not improve on an XO module |
| crystal oscillator module into `clk` | **recommended** | Best phase noise, no chip change |

## 8 Layout

![Tile layout](images/chip.png)

*Figure 4. Layout of the 1x2 tile. The fast digital macro (bottom left, mirrored) and the analog macro (bottom
right) sit side by side so that the up, dn and ckv connections are short and straight; the control logic fills the
top.*

| block | size | content |
|---|---|---|
| analog macro `hackin7_pll_analog` | 124.32 um x 152.88 um | VCO, divide-by-2, charge pump, programmable loop filter, clamps, bias, supply decoupling |
| fast digital macro `hackin7_pll_dig` | 204 um x 185 um | PFD with reference doubler and reset-delay select, prescaler, pulse-swallow counter, MASH modulator, output channels |
| control logic | rest of the tile | I2C, registers, loop presets, frequency counter, lock detect |

## 9 Device and documentation support

* `docs/info.md`: design description for readers new to PLLs, with a glossary
* `analog/xschem`, `analog/spice`: schematics and netlists of the analog macro
* `analog/sim`: ngspice testbenches, post-layout results (`pex_*.txt`), the loop model (`loop_model.py`, with a
  calculator for any LOOP_A / LOOP_B setting) and the phase-noise budget (`pll_phase_noise.py`)
* `src`: Verilog sources and timing constraints; `test`: cocotb testbenches
* `hard/pll_dig`, `analog/layout`: hardening and layout flows for the two macros
