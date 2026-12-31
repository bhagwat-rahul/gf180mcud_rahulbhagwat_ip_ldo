# Slot 17 LDO performance

Saved electrical suite: **PASS**. Run: full. Load steps: full.

2026-12-31T18:46:57.528329+00:00 · `ce00b439f9e058aa044056db84ca1bf8e005a3b6` (dirty) · gf180mcuD

Failed benches: none. Missing: none.

Margins use the current limits. Positive means headroom. The suite also checks waveforms, crossings, mode changes, PGOOD and load codes.

[Margins CSV](margins.csv) · [Original run manifest](manifest.json)

Per-corner CSVs (case counts): [dc (90)](dc.csv) · [dropout (15)](dropout.csv) · [ac (1080)](ac.csv) · [load-steps (270)](load-steps.csv) · [line (45)](line.csv) · [vin-steps (60)](vin-steps.csv) · [psrr (405)](psrr.csv) · [slot-psrr (12)](slot-psrr.csv) · [noise (405)](noise.csv)

| Metric | Rule | Limit | Unit | Worst | Margin | Case | Status |
|---|---|---|---|---|---|---|---|
| RUN minimum | ≥ | 1.746 | V | 1.800402 | 0.0544017 | ss -40 °C / 3 V / RUN | PASS |
| RUN maximum | ≤ | 1.854 | V | 1.801087 | 0.0529131 | ff 125 °C / 3.6 V / RUN | PASS |
| Standby minimum | ≥ | 1.746 | V | 1.803577 | 0.0575772 | ss -40 °C / 3 V / STBY | PASS |
| Standby maximum | ≤ | 1.854 | V | 1.822806 | 0.0311938 | ff 125 °C / 3.6 V / STBY | PASS |
| Standby IQ | ≤ | 20.0 | µA | 19.60725 | 0.392752 | ff 125 °C / 3.6 V / STBY | PASS |
| Dropout at 2.1 V | ≥ | 1.746 | V | 1.800165 | 0.0541646 | ss 27 °C | PASS |
| Dropout at 2.1 V | ≤ | 1.854 | V | 1.800401 | 0.0535987 | ff -40 °C | PASS |
| Phase margin | ≥ | 55 | ° | 59.83065 | 4.83065 | ss -40 °C / 3.6 V / 0 mA / 1000 pF / STBY | PASS |
| Pulse waveform error | < | 5 | % | 4.236634 | 0.763366 | typical 27 °C / 3.3 V / 0 mA / 100 pF / RUN | PASS |
| Mode change minimum | ≥ | 1.746 | V | 1.777743 | 0.0317434 | modes | PASS |
| Mode change maximum | ≤ | 1.854 | V | 1.845717 | 0.00828251 | modes | PASS |
| Startup minimum | ≥ | -0.05 | V | -0.007513366 | 0.0424866 | startup_no_load | PASS |
| Startup maximum | ≤ | 1.854 | V | 1.803721 | 0.0502789 | startup_no_load | PASS |
| Discharge | < | 10 | µs | 0.2950776 | 9.70492 | startup_no_load | PASS |
| OFF output | < | 10 | mV | 0.8163117 | 9.18369 | startup_hot_ff | PASS |
| Load step minimum | ≥ | 1.62 | V | 1.647586 | 0.0275857 | ss 125 °C / 3 V / 300 pF / up | PASS |
| Load step maximum | ≤ | 1.98 | V | 1.978017 | 0.00198349 | ss 125 °C / 3 V / 10 pF / down | PASS |
| Load recovery | ≤ | 20.0 | µs | 0.0508207 | 19.9492 | ss 125 °C / 3 V / 300 pF / up | PASS |
| Absolute line slope | ≤ | 5.0 | mV/V | 0.3517511 | 4.64825 | ff 125 °C / 0 mA | PASS |
| Line deviation | ≤ | 5.0 | mV | 0.1175276 | 4.88247 | ff 125 °C / 0 mA | PASS |
| VIN excursion | ≤ | 40.0 | mV | 36.37333 | 3.62667 | fs 125 °C / 0 mA / down | PASS |
| VIN recovery | ≤ | 20.0 | µs | 4.322542 | 15.6775 | ss 125 °C / 0 mA / up | PASS |
| Schematic PSRR 1 kHz | ≥ | 40.0 | dB | 67.63495 | 27.635 | ff 125 °C / 3.6 V / 0 mA / 1000 pF | PASS |
| Schematic PSRR 1 MHz | ≥ | 20.0 | dB | 20.69927 | 0.699269 | ss 125 °C / 3 V / 0 mA / 1000 pF | PASS |
| Extracted PSRR 1 kHz | ≥ | 40.0 | dB | 72.44101 | 32.441 | fs 125 °C / 3 V / 0 mA / 1000 pF | PASS |
| Extracted PSRR 1 MHz | ≥ | 20.0 | dB | 21.40161 | 1.40161 | ss 125 °C / 3 V / 0 mA / 1000 pF | PASS |
| Noise 10 Hz–100 kHz | ≤ | 100.0 | µVrms | 34.94028 | 65.0597 | ss 125 °C / 3.6 V / 100 mA / 1000 pF | PASS |
| Noise 1 MHz | ≤ | 100.0 | nV/√Hz | 18.37452 | 81.6255 | sf 125 °C / 3 V / 0 mA / 1000 pF | PASS |
