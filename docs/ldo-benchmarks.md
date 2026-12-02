# LDO benchmark and test-method survey

This note collects published 180 nm LDO results, automotive/ECU LDO data
sheets, and the vendor application notes that define how those parts are
characterized. It is meant to answer three questions:

1. What specs do comparable LDOs publish?
2. How are those specs measured?
3. Which of those benches should this design add, and what limits are
   realistic?

The comparison is about the **100 mA, low-Iq, 3.3 V class**, not a drop-in
automotive replacement. This LDO is a 3.0-3.6 V core regulator; a car ECU
would normally put it behind a 12 V pre-regulator or a high-voltage LDO. The
40 V input, load-dump and reverse-battery requirements therefore apply to the
upstream stage, while the 3.3 V rail still needs the PSRR, noise, transient and
fault behaviour described below.

## 1. Commercial automotive LDOs in the same current class

| Part | VIN | IOUT | Iq | PSRR | Output noise | Dropout | Qualification / protection |
|---|---|---|---|---|---|---|---|
| Microchip MCP1792/3 | 4.5-55 V | 100 mA | 25 µA typ, 45 µA max | 80 dB @100 Hz, 55 dB @100 kHz | 400 µVrms (10 Hz-100 kHz, 10 mA) | 250 mV typ, 400 mV max @100 mA | AEC-Q100 Grade 0 (-40 to 150 °C); UVLO 2.7/2.4 V; foldback 230 mA; TSD 175 °C, 15 °C hysteresis |
| Microchip MIC5233 | 2.3-36 V | 100 mA | 18 µA at 100 µA load | 60 dB @100 Hz | — | — | -40 to 125 °C; current limit 190 mA |
| TI TPS7B82-Q1 | 3-40 V, 45 V load dump | 300 mA | 3 µA typ | — | — | — | AEC-Q100 Grade 0/1; cold-crank operation to 3 V |
| Nexperia NEX90x30-Q100 | 4-40 V | 300 mA | 5.3 µA typ, 300 nA shutdown | — | — | 300-950 mV | AEC-Q100; always-on/standby target |
| TI LM2936 | 5.5-40 V (60 V HV) | 50 mA | <15 µA at 100 µA load | — | — | — | Automotive; fixed 3/3.3/5 V |

Sources: MCP1792/3 data sheet and Microchip TB3278; TI TPS7B82-Q1 and LM2936
data sheets; Nexperia NEX90x30-Q100 data sheet. PSRR conditions differ between
vendors; the MCP1792 numbers are at VIN = 7 V, IOUT = 10 mA and 0.4 Vpp, not at
full load.

Two observations matter for this design:

- **Iq:** the automotive always-on benchmark is 3-5 µA for 300 mA parts, and
  18-25 µA for 100 mA parts. This design's 19.26 µA meets the proposal's
  ≤20 µA limit but is not competitive with the 3-5 µA always-on class.
- **PSRR:** the 100 mA automotive reference point is 80 dB at 100 Hz and 55 dB
  at 100 kHz. This design is 68-75 dB at 100 Hz, but only 35-49 dB at 100 kHz
  (40 dB at 10 mA). The low-frequency rejection is in the same class; the
  100 kHz rejection is 6-20 dB lower.

The MCP1792/3 is the closest commercial comparator: 100 mA, 25 µA Iq, 3.3 V
fixed option, AEC-Q100 Grade 0. Its 400 µVrms noise is much worse than this
design's 28-35 µVrms, while its 100 kHz PSRR is better.

## 2. Published 180 nm LDOs

