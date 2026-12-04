# Manual layout guide — 1 kΩ HRES LDO

Source of truth: the current `schematics/` and `.amp/xs_bulk/ldo_tb.spice`.
This guide is for `layout/`, the flat, hand-wireable 1 kΩ HRES hierarchy.

## What is here

`layout/` currently contains:

- **7 block cells** — real Magic cells with labelled child devices but **no
  wiring**: `ldo_softstart`, `ldo_power_stage`, `ldo_bias`, `ldo_startup`,
  `ldo_pgood`, `ldo_load`, `ldo_error_amp`.
- **1 assembly cell** — `ldo_top`, which instantiates the seven blocks and
  the top-level passives.
- **55 generated leaf cells** — 19 single MOSFETs, 12 MOSFET arrays,
  8 MIM banks, 7 HRES, 7 PRES and the 2 diffusion resistors.
- **2 top cells** — `slot17_wrapper` (harness frame) and `slot17`
  (wrapper + `ldo_top`).

**Do not rerun `scripts/gen_layout.py` after you start wiring.**
That script deletes the generated .mag cells and regenerates the inventory;
only `slot17.mag` and `slot17_wrapper.mag` are preserved. To generate fresh
cells without disturbing placement or wiring, use `--out` with a scratch
directory. The layout folder contains 65 `.mag` files plus the hidden
`.magicrc` startup; these docs are in `docs/layout/`.

**Save on the 5 nm grid, from `ldo_top`:** start Magic from `layout/`
(its `.magicrc` sets 5 nm), and make `ldo_top` the edit cell before
saving. Never save-all from `ldo_bias` (1:5) or `ldo_load` (1:10): those
block saves normalize their child leaves to the block's coarser scale and
round 5 nm contacts/vias. Use `source scripts/save_all.tcl` (it loads the
top first) or `scripts/save_layout.sh` for a batch save.

The blocks are inventory rows, not placed circuits. Every block label is a
text label; the block pins are Magic ports. The generated leaves now carry
terminal ports: MOS and MOS arrays use `D/G/S/B`; HRES and diffusion
resistors use `P/N/B`; PRES resistors use `P/N`; MIM cells use
`<CELL>_TOP`/`<CELL>_BOT`. Verify the port classes and the
parent net labels before hierarchical LVS. If you change a device geometry,
regenerate it and preserve the same port names.

Start Magic **from `layout/`** so it reads the local `.magicrc`, then open
the cell:

```sh
cd layout
magic ldo_bias.mag
```

`schematics/xschemrc` is an Xschem rcfile, not a Magic one; do not pass it
to `magic`.

Run DRC/extract/LVS from the block cell once it is wired. The leaf cells
were checked with `scripts/check_leaf_drc.py` and
`scripts/check_leaf_lvs.py`; both default to `--src layout`.

## Readiness check

The starting point is ready for manual floorplanning. All **55 leaves pass
Magic full DRC and Netgen LVS individually**; a 5 nm save-all preserves
55/55 DRC and 55/55 LVS, and `ldo_top` DRC is 0. The blocks are unwired
inventory rows; `ldo_top` instantiates the blocks and top-level passives.
No further cell regeneration is required unless you change a device W/L/m
or decide to re-tile a cap/resistor. The `slot17` placement is only a
placeholder and is not slot-fit.

## Edit order (leaf to top)

The block tier is sorted by schematic item count, smallest first. The leaf
cells are not hand-wired; they are regenerated from the netlist or from
`scripts/gen_layout.py`.

| Order | File | Kind | Items | Parent | Action |
|---:|---|---|---:|---|---|
| 0 | `dev_*`, `arr_*`, `cap_*`, `res_*` | generated leaf | 1 device each | blocks | regenerate if geometry changes; ports are present |
| 1 | `ldo_softstart.mag` | block | 3 | `ldo_top` | place + wire + port |
| 2 | `ldo_power_stage.mag` | block | 4 | `ldo_top` | place + wire + port |
| 3 | `ldo_bias.mag` | block | 8 | `ldo_top` | place + wire + port |
| 4 | `ldo_startup.mag` | block | 12 | `ldo_top` | place + wire + port |
| 5 | `ldo_pgood.mag` | block | 15 | `ldo_top` | place + wire + port |
| 6 | `ldo_load.mag` | block | 18 | `ldo_top` | place + wire + port |
| 7 | `ldo_error_amp.mag` | block | 20 | `ldo_top` | place + wire + port |
| 8 | `ldo_top.mag` | assembly | 19 (7 child + 12 passives) | `slot17` | floorplan + global routing |
| 9 | `slot17_wrapper.mag` | harness | 0 | `slot17` | do not edit |
| 10 | `slot17.mag` | top | 2 uses | — | assemble + pin labels |

## Net glossary

| Net | Meaning |
|---|---|
| `VIN`, `VSS` | 3.3 V supply and return |
| `VOUT` | 1.8 V regulated output |
| `VREF`, `VREF_SS` | external 1.2 V reference and soft-start ramp |
| `IBIAS` | external 1 µA bias input |
| `EN`, `ENB`, `STBY` | enable, active-low enable, standby |
| `LDENB` | active-high on-die load disable |
| `PGOOD` | power-good output |
| `GATE` | pass-device gate |
| `PB`, `NB`, `VP` | bias mirror and cascode nodes |
| `TAIL`, `A`, `EA`, `Q`, `MC` | error-amplifier internal nodes |
| `CMAVG`, `RUN_BIAS`, `MODEG` | adaptive-bias / mode nodes |
| `COMP`, `COMP2`, `CCF`, `CGFF` | compensation and soft-connect nodes |
| `SWGC`, `SWGCC`, `BLD`, `BLED` | startup switch and bleed nodes |
| `PRE`, `PREG` | preload source and gate-bias nodes |
| `DIS` | power-stage discharge node |
| `MIR`, `RAW`, `THRESH`, `HYS` | PGOOD comparator nodes |
| `LDB`, `LOAD_DIS`, `ISET`, `IREF` | load enable, mirror and set nodes |
| `STBYB`, `LDENB_B` | buffered standby / load-disable nodes |
| `net1`, `net2` | load NAND stack internal nodes |

## Global layout rules

- Start Magic from `layout/`; its `.magicrc` sources the GF180MCU-D PDK
  tech. (`schematics/xschemrc` is for Xschem, not Magic.) Work on the 5 nm
  grid; keep all generated cells at `magscale 1 10`.
- Active circuitry uses **metal1–metal3 only**. MIM uses metal4/metal5.
  Do not route m4/m5 through a cap bank except the plates; MIMTM.10 forbids
  via3 under the bottom plate.
