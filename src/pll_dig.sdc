# =============================================================================
# pll_dig.sdc - timing constraints for the hackin7_pll_dig hard macro
# Cells: gf180mcu_as_sc_mcu7t3v3 (3.3 V). ckv = f_vco/2, constrained at 714 MHz (1.40 ns,
# f_vco 1.43 GHz): above the clamp-limited VCO maximum (~1.25 GHz typical, post-layout).
# Only a tt library exists for these cells. Scaling tt by 1.5 for the slow corner gives
# ~475 MHz ckv, still above the slow-corner VCO maximum (ss/125C/3.0V: ~710 MHz f_vco,
# i.e. ~355 MHz ckv, clamp-limited). On fast silicon (ff/-40C/3.6V) FORCE_UP can push the
# VCO to ~2 GHz, which may exceed the dividers; see the FORCE_UP/DN notes in docs/info.md.
#
# Clock structure (see src/pll_dig.v):
#   ckv     primary, f_vco/2 from hackin7_pll_analog -> DMP /2/3, FB retiming,
#           clock-channel output stages (posedge + one negedge flop per channel)
#   pre     generated, Q of DMP flop "b" (net "pre")          -> pulse-swallow counter
#           = ckv/2 (MC=0) or ckv/3 (MC=1); /2 is the worst case
#   fbclk   generated, Q of PRE flop "first" (net "fbclk")    -> sigma-delta modulator
#           high for one PRE period, period P >= 2 PRE periods (N_k >= 4)
#   hck     generated, Q of ckv flop u_ckg.hck (net "u_ckg.hck") = ckv/2 while any
#           channel or the monitor is enabled -> channel compare, SYNC, CK_MON counter
#   ref_clk primary, reference -> (doubler: xnor with a delayed copy, mux) -> PFD "up" flop only
# The clock-source flops ("b", "first", "u_ckg.hck") drive clock pins only; the DMP
# state flop "a", the PRE flop "last" and the ckv flops q / qn carry the matching
# timing as data.
#
# Net names: the generated-clock source nets "pre", "fbclk" and "u_ckg.hck" carry
# (* keep *) in the RTL, so a flattened yosys netlist keeps these names (cell
# instances themselves are renamed _NNN_). If your flow renames nets, adapt the
# patterns below and check with report_clock_properties / report_checks.
#
# Hardening flow notes (not SDC):
#   - keep / dont_touch the explicit PFD cells u_pfd_* (flops, reset-delay taps,
#     reference doubler; librelane: RSZ_DONT_TOUCH_RX "u_pfd_.*"), otherwise the
#     resizer removes the delay buffers of the PFD reset path and the doubler.
#   - place the ckv-domain flops (DMP, fb_rt, q/qn/hck, per channel qs/fa/fb/r/rn)
#     compactly next to the ckv pin; no other signal needs to cross that area.
#   - the hck domain (375 MHz) has up to ~9 gate levels in an area-mapped netlist
#     (channel compare -> o); use timing-driven synthesis / check it in STA.
# =============================================================================

# driver (output) pin of a net in the flattened netlist
proc pll_drv_pin {net} {
    return [get_pins -of_objects [get_nets $net] -filter "direction == output"]
}

set CKV_PERIOD 1.40
set REF_PERIOD 20.0

# ----------------------------------------------------------------------------
# Clocks
# ----------------------------------------------------------------------------
create_clock -name ckv     -period $CKV_PERIOD [get_ports ckv]
create_clock -name ref_clk -period $REF_PERIOD [get_ports ref_clk]

create_generated_clock -name pre -source [get_ports ckv] -divide_by 2 \
    [pll_drv_pin pre]

# rises at a PRE rising edge, falls one PRE period later, repeats after 2 PRE periods
create_generated_clock -name fbclk -source [pll_drv_pin pre] -edges {1 3 5} \
    [pll_drv_pin fbclk]

# hck = ckv / 2 (toggle flop u_ckg.hck <= ~q)
create_generated_clock -name hck -source [get_ports ckv] -divide_by 2 \
    [pll_drv_pin u_ckg.hck]

set_clock_uncertainty 0.05 [get_clocks ckv]
set_clock_uncertainty 0.10 [get_clocks {pre fbclk hck}]
set_clock_uncertainty 0.20 [get_clocks ref_clk]

