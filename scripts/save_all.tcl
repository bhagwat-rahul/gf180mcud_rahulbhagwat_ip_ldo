# In-session 5 nm save guard.
#
# Source this from the Magic console before quitting:
#
#   source scripts/save_all.tcl
#
# Always save from ldo_top, not from ldo_bias/ldo_load: those blocks are
# 1:5/1:10 files, and saving from them makes Magic normalize their child
# leaves to the block scale, rounding 5 nm contacts and vias.  This script
# loads the top first, then writes every cell on the 5 nm grid.
crashbackups stop
drc off
load ldo_top
select top cell
scalegrid 1 10
writeall force
puts "SAVED_5NM"