- Keep the device cells as generated. If a W/L/m changes, regenerate the leaf
  and re-port; do not hand-stretch a PDK gencell.
- Keep a port label on every block pin and every leaf terminal. Use the exact
  net names from the tables. The generated leaves now have `D/G/S/B`, `P/N/B`
  or `_TOP/_BOT` ports; do not delete them when you edit a cell.
- Every MOS well/guard ring needs a tap: NMOS pwell/psubdiff to VSS, PMOS
  nwell/nsubdiff to VIN. Do not tie a guard ring to a switched source unless
  the schematic explicitly does so.
- Match critical devices: input pairs, current mirrors, load mirror, PGOOD
  comparator pair, divider resistors. Same orientation, same unit cells,
  common-centroid where possible, dummy fingers at array ends, symmetric
  routing, no thermal gradient across the pair.
- High-impedance nodes (`VREF_SS`, `PB`, `IBIAS`, `THRESH`, `IREF`, `MC`,
  `COMP`, `COMP2`, `EA`, `A`, `SWGC`, `SWGCC`) get short routes, quiet
  shielding, and guard rings. Do not cross them with VOUT/GATE or digital
  switching lines.
- 100 mA paths (`VIN`, `VSS`, `VOUT`, `GATE`, `IREF`, `VLOAD`) need wide
  stacked metal, via arrays, and a checked EM/IR budget. Use many vias, not
  one; do not rely on a single m1 strap.
- Kelvin-sense `VOUT` at the load/pass-device output, not at the far end of a
  power rail. Keep the feedback divider and error-amp `VFB` tap on that sense
  point.
- Put the quiet blocks (bias, pgood, softstart, error amp) away from the
  power stage and load. Use a star VSS: power-stage/load return and analog
  return meet at one point near the pad.
- Add antenna diodes or m1/m2 bridges on long gate runs. The top already has
  an antenna diode on `LDENB`; check every long gate net after routing.
- After each block: DRC, extract, LVS against its subckt, antenna check, then
  PEX. Do not wait until `ldo_top` to discover a port or net error.

## 1. `ldo_softstart.mag`

Source: `ldo_softstart` subckt. Pins: `VSS`, `ENB`, `VREF`, `VREF_SS`.
Items: 3. This is the 1 MΩ / 10 pF reference ramp.

| Device | Type / size | Terminals → nets |
|---|---|---|
| `XRSS` | `ppolyf_u_1k` W=1.0 µm L=496.878 µm | `+`=VREF_SS, `-`=VREF, `B`=VSS |
| `XCSS` | MIM 70.713 × 70.713 µm, m=1 (10 pF) | `1`=VREF_SS, `2`=VSS |
| `XMNRESET` | `nfet_03v3` W=2 µm L=0.5 µm | `D`=VREF_SS, `G`=ENB, `S`=VSS, `B`=VSS |

Layout notes:

- `VREF_SS` is the high-impedance error-amp reference. Keep the RSS/CSS node
  short, on m1/m2, over quiet VSS; guard it from `VOUT`, `GATE` and `ENB`.
- Put `CSS` immediately next to the error-amp input and the RSS end. The
  bottom plate (m4) should be the VSS side; the top plate (m5) is `VREF_SS`.
- `XMNRESET` drains the ramp; place it next to `CSS` so the reset current does
  not run through the ramp node. Gate `ENB` is a quiet control.
- RSS is a 1 kΩ/sq HRES with a pwell guard ring. Tie the ring to VSS, not to
  the resistor body. Use the generator's end pads; do not contact the ring.
- `VREF` is the clean reference; route it as a shielded m2/m3 trace, not next
  to `ENB`.

## 2. `ldo_power_stage.mag`

Source: `ldo_power_stage` subckt. Pins: `VIN`, `VSS`, `EN`, `ENB`, `GATE`,
`VOUT`, `PB`, `STBY`, `PGOOD`. The error amp drives `GATE`; the local line-rejection driver drives the pass array's internal gate `PG`. Do not short `PG` to `GATE` at the top level.

| Device | Type / size | Terminals → nets |
|---|---|---|
| `XMPASS` | `pfet_03v3` W=50 µm L=0.28 µm, m=400 | `D`=VOUT, `G`=PG, `S`=VIN, `B`=VIN |
| `XMPOFF` | `pfet_03v3` W=40 µm L=0.5 µm | `D`=GATE, `G`=EN, `S`=VIN, `B`=VIN |
| `XRDIS` | `ppolyf_u` W=10 µm L=14.114 µm (≈500 Ω) | `+`=DIS, `-`=VOUT, `B`=VSS |
| `XMNDIS` | `nfet_03v3` W=20 µm L=0.5 µm | `D`=DIS, `G`=ENB, `S`=VSS, `B`=VSS |

Layout notes:

- `XMPASS` is the dominant block. Use the finger grid as generated; do not
  reorder fingers. Source bus to VIN, drain bus to VOUT, gate rail to PG.
  Strap both ends of the gate rail and both source/drain buses; a single-end
  feed creates a gate-delay gradient across 400 fingers.
- Size the VIN/VOUT m1/m2/m3 straps for 100 mA DC plus transient. Use via
  arrays at every layer change. Check electromigration and IR drop; the pass
  device is also the main heat source.
- `MPOFF` must pull GATE high when EN=0. Place it at the gate-rail end nearest
  the error amp, with a short VIN connection. Its source/bulk are VIN.
- `RDIS`/`MNDIS` are the output discharge. `DIS` is an internal node; do not
  promote it to a top-level pin. Route the discharge current to VOUT with a
  dedicated wide m1/m2 path, not through the feedback sense line.
- Keep the VOUT power rail and the VOUT sense tap separate until the star
  point. The feedback divider should see the regulated output, not the IR
  drop under the pass device.
- Guard ring: nwell/nsubdiff ring to VIN around the PMOS array; pwell/psubdiff
  ring to VSS around the NMOS discharge. Bulk of MPASS is VIN.
- Keep this block a child cell in `layout`; it is not flattened. Do not
  flatten unless you deliberately want a single-level LVS.

## 3. `ldo_bias.mag`

Source: `ldo_bias` subckt. Pins: `VIN`, `VSS`, `IBIAS`, `EN`, `STBY`,
`GATE`, `ENB`, `PB`. Items: 10. This is the 1 µA entry, PB bias and adaptive
replica.

