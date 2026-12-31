# Slot 17 verification

## Saved results

The [December 12 PVT report](pvt/README.md) covers TT (`typical`), SS, FF, SF and FS, −40/27/125 °C and 3.0/3.3/3.6 V. Its [90 DC sweeps](pvt/dc.csv) and [1,080 AC cases](pvt/ac.csv) passed. The report retains the original numerical stability failure. The [separate stability rerun](stability-rerun.json) used the same four AC cases with the corrected pulse stimulus. All pulses decayed and the worst waveform disagreement was 4.24% (limit <5%). This is not a new full run.

At 27 °C and 3.3 V, the eight-seed pilots passed [40/40 local mismatch](pilot/mismatch/README.md), [8/8 global process](pilot/process/README.md) and [8/8 combined](pilot/combined/README.md) draws. At FF, 125 °C and 3.6 V, [seeds 4, 6 and 8](pilot/hot/mismatch/samples.csv) exceeded 20 µA standby current, peaking at 20.4094 µA. All eight stayed in the DC voltage band. These are paired samples, not a yield estimate.

## Extended verification

Run from the repository root inside IIC-OSIC with GF180MCU-D. **`make test-extended` runs only the additions** to the saved baseline. `make test-package` runs `make test`, `make report` and the extensions. It always starts the baseline from scratch. Both commands continue through failing benches and return nonzero on failure.

| Command | Coverage | Report directory |
|---|---|---|
| `make test-pilot` | First condition of each new bench, one targeted seed, two nominal DC seeds | `verification/extended/pilot/` |
| `make test-pvt-extra` | Additional schematic checks below | `verification/extended/full/pvt/` |
| `make test-mc-targeted` | 100 local mismatch seeds each at six PM and six PSRR points; 30 each at two load steps | `verification/extended/full/mc/` |
| `make test-mc-full SAMPLES=300` | 18,900 paired DC draws across 63 conditions | `verification/mc/` |

The [deterministic pilot](extended/pilot/pvt/README.md) flags [load code 0x1](extended/pilot/pvt/codes.csv) at TT, −40 °C, 3.0 V: VOUT ≈1.54 V and PGOOD low in the DC solution. The [targeted mismatch pilot](extended/pilot/mc/README.md) is a smoke test, not a yield measurement.

The [three-seed PSRR resume check](extended/psrr-resume-check/mc-psrr.csv) passed 16 of 18 cases. At SS, 125 °C, 3.0 V and zero external load, mismatch seed 3 missed the 20 dB limit at 1 MHz with both 1 nF (19.809 dB) and 100 pF (19.987 dB). These are two conditions for the same seed. The full sweep has not run.

**Resume:** repeat `make test-extended` in the same checkout. Completed cases, including electrical failures, are saved individually under `.amp/in/extended/` and `.amp/in/mc/`. Simulator errors and interrupted cases run again. Changes to the simulation sources, netlist, PDK inputs or ngspice version invalidate the corresponding cache. The CSVs are review evidence, not a replacement for this local cache.

Keep `FIRST_SEED=1` and increase `DC_SAMPLES` (300), `SAMPLES` (100 for PM/PSRR) or `STEP_SAMPLES` (30) to extend the package. For example, `make test-extended DC_SAMPLES=500` adds seeds 301–500 after a completed default run. Reports include only the requested range. `EXT_FLAGS=--force` and `MC_FLAGS=--force` bypass the extra and DC caches respectively. Use `JOBS=4` to limit concurrency.

### Deterministic coverage beyond the baseline

- All 45 PVT points: startup/OFF at nominal 0/1/100 mA resistive loads, 1 mA mode transitions, PGOOD ramps and 19 programmable-load settings. Bias for the bank is 0.95 µA at SS, 1.05 µA at FF and 1 µA elsewhere. Voltage and PGOOD arrays list codes 0–15 followed by standby, disabled and OFF.
- PSRR and noise add 10 µA, 100 µA and 10 mA at 10/100/1000 pF. VIN pulses add 10 and 1000 pF to the baseline 100 pF bench.
- The 90 extra 1 nF load steps are characterization only. `OUTSIDE_WINDOW` records an excursion or slow recovery without changing the 10/100/300 pF acceptance gate. Invalid stimuli, initial conditions and simulation errors still fail.

