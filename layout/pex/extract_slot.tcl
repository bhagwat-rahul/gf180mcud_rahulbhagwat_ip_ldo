# Run inside iic-osic-tools in an empty output directory with layout/.magicrc.
# SLOT_TOP may select an uncommitted assembly outside layout/.
crashbackups stop
drc off
set lib [file normalize [file join [file dirname [info script]] ..]]
if {[info exists env(SLOT_LIBRARY)]} {set lib [file normalize $env(SLOT_LIBRARY)]}
set top [file join $lib slot_17.mag]
if {[info exists env(SLOT_TOP)]} {set top [file normalize $env(SLOT_TOP)]}
if {![file exists $top]} {error "No slot top at $top"}
# Magic resolves relative child paths against the parent MAG location. Use
# a single cell library even when the supplied top is a scratch assembly.
set cells [file normalize slot_rc_inputs]
if {[file exists $cells]} {error "use a fresh output directory"}
file mkdir $cells
foreach src [glob -directory $lib *.mag] {
    if {[file tail $src] ne [file tail $top]} {file copy $src $cells}
}
file copy $top $cells
path search +$cells
load [file join $cells [file tail $top]]
select top cell
expand
flatten slot_17_rc
load slot_17_rc
select top cell
save slot_17_rc
extract do local
extract no resistance
extract all

# Prepare explicit drive points for Magic's traversal. These are extraction
# metadata only: never change paint, the device list, or any resistance.
set fn slot_17_rc.ext
set f [open $fn]; set ext [split [read $f] \n]; close $f
set f [open slot_17_rc.mag]; set mag [split [read $f] \n]; close $f
foreach line $mag {
    if {[regexp {^[rf]label (metal[1-5]) (-?\d+) (-?\d+) (-?\d+) (-?\d+) .* (\S+)$} $line -> layer x y X Y name]} {
        set pos($name) [list [expr {($x+$X)/2}] [expr {($y+$Y)/2}] [string map {metal m} $layer]]
    }
}
set normalized {}
foreach line $ext {
    if {[regexp {^attr (\S+) .* "[^" ]+\.res:drive_} $line -> n]} {
        regsub {"[^" ]+\.(res:drive_)} $line {"\1} line
        set anchored($n) 1
    } elseif {[regexp {^port "([^"]+)"} $line -> n]} {
        set anchored($n) 1
    } elseif {[regexp {^node "([^"]+)" \S+ \S+ (\d+) (\d+) (\S+)} $line -> n x y layer]} {
        set loc($n) [list [expr {$x+1}] [expr {$y+1}] $layer]
    } elseif {[regexp {^equiv "([^"]+)" "([^"]+)"} $line -> n alias]} {
        lappend aliases($n) $alias
    } elseif {[regexp {^device (\S+)} $line -> kind]} {
        set terms [regexp -all -inline {"[^"]+"} $line]
        # The first string is bulk; a resistor's next string names the
        # device body, not one of its three electrical connections.
        set first [expr {$kind eq "rsubckt" ? 2 : 1}]
        foreach t [lrange $terms $first end] {set used([string trim $t \"]) 1}
    }
    lappend normalized $line
}
foreach n [array names used] {
    if {[info exists anchored($n)]} continue
    set p $loc($n)
    set labels [list $n]
    if {[info exists aliases($n)]} {set labels [concat $labels $aliases($n)]}
    foreach label $labels {
        if {[info exists pos($label)]} {set p $pos($label); break}
    }
    lassign $p x y layer
    set extra($n) "attr \"$n\" $x $y $x $y $layer \"res:drive\""
}
if {![info exists pos(frame.vss3v3)] || [lsearch -exact $aliases(VSS) frame.vss3v3] < 0} {error "west return is not on VSS"}
lassign $pos(frame.vss3v3) x y layer
set extra(VSS) "attr VSS $x $y $x $y $layer \"res:drive_west\""
set f [open $fn w]
foreach line $normalized {
    puts $f $line
    if {[regexp {^(?:node|substrate) "([^"]+)"} $line -> n] && [info exists extra($n)]} {puts $f $extra($n)}
}
close $f
# extresist in Magic 8.3.685 treats ordinary MOS pin labels as breakpoints,
# then ext2spice identifies their hierarchical aliases. That can bypass R
# between physically distinct points without failing collapsed LVS. Use the
# saved .ext drive points / ports as the sole annotators of unchanged paint.
select top cell
box values {*}[select bbox]
erase labels
extresist simplify off
extresist threshold 0
extresist minres 0
extresist mindelay 0
extresist all
ext2spice lvs
ext2spice subcircuit top on
ext2spice cthresh 0.01
ext2spice extresist on
ext2spice -o slot_magic.spice

# Verify every physical edge survives ext2spice (an equipotential collapse
# can otherwise hide an alias shortcut). Use Magic's .res.ext ohms verbatim:
# EFread in 8.3.685 adds 0.5 milliohm per edge before the SPICE writer.
set f [open slot_17_rc.res.ext]; set resist [split [read $f] \n]; close $f
set edges {}; set physical {}; set ground {}; set actual [dict create]
foreach line $resist {
    if {[regexp {^resist "([^"]+)" "([^"]+)" (\S+)} $line -> a b value]} {
        if {$a eq $b || $value <= 0} {error "invalid physical edge: $line"}
        lappend edges [lsort [list $a $b]]
        lappend physical "R[llength $physical] $a $b $value"
    } elseif {[regexp {^rnode "([^"]+)" \S+ \S+ (\d+) (\d+)} $line -> n x y]} {
        if {$n eq "VSS"} {lappend ground [list $x $y]} elseif {[dict exists $actual $n]} {error "duplicate resistance node $n"}
        dict set actual $n [list $x $y]
    }
}
if {[lsort $ground] ne [lsort [list [lrange $pos(VSS) 0 1] [lrange $pos(frame.vss3v3) 0 1]]]} {error "incorrect VSS anchors: $ground"}
set f [open slot_magic.spice]; set spice [split [read $f] \n]; close $f
set exported {}; set result {}; set inserted 0
foreach line $spice {
    if {[regexp {^R\S+ (\S+) (\S+) (\S+)} $line -> a b value]} {
        lappend exported [lsort [list $a $b]]
        if {!$inserted} {lappend result [join $physical \n]; set inserted 1}
    } else {lappend result $line}
}
if {!$inserted || [lsort $exported] ne [lsort $edges]} {error "physical R graph changed during SPICE export"}
set f [open slot_17_rc.spice w]; puts -nonewline $f [join $result \n]; close $f
quit -noprompt
