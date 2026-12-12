# Slot 17: extracted verification

The current [distributed RC deck](slot_17_rc.spice) has 24 ports: `VIN VSS VREF IBIAS EN STBY LDENB VOUT PGOOD`, followed by `dig_out[1]` through `dig_out[11]` in ascending order, then `LSEL0 LSEL1 LSEL2 LSEL3`. Include the GF180MCU-D transistor, resistor and MIM model decks. Its SHA-256 is `b2b127269b34265131a2b541fc98ba17dbbd9797095744b4c11ca57520731e4e`; it contains 92,135 interconnect resistors and 19,878 parasitic capacitors. See [layout status](../STATUS.md) for GDS readback.

### The M5 GATE strap brought all 21 failing VIN steps below 40 mV

The 5 µm strap joins existing M5 on `XEA.GATE` and the two `XCGF` plates, retaining the original M2 path and the intentional GATE–PG resistor. Effective resistance from the amplifier GATE label to X530 and X671 fell from 69.49 and 70.46 Ω to 3.09 and 2.29 Ω, respectively. These results use the physical extraction, with no diagnostic resistor.

At 100 pF, VIN stepped from 3.3 V at 50 µs and returned at 90 µs, with 100 ns edges and a 20 ns maximum timestep. The table compares the largest absolute VOUT deviation from the pre-step voltage across both edges for each group of previously failing codes. Bias was 0.95 µA at SS and 1 µA at TT.

| Corner | VIN destination (V) | Load codes | Before (mV) | After (mV) |
|---|---:|---|---:|---:|
| SS / −40 °C | 3.6 | `0x6–0xF` | 72.35 | 17.90 |
| SS / −40 °C | 3.0 | `0xA–0xF` | 59.15 | 18.28 |
| TT / 27 °C | 3.6 | `0xC–0xF` | 65.76 | 14.99 |
| TT / 27 °C | 3.0 | `0xF` | 46.24 | 15.20 |

Six passing controls also passed in both directions: SS disabled, SS `0x5` and FF / 125 °C / 1.05 µA `0xF`. Their worst excursion was 20.26 mV. Across all 27 runs, PGOOD stayed high and recovery to within 1 mV after the return took at most 1.36 µs (limit 20 µs). A separate SS `0xF` rising-edge replay at 0.25 ns maximum timestep measured 17.38 mV over 2.5 µs, down from 74.01 mV.

Two-source Tian phase margin at `0xF` / 100 pF was 94.42°, 93.26° and 90.58° at the SS, TT and FF operating points below. SS standby at 1 nF gave 64.66° (limit 55°). These checks cover 27 of 102 VIN steps and four of 162 phase-margin cases on this revision.

### DC and previous routing checks

**Southwest bus taps:** comparing the distributed resistor networks before and after rerouting, effective resistance from the west VOUT pad to the top feedback resistor fell from 74.30 to 24.07 Ω. With both VSS ports grounded, resistance from the PGOOD hysteresis NMOS source fell from 15.44 to 11.63 Ω; from the soft-start discharge NMOS source it fell from 15.96 to 10.82 Ω. These are local sense and return paths, not the load-bank supply resistance.

**Programmable-load DC:** no external output load; both VSS returns connected. Current is the sum entering the 210 output devices, not VIN current. All 16 enabled codes increased monotonically, VOUT remained within ±3%, and PGOOD stayed high. With the load disabled the worst bank leakage at these three points was 0.36 µA.

| Operating point | `0x0` (mA) | `0x7` (mA) | `0xF` (mA) |
|---|---:|---:|---:|
| SS / −40 °C / 3.0 V / 0.95 µA bias | 7.37 | 54.47 | 102.86 |
| TT / 27 °C / 3.3 V / 1.00 µA bias | 7.85 | 58.24 | 110.54 |
| FF / 125 °C / 3.6 V / 1.05 µA bias | 8.32 | 61.98 | 118.15 |

Before the GATE strap, a **capacitance-only extracted slot transient** at the same three operating points toggled `LDENB` off→on→off with 100 ns edges at fixed codes `0x0` and `0xF`, 100 pF on VOUT. Across the six 22 µs runs VOUT stayed in 1.675–1.899 V and PGOOD stayed high. The bench weakly referenced otherwise floating capacitance-only frame nodes to ground (1 TΩ). This is not a distributed-RC transient, a phase-margin sweep, or a live-code-change test.

### Historical nine-port results: before the programmable load and output ties

The comparisons below record the 60° / 20 mV limits used at the time of the ECO. Under the [current specification](../../SPEC.md), all 1,080 schematic PM cases meet 55° and all 60 schematic VIN steps meet 40 mV. The extracted TT and hot FF VIN steps meet 40 mV; full extracted PVT coverage remains open.

