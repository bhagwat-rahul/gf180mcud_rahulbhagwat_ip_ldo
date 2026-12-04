# Chipalooza Challenge #3 — 1.8 V, 100 mA LDO (GF180MCU-D, slot 17)

Single-slot LDO for **Chipalooza Challenge #3** (wafer.space, GF180MCU-D).
The current routed candidate is [gds/slot17.gds](gds/slot17.gds); the harness
reads the same file as `gds/slot_17.gds`. Its hierarchical top is `slot_17`,
1274.27 × 412.71 µm. **Not cleared for tapeout:** the extracted preload handoff
clears the hot VIN limit, but east VSS exceeds its rating and the cold loaded
loop misses the phase-margin target at 100 pF. See the [full-slot measurements](layout/pex/slot_17_rc.md)
and [physical checks](layout/STATUS.md). Earlier schematic and block results below
are not signoff for the assembled slot.

## Target specification (proposal)

1. **Supply and output:** single-slot power-domain LDO, nominal 3.3 V input →
   1.8 V output, ±3% DC accuracy, targeting 0–100 mA with an internal load.
2. **Modes:** adaptive-bias RUN; 1.8 V STANDBY supporting ≤1 mA with ≤20 µA
   quiescent current; OFF with controlled output discharge.
3. **Sequencing:** harness-controlled enable/mode, soft-start and 3.3 V-domain
   power-good for downstream reset/isolation; keep the controller powered while
   the regulated domain is off.
4. **Regulation:** ≤300 mV dropout at 100 mA, ≥60° phase margin across
   PVT/load/capacitance corners, and RUN 0↔100 mA load transitions with 100 ns
   rise/fall times; no large external output capacitor assumed. Capacitance
   range and transient excursion/recovery limits remain provisional.
5. **Test access and limits:** disableable programmable 0–100 mA on-die load;
   unchanged analog pad for sensing/light loading within its 10 mA DC rating,
   with transient currents checked separately; 100 mA operation requires
   harness supply/return, switch, package and thermal approval (~330 mW total
   at nominal full on-die load).

## What is an LDO?

A low-dropout regulator is a linear regulator that holds a regulated output by
controlling a pass transistor between the input and the output. It is simple,
low-noise and needs no switching inductor, but it dissipates
`(VIN − VOUT) × ILOAD` as heat. This design uses a PMOS pass device, an error
amplifier that compares a divided `VOUT` to a 1.2 V reference, and a
compensation network that drives the pass gate to whatever on-resistance sets
the required output.

## Type of LDO

- Single-loop PMOS LDO, 3.3 V → 1.8 V, 0–100 mA, external 1.2 V reference and
  externally sourced 1 µA bias.
- Two-stage error amplifier, adaptive bias in RUN, mode-switched compensation
  zero (400 Ω in RUN, 21.54 kΩ in STANDBY), soft-start, sequenced startup,
  PGOOD and an on-die 0–100 mA NMOS mirror load.
- GF180MCU-D poly resistors and MIM capacitors; full-custom analog layout, no
  Verilog. The on-die load is self-sequenced after PGOOD and forced off in
  STANDBY/OFF.
- RUN: `EN=1, STBY=0`; STANDBY: `EN=1, STBY=1`; OFF: `EN=0`.

## PDK documentation

A local snapshot of the GF180MCU PDK documentation is in
`docs/gf180mcu-pdk/` (provenance and index: `docs/PDK_DOCS.md`). It covers
the DRM, device models/layout rules, and the open_pdks flow. Refresh it
with `scripts/fetch_pdk_docs.sh`.

The snapshot is untracked to avoid committing ~35 MB of images. The
installed PDK at `/foss/pdks/gf180mcuD` remains authoritative for the
exact models and rule decks, and is newer than the published docs.

## Fast line-rejection power stage (editable design)

`schematics/ldo_power_stage.sch` adds a capacitively coupled differential pair that drives the pass array's internal `PG` net. PGOOD and standby switches bypass this path during startup and mode changes. The block is routed in `layout/ldo_power_stage.mag`; the [extracted SPICE model and placement notes](layout/pex/README.md) apply to this block, **not** to the previously delivered slot GDS.