| Work | Tech | VIN → VOUT | Iload | Iq | PSRR | Line / load regulation | Large-signal transient | Cout / area |
|---|---|---|---|---|---|---|---|---|
| Pérez-Bailón et al., *Electronics* 2021 | 180 nm UMC | 1.31-3.3 → 1.2 V | 50 mA | 8.6 µA | 36 dB @1 kHz | 4.13 mV/V; 5.6 µV/mA | 0-50 mA, 1 µs: 340 mV, 1.3 µs; 1.5-3.3 V, 1 µs: 307 mV, 12.8 µs | 50 pF; 0.109 mm² |
| *Electronics* 2022 ultra-low-power | 180 nm | 2.5-3.6 → 1.2 V | 10 µA-20 mA | 31.7 nA | >60 dB TT (53 dB @10 Hz in table) | 0.61 mV/V; 50 µV/mA | 1 ns edge: 960 mV; 29-33 ns settling | 100 pF; PM 73° |
| Wang et al., *Microelectron. J.* 2026 | 180 nm | — | 100 mA | 10.3 µA | -80 dB LF, -36 dB @1 MHz | — | 1-100 mA: 58 mV, 3.2 µs | capless; 0.687 mm² |
| *ECTI-EEC* 2026 | 180 nm | 1.8 → 1.6 V | 1 µA-10 mA | 10 µA | -54 dB @1 kHz, -32 dB @1 MHz | — | 200 mV dropout; PM 60° | 18 µV/√Hz; 0.042 mm² |
| IEEE 8284617, 2017 | 180 nm | 3.3 V, 1.2 V ref | 10 µA-5 mA | — | — | — | <200 mV dropout; <500 ns settling | — |
| IEEE TCSI 2024 | 180 nm | — | — | 3.7 µA | high PSRR (FOM 7.6E9) | — | — | — |

Sources: MDPI 10/17/2108, MDPI 11/22/3655, DOI 10.1016/j.mejo.2026.107274,
DOI 10.37936/ecti-eec.2026241.260380, IEEE 8284617, DOI
10.1109/TCSI.2024.3422001.

The spread is large, which is the point: 180 nm capless LDOs trade Iq, PSRR
and transient response very differently.

- A **low-Iq** design (31.7 nA) can be very fast in settling but has ~1 V
  excursion for a 1 ns, 20 mA step.
- A **high-PSRR capless** design (10.3 µA, FFRC) reaches 36 dB at 1 MHz and
  58 mV for a 1-100 mA step, at the cost of 0.687 mm².
- A **simple Miller-compensated** design (10 µA) gets 32 dB at 1 MHz but only
  handles 10 mA.

This design's 22 dB at 1 MHz sits below the high-PSRR capless result and above
the simple low-power result. Its 30 µVrms noise is better than both.

### 2.1 If the target is a 1-100 µA output rail

The phrase "1-100 µA LDO" can also mean a rail that only delivers 1-100 µA,
not a 100 mA part with 1-100 µA quiescent current. That is a different design
point:

- **Iq becomes the dominant spec.** The relevant parts are 31.7 nA
  (*Electronics* 2022), 3.7 µA (IEEE TCSI 2024), 0.3 µA (IEEE 10090347,
  180 nm capless), and 257 nA for a 200 mA part (Yang et al., *Microelectron.
  J.* 2025). Commercial always-on parts such as the LM2936 quote <15 µA at a
  100 µA load.
- **Stability at light load is the hard part.** The output pole moves down with
  load current, so the worst case is minimum load and maximum output
  capacitance. A capless design has to keep the non-dominant poles above the
  unity-gain frequency at 1-100 µA.
- **Leakage and mismatch matter more than at 100 mA.** At 100 µA output, a
  1 µA error is 1%; at 100 mA it is 0.001%.
- **The same PSRR/noise/transient benches apply**, but the test currents are
  1 µA, 10 µA and 100 µA, and the load-step edge can be much slower without
  loss of meaning.

This design covers 0-100 mA, so it can be characterized at 1-100 µA, but its
19.4 µA Iq is 20-60× higher than the nanopower state of the art. It is not a
1-100 µA-class always-on regulator without a lower-power bias/reference
architecture.

## 3. How comparable parts are tested

### PSRR

TI SLAA414A describes three methods:

- **LC summing node:** DC and AC are summed at VIN through an inductor and
  capacitor. Simple, but the LC high-pass corner limits the low end and the
  self-resonance limits the high end; useful range is about 1 kHz-500 kHz.
- **Summing amplifier:** a high-bandwidth amplifier isolates the AC and DC
  sources. This is the recommended method and reaches 10 MHz. Remove the LDO
  input capacitor, measure VIN and VOUT with high-impedance probes at the
  pins, and keep wiring short.
- **Oscilloscope:** signal generator plus scope; practical only to about
  40-50 dB because of scope resolution.

