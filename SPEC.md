# Slot 17 LDO specification and verification status

**Disposition: design-review candidate, not cleared for continuous 100 mA operation in the harness.** The measured schematic phase margins and VIN steps meet the revised limits on the revision tested. The hot harness ground returns cannot carry the full-scale on-chip load continuously. A pass below applies only to the stated test and conditions; it is not a silicon rating.

## Operating conditions

The GF180MCU-D regulator targets **3.3 V in, 1.8 V out** with a 1.2 V reference and 1 µA sourced bias. `EN=1, STBY=0` selects RUN; `EN=1, STBY=1` selects standby; `EN=0` disables the regulator and discharges VOUT. The internal test load is enabled only in RUN after PGOOD with `LDENB=0`.

The full schematic PVT grid is TT/FF/SS/FS/SF × −40/27/125 °C × VIN 3.0/3.3/3.6 V. Reference and bias are ideal. In the regulator benches the internal test array is disabled: **load means external testbench sink current**. Zero external load still includes the RUN preload. The physical VOUT pad is for sensing or light loads, not a 100 mA external sink.

## Schematic targets and measured status

The full-grid figures below predate the programmable load. The new load-code DC checks are reported separately below. The supplementary closed-loop pulse bench also encountered ngspice timestep failures on the programmable revision; it has not established pulse stability.

| Check | Acceptance limit | Conditions and measured result | Status |
|---|---|---|---|
| DC output | 1.8 V ±3% (1.746–1.854 V) | 45 PVT points per mode. RUN, 0–100 mA: 1.80040–1.80109 V. Standby, 0–1 mA: 1.80358–1.82281 V. | **PASS** |
| Standby quiescent current | ≤20 µA | Same standby grid; supply draw less external load, including imported bias and reference. Worst 19.61 µA. | **PASS** |
| Dropout at 100 mA | Within DC band at VIN = 2.1 V (300 mV nominal headroom) | VIN swept down at five process corners and three temperatures; VOUT at 2.1 V was 1.80016–1.80040 V. | **PASS** |
| Outer-loop phase margin | ≥55° | Two-source Tian AC, RUN and standby, 10/100/1000 pF. 1,080/1,080 pass. Worst: **59.83°**, standby, SS, −40 °C, 3.6 V, 1 nF, zero external load. | **PASS** |
| Exact load step (provisional) | Stay within 1.62–1.98 V; recover to DC band within 20 µs | Settled RUN, 0↔100 mA, 100 ns edges, TT/27 °C/3.3 V/100 pF. Both directions pass: 1.71725–1.88853 V, recovery ≤0.007 µs. | **PASS, nominal only** |
| Startup and OFF | Settle in DC band; on disable, fall below 0.18 V in <10 µs and finish below 10 mV with PGOOD low | Seven selected startup/discharge cases; extrema −7.5 mV and 1.80375 V. | **PASS, tested cases** |
| Mode switching and PGOOD | Stay in DC band during mode change; PGOOD rising threshold 1.59–1.65 V, falling 1.50–1.56 V (VOUT-equivalent) | Nominal RUN→standby→RUN at 1 mA: 1.7777–1.8457 V. Separate comparator ramp: 1.6248 V rising, 1.5341 V falling. | **PASS, nominal only** |
| DC line regulation (provisional) | Slope ≤5 mV/V and deviation ≤5 mV | 45 VIN sweeps; worst 0.352 mV/V and 0.118 mV. | **PASS** |
| Fast VIN step | Peak VOUT excursion ≤40 mV; recover to within 1 mV of baseline in ≤20 µs | 300 mV VIN step in 100 ns, 0 and 100 mA, five corners, three temperatures, both directions. **60/60 pass**. Worst excursion **36.38 mV**, FS/125 °C, zero external load, falling VIN. Worst recovery 4.32 µs. | **PASS** |
| Supply rejection (provisional) | ≥40 dB at 1 kHz; ≥20 dB at 1 MHz | 405 PVT/load/capacitance cases; minima 67.64 and 20.70 dB, respectively. | **PASS** |
| Output noise (provisional) | ≤100 µVrms over 10 Hz–100 kHz; ≤100 nV/√Hz at 1 MHz | 405 cases; worst integrated noise 34.94 µVrms, worst spot noise about 18.4 nV/√Hz. | **PASS** |

The revised 40 mV and 55° limits change acceptance, not circuit performance. The current extracted slot has not been verified across the full PVT matrix for either limit. The supplementary closed-loop pulse stability check has no completed result.

## Extracted slot and harness limits

| Check | Conditions and result | Status |
|---|---|---|
| Loaded phase margin and handoff | Before the programmable-load ECO, full-slot RC, array enabled, SS/−40 °C/3.0 V/0.95 µA/100 pF: 97.84° PM, 2.22 dB gain margin. At the same corner the 22 µs handoff stayed within 1.649–1.914 V and PGOOD stayed high. | **PASS at this earlier point**; not requalified at every load code |
| Fast VIN step | Before the programmable-load ECO, full-slot RC, internal array disabled, 1 mA external, 100 pF: TT/27 °C 19.28 mV; FF/125 °C 25.91 mV. Both recovered within 4 µs. A separate, shorter cold SS rising-edge check reached 22.50 mV. | **PASS at earlier TT/FF points**; SS excursion within limit over observed window only |
| Internal test load: 16 monotonic active codes plus off; ≥100 mA at full scale | Current full-slot distributed RC, no external load: cold SS 7.38–103.06 mA, nominal TT 7.86–110.76 mA, hot FF 8.33–118.38 mA. All enabled codes regulated within ±3%; disabled bank leakage <0.4 µA. | **PASS at three DC operating points**; not a calibrated DAC or a continuous harness rating |
| Continuous current through the harness | Current full-slot RC, code `0xF`, FF/125 °C/3.6 V/1.05 µA: VIN draw 125.75 mA; east/west VSS carried 87.06/38.70 mA against width limits of 45.00/40.20 mA. Even perfect sharing gives at most 85.20 mA **total return**, before margin. | **FAIL for continuous 100 mA**; no lower continuous load rating established |
| Physical verification of the hierarchical GDS | Magic full DRC and antenna: zero markers. Native and GDS-readback LVS match all 24 ports, including the four load-select inputs and eleven resistor-isolated output ties. KLayout prefill deck: 23 markers, none antenna. Final die-level fill and surrounding-harness crop not rechecked on this ECO. | **PASS LVS and Magic checks; final DRC open** |

Run `make sim` in the IIC-OSIC container to reproduce the **schematic** tests. It does not rerun extraction, physical verification or harness EM. See [bench coverage](sim/README.md), [full-slot RC measurements by revision](layout/pex/slot_17_rc.md), and [GDS identity, physical checks and return-path limits](layout/STATUS.md). These checks do not qualify mismatch, package losses or self-heating.
