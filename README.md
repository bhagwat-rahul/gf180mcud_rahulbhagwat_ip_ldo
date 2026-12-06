# Chipalooza 3 · Slot 17 · GF180MCU-D LDO

The harness imports [gds/slot_17.gds](gds/slot_17.gds), a hierarchical 1274.27 × 412.71 µm design with top cell `slot_17`. The [slot schematic](schematics/slot_17.sch) wraps the [LDO core](schematics/ldo_top.sch) and ties off the eleven unused digital outputs. It matches the [Magic slot](layout/slot_17.mag) by LVS, including GDS readback. Passing design review does not qualify 100 mA continuous operation in the harness.

## Operation

A PMOS pass bank regulates nominal 3.3 V to 1.8 V. The error amplifier compares divided VOUT with an external 1.2 V reference and drives the pass gate. A capacitive feedforward path in the power stage responds to fast VIN changes. The harness supplies a nominal 1 µA bias.

`EN=0` turns the regulator off and discharges VOUT. With `EN=1`, `STBY=0` selects RUN and `STBY=1` selects low-current standby. In RUN the internal test load can turn on after `PGOOD` when `LDENB=0`; the preload reduces as the test load takes over. The VOUT pad is for sensing or light loading, not delivering 100 mA off-chip.

Set `dig_in[15:12]` **while the load is disabled** (`LDENB=1`, `dig_in[8]`). Bit 12 is the LSB. Then clear `LDENB` to apply the selected current. There are 16 active settings: `0x0` selects 1/16 of the mirror, `0x7` selects half, and `0xF` selects full scale. At nominal extracted DC these draw **7.85, 58.24 and 110.54 mA** from VOUT, respectively. Zero is not off. The steps are monotonic, not calibrated; changing several bits while enabled is not specified to be glitch-free.

## Specification

[SPEC.md](SPEC.md) lists the targets, test conditions and measured pass/fail status. It separates schematic results from extracted-slot checks and the harness continuous-current limit.

## Run the schematic tests

From the repository root in the IIC-OSIC tools container with the GF180MCU-D PDK installed:

```sh
make sim
```

This regenerates local characterization data, plots and a pass/fail summary. A nonzero exit means at least one check failed; it does not suppress the measurements. See [bench coverage](sim/README.md) for the difference between schematic characterization and physical verification.