Test conditions matter: TI measures the MCP1792 at VIN = 7 V, IOUT = 10 mA and
0.4 Vpp, not at full load. TI's note also states that increasing load reduces
low-frequency loop gain but moves the output pole up, so PSRR at low and high
frequency can move in opposite directions. ADI AN-1120 adds that PSRR falls
with reducing headroom once the pass device enters triode.

For this design, that means a single "PSRR = 72 dB" number is incomplete. The
useful report is a table at 100 Hz, 1 kHz, 10 kHz, 100 kHz, 1 MHz and 10 MHz,
at 0/10/100 mA and at 3.0/3.3/3.6 V.

### Output noise

TI SLYY076 and ADI AN-1120 both specify:

- 10 Hz-100 kHz integrated RMS, plus a spectral-density plot.
- AC-couple the output into a spectrum analyzer (3-10 mF for a 10 Hz corner).
- Use a resistive load, not an electronic load.
- Shield the board and cables; use a battery or a filtered linear supply.
- Set RBW at least a decade below the measurement frequency; average 25-50
  traces.
- Keep the DUT noise at least 10× the setup noise floor; add a low-noise
  amplifier if not.
- Integrate the measured spectral density; do not read a single spot value.

ADI notes that 10 mA is a common test current for LDOs up to 1 A: high enough
for full bandwidth, low enough to avoid self-heating. This design was measured
at 0/1/100 mA; a 10 mA point was added as a spot check (30.1 µVrms,
14.0 nV/√Hz at 1 MHz).

### Load transient

TI SLVA115 and SLYT151, and Rohm's stability note, agree on the practical
setup:

- TI SLVA115 recommends a **MOSFET switch and function generator** rather than
  an electronic load, because the electronic load is too slow for a
  100 ns-1 µs edge. Rohm uses an electronic load at 1 A/µs for a simpler
  board-level check; either way, verify the current edge on a probe.
- Measure with an SMA connector or a ground-spring probe at the output
  capacitor; alligator clips add enough inductance to fake ringing.
- Use full scope bandwidth and enough sample rate; do not bandwidth-limit the
  edge.
- Test both 0→max and max→0, and report undershoot, overshoot, settling and
  ringing.
- Rohm uses 1 A/µs and treats **three or fewer ringing cycles** as the
  practical stability criterion. The exact-edge bench here is 100 mA/100 ns,
  i.e. exactly 1 A/µs.

### Line transient and line regulation

TI SLVA072 defines line regulation as ΔVOUT/ΔVIN and load regulation as
ΔVOUT/ΔIOUT, both at DC. The transient version is a separate measurement:
step VIN and report the excursion and recovery. Automotive parts add the ISO
16750-2 start profile and load-dump/reverse-battery tests.

This design's line-step result is strongly edge-rate dependent:

| VIN step | Edge | Deviation (PVT) | Recovery |
|---|---|---|---|
| 3.3 ↔ 3.0/3.6 V | 100 ns | 26-132 mV | ≤0.69 µs |
| 3.3 ↔ 3.0/3.6 V | 1 µs | 3-10 mV | ≤0.33 µs |
| 3.3 ↔ 3.0/3.6 V | 10 µs | 0.3-1.0 mV | <0.01 µs |

The 100 ns case is a 6 V/µs edge, much faster than the 1 V/µs used in most
data sheets. Judging the design only at 100 ns makes it look worse than it is;
judging it only at 10 µs hides the fast-edge behaviour. Report both.

### Stability

The loop-gain Bode plot is the primary check; the load-step ringing is the
board-level sanity check. Worst-case stability is at **maximum output
capacitance and minimum load current**, because the output pole moves down.
This design's 1,080-case AC matrix covers 10 pF-1 nF and 0-100 mA, with a worst
PM of 62.54°. That is the right corner set.

### DC accuracy, dropout and fault tests

- **Line/load regulation:** four-wire Kelvin sense at the output capacitor;
  sweep VIN and IOUT separately; repeat over temperature.
- **Dropout:** reduce VIN until VOUT falls 2% (MCP1792 uses 2%); report the
  differential at 100 mA and the maximum over temperature.
- **Startup:** EN/STBY sequencing, soft-start, PGOOD thresholds and delay,
  startup into a precharged output, and OFF discharge.
- **Faults:** UVLO, current limit/foldback, thermal shutdown and hysteresis,
  reverse current, output short, and (for automotive) reverse battery and load
  dump.

