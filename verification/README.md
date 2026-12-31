# Slot 17 verification

## Saved results

The [December 12 PVT report](pvt/README.md) covers TT (`typical`), SS, FF, SF and FS, −40/27/125 °C and 3.0/3.3/3.6 V. Its [90 DC sweeps](pvt/dc.csv) and [1,080 AC cases](pvt/ac.csv) passed. The report retains the original numerical stability failure. The [separate stability rerun](stability-rerun.json) used the same four AC cases with the corrected pulse stimulus. All pulses decayed and the worst waveform disagreement was 4.24% (limit <5%). This is not a new full run.

At 27 °C and 3.3 V, the eight-seed pilots passed [40/40 local mismatch](pilot/mismatch/README.md), [8/8 global process](pilot/process/README.md) and [8/8 combined](pilot/combined/README.md) draws. At FF, 125 °C and 3.6 V, [seeds 4, 6 and 8](pilot/hot/mismatch/samples.csv) exceeded 20 µA standby current, peaking at 20.4094 µA. All eight stayed in the DC voltage band. These are paired samples, not a yield estimate.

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
