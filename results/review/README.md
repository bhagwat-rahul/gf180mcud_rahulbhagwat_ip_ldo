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
| [`01_dc_iq_pm_summary.png`](01_dc_iq_pm_summary.png) | RUN/STANDBY VOUT vs load, IQ vs load, and a text summary of PM/dropout | RUN 1.80030–1.80090 V, STANDBY 1.80348–1.82261 V, worst IQ 19.42 µA, worst PM 62.37° |
| [`02_phase_margin.png`](02_phase_margin.png) | PM vs load/cap and histogram of all 1,080 Tian cases | Every case is above 60°; worst is 62.37° |
| [`03_load_step_100ns.png`](03_load_step_100ns.png) | Exact 0↔100 mA / 100 ns step from a settled RUN point, with ±3%/±5% bands | 66 mV droop, 81 mV overshoot, recovery <0.1 µs |
| [`04_psrr.png`](04_psrr.png) | PSRR vs frequency at 0/1/10/100 mA, plus the 100 mA/100 pF PVT envelope | 72.5 dB at 1 kHz, 44.5 dB at 100 kHz, 22.2 dB at 1 MHz |
| [`05_noise.png`](05_noise.png) | Output-noise spectral density and 10 Hz–100 kHz integrated RMS | 28–35 µVrms; 11–20 nV/√Hz at 1 MHz |
| [`06_line_step.png`](06_line_step.png) | 0.3 V/100 ns line step at 100 mA, and deviation vs edge rate | 42 mV at 100 ns, ≤10 mV at 1 µs, <1 mV at 10 µs |
| [`07_dropout_startup.png`](07_dropout_startup.png) | 15 PVT dropout sweeps and startup at no load/100 mA | <300 mV dropout at 100 mA; 99% startup in ~104 µs |
| [`08_floorplan.png`](08_floorplan.png) | Block bounding-box map and MIM cap floorplan | 1,246.85 × 382.20 µm active area; 484.7k µm² cap overlay (92.2% of the slot) |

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
7. **Supply rejection and noise:** `04_psrr.png`, `05_noise.png`.
8. **Line transient:** `06_line_step.png`.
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
- The exact load-step matrix is **nominal only**; the 270-case PVT exact-step
  matrix is still pending.
- The stability time-domain validation aborts on the known `vstby#branch`
  trap/LTE solver limit; the 1,080-case AC matrix is clean.
- Standalone slot KLayout antenna has 25 cell-local EN/VSS markers; the
  integrated harness top has 0 antenna items and the slot adds no new
  violations.