## 4. Automotive/ECU stress and qualification context

These are system-level requirements, not all LDO-pin requirements. They define
what the 3.3 V rail may see and what an automotive-qualified part must survive.

| Item | 12 V system value | Relevance |
|---|---|---|
| AEC-Q100 Grade 1 | -40 to +125 °C ambient | Standard automotive grade |
| AEC-Q100 Grade 0 | -40 to +150 °C ambient | Harsher under-hood/always-on grade |
| ISO 7637-2 pulse 1 | -75 to -100 V, 10 Ω, 2 ms | Inductive load disconnect |
| ISO 7637-2 pulse 2a | +37 to +50 V, 2 Ω, 0.05 ms | Harness inductance kick |
| ISO 7637-2 pulse 3a/3b | -112 to -150 V / +75 to +100 V, 50 Ω, 5 ns rise | Switching arcs, burst |
| ISO 16750-2 load dump | 79-101 V unclamped, 35 V clamped, 0.5-4 Ω, 40-400 ms | Alternator load dump; clamp is upstream |
| ISO 16750-2 reverse voltage | -14 V for 60 s | Wrong battery connection |
| Cold crank | ~6 V (12 V system); some LDOs operate to 3 V | Upstream rail collapse |

Sources: TI TIDUC42 (pulse tables and reverse voltage), TI SLYB232 (load dump
and cold crank), Microchip TB3278 (AEC-Q100 grades), AEC-Q100 Rev J and
AEC-Q100-012.

A 3.3 V core LDO is normally shielded from the 40 V/load-dump events by the
upstream regulator. It still needs to ride through the 3.3 V rail's own
brownouts and not back-power the rail when VOUT is held up. If the harness ever
connects this LDO directly to the battery, the current design has no reverse
blocking, no 40 V rating and no load-dump clamp, so it would need external
protection.

## 5. Where this design stands

| Metric | This design | Comparable reference | Reading |
|---|---|---|---|
| Iq | 19.26 µA (STANDBY ≤1 mA) | 3-5 µA (TPS7B82/NEX90x30), 18-25 µA (MIC5233/MCP1792) | Meets proposal; mid-pack for 100 mA; not always-on class |
| PSRR @100 Hz | 68-75 dB | 80 dB (MCP1792) | Within 5-12 dB |
| PSRR @100 kHz | 35-49 dB | 55 dB (MCP1792) | 6-20 dB low |
| PSRR @1 MHz | 12-26 dB | 36 dB (2026 capless NMOS) | ~10-24 dB low |
| Output noise | 28-35 µVrms; 11-20 nV/√Hz @1 MHz | 400 µVrms (MCP1792); 32 nV/√Hz @1 MHz (Razavi target) | Strong |
| Line regulation | 0.17-0.35 mV/V | 4.13 mV/V (2021 180 nm); 0.05 %/V max (MCP1792) | Strong |
| Load regulation | ~0.6 mV over 0-100 mA (0.03 %) | 0.2 % typ, 2 % max (MCP1792) | Strong |
| Dropout | <300 mV @100 mA | 250 mV typ, 400 mV max (MCP1792) | Comparable |
| Load step, 100 ns | 66-81 mV (3.7-4.5 %) | 58 mV for 1-100 mA (2026 capless) | Comparable; ±3 % gate is too tight |
| Line step, 100 ns | 26-132 mV for 0.6 V | 307 mV for 1.8 V/1 µs (2021 180 nm) | Comparable once normalized |
| Line step, 1 µs | 3-10 mV | — | Strong |
| Phase margin | 62.54° worst | ≥60° target | Pass |
| Protection | None | UVLO, OCP/foldback, TSD, reverse | Gap for automotive |
| Qualification | Simulation only | AEC-Q100 Grade 0/1 | Gap for automotive |

The two real technical gaps are **high-frequency PSRR** and **always-on Iq**.
The line-step and load-step "failures" against the provisional gates are
mostly a gate-definition problem: the design is in the same class as published
capless 180 nm parts once the edge rate and step size are accounted for.

The 10 mA and 1/10 µs edge spot checks were run separately from the committed
full-PVT bundle; their JSON is under `.amp/in/research/`. The full-PVT bundle
in `results/` remains the 0/1/100 mA and 100 ns data set.

## 6. Recommended bench additions

