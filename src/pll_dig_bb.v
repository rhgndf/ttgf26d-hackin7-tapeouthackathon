/*
 * Copyright (c) 2026 Hackin7
 * SPDX-License-Identifier: Apache-2.0
 *
 * Black-box declaration of the hackin7_pll_dig hard macro (port list only, see
 * src/pll_dig.v). For synthesis/lint of the TT top level. NOT listed in info.yaml
 * source_files and not used in simulation (simulation uses src/pll_dig.v).
 */

`default_nettype none

/* verilator lint_off UNUSEDSIGNAL */
/* verilator lint_off UNDRIVEN */
(* blackbox *)
module hackin7_pll_dig (
`ifdef USE_POWER_PINS
    inout  wire        VDD,
    inout  wire        VSS,
`endif
    input  wire        ckv,
    input  wire        ref_clk,
    input  wire        rst_n,
    input  wire [7:0]  n_int,
    input  wire [15:0] n_frac,
    input  wire [1:0]  sdm_order,
    input  wire        sdm_dither,
    input  wire        cfg_toggle,
    input  wire        force_up,
    input  wire        force_dn,
    input  wire        ref_dbl,
    input  wire [1:0]  pfd_dly,
    input  wire [3:0]  ch_en,
    input  wire [3:0]  ch_half,
    input  wire [11:0] ch_k,
    input  wire [27:0] ch_phase,
    input  wire        ch_sync,
    input  wire        mon_en,
    output wire        up,
    output wire        dn,
    output wire [3:0]  ch_out,
    output wire        ck_mon,
    output wire        fb_mon,
    output wire        up_mon,
    output wire        dn_mon
);
endmodule
/* verilator lint_on UNDRIVEN */
/* verilator lint_on UNUSEDSIGNAL */
