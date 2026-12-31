# Extended verification: mc

MC rows use fixed-corner local mismatch. The 1 nF step window is informational. Errors are retried on resume.

| Bench | Cases | Passed | Failed | Errors | Outside window |
|---|---:|---:|---:|---:|---:|
| [mc-pm](mc-pm.csv) | 600 | 577 | 23 | 0 | 0 |
| [mc-psrr](mc-psrr.csv) | 600 | 484 | 116 | 0 | 0 |
| [mc-step](mc-step.csv) | 60 | 47 | 13 | 0 | 0 |
