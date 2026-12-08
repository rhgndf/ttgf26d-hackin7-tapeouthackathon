/*
 * Copyright (c) 2026 Hackin7
 * SPDX-License-Identifier: Apache-2.0
 *
 * hackin7_pll_dig : fast digital part of the fractional-N PLL (hard macro next to the
 * full-custom hackin7_pll_analog macro in the TT tile). All modules in this file carry
 * the hackin7_ prefix (unique GDS cell names in the shuttle merge).
 *
 * Hardened separately with the 3.3 V cells (gf180mcu_as_sc_mcu7t3v3).
 * See pll_dig.sdc for the matching timing constraints.
 *
 * The analog macro divides the VCO by 2 (TSPC) before its ckv output:
 *   f_ckv = f_vco / 2 = 250 .. 750 MHz   (f_vco = 500 .. 1500 MHz)
 *
 * Clock domains
 *   ckv    : f_vco/2 (<= 750 MHz). Prescaler, FB retiming, clock-channel output stages.
 *            At most one gate between ckv flops.
 *   pre    : prescaler output = ckv/2 or ckv/3 (<= 375 MHz). Pulse-swallow counter.
 *   fbclk  : frame clock, one rising edge per feedback period (= f_ref when locked).
 *            Sigma-delta modulator + config register.
 *   hck    : ckv/2 (<= 375 MHz), only running while a clock channel or the monitor is
 *            enabled. Clock-channel counters, SYNC, CK_MON counter.
 *   ref_clk: reference, only used by the PFD (directly, or doubled: ref_dbl).
 *
 * Feedback division per frame k (in ckv cycles): N_k = n_int + y_k (y_k = MASH output)
 *   f_vco = 2 * f_ref * (n_int + n_frac / 2^16)        (locked, fractional)
 *   N_k = 2*P + S,  P = N_k >> 1, S = N_k[0]; the prescaler divides by 3 in the second
 *   PRE cycle of the frame when S = 1, by 2 otherwise.
 *
 * Hardware limits (documented, NOT enforced in logic; out-of-range values give a
 * wrong or wrapped division, nothing breaks permanently):
 *   N_k (9-bit, modulo 512) must satisfy P = N_k >> 1 >= 2, i.e. 4 <= N_k <= 511.
 *   With order 3 (y_k = -3..+4) this means 7 <= n_int <= 255 for fractional N,
 *   with order 0 (integer-N) 4 <= n_int <= 255. A frame with P < 2 wraps the 8-bit
 *   P counter (frame of ~2*256 ckv cycles).
 *
 * Configuration: n_int / n_frac / sdm_order / sdm_dither come straight from the TT
 * register file and are loaded atomically into the fbclk domain (u_sdm) when
 * cfg_toggle changes (2-flop resync). The clock-channel settings are quasi-static
 * (see hackin7_pll_clkgen); ch_sync is a toggle, resynchronized in the hck domain.
 *
 * PFD: explicit gf180mcu_as_sc_mcu7t3v3 cells (instances u_pfd_*, keep / dont_touch),
 * simulated from the generated cell models (test/gf180mcu_as_sc_mcu7t3v3_cells.v).
 * up / dn are the Q outputs of the two PFD flops. force_up / force_dn act on the
 * asynchronous set / clear pins of these flops (open-loop mode). pfd_dly selects the
 * reset delay (the time both outputs are high at lock), ref_dbl clocks the up flop on
 * both reference edges (f_pfd = 2 f_ref).
 */

`default_nettype none
`ifdef USE_POWER_PINS
`define HACKIN7_PWR .VPW(VSS), .VNW(VDD), .VDD(VDD), .VSS(VSS),
`else
`define HACKIN7_PWR
`endif

