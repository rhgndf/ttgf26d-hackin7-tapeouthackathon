# =============================================================================
# project.sdc - timing constraints of the Tiny Tapeout top level (src/project.v)
#
# LibreLane's default constraints (clock on CLOCK_PORT, I/O delays, loads, derating)
# plus multicycle exceptions for the frequency counter / lock evaluation:
#
#   - The lock evaluation (lock, good1, ab_band, ab_cnt, rc_cnt, rec_active) samples
#     FCNT and the expected value (from N_INT, FRAC, CTRL, TOL)
#     4 clk cycles after FCNT was updated (upd in project.v). FCNT is held for the whole
#     gate window (>= 1024 cycles), and every I2C write to CTRL / N_INT / FRAC / LOOP /
#     GATE / TOL / CFG2 and every cfg_toggle flip (a pin-mode N_INT / REF_DBL change
#     comes with one) restart the evaluation in the next cycle (ev cleared, the evaluation
#     in that cycle cancelled, window discarded), so these paths have 4 cycles.
#   - GATE and REF_DBL (CTRL[5]) set the gate window and the
#     counter increment. A change restarts and discards the current window, so the
#     counter may settle for a few cycles.
#   - UP / DN (uo_out[6:5] with UPDN_OUT = 1) show the PFD pulses for a scope;
#     their timing to clk does not matter, so they are false paths.
#   - The I2C byte engine state (bit counter, shift register, mode, register pointer)
#     changes only on a filtered SCL edge or a START / STOP, and is used on a later SCL
#     edge (the write strobe, the read-data load, the next shift).  SCL high and low
#     times are >= 0.26 us (Fast-mode Plus), >= 13 clk cycles at 50 MHz, so paths from
#     this state have 4 cycles.  The SCL / SDA synchronizers and filters, which make the
#     one-cycle edge pulses, keep single-cycle timing.
#
# Net names: the flip-flop instances are renamed in the flattened netlist, but their
# output nets keep an RTL name: the register's own name, or the name of a wire that is
# just that register (N_INT drives the net expv[15:8], elo drives cap[7:0]), so both
# names are listed.  Only flip-flops (cells with a CLK pin) are taken; a pattern
# without a match leaves the path at one cycle (pessimistic).
# =============================================================================

source $::env(SCRIPTS_DIR)/base.sdc

# flip-flops driving the given nets (OpenSTA objects)
proc hk_regs {patterns} {
    set cells {}
    foreach p $patterns {
        foreach net [get_nets -quiet $p] {
            foreach pin [get_pins -quiet -of_objects $net -filter "direction == output"] {
                foreach c [get_cells -of_objects $pin] {
                    if {[llength [get_pins -quiet -of_objects $c -filter "name == CLK"]]} { lappend cells $c }
                }
            }
        }
    }
    return $cells
}

set hk_cfg  [hk_regs {fcnt[*] nint[*] expv[*] frac[*] ctrl[*] tol[*] gate[*]}]
set hk_eval [hk_regs {lock good1 ab_band[*] ab_cnt[*] rc_cnt rec_active}]
set hk_gate [hk_regs {gate[*] ctrl[*]}]
set hk_cnt  [hk_regs {elo[*] cap[*] ehi[*] ecy fcnt[*]}]
set hk_i2c  [hk_regs {u_i2c.bitcnt[*] u_i2c.sh[*] u_i2c.mode[*] u_i2c.ptr_ph u_i2c.ptr[*] i2c_ptr[*]}]

# (written out, not in a proc: OpenSTA's read_sdc rejects set_multicycle_path inside one)
if {[llength $hk_cfg] && [llength $hk_eval]} {
    set_multicycle_path -setup 4 -from $hk_cfg -to $hk_eval
    set_multicycle_path -hold 3 -from $hk_cfg -to $hk_eval
}
if {[llength $hk_gate] && [llength $hk_cnt]} {
    set_multicycle_path -setup 4 -from $hk_gate -to $hk_cnt
    set_multicycle_path -hold 3 -from $hk_gate -to $hk_cnt
}
if {[llength $hk_i2c]} {
    set_multicycle_path -setup 4 -from $hk_i2c
    set_multicycle_path -hold 3 -from $hk_i2c
}

puts "\[INFO] project.sdc: [llength $hk_cfg] config/FCNT flops -> [llength $hk_eval] evaluation flops,\
      [llength $hk_gate] GATE/CTRL flops -> [llength $hk_cnt] counter flops,\
      [llength $hk_i2c] I2C state flops -> all (4-cycle multicycle)"

# PFD pulse monitors (asynchronous observation outputs)
set_false_path -through [get_pins -quiet {u_pll_dig/up_mon u_pll_dig/dn_mon}]
