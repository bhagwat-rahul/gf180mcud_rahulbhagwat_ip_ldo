# Schematic capacitor reduction study

Goal: cut MIM capacitance without giving up phase margin, load-step response,
PSRR, noise, or startup behavior. This study edits the editable Xschem
sources only; **the layout and `gds/slot_17.gds` were deliberately left
untouched** and still represent the original 700.35 pF design.

## Applied schematic change

| Cap | Before | After | Saved | Why |
|---|---:|---:|---:|---|
| `CC` | 401.81 pF (`m=21`) | 401.81 pF (`m=21`) | 0 | Keep all 21 tiles; this is what holds the 62.37° worst PM |
| `CSWGCC` | 102.69 pF (`m=6`) | 17.11 pF (`m=1`) | 85.57 pF | One tile is enough; no measurable effect |
| `CIREF` | 102.69 pF (`m=6`) | 17.11 pF (`m=1`) | 85.57 pF | One tile is enough; no measurable effect |
| `CSWGC` | 31.06 pF (`m=2`) | 15.53 pF (`m=1`) | 15.53 pF | One tile is enough; no measurable effect |
| `CSS` | 20.04 pF (`m=2`) | 10.02 pF (`m=1`) | 10.02 pF | Startup/PM unchanged; keeps the soft-start RC |
| `CGF` | 20.04 pF (`m=2`) | 20.04 pF | 0 | **Must not cut**; see trap below |
| `CM`, `CPRE_D`, `CMODE_D`, `CFF` | 22.04 pF | 22.04 pF | 0 | Small; no attempt |
| **Total** | **700.35 pF** | **503.66 pF** | **196.69 pF (28.1%)** | 43 → 31 MIM tiles |

Files changed:

- `schematics/ldo_startup.sch`: `CSWGC m=1`, `CSWGCC m=1`; `CC` stays `m=21`.
- `schematics/ldo_softstart.sch`: `CSS m=1`.
- `schematics/load/ldo_load.sch`: `CIREF m=1`.

## Measured effect (schematic-level)

| Metric | Baseline | Final | Delta |
|---|---:|---:|---|
| Total MIM capacitance | 700.35 pF | **503.66 pF** | **−28.1%** |
| Worst PM (`ss/-40/3.6/1 nF/STANDBY`) | 62.37° | **62.37°** | **unchanged** |
| Nominal PM (`tt/27/3.3/100 pF/100 mA`) | 100.80° | 100.80° | unchanged |
| Load step up, 0→100 mA/100 ns | 1.7341–1.8086 V | 1.7340–1.8084 V | slightly better |
| Load step down, 100→0 mA/100 ns | 1.7912–1.8817 V | 1.7914–1.8819 V | +0.2 mV |
| PSRR @1 kHz / 100 kHz / 1 MHz | 72.52 / 44.49 / 22.16 dB | 72.62 / 44.30 / 22.14 dB | unchanged |
| Integrated noise (100 mA, 100 pF) | 32.12 µVrms | 32.13 µVrms | unchanged |
| Spot noise @1 MHz | 12.51 nV/√Hz | 12.50 nV/√Hz | unchanged |
| Line step deviation / recovery | 41.92 mV / 0.301 µs | 41.77 mV / 0.261 µs | slightly better |
| Startup t95, no load / 100 mA | 31.4 / 31.4 µs | 31.4 / 31.4 µs | unchanged |
| Startup overshoot | none | none | unchanged |
| On-die load (`LDENB=0`) | 113.07 mA, 32.20 µVrms | 113.07 mA, 32.20 µVrms | unchanged |

### Full PVT gate

`python3 sim/run.py --full` on the modified schematics:

- **1,080 AC cases**, worst PM **62.373°**, 0 AC failures.
- DC loaded range 1.80030–1.80090 V; standby 1.80348–1.82261 V.
- 0 DC failures, 0 standby-Iq failures (19.42 µA), 0 dropout failures,
  0 transient failures, 0 startup failures, 0 PGOOD failures.

## Why 28.1% instead of 30.8% or 37.9%

The extra cuts in the other variants all came from `CC` 21→20:

| Variant | `CC` | Three caps | CSS | Total | Worst PM |
|---|---:|---|---:|---:|---:|
| **applied** | **21** | **1 tile each** | **1 tile** | **503.66 pF** | **62.37°** |
| 30.8% | 20 | 1 tile each | 1 tile | 484.53 pF | 60.93° |
| 37.9% | 20 | removed | 1 tile | 434.77 pF | 60.94° |

Removing one `CC` tile costs ~1.4° of worst-case PM. The three small caps
contribute essentially nothing to the worst-corner PM. Therefore the 28.1%
cut is the one that actually preserves phase-margin margin; the 30.8% cut is
only more conservative in that it keeps one tile of the three small caps as
filters.

## The `CGF` trap

`CGF` looks free nominally (cutting 20→10 pF even raises nominal PM), but it
is not:

| Case | `CGF=20 pF` | `CGF=10 pF` |
|---|---:|---:|
| `fs/-40/3.6 V/100 pF/100 mA` | 103.4° | **52.7°** |
| `ss/-40/3.6 V/1 nF/STANDBY` (with `CC=19`) | 62.4° | 59.4° |

`CGF` stays at 20 pF.

`CSS` is also not free to remove entirely: with no `CSS`, startup collapses
from 31.4 µs to 1.6 µs and overshoots by ~12.9 mV. Keeping one tile preserves
the soft-start behavior while saving 10 pF.

## Layout status

No layout files were changed. `gds/slot_17.gds` remains the known-good
700.35 pF GDS. Before tapeout the cap banks must be updated to match this
schematic:

- retile `cap_bank_CSWGCC` from 6 to 1 tile;
- retile `cap_bank_CIREF` from 6 to 1 tile;
- retile `cap_bank_CSWGC` from 2 to 1 tile;
- retile `cap_bank_CSS` from 2 to 1 tile;
- keep `cap_bank_CC` at 21 tiles;
- rerun DRC/LVS/PEX/antenna/GDS and the post-layout benches.

## Reproduce

```sh
export PDK_ROOT=/foss/pdks PDK=gf180mcuD
python3 sim/run.py --full --out .amp/full_28   # full PVT
python3 sim/cap_final.py                       # PSRR/load/startup/noise
```

Raw study data: `sweep.json` (individual caps), `combo.json` (combined cuts).
The exploratory loop scripts are `sim/cap_sweep.py`, `sim/cap_candidates.py`,
`sim/cap_combo.py`, and `sim/cap_zero_check.py`; they were run against the
pre-cut 700.35 pF schematic and are kept as the study record.
