# Schematic characterization

Transistor-level characterization of the GF180MCU-D 3.3 V → 1.8 V, 100 mA
LDO and its on-die NMOS load. Except where block RC extraction is noted, these are schematic-level results
with real GF180 MOS, poly and MIM models. The 1.2 V reference and 1 µA bias
are ideal; mismatch, layout parasitics and package models are not included.

The reviewed schematic is commit `2dd0179` (1 kΩ/sq HRES resistors). The
committed result bundle is `results/`; the design-review disposition is
`results/REVIEW.md`.

## Reviewed schematic baseline (before the load reference ECO)

| Check | Fresh full-PVT result | Status |
|---|---|---|
| DC RUN, 0–100 mA external, 45 PVT rows | 1.80040–1.80099 V (0.033%) | PASS |
| DC STANDBY, 0–1 mA, 45 PVT rows | 1.80358–1.82283 V | PASS |
| STANDBY IQ | 19.26 µA worst (20 µA limit) | PASS |
| AC loop gain, 1,080 Tian cases | 1,080 valid; worst PM 62.54° | PASS |
| AC at 0 A external, 135 cases | worst PM 78.90° | PASS |
| Dropout at VIN = 2.1 V, 15 PVT rows | 1.80020–1.80042 V | PASS |
| 100 ns in-run transient, 1↔100 mA | 1.7380–1.8766 V, settled | PASS (settled) |
| Exact 0↔100 mA / 100 ns, 270 PVT cases | 1.6805–1.9596 V, recovery ≤0.034 µs | PASS (provisional gate) |
| Startup/OFF, 7 cases | −7.4 mV to 1.80088 V | PASS |
| RUN↔STANDBY↔RUN | 1.7728–1.8419 V | PASS |
| PGOOD | rising 1.6248 V, falling 1.5341 V | PASS |
| PSRR, 405 cases | 114/405 meet ≥40 dB @1 kHz, ≥20 dB @1 MHz | Provisional FAIL |
| Line regulation, 45 DC cases | 45/45; slope 0.172–0.346 mV/V | PASS |
| Line step, 60 cases, 100 ns | 0/60; 26.1–132.5 mV deviation | Provisional FAIL |
| Output noise, 405 cases | 27.7–34.8 µVrms; 10.6–19.5 nV/√Hz @1 MHz | PASS |
| Analytical loop-gain fixtures | stable/unstable/reversal all correct | PASS |
| Supplementary pulse stability | aborted on `vstby#branch` trap/LTE limit | NOT RUN |

The exact-step gate is **1.62–1.98 V**, not the ±3% DC band. If the application
requires ±3% (1.746–1.854 V) throughout a 100 ns 0↔100 mA step, the measured
1.6805 V minimum and 1.9596 V maximum do not meet it. The proposal leaves the
transient excursion limit provisional.

## Load-current convention and preload

All `ILOAD` values in the benches are **external testbench sink current**.
The on-chip RUN preload (`MPPRE` + `RPRE`) is enabled in RUN and off in
STANDBY/OFF. At 0 A external the 45 RUN DC rows measure 1.80046–1.80099 V and
11.64–17.66 mA of VIN current (including imported bias/reference). That current
is dominated by the preload, not by the external load.

The preload is the specified RUN minimum load. True zero internal load is not
a specified operating mode. A one-off characterization that forced `PREG` high
to turn the preload off regulated in DC but lost phase margin at every PVT
point; it was not accepted as a product mode. Do not remove or disable the
preload without re-running the full AC and exact-step matrices.

The broad matrix keeps `LDENB=1`, so the on-die NMOS load is off and the
regulator sees only the external sink plus the preload. The external 100 mA
benches characterize the regulator, not the load mirror. With extracted RC
models for both `ldo_bias` and `ldo_load` in the otherwise schematic LDO,
the enabled load draws 108.67 mA at TT, 27 °C, VIN=3.3 V and IBIAS=1 µA
(VOUT=1.80055 V). A nominal LDENB toggle gives VOUT=1.714–1.867 V; PGOOD stays high.

## One-command characterization

Inside the IIC-OSIC container after `iic-pdk gf180mcuD`:

```sh
./sim/run_all.sh --full --jobs 8 --load-steps full
# or
make sim
```

This runs the broad matrix, the exact 270-case load-step matrix, PSRR, line,
noise, stability, plots and the committed `results/` bundle. Use `--quick` for
the nominal corner, `--reuse` to rebuild the summary from an existing run, and
`--no-extra` to skip PSRR/line/noise. The runner exits nonzero when an
implemented or provisional gate fails.

Raw decks, logs and per-case `.dat` files stay in the ignored
`.amp/in/run-all/` tree. `results/` contains only summary JSON/CSV/plots and a
manifest with the git SHA, model hashes and tool versions.

## Implemented blocks and interfaces

| Sheet | Logical MOS | Function |
| --- | ---: | --- |
| `ldo_top.sch` | 3 additional | Feedback divider, compensation, RUN preload, hierarchy |
| `ldo_bias.sch` | 10 | Sourced-current entry, EN inverter, separate adaptive replica mirror in RUN |
| `ldo_error_amp.sch` | 14 | NMOS input pair, PMOS mirror, common-source gate driver, OFF clamp |
| `ldo_power_stage.sch` | 3 | 20,000 µm total-width PMOS pass device, gate OFF clamp, output discharge |
| `ldo_softstart.sch` | 1 | 1 MΩ / 20 pF reference ramp and reset switch |
| `ldo_pgood.sch` | 12 | Final-reference comparator, hysteresis, VIN-domain buffer, OFF masking |
| `ldo_startup.sch` | 3 | CC/CGF soft-connect switches, 2 kΩ switched bleed, ENB-RC sequencing |
| `load/ldo_load.sch` | 19 | 16× NMOS and 32× PMOS reference mirrors, 210:1 NMOS output, 17.1 pF gate cap, PGOOD/STBY sequencer |

Total: 65 logical MOS. The load output mirror alone is 210 unit fingers; the
load block has 281 unit devices including the sequencer. Resistors are GF180
poly devices and capacitors are MIM devices; only the external 1.2 V reference
and sourced 1 µA bias remain ideal.

| Pin | Meaning |
| --- | --- |
| `VIN`, `VSS` | Local 3.3 V supply and return; controls remain powered when VOUT is disabled |
| `VREF` | Nominal 1.2 V reference input; assume valid before enabling; not 3.3/5 V tolerant |
| `IBIAS` | Externally **sourced** 1 µA into the bias-entry diode; not a voltage supply |
| `EN` | VIN-domain active-high regulator enable; low clamps the pass gate and discharges VOUT |
| `STBY` | VIN-domain high disables replica adaptation and the preload; EN remains high to regulate |
| `VOUT` | Nominal 1.8 V regulated output; full current stays on die, pad is sense/light-load only |
| `PGOOD` | VIN-domain status, not a package-pad driver; final-reference threshold, low in OFF |
| `LDENB` | VIN-domain active-high load disable; a NAND3 of `LDENB`, `STBY` and `PGOOD` enables the load only in RUN after PGOOD |

EN=1/STBY=0 is RUN; EN=1/STBY=1 is STANDBY; EN=0 is OFF. STANDBY does not
limit the external load to 1 mA; the downstream load controller must enforce
that. OFF is not zero supply current. Missing reference/bias, supply removal
and externally driven VOUT are not safe operating modes established by these
tests.

The on-die load senses the bias-entry diode voltage at `IBIAS`. VIN supplies
the mirrored reference current; VREF no longer supplies it. The load is
self-sequenced and forced off in STANDBY/OFF. With `LDENB=0` from t=0 it stays
off until `PGOOD`, then enables.

## Final PDK-passive values

| Item | Value |
| --- | --- |
| `MPASS` | 50 µm × 0.28 µm, m=400 (20 mm total) |
| Feedback `RTOP`/`RBOT` | 595.9 kΩ / 1,191.6 kΩ, 1 kΩ/sq HRES (`ppolyf_u_1k`) |
| `RZERO` / `RZB` | 400 Ω / 21.54 kΩ (`nplus_u`, 0.5 × 179.5 µm) |
| `CC` / `CGF` | 402 pF / 20 pF MIM |
| `CM` / `CFF` | 10 pF / ~1 pF MIM |
| Preload `MPPRE` | 50 µm × 0.5 µm, m=30; `RPRE` 100 × 34.114 µm poly, ≈119 Ω; ≈14 mA nominal, ≈9 mA hot/slow |
| OFF clamp | `RDIS` 500 Ω, `MNDIS` 20 µm, `MPOFF` 40 µm |
| Startup | CC/CGF PMOS soft-connect, 2 kΩ bleed, ENB RC ramps |

