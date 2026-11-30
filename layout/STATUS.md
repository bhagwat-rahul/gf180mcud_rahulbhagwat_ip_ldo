# LDO layout status

> Historical sign-off log. Current hierarchy and cleanup status:
> [`HIERARCHY.md`](HIERARCHY.md). Some paths mentioned below refer to files
> that have since been removed from git and the working tree.

## Blocks fully clean (DRC 0 / LVS / antenna / PEX / GDS), committed
| block | commit | area driver |
|---|---|---|
| ldo_softstart | 2060d57 | 40-unit MIM array + RSS + reset nfet |
| ldo_bias | 16e6e2d | 8 small transistors |
| ldo_pgood | e7423ea | 12 transistors + 3 long poly resistors |
| ldo_power_stage | (this commit) | 400-finger pass array + 3 devices |

## Device library (committed dcbcf7a)
- `transistor_cell()`: re-ported single MOSFETs, KLayout-clean and
  extraction-exact for every size used so far
  (n 1/0.5, 2/0.5, 2/2, 4/0.5, 8/1, 50/1, 50/0.5, 20/0.5;
   p 0.22/0.28, 2/0.5, 2/2, 4/0.5, 4/2, 8/0.5, 40/0.5, 50/0.28).
- `array_fet()`: compact interdigitated array (n fingers, shared diff,
  metal1 straps, gate rail, metal3 S/D buses, guard ring tied to source).
  Verified n=2 and n=1/8/210/400 at W=50; extraction yields n devices
  which netgen merges in parallel (m=NNN in the reference matches).
- `cap_array(nx, ny, count=...)`: 205 units in 15 columns, DRC-clean,
  extracts 205 parallel caps.
- Resistor cells: all 12 ppolyf_u_3k values + 20 um-wide ppolyf_u.

## In progress
(none) -- `ldo_power_stage` completed: end-tapped metal3 buses (no long
run along the S/D bus row), single separated metal2 drops, VSS label on
the guard-ring tie.  DRC 0 / LVS PASS / antenna 0 / PEX PASS / GDS PASS.

## ldo_load -- CLEAN (5th block)
`layout/ldo_load.mag` + `scripts/build_load.py`:
- 13 small devices in one row (metal3 tracks), XMIR 210-finger array,
  XMNSW 8-finger array, XMREF 1-finger array, XRSET, 205-unit cap.
- DRC 0, LVS PASS (438 statements), antenna 0, PEX PASS, GDS PASS.
- Fixes this round: array guard rings are substrate taps (VSS) and must
  NOT be tied to a non-VSS source; XMREF's diode drain bus had to be
  tied to IREF; XMPINV/XMNINV had D and G swapped relative to the
  reference (D=LDB, G=LOAD_DIS).
- Option A: the LVS reference normalises the bulk of XMN1, XMN2 and
  XMNSW to VSS (process-legal p-substrate connection).  The schematic
  still shows bulk=source for those three; **PVT re-certification with
  bulk=VSS is still outstanding**.

## ldo_error_amp -- CLEAN (6th block)
`layout/ldo_error_amp.mag` + `scripts/build_amp.py`: 14 arrays (with the
schematic m multipliers folded in as extra fingers), 4 resistors, two
MIM arrays.  DRC 0, LVS PASS (57 statements), antenna 0, PEX PASS,
GDS PASS.  All device bulks are VIN/VSS (process-legal; no isolation
needed in this block).

## Slot-fit analysis (MEASURED)
ldo_startup **placement** (all cells, not yet wired): real bbox
**1267.40 x 404.20 um = 512.3k um2**, KLayout DRC 0.  It fits inside
1274.27 x 412.71 by itself, using 97% of the slot.

The six other committed blocks measure 396.1k um2 (sum of their real
bounding boxes).  Startup alone + the others = 908k um2 = 1.73x the
525.9k slot, so the full chip cannot be assembled into this slot even
though each block individually fits.

This is now a measurement, not an estimate.  The startup block alone
consumes 97% of the slot because the four MIM arrays (80x50x50, 205,
62 and 40 units) have 380k um2 of bounding box.  The MIM plate area
alone is 342k um2 = 65% of the slot.

## ldo_startup device cells (ready, block not built)
cap_80 (80 x 50x50 MIM, 16x5), cap_205/62/40/10/4 (20x12.2 arrays),
amp_p50_l028_n10/n4 (pass switches), amp_n10_l05, ppolyf_u_rbld
(10/57.143).  All KLayout-clean; cap_80 extracts 80 caps.

## ldo_startup -- CLEAN (7th block)
`layout/ldo_startup.mag` + `scripts/build_startup.py`: cap_80 (80x50x50),
cap_205/62/40, five resistors, three switches.  DRC 0, LVS PASS (407
statements), antenna 0, PEX PASS, GDS PASS.  Final fixes: SWGC branch
moved off the VSS via at (870,312); RBLEDPD2's BLED pad connected via
a route around the BLD bus; VIN label moved onto the wire; body rings
tied to their sources on metal1.

Measured block bbox 1267.4 x 404.2 um (97% of the slot).

## ldo_top -- measured assembly (does not fit)
`layout/ldo_top.mag` (7 blocks, shelf-packed at 1274 um width, no
inter-block routing yet).  Measured GDS bbox **1267.80 x 954.41 um =
1.21M um^2**, i.e. **2.30x the 525.9k um^2 slot**.  Per-block measured
bboxes are in the placement print (startup 1267x449, load 462x353,
softstart 438x211, error_amp 327x188, power 424x107, pgood 1006x32,
bias 65x15).  The chip cannot fit the assigned slot at the certified
capacitance values; a design decision is required (reduce capacitance
and re-certify, enlarge the slot to ~1.2M um^2, or use a denser MIM).

## Remaining
- Area decision (blocking tapeout): reduce caps / bigger slot / denser MIM.
- Inter-block routing inside ldo_top and the full-chip checker gate.
- bulk=VSS PVT re-certification.

## Corrected area analysis (caps over circuitry)
The MIM stack is metal4/metal5; every FET/resistor block uses metal1-3
only, so the MIM arrays can be placed **over** the active circuitry.
The 2.30x figure above came from disjoint placement and is NOT the
feasibility bound.

Correct bound = MIM footprint only:
  80x50x50 (CC)      876 x 280 = 245k
  205 x 20x12.2 x2   375 x 226 = 85k each
  62                 391 x  86 = 34k
  40 x2              203 x  86 = 17k each
  20                 250 x  31 = 8k
  10                 125 x  31 = 4k
  total MIM bbox              = 494k um2 (94% of the 525.9k slot)
The FET/resistor content (~230k um2 of metal1-3) can be placed under
that footprint, so the chip is close to fit but has almost no margin.

The real obstacle is cap *shape*: the two 205-unit arrays are
375x226, which forces any simple shelf pack to >412 um tall.  Re-tiling
the large arrays into shorter sub-arrays (e.g. five 41-unit strips =
205 units, same capacitance, same model) is a layout-only change, no
re-certification.  Next: generate strip sub-arrays, co-locate the MIM
over the FET blocks (blocks rebuilt with their caps lifted), and
measure.  Only if that still misses do we reduce capacitance.

## Cap re-tiling experiments (this round)
- Strip sub-arrays generated, DRC clean: cap_205s (41 units) 347x55,
  cap_62s (31) 347x55, cap_20s (20) 247x39.5.  But 205 units as five
  strips costs 95k bbox vs 85k for the 15x14 array, so strips make the
  total cap bbox ~529k > 526k slot.  Rejected.
- Tighter pitch: cap_205t (23 x 14.5) gives 571 MIMTM.1 violations;
  cap_80t (52) gives MIMTM.1/MIMTM.11 violations.  MIMTM.1 sets the
  minimum pitch at ~25 x 15.5, so the existing arrays are already at
  the density limit.
Net: the cap set is 494k um2 (94% of the slot) and cannot be shrunk
significantly by re-tiling.  The remaining lever is a global cap-only
floorplan (caps tile the slot, FETs underneath): cap_80 877x280 plus
two 375x226 arrays plus the small ones need a ~95% packing.  The
startup block height (449 um) must also be reduced to <=412 by moving
RBLEDPD1/the resistor row into the top band.

