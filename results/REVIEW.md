# Schematic review and freeze disposition

Date: 2026-12-02  
Scope: `schematics/` at commit `2dd0179`, with the documented layout
inventory. This review does not sign off the layout implementation.  
Evidence: fresh full-PVT run in `.amp/in/review-fresh`, summarized in
`results/SUMMARY.md`. Old `results/` and `sim/README.md` numbers were not used.

## Decision

**Schematic freeze accepted for layout handoff, with the explicit waivers
below.** The freeze baseline is commit `2dd0179`, plus the 2026-12-03 ECO
that removes the unused `PGOOD` pin from `ldo_startup` and its `XCS`
connection in `ldo_top`. That ECO is connectivity-neutral: no startup device
terminal used `PGOOD`; `PGOOD` remains the top-level net from `ldo_pgood` to
`ldo_load` and the top pin. A quick nominal DC/AC/transient/startup run passes
after the ECO. The full-PVT results in this bundle remain the pre-ECO
electrical baseline; rerun the full matrix before tapeout.

The implemented proposal gates pass: DC accuracy, STANDBY IQ, phase margin,
dropout, startup/OFF, PGOOD/modes, and the full 270-case exact load-step matrix.
The provisional PSRR and line-step gates do not pass and are waived as
non-proposal characterization. The time-domain stability check is not green
because of a documented solver limit.

## Fresh evidence

| Check | Result |
|---|---|
| DC RUN, 0–100 mA external, 45 PVT rows | 1.80040–1.80099 V |
| DC STANDBY, 0–1 mA, 45 PVT rows | 1.80358–1.82283 V |
| STANDBY IQ | 19.26 µA worst (20 µA limit) |
| AC, 1,080 Tian cases | all valid; worst PM 62.54° |
| AC at 0 A external, 135 cases | worst PM 78.90° |
| Dropout at VIN = 2.1 V, 100 mA | 1.80020–1.80042 V |
| Exact 0↔100 mA / 100 ns, 270 cases | 1.6805–1.9596 V; recovery ≤0.034 µs |
| Startup/OFF, 7 cases | −7.4 mV to 1.80088 V |
| PGOOD | rising 1.6248 V, falling 1.5341 V |
| RUN↔STANDBY↔RUN | 1.7728–1.8419 V |
| PSRR, 405 cases | 114/405 pass provisional gate |
| Line DC, 45 cases | 45/45 pass |
| Line step, 60 cases | 0/60 pass provisional gate |
| Noise, 405 cases | 405/405 pass provisional gate |

## Findings and disposition

### 1. RUN preload is the minimum load — accepted

`MPPRE`/`RPRE` is on in RUN and off in STANDBY/OFF. At 0 A external the part
draws 11.64–17.66 mA and regulates to 1.80046–1.80099 V over 45 PVT rows. The
broad DC/AC cases and the exact-step endpoints therefore already characterize
"0 mA external with preload on." There is no missing 0 mA testbench; there is
only a naming/semantics issue.

A one-off characterization forced `PREG` high to turn the preload off. It
regulated in DC but lost phase margin in all 135 AC cases (worst PM −118.0°;
DC IQ 0.238–0.301 mA). True zero internal load is therefore not a specified
operating mode. The preload must remain enabled, and the datasheet/test plan
must state the RUN minimum load.

Disposition: **accepted; documentation corrected.** No schematic change.

### 2. On-die load is 97.8 mA, not 100 mA — waived for schematic freeze

With `LDENB=0` at nominal, VOUT = 1.8006 V and the load draws about 97.8 mA.
The broad matrix keeps `LDENB=1`; the external 100 mA benches characterize the
regulator, not the load mirror. Load-mirror PVT, mismatch, PGOOD-to-load delay
and turn-on transient are not covered.

Disposition: **waived for schematic freeze; close before tapeout.** Trim the
mirror or document 97.8 mA as the delivered load current, and add closed-loop
`LDENB=0` PVT/transient cases.

### 3. STANDBY IQ margin is 0.74 µA and mismatch is absent — waived with risk

Worst STANDBY IQ is 19.26 µA at `ff`/−40 °C/3.6 V, only 0.74 µA below the
20 µA limit. The matrix covers MOS and resistor corners but not device
mismatch, reference/bias tolerance or Monte Carlo.