| Device | Type / size | Terminals → nets |
|---|---|---|
| `XMNREF` | `nfet_03v3` W=2 µm L=2 µm | `D`=IBIAS, `G`=IBIAS, `S`=VSS, `B`=VSS |
| `XMNCOPY` | `nfet_03v3` W=2 µm L=2 µm | `D`=PB, `G`=IBIAS, `S`=VSS, `B`=VSS |
| `XMPREF` | `pfet_03v3` W=4 µm L=2 µm | `D`=PB, `G`=PB, `S`=VIN, `B`=VIN |
| `XMPADEN` | `pfet_03v3` W=4 µm L=0.5 µm | `D`=ADSUP, `G`=ENB, `S`=VIN, `B`=VIN |
| `XMPADMODE` | `pfet_03v3` W=4 µm L=0.5 µm | `D`=ADSOURCE, `G`=STBY, `S`=ADSUP, `B`=VIN |
| `XMPREPLICA` | `pfet_03v3` W=0.22 µm L=0.28 µm | `D`=AD, `G`=GATE, `S`=ADSOURCE, `B`=VIN |
| `XMNADREF`, `XMNADCOPY` | `nfet_03v3` W=4 µm L=2 µm each | drains AD, PB respectively; gates AD; sources and bulks VSS |
| `XMPINV` | `pfet_03v3` W=2 µm L=0.5 µm | `D`=ENB, `G`=EN, `S`=VIN, `B`=VIN |
| `XMNINV` | `nfet_03v3` W=1 µm L=0.5 µm | `D`=ENB, `G`=EN, `S`=VSS, `B`=VSS |

Layout notes:

- `IBIAS` is a 1 µA pad input and the diode node. It is extremely sensitive
  to leakage and noise. Keep the pad-to-XMNREF route short, guarded, and away
  from the EN inverter and any switching node. Add ESD/leakage review at the
  pad (top level).
- Match `XMNREF`/`XMNCOPY` as a 1:1 pair: same orientation, adjacent, common
  centroid, dummy devices if the array allows. `XMPREF` is the PMOS mirror;
  keep it close to the NMOS pair so PB is a short, quiet node.
- `PB` is the tail-bias node for the error amp and PGOOD. Route it as a
  shielded m2/m3 trace; it should not cross `GATE`, `VOUT` or the power stage.
- `XMPREPLICA` is a small 0.22/0.28 device sensing `GATE`. Place it near the
  error-amp/pass-gate side so the replica sees the same gate voltage; its
  source is `ADSOURCE`, not VIN.
- `ADSUP`/`ADSOURCE` are switched bias rails. Keep the switches close to the
  replica; do not let the adaptive-bias current run across the chip.
- The EN inverter switches; keep it at the block edge, away from `IBIAS` and
  `PB`. Its VSS return should go to the quiet analog VSS, not the power-stage
  return.
- Bulk: all PMOS nwell to VIN, all NMOS pwell to VSS. `XMPREPLICA` bulk is VIN
  even though its source is `ADSOURCE`; that is in the netlist and is legal.

## 4. `ldo_startup.mag`

Source: `ldo_startup` subckt. Pins: `VIN`, `VSS`, `COMP2`, `GATE`, `VOUT`,
`ENB`. Items: 12. This is the soft-connect/compensation startup and
bleed network.

| Device | Type / size | Terminals → nets |
|---|---|---|
| `XCC` | MIM 97.817 × 97.817 µm, m=21 (≈402 pF) | `1`=COMP2, `2`=CCF |
| `XCGF` | MIM 70.713 × 70.713 µm, m=2 (20 pF) | `1`=GATE, `2`=CGFF |
| `XMPCC` | `pfet_03v3` W=50 µm L=0.28 µm, m=10 | `D`=CCF, `G`=SWGCC, `S`=VOUT, `B`=VOUT |
| `XMPCG` | `pfet_03v3` W=50 µm L=0.28 µm, m=4 | `D`=CGFF, `G`=SWGC, `S`=VOUT, `B`=VOUT |
| `XRSWGC` | `ppolyf_u_1k` W=1.0 µm L=496.878 µm | `+`=SWGC, `-`=ENB, `B`=VSS |
| `XCSWGC` | MIM 88.096 × 88.096 µm (≈15.5 pF) | `1`=SWGC, `2`=VIN |
| `XRSWGCC` | `ppolyf_u_1k` W=1.0 µm L=496.878 µm | `+`=SWGCC, `-`=ENB, `B`=VSS |
| `XCSWGCC` | MIM 92.498 × 92.498 µm (≈17.1 pF) | `1`=SWGCC, `2`=VIN |
| `XRBLD` | `ppolyf_u` W=5 µm L=28.571 µm (≈2 kΩ) | `+`=BLD, `-`=VOUT, `B`=VSS |
| `XMNBLD` | `nfet_03v3` W=10 µm L=0.5 µm | `D`=BLD, `G`=BLED, `S`=VSS, `B`=VSS |
| `XRBLEDPD1` | `ppolyf_u_1k` W=1.0 µm L=124.594 µm | `+`=BLED, `-`=SWGCC, `B`=VSS |
| `XRBLEDPD2` | `ppolyf_u_1k` W=1.0 µm L=496.878 µm | `+`=VSS, `-`=BLED, `B`=VSS |

Layout notes:

- `XCC` is 402 pF and dominates the block area. Place it immediately next to
  the error-amp `COMP2`/`CCF` pins; the `COMP2` route must be short and
  shielded. `CCF` is a switch node; keep its m4/m5 plate orientation such
  that `COMP2` is the top plate and `CCF` the bottom plate if the stack
  permits, so substrate noise couples to the switch node rather than the
  compensation node.
- `XCGF` is the smaller 20 pF gate cap. Place it next to `GATE`/`CGFF`; same
  orientation rule: quiet/high-impedance `GATE` on the top plate, `CGFF` on
  the bottom plate.
- The switch arrays `XMPCC` (10 fingers) and `XMPCG` (4 fingers) connect
  `VOUT` to the cap nodes. Use wide m1/m2/m3 for the inrush; these are pulsed
  currents. Keep the gate drives `SWGCC`/`SWGC` short and away from the
  reference.
- `XRSWGC`/`XRSWGCC` and `XCSWGC`/`XCSWGCC` set the switch timing. These are
  high-impedance, long-time-constant nodes; guard them and keep leakage low.
  The MIM bottom plates go to VIN; the top plates are the switch nodes.
- `XRBLD`/`XMNBLD`/`XRBLEDPD1`/`XRBLEDPD2` form the bleed. `BLED` is a
  high-impedance internal node; route it short. The bleed current is small,
  so use m1/m2, not wide power metal.
## 5. `ldo_pgood.mag`

