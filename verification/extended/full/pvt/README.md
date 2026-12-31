# Extended verification: pvt

MC rows use fixed-corner local mismatch. The 1 nF step window is informational. Errors are retried on resume.

| Bench | Cases | Passed | Failed | Errors | Outside window |
|---|---:|---:|---:|---:|---:|
| [startup](startup.csv) | 135 | 135 | 0 | 0 | 0 |
| [modes](modes.csv) | 45 | 34 | 11 | 0 | 0 |
| [pgood](pgood.csv) | 45 | 45 | 0 | 0 | 0 |
| [codes](codes.csv) | 45 | 31 | 14 | 0 | 0 |
| [vin](vin.csv) | 120 | 120 | 0 | 0 | 0 |
| [psrr](psrr.csv) | 405 | 405 | 0 | 0 | 0 |
| [noise](noise.csv) | 405 | 405 | 0 | 0 | 0 |
| [step-1nf](step-1nf.csv) | 90 | 90 | 0 | 0 | 0 |