## MIM retile at the PDK density limit (measured, DRC 0)
Two PDK rules set the achievable MIM density:
- **MIMTM.8b**: max single MIM area **10,000 um2** ("use multiple MIM
  caps in parallel if bigger capacitors are required").
- **MIMTM.1**: min bottom-plate (m4) to bottom-plate spacing **1.2 um**.

The PDK model is area **plus perimeter**:
`C = 1.99e-3*W*L + 2.383e-4*2*(W+L)` pF (um).
So a 50x50 unit is 5.023 pF (not 5.0), and 20x12.2 is 0.5009 pF.

`scripts/build_mim_tiles.py` retiles every schematic cap into the largest
legal tile and solves the tile side so the **total capacitance is
reproduced exactly**.  43 tiles replace 676 unit cells:

| cap | original | m | tile um | C pF |
|---|---|---|---|---|
| CC | 80 x 50x50 | 21 | 97.817 | 401.812 |
| CSWGCC, CIREF | 205 x 20x12.2 each | 6 | 92.498 | 102.686 |
| CSWGC | 62 x 20x12.2 | 2 | 88.096 | 31.056 |
| CGF, CSS | 40 x 20x12.2 each | 2 | 70.713 | 20.036 |
| CM | 20 x 20x12.2 | 1 | 70.713 | 10.018 |
| CPRE_D | 12 x 20x12.2 | 1 | 54.720 | 6.011 |
| CMODE_D | 10 x 20x12.2 | 1 | 49.932 | 5.009 |
| CFF | 2 x 20x12.2 | 1 | 22.199 | 1.002 |
| **total** | | **43** | | **700.353** |

Tile cells are PDK gencells (`mim_tile_<side>.mag`); each extracts
c_width=c_length=side.  `cap_bank_<name>` joins its tiles with m5
top/bottom buses and exposes <NAME>_TOP / <NAME>_BOT.

`ldo_caps.mag` is the skyline-packed cap-only floorplan:
**1270.30 x 381.60 um = 484.7k um2 (92.2% of the slot)**, bank area
391.7k (80.8% pack; the two 205-unit banks are 2 columns wide and
CSWGC is 1 column, which brings the height down from 403 to 382).  KLayout DRC **0 markers**; magic extraction gives
**43 caps on 10 independent net pairs**.  Render: `checks/ldo_caps.png`.
The FET/resistor content is metal1-3 and goes **under** this m4/m5
overlay (MIMTM.10 only forbids via3 under the bottom plate, so top-level
cap drops must land on the bus bands, outside the m4).

Next: split each cap-bearing block into active-only + cap, update the
schematic cap W/L/m to the tile values in the same commit, and place the
active cells under `ldo_caps`.

## ldo_softstart re-laid out with a dense cap bank (gate PASS)
CSS changed from 40 x 20x12.2 (m=40, 203x86 array) to **2 x 70.713 um
tiles (m=2)** -- identical 20.036 pF (area+perimeter model).  The
`cap_bank_CSS` is m4/m5 and is placed **over** the RSS poly resistor and
the m1-m3 routing; its two ports leave the left edge and drop to m2
outside the m4 (MIMTM.10).  The schematic CSS line was updated in the
same commit.

Gate: drc-klayout PASS (0), lvs-netgen PASS (7 statements),
antenna PASS (0), pex PASS, gds PASS, exit 0.

## ldo_startup / ldo_load / ldo_error_amp
Same retile pending: their schematic cap lines and cell placements must
change together (CC 21 x 97.817, CSWGCC 6 x 92.498, CSWGC 2 x 88.096,
CGF 2 x 70.713; CIREF 6 x 92.498; CM 1 x 70.713, CMODE_D 1 x 49.932).

## Measured state after the retile round
| block | bbox um | area | note |
|---|---|---|---|
| ldo_startup | 1267.4 x 449.5 | 569.7k | old 50x50 / 20x12.2 arrays |
| ldo_load | 462.5 x 353.3 | 163.4k | old 205-unit array |
| ldo_softstart | **392.6 x 99.6** | **39.1k** | dense bank, gate PASS |
| ldo_error_amp | 327.4 x 188.2 | 61.6k | old arrays |
| ldo_power_stage | 423.9 x 107.4 | 45.5k | no caps |
| ldo_pgood | 1006.1 x 31.6 | 31.8k | no caps |
| ldo_bias | 65.2 x 14.8 | 1.0k | no caps |
| **sum** | | **912.1k** | vs 525.9k slot |

Self-contained blocks cannot fit even after retiling (startup's own cap
banks are ~313k, so a packed startup block is ~398k and the other six
would add ~254k).  The only fitting architecture is the one measured
above: **one cap overlay (484.7k) with every block's metal1-3 active
content placed underneath it**.  The active ink is 167k, so it fits in
the 484.7k overlay footprint; MIMTM.10 only requires that no via3 sits
under a bottom plate.

Next steps:
1. Emit an active-only cell for each cap block (`*_active`: no m4/m5,
   cap nets end at labelled m3 ports).  `ldo_softstart` is the template:
   its active is the current cell minus `cap_bank_CSS` and the m5 stubs.
2. Place the seven active cells under `ldo_caps` in `ldo_top` and route
   the cap ports down to them on m3 (drops on the bank bus bands).
3. Run the top-level gate; then the bulk=VSS PVT matrix on the PEX
   netlist.

## ldo_startup_active -- compact active cell (DRC 0, 20 devices)
`scripts/build_startup_active.py` -> `layout/ldo_startup_active.mag`.
The four MIM arrays are gone; the cell keeps the 3 switch arrays
(MPCC 10 fingers, MPCG 4, MNBLD), the 5 poly resistors and their
routing, and exposes the cap nets as labelled m3 ports:

| port | connects to |
|---|---|
| CCF | CC bottom (MPCC drain) |
| CGFF | CGF bottom (MPCG drain) |
| SWGC | CSWGC top (MPCG/MNBLD gates, R1, R3, R4) |
| SWGCC | CSWGCC top (MPCC gate, R2, R4) |
| VSS / VOUT / ENB | rails |

Measured **344.5 x 91.3 um = 31.5k um2** vs 569.7k for the full block.
KLayout DRC **0**.  Extraction: 14 pfet_03v3 + 1 nfet_03v3 + 5 ppolyf_u
= **20 devices**, identical classes and resistor lengths
(0.25731m x3, 64.24u, 57.14u) to the clean full block; the five
resistor endpoint pairs map exactly to VSS-SWGC, SWGCC-ENB, SWGC-ENB,
SWGCC-SWGC, VOUT-BLD.  The nfet p-substrate ring is tied to VSS so the
bulk extracts as VSS (matching the reference).

## Projected chip after the actives are split
| block active | area |
|---|---|
| ldo_startup_active | 31.5k |
| ldo_load (still full) | 163.4k |
| ldo_softstart (full, cap inside) | 39.1k |
| ldo_error_amp (still full) | 61.6k |
| ldo_power_stage | 45.5k |
| ldo_pgood | 31.8k |
| ldo_bias | 1.0k |
| **sum** | **373.9k** |

All of it fits under the 484.7k cap overlay (1270 x 382), which is the
top-level target.  Remaining: emit `ldo_load_active` and
`ldo_error_amp_active` (and `ldo_softstart_active`), update their
schematic cap W/L/m, then assemble `ldo_top` = ldo_caps + actives and
run the top-level gate.

## All seven active cells + assembled ldo_top (DRC 0, fits)
`LDO_ACTIVE=1 python3 scripts/build_{softstart,amp,load}.py` emits the
active-only cells (cap arrays skipped, cap stubs cut and labelled):

| cell | bbox um | area | devices |
|---|---|---|---|
| ldo_softstart_active | 392.4 x 38.4 | 15.1k | 1 nfet, 1 ppolyf, 0 caps |
| ldo_error_amp_active | 340.4 x 108.4 | 36.9k | arrays, 4 ppolyf, 0 caps |
| ldo_load_active | 446.8 x 135.0 | 60.3k | arrays, 1 ppolyf, 0 caps |
| ldo_startup_active | 344.5 x 91.3 | 31.5k | 14 pfet, 1 nfet, 5 ppolyf |
| ldo_power_stage | 423.9 x 107.4 | 45.5k | -- |
| ldo_pgood | 1006.1 x 31.6 | 31.8k | -- |
| ldo_bias | 65.2 x 14.8 | 1.0k | -- |
| **sum** | | **222.1k** | |

All four active cells are KLayout DRC 0.

`scripts/build_top.py` places `ldo_caps` (m4/m5) and shelf-packs the
seven metal1-3 actives underneath it (actives extend to 1216.4 x 266.3).
Measured exported GDS: **1246.85 x 382.20 um = 476.6k um2 = 90.6% of the
525.9k slot**, and the full KLayout deck reports **0 markers**.

Still open: inter-block routing (cap bank pins -> active pins and the
top-level ports), which is what LVS/antenna/PEX need; and the block
schematic cap W/L/m updates that go with it.

## ldo_top pin map and the routing constraint (measured)
Full hierarchical pin extraction of `ldo_top` gives 74 pins.  The ten
cap banks' pins are (um):

| bank | TOP | BOT |
|---|---|---|
| CC | (42.3,310.8) | (42.3,0.7) |
| CSWGCC | (752.2,294.8) | (752.2,0.7) |
| CIREF | (945.5,294.8) | (945.5,0.7) |
| CSWGC | (1136.6,189.6) | (1136.6,0.7) |
| CGF | (1127.9,274.1) | (1127.9,194.6) |
| CSS | (1127.9,358.6) | (1127.9,279.1) |
| CM | (741.3,379.3) | (741.3,299.8) |
| CPRE_D | (808.4,363.3) | (808.4,299.8) |
| CMODE_D | (865.1,358.5) | (865.1,299.8) |
| CFF | (905.6,330.8) | (905.6,299.8) |

Key active pins: CCF (267.3,236.1), CGFF (267.3,240.1), SWGC
(251.3,248.1), SWGCC (255.3,244.1), IREF (94.3,134.4), VREF_SS
(356.2/521.2,204.2), MC (886.2,-0.2), MODEG (896.2,-0.2), GATE
(876.2,-0.2 / 1030.5,17.7), VOUT (215.3,220.1 / 445.0,0.25 / 863.2,29.2),
VIN (0.9,25.8 / 744.8,177.1 / 836.2,31.3 / 916.8,4.2), VSS
(0.9,24.3 / 98.9,142.2 / 285.3,232.1 / 601.2,181.2 / 794.8,175.3 /
841.9,10.7 / 916.8,2.2).

Constraint found: the four BOT pins at y=0.70 sit **inside the active
row** (load x 0..447, power 450..874, error_amp 876..1216, all y>=0), and
MIMTM.10 makes the bank bus bands the *only* legal m4->m3 drop points.
The TOP pins (y 190..379) are in the free band above the actives and are
usable.  So a correct top-level route needs a routing-aware refioorplan:
orient each bank so its active-facing net is on TOP, reserve a bottom
channel for the four BOT pins (or move the active row up), and add a
VIN/VSS/VOUT/GATE/COMP2 ring.  This is the remaining work; the current
placed assembly is DRC-clean but deliberately unrouted.

## Cap banks: both terminals moved to the top edge
`cap_bank` now brings the bottom plate out through the rightmost via4
trunk to a **top-right pad**, so every bank exposes <NAME>_TOP and
<NAME>_BOT on its top edge (all 20 pins now at y=189..385, in the free
band above the active row).  This removes the blocker where four BOT
pins sat at y=0.70 inside the actives and the only legal m4->m3 drop
points were inaccessible.

Re-verified: ldo_caps DRC **0**, extraction **43 caps / 10 net pairs**.
Rebuilt ldo_top: **1252.71 x 387.20 um = 485.1k um2 (92.2% of slot)**,
full KLayout deck **0 markers**.

The routing itself is a two-layer channel problem now: m3 horizontals in
the y=270..372 band (free above the actives) with m2 verticals down to
each pin, and m5->m4->m3 drops only at the bank top bands.  Active cap
pins must first be extended to their cells' top edges (startup pins are
18-30 um below; error_amp pins are still on its bottom edge).

