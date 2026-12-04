# Slot 17 routed candidate — not cleared for tapeout

Open `slot_17.mag` in this directory with its `.magicrc`. The prefill GDS is
`../gds/slot17.gds`; `../gds/slot_17.gds` is the harness-compatible link.
SHA-256: `8a1b54040728f72d9e32659b78212e9a7f8292554a895153eef775a7c93b795b`.
The stream has 84 cells, one top (`slot_17`), 21 direct instances and a
1274.270 × 412.710 µm bounding box. Only extraction/check copies were flattened.

**Two electrical blockers:** east VSS exceeds its hot DC rating, and the
loaded cold-SS outer loop misses 60° phase margin at 100 pF. The previous
extracted slot also failed this stability check. See [full-slot results](pex/slot_17_rc.md).

## Connections and checks

| LDO net | Harness landing |
|---|---|
| VIN | East switched `vdd_3v3` |
| VSS | East `vss_3v3` and west `vss3v3` |
| VOUT | West `s17_an[0]` (sense/light external load; not a 100 mA output pad) |
| VREF / IBIAS | `analog_bus0` / `ibias0` |
| EN / STBY / LDENB | `dig_in[0]` / `[4]` / `[8]` |
| PGOOD | `dig_out[0]` |

The pass array and internal load share a distributed VOUT bus. The mirror
reference has a separate VIN feed. The bias and feedback divider pick up
ground from the west return rather than through the preload branch.

| Check on this revision | Result |
|---|---|
| Native Magic `drc(full)` / stream feedback / antenna | 0 / 0 / 0 |
| Netgen vs editable schematic | Native and stock Magic readback of the delivered GDS: unique, 129 combined devices, 70 nets, nine matching pins |
| GF180-D KLayout full slot deck, prefill | 23 markers: `DCF.1a` ×21, `DCF.1b` ×1, `PL.8` ×1; no other markers, including antenna |
| Dummy fill and surrounding-harness crop | Not rerun on this ECO. Final fill is applied at die level. |
| Native distributed PEX | 275 terminal nets, 91,972 interconnect resistors, 19,593 parasitic capacitors; collapsed-interconnect LVS matches uniquely |

To regenerate the hierarchical stream, open `slot_17.mag` from `layout/` in
Magic and use `gds write /tmp/slot-raw.gds` **before any flatten command**.
Run `python scripts/clip_slot_pin_annotations.py /tmp/slot-raw.gds /tmp/slot17.gds`
from the project root in the IIC container. This clips M1 pin annotation
boundaries to actual M1: the stock Magic GDS reader interprets unsupported
parts of these annotations as conducting metal. For RC extraction, run
`magic -dnull -noconsole -rcfile "$repo/layout/.magicrc" "$repo/layout/pex/extract_slot.tcl"`
from an empty writable directory with `repo` set to the repository root.

## The 125 °C supply interface is the limiting geometry

Full-slot extracted DC, internal load enabled, external pad unloaded, ideal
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

The harness is fixed. At this loaded FF point, at least 41.96 mA must leave the
east return by another qualified path to meet even its nominal DC limit. Verify
the alternate path, including its boundary and downstream harness metal, before
rebalancing the slot. Do not tie in the independent 5 V domain or assume a
pulsed-current allowance.