module hackin7_pll_dig (
`ifdef USE_POWER_PINS
    inout  wire        VDD,
    inout  wire        VSS,
`endif
    input  wire        ckv,         // f_vco / 2 from hackin7_pll_analog
    input  wire        ref_clk,     // reference clock (PFD only)
    input  wire        rst_n,       // async active-low reset (de-assert synchronized per domain)
    input  wire [7:0]  n_int,       // integer part of N (ckv cycles) (quasi-static, loaded on cfg_toggle)
    input  wire [15:0] n_frac,      // fractional part of N / 2^16    (quasi-static, loaded on cfg_toggle)
    input  wire [1:0]  sdm_order,   // 0 int-N, 1..3 MASH order       (quasi-static, loaded on cfg_toggle)
    input  wire        sdm_dither,  // LSB dither                     (quasi-static, loaded on cfg_toggle)
    input  wire        cfg_toggle,  // toggles on every config change (resynchronized into fbclk domain)
    input  wire        force_up,    // open loop: up = 1, dn = 0 (both force bits: up = dn = 0)
    input  wire        force_dn,    // open loop: up = 0, dn = 1
    input  wire        ref_dbl,     // 1: PFD reference = both edges of ref_clk (f_pfd = 2 f_ref)
    input  wire [1:0]  pfd_dly,     // PFD reset delay: 0 shortest, 1..3 = +1 / +3 / +5 buffers
    input  wire [3:0]  ch_en,       // clock channel enable          (quasi-static, 0->1 applied at SYNC)
    input  wire [3:0]  ch_half,     // +1/2 ckv cycle delay          (quasi-static)
    input  wire [11:0] ch_k,        // {K3, K2, K1, K0}: f_ch = f_ckv / 2^K  (quasi-static)
    input  wire [27:0] ch_phase,    // {PH3 .. PH0}, 7 bit each: delay in ckv cycles (loaded at SYNC)
    input  wire        ch_sync,     // toggle: SYNC request (resynchronized into the hck domain)
    input  wire        mon_en,      // 1: ck_mon / fb_mon run (0: static)  (quasi-static)
    output wire        up,          // PFD up   (to charge pump, raises f_vco), PFD flop Q
    output wire        dn,          // PFD down (to charge pump, lowers f_vco), PFD flop Q
    output wire [3:0]  ch_out,      // clock channel outputs
    output wire        ck_mon,      // f_ckv / 512 = f_vco / 1024 (while mon_en = 1)
    output wire        fb_mon,      // feedback clock / 2          (while mon_en = 1)
    output wire        up_mon,      // copies of up / dn for an output pin (while mon_en = 1)
    output wire        dn_mon
);

  // ---------------------------------------------------------------------------
  // Clocks / resets
  // ---------------------------------------------------------------------------
  // (* keep *): stable net names for the generated clocks in pll_dig.sdc
  (* keep *) wire pre;     // prescaler output clock (DMP flop "b")
  (* keep *) wire fbclk;   // frame clock (PRE-domain flop "first")
  wire       rst_v_n;      // reset, ckv domain
  wire       rst_p_n;      // reset, PRE domain
  wire       rst_f_n;      // reset, fbclk domain

  hackin7_pll_rst_sync u_rs_v (.clk(ckv),   .arst_n(rst_n), .rst_n_o(rst_v_n));
  hackin7_pll_rst_sync u_rs_p (.clk(pre),   .arst_n(rst_n), .rst_n_o(rst_p_n));
  hackin7_pll_rst_sync u_rs_f (.clk(fbclk), .arst_n(rst_n), .rst_n_o(rst_f_n));

  // ---------------------------------------------------------------------------
  // Dual-modulus prescaler /2 /3 (ckv domain) + FB retiming
  // ---------------------------------------------------------------------------
  wire mc;                 // modulus control from PRE domain (1 = next PRE cycle is /3)
  wire smp;                // DMP flag: 1 in the ckv cycle that ends with a PRE rising edge
  wire fb_last;            // PRE-domain flag: 1 in the last PRE cycle of a frame
  reg  fb_rt;              // FB retimed to ckv -> PFD

  hackin7_pll_dmp23 u_dmp (
      .ckv  (ckv),
      .rst_n(rst_v_n),
      .mc   (mc),
      .pre  (pre),
      .smp  (smp)
  );

  // FB retiming: on every PRE rising edge (smp = 1 in the ckv cycle before it) sample
  // the PRE-domain flag "last" launched by the previous PRE edge. fb_rt is 1 in the
  // first PRE cycle of a frame and rises exactly on the ckv edge of the frame boundary
  // (zero latency, frames are exactly N_k ckv cycles apart). D input = one MUX2.
  always @(posedge ckv or negedge rst_v_n)
    if (!rst_v_n)  fb_rt <= 1'b0;
    else if (smp)  fb_rt <= fb_last;

  // ---------------------------------------------------------------------------
  // Pulse-swallow counter (PRE domain)
  // ---------------------------------------------------------------------------
  wire [7:0] p_load;       // P for the next frame (from the fbclk domain)
  wire       s_load;       // S for the next frame (from the fbclk domain)

  hackin7_pll_swallow u_swc (
      .pre    (pre),
      .rst_n  (rst_p_n),
      .p_load (p_load),
      .s_load (s_load),
      .mon_en (mon_en),
      .mc     (mc),
      .first  (fbclk),
      .last   (fb_last),
      .fb_mon (fb_mon)
  );

  // ---------------------------------------------------------------------------
  // Sigma-delta modulator + config (fbclk domain)
  // ---------------------------------------------------------------------------
  hackin7_pll_sdm u_sdm (
      .clk        (fbclk),
      .rst_n      (rst_f_n),
      .n_int      (n_int),
      .n_frac     (n_frac),
      .sdm_order  (sdm_order),
      .sdm_dither (sdm_dither),
      .cfg_toggle (cfg_toggle),
      .p_load     (p_load),
      .s_load     (s_load)
  );

  // ---------------------------------------------------------------------------
  // Reference doubler (ref_dbl = 1): ref2 = ref_clk XOR (ref_clk delayed by 3 buffers),
  // a ~0.5 ns pulse after every edge of ref_clk, so the up flop sees two rising edges
  // per reference period. The duty cycle of ref_clk then sets the spacing of the PFD
  // edges (a duty-cycle error gives a spur at f_ref).
  // ---------------------------------------------------------------------------
  wire ref_d1, ref_d2, ref_d3, ref_d3b;   // delay chain
  wire ref2;                              // doubled reference (pulses)
  wire ref_pfd;                           // clock of the up flop

  // ---------------------------------------------------------------------------
  // PFD (tri-state, ref_pfd -> up, fb_rt -> dn, common reset with selectable delay)
  //   up/dn flops: D = 1, async clear RN, async preset SN; up / dn = flop Q outputs
  //   r0 = ~(up & dn); taps r1 / r3 / r5 = r0 after 1 / 3 / 5 buffers
  //   rstn = r0 | (s1 & r1) | (s3 & r3) | (s5 & r5)   (s* one-hot from pfd_dly = 1 / 2 / 3)
  //     -> the reset asserts when the slowest selected tap falls and releases as soon
  //        as r0 rises. pfd_dly = 0: nand2 -> nor2 -> nor2 -> RN (shortest).
  //   open-loop force (static) through the async pins:
  //     up flop: RN = rstn & ~force_dn   SN = ~(force_up & ~force_dn)
  //     dn flop: RN = rstn & ~force_up   SN = ~(force_dn & ~force_up)
  //   force_up only: up = 1 (set), dn = 0 (clear); force_dn only: the opposite;
  //   both: up = dn = 0 (both cleared, no set). Never set and clear on one flop
  //   statically.
  // ---------------------------------------------------------------------------
  wire pfd_r0, pfd_r1, pfd_r2, pfd_r3, pfd_r4, pfd_r5;   // ~(up & dn) and its delayed taps
  wire pfd_t1, pfd_t3, pfd_t5;   // ~(s & tap)
  wire pfd_x;                    // (s1 & r1) | (s3 & r3) | (s5 & r5)
  wire pfd_rst;                  // ~rstn = ~(r0 | x)
  wire rn_up, sn_up;             // async clear / preset of the up flop
  wire rn_dn, sn_dn;             // async clear / preset of the dn flop
  wire s1 = (pfd_dly == 2'd1);
  wire s3 = (pfd_dly == 2'd2);
  wire s5 = (pfd_dly == 2'd3);

  (* keep *) gf180mcu_as_sc_mcu7t3v3__buff_2 u_pfd_db0 (`HACKIN7_PWR .A(ref_clk), .Y(ref_d1));
  (* keep *) gf180mcu_as_sc_mcu7t3v3__buff_2 u_pfd_db1 (`HACKIN7_PWR .A(ref_d1), .Y(ref_d2));
  (* keep *) gf180mcu_as_sc_mcu7t3v3__buff_2 u_pfd_db2 (`HACKIN7_PWR .A(ref_d2), .Y(ref_d3));
  (* keep *) gf180mcu_as_sc_mcu7t3v3__inv_2  u_pfd_dbi (`HACKIN7_PWR .A(ref_d3), .Y(ref_d3b));
  (* keep *) gf180mcu_as_sc_mcu7t3v3__xnor2_2 u_pfd_dbx (`HACKIN7_PWR .A(ref_clk), .B(ref_d3b), .Y(ref2));
  (* keep *) gf180mcu_as_sc_mcu7t3v3__mux2_2 u_pfd_dbm (`HACKIN7_PWR .A(ref_clk), .B(ref2), .S(ref_dbl), .Y(ref_pfd));

  (* keep *) gf180mcu_as_sc_mcu7t3v3__dfsrtp_2 u_pfd_up (`HACKIN7_PWR
      .CLK(ref_pfd), .D(1'b1), .RN(rn_up), .SN(sn_up), .Q(up));
  (* keep *) gf180mcu_as_sc_mcu7t3v3__dfsrtp_2 u_pfd_dn (`HACKIN7_PWR
      .CLK(fb_rt), .D(1'b1), .RN(rn_dn), .SN(sn_dn), .Q(dn));
  (* keep *) gf180mcu_as_sc_mcu7t3v3__nand2_2 u_pfd_nand (`HACKIN7_PWR .A(up), .B(dn), .Y(pfd_r0));
  (* keep *) gf180mcu_as_sc_mcu7t3v3__buff_2 u_pfd_dly0 (`HACKIN7_PWR .A(pfd_r0), .Y(pfd_r1));
  (* keep *) gf180mcu_as_sc_mcu7t3v3__buff_2 u_pfd_dly1 (`HACKIN7_PWR .A(pfd_r1), .Y(pfd_r2));
  (* keep *) gf180mcu_as_sc_mcu7t3v3__buff_2 u_pfd_dly2 (`HACKIN7_PWR .A(pfd_r2), .Y(pfd_r3));
  (* keep *) gf180mcu_as_sc_mcu7t3v3__buff_2 u_pfd_dly3 (`HACKIN7_PWR .A(pfd_r3), .Y(pfd_r4));
  (* keep *) gf180mcu_as_sc_mcu7t3v3__buff_2 u_pfd_dly4 (`HACKIN7_PWR .A(pfd_r4), .Y(pfd_r5));
  (* keep *) gf180mcu_as_sc_mcu7t3v3__nand2_2 u_pfd_tap1 (`HACKIN7_PWR .A(s1), .B(pfd_r1), .Y(pfd_t1));
  (* keep *) gf180mcu_as_sc_mcu7t3v3__nand2_2 u_pfd_tap3 (`HACKIN7_PWR .A(s3), .B(pfd_r3), .Y(pfd_t3));
  (* keep *) gf180mcu_as_sc_mcu7t3v3__nand2_2 u_pfd_tap5 (`HACKIN7_PWR .A(s5), .B(pfd_r5), .Y(pfd_t5));
  (* keep *) gf180mcu_as_sc_mcu7t3v3__nand3_2 u_pfd_tor (`HACKIN7_PWR
      .A(pfd_t1), .B(pfd_t3), .C(pfd_t5), .Y(pfd_x));
  (* keep *) gf180mcu_as_sc_mcu7t3v3__nor2_2 u_pfd_rst (`HACKIN7_PWR .A(pfd_r0), .B(pfd_x), .Y(pfd_rst));
  (* keep *) gf180mcu_as_sc_mcu7t3v3__nor2_2 u_pfd_rnu (`HACKIN7_PWR .A(pfd_rst), .B(force_dn), .Y(rn_up));
  (* keep *) gf180mcu_as_sc_mcu7t3v3__nor2_2 u_pfd_rnd (`HACKIN7_PWR .A(pfd_rst), .B(force_up), .Y(rn_dn));
  // nand2b: Y = A | ~B
  (* keep *) gf180mcu_as_sc_mcu7t3v3__nand2b_2 u_pfd_snu (`HACKIN7_PWR .A(force_dn), .B(force_up), .Y(sn_up));
  (* keep *) gf180mcu_as_sc_mcu7t3v3__nand2b_2 u_pfd_snd (`HACKIN7_PWR .A(force_up), .B(force_dn), .Y(sn_dn));

  // up / dn monitor copies (gated, so they are static while the monitors are off)
  assign up_mon = up & mon_en;
  assign dn_mon = dn & mon_en;

  // ---------------------------------------------------------------------------
  // Clock channels + CK_MON (ckv and hck domains)
  // ---------------------------------------------------------------------------
  // NCH: number of implemented clock channels. 4 = CH0..CH3. Set to 3 to drop CH3
  // (saves ~1.4k um2; the ports stay 4 wide, ch_out[3] = 0). Keep project.v NCH equal.
  localparam NCH = 4;

  hackin7_pll_clkgen #(.NCH(NCH)) u_ckg (
      .ckv     (ckv),
      .arst_n  (rst_n),
      .rst_v_n (rst_v_n),
      .ch_en   (ch_en),
      .ch_half (ch_half),
      .ch_k    (ch_k),
      .ch_phase(ch_phase),
      .ch_sync (ch_sync),
      .mon_en  (mon_en),
      .ch_out  (ch_out),
      .ck_mon  (ck_mon)
  );

endmodule


// =============================================================================
// Reset synchronizer: asynchronous assert, synchronous de-assert (2 flops)
// =============================================================================
module hackin7_pll_rst_sync (
    input  wire clk,
    input  wire arst_n,
    output wire rst_n_o
);
  reg [1:0] s;
  always @(posedge clk or negedge arst_n)
    if (!arst_n) s <= 2'b00;
    else         s <= {s[0], 1'b1};
  assign rst_n_o = s[1];
endmodule


// =============================================================================
// Dual-modulus prescaler /2 (mc=0) or /3 (mc=1), fully synchronous to ckv.
//
//   a <= ~(a | c)      NOR2
//   c <= a & mc        AND2  (mc sampled only when a = 1)
//   b <= a             wire  (PRE clock source, drives only the PRE clock tree)
//
//   state (a c):  /2: 00 10 | 00 ...        /3: 00 10 01 | 00 ...
//   PRE = b rises on the ckv edge leaving state 10, which is also the edge on which
//   MC is sampled. MC is launched by the previous PRE edge -> one PRE cycle (>= 2 ckv
//   cycles, 2.67 ns @ 750 MHz) for PRE clock-tree insertion + clk->q of the MC flop.
//   The MC sampled on a PRE edge selects the length of the PRE cycle that starts there.
//   smp = a: 1 in the ckv cycle that ends with a PRE rising edge.
//   Every one of the 8 states of (a, b, c) reaches the main cycle within 3 ckv cycles
//   (self-starting; checked by test_pll_dig.test_dmp_self_start).
//   Max logic depth between ckv flops: 1 gate.
// =============================================================================
module hackin7_pll_dmp23 (
    input  wire ckv,
    input  wire rst_n,
    input  wire mc,
    output wire pre,
    output wire smp
);
  reg a, b, c;
  always @(posedge ckv or negedge rst_n)
    if (!rst_n) begin
      a <= 1'b0;
      b <= 1'b0;
      c <= 1'b0;
    end else begin
      a <= ~(a | c);
      c <= a & mc;
      b <= a;
    end
  assign pre = b;
  assign smp = a;
endmodule


// =============================================================================
// Pulse-swallow counter, PRE domain (<= 375 MHz).
//   pc   : down counter P .. 1 (PRE cycles left in the frame), loaded at frame start
//   last : 1 in the last PRE cycle of the frame (registered)
//   mc   : 1 in PRE cycle 0 when S = 1 -> PRE cycle 1 is /3 (the DMP samples MC on the
//          PRE edge that ends the cycle)
//   fb_mon: frame clock / 2 (toggles at every frame start while mon_en = 1)
//   first: 1 in PRE cycle 0. Its rising edge is the frame boundary (exactly N_k ckv
//          cycles apart) and is used as the frame clock fbclk (clock only).
//   pc has no reset: last is held at 1 during reset, so pc is loaded on every PRE
//   edge until the first frame starts.
// Needs P >= 2 (N_k >= 4); not enforced (a smaller P wraps the counter).
// =============================================================================
module hackin7_pll_swallow (
    input  wire       pre,
    input  wire       rst_n,
    input  wire [7:0] p_load,   // P
    input  wire       s_load,   // S
    input  wire       mon_en,   // fb_mon toggles only while 1 (quasi-static)
    output reg        mc,
    output reg        first,
    output reg        last,
    output reg        fb_mon
);
  reg [7:0] pc;

  always @(posedge pre or negedge rst_n)
    if (!rst_n) begin
      last   <= 1'b1;          // first PRE edge after reset starts a frame
      mc     <= 1'b0;
      first  <= 1'b0;
      fb_mon <= 1'b0;
    end else begin
      first  <= last;
      last   <= ~last & (pc == 8'd2);
      mc     <= last & s_load;
      if (last & mon_en) fb_mon <= ~fb_mon;
    end

  always @(posedge pre)
    if (last) pc <= p_load;    // frame start: load next P
    else      pc <= pc - 8'd1;
endmodule


// =============================================================================
// MASH-1-1-1 sigma-delta modulator, 16-bit, pipelined, clocked by fbclk.
//
//   Stage i adds the *registered* residue of stage i-1 (no cascaded adders):
//     C1 = X - (1-z^-1)E1, C2 = z^-1 E1 - (1-z^-1)E2, C3 = z^-1 E2 - (1-z^-1)E3
//   Noise cancellation with matched delays:
//     Y = z^-2 C1 + z^-1 (1-z^-1) C2 + (1-z^-1)^2 C3 = z^-2 X - (1-z^-1)^3 E3
//   Output ranges: order1 0..1, order2 -1..+2, order3 -3..+4.
//   Stage 3 uses the W3 MSBs of the stage-2 residue (W3 < 16 truncates; the
//   truncation error is second-order shaped and stays far below the third-order
//   MASH noise at all offsets of interest).
//   Dither: LSB dither, X = n_frac | 1 -> odd input, maximum sequence length 2^16
//   for every input (breaks the short idle-tone cycles), mean error < 2^-16.
//   N_k = (n_int + y_k) mod 512 (no clamp), output as P = N_k >> 1, S = N_k[0].
//   P/S are combinational from fbclk-domain flops; they are used at the next frame
//   start, >= 2 PRE cycles later (multicycle path, see pll_dig.sdc).
//
//   The config is loaded only when the resynchronized cfg_toggle changes (and while
//   init = 1). init is held at 1 by the reset and stays 1 for the first three fbclk
//   edges (two while the reset synchronizer releases, one after). Config and datapath
//   flops have no asynchronous reset: they are loaded / cleared synchronously while
//   init = 1, and N_k is forced to 16 while init = 1 so that P/S are defined before
//   the config and the carry pipeline are.
// =============================================================================
module hackin7_pll_sdm #(
    parameter W3 = 8            // stage-3 width (uses the W3 MSBs of the stage-2 residue)
) (
    input  wire        clk,
    input  wire        rst_n,
    input  wire [7:0]  n_int,
    input  wire [15:0] n_frac,
    input  wire [1:0]  sdm_order,
    input  wire        sdm_dither,
    input  wire        cfg_toggle,
    output wire [7:0]  p_load,
    output wire        s_load
);
  // config resync / atomic load
  reg        tg1, tg2, tg3, init;
  reg [7:0]  nint_r;
  reg [15:0] frac_r;
  reg [1:0]  ord_r;
  reg        dith_r;
  // accumulators / carry delays
  reg [15:0]     acc1, acc2;
  reg [W3-1:0]   acc3;
  reg            c1d1, c1d2;
  reg            c2d1, c2d2;
  reg            c3d1, c3d2;

  wire          load = init | (tg2 ^ tg3);
  wire [15:0]   x    = {frac_r[15:1], frac_r[0] | dith_r};
  wire [16:0]   s1   = {1'b0, acc1} + {1'b0, x};
  wire [16:0]   s2   = {1'b0, acc2} + {1'b0, acc1};
  wire [W3:0]   s3   = {1'b0, acc3} + {1'b0, acc2[15:16-W3]};
  wire          c1   = s1[16];
  wire          c2   = s2[16];
  wire          c3   = s3[W3];

  // noise cancellation network (4-bit two's complement), stages masked by the order
  wire       o1 = (ord_r != 2'd0);
  wire       o2 = ord_r[1];
  wire       o3 = (ord_r == 2'd3);
  wire [3:0] y  = {3'd0, c1d2 & o1}
                + {3'd0, c2d1 & o2} - {3'd0, c2d2 & o2}
                + {3'd0, c3 & o3} - {2'd0, c3d1 & o3, 1'b0} + {3'd0, c3d2 & o3};
  wire [8:0] nk = {1'b0, nint_r} + {{5{y[3]}}, y};             // modulo 512
  wire [8:0] nc = init ? 9'd16 : nk;
  assign p_load = nc[8:1];
  assign s_load = nc[0];

  always @(posedge clk or negedge rst_n)
    if (!rst_n) begin
      tg1  <= 1'b0;
      tg2  <= 1'b0;
      tg3  <= 1'b0;
      init <= 1'b1;
    end else begin
      tg1  <= cfg_toggle;
      tg2  <= tg1;
      tg3  <= tg2;
      init <= 1'b0;
    end

  always @(posedge clk) begin
    if (load) begin
      nint_r <= n_int;
      frac_r <= n_frac;
      ord_r  <= sdm_order;
      dith_r <= sdm_dither;
    end
    if (init) begin            // synchronous clear (fbclk edges 1..3 after reset)
      acc1 <= 16'd0;
      acc2 <= 16'd0;
      acc3 <= {W3{1'b0}};
    end else begin
      acc1 <= s1[15:0];
      acc2 <= s2[15:0];
      acc3 <= s3[W3-1:0];
    end
    c1d1 <= c1;  c1d2 <= c1d1;
    c2d1 <= c2;  c2d2 <= c2d1;
    c3d1 <= c3;  c3d2 <= c3d1;
  end
endmodule


// =============================================================================
// Clock channels (4x) + CK_MON.
//
// Shared timebase
//   q, qn, hck (ckv domain): q toggles every ckv cycle while hen = 1 (any channel
//   enabled or mon_en; 2-flop resynchronized). hck <= ~q is a copy of q that only
//   drives the clock pins of the hck domain (hck = ckv/2, generated clock in the SDC).
//   While running hck == q; q = 1 in the ckv cycle that starts with an hck rising edge.
//   Nothing in this module toggles while all channels and the monitor are off: q stops
//   at 0 (NOR), so qn = 0 blocks every channel's ckv stage, and hck stops high after
//   at least two more rising edges (enough to clear run / o of the disabled channels).
//
//   hck domain:
//     SYNC resynchronizer (3 flops) -> ld (one hck cycle; also 1 from reset until the
//     first hck edge, i.e. reset acts as a SYNC).
//     {tm, t}: 8-bit timebase, cleared by ld. t (5 bit) counts every hck cycle (channel
//     phase reference), tm (3 bit) only while mon_en = 1. CK_MON = tm[2]
//     (f_hck / 256 = f_ckv / 512 = f_vco / 1024; one irregular period at a SYNC).
//
// Per channel (hackin7_pll_chan), see there. All channels start at the same hck edge
// (ld), so their relative phases are deterministic:
//   rising edges of channel i at  t = t_sync + L + (PHASE_i mod 2^K_i) + HALF_i/2
//   (ckv cycles, K_i >= 1, same constant L for all channels and K).
// =============================================================================
module hackin7_pll_clkgen #(
    parameter NCH = 4               // implemented channels (3 or 4); ports stay 4 wide
) (
    input  wire        ckv,
    input  wire        arst_n,      // raw asynchronous reset (hck-domain flops)
    input  wire        rst_v_n,     // ckv-domain reset (synchronized de-assert)
    input  wire [3:0]  ch_en,
    input  wire [3:0]  ch_half,
    input  wire [11:0] ch_k,
    input  wire [27:0] ch_phase,
    input  wire        ch_sync,
    input  wire        mon_en,
    output wire [3:0]  ch_out,
    output wire        ck_mon
);
  // ---- ckv domain: hck enable resync and the ckv/2 phase -----------------------
  localparam [3:0] CHM = (NCH > 3) ? 4'b1111 : 4'b0111;
  wire hen = (|(ch_en & CHM)) | mon_en;   // quasi-static
  reg  hs1, hs2n;                   // resynchronizer (hs2n = ~hen, resynchronized)
  reg  q, qn;
  (* keep *) reg hck;               // hck clock source (net name used in pll_dig.sdc)

  always @(posedge ckv or negedge rst_v_n)
    if (!rst_v_n) begin
      hs1  <= 1'b0;
      hs2n <= 1'b1;
      q    <= 1'b0;
      hck  <= 1'b1;                 // = ~q: no hck edge until q toggles
    end else begin
      hs1  <= hen;
      hs2n <= ~hs1;                 // INV
      q    <= ~(q | hs2n);          // NOR: toggle while hen, stop at 0
      hck  <= ~q;                   // INV
    end

  always @(posedge ckv)
    qn <= q;                        // = ~q (wire)

  // ---- hck domain: SYNC, timebase ------------------------------------------------
  reg       sy1, sy2, sy3;
  reg       ld;                     // load all channels (one hck cycle)
  reg [4:0] t;                      // timebase (channel phase reference)
  reg [2:0] tm;                     // CK_MON counter (t extension, runs with mon_en)
  reg       tc;                     // t == 31

  // Async reset by the raw rst_n: hck is stopped (q/hck held by rst_v_n) whenever
  // rst_n is released, so the release is never close to an hck edge.
  always @(posedge hck or negedge arst_n)
    if (!arst_n) begin
      sy1 <= 1'b0;
      sy2 <= 1'b0;
      sy3 <= 1'b0;
      ld  <= 1'b1;
      tm  <= 3'd0;
    end else begin
      sy1 <= ch_sync;
      sy2 <= sy1;
      sy3 <= sy2;
      ld  <= sy2 ^ sy3;
      if (ld) tm <= 3'd0;
      else    tm <= tm + {2'd0, tc & mon_en};
    end

  // t: no reset needed (cleared by ld, which is 1 at the first hck edge).
  // tc: registered carry, 1 while t = 31 (keeps the tm path short)
  always @(posedge hck) begin
    if (ld) t <= 5'd0;
    else    t <= t + 5'd1;
    tc <= ~ld & (t == 5'd30);
  end

  assign ck_mon = tm[2];

  // ---- channels -----------------------------------------------------------------
  genvar i;
  generate
    for (i = 0; i < 4; i = i + 1) begin : g_ch
      if (i < NCH) begin : g_on
      hackin7_pll_chan u_ch (
          .ckv    (ckv),
          .hck    (hck),
          .arst_n (arst_n),
          .rst_v_n(rst_v_n),
          .qn     (qn),
          .ld     (ld),
          .t      (t),
          .tn     (~t),
          .en     (ch_en[i]),
          .half   (ch_half[i]),
          .k      (ch_k[3*i+2:3*i]),
          .ph     (ch_phase[7*i+6:7*i]),
          .out    (ch_out[i])
      );
      end else begin : g_off
        assign ch_out[i] = 1'b0;
        /* verilator lint_off UNUSEDSIGNAL */
        wire _unused = &{1'b0, ch_en[i], ch_half[i], ch_k[3*i+2:3*i], ch_phase[7*i+6:7*i]};
        /* verilator lint_on UNUSEDSIGNAL */
      end
    end
  endgenerate
endmodule


// =============================================================================
// One clock channel: f_out = f_ckv / 2^K, delay PHASE (+ 1/2 with HALF) ckv cycles.
//
// hck domain (ckv/2; T = hck cycles since SYNC, PH = PHASE[6:1] = coarse delay)
//   run : en, set only by ld (SYNC / reset), cleared at once when en = 0 (o with it)
//   o   : channel waveform at hck resolution, K >= 2:
//           o(T) = 1  <=>  (T - PH - 1) mod 2^(K-1)  <  2^(K-2)
//         loaded with o(0) = PHASE[K-1] by ld, then toggled whenever
//           T mod 2^(K-2) == PH mod 2^(K-2)    (masked compare of t[K-3:0])
//         K <= 1: o = 1 while running (enable for the K = 0 / K = 1 paths)
//         The compare is one AO22 per timebase bit with quasi-static inputs that are 0
//         while run = 0, so the compare logic of a stopped channel does not switch.
// ckv domain (at most one gate between ckv flops; hck -> ckv paths are 2 ckv cycles)
//   qs <= qn & s           s = run & (K != 1); qs = q while a K != 1 channel runs
//   fa <= qs&fa | qn&o     AO22: K != 1: capture o on the ckv edge that is an hck
//                          rising edge (qn = 1 before it), hold for 2 cycles;
//                          K = 1: fa <= qn (toggles every ckv cycle)
//   fb <= fa               fa delayed one ckv cycle
//   r  <= PH0 ? fb : fa    MUX2 (static select): PHASE[0] = fine delay (1 ckv cycle)
//   rn <= r  @negedge      dfxtn: HALF = r delayed by 1/2 ckv cycle
// output (combinational, static selects, glitch free):
//   K >= 1: HALF ? rn : r
//   K = 0 : HALF ? (~ckv & r) : (ckv & rn)     (r / rn = enables, change while the
//                                               gated clock is low)
//   forced low while the ckv-domain reset is active.
// Disabled (run = 0): o = 0, qs = 0 -> fa, fb, r, rn settle to 0 and stay static,
// output low. With hck stopped (all channels + monitor off) qn = 0 holds them at 0.
// =============================================================================
module hackin7_pll_chan (
    input  wire       ckv,
    input  wire       hck,
    input  wire       arst_n,
    input  wire       rst_v_n,
    input  wire       qn,             // ~q: 1 in the ckv cycle that ends with an hck rising edge
    input  wire       ld,
    input  wire [4:0] t,
    input  wire [4:0] tn,             // ~t
    input  wire       en,
    input  wire       half,
    input  wire [2:0] k,
    input  wire [6:0] ph,
    output wire       out
);
  // ---- hck domain ----------------------------------------------------------------
  reg        run, o;
  // compare mask: bit i of t takes part for K >= i + 3
  wire [4:0] msk  = {k == 3'd7, k >= 3'd6, k >= 3'd5, k >= 3'd4, k >= 3'd3};
  // per-bit "mismatch if t_i = 1" / "mismatch if t_i = 0", 0 while not running, so the
  // compare gates of a stopped channel do not switch (quasi-static: k, ph, run)
  wire [4:0] m1   = msk & ~ph[5:1] & {5{run}};
  wire [4:0] m0   = msk &  ph[5:1] & {5{run}};
  wire [4:0] mis  = (t & m1) | (tn & m0);           // AO22 per bit
  wire       tog  = ~|{mis, ~k[2] & ~k[1]};         // t mod 2^(K-2) == PH mod 2^(K-2), K >= 2
  wire [7:0] ix   = {ph[6:1], 2'b11};
  wire       init = ix[k];                          // PHASE[K-1] (K >= 2), 1 (K <= 1)

  always @(posedge hck or negedge arst_n)
    if (!arst_n) begin
      run <= 1'b0;
      o   <= 1'b0;
    end else begin
      run <= en & (ld | run);
      o   <= ld ? (en & init) : (run & en & (o ^ tog));   // en: clear o with run
    end

  // ---- ckv domain ----------------------------------------------------------------
  wire s = run & (k != 3'd1);         // hck -> ckv (sampled only when qn = 1)
  reg  qs, fa, fb, r, rn;

  always @(posedge ckv) begin
    qs <= qn & s;
    fa <= (qs & fa) | (qn & o);
    fb <= fa;
    r  <= ph[0] ? fb : fa;
  end

  always @(negedge ckv)
    rn <= r;

  wire k0  = (k == 3'd0);
  wire o_k = half ? rn : r;
  wire o_0 = half ? (~ckv & r) : (ckv & rn);
  assign out = rst_v_n & (k0 ? o_0 : o_k);
endmodule

`undef HACKIN7_PWR