`CC` is 402 pF, not 800 pF. The complete MIM set is 504 pF: `CC` 402 pF,
`CGF` 20 pF, `CM` 10 pF, `CSS` 10 pF, `CSWGC` 15.5 pF, `CSWGCC` 17.1 pF,
`CIREF` 17.1 pF, `CPRE_D` 6 pF, `CMODE_D` 5 pF and `CFF` 1 pF. At the
installed 2 fF/µm² density the bare plate area is about 0.252 mm², roughly 48%
of the 0.526 mm² slot before boundaries, contacts and routing.

## Test methodology

The full matrix uses typical/ff/ss/fs/sf MOS models, −40/27/125 °C and
3.0/3.3/3.6 V. These are characterization points, not an automotive
qualification. Reference/bias accuracy, resistor/capacitor corners and device
mismatch are excluded. The model's statistical switches are both zero.

- **DC:** 101 loads in RUN (0–100 mA) and 101 in STANDBY (0–1 mA) per PVT.
  Checks 1.746–1.854 V. Quiescent current is VIN current minus external load;
  the reported total also includes the imported 1 µA bias and reference current.
- **AC:** 1,080 two-excitation Tian return-ratio measurements: 10 pF/100 pF/1 nF;
  RUN loads 0/10 µA/100 µA/1 mA/10 mA/100 mA and STANDBY 0/1 mA. Zero-DC
  voltage and current sources preserve the closed DC circuit. The two AC
  excitations account for bidirectional loading. The sweep is 1 Hz–1 GHz at
  200 points/decade. Local compensation and adaptive-bias loops remain closed:
  this is an outer-loop measurement, not full multiloop signoff.
- **Dropout:** 100 mA, VIN swept 3.3→1.7 V in 5 mV steps with EN tracking VIN.
  Checks regulation at VIN=2.1 V (300 mV nominal headroom) and reports the
  lowest sampled VIN in the DC accuracy band. Harness-switch loss is excluded.
- **Transients:** typical 3.3 V / 27 °C / 100 pF, independently applied
  0→1→100→1→0 mA with 10 µs and 100 ns edges. The sink tapers below 100 mV
  output so it cannot pull constant current from an unpowered rail. Only
  settled regulation is checked; no transient excursion limit was agreed.
- **Startup/OFF:** no external load, 1.8 kΩ and 18 Ω; selected hot/slow/cold
  corners. Reference/bias and VIN are established before EN. Checks settled
  output, PGOOD low in OFF, and 90% discharge within 10 µs at 100 pF.
- **PGOOD and modes:** nominal comparator up/down ramp checks PGOOD at about
  1.62/1.53 V equivalent output; RUN→STANDBY→RUN at 1 mA. Not a full
  PVT/mismatch or propagation-delay characterization.
- **Exact load steps:** `check_load_steps.py` tests 0→100 mA and 100→0 mA from
  a settled RUN point with a 100 ns linear ramp. It verifies the initial point,
  pre-step regulation, the applied current waveform, every output sample, and
  return to and remaining in the band. The provisional gate is 1.62–1.98 V
  throughout and ≤20 µs recovery. It is a regulator-only behavioral sink, not
  the built internal load.
- **PSRR:** 405 PVT/load/cap cases with a 1 V AC source on VIN. Provisional
  gate ≥40 dB at 1 kHz and ≥20 dB at 1 MHz.
- **Line:** 45 DC VIN sweeps and 60 line-step cases (3.3↔3.0/3.6 V, 100 ns
  edge). Provisional gates ≤5 mV/V, ≤5 mV, ≤20 mV and ≤20 µs.
