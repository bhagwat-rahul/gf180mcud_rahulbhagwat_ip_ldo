# Slot 17 preload handoff: extracted verification

[`slot_17_rc.spice`](slot_17_rc.spice) is the full RC subcircuit, not the resistor-shorted LVS or capacitor-open DC test deck. Its pin order is `VIN VSS VREF IBIAS EN STBY LDENB VOUT PGOOD`. Include the GF180MCU-D device models separately. Magic extracted the same MAG hierarchy as the delivered GDS: top `slot_17.mag` SHA-256 `f6bd9f523d605df202a85acb514e0a1c2e879123e9b3292b076e6b266d409667`, child `preload_handoff.mag` SHA-256 `8a5f687719eda53e8ff6a5eb96c80f12d7a96a38a11eb569cd7d3f4331a1dd0f`. The full RC deck SHA-256 is `011536b25d1d89fab1fa3cc44405f96afe5616ba96437210dcb62e3ad91d986f`.

All 275 device-terminal nets were resistance-extracted. All 91,972 interconnect resistors match the extracted endpoints and values; the deck also includes 19,593 interconnect capacitors, 941 MOS devices, 235 physical resistor segments and 38 MIM capacitors. Netgen uniquely matched the interconnect-shorted netlist to `ldo_top` from the editable schematic: 129 combined devices, 70 nets, nine matching pins.

**Enabled-load, open-pad DC results (PGOOD-high branch).** VREF = 1.2 V, EN = VIN, STBY = LDENB = 0 V, external VOUT pad current = 0 A. VIN current is total supply draw; array current is the sum into the 210 output-load drain contacts.

| Corner | Temp (°C) | VIN (V) | IBIAS (µA) | VOUT pad (V) | PGOOD (V) | Array (mA) | VIN draw (mA) | East return (mA) | West return (mA) | East/west share (%) |
|---|---:|---:|---:|---:|---:|---:|---:|---:|---:|---:|
| TT | 27 | 3.3 | 1.00 | 1.795152 | 3.24731 | 110.644 | 116.859 | 80.987 | 35.873 | 69.30 / 30.70 |
| FF | 125 | 3.6 | 1.05 | 1.794989 | 3.53959 | 118.244 | 125.619 | 86.964 | 38.657 | 69.23 / 30.77 |
| SS | −40 | 3.0 | 0.95 | 1.795436 | 2.95268 | 102.965 | 108.280 | 75.111 | 33.170 | 69.37 / 30.63 |

The voltages meet 1.8 V ±3%, and array current exceeds 100 mA at each **tested operating point**. Both external VSS ports (east `vss_3v3`, west `vss3v3`) are ideal grounds on the same on-chip mesh. East/west currents come from the extracted resistor branches adjacent to each physical port; whole-slot DC KCL closes within 0.2 nA including bias and control sources. This is an ideal-port simulation, not a package current-split measurement.

With the array disabled → enabled, the preload current falls from 12.70 → 3.57 mA at TT, 15.17 → 4.43 mA at FF and 10.79 → 2.97 mA at SS. `LOAD_DIS` drives ten 20/0.28 µm switch fingers through a folded high-resistance poly resistor. At FF the reduced-preload branch carries 4.43 mA along a 10.7 µm M1 collector and an 8.9 µm M3 return neck (nominal width limits 7.17 and 5.96 mA). The bypass has 20 M2 collectors per side and 120 VIA1 cuts into the RX row. These are width/cut counts, not a per-cut current-sharing guarantee. See [slot limits](../STATUS.md) for the outstanding east VSS violation.

For DC, ngspice-47 opens extracted linear capacitors, retaining all resistors and physical devices. The three runs select the respective MOS, physical-resistor, and MIM process sections; the extracted metal/via resistor values are unchanged across runs. At each corner, including cold SS, a corner-matched collapsed solution initialized Newton's method for the **full-resistance** solve; the guesses were released before the reported solution. These checks establish the requested DC branch, not startup reachability, uniqueness, integrated-harness DRC, or full PVT/transient signoff.

## The handoff stays in bounds during the tested load edges

The unreduced RC circuit started in regulated RUN, with no external DC sink. LDENB fell from VIN to zero at 2–2.1 µs and rose at 14–14.1 µs; simulations ended at 22 µs. Each row spans 10, 100 and 1000 pF at the output and both edges, with an 8 ns maximum solver step. The provisional VOUT window is 1.62–1.98 V. PGOOD stayed above 0.8 × VIN in all nine simulations. Transient peaks are not continuous-current EM ratings.

| Corner | Min VOUT (V) | Max VOUT (V) | Min PGOOD (V) | Peak VIN draw (mA) |
|---|---:|---:|---:|---:|
| TT | 1.6448 | 1.8833 | 3.2353 | 121.51 |
| FF | 1.6482 | 1.8735 | 3.5297 | 126.52 |
| SS | 1.6471 | 1.8912 | 2.9413 | 116.79 |

Two independent full-window replays resolved the first 1.99 µs after **each** edge with ≤0.511 ns between samples. SS/100 pF gave 1.66250–1.89119 V; FF/1000 pF gave 1.64900–1.87333 V. Both retained PGOOD. This refines those two cases only.

**Standby control:** with STBY high, LDENB low and no external sink, standby IQ including imported bias and reference was 16.05 µA (TT), 19.79 µA (FF), 14.56 µA (SS), versus 20 µA allowed. These are open-pad operating points, not a standby load sweep.

## The loaded cold-SS outer loop still misses 60° at 100 pF

Two-source Tian AC from 1 Hz to 1 GHz tested the three corners and three capacitors with the internal array enabled and disabled (18 cases). The zero-DC probe preserves the 37.7656 Ω VFB branch feeding all four EA input gates; the divider, feedforward capacitor and PGOOD stay on the other side. The instrumented DC biases agree with the uninstrumented full-RC solve. A focused sweep at 0.5 MHz spacing resolves the loaded high-frequency peak that a coarse log sweep underestimates.

At SS, 3.0 V, −40 °C, array enabled and 100 pF, the first downward crossing near 16 MHz has about 97° margin. Gain rises back above unity at 59.0 MHz and crosses downward again at **66.9 MHz with only 8.3° margin**. At −180° the gain margin is **0.27 dB**. The previous slot without the handoff also fails at this point (66.8 MHz, about 9.5° from −180°). The new handoff is not the origin of this resonance. At loaded TT/100 pF the peak stays just below unity; its gain margin is only 0.42 dB. Passing the time-domain window does not clear this stability failure.
