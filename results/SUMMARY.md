# LDO characterization results

Generated: `2026-11-30T14:38:59.669591+00:00`  
Git: `66b06db7a9a7e501577befee8450a9bd85d8d2c6` (dirty at generation)  
Mode: **full**; exact load-step matrix: **nominal**  
PDK: `/foss/pdks` / `gf180mcuD`  
Runner: `sim/run_all.sh --full --load-steps nominal`  
Regenerate from this run: `sim/run_all.sh --full --reuse --load-steps nominal`

This bundle contains only summary artifacts. Raw decks, logs and per-case `.dat` files stay in `.amp/in/run-all/`.

## Verdict

- Broad DC/AC/dropout/transient/startup/PGOOD matrix: **PASS**
- Exact 0↔100 mA / 100 ns load steps: **PASS**
- Stability numerical validation: **ABORTED (known trap/LTE limit)**
- Analytical loop-gain fixtures: **PASS**
- PSRR (provisional): **FAIL**
- Line regulation/transient (provisional): **FAIL**
- Output noise (provisional): **PASS**

## Broad matrix

| Check | Result | Status |
|---|---|---|
| DC RUN (0–100 mA), 45 PVT rows | 1.80030 V – 1.80090 V | PASS |
| DC STANDBY (0–1 mA), 45 PVT rows | 1.80348 V – 1.82261 V | PASS |
| STANDBY IQ | worst 19.42 µA | PASS |
| AC loop gain, 1080 cases (1080 valid) | worst PM 62.37° (ac_ss_-40_3.6_1e-09_0_1) | PASS |
| Dropout at VIN=2.1 V, 15 PVT rows | 1.80012 V – 1.80033 V | PASS |
| In-run transient, 10 µs edge | 1.7992 V – 1.8016 V | PASS (settled) |
| In-run transient, 100 ns edge (1↔100 mA) | 1.7362 V – 1.8766 V | PASS (settled) |
| Startup/OFF, 7 cases | -0.0014 V – 1.80078 V | PASS |
| RUN↔STANDBY↔RUN | 1.7729 V – 1.8327 V | PASS |
| PGOOD | rising 1.6248 V, falling 1.5342 V | PASS |

## Exact 0↔100 mA / 100 ns load step

Provisional engineering gate: VOUT 1.62–1.98 V, recovery ≤20 µs.

| Case | Direction | Min | Max | Recovery | Status |
|---|---|---|---|---|---|
| typical/27 °C/3.3 V/100 pF | up | 1.7341 V | 1.8086 V | 0.00 µs | PASS |
| typical/27 °C/3.3 V/100 pF | down | 1.7912 V | 1.8817 V | 0.01 µs | PASS |

Overall: **PASS**

## Additional LDO characterization (provisional)

These benches are not part of the five-item proposal. Their gates are provisional engineering targets added from the Razavi LDO review.

### PSRR

405 cases; **111** meet the provisional gate (≥40 dB at 1 kHz and ≥20 dB at 1 MHz).

| Load | Cases | 1 kHz | 1 MHz | Last ≥40 dB |
|---|---:|---|---|---|
| 0 mA | 135 | 67.4–72.4 dB | 11.8–20.7 dB | 52.5–138.0 kHz |
| 1 mA | 135 | 67.5–72.4 dB | 11.9–20.9 dB | 52.5–138.0 kHz |
| 100 mA | 135 | 69.7–73.7 dB | 17.4–26.2 dB | 91.2–239.9 kHz |

Worst 1 MHz cases:

| Case | Load | Cap | 1 MHz | Last ≥40 dB | Status |
|---|---|---|---|---|---|
| ss/125 °C/3 V | 0 mA | 1000 pF | 11.8 dB | 52.5 kHz | FAIL |
| ss/125 °C/3 V | 0 mA | 100 pF | 11.9 dB | 52.5 kHz | FAIL |
| ss/125 °C/3 V | 0 mA | 10 pF | 11.9 dB | 52.5 kHz | FAIL |
| ss/125 °C/3 V | 1 mA | 1000 pF | 11.9 dB | 52.5 kHz | FAIL |
| ss/125 °C/3.3 V | 0 mA | 1000 pF | 12.0 dB | 55.0 kHz | FAIL |

### Line regulation and line step

DC line regulation: **45/45** pass the provisional ≤5 mV/V and ≤5 mV gate; slope 0.172–0.346 mV/V, max deviation 0.053–0.116 mV.