Source: `ldo_pgood` subckt. Pins: `VIN`, `VSS`, `PB`, `EN`, `ENB`, `VREF`,
`VFB`, `PGOOD`. Items: 15. This is the final-reference comparator, hysteresis
and output buffer.

| Device | Type / size | Terminals → nets |
|---|---|---|
| `XMPEN` | `pfet_03v3` W=8 µm L=0.5 µm | `D`=VP, `G`=ENB, `S`=VIN, `B`=VIN |
| `XMPBIAS` | `pfet_03v3` W=2 µm L=2 µm | `D`=NB, `G`=PB, `S`=VP, `B`=VIN |
| `XMNBIAS` | `nfet_03v3` W=2 µm L=2 µm | `D`=NB, `G`=NB, `S`=VSS, `B`=VSS |
| `XMPMIR` | `pfet_03v3` W=4 µm L=2 µm | `D`=MIR, `G`=MIR, `S`=VP, `B`=VIN |
| `XMPOUT` | `pfet_03v3` W=4 µm L=2 µm | `D`=RAW, `G`=MIR, `S`=VP, `B`=VIN |
| `XMNREF` | `nfet_03v3` W=8 µm L=1 µm | `D`=MIR, `G`=THRESH, `S`=TAIL, `B`=VSS |
| `XMNFB` | `nfet_03v3` W=8 µm L=1 µm | `D`=RAW, `G`=VFB, `S`=TAIL, `B`=VSS |
| `XMNTAIL` | `nfet_03v3` W=2 µm L=2 µm | `D`=TAIL, `G`=NB, `S`=VSS, `B`=VSS |
| `XMPBUF` | `pfet_03v3` W=2 µm L=0.5 µm | `D`=PGOOD, `G`=RAW, `S`=VIN, `B`=VIN |
| `XMNBUF` | `nfet_03v3` W=1 µm L=0.5 µm | `D`=PGOOD, `G`=RAW, `S`=VSS, `B`=VSS |
| `XMPOFF` | `pfet_03v3` W=2 µm L=0.5 µm | `D`=RAW, `G`=EN, `S`=VIN, `B`=VIN |
| `XRTH` | `ppolyf_u_1k` W=1.0 µm L=198.805 µm | `+`=THRESH, `-`=VREF, `B`=VSS |
| `XRLOW` | `ppolyf_u_1k` W=1.0 µm L=1787.282 µm | `+`=VSS, `-`=THRESH, `B`=VSS |
| `XRHYS` | `ppolyf_u_1k` W=1.0 µm L=3038.207 µm | `+`=HYS, `-`=THRESH, `B`=VSS |
| `XMNHYS` | `nfet_03v3` W=2 µm L=0.5 µm | `D`=HYS, `G`=PGOOD, `S`=VSS, `B`=VSS |

Layout notes:

- `XMNREF`/`XMNFB` are the comparator input pair. Match them exactly:
  same W/L, same orientation, adjacent, common-centroid, dummy on both
  sides. `THRESH` and `VFB` routes must be symmetric and shielded from
  `PGOOD` and `EN`.
- `XMPMIR`/`XMPOUT` are the PMOS mirror. Match them as a pair; keep the
  `MIR` node short. `XMNTAIL` sets the tail current; place it next to the
  pair.
- `XRTH`/`XRLOW` set the 1.62 V threshold and draw about 1 µA. They are
  long 1 kΩ HRES folds; place them in a quiet area, keep `THRESH` short,
  and tie every pwell ring to VSS. Match the divider ratio with identical
  unit segments and orientation; do not route `THRESH` across the power
  stage.
- `XRHYS` and `XMNHYS` add hysteresis. `HYS` is a high-impedance internal
  node; keep it short. The NMOS gate is `PGOOD`, so it switches; keep it
  away from `VFB`/`THRESH`.
- `XMPBUF`/`XMNBUF` drive `PGOOD`. Use a short, wide-enough m2/m3 route to
  the top-level pin; `PGOOD` is a status signal, not a power driver.
- `XMPOFF` masks the comparator in OFF. Place it at the `RAW` node; its gate
  is `EN`.
- Bulk: all NMOS pwell to VSS; all PMOS nwell to VIN. `XMNREF`/`XMNFB`
  sources are `TAIL`, not VSS; the body must still be VSS.

## 6. `ldo_load.mag`

Source: `ldo_load` subckt. Pins: `VIN`, `VSS`, `IBIAS`, `LDENB`, `PGOOD`,
`STBY`, `VOUT`. The sequencer enables a 16× NMOS and 32× PMOS reference copy for the 210:1 output mirror.

| Device | Type / size | Terminals → nets |
|---|---|---|
| `XMPINV` | `pfet_03v3` W=2 µm L=0.5 µm | `D`=LDB, `G`=LOAD_DIS, `S`=VIN, `B`=VIN |
| `XMNINV` | `nfet_03v3` W=1 µm L=0.5 µm | `D`=LDB, `G`=LOAD_DIS, `S`=VSS, `B`=VSS |
| `XMNSW` | `nfet_03v3` W=50 µm L=0.5 µm, m=8 | `D`=VSS, `G`=LDB, `S`=ISET, `B`=VSS |
| `XMNECO` | `nfet_03v3` W=2 µm L=2 µm, m=16 | `D`=PM, `G`=IBIAS, `S`=ISET, `B`=VSS |
| `XMPEREF`, `XMPECOPY` | `pfet_03v3` W=8 µm L=2 µm, m=1 and 32 | drains PM, PP respectively; gates PM; sources and bulks VIN |
| `XRSET` | `ppolyf_u` W=10 µm L=7.5 µm | `+`=IREF, `-`=PP, `B`=VSS |
| `XMREF` | `nfet_03v3` W=50 µm L=1 µm | `D`=IREF, `G`=IREF, `S`=VSS, `B`=VSS |
| `XMIR` | `nfet_03v3` W=50 µm L=1 µm, m=210 | `D`=VOUT, `G`=IREF, `S`=VSS, `B`=VSS |
| `XMNCL` | `nfet_03v3` W=2 µm L=0.5 µm | `D`=IREF, `G`=LOAD_DIS, `S`=VSS, `B`=VSS |
| `XCIREF` | MIM 92.498 × 92.498 µm (≈17.1 pF) | `1`=IREF, `2`=VSS |
| `XMPSTB` | `pfet_03v3` W=2 µm L=0.5 µm | `D`=STBYB, `G`=STBY, `S`=VIN, `B`=VIN |
| `XMNSTB` | `nfet_03v3` W=1 µm L=0.5 µm | `D`=STBYB, `G`=STBY, `S`=VSS, `B`=VSS |
| `XMPLDB` | `pfet_03v3` W=2 µm L=0.5 µm | `D`=LDENB_B, `G`=LDENB, `S`=VIN, `B`=VIN |
| `XMNLDB` | `nfet_03v3` W=1 µm L=0.5 µm | `D`=LDENB_B, `G`=LDENB, `S`=VSS, `B`=VSS |
| `XMP1` | `pfet_03v3` W=4 µm L=0.5 µm | `D`=LOAD_DIS, `G`=PGOOD, `S`=VIN, `B`=VIN |
| `XMP2` | `pfet_03v3` W=4 µm L=0.5 µm | `D`=LOAD_DIS, `G`=STBYB, `S`=VIN, `B`=VIN |
| `XMP3` | `pfet_03v3` W=4 µm L=0.5 µm | `D`=LOAD_DIS, `G`=LDENB_B, `S`=VIN, `B`=VIN |
| `XMN1` | `nfet_03v3` W=4 µm L=0.5 µm | `D`=LOAD_DIS, `G`=PGOOD, `S`=net1, `B`=VSS |
| `XMN2` | `nfet_03v3` W=4 µm L=0.5 µm | `D`=net1, `G`=STBYB, `S`=net2, `B`=VSS |
| `XMN3` | `nfet_03v3` W=4 µm L=0.5 µm | `D`=net2, `G`=LDENB_B, `S`=VSS, `B`=VSS |