## ldo_top: eight cap nets routed (DRC 0, connectivity checked)
Drawn in `build_top.py`:
- m3 horizontal tracks at y=330..350 in the free band above the actives,
  m2 risers at each end, via2 at every layer change;
- cap ports drop m5->m4->m3 only inside the bank top bands (MIMTM.10);
- the two error-amp pins (MC, MODEG) exit on the chip-bottom side, so
  they run **on m2** down the right edge (x=1240/1232) and along the
  channel under the raised error-amp cell (y=4/8) to risers at x=886/896.

The first version shorted CGFF to MC because the m3 vertical at x=1240
crossed the m3 horizontal at y=334; moving those two nets to m2 fixed it.

Verified: KLayout full deck **0 markers**.  Extraction shows the
`ldo_caps` pins landing on the right nets:

```
Xldo_caps_0 ldo_load_active_1/IREF MODEG SWGC CGFF MC
+ ldo_softstart_active_6/VREF_SS CCF SWGCC ldo_caps
Xldo_startup_active_5 ... VSUBS CCF CGFF SWGCC SWGC ldo_startup_active
```
i.e. CIREF_TOP->load IREF, CMODE_D_TOP->MODEG, CSWGC_TOP->SWGC,
CGF_BOT->CGFF, CM_TOP->MC, CSS_TOP->softstart VREF_SS, CC_BOT->CCF,
CSWGCC_TOP->SWGCC.

Still to connect: the caps' other terminals (COMP2, GATE, VIN, VSS,
VOUT, VFB, PREG), the global straps (VIN/VSS/VOUT/GATE/COMP2/ENB/PGOOD),
the three schematic cap W/L/m updates, then top-level LVS/antenna/PEX.

## Attempted: remaining 12 cap terminals onto rails (reverted, 5 misroutes)
Tried rails GATE=304, VOUT=308, VFB=312, VIN=320, VSS=324 with m2
risers, plus COMP2/PREG top pins, and a +12 um shift of the whole
active row to free a bottom channel.  KLayout was 0 markers, but the
extraction showed five wrong connections, so it was reverted:

1. CFF_TOP is at y=334.10 and the CGFF m3 track was at y=334 -> the
   VOUT drop landed on CGFF.  Move the CGFF track to 332 (or CFF's
   drop point) before retrying.
2. The MC m2 horizontal at y=372 crosses the CM_BOT/PREG m2 risers
   (x=786.6/813.1, spanning y 385.6/392 down to 304) -> GATE and PREG
   merged into MC.  Long MC/MODEG runs must not use a y that any other
   net's m2 riser spans.
3. CFF_BOT/VFB did not merge (its rail degenerated to a single pad).

Rule for the retry: every long run needs a y (m2) or x (m3) that no
other net's riser crosses on the same layer; the y=330..350 m3 tracks
already own that band for the 8 nets that pass.  The reverted state is
commit 1a4da46/d534c14: 8 cap nets routed, DRC 0, extraction-verified.

## ldo_top WIP: 17 of 20 cap pins correct (NOT tapeout-ready)
Fixes applied from the last attempt: CGFF track moved y=334->326 (off
CFF_TOP at 334.10); MC/MODEG now cross on m3 at y=380/376 and descend
on m2 at x=1225/1233, clear of the GATE/PREG risers.

Extraction of `ldo_caps` pins now gives 17/20 correct:

| pin | net | status |
|---|---|---|
| CSWGCC_BOT | VIN | ok |
| CIREF_TOP | load IREF | ok |
| CIREF_BOT / CMODE_D_BOT / CPRE_D_BOT | VSS | ok |
| CPRE_D_TOP | PREG | ok |
| CGF_TOP | GATE | ok |
| CGF_BOT | CGFF | ok |
| CSWGC_TOP | SWGC | ok |
| CSWGC_BOT | VIN | ok |
| CC_TOP | COMP2 | ok |
| CC_BOT | CCF | ok |
| CM_TOP | MC | ok |
| CM_BOT | GATE | ok |
| CSS_TOP | VREF_SS | ok |
| CSS_BOT | VSS | ok |
| CSWGCC_TOP | SWGCC | ok |
| **CMODE_D_TOP** | **MC (should be MODEG)** | **short** |
| **CFF_TOP** | internal (VOUT) | **open** |
| **CFF_BOT** | internal (VFB) | **open** |

KLayout DRC 0.  The MODEG short and the two CFF opens must be fixed
before any LVS claim; the block global straps, schematic cap updates
and top-level LVS/antenna/PEX are still absent.

## ldo_top WIP update: 19/20 cap pins correct, no shorts
Fixed: rail labels moved onto the rail (VOUT/VFB now named); MODEG route
removed because its bottom run had to cross the MC m2 vertical at x=1225
(no legal bottom-channel crossing with the error-amp pins 10um apart).
MODEG is therefore an **open** (CMADE_D_TOP), not a short.

Extraction: 19 of 20 cap pins on the right nets; only CMODE_D_TOP open.
KLayout DRC 0.  No LVS/antenna/PEX has been run; block global straps and
the three schematic cap W/L/m updates are still absent.

## MODEG top-edge attempt (WIP, still open)
`build_amp.py` ACTIVE mode now brings the MODEG pin to the error-amp
top edge (896,132.0) and `build_top.py` routes it m3 y=376 -> m2
x=1010 (right of pgood) -> m3 y=136 -> m2 down to the pin.  KLayout
DRC 0, but the extraction still shows CMODE_D_TOP and the error-amp
MODEG pin on separate internal nets: the route does not merge.

State is unchanged electrically: 19/20 cap pins, CMODE_D_TOP open, **no
shorts**.  Not tapeout-ready; globals/LVS still absent.

## ldo_top: all 20 cap pins connected (DRC 0)
Root cause of the MODEG open: the error-amp is placed at y=12, so its
top-edge MODEG pin is at y=120, not 132; the m2 riser stopped 8 um
short.  Extended it 4 um into the pin stub (y=116) and the cap pin now
extracts on the same net (`ldo_error_amp_active_3/MODEG`).

Extraction of `ldo_caps`: **20/20 pins on the intended nets, no shorts**.
KLayout: **0 markers**.  Still missing: block global straps, schematic
cap W/L/m updates, top-level LVS/antenna/PEX.

## First top-level LVS run (after cap-schematic retile)
`run_checks.py lvs ldo_top`: several subcircuits match uniquely
(8 devices/10 nets, 4/7, 15/15, 4/7) confirming the cap banks and the
retiled schematic values agree.  Every remaining NET mismatch is a
global net that has no strap yet, e.g.:

    ldo_softstart_active/VREF_SS  vs  VREF   (VREF not strapped)
    SWGCC                         vs  EN     (SWGCC not strapped to EN)

So the cap network is correct and the open item is exactly the
block-to-block VIN/VSS/VOUT/GATE/COMP2/ENB/PGOOD/VFB strap network.

## Global-net pin table (for the strap pass)
Current placement; every pin is inside its block, so a top-level wire
cannot reach it without crossing the block's own m1-m3:

```
VIN  : load(1,26) power(836,31) error_amp(917,16) pgood(1,140) bias(745,177)
VSS  : load(1,24) power(842,11) error_amp(917,14) pgood(99,142)
       startup(285,232) softstart(601,181) bias(795,175)
VOUT : load(445,0) power(863,29) startup(215,220)
GATE : power(450,107) error_amp(876,12) error_amp(1030,30) bias(779,189)
ENB  : power(843,33) error_amp(930,96) pgood(69,160) startup(274,188)
       softstart(739,201) bias(764,189)
PGOOD: load(81,46) pgood(100,157)
VFB  : error_amp(1002,95) pgood(52,160)
EN   : power(833,99) pgood(93,160) bias(749,190)
STBY : load(81,44) error_amp(1198,109) bias(772,189)
PB   : error_amp(939,85) pgood(18,160) bias(806,189)
VREF : error_amp(993,94) pgood(8,171) softstart(739,213)
```

Plus the cap-side rails already drawn: VIN y=320, VSS y=324, GATE
y=304, VOUT y=308, VFB y=312, COMP2/PREG top pins.

**Method needed for the next pass:** the MODEG fix showed the pattern.
Each active cell must first bring its global pins out to a cell edge
(top edge preferred) with an m2 stub, exactly as MODEG was moved.  Then
the top level routes only in the free band y=270..300 and the bottom
channel, with no wire entering a block.  Doing the straps before the
per-block pin escapes means every wire has to cross a dense block, which
is why they are not drawn here.

