# Project netgen LVS setup for the LDO.
#
# Sources the PDK setup, then adds the three adjustments this design needs:
#
# 1. The PDK's magic technology has no ppolyf_u_3k device (the 3 kOhm/sq
#    poly resistor is a process option with the same drawn layers).  Layout
#    extraction produces `ppolyf_u`, so the two classes are equated; width
#    and length are still compared, only the class name is aliased.
# 2. MIM stacks are drawn as N parallel unit caps; the schematic carries
#    the same stack as one device with m=N.  Enable parallel combination.
# 3. Magic extracts parasitic gate overlap capacitors (cap_*mos*_b) that
#    have no schematic counterpart; they are ignored, as in the PDK flow.

source /foss/pdks/gf180mcuD/libs.tech/netgen/gf180mcuD_setup.tcl

# Netgen wants circuit-scoped class names here.  The schematic class is
# ppolyf_u_3k; extraction always produces ppolyf_u.
if {[lsearch $cells1 ppolyf_u] >= 0 && [lsearch $cells2 ppolyf_u_3k] >= 0} {
    equate classes "-circuit1 ppolyf_u" "-circuit2 ppolyf_u_3k"
}
if {[lsearch $cells2 ppolyf_u] >= 0 && [lsearch $cells1 ppolyf_u_3k] >= 0} {
    equate classes "-circuit2 ppolyf_u" "-circuit1 ppolyf_u_3k"
}

# The PDK setup applies series/parallel reduction only to classes present in
# each circuit, so mirror those settings onto the schematic-only 3k class.
foreach ckt {-circuit1 -circuit2} {
    set cells [expr {$ckt eq "-circuit1" ? "cells1" : "cells2"}]
    if {[lsearch [set $cells] ppolyf_u_3k] >= 0} {
        permute "$ckt ppolyf_u_3k" 1 2
        property "$ckt ppolyf_u_3k" series enable
        property "$ckt ppolyf_u_3k" series {r_width critical}
        property "$ckt ppolyf_u_3k" series {r_length add}
        property "$ckt ppolyf_u_3k" tolerance {r_length 0.01} {r_width 0.01}
        property "$ckt ppolyf_u_3k" delete par1 pm par r
    }
}

foreach ckt {-circuit1 -circuit2} {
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
