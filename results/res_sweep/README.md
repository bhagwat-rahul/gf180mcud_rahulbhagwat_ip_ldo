# Resistor sizing study

Goal: reduce resistor area without giving up phase margin, load-step response,
PSRR, noise, startup, PGOOD, or standby Iq. The study edits the generated
SPICE deck first, then applies the winning set to the editable Xschem sources.
The layout and `gds/slot_17.gds` are unchanged.

## Applied change

| Resistor | Baseline W x L | Final W x L | R before -> after | Area before -> after | Saved |
|---|---|---:|---:|---:|---:|
| `RPRE` | 200 x 68.229 | 100 x 34.114 | 119.4 -> 119.4 Ω | 13,645.8 -> 3,411.4 | 10,234.4 |
| `RZA` | 10 x 28.229 | 5 x 14.114 | 988 -> 988 Ω | 282.3 -> 70.6 | 211.7 |
| `RBLD` | 10 x 57.143 | 5 x 28.571 | 2.00 -> 2.00 kΩ | 571.4 -> 142.9 | 428.6 |
| `RDIS` | 20 x 28.229 | 10 x 14.114 | 494 -> 494 Ω | 564.6 -> 141.1 | 423.4 |
| `RSET` | 20 x 19.657 | 10 x 9.829 | 344 -> 344 Ω | 393.1 -> 98.3 | 294.8 |
| `RSWGC` | 0.8 x 257.311 | 0.8 x 128.655 | 965 -> 482 kΩ | 205.8 -> 102.9 | 102.9 |
| `RSWGCC` | 0.8 x 257.311 | 0.8 x 128.655 | 965 -> 482 kΩ | 205.8 -> 102.9 | 102.9 |
| `RMODE_D` | 0.8 x 257.311 | 0.8 x 128.655 | 965 -> 482 kΩ | 205.8 -> 102.9 | 102.9 |
| `RSS` | 0.8 x 257.311 | 0.8 x 128.655 | 965 -> 482 kΩ | 205.8 -> 102.9 | 102.9 |
| `RPRE_D` | 0.8 x 257.311 | 0.8 x 128.655 | 965 -> 482 kΩ | 205.8 -> 102.9 | 102.9 |
| `RBLEDPD2` | 0.8 x 257.311 | 0.8 x 128.655 | 965 -> 482 kΩ | 205.8 -> 102.9 | 102.9 |
| `RBLEDPD1` | 0.8 x 64.242 | 0.8 x 32.121 | 241 -> 120 kΩ | 51.4 -> 25.7 | 25.7 |
| **Total** | | | | **22,208 -> 9,972 µm²** | **12,236 (55.1%)** |

The same-resistance changes (`RPRE`, `RZA`, `RBLD`, `RDIS`, `RSET`) are pure
area reductions. The six 965 kΩ resistors are halved in value and area; the
circuit benches below show they tolerate it.

## Measured effect

| Metric | Baseline (28.1% cap design) | Final resistor combo |
|---|---:|---:|
| Worst PM (`ss/-40/3.6/1 nF/STANDBY`) | 62.37° | **62.36°** |
| Nominal PM (`tt/27/3.3/100 pF/100 mA`) | 100.80° | 101.10° |
| Load step up, 0→100 mA/100 ns | 1.7340–1.8084 V | 1.7341–1.8084 V |
| Load step down, 100→0 mA/100 ns | 1.7914–1.8819 V | 1.7915–1.8820 V |
| PSRR @1 kHz / 100 kHz / 1 MHz | 72.62 / 44.30 / 22.14 dB | 73.13 / 44.14 / 22.13 dB |
| Integrated noise (100 mA, 100 pF) | 32.13 µVrms | 32.12 µVrms |
| Spot noise @1 MHz | 12.50 nV/√Hz | 12.50 nV/√Hz |
| Line step deviation / recovery | 41.77 mV / 0.261 µs | 41.76 mV / 0.263 µs |
| Startup t95, no load / 100 mA | 31.4 / 31.4 µs | **16.0 / 16.0 µs** |
| Startup overshoot | none | none |
| Standby Iq | 19.42 µA | **19.42 µA** |
| On-die load / noise | 113.07 mA / 32.20 µVrms | 112.15 mA / 32.19 µVrms |

Full PVT on the final combo: **1,080 AC cases, 0 failures** across DC, standby
Iq, dropout, transient, startup, and PGOOD. Worst PM is **62.36°**; loaded DC
range 1.80031–1.80094 V; standby 1.80348–1.82265 V; max standby Iq **19.42 µA**.

## What was rejected

