# Project netgen LVS setup for the LDO.
#
# Sources the PDK setup, then adds the two adjustments this design needs:
#
# 1. MIM stacks are drawn as N parallel unit caps; the schematic carries
#    the same stack as one device with m=N.  Enable parallel combination.
# 2. Magic extracts parasitic gate overlap capacitors (cap_*mos*_b) that
#    have no schematic counterpart; they are ignored, as in the PDK flow.

source /foss/pdks/gf180mcuD/libs.tech/netgen/gf180mcuD_setup.tcl

foreach ckt {-circuit1 -circuit2} cells [list $cells1 $cells2] {
    if {[lsearch -exact $cells cap_mim_2f0_m4m5_noshield] < 0} { continue }
    property "$ckt cap_mim_2f0_m4m5_noshield" parallel enable
    property "$ckt cap_mim_2f0_m4m5_noshield" parallel {c_width critical}
    property "$ckt cap_mim_2f0_m4m5_noshield" parallel {c_length critical}
    property "$ckt cap_mim_2f0_m4m5_noshield" parallel {m add}
    property "$ckt cap_mim_2f0_m4m5_noshield" tolerance {c_width 0.001}
    property "$ckt cap_mim_2f0_m4m5_noshield" tolerance {c_length 0.001}
}

foreach cls {cap_pmos_03v3_b cap_nmos_03v3_b cap_pmos_03v3 cap_nmos_03v3} {
    if {[lsearch $cells1 $cls] >= 0 || [lsearch $cells2 $cls] >= 0} {
        ignore class $cls
    }
}