VIN step 3.3↔3.0/3.6 V, 100 ns edge: **0/60** meet the provisional ≤20 mV / ≤20 µs gate; deviation 26.3–134.3 mV, recovery max 0.73 µs.

| Case | Load | Direction | Deviation | Recovery | Status |
|---|---|---|---|---|---|
| ss/125 °C | 0 mA | down | 134.3 mV | 0.72 µs | FAIL |
| ss/125 °C | 0 mA | up | 131.3 mV | 0.73 µs | FAIL |
| fs/125 °C | 0 mA | down | 126.4 mV | 0.56 µs | FAIL |
| typical/125 °C | 0 mA | down | 125.1 mV | 0.56 µs | FAIL |
| sf/125 °C | 0 mA | down | 124.9 mV | 0.56 µs | FAIL |

### Output noise

405 cases; **405** meet the provisional ≤100 µVrms (10 Hz–100 kHz) and ≤100 nV/√Hz at 1 MHz gate.

Integrated 10 Hz–100 kHz: 27.7–34.8 µVrms; spot at 1 MHz: 10.9–19.9 nV/√Hz.

| Case | Load | Cap | 1 kHz (nV/√Hz) | 1 MHz (nV/√Hz) | Integrated | Status |
|---|---|---|---|---|---|---|
| ss/125 °C/3.6 V | 100 mA | 1000 pF | 360.3 | 14.6 nV/√Hz | 34.8 µVrms | PASS |
| ss/125 °C/3.6 V | 100 mA | 100 pF | 360.3 | 14.6 nV/√Hz | 34.8 µVrms | PASS |
| ss/125 °C/3.6 V | 100 mA | 10 pF | 360.3 | 14.6 nV/√Hz | 34.8 µVrms | PASS |
| sf/125 °C/3.6 V | 100 mA | 1000 pF | 358.0 | 14.3 nV/√Hz | 34.6 µVrms | PASS |
| sf/125 °C/3.6 V | 100 mA | 100 pF | 358.0 | 14.3 nV/√Hz | 34.6 µVrms | PASS |

## Stability validation

**ABORTED (known trap/LTE limit).** ngspice stopped with `Timestep too small` on the nominal zero-load RUN pulse (`vstby#branch`). This is the documented trap/LTE numerical limit in `sim/README.md`, not an observed oscillation; the broad 1,080-case AC matrix is clean. See `stability/ERROR.txt`.

## Analytical loop-gain fixtures

| Fixture | PM | Closed-loop RHP poles | Status |
|---|---|---|---|
| stable | 86.57° | 0 | PASS |
| unstable | -28.05° | 2 | PASS |
| positive_feedback | 266.57° | 1 | PASS |

Runner exit: `0` (0 = all controls pass).

## Scope and caveats

- These are **schematic-level** results with real GF180 MOS/poly/MIM models. The 1.2 V reference and 1 µA bias are ideal; mismatch, layout parasitics and package models are not included in these runs.
- The extracted-layout PEX netlist exists, but no post-layout AC/transient/dropout/startup simulations are included here.
- Physical/layout sign-off is summarized in `layout/STATUS.md`: KLayout geometry DRC 0, LVS 92/92 devices and 52/52 nets uniquely, PEX 1829 R / 2368 C, Magic antenna 0. The integrated harness top adds no new violations and has 0 antenna items; the standalone slot still has 25 cell-local KLayout antenna markers on EN/VSS.
- PSRR, line-step and output-noise limits above are provisional; they are not part of the five-item proposal. The load's supply/noise sensitivity must set the final targets.
- The nominal 100 pF / 27 °C / 3.3 V 0↔100 mA / 100 ns step passes the dedicated checker. The full 270-case PVT exact-step matrix has not been run; use `--load-steps full` to execute it. The checker applies the measured current ramp from a settled RUN operating point.

## Artifacts

- `line/results.json`
- `load-steps/results.json`
- `loopgain/results.json`
- `noise/results.json`
- `plots/ldo_bias.png`
- `plots/ldo_error_amp.png`
- `plots/ldo_loopgain.png`
- `plots/ldo_pgood.png`
- `plots/ldo_power_stage.png`
- `plots/ldo_results.png`
- `plots/ldo_softstart.png`
- `plots/ldo_startup.png`
- `plots/ldo_tb.png`
- `plots/ldo_top.png`
- `psrr/results.json`
- `run/ac.csv`
- `run/dc.csv`
- `run/dropout.csv`
- `run/results.json`
- `run/sources.json`
- `stability/ERROR.txt`
- `review/` — design-review figure pack (see `review/README.md`)