With the revised VIN routing and asymmetric standby driver timing, the schematic passes all 60 ±300 mV / 100 ns VIN steps (16.57 mV worst VOUT deviation, ≤5.55 µs recovery) and all 405 PSRR cases (worst 66.98 dB at 1 kHz and 27.93 dB at 1 MHz). The nominal RUN → STANDBY → RUN transient stays within 1.7807–1.8424 V. Standby IQ peaks at 19.61 µA. Of 1,080 Tian cases, 1,077 passed directly; the three FF/−40 °C/3.0 V/10 mA cases initially found a 1.664 V DC point. Enabling the LDO then applying the load reaches 1.80067 V; initializing the same AC fixtures from that operating point gives 82.83–96.65°. The minimum valid margin overall is 61.89°. See the [routed-stage checks](layout/pex/README.md#verification) for the separate extracted results.

The previous fast-driver revision passed all 270 external 100 mA load steps (1.665–1.959 V). Its separate tight-tolerance pulse stability cross-check did not converge at nominal operating points. Neither is a full-slot signoff.

## Earlier design and submitted GDS: baseline results

Schematic results below use real GF180 MOS/poly/MIM models. The 1.2 V reference
and 1 µA bias are ideal; mismatch, layout parasitics and package models are not
included. Layout checks are listed separately. The severity-ranked review and
freeze disposition is in `results/REVIEW.md`.

| Spec | Test bench | Current result | Status |
|---|---|---|---|
| 3.3 V → 1.8 V, ±3% | `sim/run.py` DC: 45 RUN + 45 STANDBY PVT rows (5 MOS corners × 3 temperatures × 3 supplies) | RUN 1.80040–1.80099 V; STANDBY 1.80358–1.82283 V | **PASS** |
| STANDBY ≤1 mA, IQ ≤20 µA | `sim/run.py` DC | Worst **19.26 µA** including imported bias/reference | **PASS** |
| ≥60° phase margin across PVT/load/capacitance | `sim/run.py` AC: 1,080 Tian two-source cases, 10/100/1000 pF, RUN 0–100 mA, STANDBY 0/1 mA | All valid; worst **62.54°** (`ss`, −40 °C, 3.6 V, 1 nF, STANDBY 0 A) | **PASS** |
| ≤300 mV dropout at 100 mA | `sim/run.py` dropout: 15 PVT rows, VIN 3.3→1.7 V | VOUT 1.80020–1.80042 V at VIN=2.1 V | **PASS** |
| Startup and OFF discharge | `sim/run.py` startup/OFF: 7 cases, no load / 1.8 kΩ / 18 Ω | −7.4 mV to 1.80088 V; 90% discharge <10 µs at 100 pF | **PASS** |
| PGOOD and RUN↔STANDBY↔RUN | `sim/run.py` comparator and mode ramps | PGOOD rising 1.6248 V, falling 1.5341 V; modes 1.7728–1.8419 V | **PASS** |
| RUN 0↔100 mA, 100 ns edges | `sim/check_load_steps.py` exact step from a settled RUN point | 270/270 PVT cases; 1.6805–1.9596 V; recovery ≤0.034 µs | **PASS (provisional 1.62–1.98 V gate)** |
| ≥100 mA enabled on-die load | Extracted load and bias blocks, otherwise schematic LDO | 108.67 mA nominal; 101.19–116.29 mA over 135 PVT/bias points | **PASS (DC corners)**; mismatch not tested |

Except for the on-die load row, load currents above are **external testbench sink current**. In RUN the
on-chip preload is also on: at 0 A external the 45 RUN rows draw
11.64–17.66 mA and regulate to 1.80046–1.80099 V. The preload is the specified
minimum load; true zero internal load is not a specified operating mode.
The exact-step gate (1.62–1.98 V) is wider than ±3%; see the caveat below.

Supporting in-run transient: 10 cases with 10 µs and 100 ns edges; the 100 ns
edge reaches 1.7380–1.8766 V and all cases settle inside ±3%.

## Baseline additional characterization (not in the proposal)

These benches were added from the Razavi LDO review to cover supply rejection,
line disturbance and output noise. They are **not part of the five-item
proposal**, so the limits below are provisional engineering targets.

| Test | Full-PVT result | Provisional gate |
|---|---|---|
| PSRR | 405 cases: 1 kHz 67.6–74.5 dB; 1 MHz 11.9–26.3 dB; 40 dB only to 50.1–239.9 kHz | ≥40 dB @1 kHz and ≥20 dB @1 MHz: **114/405 pass** (light-load 1 MHz fails) |
| Line regulation | 45 DC cases: slope 0.172–0.346 mV/V; max deviation 0.053–0.116 mV | ≤5 mV/V and ≤5 mV: **45/45 pass** |
| Line step | 60 cases, VIN 3.3↔3.0/3.6 V with 100 ns edge: deviation 26.1–132.5 mV; recovery ≤0.69 µs | ≤20 mV and ≤20 µs: **0/60 pass** |
| Output noise | 405 cases: 27.7–34.8 µVrms (10 Hz–100 kHz); 10.6–19.5 nV/√Hz @1 MHz; 286.6–360.3 nV/√Hz @1 kHz | ≤100 µVrms and ≤100 nV/√Hz @1 MHz: **405/405 pass** |

The PSRR and line-step results are the two findings to discuss in the review:
the low-frequency PSRR is strong, but it rolls off to 11.9–26.3 dB at 1 MHz; a
0.3 V, 100 ns input step produces 26.1–132.5 mV of output deviation (recovery
is sub-microsecond). Whether these are acceptable depends on the downstream
domain's supply/noise sensitivity, which the proposal does not specify.

## Historical physical checks (earlier submitted GDS, not the current route)

| Check | Result | Status |
|---|---|---|
| KLayout geometry DRC | **0** markers | **PASS** |
| LVS vs schematic | **92/92 devices, 52/52 nets**, “Circuits match uniquely”, all nine pins | **PASS** |
| PEX | **1829 resistors / 2368 capacitors**, nine pins | **PASS** |
| Magic antenna | **0** markers | **PASS** |
| Integrated harness top | **0 antenna** and the slot adds **no new violations**; the pre-existing harness baseline remains 8,721 | **PASS** (slot delta) |
| Standalone slot KLayout antenna | 25 cell-local markers on EN/VSS when `slot_17.gds` is checked alone | Caveat (top is 0) |
| Stability numerical validation | Aborted on `vstby#branch` “timestep too small”; documented trap/LTE solver limit, not an oscillation | Aborted (known numerical limit) |

## Reproduce the results in one command

Inside the IIC-OSIC container:

```sh
iic-pdk gf180mcuD
./sim/run_all.sh --full --load-steps full --jobs 8
# or
make sim
```

This runs the broad PVT matrix, the full 270-case exact 0↔100 mA / 100 ns
check, PSRR/line/noise, the stability validation, plots, and a small results
bundle. It writes:

- `results/SUMMARY.md` — pass/fail summary
- `results/REVIEW.md` — severity-ranked review and freeze disposition
- `results/manifest.json` — git SHA, model hashes, tool versions, step exits
- `results/run/` — `results.json`, `dc.csv`, `ac.csv`, `dropout.csv`
- `results/load-steps/results.json`, `results/loopgain/results.json`
- `results/psrr/results.json`, `results/line/results.json`, `results/noise/results.json`
- `results/stability/ERROR.txt`
- `results/plots/` — result, loop-gain and schematic plots
- `results/review/` — design-review figure pack (DC/IQ, PM, load step, PSRR, noise, line step, dropout/startup, floorplan); regenerate with `make review`

`make sim-quick` runs the nominal corner. `--no-extra` skips the PSRR/line/noise benches. `make sim-reuse` rebuilds the summary
from an existing run. Add `--load-steps full` to run the 270-case exact-step PVT
matrix. Raw decks/logs remain in ignored `.amp/in/run-all/`.

## Notes

- The high-value resistors use the manufacturable 1 kΩ/sq HRES device
  (`ppolyf_u_1k`) in both schematic and layout; the lengths preserve the
  nominal resistances. The table above is from the post-conversion run.
- The baseline tables do not establish extracted **full-slot** AC/transient/dropout/startup performance. The new power-stage results above use block PEX; neither includes mismatch/Monte Carlo.
- The exact-step 1.62–1.98 V gate is provisional and wider than ±3%. The full
  270-case PVT matrix passes that gate; it does not meet ±3% during the edge.
- The stability validation aborts on the known `vstby#branch` trap/LTE solver
  limit; the 1,080-case AC matrix is clean and is the available stability
  evidence.
- PSRR/line/noise are additional characterization; their provisional gates are
  not proposal requirements. The light-load PSRR and fast line-step results need
  a downstream supply/noise budget before they are treated as pass/fail.
- The extracted load clears 100 mA by only 1.19 mA at SS, −40 °C, VIN=3.0 V
  and IBIAS=0.95 µA. The nominal enable/disable transient holds PGOOD high;
  mismatch, full-chip power routing and self-heating remain pre-tapeout items.
- The earlier submitted layout added no violations to its 8,721-marker
  harness baseline. That comparison does not qualify the current GDS.
- 100 mA on-die operation still needs harness supply/return, package and
  thermal approval (~330 mW at nominal full load).

Detailed test methodology: `sim/README.md`. Layout sign-off: `layout/STATUS.md`.
