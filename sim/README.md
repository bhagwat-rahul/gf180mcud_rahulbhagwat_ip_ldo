# Schematic characterization

Run `make sim` from the repository root in IIC-OSIC tools (Xschem, ngspice, Python and GF180MCU-D). Set `JOBS` to control parallelism. `make sim-quick` runs the nominal configuration instead. Both generate local plots and a measured summary; neither runs layout extraction, LVS, harness EM or thermal checks.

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