| Candidate | Result | Reason |
|---|---|---|
| `RTH`/`RLOW`/`RHYS` half length | PM/load unchanged, but Iq **20.76 µA** | Fails 20 µA gate; PGOOD divider current |
| `RTOP`/`RBOT` half length | PM 63.38°, Iq +1 µA | Total Iq >20 µA |
| `RA`/`RB` half length | PM 82.1° (better), PSRR 20.8 dB | −1.3 dB PSRR; optional PM/area trade |
| `RZB` half/double | PM 49.7° / 41.0° | Compensation zero collapses |
| `RZERO` half/double | PM 62.4/62.2°, PSRR 19.8/26.2 dB | Not area-neutral; see optional trade below |
| `RPRE` R×2 / R×4 | Preload 7.6/4.0 mA, load step −21/−33 mV | Not spec-neutral |
| `RBLEED` half length | PM 64.1°, Iq +5 µA | Fails 20 µA gate |
| `RZA` half length | Nominal PM 88.4° | Not needed; same-resize already saves 4× |

## 3 kΩ/sq swap results

The 3 kΩ model was tested at the same *actual* resistance, including the
model's end effects:

| Swap | Area before -> after | Worst PM | Verdict |
|---|---:|---:|---|
| `RA`/`RB` 3k, W=2, L=53.35 | 223 -> 104 each | 56.79° | **Fail** |
| `RA`/`RB` 3k, W=4, L=108.1 | 223 -> 416 each | 56.79° | **Fail** (larger too) |
| `RZB` 3k, W=2, L=15.58 | 89.8 -> 31.2 | 48.04° | **Fail** |
| `RBLEED` 3k, W=1, L=114.05 | 431.8 -> 114.1 | 58.42° | **Fail** |
| `RBLEED` 3k, W=2, L=233.7 | 431.8 -> 467.4 | 58.42° | **Fail** (larger too) |

The PM loss is not an R mismatch: retargeting the 3 kΩ lengths to the actual
baseline resistance did not recover it. It is the different high-res-poly
model/parasitic behaviour. Do not blanket-convert `RA`/`RB`, `RZB`, or
`RBLEED` to 3 kΩ without retuning the compensation. The five 965 kΩ
resistors are already 3 kΩ; shortening those is the real win.

For layout robustness on `RA`/`RB`, the safe option is to keep `ppolyf_u` and
widen to 2 µm with proportionally longer length (same R, 4× area) or add
dummy resistors. That is a matching/parasitic decision, not an area cut.
`RZB` is only 90 µm² and carries ~0.2 µA peak, so keep the nplus device.

## Current-density check

Measured peak currents during the 100 mA/100 ns load edge:

| Resistor | Peak current | Final width | Current density |
|---|---:|---:|---:|
| `RZA` | 43.5 µA (down edge) | 5 µm | 8.7 µA/µm |
| `RZB` | 0.19 µA | 0.5 µm | 0.38 µA/µm |
| `RZERO` | 346 µA (down edge) | 20 µm | 17.3 µA/µm |
| `RPRE` | ~15 mA | 100 µm | 0.15 mA/µm |
| `RDIS` | ~3.6 mA | 10 µm | 0.36 mA/µm |
| `RBLD` | ~0.9 mA | 5 µm | 0.18 mA/µm |
| `RSET` | ~0.47 mA | 10 µm | 0.047 mA/µm |

These are low, but the final EM/IR sign-off still needs the foundry resistor
current-density limit. `RZERO` was left at 20 µm because it carries the
largest transient current.

## Optional performance trades (not applied)

- **`RZERO` ×2 at the same area** (`ppolyf_u`, W=14.142, L=31.839): PSRR
  @1 MHz improves from 22.1 to **26.23 dB**, load step improves, worst PM
  62.20° (−0.16°), nominal PM 88.0° (−12.8°). Same area, better
  PSRR/transient. The earlier `W=10, L=45.028` suggestion was actually **4×
  R** (1576 Ω): it gives 31.37 dB @1 MHz but nominal PM 78.8° and worst PM
  61.71°.
- **`RA`/`RB` half length**: worst PM **82.1°** (+20°), area −223 µm², but
  PSRR @1 MHz drops to 20.8 dB (−1.3 dB) and the load step is 1–4 mV worse.
- **`RPRE` R×2**: preload current 14.2 → **7.6 mA**, area halves, but the
  load step gives 1.713–1.809 V / 1.789–1.915 V (21–33 mV worse).

## Layout status

No layout files were changed. The manual layout needs the new W/L for the
resistors above; `gds/slot_17.gds` still represents the old resistor sizes.
The capacitor banks also still need the 28.1% cap retile already documented in
`results/cap_sweep/README.md`.

## Reproduce

```sh
export PDK_ROOT=/foss/pdks PDK=gf180mcuD
python3 sim/res_sweep.py        # individual value/width sweeps
python3 sim/res_followup.py     # wider/area-only follow-ups
python3 sim/res_3k_check.py     # R-matched 3k swaps
python3 sim/res_combo_check.py  # final combo metrics
python3 sim/run.py --full       # full PVT on the applied schematics
```

Raw data: `.amp/res_sweep2/sweep.json`, `.amp/res_followup/sweep.json`,
`.amp/res_3k/sweep.json`, `.amp/full_res_combo4/results.json`.
