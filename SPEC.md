# Slot 17 LDO electrical specification

**3.3 V nominal input, 1.8 V ±3% output (1.746–1.854 V).** Run `make test` in IIC-OSIC with GF180MCU-D. Open `results/SUMMARY.md` for measured limits and pass/fail results. A nonzero exit means the run did not pass.

The schematic grid covers TT/FF/SS/FS/SF × −40/27/125 °C × 3.0/3.3/3.6 V with ideal 1.2 V reference and 1 µA bias. Loads are external simulation sinks with the programmable bank disabled unless stated. The RUN preload stays on at 0 mA.

| Check | Required result | Full test coverage |
|---|---|---|
| DC output | Stay in the DC band | RUN 0–100 mA and standby 0–1 mA, 45 points per mode |
| Standby current | ≤20 µA including bias and reference, excluding load | Same standby grid |
| Dropout | Stay in band at 2.1 V input, 100 mA | 5 corners × 3 temperatures |
| Phase margin | ≥55° with a single downward unity crossing | 1,080 AC cases, both modes, 10/100/1000 pF |
| Load step | Stay within 1.62–1.98 V and recover to the DC band in ≤20 µs | 270 steps, 0↔100 mA in 100 ns, 10/100/300 pF |
| VIN step | Excursion ≤40 mV; return within 1 mV of baseline in ≤20 µs after the return edge | 60 pulses, 3.3 V ±300 mV in 100 ns, 0/100 mA, 100 pF |
| Startup and OFF | Stay within −50 mV to 1.854 V and settle in band. After disable, fall below 0.18 V in <10 µs and finish below 10 mV with PGOOD low | 7 startup/discharge cases |
| Mode change | Stay in band | Nominal RUN → standby → RUN at 1 mA |
| PGOOD | One rising crossing inside 1.59–1.65 V and one falling inside 1.50–1.56 V | Nominal comparator ramp, VOUT-equivalent |
| Programmable load | 16 increasing codes, full scale >100 mA, steps within 25% of full scale / 16; bank <100 µA when disabled, in standby or OFF | 57 DC checks at cold SS, nominal TT and hot FF, bias 0.95/1/1.05 µA respectively |
| DC line regulation | Absolute slope ≤5 mV/V and deviation ≤5 mV | 45 VIN sweeps |
| Supply rejection | ≥40 dB at 1 kHz and ≥20 dB at 1 MHz | 405 schematic cases plus 12 extracted cases |
| Output noise | ≤100 µVrms over 10 Hz–100 kHz and ≤100 nV/√Hz at 1 MHz | 405 schematic cases |

The load-step window, DC line, PSRR and noise limits are provisional engineering targets. `make test` enforces them and also checks the [loop-gain method and closed-loop pulse convergence](sim/README.md).

## What a pass covers

Only the **12 hot PSRR cases** use the saved slot RC extraction: SS/FS, 125 °C, 3.0 V, 0/1 mA, 10/100/1000 pF. See [extracted measurements](layout/pex/slot_17_rc.md) for separate VIN-step, DC and stability checks. The deterministic suite excludes mismatch. The [separate Monte Carlo screen](verification/README.md) applies the same DC output and standby current limits to each draw. Neither covers package losses or self-heating.

**100 mA is a regulator test condition.** The VOUT pad is for sensing or light loads. The hot harness return exceeds continuous-current limits at full scale. [Physical verification and harness limits](layout/STATUS.md) are separate from the electrical suite.
