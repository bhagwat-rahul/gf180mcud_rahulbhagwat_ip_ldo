# Chipalooza 3 · Slot 17 · GF180MCU-D LDO

The harness imports [gds/slot_17.gds](gds/slot_17.gds), a hierarchical 1274.27 × 412.71 µm design with top cell `slot_17`. The editable [Xschem design](schematics/ldo_top.sch) and [Magic slot](layout/slot_17.mag) match by LVS, including GDS readback. This is a design-review candidate, not a qualified 100 mA continuous regulator in the harness.

## Operation

A PMOS pass bank regulates nominal 3.3 V to 1.8 V. The error amplifier compares divided VOUT with an external 1.2 V reference and drives the pass gate. A capacitive feedforward path in the power stage responds to fast VIN changes. The harness supplies a nominal 1 µA bias.

`EN=0` turns the regulator off and discharges VOUT. With `EN=1`, `STBY=0` selects RUN and `STBY=1` selects low-current standby. In RUN the internal test load can turn on after `PGOOD` when `LDENB=0`; the preload reduces as the test load takes over. The VOUT pad is for sensing or light loading, not delivering 100 mA off-chip.

## Verified operating points and open limits

| Check | Current evidence |
|---|---|
| Schematic DC regulation and standby current | RUN 1.8004–1.8011 V at 0–100 mA external; standby 1.8036–1.8228 V at 0–1 mA. Both meet ±3%. Worst standby IQ 19.61 µA (limit 20 µA). |
| Schematic PSRR and output noise | Worst rejection 67.64 dB at 1 kHz and 20.70 dB at 1 MHz (targets 40/20 dB). Worst integrated noise 34.95 µVrms or less, 10 Hz–100 kHz (limit 100 µVrms). |
| Phase margin | Worst schematic standby point 59.83° versus 60° required. Loaded SS / −40 °C / 100 pF full-slot extraction: 97.84° PM, 2.22 dB gain margin. This is not full extracted PVT coverage. |
| VIN step, 300 mV in 100 ns | Worst schematic excursion 36.38 mV: within a proposed 40 mV limit, but 20 of 60 cases miss the existing 20 mV gate. Extracted TT: 19.28 mV; hot FF: 25.91 mV at 1 mA / 100 pF. |
| Hot continuous load | The measured 125.62 mA total draw exceeds the unchanged harness ground-return capacity (85.2 mA upper bound before margin). Schematic load capability is not an EM rating. |

See [slot geometry, pin mapping and current limits](layout/STATUS.md) and [extracted test conditions](layout/pex/slot_17_rc.md) for the physical checks and their scope.

## Run the schematic tests

From the repository root in the IIC-OSIC tools container with the GF180MCU-D PDK installed:

```sh
make sim
```

This regenerates local characterization data, plots and a pass/fail summary. A nonzero exit means at least one check failed; it does not suppress the measurements. See [bench coverage](sim/README.md) for the difference between schematic characterization and physical verification.