Layout notes:

- `XMIR` is 210 fingers at W=50/L=1. It carries the full 100 mA load. Use the
  generated finger grid; source bus to VSS, drain bus to VOUT, gate rail to
  `IREF`. Strap both ends, use via arrays, and check EM/IR/thermal. Do not
  break the 210:1 ratio by adding/removing fingers.
- `XMREF` is the 1× reference device. Match it to one unit of `XMIR`:
  same orientation, adjacent, common-centroid; `IREF` is the high-impedance
  mirror gate, so keep it short and guard it.
- `XRSET` is in series with the copied reference current. Keep the reference PMOS between its two 16-unit copy arrays; all three share the M5 VIN strap.
- `XCIREF` is the mirror gate decoupling. Put it immediately next to
  `XMREF`/`XMIR`; bottom plate to VSS, top plate to `IREF`. Do not route
  `IREF` across the 210-finger array.
- `XMNSW` switches `ISET` to VSS. Keep its dedicated return to the VSS feed separate from the output fingers' current path.
- The sequencer `XMP1/2/3`, `XMN1/2/3` is a NAND3 of `PGOOD`, `STBYB` and
  `LDENB_B`. `net1`/`net2` are internal; keep them short. The load must turn
  on only after `PGOOD` and must be off in STANDBY/OFF. Check glitch-free
  startup.
- Bulk: all NMOS pwell/guard rings to VSS. `XMN1`/`XMN2` sources are
  `net1`/`net2`, not VSS; do not tie their source diffusions to the guard
  ring. This is a known LVS sensitivity.
- `XMIR` drain is `VOUT`; use a separate Kelvin sense tap for the regulator
  feedback, not the load drain bus.

## 7. `ldo_error_amp.mag`

Source: `ldo_error_amp` subckt. Pins: `VIN`, `VSS`, `PB`, `ENB`, `STBY`,
`VREF`, `VFB`, `GATE`. Items: 20. This is the two-stage error amplifier,
adaptive bias and compensation zero.

| Device | Type / size | Terminals → nets |
|---|---|---|
| `XMPEN` | `pfet_03v3` W=50 µm L=0.5 µm, m=4 | `D`=VP, `G`=ENB, `S`=VIN, `B`=VIN |
| `XMPBIAS` | `pfet_03v3` W=2 µm L=2 µm | `D`=NB, `G`=PB, `S`=VP, `B`=VIN |
| `XMNBIAS` | `nfet_03v3` W=16 µm L=2 µm | `D`=NB, `G`=NB, `S`=VSS, `B`=VSS |
| `XMPBOOST` | `pfet_03v3` W=50 µm L=2 µm, m=2 | `D`=RUN_BIAS, `G`=PB, `S`=VP, `B`=VIN |
| `XMPMODE` | `pfet_03v3` W=40 µm L=0.5 µm | `D`=NB, `G`=MODEG, `S`=RUN_BIAS, `B`=VIN |
| `XRMODE_D` | `ppolyf_u_1k` W=1.0 µm L=496.878 µm | `+`=MODEG, `-`=STBY, `B`=VSS |
| `XCMODE_D` | MIM 49.932 × 49.932 µm (≈5 pF) | `1`=MODEG, `2`=VSS |
| `XMPLA` | `pfet_03v3` W=20 µm L=0.5 µm | `D`=A, `G`=CMAVG, `S`=VP, `B`=VIN |
| `XMPLB` | `pfet_03v3` W=20 µm L=0.5 µm | `D`=EA, `G`=CMAVG, `S`=VP, `B`=VIN |
| `XRA` | `ppolyf_u` W=1 µm L=222.66 µm (≈78 kΩ) | `+`=CMAVG, `-`=A, `B`=VSS |
| `XRB` | `ppolyf_u` W=1 µm L=222.66 µm (≈78 kΩ) | `+`=EA, `-`=CMAVG, `B`=VSS |
| `XMNREF` | `nfet_03v3` W=40 µm L=0.5 µm | `D`=A, `G`=VREF, `S`=TAIL, `B`=VSS |
| `XMNFB` | `nfet_03v3` W=40 µm L=0.5 µm | `D`=EA, `G`=VFB, `S`=TAIL, `B`=VSS |
| `XMNTAIL` | `nfet_03v3` W=32 µm L=2 µm, m=2 | `D`=TAIL, `G`=NB, `S`=VSS, `B`=VSS |
| `XMPMIRDRV` | `pfet_03v3` W=40 µm L=1 µm, m=2 | `D`=Q, `G`=A, `S`=VP, `B`=VIN |
| `XMPDRV` | `pfet_03v3` W=40 µm L=1 µm, m=2 | `D`=GATE, `G`=EA, `S`=VP, `B`=VIN |
| `XMNMIRDRV` | `nfet_03v3` W=40 µm L=1 µm, m=2 | `D`=Q, `G`=Q, `S`=VSS, `B`=VSS |
| `XMNDRV` | `nfet_03v3` W=40 µm L=1 µm, m=2 | `D`=GATE, `G`=Q, `S`=VSS, `B`=VSS |
| `XRZA` | `ppolyf_u` W=5 µm L=14.114 µm (≈1 kΩ) | `+`=MC, `-`=EA, `B`=VSS |
| `XCM` | MIM 70.713 × 70.713 µm (10 pF) | `1`=MC, `2`=GATE |

