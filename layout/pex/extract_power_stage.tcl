# Run in an empty output directory with GF180MCU-D loaded on its 5 nm grid.
# Resolve cells relative to this script, not to the caller's working directory.
crashbackups stop
set library [file normalize [file join [file dirname [info script]] ..]]
path search +$library
load ldo_power_stage
select top cell
expand
flatten ldo_power_stage_rc
load ldo_power_stage_rc
select top cell
extract do local
extresist simplify off
extresist threshold 0
extresist minres 10
extresist mindelay 0
extract do resistance
extract all
ext2spice lvs
ext2spice subcircuit top on
ext2spice cthresh 0.01
ext2spice extresist on
ext2spice -o ldo_power_stage_rc.spice
quit -noprompt