### P0: fix the report before the next review

1. **PSRR table:** report 100 Hz, 1 kHz, 10 kHz, 100 kHz, 1 MHz, 10 MHz at
   0/10/100 mA and 3.0/3.3/3.6 V. The data already exists in the AC sweeps;
   the summary currently prints only 1 kHz/100 kHz/1 MHz/10 MHz.
2. **Line-step table:** report 100 ns, 1 µs and 10 µs edges, and scale the
   acceptance limit with the edge. A fixed 20 mV limit at 6 V/µs is not a
   meaningful requirement.
3. **Load-step gate:** use ±5 % or 100 mV, not ±3 %, and add a ringing-cycle
   count (Rohm: ≤3 cycles). The current 66-81 mV result passes ±5 %.
4. **Noise at 10 mA:** add the standard vendor test current; the nominal spot
   check is 30.1 µVrms and 14.0 nV/√Hz at 1 MHz.

### P1: close the verification gaps

5. **Fault/sequencing benches:** UVLO, current limit, thermal shutdown
   (electrical equivalent), reverse current, output short, EN/STBY/PGOOD
   timing, startup into a precharged output.
6. **Monte Carlo:** 100-1,000 runs on VOUT, Iq, PSRR at 1 kHz/1 MHz, and PM;
   the current results are corner-only.
7. **Post-layout PEX:** repeat PSRR, noise, load step and line step with
   extracted R/C; the current numbers are schematic-level.
8. **Board-level PSRR/noise:** include package/PCB parasitics, input capacitor
   ESR/ESL and a realistic source. The IC-level AC sweep is necessary but not
   sufficient for a data-sheet claim.

### P2: only if automotive/ECU is the target

9. **Iq reduction:** 19.4 µA → ≤5 µA. The feedback divider and reference/bias
   are the likely dominant terms; consider a higher divider impedance, a
   duty-cycled or nano-power reference, and adaptive bias that does not give
   up transient response.
10. **High-frequency PSRR:** the 2026 capless NMOS result shows 36 dB at 1 MHz
    is achievable at 10.3 µA with adaptive feed-forward ripple cancellation.
    Alternatives are a faster loop, a feed-forward capacitor, or an output
    capacitor with controlled ESR.
11. **Protection and qualification:** reverse battery/load-dump clamp, UVLO,
    OCP/foldback, TSD, AEC-Q100 Grade 1/0, AEC-Q100-012 short-circuit, ESD and
    latch-up. These are system/qualification tasks, not just simulation.

## 7. Sources

1. TI, *LDO PSRR Measurement Simplified*, SLAA414A.
   https://www.ti.com/lit/an/slaa414a/slaa414a.pdf
2. TI, *High Quality Low-Dropout Regulator Measurement Techniques*, SBVA094.
   https://www.ti.com/lit/pdf/sbva094
3. TI, *How to measure LDO noise*, SLYY076.
   https://www.ti.com/lit/wp/slyy076/slyy076.pdf
4. TI, *Understanding the load-transient response of LDOs*, SLYT151.
   https://www.ti.com/lit/an/slyt151/slyt151.pdf
5. TI, *ESR, Stability, and the LDO Regulator*, SLVA115.
   https://www.ti.com/lit/pdf/slva115
6. TI, *Technical Review of Low Dropout Voltage Regulator Operation and
   Performance*, SLVA072.
   https://www.ti.com/lit/an/slva072/slva072.pdf
7. TI, *Low Quiescent Current LDOs for Battery Connected Automotive Systems*,
   SPRT821. https://www.ti.com/lit/pdf/sprt821
8. TI, *Fundamentals of designing with LDOs in automotive battery direct
   applications*, SLYB232. https://www.ti.com/lit/slyb232
9. TI, *Automotive Reverse Polarity Protection Reference Design*, TIDUC42.
   https://www.ti.com/lit/ug/tiduc42/tiduc42.pdf
10. Microchip, *Automotive Qualified LDOs Overview*, TB3278.
    https://ww1.microchip.com/downloads/en/DeviceDoc/TB3278-Microchip-Automotive-Qualified-LDOs-Overview-DS90003278A.pdf
11. Microchip, *MCP1792/3 100 mA High-Voltage Automotive LDO* data sheet.
    https://ww1.microchip.com/downloads/en/DeviceDoc/MCP1792-Family-Data-Sheet-DS20006229D.pdf
