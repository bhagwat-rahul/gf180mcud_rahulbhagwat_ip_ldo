# Schematic capacitor reduction study

Goal: cut MIM capacitance without giving up phase margin, load-step response,
PSRR, noise, or startup behavior. This study edits the editable Xschem
sources only; **the layout and `gds/slot_17.gds` were deliberately left
untouched** and still represent the original 700.35 pF design.

## Applied schematic change

| Cap | Before | After | Saved | Why |
|---|---:|---:|---:|---|
| `CC` | 401.81 pF (`m=21`) | 382.68 pF (`m=20`) | 19.13 pF | Largest safe trim; one tile costs 1.4° worst PM |
| `CSWGCC` | 102.69 pF (`m=6`) | **removed** | 102.69 pF | No measurable effect in any bench |
| `CIREF` | 102.69 pF (`m=6`) | **removed** | 102.69 pF | No measurable effect in any bench |
| `CSWGC` | 31.06 pF (`m=2`) | **removed** | 31.06 pF | No measurable effect in any bench |
| `CSS` | 20.04 pF (`m=2`) | 10.02 pF (`m=1`) | 10.02 pF | Startup/PM unchanged; keeps the soft-start RC |
| `CGF` | 20.04 pF (`m=2`) | 20.04 pF | 0 | **Must not cut**; see trap below |
| `CM`, `CPRE_D`, `CMODE_D`, `CFF` | 22.04 pF | 22.04 pF | 0 | Small; no attempt |
| **Total** | **700.35 pF** | **434.77 pF** | **265.58 pF (37.9%)** | 43 → 27 MIM tiles |

Files changed:

- `schematics/ldo_startup.sch`: `CC m=20`; `CSWGC`, `CSWGCC` removed.
- `schematics/ldo_softstart.sch`: `CSS m=1`.
- `schematics/load/ldo_load.sch`: `CIREF` removed.

## Measured effect (schematic-level)

| Metric | Baseline | Final | Delta |
|---|---:|---:|---|
| Total MIM capacitance | 700.35 pF | **434.77 pF** | **−37.9%** |
| Worst PM (`ss/-40/3.6/1 nF/STANDBY`) | 62.37° | **60.94°** | −1.43° (still >60°) |
| Nominal PM (`tt/27/3.3/100 pF/100 mA`) | 100.80° | 100.66° | −0.14° |
| Load step up, 0→100 mA/100 ns | 1.7341–1.8086 V | 1.7340–1.8090 V | +0.4 mV peak |
| Load step down, 100→0 mA/100 ns | 1.7912–1.8817 V | 1.7906–1.8814 V | +0.3 mV |
| PSRR @1 kHz / 100 kHz / 1 MHz | 72.52 / 44.49 / 22.16 dB | 72.68 / 44.80 / 22.29 dB | slightly better |
| Integrated noise (100 mA, 100 pF) | 32.12 µVrms | 32.13 µVrms | unchanged |
| Spot noise @1 MHz | 12.51 nV/√Hz | 12.52 nV/√Hz | unchanged |
| Line step deviation / recovery | 41.92 mV / 0.301 µs | 41.46 mV / 0.303 µs | slightly better |
| Startup t95, no load / 100 mA | 31.4 / 31.4 µs | 31.4 / 31.4 µs | unchanged |
| Startup overshoot | none | none | unchanged |
| On-die load (`LDENB=0`) | 113.07 mA, 32.20 µVrms | 113.07 mA, 32.20 µVrms | unchanged |

### Full PVT gate

`python3 sim/run.py --full` on the modified schematics:

- **1,080 AC cases**, worst PM **60.936°**, 0 AC failures.
- DC loaded range 1.80030–1.80090 V; standby 1.80348–1.82261 V.
- 0 DC failures, 0 standby-Iq failures (worst 19.42 µA), 0 dropout failures,
  0 transient failures, 0 startup failures, 0 PGOOD failures.

## The `CGF` trap

`CGF` looks free in the nominal and standby benches (cutting 20→10 pF even
raises nominal PM from 100.8° to 116°). It is not free:

| Case | `CGF=20 pF` | `CGF=10 pF` |
|---|---:|---:|
| `fs/-40/3.6 V/100 pF/100 mA` | 103.4° | **52.7°** |
| `ss/-40/3.6 V/1 nF/STANDBY` (with `CC=19`) | 62.4° | 59.4° |

`CGF` stays at 20 pF. This is why the first “free caps” combination was
rejected even though its nominal numbers looked better.

`CSS` is also not free to remove entirely: with no `CSS`, startup collapses
from 31.4 µs to 1.6 µs and overshoots by ~12.9 mV. Keeping one tile preserves
the soft-start behavior while saving 10 pF.

`CC` is the other sensitive cap. `m=19` gives 59.4° at the standby corner;
`m=16` gives 54.1°; `m=8` collapses to 33.3°. One tile (`m=20`) is the limit.

## Why the three removed caps are safe here

- `CSWGCC`/`CSWGC` are gate-ramp caps on the switched preload. Removing them
  changes neither the 31.4 µs startup ramp, nor startup overshoot, nor the
  disable/discharge behavior, nor peak supply current.
- `CIREF` filters the on-die load reference. Removing it leaves the on-die
  load at 113.07 mA with identical 32.20 µVrms output noise.
- The full PVT matrix confirms the same worst-corner PM and zero failures.

They may still have been intended as edge filters on `ENB`/`IREF`; if the
board brings those nodes out or switches them aggressively, keeping one tile
each is the conservative fallback (30.8% total cut, 62.37° worst PM).

## Layout status

No layout files were changed. `gds/slot_17.gds` remains the known-good
700.35 pF GDS. Before tapeout the cap banks must be updated to match this
schematic:

- delete `cap_bank_CSWGCC`, `cap_bank_CIREF`, `cap_bank_CSWGC` from
  `ldo_caps`;
- retile `cap_bank_CC` from 21 to 20 tiles and `cap_bank_CSS` from 2 to 1;
- rerun DRC/LVS/PEX/antenna/GDS and the post-layout benches.

The previous layout attempt was reverted at the user's request so the
manual layout can start from the known-good source.

## Reproduce

```sh
export PDK_ROOT=/foss/pdks PDK=gf180mcuD
python3 sim/run.py --full --out .amp/full_final   # full PVT
python3 sim/cap_final.py                          # PSRR/load/startup/noise
```

Raw study data: `sweep.json` (individual caps), `combo.json` (combined cuts).
The exploratory loop scripts are `sim/cap_sweep.py`, `sim/cap_candidates.py`,
`sim/cap_combo.py`, and `sim/cap_zero_check.py`; they were run against the
pre-cut 700.35 pF schematic and are kept as the study record.