- **Noise:** 405 PVT/load/cap cases, integrated 10 Hz–100 kHz and spot at
  1 MHz. Provisional gates ≤100 µVrms and ≤100 nV/√Hz.

The PSRR/line/noise limits are provisional and not part of the five-item
proposal.

## Loop-gain and stability validation

`loopgain.py` implements the Tian/Wiedmann two-source method. `VTEST` points
from amplifier input to divider; `ITEST` injects from VSS into the
amplifier-input side. The two runs are (AC voltage, AC current) = (1 V, 0 A)
and (0 V, 1 A). Missing/truncated/multiple unity crossings cannot produce an
automatic pass.

`check_loopgain.py` runs real ngspice fixtures whose loop transfer and
closed-loop characteristic polynomial are known. It checks both probe
orientations, nonzero DC preservation, a stable loop, an unstable loop and
reversed feedback polarity. The fixtures pass.

`check_stability.py` reads saved full-matrix decks and applies small load
pulses with all physical loops closed, monitors VOUT/GATE/PB/EA, reverses the
probe, quadruples frequency resolution, halves the pulse amplitude and halves
the maximum timestep. On this schematic it aborts with `Timestep too small`
on the nominal zero-load RUN pulse (`vstby#branch`), a documented trap/LTE
numerical limit rather than an observed oscillation. The 1,080-case AC matrix
is the stability evidence actually available; the time-domain validation is
not green.

## Known limitations

- **No mismatch/Monte Carlo.** STANDBY IQ passes by only 0.41 µA (19.59 vs
  20 µA). A few hundred statistical DC/IQ/PGOOD/load-current cases are still
  needed before tapeout.
- **No full-chip post-layout simulation.** Only the dedicated load tests above
  substitute extracted load and bias blocks. The broad matrix uses the schematic.
- **The 100 mA floor is a corner result, not a yield guarantee.** The bias and load
  RC models give 106.27–111.06 mA at 1 µA over five MOS corners, −40/27/125 °C
  and VIN=3.0/3.3/3.6 V. Including 0.95 and 1.05 µA gives 101.19–116.29 mA
  over 135 points. The minimum is SS, −40 °C, 3.0 V, 0.95 µA. This does not
  include mismatch, inter-block wiring, package resistance or self-heating.
- **Transient limit is provisional.** The 270 exact-step cases pass 1.62–1.98 V,
  not ±3%. Post-ECO PSRR (119/405) and line-step (0/60) fail their provisional gates.
- **Thin PGOOD/startup coverage.** PGOOD is nominal only; startup has seven
  selected cases and no mismatch/RC corners.
- **No protection.** No current limit, UVLO, thermal shutdown, reverse-current
  blocking, ESD or package/harness model is included.
- **Preload efficiency.** The RUN preload draws 11.6–17.7 mA at 0 A external.
  It is the specified minimum load and must not be removed casually.

## Reproduction

```sh
iic-pdk gf180mcuD
python3 sim/check_loopgain.py --out .amp/in/loopgain-check
python3 sim/run.py --full --jobs 6 --out .amp/in/full-sim
python3 sim/check_load_steps.py --corners typical ff ss fs sf \
  --temps -40 27 125 --volts 3.0 3.3 3.6 --caps-pf 10 100 300 \
  --jobs 6 --out .amp/in/full-sim/load-steps
python3 sim/check_psrr.py --full --jobs 6 --out .amp/in/full-sim/psrr
python3 sim/check_line.py --full --jobs 6 --out .amp/in/full-sim/line
python3 sim/check_noise.py --full --jobs 6 --out .amp/in/full-sim/noise
python3 sim/plot.py .amp/in/full-sim --out .amp/in/full-sim/artifacts
python3 sim/render.py --out .amp/in/full-sim/artifacts
python3 sim/summarize.py --work .amp/in/full-sim --out results \
  --mode full --load-steps full
```

On the host, prefix the command with the container wrapper:

```sh
docker exec \
  -w /foss/designs/current-designs/chipalooza3/gf180mcud_rahulbhagwat_ip_ldo \
  iic-osic-tools_xserver_uid_501 \
  bash -lc 'iic-pdk gf180mcuD; ./sim/run_all.sh --full --load-steps full'
```