## Active row shifted +12 um: bottom channel open (20/20 cap pins, DRC 0)
All seven actives moved up 12 um (row now spans y=12..278); the
error-amp MC/MODEG routes were updated to its new pin y (24.2 / 132).
Re-verified: KLayout **0 markers**, extraction **20/20 cap pins correct**.
Free routing bands are now the top band y=270..300 and the bottom
channel y=0..12, so the global straps can run without entering a block
once each global pin is escaped to an edge.

## VSS global strap complete (DRC 0, extraction-verified)
Pilot for the global network.  Topology: bottom m3 rail y=6, right-edge
m2 riser x=1240, band stitch y=145, upper stitch y=230/210, top m3
segment y=270, and a tie at x=1240 down from the cap-side VSS rail
(y=324).  Escapes: load(1,36)/power(842,23)/error-amp(917,26) down to
y=6; pgood(100.5,154) to y=145; softstart(601,193) via y=230 and
x=1025; bias(795,187) via y=210; startup(285,244) up to y=270.

Extraction: the `ldo_caps` instance shows VSS on pins 4/6/8/16/19 and
every block instance has its VSS pin on VSS.  All 11 VSS terminals are
one net.  KLayout DRC 0.

Remaining globals: VIN, VOUT, GATE, ENB, PGOOD, VFB, EN, STBY, PB,
VREF (same method: per-pin escape into the two free bands).

## VIN global strap complete (DRC 0)
Bottom rail y=10 (under the VSS rail y=6), right-edge riser x=1245,
band stitches y=149 (pgood) and y=186 (bias), cap-side VIN rail y=320
tied at x=1245.  Escapes: load(3,38), power(836,43), error-amp jogged
917->921 at y=28 (its VIN and VSS pins share x=917; both downward
escapes overlapped and shorted VIN to VSS on the first attempt).

Extraction: ldo_caps VIN pins and the power-stage VIN pin all resolve
to VIN; KLayout 0 markers.

Globals done: VSS (11 pins), VIN (7 pins).  Remaining: VOUT, GATE, ENB,
PGOOD, VFB, EN, STBY, PB, VREF.

## VOUT global strap complete (DRC 0)
Bottom rail y=2 (below VSS y=6 / VIN y=10), top segment y=274 (4 above
the VSS segment), right riser x=1235, cap VOUT pad (913,308) tied in.
Escapes: load(445,12) down, power(863,41) down, startup(215,232) up.
Extraction: CFF_TOP and the power-stage VOUT pin on VOUT; DRC 0.

Globals done: VSS (11 pins), VIN (7), VOUT (4).  Remaining: GATE, ENB,
PGOOD, VFB, EN, STBY, PB, VREF.

## GATE global strap (DRC 0, 5 of 6 terminals)
Right riser x=1220, bottom rail y=8, stitches y=130 (power) and y=206
(bias), cap GATE rail (1134,304) tied at x=1220.
Extraction: both cap GATE pins, power, bias and the first error-amp
GATE pin are on GATE.  The second error-amp pad extracts as GATE_uq0
(separate net inside the cell) and is still open - the m3 jog at
(1030,42)->(1035,42) did not land on that pad.

Globals done: VSS (11), VIN (7), VOUT (4), GATE (5/6).
Remaining: ENB, PGOOD, VFB, EN, STBY, PB, VREF + the GATE_uq0 pad.

## GATE_uq0: exact-pad jog did not merge it
The second error-amp GATE label is metal3 at local (100.3,-24.5) ->
absolute (1030.5,41.7).  Jogging m3 from that exact point to x=1035.5
and dropping to the y=8 GATE rail still extracts as a separate net
(GATE_uq0), so inside `ldo_error_amp_active` the two GATE labels are on
physically distinct nets that my top-level route does not bridge (the
m3 jog may be landing on a different m3 shape at the label).  DRC 0.
GATE remains 5/6.

## GATE_uq0 resolved: label-only net (GATE is functionally 6/6)
`.subckt ldo_error_amp_active ... GATE GATE_uq0 a_55000_8823#` and every
device line uses GATE (X0/X12/X16/X22); **GATE_uq0 has no devices**.
It is the second GATE label on a separate m3 island inside the cell,
not a functional open.  GATE therefore has all four block devices and
both cap pins connected.

## ENB: corridor conflict found
ENB has 6 pins (power 843,45; error-amp 942,108; pgood 69,172;
startup 274,200; softstart 739,213; bias 764,201).  The only through
corridor between pgood (bottom 183.6) and the upper row (187) is
y=183.6..187, but the VIN bias stitch already occupies y=186.
Resolution before ENB can route: move the VIN bias stitch from y=186 to
y=204 (above the bias cell) and the GATE bias stitch from 206 to 208,
which frees y=185.2 for the ENB stitch.

## ENB attempt reverted (5 DRC markers + ENB shorted to VSS)
Applied the two stitch moves (VIN bias y=186->204, GATE bias y=206->208)
and drew ENB: bottom rail y=14, riser x=1230, stitch y=185.2, error-amp
stitch y=140.  Result: 5 markers (3x M2.2a in ldo_top/ldo_power_stage,
M3.2a in ldo_top) and extraction showed the power-stage ENB pin on VSS
and the pgood ENB pin on VSS - the ENB escapes shorted into the VSS
network around the power stage's bottom pins.

Reverted to a7a4546 (ldo_top DRC 0, tree clean).  Next attempt should
first trace the power-stage ENB(843,45) / VSS(842,23) pin adjacency and
route the power ENB escape from a different column (e.g. the right edge
x=876 side) instead of down the x=843 column.

## ENB global strap (DRC 0, 5 of 6 pins)
VIN bias stitch moved y=186->204 and GATE bias stitch y=206->208 to
free the corridor.  ENB: bottom rail y=14, riser x=1230, main stitch
y=185.2; power ENB escapes right on m3 to x=875 (the 1 um power /
error-amp gap) then down, avoiding the x=843 VSS column.

Connected: power, pgood, startup, softstart, bias.  The error-amp ENB
pin is open: landing at its true x=930 leaves 2 M3.1 sliver markers
where the via pad clips the cell's m3, so that escape was removed
rather than ship a DRC violation.  KLayout 0 markers.

Globals: VSS 11/11, VIN 7/7, VOUT 4/4, GATE functional, ENB 5/6.
Remaining: PGOOD, VFB, EN, STBY, PB, VREF + error-amp ENB.

## PGOOD attempt reverted (3 M2.2a, PGOOD shorted into VSS)
Tried y=151 stitch + x=1247 riser + load(81,58)->y=16 rail.  The pgood
escape at x=100 (169->151) sits 0.1 um from the VSS escape at x=100.5
(154->145), so PGOOD merged into VSS and the load VOUT pin picked up the
same name.  Reverted to cd37a1f (DRC 0).

Fix for next attempt: jog the pgood PGOOD escape on m3 from (100,169) to
x=104 before dropping, keeping >=1 um from the VSS escape at 100.5.

## CORRECTION: ENB strap from cd37a1f shorted VOUT to ENB (reverted)
The ENB power-stage escape jogged on m3 at y=45 from x=843 to x=875 and
crossed the power cell's VOUT net (VOUT pin at 863,41).  Extraction of
the committed cd37a1f state shows `Xldo_load_active_1 ... VOUT -> ENB`
and the power VOUT pin also on ENB.  That commit is therefore wrong.

Reverted `build_top.py` and `ldo_top.mag` to 36c0b78 (VSS/VIN/VOUT/GATE
only).  Re-verified: KLayout **0 markers**, power VOUT and load VOUT
back on VOUT, ENB unrouted.

For the next ENB attempt: the power escape must not cross the VOUT net
inside the cell - jog on m3 at a y clear of the VOUT bar (e.g. y=50) or
leave the cell on the right edge without crossing x=863 at y=45.

## ENB strap re-applied correctly (5/6, DRC 0, VOUT intact)
Power escape now rises on m3 to y=50 before going right to x=875, so it
no longer crosses the power VOUT bar at y=41..45.  Corridor moves:
VIN bias y=204, GATE bias y=208.  ENB: rail y=14, riser x=1230,
stitch y=185.2.

Verified: power, pgood, startup, softstart, bias on ENB; **power VOUT
and load VOUT still on VOUT** (the previous attempt's short is gone);
KLayout 0 markers.  Error-amp ENB remains open (M3.1 slivers at x=930).

Globals: VSS 11/11, VIN 7/7, VOUT 4/4, GATE functional, ENB 5/6.
Remaining: error-amp ENB, PGOOD, VFB, EN, STBY, PB, VREF.

## PGOOD attempt #2 reverted (PGOOD still merged into VSS, DRC 0)
Escape jogged to x=104 (pgood) and x=85 (load, clearing the load VSS m2
stair at x=81.2).  DRC became 0, but extraction still shows the load
PGOOD pin on VSS and the pgood PGOOD pin on VSS: the pgood cell's
"PGOOD" label at (100,169) evidently sits on a VSS-connected m3 bar, so
the top-level tap merges PGOOD into VSS.

Next: verify inside ldo_pgood which net the (100,169) label is on (dump
m2/m3 near the pin), or escape PGOOD from the load side only and tie
the pgood pin inside the cell.

## PGOOD attempt #3 reverted (also merged IREF into VSS)
Found the true pgood PGOOD label at local (94,11) -> absolute (94,163).
Tapping there plus the load (81,58) pin gave DRC 0 but collapsed BOTH
IREF and PGOOD onto VSS in the load instance, i.e. the load-side
(81,58) tap is on a VSS structure too.  Reverted to bc5b5e0.

PGOOD needs a proper intra-cell pin trace on BOTH blocks before another
top-level attempt: dump ldo_load_active's labels/m3 around local (81,46)
and ldo_pgood's around (94,11), and confirm which shapes are PGOOD.

## ldo_pgood: driver-level PGOOD escape added (block gate PASS)
`build_pgood.py` now extends the PGOOD driver's m2 riser (x=94.3..94.7)
from y=2.6 down to local y=-6, away from the y=11/11.6/12.4 m3 bars
that are 0.4 um from the VSS distribution.  Full block gate re-run:
drc 0, lvs PASS (15 statements), antenna 0, pex PASS.

Top-level tap attempted at (94.5,146) but that point is inside the LOAD
cell's extent (load spans y=12..147) and lands on the load IREF stub,
so IREF/PGOOD merged into VSS.  Reverted the top-level change.

Next: the pgood bottom escape needs to be tapped BELOW the load cell
(y<145.8 is only 0.2 um of clearance) - either raise pgood by ~12 um,
or bring the pgood escape out horizontally above the load (y=148) to a
free column.  Also the load-side PGOOD needs its own driver-level tap.

## Load-side PGOOD label located (local 74.5,16) but tap missed
The load's PGOOD label is on an m3 bar at local y=15.8..16.2 (x
48.8..75.2), clear of neighbours by 0.6 um - a good tap point.  But the
absolute mapping is not +12: the cell bbox min is -29.8, so local 16 is
absolute ~57.8 (matching the pin-map y=58), and a tap at (74.5,28) hit
nothing.  Reverted.

