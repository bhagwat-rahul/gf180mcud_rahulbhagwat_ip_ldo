# LDO DC Monte Carlo: process

Seeds 1–300 per condition. Each seed covers 101 load points per mode. Errors count as attempts. Statistics include all completed draws, including failures.

[Per-seed data](samples.csv) · [Inputs](manifest.json)

| Corner | °C | VIN (V) | Pass / attempted | Errors | RUN range (V) | Standby range (V) | Peak IQ mean ± sample SD (µA) | Worst IQ (µA) |
|---|---:|---:|---:|---:|---|---|---|---:|
| statistical | -40 | 3.0 | 299/300 | 0 | 1.800428–1.800630 | 1.804158–1.990686 | 16.7430 ± 0.4127 | 19.7351 |
| statistical | -40 | 3.3 | 299/300 | 0 | 1.800480–1.800691 | 1.804826–2.178105 | 16.8986 ± 0.9217 | 31.4227 |
| statistical | -40 | 3.6 | 300/300 | 0 | 1.800534–1.800760 | 1.805505–1.808013 | 17.0030 ± 0.3796 | 18.1895 |
| statistical | 27 | 3.0 | 300/300 | 0 | 1.800436–1.800664 | 1.805819–1.808891 | 16.1602 ± 0.3400 | 17.2224 |
| statistical | 27 | 3.3 | 300/300 | 0 | 1.800494–1.800737 | 1.806697–1.810115 | 16.2613 ± 0.3415 | 17.3274 |
| statistical | 27 | 3.6 | 300/300 | 0 | 1.800555–1.800824 | 1.807629–1.811485 | 16.4012 ± 0.3443 | 17.4747 |
| statistical | 125 | 3.0 | 300/300 | 0 | 1.800489–1.800819 | 1.808982–1.814649 | 15.6342 ± 0.3326 | 16.7671 |
| statistical | 125 | 3.3 | 300/300 | 0 | 1.800555–1.800907 | 1.810231–1.816604 | 15.7274 ± 0.3356 | 16.8808 |
| statistical | 125 | 3.6 | 300/300 | 0 | 1.800627–1.801018 | 1.811645–1.818957 | 15.8672 ± 0.3410 | 17.0513 |