12. Analog Devices, *Noise Sources in Low Dropout (LDO) Regulators*, AN-1120.
    https://www.analog.com/en/resources/app-notes/an-1120.html
13. Rohm, *Simple Test Method for Estimating the Stability of Linear
    Regulators*.
    https://fscdn.rohm.com/en/products/databook/applinote/ic/power/linear_regulator/linearreg_easy_stability_app-e.pdf
14. J. Pérez-Bailón, B. Calvo, N. Medrano, "A Fully-Integrated 180 nm CMOS
    1.2 V Low-Dropout Regulator for Low-Power Portable Applications,"
    *Electronics* 10(17), 2108, 2021. https://www.mdpi.com/2079-9292/10/17/2108
15. "An Ultra-Low Power Fast Transient LDO with Dynamic Bias," *Electronics*
    11(22), 3655, 2022. https://www.mdpi.com/2079-9292/11/22/3655
16. L. Wang, L. Qian, X. Wang, Y. Liu, Y. Li, "A capacitor-less NMOS low dropout
    regulator featuring -36 dB PSRR at 1 MHz and 100 mA load current,"
    *Microelectronics Journal* 175, 107274, 2026.
    https://doi.org/10.1016/j.mejo.2026.107274
17. "A High-Efficiency Low Dropout Regulator in 180 nm CMOS for
    Power-Constrained SoC Applications," *ECTI-EEC*, 2026.
    https://doi.org/10.37936/ecti-eec.2026241.260380
18. D. R. Premachand et al., "Design and simulation of low drop out voltage
    using 180nm CMOS technology," IEEE, 2017.
    https://ieeexplore.ieee.org/document/8284617
19. "A High-PSRR NMOS LDO Regulator With Intrinsic Gain-Tracking Ripple
    Cancellation Technique," *IEEE TCAS-I*, 2024.
    https://doi.org/10.1109/TCSI.2024.3422001
20. TI, *TPS7B82-Q1 300-mA High-Voltage Ultralow-IQ LDO* data sheet.
    https://www.ti.com/lit/ds/symlink/tps7b82-q1.pdf
21. Nexperia, *NEX90x30-Q100 300 mA, 40 V ultra-low Iq LDO* data sheet.
    https://assets.nexperia.com/documents/data-sheet/NEX90X30_Q100.pdf
22. TI, *LM2936 Ultra-Low Quiescent Current LDO* data sheet.
    https://www.ti.com/lit/ds/symlink/lm2936.pdf
23. AEC, *AEC-Q100 Rev J Base Document*.
    http://www.aecouncil.com/Documents/AEC_Q100_Rev_J_Base_Document.pdf
24. AEC, *AEC-Q100-012 Short Circuit Reliability Characterization*.
    http://www.aecouncil.com/Documents/AEC_Q100-012.pdf
25. ISO, *ISO 16750-2:2023 Road vehicles — Environmental conditions and testing
    for electrical and electronic equipment — Part 2: Electrical loads*.
    https://www.iso.org/standard/76119.html
26. B. Razavi, "The Design of An LDO Regulator," *IEEE Solid-State Circuits
    Magazine*, 2022. Converted copy:
    `/Users/rahulbhagwat/.cache/docling/pdf2md/2d8e31cee0529478/BR_Magzine5.md`
27. B. Razavi, *Design of Analog CMOS Integrated Circuits*, 2nd ed., §9.11
    (power-supply rejection), Ch. 7-8, Ch. 10, Ch. 12. Converted copy:
    `/Users/rahulbhagwat/.cache/docling/pdf2md/a684f2ec70222955/Design-of-Analog-CMOS-Integrated-Circuits.md`
28. T. Wu et al., "A 0.3-µA Quiescent Current Output Capacitor-Less LDO with
    Dynamic Slew Rate Enhance Buffer," IEEE APCCAS, 2022.
    https://ieeexplore.ieee.org/document/10090347
29. S. Yang, K. Qin, X. Yan, H. Cui, "A 257-nA quiescent current 200-mA load
    low-dropout regulator with reference sampling technique and loop
    reconfigurable technique," *Microelectronics Journal* 159, 106648, 2025.
    https://doi.org/10.1016/j.mejo.2025.106648
