# Slot 17 routed candidate — not cleared for tapeout

Open `slot_17.mag` in this directory with its `.magicrc`. The prefill GDS is
`../gds/slot_17.gds`, the file used by the harness.
SHA-256: `895ff7fcce1a0da2e1553e6bc6bd1245f910b447cf20f0cecc5020a11122ea8d`.
The stream has 86 cells, one top (`slot_17`), 22 direct instances and a
1274.270 × 412.710 µm bounding box. Only extraction/check copies were flattened.

The `rahul_tinyeda` cell draws “Rahul • TinyEDA” in isolated M5 at the upper
right (1024.75–1259.25 µm × 392.25–409.25 µm). This is the only geometry added since
the [RC measurements](pex/slot_17_rc.md). Extraction predates the artwork.

**Design-review candidate, not cleared for tapeout:** a 5 µm M5 strap connects
the amplifier GATE directly to the startup compensation plates. At full load
and SS / −40 °C / 100 pF, both VIN round trips now stay within 18 mV of the
initial output. The hot DC return limit remains open.
See [full-slot results](pex/slot_17_rc.md) for the test conditions and coverage.

## Connections and checks

| LDO net | Harness landing |
|---|---|
| VIN | East switched `vdd_3v3` |
| VSS | East `vss_3v3` and west `vss3v3` |
| VOUT | West `s17_an[0]` (sense/light external load; not a 100 mA output pad) |
| VREF / IBIAS | `analog_bus0` / `ibias0` |
| EN / STBY / LDENB | `dig_in[0]` / `[4]` / `[8]` |
| LSEL0 … LSEL3 | `dig_in[12]` … `[15]`, least to most significant |
| PGOOD | `dig_out[0]` |
| Unused digital outputs | `dig_out[1]` through `[11]`, each tied to 3.3 V-domain VSS through its own 0.50 × 0.28 µm M3 resistor (`rm3`) |

The pass array and internal load share a distributed VOUT bus. The mirror
reference has a separate VIN feed. The bias and feedback divider pick up
ground from the west return rather than through the preload branch.

| Check on this revision | Result |
|---|---|
| Native Magic `drc(full)` / stream feedback / antenna | 0 / 0 / 0 |
| Netgen vs [slot schematic](../schematics/slot_17.sch) | Native and stock Magic readback of the delivered GDS: unique, 160 combined devices, 93 nets, 24 matching pins, including the eleven `rm3` output ties. |
| GF180-D KLayout full slot deck, prefill | 23 markers: `DCF.1a` ×21, `DCF.1b` ×1, `PL.8` ×1; no other markers, including antenna |
| Dummy fill and surrounding-harness crop | Not rerun on this ECO. Final fill is applied at die level. |
| Native distributed PEX | All 16 codes were monotonic at cold SS, nominal TT and hot FF. See [VIN-step and phase-margin coverage](pex/slot_17_rc.md). |

To regenerate the hierarchical stream, open `slot_17.mag` from `layout/` in
Magic and use `gds write /tmp/slot-raw.gds` **before any flatten command**.
Run `python scripts/clip_slot_pin_annotations.py /tmp/slot-raw.gds /tmp/slot_17.gds`
from the project root in the IIC container. This clips M1 pin annotation
boundaries to actual M1: the stock Magic GDS reader interprets unsupported
parts of these annotations as conducting metal. It also supplies the RESDEF marker required for stock Magic to read the M3 tie resistors back as devices. For RC extraction, run
`magic -dnull -noconsole -rcfile "$repo/layout/.magicrc" "$repo/layout/pex/extract_slot.tcl"`
from an empty writable directory with `repo` set to the repository root.

## The 125 °C supply interface is the limiting geometry

Pre-capacitor-ECO full-slot extracted DC, internal load enabled, external pad unloaded, ideal
VIN, voltage reference and both external grounds; no package or switch:

| Point | VOUT | Internal array | VIN drawn | East / west VSS return |
|---|---:|---:|---:|---:|
| TT, 27 °C, 3.3 V, 1 µA | 1.79515 V | 110.64 mA | 116.86 mA | 80.99 / 35.87 mA |
| FF, 125 °C, 3.6 V, 1.05 µA | 1.79499 V | 118.24 mA | 125.62 mA | 86.96 / 38.66 mA |
| SS, −40 °C, 3.0 V, 0.95 µA | 1.79544 V | 102.97 mA | 108.28 mA | 75.11 / 33.17 mA |

Before the separate reference return, TT gave 147 mV at the bias source,
318 mA in the load array and 1.72953 V at VOUT. The Kelvin return corrected
the offset between the bias reference and load sources. These are three
PGOOD-high operating points, not startup, transient or full-PVT qualification.
See [the extracted model and test conditions](pex/slot_17_rc.md).

GF180 reliability manual Tables 14.3–14.4 give 125 °C unidirectional limits
of 1.50 mA/µm on 11 kÅ M5, 0.67 mA/µm on lower metals, and 0.18 mA/cut.
Across the actual east slot boundary, switched VIN is 87.335 µm of M5 and
east VSS is 30.000 µm. Their nominal upper bounds are **131.00 and 45.00 mA**,
before crowding or margin. VIN clears by 5.38 mA; east VSS exceeds its limit by 41.96 mA. Extra cuts inside the
slot do not widen those harness conductors. The preload's narrowest parallel
drain collection totals 30.08 µm of M4 (20.15 mA by width); that is a geometry
check, not a guarantee of equal current in every contact or branch.

The independent GDS metal/via mesh (`scripts/check_slot_rail_ir.py`) injects
118.244 mA in the load and 4.432 mA in the keep resistor; it excludes the
remaining bias currents. With 1 µm / 2 µm grid spacing, the east return is
83.54 / 85.65 mA. Maximum VIN drop to the pass bank is 38.25 / 32.00 mV;
maximum VSS rise at the load bank is 32.04 / 23.95 mV. These are resolution-
dependent estimates, not converged maxima. The mesh excludes package, harness
switch, diffusion/contact resistance and self-heating. Both mesh resolutions
independently flag the east return overload.

**Rebalancing to west cannot close hot DC EM.** From the west `vss3v3` landing,
`vert_power_connect_11` drops to the VSS entrance of pad 72 (`pad_vss3v3_5`).
In the bare harness stream, the stack has 336 cuts per level (60.48 mA/level).
At die x = 375.900 µm the connected metal cross-section is M2 only: two 9.50 µm
and four 10.25 µm fingers, 60.00 µm total. This limits west to **40.20 mA**
before crowding. The pad and shared ring are downstream of this section. East
plus west can carry **at most 85.20 mA** continuous at 125 °C; hot FF needs
125.62 mA. This is an exclusion bound, not an approved operating current. Even
perfect sharing cannot qualify a 100 mA DC load on those two returns. Do not
tie in the independent 5 V domain or assume a pulsed-current allowance.