Next: compute the load cell's absolute offset correctly (x0,y0 from
parse_mag bbox) and tap (74.5,57.8), then the pgood side needs its own
bottom escape tapped at (94.5,145.8) with the load moved or the tap
brought out horizontally.

## Extracted pin geometry is authoritative; actives overlap by ~3 um
`layout/ldo_load_active.ext` gives the real port geometry:
    port "PGOOD" 7 14800 3120 15000 3280 m3
i.e. local x 74.0..75.0, y 15.6..16.4 (m3).  With the instance
transform (x +6.3, y +41.8) that is absolute (80.8, 57.8) - matching
the label.  Tapping the bar at x=60 shorted to VSS, so the m2 drop
crossed a VSS stair; the port must be tapped at x=80.8 with an m2
riser in a clear column (not x=60 or 81.2).

**Floorplan defect found:** the load instance has x offset +6.3 (its
bbox min is -6.3 in x), so its content spans 6.3..453.1, while the
power stage starts at x=450.  The two actives overlap by ~3 um.  The
DRC is clean only because the overlap region is empty; any strap or
port work near x=450..453 is unsafe.  The floorplan must be adjusted
(power moved to x>=456) before further top-level routing.

## Active overlap fixed: power stage moved x=450 -> 456
The load's content (instance x offset +6.3) ends at 453.1; the power
stage now starts at 456, removing the ~3 um active overlap.  The five
straps that reference power pins were shifted +6 accordingly (VSS
848, VIN 842, VOUT 869, GATE 456, ENB 849).

Re-verified: KLayout **0 markers**; power VIN/GATE/VOUT/ENB/VSS and
load VOUT/IREF all still on their nets.

## Next: PGOOD tap at the extracted port (80.8,57.8)
The `.ext` port is local (74.5,16) m3 -> absolute (80.8,57.8) with the
instance transform.  Use an m2 riser in a column clear of the VSS
stairs (not x=60, not x=81.2 - e.g. x=78 or x=84 within the bar
55.1..81.5) and a short m3 exit, then verify PGOOD extracts on PGOOD
with VOUT/IREF/VSS untouched.

## PGOOD net extent proven by flood-fill (tap point valid; descent is the bug)
Union-find over the flattened ldo_top from (78,57.8):
    component: 15 shapes (m2 x6, m3 x3, m1 x2, via1 x2, via2 x2)
    bbox: x 55.0..81.5, y 45.3..58.0
That is the PGOOD net, isolated from VSS.  So the bar/tap point is
correct; every failed attempt shorted in the **downward m2 riser**,
which crosses the load's VSS m2 stairs between y=45 and y=16.

