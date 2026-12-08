/*
 * Copyright (c) 2026 Hackin7
 * SPDX-License-Identifier: Apache-2.0
 *
 * Black-box declaration of the full-custom hackin7_pll_analog macro (port list only).
 *   up/dn       : charge pump (up raises f_vco, dn lowers it)
 *   pll_en      : enable (0: VCO stopped, ckv low, loop filter discharged)
 *   icp3..0     : charge-pump current, Icp = (icp[2:0] + 1) * 2.5 uA, x8 with icp3
 *   cpoff1..0   : constant charge-pump offset sink (binary weighted, 0..3 units)
 *   band1..0    : VCO band, 0 = fastest .. 3 = slowest
 *   rs5..0      : one-hot R1 tap (5k, 10k, 20k, 40k, 80k, 160k); none: C1 disconnected
 *   r3byp       : bypass R3 (removes the third pole)
 *   dual        : dual-path VCO control (coarse load halves follow the C1 node)
 *   clamp_dis   : disable the control-voltage clamps
 *   ckv         : f_vco / 2 (TSPC divide-by-2 after the VCO)
 * NOT listed in info.yaml source_files; simulation uses test/pll_analog_model.v.
 */

`default_nettype none

/* verilator lint_off UNUSEDSIGNAL */
/* verilator lint_off UNDRIVEN */
(* blackbox *)
module hackin7_pll_analog (
`ifdef USE_POWER_PINS
    inout  wire vdd,
    inout  wire vss,
`endif
    input  wire up,
    input  wire dn,
    input  wire pll_en,
    input  wire icp0,
    input  wire icp1,
    input  wire icp2,
    input  wire icp3,
    input  wire cpoff0,
    input  wire cpoff1,
    input  wire band0,
    input  wire band1,
    input  wire rs0,
    input  wire rs1,
    input  wire rs2,
    input  wire rs3,
    input  wire rs4,
    input  wire rs5,
    input  wire r3byp,
    input  wire dual,
    input  wire clamp_dis,
    output wire ckv
);
endmodule
/* verilator lint_on UNDRIVEN */
/* verilator lint_on UNUSEDSIGNAL */
