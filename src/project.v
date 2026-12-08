/*
 * Copyright (c) 2026 Hackin7
 * SPDX-License-Identifier: Apache-2.0
 *
 * Fractional-N PLL 300 MHz - 1.2 GHz : Tiny Tapeout top level (slow digital, clk domain).
 *
 *   - pin mode / I2C register mode configuration (cfg_toggle -> atomic load in pll_dig).
 *     In pin mode the pin-controlled registers follow the pins, so a register read
 *     always shows the configuration in use.
 *   - loop settings (charge pump, loop filter, PFD, reference doubler): registers
 *     LOOP_A / LOOP_B, pin-mode presets on uio[3:2]
 *   - I2C slave (address 0x30 | {A1, A0}, A1/A0 = ui[7:6])
 *   - 4 clock channels (in hackin7_pll_dig): per channel EN / K / PHASE / HALF, SYNC
 *   - frequency counter on ck_mon (f_vco/1024), lock detect, monitor enable (MON_EN)
 *   - VCO band search (AUTOBAND), runaway recovery (AUTO_RECOVER), open-loop force
 *   - two hard macros: hackin7_pll_dig (fast digital, 3.3 V cells) and
 *     hackin7_pll_analog (full custom)
 *     (black boxes here: src/pll_dig_bb.v, src/pll_analog_bb.v; simulation uses
 *      src/pll_dig.v and test/pll_analog_model.v)
 *
 * No range clamps: every configuration field goes to the hardware raw. The hardware
 * limits are documented in docs/info.md (out-of-range values give wrong or wrapped
 * counts, nothing locks up permanently).
 *
 * Timing: the lock evaluation (FCNT vs. the expected value) is sampled 4 clk cycles
 * after FCNT is updated, and every write to a register it reads restarts it, so
 * src/project.sdc declares those paths 4-cycle multicycle paths.
 */