Layout notes:

- The input pair `XMNREF`/`XMNFB` is the most sensitive matching pair. Use
  identical fingers, same orientation, common-centroid, dummies, and
  symmetric `VREF`/`VFB` routes. Keep them away from the pass device and
  `GATE`.
- `XMPLA`/`XMPLB` are the PMOS mirror load. Match as a pair; keep `CMAVG`
  short. `XRA`/`XRB` are the source-degeneration/zero resistors; place them
  next to their devices and tie the pwell rings to VSS.
- `A`, `EA`, `Q` and `MC` are high-gain/high-impedance nodes. Keep their
  routes short, on m1/m2, over quiet VSS; do not cross `GATE`, `VOUT` or
  `PB`.
- `XMPMIRDRV`/`XMNMIRDRV` form the second-stage mirror; `XMPDRV`/`XMNDRV`
  drive `GATE`. The `GATE` output must be a wide, low-resistance m3/m2 route
  to the power stage. The gate capacitance is 20 mm of PMOS; check the
  driver's current and the gate-rail RC.
- `XRZA` and `XCM` are the compensation zero/cap. Place them next to the
  error-amp output; `MC`/`GATE` are both high-impedance. Put the MIM bottom
  plate on `GATE` (the lower-impedance/switch node) and the top plate on
  `MC`, if the stack permits; document the choice.
- `XMPBOOST`/`XMPMODE`/`XRMODE_D`/`XCMODE_D` implement adaptive bias and
  mode switching. `MODEG` is a high-impedance, slow node; keep it short and
  guarded. `RUN_BIAS`/`NB` are bias nodes, not power rails.
- `XMPEN` is a large 50/0.5 m=4 switch; place it at the block edge. `ENB`
  switches; keep it away from `VREF`/`VFB`.
- Bulk: PMOS nwell to VIN, NMOS pwell to VSS. `XMNREF`/`XMNFB` sources are
  `TAIL`; body still VSS.

## 8. `ldo_top.mag`

Source: `ldo_top` subckt. Pins: `VIN`, `VSS`, `VREF`, `IBIAS`, `EN`, `STBY`,
`LDENB`, `VOUT`, `PGOOD`. This cell instantiates the seven child blocks and the
top-level passives. It is the floorplan/routing cell, not a leaf.

### Child blocks

| Instance | Cell | Pin → net |
|---|---|---|
| `XSS` | `ldo_softstart` | VSS→VSS, ENB→ENB, VREF→VREF, VREF_SS→VREF_SS |
| `XEA` | `ldo_error_amp` | VIN→VIN, VSS→VSS, PB→PB, ENB→ENB, STBY→STBY, VREF→VREF_SS, VFB→VFB, GATE→GATE |
| `XPWR` | `ldo_power_stage` | VIN→VIN, VSS→VSS, EN→EN, ENB→ENB, GATE→GATE, VOUT→VOUT, PB→PB, STBY→STBY, PGOOD→PGOOD |
| `XBIAS` | `ldo_bias` | VIN→VIN, VSS→VSS, IBIAS→IBIAS, EN→EN, STBY→STBY, GATE→GATE, ENB→ENB, PB→PB |
| `XPG` | `ldo_pgood` | VIN→VIN, VSS→VSS, PB→PB, EN→EN, ENB→ENB, VREF→VREF, VFB→VFB, PGOOD→PGOOD |
| `XCS` | `ldo_startup` | VIN→VIN, VSS→VSS, COMP2→COMP2, GATE→GATE, VOUT→VOUT, ENB→ENB |
| `XLOAD` | `ldo_load` | VIN→VIN, VSS→VSS, IBIAS→IBIAS, LDENB→LDENB, PGOOD→PGOOD, STBY→STBY, VOUT→VOUT |

Note: `XEA.VREF` is tied to `VREF_SS`, not the external `VREF`. This is the
soft-start ramp; preserve it.

### Top-level devices

| Device | Type / size | Terminals → nets |
|---|---|---|
| `XRTOP` | `ppolyf_u_1k` W=1.0 µm L=595.923 µm | `+`=VFB, `-`=VOUT, `B`=VSS |
| `XRBOT` | `ppolyf_u_1k` W=1.0 µm L=1191.602 µm | `+`=VSS, `-`=VFB, `B`=VSS |
| `XRBLEED` | `pplus_u` W=0.5 µm L=863.55 µm (folded) | `+`=VSS, `-`=VOUT, `B`=VIN |
| `XCFF` | MIM 22.199 × 22.199 µm (≈1 pF) | `1`=VOUT, `2`=VFB |
| `XRZERO` | `ppolyf_u` W=20 µm L=22.514 µm (≈394 Ω) | `+`=COMP, `-`=GATE, `B`=VSS |
| `XRZB` | `nplus_u` W=0.5 µm L=179.5 µm (straight) | `+`=COMP2, `-`=COMP, `B`=VSS |
| `XMSWZ` | `pfet_03v3` W=50 µm L=0.5 µm, m=16 | `D`=COMP2, `G`=STBY, `S`=COMP, `B`=COMP |
| `XMPPRE` | `pfet_03v3` W=50 µm L=0.5 µm, m=30 | `D`=PRE, `G`=PREG, `S`=VOUT, `B`=VOUT |
| `XRPRE` | `ppolyf_u` W=100 µm L=34.114 µm (≈119 Ω) | `+`=VSS, `-`=PRE, `B`=VSS |
| `XMPDIO` | `pfet_03v3` W=10 µm L=1 µm | `D`=PREG, `G`=PREG, `S`=STBY, `B`=VIN |
| `XRPRE_D` | `ppolyf_u_1k` W=1.0 µm L=496.878 µm | `+`=VSS, `-`=PREG, `B`=VSS |
| `XCPRE_D` | MIM 54.72 × 54.72 µm (≈6 pF) | `1`=PREG, `2`=VSS |

Layout notes:

- Floorplan from the pads inward: power stage and load at the VIN/VOUT power
  side; error amp and compensation next to the pass gate; bias, pgood and
  softstart in the quiet region; startup near `COMP2`/`GATE`; preload near
  `VOUT`. Keep the 1 µA `IBIAS` and `VREF` routes away from the 100 mA
  rails.
- Build the global VIN/VSS/VOUT trees first, then the quiet analog VSS tree.
  Use a star point near the pad; do not let the load return current flow
  through the error-amp/feedback ground.
- `XRTOP`/`XRBOT` set the 1.8 V feedback ratio. Place them next to the error
  amp, tap `VOUT` at the Kelvin sense point, and keep `VFB` short and
  shielded. Use identical HRES unit segments and orientation for both; the
  ratio depends on matching, not only nominal length.
