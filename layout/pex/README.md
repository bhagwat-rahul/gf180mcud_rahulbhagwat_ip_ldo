# Power-stage RC model

`ldo_power_stage_rc.spice` is the flattened GF180MCU-D RC extraction of
`../ldo_power_stage.mag`. Include it alongside the GF180 `nfet_03v3`,
`pfet_03v3`, resistor and MIM models. Its pin order matches the nine-pin
power-stage schematic; only the subcircuit name has an `_rc` suffix:

```spice
.include /path/to/layout/pex/ldo_power_stage_rc.spice
XPWR VIN VSS EN ENB GATE VOUT PB STBY PGOOD ldo_power_stage_rc
```

`GATE` is the error-amplifier port; `PG` is the **internal** pass-array gate.
Do not short them in the instantiating circuit. The pass array retains its
401 distributed diffusion pickups and interleaved VIN/VOUT rails. Its dense
6×8 and 20×8 VIA3/VIA4 grids use 0.64 µm pitch without reducing the cut
counts. Each matched input and PMOS mirror uses four eight-finger groups
in A–B–B–A order, outside the MIM plates.

M5 now feeds each mirror bank and the VIN-sensing capacitor directly. A separate M5–M3 strap feeds the sequencer under its MIM capacitor. This reduces the extracted VIN resistance to the enable PMOS from 125 Ω to 3 Ω. On standby entry, the diode-connected `Xseqasym` (4/0.5 µm) charges `SD` from `STBY`, turning the fast-driver bias off promptly. On exit the diode is off, so `XseqRst` discharges `XseqCst` (44.721 µm square, about 4 pF) before the fast driver takes over. Both bypass PMOS devices remain 10/0.28 µm.

## Fit in slot 17

In slot-local micrometres, the checked placement maps the stage to
`(880.35 + x, 120.20 − y)` and the existing load to `(884.00 + x, 126.84 + y)`.
The large sequencer capacitor occupies the free corner above the load mirror;
the two **bounding boxes intentionally overlap**, but the GDS shapes do not.
The stage bounding box is `(874.88, 2.90)–(1273.60, 296.40)` µm:
398.72 × 293.50 µm, or 117,024.32 µm². Its projected union of mask polygons
occupies 54,121.68 µm². This is a placement trial, not an assembled or wired
slot. Full-chip fill must use the actual assembly rather than the rectangular
macro bounding box, which includes space occupied by the load.

## Verification before resizing the two sensing capacitors

The current stage extraction (`711a9b0f1a32d19815aa694771e437811c402040e71b3b5d4c7eb1d0ee208ce5`) uses 25.24 µm square plates for `ffCsp` and `ffCsm`. The block results below used their previous dimensions. See the [full-slot measurements](slot_17_rc.md) for the capacitor ECO.

| Check | Result |
|---|---|
| Reopened Magic `drc(full)`, stage / stage + load placement | 0 / 0 |
| Magic antenna; standalone stage GDS write feedback | 0; 0 |
| Standalone GF180MCU-D KLayout antenna | 0 |
| Flat Netgen LVS vs. power stage exported from the editable Xschem hierarchy | Unique match; 33 devices after combination, 23 nets, nine matching pins |
| Netgen LVS after collapsing extracted interconnect resistance, retaining physical devices | Unique match; all nine pins remain distinct |
| ngspice-47 block RC in the LDO | 60/60 VIN transients pass. At SS, 125 °C and zero external load the standard bench peaks at 19.36 mV (20 mV limit). Not a full-slot simulation. |
| Standalone KLayout **full** deck including fill/density | **9 remaining:** `DCF.1a` ×3, `DCF.1b`, `M1.4`, `M2.4`, `M3.4`, `M4.4`, `PL.8`. No non-fill/density violations. Apply fill and rerun in the assembled slot. |

The model contains 511 MOS instances, 111 physical resistor segments, seven
MIM capacitors, 21,120 interconnect resistors and 7,870 extracted capacitors.
The `res:drive_*@` labels are unique Magic extraction attributes, **not**
external pins. They enable resistance extraction on gate/passive-only nets,
including BP/BM/GD/SD and the folded resistor stitches.

From the repository root inside iic-osic-tools, compare the worst corner with and without `--power-stage-pex` (use separate output directories):

```sh
python3 sim/check_line.py --full --power-stage-pex --corners ss --temps 125 \
  --loads 0 --jobs 2 --out .amp/in/line-ss125-pex
```

The line bench starts at 3.3 V, ramps VIN up or down by 300 mV in 100 ns, holds, then returns to 3.3 V. The 20 mV peak-deviation limit is a transient engineering target, distinct from ±3% DC output accuracy. The assembled circuit here is the schematic LDO with **only the power stage replaced by its unreduced RC extraction** (SHA-256 `ac0e03510cfe31da9ec1c79e81d4067c4302eea04874bda625d87a333da4bf4c`).

The 60-case sweep covers five process corners × −40/27/125 °C × 0/100 mA external load × both VIN directions. With 2 ns edge resolution, the previous stage passed 50/60 (worst 22.18 mV); the revised stage passes 60/60 (worst 18.84 mV). All cases recover to within 1 mV in ≤5.99 µs, against 20 µs allowed. The unchanged `sim/check_line.py` bench at the worst point (SS/125 °C, 0 mA) gives 19.36 mV down-and-return and 18.83 mV up-and-return. The larger of these leaves **0.64 mV margin**, before slot/pad/package parasitics.

The extracted spot checks also passed: 1.80016 V at VIN=2.1 V/100 mA (SS/27 °C), 19.54 µA in standby (FF/125 °C/3.6 V), 61.67° phase margin at the limiting schematic corner (SS/−40 °C/3.6 V/1 nF, standby, 0 mA), and 68.86/27.76 dB PSRR at 1 kHz/1 MHz (FS/125 °C/3.0 V/1 nF, 0 mA). Two exact 0↔100 mA/100 ns load steps at SS/125 °C/3.0 V remain within 1.6623–1.9616 V. These are spot checks, not full-slot regressions.

For standby, the prior extraction dipped to 1.72337 V entering standby (1.746 V minimum). The revised stage stays within **1.78069–1.84247 V** over the 1 ms `modes` waveform, including the 400 µs between the standby edges; it finishes at 1.80067 V (TT/27 °C, 3.3 V, 1 mA, 100 pF, 1 µs control edge, 20 ns transient timestep). Independent 5 ns checks from settled RUN and STANDBY operating points give 1.78069–1.83402 V on entry and 1.78745–1.84251 V on exit.

To regenerate, run from an empty, writable directory inside iic-osic-tools
with `repo` set to this repository's absolute path:

```sh
magic -dnull -noconsole -rcfile "$repo/layout/.magicrc" \
  "$repo/layout/pex/extract_power_stage.tcl"
```

Magic 8.3.685 extracts resistance on 127 physical nets, without network
simplification, and uses a 0.01 fF capacitance threshold. Internal parasitic
node numbering can vary between runs.
