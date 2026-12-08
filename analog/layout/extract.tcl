# Magic extraction of a GDS for LVS / post-layout simulation.
# usage: magic -dnull -noconsole -rcfile $PDK_ROOT/gf180mcuD/libs.tech/magic/gf180mcuD.magicrc extract.tcl
# env: GDS, TOP, OUT (spice), PEX (1 = extract parasitic capacitance)
set gds $::env(GDS)
set top $::env(TOP)
set out $::env(OUT)
set pex [expr {[info exists ::env(PEX)] && $::env(PEX)}]
gds read $gds
load $top
select top cell
extract do local
if {$pex} {
  extract do capacitance
  extract do coupling
} else {
  extract no capacitance
  extract no coupling
}
extract no resistance
extract all
ext2spice lvs
ext2spice subcircuit top on
if {$pex} {
  ext2spice cthresh 0.1
  ext2spice extresist off
}
ext2spice hierarchy off
ext2spice -o $out
quit -noprompt