- `RBLEED` occupies **16.10 × 100.75 µm** including the n-well; rotate it if
  the available space is horizontal. In the cell's native orientation, wire
  the upper-left `P` pad to **VSS**, the lower-right `N` pad to **VOUT**, and
  the contacted n-well ring `B` to **VIN**. The eight internal metal1 turns
  are already connected. This cell is 50 nm-safe, but the hierarchy must
  still be saved at 5 nm via `layout/.magicrc` (or the fallback scripts).
- `RZB` occupies **3.60 × 184.60 µm** including its p-well guard; it is
  straight, not folded, because it fits the slot. Wire `P` to COMP2, `N` to
  COMP and the p+ ring `B` to VSS. The custom cell keeps the schematic
  W=0.5 µm (the PDK gencell clamps to 1.0 µm).
- `RZB` is nplus with body VSS. `RZERO` is standard poly. The `COMP`/
  `COMP2` nodes are high-impedance; keep the zero network next to the error
  amp, not across the chip.
- `MSWZ` switches the standby zero. Its source/bulk are `COMP`, drain
  `COMP2`, gate `STBY`. Keep the switch close to `RZB`/`RZERO`; the gate is
  a quiet control.
- Preload `MPPRE`/`RPRE`/`MPDIO`/`RPRE_D`/`CPRE_D`: the preload is the RUN
  minimum load (~14 mA). Keep `PREG` short and guarded; `MPDIO` is a small
  diode-connected PMOS, and `CPRE_D` is the slow gate cap. Do not route
  `PREG` near `VFB` or `IBIAS`.
- MIM caps: `CFF` between VOUT and VFB; `CPRE_D` between PREG and VSS. Put
  the bottom plate on the lower-impedance/quieter node (VOUT, VSS) and the
  top plate on the high-impedance node (VFB, PREG) if the stack permits.
- Global guard rings: pwell/psubdiff to VSS around NMOS and HRES; nwell/
  nsubdiff to VIN around PMOS. Tie each block's ring at the block boundary;
  do not leave a floating ring under the MIM.
- Add ports for all nine pins on `ldo_top`; keep the names exactly `VIN`,
  `VSS`, `VREF`, `IBIAS`, `EN`, `STBY`, `LDENB`, `VOUT`, `PGOOD`.

## 9. `slot17_wrapper.mag`

Harness frame. No devices. Do not edit it; it is the organizer-provided
wrapper and carries the pad/frame geometry. Place `ldo_top` inside it and
connect the nine pins to the wrapper ports. Check the wrapper's DRC baseline
separately from the LDO; the slot adds no new violations.

## 10. `slot17.mag`

Top cell. No devices; it uses `slot17_wrapper` and `ldo_top`. The current
manual inventory placement is only a placeholder and is **not slot-fit**
(`ldo_top` is placed at x=1300 µm, outside the 1274 µm slot). Do not use that
placement for signoff; build the top after your block floorplan.

Keep the nine top-level port labels: `VOUT`, `VIN`, `VSS`, `PGOOD`, `EN`,
`STBY`, `LDENB`, `VREF`, `IBIAS`. Run the full-chip DRC, LVS, antenna and
PEX here. Do not edit the wrapper to fix an LDO DRC; fix the LDO cell.

## Appendix A — generated leaf cells

These are **not** hand-wired. They are generated from the netlist by
`scripts/gen_layout.py`; edit them only when changing a device geometry.
The terminal ports are already present.

### Single MOSFETs

| Cell | Device | Terminals |
|---|---|---|
| `dev_nfet_03v3_w1_l0p5_m1` | NMOS 1/0.5 | D, G, S, B |
| `dev_nfet_03v3_w2_l0p5_m1` | NMOS 2/0.5 | D, G, S, B |
| `dev_nfet_03v3_w2_l2_m1` | NMOS 2/2 | D, G, S, B |
| `dev_nfet_03v3_w4_l0p5_m1` | NMOS 4/0.5 | D, G, S, B |
| `dev_nfet_03v3_w8_l1_m1` | NMOS 8/1 | D, G, S, B |
| `dev_nfet_03v3_w10_l0p5_m1` | NMOS 10/0.5 | D, G, S, B |
| `dev_nfet_03v3_w16_l2_m1` | NMOS 16/2 | D, G, S, B |
| `dev_nfet_03v3_w20_l0p5_m1` | NMOS 20/0.5 | D, G, S, B |
| `dev_nfet_03v3_w40_l0p5_m1` | NMOS 40/0.5 | D, G, S, B |
| `dev_nfet_03v3_w50_l1_m1` | NMOS 50/1 | D, G, S, B |
| `dev_pfet_03v3_w0p22_l0p28_m1` | PMOS 0.22/0.28 | D, G, S, B |
| `dev_pfet_03v3_w2_l0p5_m1` | PMOS 2/0.5 | D, G, S, B |
| `dev_pfet_03v3_w2_l2_m1` | PMOS 2/2 | D, G, S, B |
| `dev_pfet_03v3_w4_l0p5_m1` | PMOS 4/0.5 | D, G, S, B |
| `dev_pfet_03v3_w4_l2_m1` | PMOS 4/2 | D, G, S, B |
| `dev_pfet_03v3_w8_l0p5_m1` | PMOS 8/0.5 | D, G, S, B |
| `dev_pfet_03v3_w10_l1_m1` | PMOS 10/1 | D, G, S, B |
| `dev_pfet_03v3_w20_l0p5_m1` | PMOS 20/0.5 | D, G, S, B |
| `dev_pfet_03v3_w40_l0p5_m1` | PMOS 40/0.5 | D, G, S, B |

### MOSFET arrays

| Cell | Device | Terminals |
|---|---|---|
| `arr_nfet_03v3_w32_l2_m2` | NMOS 32/2, 2 fingers | D, G, S, B |
| `arr_nfet_03v3_w40_l1_m2` | NMOS 40/1, 2 fingers | D, G, S, B |
| `arr_nfet_03v3_w50_l0p5_m8` | NMOS 50/0.5, 8 fingers | D, G, S, B |
| `arr_nfet_03v3_w50_l1_m210` | NMOS 50/1, 210 fingers | D, G, S, B |
| `arr_pfet_03v3_w40_l1_m2` | PMOS 40/1, 2 fingers | D, G, S, B |
| `arr_pfet_03v3_w50_l0p28_m10` | PMOS 50/0.28, 10 fingers | D, G, S, B |
| `arr_pfet_03v3_w50_l0p28_m4` | PMOS 50/0.28, 4 fingers | D, G, S, B |
| `arr_pfet_03v3_w50_l0p28_m400` | PMOS 50/0.28, 400 fingers | D, G, S, B |
| `arr_pfet_03v3_w50_l0p5_m16` | PMOS 50/0.5, 16 fingers | D, G, S, B |
| `arr_pfet_03v3_w50_l0p5_m30` | PMOS 50/0.5, 30 fingers | D, G, S, B |
| `arr_pfet_03v3_w50_l0p5_m4` | PMOS 50/0.5, 4 fingers | D, G, S, B |
| `arr_pfet_03v3_w50_l2_m2` | PMOS 50/2, 2 fingers | D, G, S, B |