Disposition: **waived for schematic freeze; close before tapeout.** Run at
least a few hundred statistical DC/IQ/PGOOD/load-current cases and add IQ
margin if the distribution approaches 20 µA.

### 4. Exact-step gate is provisional and wider than ±3% — waived

The checker gate is 1.62–1.98 V. All 270 PVT cases pass it, but the measured
extremes are 1.6805 V (−6.6%) and 1.9596 V (+8.9%). The ±3% DC band is
1.746–1.854 V. The proposal leaves the transient excursion limit provisional.
If the downstream domain requires ±3% during a 100 ns 0↔100 mA step, this
design does not meet it.

Disposition: **waived as a provisional gate.** Record the actual excursion in
the test plan; do not call the step "±3%."

### 5. PSRR and line-step provisional gates fail — waived

PSRR passes 114/405 cases; the worst 1 MHz rejection is 11.9 dB. The 100 ns
line step passes 0/60; deviation is 26.1–132.5 mV with sub-microsecond
recovery. Neither is part of the five-item proposal.

Disposition: **waived as non-proposal characterization.** The downstream
supply/noise budget must accept the light-load 1 MHz PSRR and the 6 V/µs line
edge before these are treated as requirements.

### 6. Supplementary time-domain stability is aborted — waived

`check_stability.py` aborts with `Timestep too small` on the nominal zero-load
RUN pulse (`vstby#branch`), a documented trap/LTE limit. The 1,080-case Tian AC
matrix is clean; the analytical loop-gain fixtures pass. This is not an
observed oscillation, but it is also not a green large-signal stability run.

Disposition: **waived with the numerical caveat.** Do not claim time-domain
stability signoff; the AC matrix is the available evidence.

### 7. PGOOD/startup/load sequencing coverage is thin — waived

PGOOD is nominal only, with no mismatch, propagation-delay or deglitch
characterization. Startup has seven selected cases. The actual on-die load
turn-on after PGOOD is not tested closed-loop across PVT.

Disposition: **waived for schematic freeze; add pre-tapeout.**

### 8. Documentation was inconsistent — fixed

`RZB` is 21.54 kΩ, not 18 kΩ. `CC` is 402 pF, not 800 pF; total MIM is 504 pF,
not 841 pF. The top-level README's old "~5 µA preload" was the separate
`RBLEED`; the RUN preload is ~14 mA. The 270-case matrix is complete. These are
corrected in `README.md`, `sim/README.md`, `results/SUMMARY.md`,
`results/review/README.md` and this file.

## Layout handoff notes

These are not schematic-freeze blockers, but they must be closed in layout:

- Actual schematic MIM is 504 pF / 0.252 mm² bare plate (~48% of the
  0.526 mm² slot). The existing 484.7k µm² cap overlay is overprovisioned and
  the placement inventory is stale; re-tile and re-check m4/m5 blockage.
- `CC`, `CGF` and `CM` sit on switched/high-impedance nodes. Check MIM
  bottom-plate orientation so substrate noise does not couple into them.
- The 1 kΩ HRES dividers use 6/12 and 2/18/31 folded segments. Use identical
  unit segments/common-centroid orientation and extracted re-simulation for
  the divider ratios; include contact/strap resistance and pwell leakage.
- Each HRES cell's outer m1 guard ring must be tied to VSS in its block.
- `RBLEED` is a 21 × 883.5 µm pplus cell and `RZB` is 21 × 199.5 µm nplus;
  confirm the floorplan can host them and check antenna/well rules.
- The 20 mm `MPASS`, 10.5 mm load mirror and 210-finger load need gate-bus,
  current-density and EM/IR review.
- The PEX netlist exists but has no post-layout AC/transient/dropout/startup
  simulation. That is a layout signoff item, not a schematic-freeze item.

## Freeze statement

The schematic at `2dd0179` is frozen for layout handoff. The waiver list above
is part of the freeze: IQ margin/mismatch, on-die load accuracy, PGOOD/startup
coverage, exact-step ±3% and PSRR/line-step remain open pre-tapeout risks, not
unreviewed schematic errors.
