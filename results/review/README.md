# Design-review figure pack

These are the committed review visuals. They are generated from the raw
`sim/run_all.sh --full` data in `.amp/in/run-all/` and do not replace the
numeric summary in `results/SUMMARY.md`.

Regenerate:

```sh
python3 sim/make_review_plots.py
# or, inside the IIC-OSIC container:
make review
```

## Main figures

| Figure | What it shows | Takeaway |
|---|---|---|
| [`01_dc_iq_pm_summary.png`](01_dc_iq_pm_summary.png) | RUN/STANDBY VOUT vs load, IQ vs load, and a text summary of PM/dropout | RUN 1.80040–1.80099 V, STANDBY 1.80358–1.82283 V, worst IQ 19.26 µA, worst PM 62.54° |
| [`02_phase_margin.png`](02_phase_margin.png) | PM vs load/cap and histogram of all 1,080 Tian cases | Every case is above 60°; worst is 62.54° |
| [`03_load_step_100ns.png`](03_load_step_100ns.png) | Exact 0↔100 mA / 100 ns step from a settled RUN point, with ±3%/±5% bands | 66 mV droop, 81 mV overshoot, recovery <0.1 µs; full 270-case PVT matrix 1.6805–1.9596 V |
| [`04_psrr.png`](04_psrr.png) | PSRR vs frequency at 0/1/10/100 mA, plus the 100 mA/100 pF PVT envelope | 73.1 dB at 1 kHz, 44.2 dB at 100 kHz, 22.3 dB at 1 MHz |
| [`05_noise.png`](05_noise.png) | Output-noise spectral density and 10 Hz–100 kHz integrated RMS | 27.7–34.8 µVrms; 10.6–19.5 nV/√Hz at 1 MHz |
| [`05b_noise_pvt.png`](05b_noise_pvt.png) | Noise spectral-density PVT envelope at 100 mA/100 pF and 405-case RMS histogram | 27.7–34.8 µVrms; all 405 cases below the 100 µVrms gate |
| [`06_line_step.png`](06_line_step.png) | 0.3 V/100 ns line step at 100 mA, and deviation vs edge rate | 40 mV at 100 ns/100 mA; 26–132 mV over PVT |
| [`06b_line_pvt.png`](06b_line_pvt.png) | 60-case line-step distribution by load/direction and corner/temperature | 0 mA: 57–132 mV; 100 mA: 26–71 mV; all 60 above the 20 mV gate |
| [`07_dropout_startup.png`](07_dropout_startup.png) | 15 PVT dropout sweeps and startup at no load/100 mA | <300 mV dropout at 100 mA; 99% startup in ~34 µs |
| [`08_floorplan.png`](08_floorplan.png) | Block bounding-box map and MIM cap floorplan | layout overlay as drawn: 484.7k µm² (92.2%); schematic MIM needs 504 pF / 0.252 mm² (48%), so the overlay is overprovisioned |

## Corner coverage

The figures do **not** all show the same corner matrix. This table is the
quick check for a review question about PVT.

| Figure | Corner / temperature / supply coverage | What is plotted |
|---|---|---|
| `01_dc_iq_pm_summary.png` | **Full:** 5 corners × 3 temperatures × 3 supplies, RUN and STANDBY | Min/max envelopes over 45 RUN and 45 STANDBY rows |
| `02_phase_margin.png` | **Full:** 5 corners × 3 temperatures × 3 supplies × 3 caps × 6 loads, both modes | All 1,080 valid Tian cases; bands are min–max |
| `03_load_step_100ns.png` | **Nominal figure:** typical / 27 °C / 3.3 V / 100 pF; full 270-case matrix in `SUMMARY.md` | Up and down 0↔100 mA waveforms |
| `04_psrr.png` | **Partial:** left nominal; right 5 corners × 3 temperatures × 3 supplies at 100 mA / 100 pF | Nominal load curves plus a 45-case PVT envelope |
| `05_noise.png` | **Nominal plots:** typical / 27 °C / 3.3 V / 100 pF | Spectral density and integrated RMS at 0/1/10/100 mA |
| `05b_noise_pvt.png` | **Full:** 45 PVT cases at 100 mA/100 pF plus a 405-case RMS histogram | Spectral-density min/median/max and integrated-RMS distribution |
| `06_line_step.png` | **Nominal waveform:** typical / 27 °C / 100 mA | 0.3 V/100 ns waveform and deviation-vs-edge bars |
| `06b_line_pvt.png` | **Full:** 60 PVT line-step cases (5 corners × 3 temperatures × 2 loads × 2 directions) | Boxplots and corner/temperature/load scatter |
| `07_dropout_startup.png` | **Dropout full:** 5 corners × 3 temperatures (15 sweeps); **startup nominal** | All 15 dropout curves; typical no-load/100 mA startup |
| `08_floorplan.png` | Not a measurement | Block/cap floorplan |