* **Loaded stability, SS / −40 °C / 3.0 V / 0.95 µA / 100 pF:** two-source Tian gives a single downward crossing at 11.07 MHz, PM 97.84° (target 60°). The dense 0.25 MHz sweep resolves a −1.64 dB peak at 64 MHz, below unity, versus the baseline's second downward crossing with only 8.3° PM. Gain margin improved from 0.27 to 2.22 dB: the peak is still close to unity. This is one operating point, not a full stability regression.
* **Same corner, 22 µs load handoff:** VOUT stayed in 1.649–1.914 V (limit 1.62–1.98 V); PGOOD stayed above 2.94 V. Excursions increased versus the previous 1.663–1.891 V at this point. The ECO transient used an 8 ns maximum step.
* **VIN step, 1 mA external / 100 pF / array disabled:** 300 mV in 100 ns, both directions and both returns. TT / 27 °C improved from 28.34 to 19.28 mV worst excursion; FF / 125 °C worsened from 24.42 to 25.91 mV. The latter fails 20 mV, even though both recover to within 1 mV in less than 4 µs. These use full-slot distributed RC with ideal port sources and 1 µA IBIAS.

A separate SS / −40 °C light-load spot check applied only the 3.3 → 3.6 V edge and resolved the first 1.5 µs with a 0.5 ns maximum step. VOUT dipped 22.50 mV on the resized layout. The late oscillation shrank to 0.04 mV peak-to-peak in the final 0.2 µs, but the initial excursion still fails 20 mV. This is not a four-edge cold sweep.

**Schematic regressions:** the full suite found 59.83° PM in standby at SS, −40 °C, 3.6 V, 1 nF and zero external load (unchanged main: 61.89°; limit 60°). The new schematic also misses the 20 mV VIN limit in 20 of 60 transient cases; worst is 36.38 mV at FS, 125 °C, zero external load, falling VIN. Unchanged main passed all 60 schematic VIN cases. A 40 mV limit would cover the new schematic results but is not verified across PVT on the resized layout.

## Baseline before resizing the capacitors

The remaining measurements below are for the previous preload-handoff deck (SHA-256 `011536b25d1d89fab1fa3cc44405f96afe5616ba96437210dcb62e3ad91d986f`), not signoff for the capacitor ECO. A four-edge VIN replay at 1 mA / 100 pF across five MOS corners at −40, 27 and 125 °C gave a worst excursion of 67.46 mV (SF, −40 °C, 3.3 → 3.6 V in 100 ns). The largest excursion at 27 and 125 °C was 31.42 mV.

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

## Additional extracted benches on the same slot

| Check | Conditions and result |
|---|---|
| DC regulation | 5 MOS corners × −40/27/125 °C × 3.0/3.3/3.6 V; IBIAS = 1 µA; 21 loads per mode per point, internal array disabled. RUN, 0–10 mA external: 1.78844–1.80240 V. STANDBY, 0–1 mA: 1.80201–1.82251 V. Both within 1.8 V ±3%; PGOOD high. |
| Standby IQ | VIN current less external load, plus imported bias and reference. Worst 19.45 µA in that grid; 19.87 µA in a separate FF/125 °C/3.6 V sweep at 1.05 µA bias. Limit 20 µA; no mismatch included. |
| Dropout operating point | Sweep VIN down to 2.1 V with the array enabled and EN tracking VIN. At 2.1 V: TT 1.79575 V / 104.37 mA array, FF 1.79520 V / 112.50 mA, SS 1.79640 V / only 95.79 mA. At SS with an additional 5 mA external, 1.79008 V / 100.82 mA total useful load. This meets the 2.1 V headroom test at these operating points, not EM approval. In contrast, a 100 mA external sink on the sense pad reads only 1.674–1.675 V and exceeds the pad's rating by 10×. |
| Startup/OFF and mode switching | TT, 27 °C, 3.3 V, 100 pF, array disabled. With 1.8 kΩ external, startup ranged from −4.27 mV to 1.82688 V, settled to 1.80038 V, discharged below 0.18 V within 0.38 µs of the end of EN fall, ended at 52 µV with PGOOD low. At 1 mA constant external load, RUN→STANDBY→RUN stayed within 1.76306–1.84781 V, PGOOD high. |
| VIN steps | TT, 1 mA external, 100 pF, array disabled; 3.3→3.6→3.3 V and 3.3→3.0→3.3 V, each edge 100 ns. Peak deviations **28.05 and 28.46 mV**, both over the provisional 20 mV limit. Return to within 1 mV of baseline in 3.95 and 4.28 µs respectively (20 µs limit). |
| PSRR and noise | 1 mA external, 100 pF, array disabled. Three SS/TT/FF operating points: 66.18–70.67 dB at 1 kHz and 29.27–30.87 dB at 1 MHz (targets 40/20 dB). TT output noise: 29.20 µVrms from 10 Hz to 100 kHz and 14.36 nV/√Hz at 1 MHz (targets 100/100). |

All results above are standalone slot simulations with ideal external supplies and references. The full 45-point DC matrix is not full transient, stability, noise or mismatch coverage. No filled-die, thermal, package or pulse qualification is implied.