`default_nettype none

module tt_um_hackin7_tapeouthackathon (
    input  wire [7:0] ui_in,    // Dedicated inputs
    output wire [7:0] uo_out,   // Dedicated outputs
    input  wire [7:0] uio_in,   // IOs: Input path
    output wire [7:0] uio_out,  // IOs: Output path
    output wire [7:0] uio_oe,   // IOs: Enable path (active high: 0=input, 1=output)
    input  wire       ena,      // always 1 when the design is powered, so you can ignore it
    input  wire       clk,      // clock = PLL reference
    input  wire       rst_n     // reset_n - low to reset
);

  localparam [7:0] CHIP_ID = 8'hA7;
  localparam [1:0] AB_K    = 2'd3;     // AUTOBAND: AB_K+1 = 4 windows without lock per band
  // implemented clock channels (4 = CH0..CH3; 3 drops CH3, saves ~1.5k um2 here).
  // Must match NCH in src/pll_dig.v.
  localparam       NCH     = 4;

  // ---------------------------------------------------------------------------
  // Reset: asynchronous assert, synchronous de-assert
  // ---------------------------------------------------------------------------
  reg [1:0] rst_s;
  always @(posedge clk or negedge rst_n)
    if (!rst_n) rst_s <= 2'b00;
    else        rst_s <= {rst_s[0], 1'b1};
  wire rstn = rst_s[1];

  // ---------------------------------------------------------------------------
  // Free-running clk-domain timer wcnt = {whi, wlo}: FCNT gate windows (2^G clk
  // cycles) and the cfg_toggle pacing (slot: one cycle every 256 clk cycles).
  // slot is registered (wlo == 0xFF), whi counts the slots.
  // ---------------------------------------------------------------------------
  reg  [7:0]  wlo;
  reg  [8:0]  whi;
  reg         slot;
  wire [16:0] wcnt = {whi, wlo};

  always @(posedge clk or negedge rstn)
    if (!rstn) begin
      wlo  <= 8'd0;
      whi  <= 9'd0;
      slot <= 1'b0;
    end else begin
      wlo  <= wlo + 8'd1;
      whi  <= whi + {8'd0, slot};
      slot <= (wlo == 8'hFE);
    end

  // ---------------------------------------------------------------------------
  // I2C slave
  // ---------------------------------------------------------------------------
  wire       sda_oe;
  wire [4:0] i2c_ptr;
  wire       wr_stb;
  wire [4:0] wr_addr;
  wire [7:0] wr_data;
  wire       rd_busy;
  reg  [7:0] rd_data;

  hackin7_i2c_slave u_i2c (
      .clk    (clk),
      .rst_n  (rstn),
      .addr   ({5'b01100, ui_in[7:6]}),   // 0x30 | {A1, A0}
      .scl_i  (uio_in[1]),
      .sda_i  (uio_in[0]),
      .sda_oe (sda_oe),
      .ptr    (i2c_ptr),
      .wr_stb (wr_stb),
      .wr_addr(wr_addr),
      .wr_data(wr_data),
      .rd_busy(rd_busy),
      .rd_data(rd_data)
  );

  // ---------------------------------------------------------------------------
  // Register file (drives the macros directly, no staging copy)
  // ---------------------------------------------------------------------------
  reg  [5:0]  ctrl;     // {ref_dbl, dither, sdm_order[1:0], i2c_mode, pll_en}
  reg  [7:0]  nint;
  reg  [15:0] frac;
  reg  [7:0]  loop_a;   // {r3_byp, r1sel[2:0], icp[3:0]}
  reg  [5:0]  loop_b;   // {clamp_dis, pfd_dly[1:0], cp_offset[1:0], dual}
  reg  [2:0]  gate;     // FCNT gate: window 2^(10 + GATE) clk cycles
  reg  [7:0]  tol;      // lock tolerance (units of 4/256)
  reg  [5:0]  cfg2;     // {force_dn, force_up, autoband, auto_recover, vco_band[1:0]}
  reg  [4:0]  chcfg [0:3];  // per channel {EN, HALF, K[2:0]}
  reg  [6:0]  chph  [0:3];  // per channel PHASE[6:0] (ckv cycles)
  reg  [2:0]  clkctl;   // {UPDN_OUT, MON_EN, MULTI_OUT}
  reg         sync_tg;  // toggles on every SYNC request (resynchronized in pll_dig)
  reg         pll_rstn; // pll_dig reset: released while the PLL is enabled (see below)

  wire i2c_act = ctrl[1];

  // Pin-mode loop presets (uio[3:2], chosen by f_pfd = f_ref, or 2 f_ref with
  // REF_DBL = uio[7]): {R3_BYP, R1SEL, ICP}; LOOP_B = 0 (single path, no offset).
  reg [7:0] preset;
  always @*
    case (uio_in[3:2])
      2'd0:    preset = {1'b1, 3'd1, 4'd11};   // 18-35 MHz: R1 10k, 80 uA
      2'd1:    preset = {1'b1, 3'd0, 4'd15};   // 35-50 MHz: R1 5k, 160 uA
      2'd2:    preset = {1'b1, 3'd3, 4'd7};    //  8-18 MHz: R1 40k, 20 uA
      default: preset = {1'b1, 3'd4, 4'd3};    //  4-8  MHz: R1 80k, 10 uA
    endcase

  // Pin mode (I2C_MODE = 0): CTRL, LOOP_A/B, CFG2, CLKCTL and the channel settings
  // follow the pins; N_INT (ui[5:0]) and REF_DBL (uio[7]) are sampled once per slot
  // (continuously while pll_dig is in reset), and a difference between the pins and
  // the registers at a slot flips cfg_toggle (see below). I2C writes to these
  // registers are ignored in pin mode, except a CTRL write that sets I2C_MODE.
  wire pin_ld  = ~i2c_act & (slot | ~pll_rstn);
  wire pin_chg = ~i2c_act & (({2'b00, ui_in[5:0]} != nint) | (uio_in[7] != ctrl[5]));

  // a write to CTRL (0x00) or FRAC[15:8] (0x03) flips cfg_toggle -> pll_dig loads
  // N_INT / N_FRAC / order / dither atomically at its next frame boundary
  wire commit = wr_stb & ((wr_addr == 5'h00) | (wr_addr == 5'h03));

  integer n;
  always @(posedge clk or negedge rstn)
    if (!rstn) begin
      ctrl    <= 6'h01;
      nint    <= 8'd16;
      frac    <= 16'd0;
      loop_a  <= 8'h9B;           // preset 0: R3_BYP = 1, R1 10k, ICP 11 (80 uA)
      loop_b  <= 6'h00;
      gate    <= 3'd6;            // 2^16 clk cycles
      tol     <= 8'd4;
      cfg2    <= 6'h0D;           // autoband = 1, auto_recover = 1, vco_band = 1
      for (n = 0; n < 4; n = n + 1) begin
        chcfg[n] <= (n == 0) ? 5'h14 : 5'h00;   // CH0: EN = 1, K = 4
        chph[n]  <= 7'd0;
      end
      clkctl  <= 3'b010;          // MON_EN = 1
      sync_tg <= 1'b0;
    end else begin
      if (!i2c_act) begin
        ctrl[4:0] <= 5'b00001;    // PLL_EN = 1, integer-N
        loop_a    <= preset;
        loop_b    <= 6'h00;
        cfg2      <= 6'h0D;
        chcfg[0]  <= {2'b10, uio_in[6:4]};      // CH0: EN = 1, K = uio[6:4]
        for (n = 1; n < 4; n = n + 1) chcfg[n] <= 5'h00;
        clkctl    <= 3'b010;
        if (pin_ld) begin
          nint    <= {2'b00, ui_in[5:0]};
          ctrl[5] <= uio_in[7];
        end
      end
      if (wr_stb) begin
        case (wr_addr)
          5'h00: if (i2c_act | wr_data[1]) ctrl <= wr_data[5:0];
          5'h01: if (i2c_act) nint       <= wr_data;
          5'h02: frac[7:0]  <= wr_data;
          5'h03: frac[15:8] <= wr_data;
          5'h04: if (i2c_act) loop_a <= wr_data;
          5'h05: if (i2c_act) loop_b <= wr_data[5:0];
          5'h06: gate       <= wr_data[2:0];
          5'h07: tol        <= wr_data;
          5'h0D: if (i2c_act) cfg2 <= wr_data[5:0];
          5'h10: if (i2c_act) chcfg[0] <= wr_data[4:0];
          5'h11: chph[0]    <= wr_data[6:0];
          5'h12: if (i2c_act) chcfg[1] <= wr_data[4:0];
          5'h13: chph[1]    <= wr_data[6:0];
          5'h14: if (i2c_act) chcfg[2] <= wr_data[4:0];
          5'h15: chph[2]    <= wr_data[6:0];
          5'h16: if (i2c_act && NCH > 3) chcfg[3] <= wr_data[4:0];
          5'h17: if (NCH > 3) chph[3] <= wr_data[6:0];
          5'h18: begin
            if (i2c_act) clkctl <= wr_data[3:1];
            sync_tg <= sync_tg ^ wr_data[0];    // SYNC (self-clearing, reads 0)
          end
          default: ;
        endcase
      end
    end

  // ---------------------------------------------------------------------------
  // Configuration to the macros
  // ---------------------------------------------------------------------------
  wire        m_en      = ctrl[0];
  wire [1:0]  m_order   = ctrl[3:2];
  wire        m_dith    = ctrl[4];
  wire        m_dbl     = ctrl[5];
  wire [3:0]  icp       = loop_a[3:0];
  wire [2:0]  r1sel     = loop_a[6:4];
  wire        r3byp     = loop_a[7];
  wire        dual      = loop_b[0];
  wire [1:0]  cpoff     = loop_b[2:1];
  wire [1:0]  pfd_dly   = loop_b[4:3];
  wire        clamp_dis = loop_b[5];
  wire        m_fup     = cfg2[4];
  wire        m_fdn     = cfg2[5];
  wire        m_force   = m_fup | m_fdn;
  wire [3:0]  m_ch_en   = {chcfg[3][4], chcfg[2][4], chcfg[1][4], chcfg[0][4]};
  wire [3:0]  m_ch_half = {chcfg[3][3], chcfg[2][3], chcfg[1][3], chcfg[0][3]};
  wire [11:0] m_ch_k    = {chcfg[3][2:0], chcfg[2][2:0], chcfg[1][2:0], chcfg[0][2:0]};
  wire [27:0] m_ch_ph   = {chph[3], chph[2], chph[1], chph[0]};
  wire        m_multi   = clkctl[0];
  wire        m_mon     = clkctl[1];
  wire        m_updn    = clkctl[2];

  // cfg_toggle: I2C commit (pending until the next slot), or (pin mode) N_INT / REF_DBL
  // pins different from the registers at a slot. At most one flip per 256 clk cycles,
  // so the 2-flop resync in the pll_dig frame-clock domain sees every flip (frame
  // clock >= ~1 MHz). The pin compare is asynchronous; a pin changing at the slot
  // edge is picked up (again) at the next slot.
  reg cfg_toggle;
  reg pend;       // I2C commit pending
  reg apply;      // one-cycle pulse after a flip

  always @(posedge clk or negedge rstn)
    if (!rstn) begin
      cfg_toggle <= 1'b0;
      pend       <= 1'b0;
      apply      <= 1'b0;
    end else begin
      apply <= 1'b0;
      if (slot && (pend || pin_chg)) begin
        cfg_toggle <= ~cfg_toggle;
        pend       <= 1'b0;
        apply      <= 1'b1;
      end
      if (commit) pend <= 1'b1;
    end

  // ---------------------------------------------------------------------------
  // Frequency counter on ck_mon = f_vco/1024 (asynchronous, <= ~1.5 MHz)
  //   window = 2^G clk cycles of the free-running timer, G = 10 + GATE (10..17); every
  //   ck_mon edge adds 2^(17-G) (2^(16-G) with REF_DBL), so FCNT = 256 * f_vco / (2 f_pfd)
  //   = 256 * N (the measured divider ratio, 8.8 fixed point) independent of G.
  //   (REF_DBL with GATE = 7: the increment would be 1/2, FCNT stays 0.)
  //   A window during which the configuration / band / gate changed is discarded.
  //   Edge counting runs only while MON_EN = 1 (otherwise FCNT_VALID = LOCK = 0).
  //   fcnt (the readable result) is not updated while an I2C read is in progress, so
  //   a 2-byte read of 0x08/0x09 is always consistent; such a window is skipped by
  //   the lock detector too.
  //   The edge counter is two 8-bit halves with a registered carry: the rising edges
  //   of the synchronized ck_mon are >= 2 clk cycles apart, so the carry of one edge
  //   is added before the next edge arrives. The increment is at most 2^7, so it only
  //   enters the low half.
  // ---------------------------------------------------------------------------
  wire        ck_mon;
  reg  [2:0]  mon_s;
  reg  [7:0]  elo, ehi;   // scaled edge counter
  reg         ecy;        // pending carry elo -> ehi
  reg  [15:0] fcnt;       // latched result (I2C, lock detector)
  reg         fvalid;
  reg         win_tgl;    // toggles at the end of every window (uo_out[7])
  reg         win_r;      // window boundary (one cycle after the timer condition)
  reg         discard;    // current window contains a restart
  reg  [2:0]  ev;         // take delayed by 1..3 cycles
  reg         upd_q;      // take delayed by 4 cycles
  wire        restart;    // config / band / gate change, MON_EN = 0
  // lock evaluation (FCNT stable since 4 cycles; cancelled in the cycle of a restart,
  // whose new register values are not yet settled in the evaluation logic)
  wire        upd = upd_q & ~restart;

  wire        mon_edge = mon_s[1] & ~mon_s[2];

  // window end: the low G bits of the free-running timer are all 0
  reg  [6:0]  gmask;      // bit j = (j < GATE): timer bit 10 + j is in the window
  integer k;
  always @*
    for (k = 0; k < 7; k = k + 1) gmask[k] = (k < gate);
  wire        win_end = ~|wlo & ~|whi[1:0] & ~|(whi[8:2] & gmask);

  // one ck_mon edge adds 2^shamt to the low half: a one-hot increment (carry chain)
  wire [3:0]  shamt = 4'd7 - {1'b0, gate} - {3'd0, m_dbl};
  wire [7:0]  oh    = (mon_edge & ~shamt[3]) ? (8'd1 << shamt[2:0]) : 8'd0;
  reg  [7:0]  cl;
  always @* begin
    cl[0] = oh[0];
    for (k = 1; k < 8; k = k + 1) cl[k] = oh[k] | (cl[k-1] & elo[k-1]);
  end
  wire [8:0]  lo_sum = {cl[7] & elo[7], elo ^ cl};
  wire [7:0]  hi_sum = ehi + {7'd0, ecy};
  // the old window's count at its boundary: an edge in this cycle belongs to the new
  // window; a pending carry (edge in the previous cycle) is added
  wire [15:0] cap    = {hi_sum, elo};
  wire        take   = win_r & ~discard & ~restart & ~rd_busy;

  // data path without reset: the counter is cleared at the first window boundary,
  // fcnt is only used once FCNT_VALID / upd are set (the first window after reset is
  // discarded)
  always @(posedge clk) begin
    mon_s <= {mon_s[1:0], ck_mon & m_mon};
    if (!m_mon) begin
      elo <= 8'd0;
      ehi <= 8'd0;
      ecy <= 1'b0;
    end else if (win_r) begin
      elo <= oh;
      ehi <= 8'd0;
      ecy <= 1'b0;
    end else begin
      elo <= lo_sum[7:0];
      ehi <= hi_sum;
      ecy <= lo_sum[8];
    end
    if (take) fcnt <= cap;
  end

  always @(posedge clk or negedge rstn)
    if (!rstn) begin
      fvalid  <= 1'b0;
      win_tgl <= 1'b0;
      win_r   <= 1'b0;
      discard <= 1'b1;
      ev      <= 3'd0;
      upd_q   <= 1'b0;
    end else begin
      win_r      <= win_end;
      {upd_q, ev} <= restart ? 4'd0 : {ev, take};
      if (win_r) begin
        win_tgl <= ~win_tgl;
        discard <= restart;
      end else if (restart) begin
        discard <= 1'b1;
      end
      if (take) fvalid <= 1'b1;
      if (apply || !m_mon) fvalid <= 1'b0;
    end

  // expected FCNT = 256 * (N_INT + N_FRAC/2^16), truncated to 8.8 (FCNT measures the
  // divider ratio, with or without REF_DBL)
  wire [7:0]  efrac = (m_order == 2'd0) ? 8'd0 : frac[15:8];
  wire [15:0] expv  = {nint, efrac};
  wire [16:0] diff  = {1'b0, fcnt} - {1'b0, expv};

  // |FCNT - exp| <= 4*TOL (on the low side 1/256 more: |diff| approximated by ~diff)
  wire [15:0] mag      = diff[15:0] ^ {16{diff[16]}};
  wire        in_tol   = (mag[15:10] == 6'd0) & (mag[9:0] <= {tol, 2'b00});
  // FCNT > exp * 5/4 (integer parts compared: resolution 1 in N)
  wire        too_fast = ~diff[16] & (diff[15:8] > {2'b00, expv[15:10]});

  // ---------------------------------------------------------------------------
  // Lock detect, AUTOBAND, AUTO_RECOVER (evaluated 4 cycles after every used window)
  // ---------------------------------------------------------------------------
  reg       lock, good1;
  reg [1:0] ab_band;      // band chosen by the search
  reg [1:0] ab_cnt;       // windows without lock in the current band
  reg       rc_cnt;       // one "too fast" window seen
  reg       rec_active;   // recovery: PLL disabled for one window

  // AUTOBAND / AUTO_RECOVER are off while forcing
  wire       ab_en   = cfg2[3] & ~m_force;
  wire       ar_en   = cfg2[2] & ~m_force;
  wire [1:0] band    = ab_en ? ab_band : cfg2[1:0];
  wire       pll_on  = m_en & ~rec_active;
  wire       good_n  = in_tol & pll_on & ~m_force;
  wire       lock_n  = good_n & good1;               // lock value after this window
  wire       ab_step = upd & ab_en & pll_on & ~lock_n & (ab_cnt == AB_K);

  // discard the current window (and reset the lock evaluation) on config / loop /
  // band / gate / tolerance writes (0x00..0x07, 0x0D), cfg_toggle flips and while
  // the monitor is off. wr_rs follows such a write by one cycle, when the new value is
  // in its register: a window that ends in the cycle of the write itself was measured
  // with the old values and is kept (its lock evaluation is cancelled by wr_rs), and
  // the I2C write strobe stays out of the timing path into FCNT.
  reg wr_rs;
  always @(posedge clk or negedge rstn)
    if (!rstn) wr_rs <= 1'b0;
    else       wr_rs <= wr_stb & ((wr_addr[4:3] == 2'b00) | (wr_addr == 5'h0D));
  assign restart = apply | ~m_mon | wr_rs;

  // band search order 1 -> 2 -> 0 -> 3 -> 1
  wire [1:0] ab_next = (ab_band == 2'd1) ? 2'd2 :
                       (ab_band == 2'd2) ? 2'd0 :
                       (ab_band == 2'd0) ? 2'd3 : 2'd1;

  always @(posedge clk or negedge rstn)
    if (!rstn) begin
      lock       <= 1'b0;
      good1      <= 1'b0;
      ab_band    <= 2'd1;
      ab_cnt     <= 2'd0;
      rc_cnt     <= 1'b0;
      rec_active <= 1'b0;
    end else begin
      // lock detect: 2 consecutive windows within tolerance (same band)
      if (restart) begin
        lock  <= 1'b0;
        good1 <= 1'b0;
      end else if (upd) begin
        lock  <= lock_n;
        good1 <= good_n & ~ab_step;
      end
      // AUTOBAND
      if (!ab_en) begin
        ab_band <= cfg2[1:0];
        ab_cnt  <= 2'd0;
      end else if (apply) begin
        ab_cnt <= 2'd0;                       // restart search in the current band
      end else if (upd && pll_on) begin
        if (lock_n) begin
          ab_cnt <= 2'd0;
        end else if (ab_step) begin
          ab_cnt  <= 2'd0;
          ab_band <= ab_next;
        end else begin
          ab_cnt <= ab_cnt + 2'd1;
        end
      end
      // AUTO_RECOVER
      if (apply || !ar_en) begin
        rc_cnt     <= 1'b0;
        rec_active <= 1'b0;
      end else if (upd) begin
        if (rec_active) begin
          rec_active <= 1'b0;                 // PLL was off for one full window
          rc_cnt     <= 1'b0;
        end else if (m_en && !lock_n && too_fast) begin
          rc_cnt     <= 1'b1;
          rec_active <= rc_cnt;               // 2nd consecutive too-fast window
        end else begin
          rc_cnt <= 1'b0;
        end
      end
    end

  // ---------------------------------------------------------------------------
  // Hard macros
  // ---------------------------------------------------------------------------
  reg ref_div2;       // REF_MON (runs while MON_EN = 1)
  always @(posedge clk or negedge rstn)
    if (!rstn) begin
      pll_rstn <= 1'b0;
      ref_div2 <= 1'b0;
    end else begin
      pll_rstn <= pll_on;
      ref_div2 <= ref_div2 ^ m_mon;
    end

  wire       ckv, up, dn, fb_mon, up_mon, dn_mon;
  wire [3:0] ch_out;

  hackin7_pll_analog u_pll_analog (
      .up       (up),
      .dn       (dn),
      .pll_en   (pll_on),
      .icp0     (icp[0]),
      .icp1     (icp[1]),
      .icp2     (icp[2]),
      .icp3     (icp[3]),
      .cpoff0   (cpoff[0]),
      .cpoff1   (cpoff[1]),
      .band0    (band[0]),
      .band1    (band[1]),
      .rs0      (r1sel == 3'd0),
      .rs1      (r1sel == 3'd1),
      .rs2      (r1sel == 3'd2),
      .rs3      (r1sel == 3'd3),
      .rs4      (r1sel == 3'd4),
      .rs5      (r1sel == 3'd5),
      .r3byp    (r3byp),
      .dual     (dual),
      .clamp_dis(clamp_dis),
      .ckv      (ckv)
  );

  hackin7_pll_dig u_pll_dig (
      .ckv       (ckv),
      .ref_clk   (clk),
      .rst_n     (pll_rstn),
      .n_int     (nint),
      .n_frac    (frac),
      .sdm_order (m_order),
      .sdm_dither(m_dith),
      .cfg_toggle(cfg_toggle),
      .force_up  (m_fup),
      .force_dn  (m_fdn),
      .ref_dbl   (m_dbl),
      .pfd_dly   (pfd_dly),
      .ch_en     (m_ch_en),
      .ch_half   (m_ch_half),
      .ch_k      (m_ch_k),
      .ch_phase  (m_ch_ph),
      .ch_sync   (sync_tg),
      .mon_en    (m_mon),
      .up        (up),
      .dn        (dn),
      .ch_out    (ch_out),
      .ck_mon    (ck_mon),
      .fb_mon    (fb_mon),
      .up_mon    (up_mon),
      .dn_mon    (dn_mon)
  );

  // ---------------------------------------------------------------------------
  // Register read mux
  // ---------------------------------------------------------------------------
  wire [7:0] status = {2'b00, band, rec_active, i2c_act, fvalid, lock};

  always @* begin
    case (i2c_ptr)
      5'h00:   rd_data = {2'b00, ctrl};
      5'h01:   rd_data = nint;
      5'h02:   rd_data = frac[7:0];
      5'h03:   rd_data = frac[15:8];
      5'h04:   rd_data = loop_a;
      5'h05:   rd_data = {2'b00, loop_b};
      5'h06:   rd_data = {5'b00000, gate};
      5'h07:   rd_data = tol;
      5'h08:   rd_data = fcnt[7:0];
      5'h09:   rd_data = fcnt[15:8];
      5'h0C:   rd_data = status;
      5'h0D:   rd_data = {2'b00, cfg2};
      5'h0F:   rd_data = CHIP_ID;
      5'h10:   rd_data = {3'b000, chcfg[0]};
      5'h11:   rd_data = {1'b0, chph[0]};
      5'h12:   rd_data = {3'b000, chcfg[1]};
      5'h13:   rd_data = {1'b0, chph[1]};
      5'h14:   rd_data = {3'b000, chcfg[2]};
      5'h15:   rd_data = {1'b0, chph[2]};
      5'h16:   rd_data = {3'b000, chcfg[3]};
      5'h17:   rd_data = {1'b0, chph[3]};
      5'h18:   rd_data = {4'd0, clkctl, 1'b0};
      default: rd_data = 8'h00;                  // 0x0A, 0x0B, 0x0E, 0x19..0x1F
    endcase
  end

  // ---------------------------------------------------------------------------
  // Outputs
  //   uo[0] CH0, uo[2..4] FB_MON / CK_MON / REF_MON or CH1..CH3 (MULTI_OUT = 1),
  //   uo[5..6] I2C_MODE / FCNT_VALID or UP / DN (UPDN_OUT = 1)
  // ---------------------------------------------------------------------------
  // (NCH = 3: uo[4] stays REF_MON)
  assign uo_out  = {win_tgl,
                    m_updn ? dn_mon : fvalid,
                    m_updn ? up_mon : i2c_act,
                    (m_multi && NCH > 3) ? ch_out[3] : ref_div2,
                    m_multi ? ch_out[2] : ck_mon,
                    m_multi ? ch_out[1] : fb_mon,
                    lock, ch_out[0]};
  assign uio_out = 8'h00;
  assign uio_oe  = {7'b0000000, sda_oe};   // SDA open drain: drive low when sda_oe = 1

  wire _unused = &{ena, 1'b0};

endmodule



// =============================================================================
// I2C slave (7-bit address, 100 kHz .. 1 MHz with clk >= 10 MHz), clk domain.
//   - 2-FF synchronizers + 2-sample glitch filter on SCL and SDA; edges / START /
//     STOP are decoded from the next filtered value (no extra "previous" flops)
//   - write: [addr+W] [ptr] [data] [data] ...   (pointer auto-increment, 5 bit)
//   - read : [addr+R] [data] [data] ... NACK    (from the current pointer)
//   - repeated START supported
//   - addr is compared at the end of the address byte (static strap pins)
// One byte engine for all phases: bitcnt counts SCL rising edges in a 9-clock frame
// (8 data bits + ACK), sh shifts SDA in on every data-bit rising edge (also while
// transmitting, where only its MSB is used to drive SDA on the falling edges).
// =============================================================================
module hackin7_i2c_slave (
    input  wire       clk,
    input  wire       rst_n,
    input  wire [6:0] addr,       // own 7-bit address
    input  wire       scl_i,
    input  wire       sda_i,
    output reg        sda_oe,     // 1 = pull SDA low
    output reg  [4:0] ptr,        // register pointer (read mux select)
    output wire       wr_stb,     // one-cycle write strobe (wr_addr/wr_data valid with it)
    output wire [4:0] wr_addr,
    output wire [7:0] wr_data,
    output wire       rd_busy,    // a read transfer is in progress
    input  wire [7:0] rd_data     // register[ptr]
);
  localparam [1:0] M_IDLE = 2'd0, M_ADDR = 2'd1, M_WR = 2'd2, M_RD = 2'd3;

  reg [2:0] scl_sh, sda_sh;
  reg       scl_f, sda_f;

  // next filtered value: follows the synchronized input once it is stable for 2 samples
  wire scl_n = (scl_sh[2] == scl_sh[1]) ? scl_sh[1] : scl_f;
  wire sda_n = (sda_sh[2] == sda_sh[1]) ? sda_sh[1] : sda_f;

  always @(posedge clk or negedge rst_n)
    if (!rst_n) begin
      scl_sh <= 3'b111;
      sda_sh <= 3'b111;
      scl_f  <= 1'b1;
      sda_f  <= 1'b1;
    end else begin
      scl_sh <= {scl_sh[1:0], scl_i};
      sda_sh <= {sda_sh[1:0], sda_i};
      scl_f  <= scl_n;
      sda_f  <= sda_n;
    end

  wire start_c  = scl_f & scl_n & sda_f & ~sda_n;
  wire stop_c   = scl_f & scl_n & ~sda_f & sda_n;
  wire scl_rise = scl_n & ~scl_f;
  wire scl_fall = ~scl_n & scl_f;

  reg [1:0] mode;
  reg       ptr_ph;   // next received byte is the register pointer
  reg [3:0] bitcnt;   // SCL rising edges in the current frame (no reset: START clears it)
  reg [7:0] sh;       // shift register (no reset)

  wire b8 = (bitcnt == 4'd8);   // after the 8th data bit
  wire b9 = (bitcnt == 4'd9);   // after the ACK bit

  // write strobe: wr_pend is high for one clk after the SCL fall that ends a data byte,
  // and the strobe wr_q follows it one clk later (sh and ptr are stable for at least one
  // SCL period). Two flops: the SCL filter is not in the timing path of the register file,
  // and wr_q, whose loads are all in the register file, is placed there, so only the
  // two-pin net wr_pend -> wr_q crosses the tile. ptr increments on the clock edge on which
  // the register file takes wr_data.
  reg wr_pend, wr_q;
  assign wr_stb  = wr_q;
  assign wr_addr = ptr;
  assign wr_data = sh;
  assign rd_busy = (mode == M_RD);

  always @(posedge clk) begin
    if (start_c) begin
      bitcnt <= 4'd0;
    end else if (mode != M_IDLE) begin
      if (scl_rise) begin
        if (!bitcnt[3]) sh <= {sh[6:0], sda_f};
        if (!b9)        bitcnt <= bitcnt + 4'd1;
      end
      if (scl_fall && b9) begin
        bitcnt <= 4'd0;
        if (mode == M_RD) sh <= rd_data;          // load register[ptr] for transmit
      end
    end
  end

  always @(posedge clk or negedge rst_n)
    if (!rst_n) begin
      mode    <= M_IDLE;
      ptr_ph  <= 1'b0;
      ptr     <= 5'd0;
      sda_oe  <= 1'b0;
      wr_pend <= 1'b0;
      wr_q    <= 1'b0;
    end else begin
      wr_pend <= 1'b0;
      wr_q    <= wr_pend;
      if (wr_q) ptr <= ptr + 5'd1;                // after the write of register[ptr]
      if (start_c) begin
        mode   <= M_ADDR;
        sda_oe <= 1'b0;
      end else if (stop_c) begin
        mode   <= M_IDLE;
        sda_oe <= 1'b0;
      end else if (mode != M_IDLE) begin
        if (scl_rise && b8 && (mode == M_RD) && sda_f)
          mode <= M_IDLE;                           // master NACK: end of read
        if (scl_fall) begin
          if (b9) begin                             // end of the ACK clock
            if (mode == M_RD) begin
              ptr    <= ptr + 5'd1;
              sda_oe <= ~rd_data[7];
            end else begin
              sda_oe <= 1'b0;
            end
          end else if (b8) begin                    // end of a byte
            case (mode)
              M_ADDR:
                if (sh[7:1] == addr) begin
                  sda_oe <= 1'b1;                   // ACK
                  mode   <= sh[0] ? M_RD : M_WR;
                  ptr_ph <= ~sh[0];
                end else begin
                  mode <= M_IDLE;                   // not for us
                end
              M_WR: begin
                sda_oe <= 1'b1;                     // ACK
                ptr_ph <= 1'b0;
                if (ptr_ph) ptr     <= sh[4:0];     // pointer byte
                else        wr_pend <= 1'b1;        // data byte: write (wr_q) 2 clk later
              end
              default: sda_oe <= 1'b0;              // M_RD: release for master ACK/NACK
            endcase
          end else if (mode == M_RD) begin
            sda_oe <= ~sh[7];                       // next data bit
          end
        end
      end
    end
endmodule
