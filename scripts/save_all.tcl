# In-session 5 nm save guard.
#
# Source this from the Magic console before quitting:
#
#   source scripts/save_all.tcl
#
# It saves the CURRENT edited cells.  It does not reload from disk, so it is
# safe to run before "save all and quit".  A default Magic session is on the
# 50 nm lambda grid; 0.28 um gates and 0.23 um contacts are legal only on the
# 5 nm PDK grid, so the explicit scalegrid is required.
scalegrid 1 10
writeall force
puts "SAVED_5NM"
