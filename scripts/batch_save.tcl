# Batch 5 nm save of the on-disk hierarchy.
#
# Used by scripts/save_layout.sh.  For a live GUI session, source
# scripts/save_all.tcl instead so unsaved edits are kept.
crashbackups stop
drc off
cd layout
load ldo_top
select top cell
scalegrid 1 10
writeall force
puts "SAVED_5NM"
quit -noprompt