Array terminal geometry: gate = left-end m2 pad on the gate rail; source and
drain = the two m3 buses below the array (source bus is the even-column bus,
drain the odd-column bus); bulk = the U-shaped guard ring. The generated
cells now have `G`, `S`, `D` and `B` ports on those shapes. Verify the
source/drain polarity against the block table before wiring; the port names
are a convention, not a guarantee that the schematic's D/S order matches.

### Capacitors

The port names are `<CELL>_TOP` and `<CELL>_BOT` (for example
`CAP_W22P199_L22P199_M1_TOP`), not generic `TOP`/`BOT`.

| Cell | Value | Terminals |
|---|---|---|
| `cap_w22p199_l22p199_m1` | ≈1 pF | TOP, BOT |
| `cap_w49p932_l49p932_m1` | ≈5 pF | TOP, BOT |
| `cap_w54p72_l54p72_m1` | ≈6 pF | TOP, BOT |
| `cap_w70p713_l70p713_m1` | ≈10 pF | TOP, BOT |
| `cap_w70p713_l70p713_m2` | ≈20 pF | TOP, BOT |
| `cap_w88p096_l88p096_m1` | ≈15.5 pF | TOP, BOT |
| `cap_w92p498_l92p498_m1` | ≈17.1 pF | TOP, BOT |
| `cap_w97p817_l97p817_m21` | ≈402 pF | TOP, BOT |

Cap banks use the PDK two-terminal strap: a wide m5 strap down each tile
column centre directly over `mimcapcontact` for the top plate, and a wide
m5 strap over the right-side via4 pad for the bottom plate. The two straps
are laterally offset, and the top/bottom straps join separate m5 buses. The
generator flattens the unit tiles into the cap banks and **removes the
temporary `mim_tile_*` files**; the cap banks are the leaves. The 402 pF
bank is `cap_w97p817_l97p817_m21`.

### Resistors

PRES (`ppolyf_u`) cells have `P`/`N` ports only; their pwell is the process
substrate and is tied to VSS globally. The generator adds a 0.30 µm metal1
pad over each poly contact so both ports extract. HRES and diffusion
resistors have an explicit `B` port on their guard ring.

| Cell | Device | Value | Terminals |
|---|---|---|---|
| `res_nplus_u_w0p5_l179p5` | nplus (straight) | W=0.5, L=179.5 µm | P, N, B |
| `res_pplus_u_w0p5_l863p541` | folded `pplus_u` | ≈360 kΩ nominal (PDK model) | P, N, B |
| `res_ppolyf_u_1k_w1_l124p594` | HRES 1k | ≈124.6 kΩ | +, -, B |
| `res_ppolyf_u_1k_w1_l198p805` | HRES 1k | ≈198.8 kΩ | +, -, B |
| `res_ppolyf_u_1k_w1_l496p878` | HRES 1k | ≈496.9 kΩ | +, -, B |
| `res_ppolyf_u_1k_w1_l595p923` | HRES 1k | ≈595.9 kΩ | +, -, B |
| `res_ppolyf_u_1k_w1_l1191p6` | HRES 1k | ≈1.192 MΩ | +, -, B |
| `res_ppolyf_u_1k_w1_l1787p28` | HRES 1k | ≈1.787 MΩ | +, -, B |
| `res_ppolyf_u_1k_w1_l3038p21` | HRES 1k | ≈3.038 MΩ | +, -, B |
| `res_ppolyf_u_w1_l222p66` | PRES (3-finger snake) | ≈78 kΩ, 3.80 × 76.54 µm | P, N |
| `res_ppolyf_u_w5_l14p114` | PRES | ≈1 kΩ | P, N |
| `res_ppolyf_u_w5_l28p571` | PRES | ≈2 kΩ | P, N |
| `res_ppolyf_u_w10_l7p5` | PRES | load reference, W=10 µm L=7.5 µm | P, N |
| `res_ppolyf_u_w10_l14p114` | PRES | ≈494 Ω | P, N |
| `res_ppolyf_u_w20_l22p514` | PRES | ≈394 Ω | P, N |
| `res_ppolyf_u_w100_l34p114` | PRES | ≈119 Ω | P, N |

All HRES cells are W=1.0 µm, use `hires`/`nhighres` and pwell guard rings.
Their body/ring must be tied to VSS. Diffusion resistor bodies are the
nwell (pplus) or pwell (nplus) under the body; `RBLEED` is the exception:
its nwell body goes to **VIN**, not VSS.

`RBLEED` and `RZB` are also 50 nm-safe, but the rest of the hierarchy uses
0.28 µm gates and 0.23 µm contacts, which exist only on the 5 nm grid.
Start Magic from `layout/` (or use the fallback save scripts) so the
`layout/.magicrc` startup keeps the 5 nm grid.

## Appendix B — signoff checklist per block

For each block cell, in this order:

1. Place the child cells; keep the block pins on the outside edge.
2. Confirm every child terminal has its port (`D/G/S/B`, `P/N/B`, `_TOP/_BOT`).
3. Route local nets on m1, m2 vertical, m3 horizontal. No m4/m5.
4. Tie every well/guard ring: NMOS pwell→VSS, PMOS nwell→VIN. HRES pwell→VSS.
5. Save with `layout/.magicrc` active (start Magic from `layout/`), or the
   fallback `source scripts/save_all.tcl` / `scripts/save_layout.sh`; never
   a default 50 nm save-all.
5. Run Magic DRC; fix all markers except documented exceptions.
6. Extract and LVS against the subckt; include the block's port labels.
7. Run antenna check; add a diode/bridge on long gate nets.
8. Run PEX if the block has critical matching or high-impedance nodes.
9. Record the block bbox and pin coordinates for `ldo_top`.

At `ldo_top` and `slot17`, repeat the same checks plus full-chip DRC/LVS,
antenna and PEX. Do not sign off the slot until the wrapper baseline is
separated from the LDO delta.