# The reference is asynchronous to the VCO domains. Only the PFD "up" flop is
# clocked by ref_clk (D = 1), so there are no real data paths between the groups.
set_clock_groups -asynchronous -group [get_clocks ref_clk] -group [get_clocks {ckv pre fbclk hck}]

# ----------------------------------------------------------------------------
# Multicycle paths (synchronous, deterministic sampling points)
# ----------------------------------------------------------------------------
# PRE -> ckv: MC (-> DMP flop c) and the frame flag "last" (-> FB retiming flop)
# are only sampled on ckv edges that are PRE rising edges (DMP flop a = 1 in the
# cycle before), i.e. one PRE period (>= 2 ckv cycles) after the PRE edge that
# launched them. On the ckv edge in between, a = 0 masks them (AND / MUX select).
set_multicycle_path -setup 2 -from [get_clocks pre] -to [get_clocks ckv]
set_multicycle_path -hold  1 -from [get_clocks pre] -to [get_clocks ckv]

# fbclk -> PRE: P / S (combinational from the u_sdm flops) are used at the next
# frame start, P >= 2 PRE cycles after the fbclk edge.
set_multicycle_path -setup 2 -from [get_clocks fbclk] -to [get_clocks pre]
set_multicycle_path -hold  1 -from [get_clocks fbclk] -to [get_clocks pre]

# hck -> ckv: the channel flops qs / fa sample the hck-domain signals (o, run) only
# on ckv edges that are hck rising edges (qn = 1 in the cycle before; qn = 0 masks
# them through the AND / AO22 on the edge in between), i.e. 2 ckv cycles after the
# hck edge that launched them. There are no ckv -> hck data paths.
set_multicycle_path -setup 2 -from [get_clocks hck] -to [get_clocks ckv]
set_multicycle_path -hold  1 -from [get_clocks hck] -to [get_clocks ckv]

# ----------------------------------------------------------------------------
# Quasi-static / asynchronous inputs
# ----------------------------------------------------------------------------
# Configuration: n_int/n_frac/sdm_* are captured in the fbclk domain only >= 2
# fbclk cycles after cfg_toggle changed (data stable long before).
# force_*: static (act on the PFD flops' asynchronous set / clear).
# ref_dbl / pfd_dly: static PFD settings (doubler mux select, reset-delay tap select).
# ch_* / mon_en: quasi-static channel / monitor settings (a change may give one
# short output pulse; phases are defined again after the next SYNC).
set_false_path -from [get_ports {n_int[*] n_frac[*] sdm_order[*] sdm_dither force_up force_dn}]
set_false_path -from [get_ports {ref_dbl pfd_dly[*]}]
set_false_path -from [get_ports {ch_en[*] ch_half[*] ch_k[*] ch_phase[*] mon_en}]
# cfg_toggle: 2-flop synchronizer in the fbclk domain; ch_sync: 2-flop + edge
# detect in the hck domain
set_false_path -from [get_ports {cfg_toggle ch_sync}]
# rst_n: asynchronous assert, de-assert synchronized per domain (ckv / pre / fbclk).
# The hck-domain flops use rst_n directly: hck is stopped (held by the ckv-domain
# reset) whenever rst_n is released.
set_false_path -from [get_ports rst_n]

# ----------------------------------------------------------------------------
# Outputs
# ----------------------------------------------------------------------------
# up/dn: PFD flop outputs to the charge pump (asynchronous); up_mon / dn_mon: their
# gated copies for an output pin.
# ch_out (incl. the K = 0 ckv gating) / ck_mon / fb_mon: clocks leaving the macro
# (only their own jitter matters).
set_false_path -to [get_ports {up dn up_mon dn_mon ch_out[*] ck_mon fb_mon}]

# ----------------------------------------------------------------------------
# PFD (explicit cells)
# ----------------------------------------------------------------------------
# Asynchronous reset loop up/dn -> u_pfd_nand -> u_pfd_dly* / u_pfd_tap* -> u_pfd_rst ->
# u_pfd_rnu / u_pfd_rnd -> RN. Break it at the NAND: the reset pulse is a
# self-timed analog-like path, not a synchronous one. The dn flop is clocked by
# fb_rt (a ckv flop output, D = 1): no generated clock is needed, it only has to
# stay out of the clock tree.
set_disable_timing [get_cells u_pfd_nand]
