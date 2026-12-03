# Layout device inventory

Generated from `.amp/xs_bulk/ldo_tb.spice` with the GF180MCU-D
Magic rcfile. Each block is a real Magic cell with child device/cap/
resistor instances and text net labels. There is **no wiring** and no
DRC/LVS claim yet; this is the starting hierarchy for manual placement
and routing.

Large `m` devices are real finger-grid cells. MIM capacitors are
generated as cap banks with `m` unit tiles. `ldo_top` instantiates the
block cells.

The generated leaves now carry terminal ports: `D/G/S/B` on MOS and MOS
arrays, `P/N/B` on resistors, and `<CELL>_TOP`/`<CELL>_BOT` on MIM cells.
The blocks still have no wiring; the ports are there so hierarchical LVS
can work once you route them.

Regenerate the inventory with `python3 scripts/gen_layout.py`. It preserves
this README, `LAYOUT_GUIDE.md`, the two top cells and the two fixed diffusion
resistors; it regenerates the other .mag cells.

## Resistor cells

There are two folded poly resistor generators:

- `res_ppolyf_u*` — standard PRES, 350 ohm/sq, `ppolyres` layers.
- `res_ppolyf_u_1k*` — high-res HRES, 1000 ohm/sq, `hires`/`nhighres`
  layers (GDS 62/0 Resistor) and W >= 1.0 um.

Bodies longer than 100 um are split into equal series segments joined by
metal1 straps; netgen's PDK series reduction merges them back into one
resistor.  Both generators produce DRC-clean cells that LVS-match the
schematic geometry.  After changing resistor W/L in xschem, refresh the whole inventory
with `python3 scripts/gen_layout.py`.

The former 3k resistors use the manufacturable 1k HRES device, not 3k:
3k is not implemented in the gf180mcuD Magic/open_pdks technology.  They
use W=1.0 um and lengths solved from the PDK model equations (sheet rho
plus width/length corrections) so the simulated resistances match the
old 3k design.  The low-value resistors (including the 100 um-wide power
resistor) remain standard 350 ohm/sq `ppolyf_u`.  All resistor cells are
DRC clean and LVS clean against the converted schematic.

The two diffusion resistors (`nplus_u`, `pplus_u`) are kept as the known-good
straight cells in `layout/`.  Their terminals are the small metal1
contact pads at the body ends, not the guard-ring bars.  Existing
`ldo_top` and block inventory placements were computed from the old
resistor bboxes, so they must be re-placed before wiring.

## Layout guide

See [`LAYOUT_GUIDE.md`](LAYOUT_GUIDE.md) for the leaf-to-top edit order,
per-block device/net tables, terminal conventions and layout notes.
