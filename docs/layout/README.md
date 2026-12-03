# Layout device inventory

Generated from `.amp/xs_bulk/ldo_tb.spice` with the GF180MCU-D
Magic rcfile. Each block is a real Magic cell with child device/cap/
resistor instances and text net labels. There is **no block wiring**;
this is the starting hierarchy for manual placement and routing.

The **55 leaf cells** are individually verified: 55/55 pass Magic full DRC
and 55/55 pass Netgen LVS against independent per-cell references. A
5 nm GUI save-all (`layout/.magicrc`; batch `scripts/save_layout.sh`)
preserves that result: 55/55 DRC and 55/55 LVS on the saved copy.
`ldo_top` DRC is 0. See
[`VERIFICATION.md`](VERIFICATION.md) for the commands and the size table.

Large `m` devices are real finger-grid cells. MIM capacitors are
generated as cap banks from temporary unit tiles, which are removed after
flattening. `ldo_top` instantiates the block cells.

The generated leaves carry terminal ports: `D/G/S/B` on MOS and MOS
arrays, `P/N/B` on HRES/diffusion resistors, `P/N` on PRES resistors
(the p-well is the substrate), and `<CELL>_TOP`/`<CELL>_BOT` on MIM cells.

Regenerate a separate inventory with `python3 scripts/gen_layout.py --out .amp/layout-test`.
The default output is `layout/`, where all `.mag` files except `slot17.mag`
and `slot17_wrapper.mag` are regenerated. The folder contains the 65
`.mag` files plus the hidden `.magicrc` startup; these docs live in
`docs/layout/`.

## Saving

**Start Magic from `layout/`.** Magic reads the system rc, then
`~/.magicrc`, then `./.magicrc`. The container's `~/.magicrc` sources the
GF180 PDK rc; `layout/.magicrc` re-sources it and sets the 5 nm grid.

**Always make `ldo_top` the edit cell before saving.** Saving from
`ldo_bias` (1:5) or `ldo_load` (1:10) makes Magic normalize their child
leaves to the block's coarser file scale, which rounds 5 nm contacts and
vias. `source scripts/save_all.tcl` loads the top first, then writes all
cells at 5 nm.

Fallbacks if you launched from elsewhere:

- In a live Magic console, `source scripts/save_all.tcl` saves the
  **current edited cells** at 5 nm without reloading.
- `scripts/save_layout.sh` batch-saves the on-disk hierarchy.

A default 50 nm session rounds 0.28 µm gates to 0.30 µm and 0.23 µm
contacts to 0.06 µm; that is why a 50 nm save-all produces DRC errors. The
5 nm grid is the PDK design grid. The custom `RBLEED`/`RZB` cells are also
50 nm-safe, but that does not make the rest of the hierarchy safe at 50 nm.

## Resistor cells

- `res_ppolyf_u_1k*` — high-res HRES, 1000 ohm/sq. Bodies over 100 µm are
  split into equal straight series segments joined by metal1 straps;
  Netgen's PDK series reduction merges them back into one resistor.
- `res_ppolyf_u*` — standard PRES, 350 ohm/sq. Bodies over 100 µm use the
  PDK snake gencell; the 222.66 µm part is 3 fingers, **3.80 × 76.54 µm**,
  and extracts as one 222.66 µm device. Short PRES cells stay straight. A
  0.30 µm metal1 pad is added over each poly contact so both `P` and `N`
  survive extraction. The p-well is the substrate and is tied to VSS
  globally.
- `res_pplus_u*` — `RBLEED`, folded as described below.
- `res_nplus_u*` — `RZB`, straight custom N+ resistor.

The former 3k resistors use the manufacturable 1k HRES device, not 3k:
3k is not implemented in the gf180mcuD Magic/open_pdks technology. They
use W=1.0 µm and lengths solved from the PDK model equations (sheet rho
plus width/length corrections) so the simulated resistances match the
old 3k design.

`RBLEED` (`res_pplus_u_w0p5_l863p541.mag`) is nine **0.500 µm** wide P+
diffusion strips in one n-well. Metal1 joins alternating ends in series.
Each strip is 95.950 µm long, totaling **863.55 µm** (the nearest 50 nm
multiple to the schematic's 863.541 µm; 0.001% long). Every rectangle edge,
including the 0.30 µm contacts, is on a 50 nm grid, so this cell alone
survives a 50 nm save; the hierarchy still needs the 5 nm guard. It measures
**16.10 × 100.75 µm** including the well. Connect `P` to VSS, `N` to VOUT
and the ring `B` to VIN. The saved leaf passes Magic full DRC at both 5 nm
and 50 nm, KLayout local DRC and the GF180 Netgen LVS deck (10 nm series
tolerance). KLayout's separate exact-parameter LVS reports the 9 nm length
difference.

`RZB` (`res_nplus_u_w0p5_l179p5.mag`) is a straight custom N+ resistor at
the schematic **W=0.5 µm**, L=179.5 µm. It is **3.60 × 184.60 µm** including
the p-well guard, so it fits unfolded; no fold is needed. Every edge is on
a 50 nm grid, including the 0.30 µm contacts, and it passes individual
Magic DRC and Netgen LVS. Connect `P` to COMP2, `N` to COMP and the p+
guard ring `B` to VSS.

## Layout guide

See [`LAYOUT_GUIDE.md`](LAYOUT_GUIDE.md) for the leaf-to-top edit order,
per-block device/net tables, terminal conventions and layout notes.
