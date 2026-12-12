# Running the LDO tests

Run `make test` (also `make sim`) from the repository root inside IIC-OSIC with GF180MCU-D, Xschem, ngspice, Python, NumPy and Matplotlib. Use `make test JOBS=4` to limit parallelism. Allow several GB for raw simulation data.

| Command | Coverage | Local report |
|---|---|---|
| `make test` | Full schematic suite, including 270 load steps, plus 12 extracted PSRR cases | `results/SUMMARY.md` |
| `make sim-quick` | Nominal schematic subset plus three-point load-code and VIN-step checks | `results/quick/SUMMARY.md` |
| `python3 sim/check_psrr.py --slot-pex --out .amp/in/slot-psrr` | Only the saved slot RC deck, SS and FS at 125 °C, 3 V, 0/1 mA and 10/100/1000 pF | `.amp/in/slot-psrr/results.json` |

The runner continues after a bench fails and returns nonzero at the end. Inspect the indicated log and `manifest.json` for tool versions and exit codes. Neither suite runs extraction, LVS, harness EM or thermal checks.

`run.py` netlists the editable `ldo_tb.sch`. The full matrix covers TT/FF/SS/FS/SF, −40/27/125 °C and 3.0/3.3/3.6 V. The bias and reference are ideal. External load is a testbench sink: zero external load in RUN still includes the internal preload. The 100 mA external-sink test characterizes the regulator; it is not permission to draw 100 mA through the sense pad.

| Bench | Measurement |
|---|---|
| `run.py` | RUN/standby DC output, standby current, dropout, startup/OFF, mode transitions and PGOOD. Two-source Tian AC measures outer-loop gain at 10, 100 and 1000 pF; local loops remain closed. |
| `check_load_codes.py` | Measures the current entering `ldo_load` from VOUT for every static code at cold SS, nominal TT and hot FF. Checks regulation, monotonic steps, ≥100 mA at full scale, and that `LDENB`, standby and regulator-off override full scale. |
| `check_load_steps.py` | Settled 0↔100 mA transitions with 100 ns edges. Checks stimulus, excursions (1.62–1.98 V) and recovery. |
| `check_psrr.py`, `check_noise.py` | Small-signal VIN rejection at 1 kHz and 1 MHz; integrated and spot output noise. |
| `check_line.py` | DC line regulation and both directions of a 300 mV VIN step in 100 ns. Maximum output excursion: 40 mV; maximum recovery time: 20 µs. |
| `check_loopgain.py`, `check_stability.py` | Analytical return-ratio controls and supplementary refined AC / closed-loop pulse checks. A numerical abort is not a pass. |

The runner prints the local summary location. The broad matrix and standalone checks report separately. For physical measurements, use the [full-slot extraction notes](../layout/pex/slot_17_rc.md).
