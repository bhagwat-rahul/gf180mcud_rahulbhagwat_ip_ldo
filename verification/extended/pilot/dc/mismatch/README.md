# LDO DC Monte Carlo: mismatch

Seeds 1–2 per condition. Each seed covers 101 load points per mode. Errors count as attempts. Statistics include all completed draws, including failures.

[Per-seed data](samples.csv) · [Inputs](manifest.json)

| Corner | °C | VIN (V) | Pass / attempted | Errors | RUN range (V) | Standby range (V) | Peak IQ mean ± sample SD (µA) | Worst IQ (µA) |
|---|---:|---:|---:|---:|---|---|---|---:|
| tt | 27 | 3.3 | 2/2 | 0 | 1.798769–1.801316 | 1.806949–1.812034 | 16.0421 ± 0.0048 | 16.0455 |
| ss | 27 | 3.3 | 2/2 | 0 | 1.798678–1.801201 | 1.805225–1.810014 | 14.6256 ± 0.0056 | 14.6296 |
| ff | 27 | 3.3 | 2/2 | 0 | 1.798914–1.801481 | 1.809509–1.815081 | 18.1470 ± 0.0015 | 18.1480 |
| sf | 27 | 3.3 | 2/2 | 0 | 1.798822–1.801420 | 1.807129–1.812318 | 16.0228 ± 0.0093 | 16.0293 |
| fs | 27 | 3.3 | 2/2 | 0 | 1.798735–1.801230 | 1.806800–1.811802 | 16.0692 ± 0.0006 | 16.0696 |
