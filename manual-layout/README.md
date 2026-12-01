# Manual-layout device inventory

Generated from `.amp/xs_bulk/ldo_tb.spice` with the GF180MCU-D
Magic rcfile. Each block is a real Magic cell with child device/cap/
resistor instances and text net labels. There is **no wiring** and no
DRC/LVS claim yet; this is the starting hierarchy for manual placement
and routing.

Large `m` devices are real finger-grid cells. MIM capacitors are
generated as cap banks with `m` unit tiles. `ldo_top` instantiates the
block cells.