Supporting visuals:

- `results/plots/ldo_results.png`: the DC panel is all PVT cases; the load-step
  and startup panels are nominal.
- `results/plots/ldo_loopgain.png`: nominal typical/27 °C/3.3 V/100 pF only.
- `results/SUMMARY.md`: full-PVT tables for DC, AC/PM, dropout, PSRR, line and
  noise.

Not yet in the packet:

- the full **270-case PVT exact load-step** matrix is numerical only, not plotted;
- **startup across corners** (the packet shows typical only);
- **post-layout PEX** corner simulations (not run yet).

## Supporting visuals already in the repo

| Visual | Path | Use |
|---|---|---|
| Top-level schematic | `results/plots/ldo_top.png` | Show the seven blocks and external pins |
| Four-panel summary | `results/plots/ldo_results.png` | 10 µs and 100 ns load steps, startup/OFF, DC sweep |
| Bode plot | `results/plots/ldo_loopgain.png` | Tian loop gain/phase at 0/1/100 mA |
| Block schematics | `results/plots/ldo_bias.png`, `ldo_error_amp.png`, `ldo_pgood.png`, `ldo_power_stage.png`, `ldo_softstart.png`, `ldo_startup.png`, `ldo_tb.png` | Explain the circuit during the review |
| Active/cap floorplans | `layout/ldo_top.png`, `layout/ldo_caps.png` | Area and cap-overlay story |
| Pass/fail tables | `results/SUMMARY.md` | Exact numbers and caveats |
| Physical sign-off | `layout/STATUS.md`, `results/SUMMARY.md` | DRC/LVS/PEX/antenna evidence |

## Suggested slide order

1. **Title + spec:** `results/plots/ldo_top.png` and the proposal table in the
   main README.
2. **Implementation:** `01_dc_iq_pm_summary.png` (DC/IQ) and the block
   schematics.
3. **Floorplan:** `08_floorplan.png` plus `layout/ldo_top.png`.
4. **Stability:** `02_phase_margin.png` and `results/plots/ldo_loopgain.png`.
5. **Load transient:** `03_load_step_100ns.png` and
   `results/plots/ldo_results.png`.
6. **Dropout/startup:** `07_dropout_startup.png`.
7. **Supply rejection and noise:** `04_psrr.png`, `05_noise.png`,
   `05b_noise_pvt.png`.
8. **Line transient:** `06_line_step.png`, `06b_line_pvt.png`.
9. **Physical checks:** the DRC/LVS/PEX/antenna table in `results/SUMMARY.md`.
10. **Caveats:** schematic-level, ideal reference/bias, no post-layout sims,
    provisional PSRR/line/noise gates, standalone slot antenna caveat.

## Caveats to state explicitly

- All figures are **schematic-level** with real GF180 MOS/poly/MIM models.
  The 1.2 V reference and 1 µA bias are ideal; mismatch and package parasitics
  are not included.
- The PEX netlist exists (1,829 R / 2,368 C) but has **no post-layout
  AC/transient/dropout/startup simulations**.
- PSRR, line-step and noise limits are **provisional**, not part of the
  five-item proposal. The PSRR failure is the light-load 1 MHz case; the
  line-step failure is the 6 V/µs edge, not a normal 1 V/µs rail.
- The exact load-step figure is nominal; the full 270-case PVT matrix passes the
  provisional 1.62–1.98 V gate. That gate is wider than ±3%.
- The stability time-domain validation aborts on the known `vstby#branch`
  trap/LTE solver limit; the 1,080-case AC matrix is clean.
- The RUN preload is part of the specified minimum load. At 0 A external it
  draws 11.64–17.66 mA; "0 mA" in the plots means 0 A external, not zero total
  supply current.
- Standalone slot KLayout antenna has 25 cell-local EN/VSS markers; the
  integrated harness top has 0 antenna items and the slot adds no new
  violations.
