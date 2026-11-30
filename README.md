# Chipalooza Challenge #3 — 1.8 V, 100 mA LDO (GF180MCU-D, slot 17)

Single-slot LDO submitted to **Chipalooza Challenge #3** (wafer.space,
GF180MCU-D). The delivered layout is `gds/slot_17.gds` (top cell `slot_17`,
1274.27 × 412.71 µm).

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
  zero (400 Ω in RUN, 18 kΩ in STANDBY), soft-start, sequenced startup,
  PGOOD and an on-die 0–100 mA NMOS mirror load.
- GF180MCU-D poly resistors and MIM capacitors; full-custom analog layout, no
  Verilog. The on-die load is self-sequenced after PGOOD and forced off in
  STANDBY/OFF.
- RUN: `EN=1, STBY=0`; STANDBY: `EN=1, STBY=1`; OFF: `EN=0`.

## Specification tests and current status

Schematic results below use real GF180 MOS/poly/MIM models. The 1.2 V reference
and 1 µA bias are ideal; mismatch, layout parasitics and package models are not
included. Layout checks are listed separately.

| Spec | Test bench | Current result | Status |
|---|---|---|---|
| 3.3 V → 1.8 V, ±3% | `sim/run.py` DC: 45 RUN + 45 STANDBY PVT rows (5 MOS corners × 3 temperatures × 3 supplies) | RUN 1.80030–1.80090 V; STANDBY 1.80348–1.82261 V | **PASS** |
| STANDBY ≤1 mA, IQ ≤20 µA | `sim/run.py` DC | Worst **19.42 µA** including imported bias/reference | **PASS** |
| ≥60° phase margin across PVT/load/capacitance | `sim/run.py` AC: 1,080 Tian two-source cases, 10/100/1000 pF, RUN 0–100 mA, STANDBY 0/1 mA | All valid; worst **62.37°** (`ss`, −40 °C, 3.6 V, 1 nF, STANDBY 0 A) | **PASS** |
| ≤300 mV dropout at 100 mA | `sim/run.py` dropout: 15 PVT rows, VIN 3.3→1.7 V | VOUT 1.80012–1.80033 V at VIN=2.1 V | **PASS** |
| Startup and OFF discharge | `sim/run.py` startup/OFF: 7 cases, no load / 1.8 kΩ / 18 Ω | −1.4 mV to 1.80078 V; 90% discharge <10 µs at 100 pF | **PASS** |
| PGOOD and RUN↔STANDBY↔RUN | `sim/run.py` comparator and mode ramps | PGOOD rising 1.6248 V, falling 1.5342 V; modes 1.7729–1.8327 V | **PASS** |
| RUN 0↔100 mA, 100 ns edges | `sim/check_load_steps.py` exact step from a settled RUN point | Up: 1.7341–1.8086 V; down: 1.7912–1.8817 V; recovery ≤0.01 µs | **PASS (nominal)**; full 270-case PVT **PENDING** |
| 0–100 mA on-die load | Internal NMOS mirror load | 97.2 mA at VREF=1.2 V; `LDENB` disables it | **PASS** (97.2 mA internal; 100 mA external benches) |

Supporting in-run transient: 10 cases with 10 µs and 100 ns edges; the 100 ns
edge reaches 1.7362–1.8766 V and all cases settle inside ±3%.

## Delivery and physical checks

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
./sim/run_all.sh --full --jobs 8
# or
make sim
```

This runs the broad PVT matrix, the nominal exact 0↔100 mA / 100 ns check, the
stability validation, plots, and a small results bundle. It writes:

- `results/SUMMARY.md` — pass/fail summary
- `results/manifest.json` — git SHA, model hashes, tool versions, step exits
- `results/run/` — `results.json`, `dc.csv`, `ac.csv`, `dropout.csv`
- `results/load-steps/results.json`, `results/loopgain/results.json`
- `results/stability/ERROR.txt`
- `results/plots/` — result, loop-gain and schematic plots

`make sim-quick` runs the nominal corner. `make sim-reuse` rebuilds the summary
from an existing run. Add `--load-steps full` to run the 270-case exact-step PVT
matrix. Raw decks/logs remain in ignored `.amp/in/run-all/`.

## Notes

- The characterization is **schematic-level**. The extracted PEX netlist exists
  but has not been run through AC/transient/dropout/startup simulations.
- The full 270-case exact-step PVT matrix is pending; the nominal case passes.
- The stability validation aborts on the known `vstby#branch` trap/LTE solver
  limit; the 1,080-case AC matrix is clean.
- The harness top still contains its pre-existing frame/slot10 failures
  (8,721 violations); the slot itself adds none.
- 100 mA on-die operation still needs harness supply/return, package and
  thermal approval (~330 mW at nominal full load).

Detailed test methodology: `sim/README.md`. Layout sign-off: `layout/STATUS.md`.