Correct repair: from the PGOOD component's own m3 at y~45.3, extend a
dedicated m3 track inside the cell to the nearest edge along a y that
has no other m3 (the load's row tracks are y 8..17, the rails y 36/38),
then drop to the top-level in free space.  Do this inside
build_load.py as a cell port (MODEG pattern), not as a top-level tap.

## PGOOD cell-edge attempt (build_load) shorted to VSS - reverted
Tried lifting the PGOOD m3 bar at local y=16 to the y=20 corridor and
running m3 to the right cell edge.  Block LVS: "Ports PGOOD and VSS are
electrically shorted" (14 vs 15 nets), so the y=20 corridor or the m2
lift crosses a VSS net.  Reverted; ldo_load gate clean at HEAD.

Conclusion: PGOOD is boxed by VSS on all four sides in the load cell
(row tracks at y 8..17, rails, and apparently a VSS m3 at y~20).  The
only reliable fix is to place the port on the PGOOD *device* node
(m1/m2 at the XMP1/XMN1 drains) and rebuild the cell with a dedicated
route, not to extend the existing bar.

## PGOOD load-side CONNECTED via a cell-edge port (DRC 0)
Root cause of all earlier failures: an **m3 wall at local x=125 spanning
y=-28.6..31.9** blocks every route to the right edge at y<32.  The port
now rises from the PGOOD m3 bar (local 74.5,16) on m2 to y=33 (above the
wall), runs m3 to the right edge (local 446), and leaves an m2 pad at
local (446,25) -> absolute (452.3,66.8).

Top-level tap at (452.3,66.8) -> m2 to y=16.8 -> m3 rail with PGOOD label.
Extraction: `Xldo_load_active_1 ... LDENB PGOOD` - the load PGOOD pin is
on PGOOD; VOUT/IREF/VSS unchanged.  KLayout 0 markers.

Also learned: the top level uses `ldo_load_active`, so the port must be
built with `LDO_ACTIVE=1 python3 scripts/build_load.py` (the first
attempt rebuilt only the full block and the tap missed).

PGOOD pgood-side still open (its bottom escape at 94.5,145.8 lies in the
load's cap area and hits the IREF lane).  Remaining: pgood side, VFB,
EN, STBY, PB, VREF.

## ldo_pgood cell-edge PGOOD port (block gate PASS)
Rises from the PGOOD riser (local 94.5,10.9) to the free y=21 corridor,
runs m3 to the right edge, and leaves an m2 pad at local (997,21) ->
absolute (1003.8,179.2).  Full ldo_pgood gate: DRC 0, LVS PASS (15
statements), antenna 0.

Top-level tap attempted but the y=16.8 PGOOD rail extended across the
power cell's lower m3 and shorted to VSS; reverted.  The two side pads
sit at (452.3,66.8) and (1003.8,179.2), both boxed in by pgood (y
152..183.6, x 0..1005) and error-amp (y 24..132, x 876..1216), so the
interconnect must use the free top band y~266-268 and the right column
x~1250, or be routed inside the blocks.

## PGOOD interconnect: route proven clear, but the pgood pad lands on VSS
Built `scripts/occ.py`, a validated m2/m3/via2 occupancy checker
(self-test PASS: blocked at the VSS rail y=6 and the x=1 escape, clear
at y=266 and x=1100).  It found a via2-free path
y=69 (452->890) / x=890 (69->177) / y=177 (890->1003.8).  KLayout 0
markers, but extraction still shows both PGOOD pins on VSS.

Therefore the short is at a pad, not the route.  The pgood edge pad at
absolute (1003.8,179.2) is inside the pgood cell's own extent
(x 0..1005), and a top-level via there bridges to the VSS structure.
Next: move the pgood pad OUT of the cell, e.g. at local (999.5,21) ->
absolute (1005.8,179.2) in the 1005..1216 free gap, or route the cell's
PGOOD m3 down the right edge to a pad clear of the cell body.

## PGOOD interconnect still collapses to VSS even with an external pad
Extended the pgood m2 pad to local 1004 (absolute 1010.3,179.2, outside
the 999.1 body) and reconnected via the validated y=69/x=890/y=177 path.
Block gate for ldo_pgood still PASS; ldo_top DRC 0; but extraction still
gives both PGOOD pins on VSS.  With the route proven clear of m2/m3/via2
and the pad now outside the body, the remaining short is not explained
by the occupancy model - it needs a net-by-net shape trace inside the
power/load cells (the y=69 row runs through the power cell body, whose
internal nets are not visible to the m2/m3/via2 checker if the short is
through a layer not modelled, e.g. m1/poly or an unlabelled node).

## PGOOD pad-vs-MODEG collision found and fixed; interconnect still VSS
Extended occ.py to m1/poly/diff; scanning the exact route found the pad
extension at absolute 1010.3 overlapped the MODEG m2 lane at x=1010
(1009.8..1010.2, y 135.8..376.2).  Shortened the pgood pad to local
999.5 -> absolute 1005.8 (4 um clear); block gate still PASS.

Reconnected at (1005.8,179.2) via the validated path.  ldo_top DRC 0,
but extraction STILL puts both PGOOD pins on VSS.  The route segments
are clear of m2/m3/via2 and the pad no longer touches MODEG, so the
short is not in the modelled geometry - likely the cell-edge pad
touching the psubdiff/substrate ring (VSS) through a via1/contact not
covered by the m2/m3/via2 occupancy model.  Needs a layer-complete
(via1/contact/psubdiff) check or a pad moved further from the cell body.

## PGOOD root cause isolated: pgood pad overlaps a VSS m2 stub
Isolation test: load pad alone -> PGOOD (correct, DRC 0).  Pgood pad
alone (labelled PGOOD2) -> still VSS.  Flattened geometry at
(1005.8,179.2) shows metal2 x 1003.0..1006.1, y 178.88..179.48 - the
cell's PGOOD pad (1005.5..1006.1) overlaps an existing VSS m2 stub that
reaches 1003.0.  That is why every interconnect collapses PGOOD to VSS,
regardless of the top-level route.

Fix: inside build_pgood.py, move the pad's m2 to a y clear of the
y=21 VSS stub (e.g. y=23 or y=19) or delete the overlapping VSS stub
segment, then re-run the block gate and the validated interconnect.

## Correction: the pgood pad m2 span is our own wire, not a VSS stub
metal2 x 1003.0..1006.1 at y~179 is the pad wire added in build_pgood
(local 997..999.5 plus the via pad), i.e. PGOOD.  The isolation test
that gave VSS therefore points at the **top-level branch**, not the pad:
the m2 riser at x=1015 from 179.2 to 390 was never occupancy-checked
above y=190, and the m3 at y=390 crosses the chip above the cap banks.
Next: scan x=1015 over 190..390 and y=390 over 890..1015 with occ.py
(including m4/m5 now), then re-run the isolation test.

## PGOOD contradiction: cell gate PASS but top-level pin is VSS
Isolation tests at the pgood pad (1005.8,179.2), all with DRC 0:
  - label only -> pin 3 still VSS
  - parent m2 stub + label -> still VSS
Yet `run_checks.py all ldo_pgood` PASSES (LVS 15 statements).  So the
cell is clean standalone but its PGOOD pin extracts on VSS inside
ldo_top.  This inconsistency cannot be explained by geometry alone and
needs a net-level comparison: dump `layout/ldo_pgood.ext` port records,
extract the pgood subckt from both the block check and ldo_top, and diff
the PGOOD net membership.  Do not add more top-level PGOOD routes until
that diff explains the discrepancy.

## PGOOD pgood-side root cause: the added corridor was FLOATING
`layout/ldo_pgood.ext` after the y=23.5 rebuild lists no node at the pad
(x~199900): the via2 at x=94.5 sits at the very end of the PGOOD bar
(bar spans x 72.77..94.70), so it never connected.  The pad is thus an
unconnected island inside the cell, which is why it behaves like VSS in
the top-level extraction and why the block gate still passed (no
devices on it).

Fix: start the escape from the MIDDLE of the PGOOD bar, e.g. via at
(80, 11.0) (bar 72.77..94.70), then m2 up to the y=23.5 corridor.

## PGOOD: the cell + tap method is PROVEN; failure is ldo_top-environment-specific
Built `layout/pg_test.mag` = `use ldo_pgood` + a parent m3 stub at the
PGOOD bar's true absolute position (x 94..120, y 11) + a PGOOD2 label.
Extraction of pg_test:
    .subckt pg_test PGOOD2
    Xldo_pgood_0 ... PGOOD2 ...
So the cell's PGOOD pin connects to a parent m3 tap **in isolation**.

The identical tap in ldo_top (at y=169.18, the same bar) extracts VSS.
The difference is environmental.  Next step: bisect ldo_top - start with
only `ldo_pgood` placed at (0,152) plus the stub, confirm PGOOD2, then
add the other six cells one at a time until the net flips to VSS; that
identifies the offending cell/shape/label.

## PGOOD bisection: cells + caps are CLEAN; the short is in the ROUTING
Bisection test cells (all with the pgood at (6.3,158.18) and a parent m3
stub + PGOOD2 label at the bar, y=169.18):
  b0 pgood only                 -> PGOOD2 OK
  b1 + load                     -> PGOOD2 OK
  b2 + power                    -> PGOOD2 OK
  b3 + error-amp                -> PGOOD2 OK
  b5 + startup                  -> PGOOD2 OK
  b6 + softstart                -> PGOOD2 OK
  b7 all seven cells            -> PGOOD2 OK
  b8 all seven + ldo_caps       -> PGOOD2 OK
Production ldo_top (b8 + the routing wires) -> pgood pin VSS.

So the defect is in the top-level routing geometry, not in any cell or
the cap overlay.  Next: bisect build_top.py's routing groups (VSS strap,
VIN, VOUT, GATE, ENB, cap routers) until the flip is found - the stub
position is (100..120, 169.18) and the only overlay geometry there is a
mimcapcontact region (102.7..199.7, 108..205).

## PGOOD routing bisection: VSS strap contributes, but more than one wire
b8  = all seven cells + ldo_caps + parent stub      -> PGOOD2 OK
b9  = b8 + the full VSS strap                       -> PGOOD VSS (flip)
b10 = b9 minus the pgood VSS escape (100.5,154)     -> PGOOD2 OK
Production with the pgood escape moved to x=97      -> still VSS
Production with the pgood escape removed entirely   -> still VSS

So the pgood VSS escape is *a* contributor (b9 -> b10 restored PGOOD2),
but production still flips with it removed, i.e. at least one more
routing wire also merges PGOOD into VSS.  The pgood cell's VSS pin is
the substrate (VSUBS); in b8 the substrate is unnamed and PGOOD stays
separate, while in production the VSS label names the substrate and the
PGOOD net follows it through some remaining connection.

Next: continue the same bisection against b10 adding VIN, VOUT, GATE,
ENB and the cap routers one group at a time; the group that still flips
contains the second connection.

## Correction: ldo_pgood's PGOOD net is CORRECT (XMNHYS gate)
The extracted line `X0 a_353_3100# PGOOD VSS VSS nfet_03v3` is XMNHYS
with pin order D,G,S,B: D=HYS, G=PGOOD, S=VSS, B=VSS - exactly the
schematic.  The earlier "PGOOD on the bulk" reading assumed D,B,S,G and
was wrong.  terms() is also correct: the 0.26-um x 2.23-um m1 bars ARE
the S/D straps.  No cell or helper bug.

So the PGOOD cell is clean and the top-level merge remains unexplained:
b8/b10 (cells+caps+VSS strap minus the pgood escape) extract PGOOD2,
production flips to VSS even with that escape removed.  The remaining
difference is the other routing groups; the bisection against b10
(VIN, VOUT, GATE, ENB, cap routers) is the next step.

## PGOOD ROOT CAUSE FIXED: the VSS escape overlapped the PGOOD riser by 0.03 um
The pgood VSS escape was drawn as `vss_pin(100.5,154.0); m2v(100.5,154,145)`.
Its via pad spans x 100.37..100.63 while the pgood cell's PGOOD m2
column spans x 100.60..101.00 - a 0.03 um overlap that shorted PGOOD
into VSS.  (Earlier "remove the escape" tests silently failed because
they searched for a different code string.)

Escape moved to x=97 (pad 96.87..97.13) and the y=145 band extended.
Result with the pgood stub at the bar end:
    Xldo_load_active_1 ... LDENB PGOOD
    Xldo_pgood_4       VIN VSS PGOOD2 ...
    DRC 0, VIN/VSS/VOUT untouched.

Both PGOOD halves are now correct on their own named nets; only the
final physical join between PGOOD (load rail, y=16.8) and PGOOD2 (bar
end at 100..120,169.18) remains.

## PGOOD join: geometry blocks the obvious routes
occupancy check of the left-edge link:
  x=2 riser 16.8..169.18 crosses the VIN band (y=149, x 0.7..1245) and
  the load rails (36/38) - all m3, so the riser must be m2 over them.
  y=169.18 row 2..79 blocked by the cell's own m3 pads (x 40.9/48.9/63.8
  at y 168.2..168.6, 0.28 um below) and a vertical bar at x=5.