### Targeted local mismatch

The [case list](../sim/check_extended.py) uses the saved PVT extrema. PM covers five low-margin standby points and the worst RUN point at 1 nF and zero external load. Both Tian excitations use the same seed and must agree on the operating point. PSRR samples hot SS/FS at light load. The 100 ns load steps use SS, 125 °C, 3.0 V: 10 pF falling and 300 pF rising. The global process and combined draws remain separate DC screens. No statistical bench uses the extracted slot.

## Run deterministic checks

Run `make help` from the repository root in IIC-OSIC with GF180MCU-D. Bare `make` also shows help. The [electrical specification](../SPEC.md) defines the limits and [bench notes](../sim/README.md) describe each measurement.

| Command | What it does |
|---|---|
| `make test JOBS=8` | Runs the full suite. Read `results/SUMMARY.md` for the verdict, plots and detailed measurements. |
| `make test-quick` | Runs the smaller suite in `results/quick/`. A successful subset is still partial coverage. |
| `make report` | Reads `results/` and writes the margin table, per-corner CSVs and original manifest under `verification/performance/`. No simulation. |
| `make report RESULTS=results/quick REPORT=results/quick/report` | Exports a quick report separately. |
| `make verify-layout` | Checks the delivered GDS checksum against [physical verification](../layout/STATUS.md) and prints its hierarchy. Does not rerun DRC, LVS or extraction. |

For individual checks use `make test-dc`, `test-stability`, `test-transient` (exact load steps), `test-line`, `test-psrr`, `test-noise` or `test-load` (programmable bank). These run independently under `.amp/in/benches/` or print to the terminal. They never update the suite report. Use the suite for startup, OFF, mode changes and PGOOD.

`make test` is the acceptance check. `make report` can also export a failed run. It checks input hashes and preserves the run date, revision, tool versions and bench exit codes. Older bundles without a recorded verdict cannot earn a new PASS. Only hot-corner PSRR uses the [saved slot RC extraction](../layout/pex/slot_17_rc.md).

## Run the statistical DC screen

| Command | Conditions at 100 seeds each |
|---|---|
| `make test-mismatch` | Local mismatch at TT, SS, FF, SF and FS. Passive corners follow TT/SS/FF and stay typical at SF/FS. |
| `make test-process` | Global variation only, using the GF180 statistical MOS, resistor and MIM sections. |
| `make test-combined` | Statistical sections with global and local variation enabled together. |
| `make test-mc` | All three screens at 27 °C and 3.3 V (700 draws). |
| `make test-mc-full` | All three at every combination of −40/27/125 °C and 3.0/3.3/3.6 V (6,300 draws). |

Each draw uses one schematic circuit for both 101-point load sweeps: RUN 0–100 mA and standby 0–1 mA. Both must stay within 1.746–1.854 V; standby IQ including bias and reference must stay ≤20 µA. This does not sample AC, transient, noise, PSRR or extracted behavior. A failed limit or simulation error returns nonzero. The aggregate targets continue through all three modes.

Seeds start at `FIRST_SEED=1` and repeat across conditions. Increase `SAMPLES` to extend a run. Matching completed draws under `.amp/in/mc/` are reused, including limit failures. `MC_FLAGS=--force` bypasses the cache. Each invocation replaces the selected modes' Markdown, per-seed CSV and manifest under `verification/mc/`. Use `MC_OUT` for a separate pilot or replay. Raw decks, logs and traces stay local.

```sh
make test-mc SAMPLES=8 MC_OUT=results/pilot
make test-mismatch SAMPLES=8 MC_FLAGS="--corners ff --temps 125 --volts 3.6" MC_OUT=results/hot
```
