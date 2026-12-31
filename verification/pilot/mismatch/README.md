# LDO DC Monte Carlo: mismatch

Seeds 1–8 per condition. Each seed covers 101 load points per mode. Errors count as attempts. Statistics include all completed draws, including failures.

[Per-seed data](samples.csv) · [Inputs](manifest.json)

| Corner | °C | VIN (V) | Pass / attempted | Errors | RUN range (V) | Standby range (V) | Peak IQ mean ± sample SD (µA) | Worst IQ (µA) |
|---|---:|---:|---:|---:|---|---|---|---:|
| tt | 27 | 3.3 | 8/8 | 0 | 1.798769–1.808946 | 1.806949–1.819852 | 16.4449 ± 0.4921 | 17.4318 |
| ss | 27 | 3.3 | 8/8 | 0 | 1.798678–1.808842 | 1.805225–1.817902 | 15.0115 ± 0.4687 | 15.9470 |
| ff | 27 | 3.3 | 8/8 | 0 | 1.798914–1.809078 | 1.808729–1.822793 | 18.5684 ± 0.5156 | 19.6063 |
| sf | 27 | 3.3 | 8/8 | 0 | 1.798822–1.809097 | 1.807055–1.820182 | 16.4158 ± 0.4857 | 17.3972 |
| fs | 27 | 3.3 | 8/8 | 0 | 1.798735–1.808811 | 1.806800–1.819575 | 16.4819 ± 0.4984 | 17.4737 |