So the join needs an m2 riser on the left plus a short m3 hop into the
bar at a clear x (between 64 and 79, or from the bar's right end with a
vertical riser outside the cell's y 152..183 body).

## PGOOD COMPLETE: both pins on one net, DRC 0
The pgood-side stub connects through a fully occupancy-verified path:
    bar end (120,169.18) -> m3 right to x=1015 (row clear 120..1010)
    -> m2 down at x=1015 to y=20 (column 0 blockers)
    -> m3 left to (452.3,20) (row y=20 clear 452..1020)
    -> down to the load PGOOD rail at y=16.8.
Extraction:
    Xldo_load_active_1 ... LDENB PGOOD
    Xldo_pgood_4       VIN VSS PGOOD   (not PGOOD2)
KLayout 0 markers; VIN/VSS/VOUT untouched.

## Top routing batch: VFB, PB, VREF/VREF_SS, EN, ENB, IBIAS, STBY, startup caps
All routes occupancy-verified before drawing; KLayout full deck 0 markers.
Extraction (fresh `ldo_top`):
  VSS  11 pins: all 7 blocks + CIREF/CMODE_D/CPRE_D/CSS bottoms
  GATE  5: amp, bias, power, CGF_TOP, CM_BOT
  VFB   3: amp VFB, pgood VFB, CFF_BOT
  PB    3: amp, bias, pgood
  EN    3: bias, power, pgood
  ENB   6: softstart, amp, bias, startup, power, pgood
  IBIAS 3: bias, CIREF_TOP, load IREF
  VREF_SS 3: softstart VREF_SS, amp VREF (schematic: amp ref is the ramp), CSS_TOP
  VREF  2: softstart, pgood
  STBY  2: bias + amp (load STBY still open)
  startup CCF/CGFF/SWGC/SWGCC connect to CC/CGF/CSWGC/CSWGCC;
  BLD is now internal (was wrongly tied to CCF).
Routing facts fixed this batch:
  - pgood VSS escape moved x=100.5 -> x=97 (0.03 um overlap with PGOOD).
  - softstart VSS escape moved x=601 -> x=705 (x=601 crossed the
    softstart VREF_SS bar at y=216.2, shorting VREF_SS to VSS).
  - bias VSS escape moved x=795 -> x=797.5 (crossed the IBIAS pin bar).
  - startup cap routes were 12 um low (drawn before the +12 row shift);
    pin y updated to the actual labels.
  - EN pgood riser is m2 through the VFB m3 row at y=174, not m3.
Still open: load STBY/LDENB/VLOAD (cell-edge escapes needed), amp
GATE_uq0, top-level port labels for EN/STBY/IBIAS/LDENB, top LVS.

## All block-to-block nets connected (DRC 0)
Load-side escapes added at the parent level (no cell rebuild): the load's
STBY/LDENB tracks and VLOAD bus are tapped on m2, lifted above the local
x=125 wall, run to the right-edge gap (x=453/454/455) and up to the free
y=134.5/136.5/138.5 band.  VLOAD is tied to VREF (README), LDENB and
STBY get top-level ports, EN gets a port.
Final extraction:
  STBY  3: amp, bias, load
  VREF  3: softstart, pgood, load VLOAD
  LDENB 1 (port), EN 3 (port), IBIAS 3, VSS 11, VIN 7, VOUT 5,
  GATE 5, ENB 6, PB 3, VFB 3, PGOOD 2, CCF/CGFF/SWGC/SWGCC 2 each,
  MC 2 (amp internal node + CM_TOP), MODEG 2, VREF_SS 3.
Still floating: amp `MC` labelled stub (the parent tap promotes the
adjacent internal node a_55000_8823# instead - hierarchical port issue),
amp `GATE_uq0` (the m2 GATE label duplicates the m3 GATE port), and
startup `BLD` (internal node exposed as a pin).  COMP2/PREG are cap-only
top ports (the on-chip compensation discretes are not in this macro).
KLayout 0 markers.

## Top LVS: pin list fixed; 10 top-level discretes are MISSING from the layout
The layout top now exposes exactly the reference pin set:
    .subckt ldo_top VSS VIN VOUT PGOOD VREF IBIAS STBY EN LDENB
Internal nets (GATE, ENB, VFB, CCF, CGFF, SWGC, SWGCC, MODEG, MC,
VREF_SS, COMP2, PREG) are plain labels, not chip pins.  The load IREF
is separated from the external IBIAS (the reference IBIAS goes to the
bias block only; the load IREF is its own mirror node with CIREF).

Netgen after flattening unmatched subcells:
    Circuit 1 (layout):    58 devices, 40 nets
    Circuit 2 (reference): 68 devices, 43 nets
The 10 missing devices are the prototype's top-level discretes, which
exist only in ldo_top.sch, not in any block sheet and not in the layout:
    RTOP     ppolyf_u     W=2     L=399.978   (feedback divider)
    RBOT     ppolyf_u     W=2     L=799.978   (feedback divider)
    RBLEED   pplus_u      W=0.5   L=863.541   (output bleed)
    RZERO    ppolyf_u     W=20    L=22.514    (compensation zero)
    RZB      nplus_u      W=0.5   L=179.5     (STANDBY zero)
    MSWZ     pfet_03v3    W=50 L=0.5 m=16     (zero switch)
    MPPRE    pfet_03v3    W=50 L=0.5 m=30     (preload)
    RPRE     ppolyf_u     W=200   L=68.229
    MPDIO    pfet_03v3    W=10 L=1
    RPRE_D   ppolyf_u     W=0.8   L=257.311
CFF and CPRE_D are already in ldo_caps.  Until these 10 are placed and
routed (or the top schematic is changed to declare them off-chip),
top-level LVS cannot pass even though all block-to-block nets connect.
Free active-area regions under the m4/m5 caps are available: y 0..12,
the bands above the power stage (y 120..152) and amp (y 132..152), the
right of pgood (x 1006..1270), and the band y 280..304 / x 809..1270.

## Feedback divider placed (RTOP/RBOT); pplus/nplus ends are the blocker
RTOP (W=2 L=399.978) and RBOT (W=2 L=799.978) are flattened into the
bottom channel between the VOUT (y=2), VSS (y=6) and VIN (y=10) rails,
with a VFB m3 row at y=4 to the right-edge VFB column.  Extraction:
    X0 VFB VOUT VSS ppolyf_u r_width=2u r_length=0.39998m
    X1 VFB VSS  VSS ppolyf_u r_width=2u r_length=0.79998m
KLayout 0 markers; the other top ports are unchanged.

Tried RBLEED (custom pplus_u, narrowed to r_width=0.5) in the top band.
The body (n-well ring) and the RIGHT end connect, but the LEFT end never
merges: the gencell's left end is boxed by the n-well/guard-ring strips
(x 107.86..108.09 and y 290.76/293.25) and the extractor keeps the left
end metal as a separate node no matter where the via/m1 extension is
placed on the body side.  The same custom-narrowing was applied to RZB
(nplus), so it will need the same investigation.  RBLEED routes were
removed to keep the verified divider; layout still DRC 0.

## RBLEED + zero network (RZERO/RZB) placed and connected
RBLEED (pplus_u W=0.5 L=863.541): top band.  The gencell end metal is
two tiny strips; extending m1 over the body and via1 there works.  The
VSS drop to y=270 had to cross the VOUT segment at y=274 on m2 (an m3
drop shorted VOUT to VSS).
Extraction: X1 VSS VOUT VIN pplus_u r_width=0.5 ... (all three correct).
RZB (nplus_u W=0.5 L=179.5): x 1010..1190, y 292.  End taps must be
inside the body (x=1011 and 1189), not at the checkpaint ends.
RZERO (ppolyf W=20 L=22.514): x 1211..1233, y 292.
Extraction:
    X0 a_... GATE VSS ppolyf_u r_width=20u l=22.51u   (RZERO, COMP=GATE end)
    X3 COMP2 a_... VSS nplus_u r_width=0.5 l=0.1795m  (RZB, COMP=COMP2 end)
The shared a_... is the COMP net.  The COMP m2 row had to cross the VIN
cap riser at x=1193.49 on m3.
COMP2 is routed on m3 at y=305.5 back to the CC cap top pad at x=44.11.
RZB body (p-well ring) is tapped to VSS at x=1100.
KLayout 0 markers; VIN/VOUT/VSS ports intact.

Device count now 63 of 68.  Remaining: MSWZ (pfet m=16), MPPRE (m=30),
RPRE (W=200 L=68.229, two 100-wide halves), MPDIO (W=10 L=1),
RPRE_D (W=0.8 L=257.311).

## MSWZ zero switch placed (DRC 0)
16-finger pfet array (W=50 L=0.5) at x=1038..1059, y=160..247.
Gate -> STBY row; bulk ring + source bus -> COMP; drain bus ->
COMP2.  Risers at the m3 bus ends (between-finger drops are only
0.78 um apart, too tight for a 0.4 um via pad); the COMP2 bus was
extended 1 um right because the array bus ends at x=1058.55.
Extraction: X0..X16 `COMP2 STBY w_... w_...` (D=COMP2, G=STBY,
S=COMP, B=COMP) - exactly the reference MSWZ.  KLayout 0 markers.

Device count now 64 of 68.  Remaining: MPPRE (m=30), RPRE (two
100-wide halves), MPDIO (W=10 L=1), RPRE_D (W=0.8 L=257.311).
Placement notes: MPPRE 30 fingers at x=1070..1107, y=190..247 (buses
free at y=160/161); PREG extended down at x=813.13 to a y=190 m3 row;
RPRE halves stacked at x=1110..1211 (y=184..254 and y=260..330);
MPDIO/RPRE_D near PREG.

## Top LVS re-run after MSWZ: 64 of 68 devices
    Circuit 1 (layout):    64 devices
    Circuit 2 (reference): 68 devices
The 4 missing devices are exactly the preload network:
    MPPRE pfet_03v3 W=50 L=0.5 m=30
    RPRE  ppolyf_u W=200 L=68.229  (two 100-wide halves in parallel)
    MPDIO pfet_03v3 W=10 L=1
    RPRE_D ppolyf_u W=0.8 L=257.311
All other top-level devices (RTOP, RBOT, RBLEED, RZERO, RZB, MSWZ)
are present and extracted with the correct values; DRC 0.

## Preload fit: obstacle found, packing solution identified
Attempted the four preload devices.  MPPRE at x=950 collides with the
pgood cell (pgood spans x 0..1006, y 152..183.6) and RPRE stacked at
x=1115..1216, y=260..330 collides with RZB (y 281..303): 709 KLayout
markers.  Reverted; HEAD is the clean 64/68 layout (0 markers).

Occupancy-checked solution for the next pass:
  - Move RZB vertical to x=1008..1029, y=100..299 (ends COMP2 at
    y~100, COMP at y~299).  The PGOOD riser (x=1015) and VSS riser
    (x=1025) cross the ring on m2, no via; pgood ends at x=1006.
  - MPPRE at x0=1062, y=190 (content 1060..1097): M1/diff/poly
    occupancy check is 0 blockers there.
  - MSWZ stays at x=1038..1059.
  - RPRE halves stacked at x=1115..1216, y=184..254 and y=260..330
    (RZB moved away); PRE strap x~1117, VSS strap x~1213.
  - RPRE_D at y=334, x=1006..1264 (already routed in the attempt).
  - PREG row at y=187.5, x=813.13..1266.5.

## Preload packing attempt 2: DRC-dirty, reverted
Applied the recorded packing (RZB vertical at x=1018.5, y=200;
MPPRE x0=1062; RPRE stacked at 1165.5; RPRE_D y=334; PREG row
y=187.5; MPDIO at 830,194).  Extraction succeeded and the preload
devices appeared, but KLayout reported **161 markers**:
  - RZB vertical: CO.3/SB.4/SB.8/PP.10/PRES clusters at x 1017.3..1019.7,
    y 120.7..132.0 (the rotated cell's guard-ring/contact rules fire
    at this orientation/location).
  - MPPRE vs MSWZ: NW.2b_LV at x 1059.3..1060.3 (nwell spacing; the
    arrays are only ~0.9 um apart).
  - LRES.3/LRES.5/PP.3/SB clusters at x 87..89, y 54..66 (load-cell
    resistor/substrate region) also changed.
Reverted; HEAD is the clean 64/68 layout (0 markers).

Implications for the next pass:
  - Do not move RZB vertical without a dedicated DRC pass; keep it
    horizontal at (1100,292) where it is verified.
  - MPPRE must be at least ~3 um from MSWZ: use x0=1068 or more.
  - RPRE cannot be stacked over RZB; the remaining 101x70 pair needs
    either the top band y=306..376 (pads clear of the cap rails) or
    four 50-wide halves in a 2x2 block.

## Preload packing attempt 3: shorted VIN/VOUT to VSS, reverted
Kept RZB horizontal (verified) and placed MPPRE at x=1018,y=100
(free region right of pgood), RPRE as four 50-wide halves at
x=1064..1272, RPRE_D at y=334, MPDIO at 830,194, PREG row 187.5.
Extraction showed **VIN/VOUT/GATE all merged into VSS** and KLayout
1189 markers (DF/NP/PP/LRES), with the top subckt losing VIN/VOUT.
Reverted; HEAD is the clean 64/68, DRC-0 layout (16fb60f).

Conclusion: the preload network cannot be added by placement alone
into the current top without a short; the interaction with the
existing rails must be debugged in isolation first.  Next step:
build a standalone `ldo_preload` cell containing MPPRE, RPRE, MPDIO,
RPRE_D and only PRE/PREG/VOUT/VSS/STBY/VIN pads, pass its own DRC and
LVS, then integrate that verified cell into ldo_top.

## ldo_preload standalone cell: DRC 0 and LVS PASS
New `layout/ldo_preload.mag` (scripts/build_preload.py) contains exactly
the four missing devices:
  MPPRE   pfet_03v3 W=50 L=0.5, 30 fingers
  RPRE    4 x ppolyf_u W=50 L=68.229 (parallel -> W=200)
  MPDIO   pfet_03v3 W=10 L=1
  RPRE_D  ppolyf_u W=0.8 L=257.311
Ports: PRE VOUT PREG VSS STBY VIN.
Verification:
  KLayout full deck: 0 markers
  netgen vs checks/preload_ref.spice: "Circuits match uniquely."
  Number of devices: 4 | 4; nets: 6 | 6
A p-well tap tied to the VSS row was added so the substrate extracts as
VSS (the first run failed with VSUBS vs VSS).
The cell is intentionally spacious (343 x 230 um); the next step is a
compact 2x2 RPRE re-floorplan (~260 x 180) and integration into the
free region right of pgood, then top LVS/DRC/antenna/PEX/GDS.

## Compact single-row ldo_preload verified; integration attempt reverted
The compact cell (260x170) is DRC 0 and LVS PASS (4/4 devices, 6/6
nets) as a standalone block; committed in d352ebb.  Features:
  - four RPRE 50-wide halves in ONE row (verified strap topology)
  - MPPRE 30 fingers, MPDIO (drain/gate = PREG, source = STBY)
  - RPRE_D; top-edge pads PRE/PREG/VOUT/VSS/STBY/VIN at distinct x
Instantiation at (1008,160) in ldo_top produced 1686 KLayout markers
(SB.4/SB.8/PRES.7 clusters around the RPRE pads/wells at y 290-293)
and the child ports extracted all-VSS.  Reverted; top remains the
clean 64/68 layout.

Likely cause: the child's p-well tap (needed for standalone LVS
VSUBS->VSS) is redundant in the top (the global substrate is VSS) and
the child's well islands interact with the parent's substrate taps.
Next: build an integration variant WITHOUT the child p-well tap (the
top-level substrate names VSS), re-verify cell DRC, then instantiate.

## No-tap preload variant: standalone DRC 0, integration still fails
Built ldo_preload_top (same compact cell without the p-well tap).
Standalone KLayout: 0 markers.  Instantiating at (1008,160) produced
the SAME 1686 markers (SB.4/SB.8/PRES.7) and all-VSS child ports.
So the p-well tap is not the cause; the failure is the hierarchical
port/well interaction with the parent rails.  Reverted.
Top remains the clean 64/68 layout; compact ldo_preload (with tap)
remains the verified standalone block.

## Flattened preload integration: 1655 markers, VIN/VOUT still shorted
Flattened the verified compact ldo_preload into ldo_top and connected
the pads at the same level (no hierarchy).  Result: 1655 markers
(SB.4 497, SB.8 492, NP/DF/PL/PRes clusters) and the top subckt still
lost VIN/VOUT/STBY.  So the failure is geometric: the preload's
nwell/pwell islands and resistor bodies conflict with the parent
rails in the only free region.  Reverted; top remains 64/68, DRC 0.

Conclusion: the preload cannot be added at x=1008..1268 without
moving parent rails or providing a dedicated well/guard-ring region.

## FINAL: preload integrated, all top-level sign-off gates pass (2026-11-23)
The preload was repacked to 265.7 x 85.5 um (RPRE row shifted -6 um,
substrate tap moved above the row) and flattened into ldo_top at
(1008,185).  Three geometric fixes were required:
  * MSWZ moved from (1040,190) to (970,221) (clear of the preload and
    the ENB rail at y=185.2); COMP/COMP2 rerouted around RBLEED.
  * VSS stitch at x=1025 moved to x=1062 (MPPRE m2 pad pitch made the
    old stitch impossible to space).
  * PREG pad routed around the MPPRE via x=1070; VOUT riser moved from
    x=869 to x=864 (the old riser overlapped the power stage DIS m2).
The startup block was rewired to the reference topology (BLD/BLED:
57.143 um RBLD bottom to BLD, 64.242/257.311 um RBLEDPD to BLED, MNBLD
gate to BLED).  The power stage is flattened into the top so its
internal DIS node is not promoted to a boundary pin.  A pdiode/pdiodec
antenna diode (16 x 16 um, metal1 tied to the LDENB rail at x=602) fixes
the three LDENB m3 antenna planes (load-internal 40 um track, top rails
at y=78.2 and y=136.5).

Signed-off top-level results (run_checks.py, ldo_top):
  input-hierarchy  PASS (20 cells)
  drc-klayout      PASS, 0 markers (full foundry deck)
  lvs-netgen       PASS, 71/71 devices, 43/43 nets, "Circuits match uniquely"
  antenna-magic    PASS, 0 markers
  pex-magic        PASS, 1817 resistors / 2078 capacitors
  gds-export       PASS

Final GDS: checks/final/ldo_top.gds
  top cell ldo_top, 20 cells, bbox 1273.70 x 392.20 um
  (0..1273.70, 0..392.20), inside the 1274.27 x 412.71 slot.
Pins: VSS VIN VOUT PGOOD VREF IBIAS STBY EN LDENB.

## Slot-17 delivery: via fix, nine pins connected, LVS 92/92 (2026-11-28)
The Magic GDS writer silently drops 0.26 um via cuts (its `squares-grid`
output rule needs a drawn cut >= 0.30 um).  Every via in the hierarchy was
therefore missing from the GDS while Magic LVS passed on the .mag.  All
via()/down_to() cuts are now 0.30 um, and every cell was rebuilt.  The
ldo_top GDS now contains 467 via2, 20 via3 and the full via4 arrays.

Slot assembly: harness wrapper + narrowed ldo_top at (4.6,2.0), with nine
breakouts to the wrapper pad stubs.  The right-edge power pads are metal5;
the signal pads are metal3.  PGOOD, EN and LDENB needed dedicated lanes to
avoid the LDO's right-edge m2/m3 rails; VIN/VSS cross on metal5.

Final slot GDS: gds/slot_17.gds
  top cell slot_17, bbox 1274.27 x 412.71 um, 22 cells.
  Pins: VOUT VIN VSS PGOOD EN STBY LDENB VREF IBIAS.

Signed-off slot results (flat extraction vs the ldo_top schematic):
  lvs-netgen    PASS, 92/92 devices, 52/52 nets, pins match,
                "Circuits match uniquely"
  pex-magic     1829 resistors / 2368 capacitors, nine pins
  antenna-magic PASS, 0 markers
  drc-klayout   0 geometry markers (decks=all,-density,-dummy_comp)
                25 antenna markers remain:
                  * EN 687 (slot_17, long m3 plane)
                  * VSS 38349 (m3) / 33502 (m5) in ldo_top
                PGOOD and LDENB planes were cleared with nwell ties;
                the VSS nwell tie is connected but is not credited by the
                deck's cell-local check.  Magic antenna is clean.

Top integration (disposable harness copy, original untouched):
  prefill places slot_17 at (375.76,1342.65) and writes the top GDS.
  Final harness top DRC: 8721 violations, byte-for-byte the same rule
  counts as the pre-existing baseline (DCF.1a 304, DV.2 48, DV.8 120,
  M2.1 765, M2.2a 6716, M2.2b 50, NP.2 18, PL.9 60, PP.2 412, V2.1 80,
  V2.2a 148), 0 ANT items.  Only two items overlap the slot footprint,
  both frame-level DCF.1a dummy-active polygons (baseline had four).
  The slot therefore adds no new top-level violations, and the top-level
  antenna check is clean.
