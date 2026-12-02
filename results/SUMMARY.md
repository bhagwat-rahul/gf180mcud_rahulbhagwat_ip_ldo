# LDO characterization results

Generated: `2026-12-02T14:06:03.970974+00:00`  
Git: `4bc1fd4e396529a2f66f6d22d5228d6c8fd83141`  
Mode: **full**; exact load-step matrix: **full**  
PDK: `/foss/pdks` / `gf180mcuD`  
Runner: `sim/run_all.sh --full --load-steps full`  
Regenerate from this run: `sim/run_all.sh --full --reuse --load-steps full`

This bundle contains only summary artifacts. Raw decks, logs and per-case `.dat` files stay in `.amp/in/run-all/`.

## Verdict

- Broad DC/AC/dropout/transient/startup/PGOOD matrix: **PASS**
- Exact 0↔100 mA / 100 ns load steps: **PASS**
- Stability numerical validation: **ABORTED (known trap/LTE limit)**
- Analytical loop-gain fixtures: **PASS**
- PSRR (provisional): **FAIL**
- Line regulation/transient (provisional): **FAIL**
- Output noise (provisional): **PASS**

## Load-current convention and 0 A external

All load currents in this bundle are **external testbench sink current**. The RUN preload (`MPPRE` + `RPRE`) is on in RUN and off in STANDBY/OFF, so a "0 mA" point is 0 A external, not zero total supply current. The preload is the specified RUN minimum load; true zero internal load is not a specified operating mode.

| 0 A external, preload on | Result |
|---|---|
| DC VOUT, 45 PVT rows | 1.80046 V – 1.80099 V |
| RUN supply current, VIN + imported bias/reference | 11.64 mA – 17.66 mA |
| AC at 0 A external, 135 cases | worst PM 78.90° (`ac_ss_-40_3.6_1e-09_0_0`) |

## Broad matrix

| Check | Result | Status |
|---|---|---|
| DC RUN (0–100 mA), 45 PVT rows | 1.80040 V – 1.80099 V | PASS |
| DC STANDBY (0–1 mA), 45 PVT rows | 1.80358 V – 1.82283 V | PASS |
| STANDBY IQ | worst 19.26 µA | PASS |
| AC loop gain, 1080 cases (1080 valid) | worst PM 62.54° (ac_ss_-40_3.6_1e-09_0_1) | PASS |
| Dropout at VIN=2.1 V, 15 PVT rows | 1.80020 V – 1.80042 V | PASS |
| In-run transient, 10 µs edge | 1.7993 V – 1.8017 V | PASS (settled) |
| In-run transient, 100 ns edge (1↔100 mA) | 1.7380 V – 1.8766 V | PASS (settled) |
| Startup/OFF, 7 cases | -0.0074 V – 1.80088 V | PASS |
| RUN↔STANDBY↔RUN | 1.7728 V – 1.8419 V | PASS |
| PGOOD | rising 1.6248 V, falling 1.5341 V | PASS |

## Exact 0↔100 mA / 100 ns load step

Provisional engineering gate: VOUT 1.62–1.98 V, recovery ≤20 µs.

| Case | Direction | Min | Max | Recovery | Status |
|---|---|---|---|---|---|
| typical/-40.0 °C/3.0 V/10.0 pF | up | 1.7535 V | 1.8067 V | 0.00 µs | PASS |
| typical/-40.0 °C/3.0 V/10.0 pF | down | 1.7938 V | 1.8573 V | 0.00 µs | PASS |
| typical/-40.0 °C/3.0 V/100.0 pF | up | 1.7532 V | 1.8068 V | 0.00 µs | PASS |
| typical/-40.0 °C/3.0 V/100.0 pF | down | 1.7936 V | 1.8566 V | 0.00 µs | PASS |
| typical/-40.0 °C/3.0 V/300.0 pF | up | 1.7520 V | 1.8068 V | 0.00 µs | PASS |
| typical/-40.0 °C/3.0 V/300.0 pF | down | 1.7930 V | 1.8554 V | 0.00 µs | PASS |
| typical/-40.0 °C/3.3 V/10.0 pF | up | 1.7547 V | 1.8068 V | 0.00 µs | PASS |
| typical/-40.0 °C/3.3 V/10.0 pF | down | 1.7939 V | 1.8555 V | 0.00 µs | PASS |
| typical/-40.0 °C/3.3 V/100.0 pF | up | 1.7544 V | 1.8069 V | 0.00 µs | PASS |
| typical/-40.0 °C/3.3 V/100.0 pF | down | 1.7937 V | 1.8549 V | 0.00 µs | PASS |
| typical/-40.0 °C/3.3 V/300.0 pF | up | 1.7531 V | 1.8070 V | 0.00 µs | PASS |
| typical/-40.0 °C/3.3 V/300.0 pF | down | 1.7931 V | 1.8537 V | 0.00 µs | PASS |
| typical/-40.0 °C/3.6 V/10.0 pF | up | 1.7559 V | 1.8069 V | 0.00 µs | PASS |
| typical/-40.0 °C/3.6 V/10.0 pF | down | 1.7940 V | 1.8540 V | 0.00 µs | PASS |
| typical/-40.0 °C/3.6 V/100.0 pF | up | 1.7556 V | 1.8069 V | 0.00 µs | PASS |
| typical/-40.0 °C/3.6 V/100.0 pF | down | 1.7938 V | 1.8534 V | 0.00 µs | PASS |
| typical/-40.0 °C/3.6 V/300.0 pF | up | 1.7542 V | 1.8070 V | 0.00 µs | PASS |
| typical/-40.0 °C/3.6 V/300.0 pF | down | 1.7933 V | 1.8522 V | 0.00 µs | PASS |
| typical/27.0 °C/3.0 V/10.0 pF | up | 1.7340 V | 1.8080 V | 0.00 µs | PASS |
| typical/27.0 °C/3.0 V/10.0 pF | down | 1.7919 V | 1.8845 V | 0.01 µs | PASS |
| typical/27.0 °C/3.0 V/100.0 pF | up | 1.7335 V | 1.8080 V | 0.00 µs | PASS |
| typical/27.0 °C/3.0 V/100.0 pF | down | 1.7917 V | 1.8834 V | 0.01 µs | PASS |
| typical/27.0 °C/3.0 V/300.0 pF | up | 1.7325 V | 1.8081 V | 0.00 µs | PASS |
| typical/27.0 °C/3.0 V/300.0 pF | down | 1.7910 V | 1.8815 V | 0.01 µs | PASS |
| typical/27.0 °C/3.3 V/10.0 pF | up | 1.7355 V | 1.8082 V | 0.00 µs | PASS |
| typical/27.0 °C/3.3 V/10.0 pF | down | 1.7920 V | 1.8822 V | 0.01 µs | PASS |
| typical/27.0 °C/3.3 V/100.0 pF | up | 1.7351 V | 1.8082 V | 0.00 µs | PASS |
| typical/27.0 °C/3.3 V/100.0 pF | down | 1.7918 V | 1.8811 V | 0.01 µs | PASS |
| typical/27.0 °C/3.3 V/300.0 pF | up | 1.7340 V | 1.8083 V | 0.00 µs | PASS |
| typical/27.0 °C/3.3 V/300.0 pF | down | 1.7911 V | 1.8792 V | 0.01 µs | PASS |
| typical/27.0 °C/3.6 V/10.0 pF | up | 1.7370 V | 1.8083 V | 0.00 µs | PASS |
| typical/27.0 °C/3.6 V/10.0 pF | down | 1.7922 V | 1.8802 V | 0.01 µs | PASS |
| typical/27.0 °C/3.6 V/100.0 pF | up | 1.7365 V | 1.8083 V | 0.00 µs | PASS |
| typical/27.0 °C/3.6 V/100.0 pF | down | 1.7920 V | 1.8791 V | 0.01 µs | PASS |
| typical/27.0 °C/3.6 V/300.0 pF | up | 1.7355 V | 1.8084 V | 0.00 µs | PASS |
| typical/27.0 °C/3.6 V/300.0 pF | down | 1.7913 V | 1.8772 V | 0.01 µs | PASS |
| typical/125.0 °C/3.0 V/10.0 pF | up | 1.7028 V | 1.8090 V | 0.00 µs | PASS |
| typical/125.0 °C/3.0 V/10.0 pF | down | 1.7888 V | 1.9280 V | 0.02 µs | PASS |
| typical/125.0 °C/3.0 V/100.0 pF | up | 1.7021 V | 1.8090 V | 0.00 µs | PASS |
| typical/125.0 °C/3.0 V/100.0 pF | down | 1.7885 V | 1.9263 V | 0.02 µs | PASS |
| typical/125.0 °C/3.0 V/300.0 pF | up | 1.7005 V | 1.8091 V | 0.00 µs | PASS |
| typical/125.0 °C/3.0 V/300.0 pF | down | 1.7879 V | 1.9234 V | 0.02 µs | PASS |
| typical/125.0 °C/3.3 V/10.0 pF | up | 1.7049 V | 1.8093 V | 0.00 µs | PASS |
| typical/125.0 °C/3.3 V/10.0 pF | down | 1.7889 V | 1.9250 V | 0.02 µs | PASS |
| typical/125.0 °C/3.3 V/100.0 pF | up | 1.7042 V | 1.8094 V | 0.00 µs | PASS |
| typical/125.0 °C/3.3 V/100.0 pF | down | 1.7886 V | 1.9234 V | 0.02 µs | PASS |
| typical/125.0 °C/3.3 V/300.0 pF | up | 1.7026 V | 1.8094 V | 0.00 µs | PASS |
| typical/125.0 °C/3.3 V/300.0 pF | down | 1.7880 V | 1.9204 V | 0.02 µs | PASS |
| typical/125.0 °C/3.6 V/10.0 pF | up | 1.7069 V | 1.8095 V | 0.00 µs | PASS |
| typical/125.0 °C/3.6 V/10.0 pF | down | 1.7891 V | 1.9224 V | 0.02 µs | PASS |
| typical/125.0 °C/3.6 V/100.0 pF | up | 1.7061 V | 1.8095 V | 0.00 µs | PASS |
| typical/125.0 °C/3.6 V/100.0 pF | down | 1.7888 V | 1.9207 V | 0.02 µs | PASS |
| typical/125.0 °C/3.6 V/300.0 pF | up | 1.7046 V | 1.8096 V | 0.00 µs | PASS |
| typical/125.0 °C/3.6 V/300.0 pF | down | 1.7882 V | 1.9178 V | 0.02 µs | PASS |
| ff/-40.0 °C/3.0 V/10.0 pF | up | 1.7623 V | 1.8068 V | 0.00 µs | PASS |
| ff/-40.0 °C/3.0 V/10.0 pF | down | 1.7939 V | 1.8435 V | 0.00 µs | PASS |
| ff/-40.0 °C/3.0 V/100.0 pF | up | 1.7621 V | 1.8069 V | 0.00 µs | PASS |
| ff/-40.0 °C/3.0 V/100.0 pF | down | 1.7938 V | 1.8432 V | 0.00 µs | PASS |
| ff/-40.0 °C/3.0 V/300.0 pF | up | 1.7614 V | 1.8069 V | 0.00 µs | PASS |
| ff/-40.0 °C/3.0 V/300.0 pF | down | 1.7935 V | 1.8425 V | 0.00 µs | PASS |
| ff/-40.0 °C/3.3 V/10.0 pF | up | 1.7633 V | 1.8069 V | 0.00 µs | PASS |
| ff/-40.0 °C/3.3 V/10.0 pF | down | 1.7940 V | 1.8422 V | 0.00 µs | PASS |
| ff/-40.0 °C/3.3 V/100.0 pF | up | 1.7630 V | 1.8070 V | 0.00 µs | PASS |
| ff/-40.0 °C/3.3 V/100.0 pF | down | 1.7939 V | 1.8419 V | 0.00 µs | PASS |
| ff/-40.0 °C/3.3 V/300.0 pF | up | 1.7623 V | 1.8070 V | 0.00 µs | PASS |
| ff/-40.0 °C/3.3 V/300.0 pF | down | 1.7936 V | 1.8413 V | 0.00 µs | PASS |
| ff/-40.0 °C/3.6 V/10.0 pF | up | 1.7642 V | 1.8070 V | 0.00 µs | PASS |
| ff/-40.0 °C/3.6 V/10.0 pF | down | 1.7942 V | 1.8411 V | 0.00 µs | PASS |
| ff/-40.0 °C/3.6 V/100.0 pF | up | 1.7640 V | 1.8070 V | 0.00 µs | PASS |
| ff/-40.0 °C/3.6 V/100.0 pF | down | 1.7941 V | 1.8407 V | 0.00 µs | PASS |
| ff/-40.0 °C/3.6 V/300.0 pF | up | 1.7632 V | 1.8071 V | 0.00 µs | PASS |
| ff/-40.0 °C/3.6 V/300.0 pF | down | 1.7937 V | 1.8401 V | 0.00 µs | PASS |
| ff/27.0 °C/3.0 V/10.0 pF | up | 1.7461 V | 1.8084 V | 0.00 µs | PASS |
| ff/27.0 °C/3.0 V/10.0 pF | down | 1.7919 V | 1.8655 V | 0.00 µs | PASS |
| ff/27.0 °C/3.0 V/100.0 pF | up | 1.7457 V | 1.8084 V | 0.00 µs | PASS |
| ff/27.0 °C/3.0 V/100.0 pF | down | 1.7917 V | 1.8649 V | 0.00 µs | PASS |
| ff/27.0 °C/3.0 V/300.0 pF | up | 1.7449 V | 1.8085 V | 0.00 µs | PASS |
| ff/27.0 °C/3.0 V/300.0 pF | down | 1.7914 V | 1.8638 V | 0.01 µs | PASS |
| ff/27.0 °C/3.3 V/10.0 pF | up | 1.7473 V | 1.8085 V | 0.00 µs | PASS |
| ff/27.0 °C/3.3 V/10.0 pF | down | 1.7920 V | 1.8637 V | 0.00 µs | PASS |
| ff/27.0 °C/3.3 V/100.0 pF | up | 1.7469 V | 1.8086 V | 0.00 µs | PASS |
| ff/27.0 °C/3.3 V/100.0 pF | down | 1.7918 V | 1.8632 V | 0.00 µs | PASS |
| ff/27.0 °C/3.3 V/300.0 pF | up | 1.7462 V | 1.8086 V | 0.00 µs | PASS |
| ff/27.0 °C/3.3 V/300.0 pF | down | 1.7915 V | 1.8620 V | 0.00 µs | PASS |
| ff/27.0 °C/3.6 V/10.0 pF | up | 1.7486 V | 1.8086 V | 0.00 µs | PASS |
| ff/27.0 °C/3.6 V/10.0 pF | down | 1.7922 V | 1.8621 V | 0.00 µs | PASS |
| ff/27.0 °C/3.6 V/100.0 pF | up | 1.7482 V | 1.8086 V | 0.00 µs | PASS |
| ff/27.0 °C/3.6 V/100.0 pF | down | 1.7920 V | 1.8615 V | 0.00 µs | PASS |
| ff/27.0 °C/3.6 V/300.0 pF | up | 1.7474 V | 1.8087 V | 0.00 µs | PASS |
| ff/27.0 °C/3.6 V/300.0 pF | down | 1.7917 V | 1.8604 V | 0.00 µs | PASS |
| ff/125.0 °C/3.0 V/10.0 pF | up | 1.7200 V | 1.8099 V | 0.00 µs | PASS |
| ff/125.0 °C/3.0 V/10.0 pF | down | 1.7881 V | 1.9023 V | 0.02 µs | PASS |
| ff/125.0 °C/3.0 V/100.0 pF | up | 1.7195 V | 1.8100 V | 0.00 µs | PASS |
| ff/125.0 °C/3.0 V/100.0 pF | down | 1.7879 V | 1.9013 V | 0.02 µs | PASS |
| ff/125.0 °C/3.0 V/300.0 pF | up | 1.7183 V | 1.8101 V | 0.00 µs | PASS |
| ff/125.0 °C/3.0 V/300.0 pF | down | 1.7873 V | 1.8993 V | 0.02 µs | PASS |
| ff/125.0 °C/3.3 V/10.0 pF | up | 1.7217 V | 1.8102 V | 0.00 µs | PASS |
| ff/125.0 °C/3.3 V/10.0 pF | down | 1.7882 V | 1.9000 V | 0.01 µs | PASS |
| ff/125.0 °C/3.3 V/100.0 pF | up | 1.7211 V | 1.8102 V | 0.00 µs | PASS |
| ff/125.0 °C/3.3 V/100.0 pF | down | 1.7880 V | 1.8990 V | 0.01 µs | PASS |
| ff/125.0 °C/3.3 V/300.0 pF | up | 1.7200 V | 1.8103 V | 0.00 µs | PASS |
| ff/125.0 °C/3.3 V/300.0 pF | down | 1.7874 V | 1.8971 V | 0.02 µs | PASS |
| ff/125.0 °C/3.6 V/10.0 pF | up | 1.7234 V | 1.8103 V | 0.00 µs | PASS |
| ff/125.0 °C/3.6 V/10.0 pF | down | 1.7884 V | 1.8979 V | 0.01 µs | PASS |
| ff/125.0 °C/3.6 V/100.0 pF | up | 1.7229 V | 1.8104 V | 0.00 µs | PASS |
| ff/125.0 °C/3.6 V/100.0 pF | down | 1.7882 V | 1.8969 V | 0.01 µs | PASS |
| ff/125.0 °C/3.6 V/300.0 pF | up | 1.7217 V | 1.8105 V | 0.00 µs | PASS |
| ff/125.0 °C/3.6 V/300.0 pF | down | 1.7876 V | 1.8950 V | 0.02 µs | PASS |
| ss/-40.0 °C/3.0 V/10.0 pF | up | 1.7434 V | 1.8052 V | 0.00 µs | PASS |
| ss/-40.0 °C/3.0 V/10.0 pF | down | 1.7938 V | 1.8752 V | 0.01 µs | PASS |
| ss/-40.0 °C/3.0 V/100.0 pF | up | 1.7431 V | 1.8052 V | 0.00 µs | PASS |
| ss/-40.0 °C/3.0 V/100.0 pF | down | 1.7935 V | 1.8741 V | 0.01 µs | PASS |
| ss/-40.0 °C/3.0 V/300.0 pF | up | 1.7414 V | 1.8053 V | 0.00 µs | PASS |
| ss/-40.0 °C/3.0 V/300.0 pF | down | 1.7924 V | 1.8722 V | 0.01 µs | PASS |
| ss/-40.0 °C/3.3 V/10.0 pF | up | 1.7450 V | 1.8053 V | 0.00 µs | PASS |
| ss/-40.0 °C/3.3 V/10.0 pF | down | 1.7940 V | 1.8730 V | 0.01 µs | PASS |
| ss/-40.0 °C/3.3 V/100.0 pF | up | 1.7446 V | 1.8053 V | 0.00 µs | PASS |
| ss/-40.0 °C/3.3 V/100.0 pF | down | 1.7937 V | 1.8720 V | 0.01 µs | PASS |
| ss/-40.0 °C/3.3 V/300.0 pF | up | 1.7429 V | 1.8054 V | 0.00 µs | PASS |
| ss/-40.0 °C/3.3 V/300.0 pF | down | 1.7927 V | 1.8701 V | 0.01 µs | PASS |
| ss/-40.0 °C/3.6 V/10.0 pF | up | 1.7463 V | 1.8054 V | 0.00 µs | PASS |
| ss/-40.0 °C/3.6 V/10.0 pF | down | 1.7941 V | 1.8712 V | 0.00 µs | PASS |
| ss/-40.0 °C/3.6 V/100.0 pF | up | 1.7459 V | 1.8054 V | 0.00 µs | PASS |
| ss/-40.0 °C/3.6 V/100.0 pF | down | 1.7938 V | 1.8702 V | 0.01 µs | PASS |
| ss/-40.0 °C/3.6 V/300.0 pF | up | 1.7442 V | 1.8055 V | 0.00 µs | PASS |
| ss/-40.0 °C/3.6 V/300.0 pF | down | 1.7929 V | 1.8683 V | 0.01 µs | PASS |
| ss/27.0 °C/3.0 V/10.0 pF | up | 1.7203 V | 1.8060 V | 0.00 µs | PASS |
| ss/27.0 °C/3.0 V/10.0 pF | down | 1.7921 V | 1.9082 V | 0.02 µs | PASS |
| ss/27.0 °C/3.0 V/100.0 pF | up | 1.7197 V | 1.8061 V | 0.00 µs | PASS |
| ss/27.0 °C/3.0 V/100.0 pF | down | 1.7917 V | 1.9066 V | 0.02 µs | PASS |
| ss/27.0 °C/3.0 V/300.0 pF | up | 1.7184 V | 1.8061 V | 0.00 µs | PASS |
| ss/27.0 °C/3.0 V/300.0 pF | down | 1.7905 V | 1.9038 V | 0.02 µs | PASS |
| ss/27.0 °C/3.3 V/10.0 pF | up | 1.7223 V | 1.8062 V | 0.00 µs | PASS |
| ss/27.0 °C/3.3 V/10.0 pF | down | 1.7922 V | 1.9055 V | 0.01 µs | PASS |
| ss/27.0 °C/3.3 V/100.0 pF | up | 1.7217 V | 1.8062 V | 0.00 µs | PASS |
| ss/27.0 °C/3.3 V/100.0 pF | down | 1.7918 V | 1.9038 V | 0.01 µs | PASS |
| ss/27.0 °C/3.3 V/300.0 pF | up | 1.7204 V | 1.8063 V | 0.00 µs | PASS |
| ss/27.0 °C/3.3 V/300.0 pF | down | 1.7906 V | 1.9011 V | 0.02 µs | PASS |
| ss/27.0 °C/3.6 V/10.0 pF | up | 1.7240 V | 1.8063 V | 0.00 µs | PASS |
| ss/27.0 °C/3.6 V/10.0 pF | down | 1.7924 V | 1.9032 V | 0.01 µs | PASS |
| ss/27.0 °C/3.6 V/100.0 pF | up | 1.7235 V | 1.8063 V | 0.00 µs | PASS |
| ss/27.0 °C/3.6 V/100.0 pF | down | 1.7920 V | 1.9016 V | 0.01 µs | PASS |
| ss/27.0 °C/3.6 V/300.0 pF | up | 1.7220 V | 1.8064 V | 0.00 µs | PASS |
| ss/27.0 °C/3.6 V/300.0 pF | down | 1.7908 V | 1.8988 V | 0.02 µs | PASS |
| ss/125.0 °C/3.0 V/10.0 pF | up | 1.6834 V | 1.8066 V | 0.01 µs | PASS |
| ss/125.0 °C/3.0 V/10.0 pF | down | 1.7896 V | 1.9596 V | 0.03 µs | PASS |
| ss/125.0 °C/3.0 V/100.0 pF | up | 1.6825 V | 1.8066 V | 0.01 µs | PASS |
| ss/125.0 °C/3.0 V/100.0 pF | down | 1.7893 V | 1.9572 V | 0.03 µs | PASS |
| ss/125.0 °C/3.0 V/300.0 pF | up | 1.6805 V | 1.8067 V | 0.01 µs | PASS |
| ss/125.0 °C/3.0 V/300.0 pF | down | 1.7885 V | 1.9531 V | 0.03 µs | PASS |
| ss/125.0 °C/3.3 V/10.0 pF | up | 1.6861 V | 1.8069 V | 0.01 µs | PASS |
| ss/125.0 °C/3.3 V/10.0 pF | down | 1.7896 V | 1.9562 V | 0.03 µs | PASS |
| ss/125.0 °C/3.3 V/100.0 pF | up | 1.6851 V | 1.8069 V | 0.01 µs | PASS |
| ss/125.0 °C/3.3 V/100.0 pF | down | 1.7894 V | 1.9538 V | 0.03 µs | PASS |
| ss/125.0 °C/3.3 V/300.0 pF | up | 1.6832 V | 1.8070 V | 0.01 µs | PASS |
| ss/125.0 °C/3.3 V/300.0 pF | down | 1.7884 V | 1.9496 V | 0.03 µs | PASS |
| ss/125.0 °C/3.6 V/10.0 pF | up | 1.6884 V | 1.8070 V | 0.01 µs | PASS |
| ss/125.0 °C/3.6 V/10.0 pF | down | 1.7898 V | 1.9533 V | 0.03 µs | PASS |
| ss/125.0 °C/3.6 V/100.0 pF | up | 1.6875 V | 1.8071 V | 0.01 µs | PASS |
| ss/125.0 °C/3.6 V/100.0 pF | down | 1.7895 V | 1.9509 V | 0.03 µs | PASS |
| ss/125.0 °C/3.6 V/300.0 pF | up | 1.6856 V | 1.8071 V | 0.01 µs | PASS |
| ss/125.0 °C/3.6 V/300.0 pF | down | 1.7886 V | 1.9467 V | 0.03 µs | PASS |
| fs/-40.0 °C/3.0 V/10.0 pF | up | 1.7513 V | 1.8068 V | 0.00 µs | PASS |
| fs/-40.0 °C/3.0 V/10.0 pF | down | 1.7935 V | 1.8609 V | 0.00 µs | PASS |
| fs/-40.0 °C/3.0 V/100.0 pF | up | 1.7510 V | 1.8068 V | 0.00 µs | PASS |
| fs/-40.0 °C/3.0 V/100.0 pF | down | 1.7933 V | 1.8601 V | 0.00 µs | PASS |
| fs/-40.0 °C/3.0 V/300.0 pF | up | 1.7497 V | 1.8069 V | 0.00 µs | PASS |
| fs/-40.0 °C/3.0 V/300.0 pF | down | 1.7925 V | 1.8587 V | 0.00 µs | PASS |
| fs/-40.0 °C/3.3 V/10.0 pF | up | 1.7527 V | 1.8069 V | 0.00 µs | PASS |
| fs/-40.0 °C/3.3 V/10.0 pF | down | 1.7936 V | 1.8588 V | 0.00 µs | PASS |
| fs/-40.0 °C/3.3 V/100.0 pF | up | 1.7523 V | 1.8069 V | 0.00 µs | PASS |
| fs/-40.0 °C/3.3 V/100.0 pF | down | 1.7934 V | 1.8581 V | 0.00 µs | PASS |
| fs/-40.0 °C/3.3 V/300.0 pF | up | 1.7510 V | 1.8070 V | 0.00 µs | PASS |
| fs/-40.0 °C/3.3 V/300.0 pF | down | 1.7926 V | 1.8568 V | 0.00 µs | PASS |
| fs/-40.0 °C/3.6 V/10.0 pF | up | 1.7539 V | 1.8070 V | 0.00 µs | PASS |
| fs/-40.0 °C/3.6 V/10.0 pF | down | 1.7937 V | 1.8572 V | 0.00 µs | PASS |
| fs/-40.0 °C/3.6 V/100.0 pF | up | 1.7536 V | 1.8070 V | 0.00 µs | PASS |
| fs/-40.0 °C/3.6 V/100.0 pF | down | 1.7935 V | 1.8565 V | 0.00 µs | PASS |
| fs/-40.0 °C/3.6 V/300.0 pF | up | 1.7522 V | 1.8071 V | 0.00 µs | PASS |
| fs/-40.0 °C/3.6 V/300.0 pF | down | 1.7928 V | 1.8551 V | 0.00 µs | PASS |
| fs/27.0 °C/3.0 V/10.0 pF | up | 1.7310 V | 1.8080 V | 0.00 µs | PASS |
| fs/27.0 °C/3.0 V/10.0 pF | down | 1.7916 V | 1.8893 V | 0.01 µs | PASS |
| fs/27.0 °C/3.0 V/100.0 pF | up | 1.7304 V | 1.8080 V | 0.00 µs | PASS |
| fs/27.0 °C/3.0 V/100.0 pF | down | 1.7914 V | 1.8882 V | 0.01 µs | PASS |
| fs/27.0 °C/3.0 V/300.0 pF | up | 1.7294 V | 1.8081 V | 0.00 µs | PASS |
| fs/27.0 °C/3.0 V/300.0 pF | down | 1.7905 V | 1.8861 V | 0.01 µs | PASS |
| fs/27.0 °C/3.3 V/10.0 pF | up | 1.7327 V | 1.8082 V | 0.00 µs | PASS |
| fs/27.0 °C/3.3 V/10.0 pF | down | 1.7917 V | 1.8867 V | 0.01 µs | PASS |
| fs/27.0 °C/3.3 V/100.0 pF | up | 1.7323 V | 1.8083 V | 0.00 µs | PASS |
| fs/27.0 °C/3.3 V/100.0 pF | down | 1.7914 V | 1.8856 V | 0.01 µs | PASS |
| fs/27.0 °C/3.3 V/300.0 pF | up | 1.7312 V | 1.8084 V | 0.00 µs | PASS |
| fs/27.0 °C/3.3 V/300.0 pF | down | 1.7906 V | 1.8835 V | 0.01 µs | PASS |
| fs/27.0 °C/3.6 V/10.0 pF | up | 1.7343 V | 1.8084 V | 0.00 µs | PASS |
| fs/27.0 °C/3.6 V/10.0 pF | down | 1.7918 V | 1.8845 V | 0.01 µs | PASS |
| fs/27.0 °C/3.6 V/100.0 pF | up | 1.7338 V | 1.8084 V | 0.00 µs | PASS |
| fs/27.0 °C/3.6 V/100.0 pF | down | 1.7915 V | 1.8834 V | 0.01 µs | PASS |
| fs/27.0 °C/3.6 V/300.0 pF | up | 1.7327 V | 1.8085 V | 0.00 µs | PASS |
| fs/27.0 °C/3.6 V/300.0 pF | down | 1.7907 V | 1.8813 V | 0.01 µs | PASS |
| fs/125.0 °C/3.0 V/10.0 pF | up | 1.6986 V | 1.8090 V | 0.00 µs | PASS |
| fs/125.0 °C/3.0 V/10.0 pF | down | 1.7885 V | 1.9344 V | 0.02 µs | PASS |
| fs/125.0 °C/3.0 V/100.0 pF | up | 1.6978 V | 1.8090 V | 0.00 µs | PASS |
| fs/125.0 °C/3.0 V/100.0 pF | down | 1.7883 V | 1.9326 V | 0.02 µs | PASS |
| fs/125.0 °C/3.0 V/300.0 pF | up | 1.6962 V | 1.8091 V | 0.00 µs | PASS |
| fs/125.0 °C/3.0 V/300.0 pF | down | 1.7876 V | 1.9294 V | 0.03 µs | PASS |
| fs/125.0 °C/3.3 V/10.0 pF | up | 1.7009 V | 1.8094 V | 0.00 µs | PASS |
| fs/125.0 °C/3.3 V/10.0 pF | down | 1.7885 V | 1.9310 V | 0.02 µs | PASS |
| fs/125.0 °C/3.3 V/100.0 pF | up | 1.7002 V | 1.8094 V | 0.00 µs | PASS |
| fs/125.0 °C/3.3 V/100.0 pF | down | 1.7883 V | 1.9292 V | 0.02 µs | PASS |
| fs/125.0 °C/3.3 V/300.0 pF | up | 1.6985 V | 1.8095 V | 0.00 µs | PASS |
| fs/125.0 °C/3.3 V/300.0 pF | down | 1.7876 V | 1.9261 V | 0.02 µs | PASS |
| fs/125.0 °C/3.6 V/10.0 pF | up | 1.7031 V | 1.8097 V | 0.00 µs | PASS |
| fs/125.0 °C/3.6 V/10.0 pF | down | 1.7887 V | 1.9281 V | 0.02 µs | PASS |
| fs/125.0 °C/3.6 V/100.0 pF | up | 1.7023 V | 1.8097 V | 0.00 µs | PASS |
| fs/125.0 °C/3.6 V/100.0 pF | down | 1.7884 V | 1.9263 V | 0.02 µs | PASS |
| fs/125.0 °C/3.6 V/300.0 pF | up | 1.7007 V | 1.8098 V | 0.00 µs | PASS |
| fs/125.0 °C/3.6 V/300.0 pF | down | 1.7877 V | 1.9231 V | 0.02 µs | PASS |
| sf/-40.0 °C/3.0 V/10.0 pF | up | 1.7552 V | 1.8059 V | 0.00 µs | PASS |
| sf/-40.0 °C/3.0 V/10.0 pF | down | 1.7942 V | 1.8553 V | 0.00 µs | PASS |
| sf/-40.0 °C/3.0 V/100.0 pF | up | 1.7549 V | 1.8060 V | 0.00 µs | PASS |
| sf/-40.0 °C/3.0 V/100.0 pF | down | 1.7941 V | 1.8547 V | 0.00 µs | PASS |
| sf/-40.0 °C/3.0 V/300.0 pF | up | 1.7538 V | 1.8060 V | 0.00 µs | PASS |
| sf/-40.0 °C/3.0 V/300.0 pF | down | 1.7936 V | 1.8535 V | 0.00 µs | PASS |
| sf/-40.0 °C/3.3 V/10.0 pF | up | 1.7564 V | 1.8060 V | 0.00 µs | PASS |
| sf/-40.0 °C/3.3 V/10.0 pF | down | 1.7943 V | 1.8538 V | 0.00 µs | PASS |
| sf/-40.0 °C/3.3 V/100.0 pF | up | 1.7561 V | 1.8060 V | 0.00 µs | PASS |
| sf/-40.0 °C/3.3 V/100.0 pF | down | 1.7942 V | 1.8532 V | 0.00 µs | PASS |
| sf/-40.0 °C/3.3 V/300.0 pF | up | 1.7548 V | 1.8061 V | 0.00 µs | PASS |
| sf/-40.0 °C/3.3 V/300.0 pF | down | 1.7937 V | 1.8521 V | 0.00 µs | PASS |
| sf/-40.0 °C/3.6 V/10.0 pF | up | 1.7574 V | 1.8060 V | 0.00 µs | PASS |
| sf/-40.0 °C/3.6 V/10.0 pF | down | 1.7945 V | 1.8525 V | 0.00 µs | PASS |
| sf/-40.0 °C/3.6 V/100.0 pF | up | 1.7571 V | 1.8060 V | 0.00 µs | PASS |
| sf/-40.0 °C/3.6 V/100.0 pF | down | 1.7944 V | 1.8519 V | 0.00 µs | PASS |
| sf/-40.0 °C/3.6 V/300.0 pF | up | 1.7558 V | 1.8061 V | 0.00 µs | PASS |
| sf/-40.0 °C/3.6 V/300.0 pF | down | 1.7939 V | 1.8508 V | 0.00 µs | PASS |
| sf/27.0 °C/3.0 V/10.0 pF | up | 1.7363 V | 1.8070 V | 0.00 µs | PASS |
| sf/27.0 °C/3.0 V/10.0 pF | down | 1.7924 V | 1.8817 V | 0.01 µs | PASS |
| sf/27.0 °C/3.0 V/100.0 pF | up | 1.7359 V | 1.8071 V | 0.00 µs | PASS |
| sf/27.0 °C/3.0 V/100.0 pF | down | 1.7923 V | 1.8807 V | 0.01 µs | PASS |
| sf/27.0 °C/3.0 V/300.0 pF | up | 1.7349 V | 1.8071 V | 0.00 µs | PASS |
| sf/27.0 °C/3.0 V/300.0 pF | down | 1.7917 V | 1.8789 V | 0.01 µs | PASS |
| sf/27.0 °C/3.3 V/10.0 pF | up | 1.7378 V | 1.8071 V | 0.00 µs | PASS |
| sf/27.0 °C/3.3 V/10.0 pF | down | 1.7926 V | 1.8797 V | 0.01 µs | PASS |
| sf/27.0 °C/3.3 V/100.0 pF | up | 1.7373 V | 1.8072 V | 0.00 µs | PASS |
| sf/27.0 °C/3.3 V/100.0 pF | down | 1.7924 V | 1.8787 V | 0.01 µs | PASS |
| sf/27.0 °C/3.3 V/300.0 pF | up | 1.7363 V | 1.8073 V | 0.00 µs | PASS |
| sf/27.0 °C/3.3 V/300.0 pF | down | 1.7918 V | 1.8770 V | 0.01 µs | PASS |
| sf/27.0 °C/3.6 V/10.0 pF | up | 1.7391 V | 1.8072 V | 0.00 µs | PASS |
| sf/27.0 °C/3.6 V/10.0 pF | down | 1.7928 V | 1.8779 V | 0.01 µs | PASS |
| sf/27.0 °C/3.6 V/100.0 pF | up | 1.7387 V | 1.8072 V | 0.00 µs | PASS |
| sf/27.0 °C/3.6 V/100.0 pF | down | 1.7926 V | 1.8770 V | 0.01 µs | PASS |
| sf/27.0 °C/3.6 V/300.0 pF | up | 1.7376 V | 1.8073 V | 0.00 µs | PASS |
| sf/27.0 °C/3.6 V/300.0 pF | down | 1.7921 V | 1.8753 V | 0.01 µs | PASS |
| sf/125.0 °C/3.0 V/10.0 pF | up | 1.7063 V | 1.8080 V | 0.00 µs | PASS |
| sf/125.0 °C/3.0 V/10.0 pF | down | 1.7891 V | 1.9245 V | 0.02 µs | PASS |
| sf/125.0 °C/3.0 V/100.0 pF | up | 1.7056 V | 1.8080 V | 0.00 µs | PASS |
| sf/125.0 °C/3.0 V/100.0 pF | down | 1.7889 V | 1.9228 V | 0.02 µs | PASS |
| sf/125.0 °C/3.0 V/300.0 pF | up | 1.7041 V | 1.8081 V | 0.00 µs | PASS |
| sf/125.0 °C/3.0 V/300.0 pF | down | 1.7883 V | 1.9201 V | 0.02 µs | PASS |
| sf/125.0 °C/3.3 V/10.0 pF | up | 1.7082 V | 1.8082 V | 0.00 µs | PASS |
| sf/125.0 °C/3.3 V/10.0 pF | down | 1.7893 V | 1.9220 V | 0.02 µs | PASS |
| sf/125.0 °C/3.3 V/100.0 pF | up | 1.7075 V | 1.8082 V | 0.00 µs | PASS |
| sf/125.0 °C/3.3 V/100.0 pF | down | 1.7890 V | 1.9204 V | 0.02 µs | PASS |
| sf/125.0 °C/3.3 V/300.0 pF | up | 1.7060 V | 1.8083 V | 0.00 µs | PASS |
| sf/125.0 °C/3.3 V/300.0 pF | down | 1.7884 V | 1.9176 V | 0.02 µs | PASS |
| sf/125.0 °C/3.6 V/10.0 pF | up | 1.7100 V | 1.8083 V | 0.00 µs | PASS |
| sf/125.0 °C/3.6 V/10.0 pF | down | 1.7895 V | 1.9198 V | 0.02 µs | PASS |
| sf/125.0 °C/3.6 V/100.0 pF | up | 1.7094 V | 1.8083 V | 0.00 µs | PASS |
| sf/125.0 °C/3.6 V/100.0 pF | down | 1.7893 V | 1.9182 V | 0.02 µs | PASS |
| sf/125.0 °C/3.6 V/300.0 pF | up | 1.7079 V | 1.8084 V | 0.00 µs | PASS |
| sf/125.0 °C/3.6 V/300.0 pF | down | 1.7887 V | 1.9155 V | 0.02 µs | PASS |

Overall: **PASS**

Across all 270 cases: VOUT 1.68050 V – 1.95957 V, recovery ≤ 0.033 µs.

The 1.62–1.98 V gate is a provisional large-signal gate, wider than the ±3% DC band (1.746–1.854 V). If the application requires ±3% throughout the 100 ns step, the measured excursions do not meet it.

## Additional LDO characterization (provisional)

These benches are not part of the five-item proposal. Their gates are provisional engineering targets added from the Razavi LDO review.

### PSRR

405 cases; **114** meet the provisional gate (≥40 dB at 1 kHz and ≥20 dB at 1 MHz).

| Load | Cases | 1 kHz | 1 MHz | Last ≥40 dB |
|---|---:|---|---|---|
| 0 mA | 135 | 67.6–73.1 dB | 11.9–20.9 dB | 50.1–131.8 kHz |
| 1 mA | 135 | 67.6–73.2 dB | 12.1–21.0 dB | 52.5–138.0 kHz |
| 100 mA | 135 | 69.9–74.5 dB | 17.5–26.3 dB | 91.2–239.9 kHz |

Worst 1 MHz cases:

| Case | Load | Cap | 1 MHz | Last ≥40 dB | Status |
|---|---|---|---|---|---|
| ss/125 °C/3 V | 0 mA | 1000 pF | 11.9 dB | 50.1 kHz | FAIL |
| ss/125 °C/3 V | 0 mA | 100 pF | 12.0 dB | 50.1 kHz | FAIL |
| ss/125 °C/3 V | 0 mA | 10 pF | 12.1 dB | 50.1 kHz | FAIL |
| ss/125 °C/3 V | 1 mA | 1000 pF | 12.1 dB | 52.5 kHz | FAIL |
| ss/125 °C/3.3 V | 0 mA | 1000 pF | 12.2 dB | 52.5 kHz | FAIL |

### Line regulation and line step

DC line regulation: **45/45** pass the provisional ≤5 mV/V and ≤5 mV gate; slope 0.172–0.346 mV/V, max deviation 0.053–0.116 mV.

VIN step 3.3↔3.0/3.6 V, 100 ns edge: **0/60** meet the provisional ≤20 mV / ≤20 µs gate; deviation 26.1–132.5 mV, recovery max 0.69 µs.

| Case | Load | Direction | Deviation | Recovery | Status |
|---|---|---|---|---|---|
| ss/125 °C | 0 mA | down | 132.5 mV | 0.67 µs | FAIL |
| ss/125 °C | 0 mA | up | 129.8 mV | 0.69 µs | FAIL |
| fs/125 °C | 0 mA | down | 124.5 mV | 0.52 µs | FAIL |
| typical/125 °C | 0 mA | down | 123.1 mV | 0.53 µs | FAIL |
| sf/125 °C | 0 mA | down | 123.0 mV | 0.53 µs | FAIL |

### Output noise

405 cases; **405** meet the provisional ≤100 µVrms (10 Hz–100 kHz) and ≤100 nV/√Hz at 1 MHz gate.

Integrated 10 Hz–100 kHz: 27.7–34.8 µVrms; spot at 1 MHz: 10.6–19.5 nV/√Hz.

| Case | Load | Cap | 1 kHz (nV/√Hz) | 1 MHz (nV/√Hz) | Integrated | Status |
|---|---|---|---|---|---|---|
| ss/125 °C/3.6 V | 100 mA | 1000 pF | 360.3 | 14.3 nV/√Hz | 34.8 µVrms | PASS |
| ss/125 °C/3.6 V | 100 mA | 100 pF | 360.3 | 14.3 nV/√Hz | 34.8 µVrms | PASS |
| ss/125 °C/3.6 V | 100 mA | 10 pF | 360.3 | 14.3 nV/√Hz | 34.8 µVrms | PASS |
| sf/125 °C/3.6 V | 100 mA | 1000 pF | 358.0 | 14.0 nV/√Hz | 34.6 µVrms | PASS |
| sf/125 °C/3.6 V | 100 mA | 100 pF | 358.0 | 14.0 nV/√Hz | 34.6 µVrms | PASS |

## Stability validation

**ABORTED (known trap/LTE limit).** ngspice stopped with `Timestep too small` on the nominal zero-load RUN pulse (`vstby#branch`). This is the documented trap/LTE numerical limit in `sim/README.md`, not an observed oscillation; the broad 1,080-case AC matrix is clean. See `stability/ERROR.txt`.

## Analytical loop-gain fixtures

| Fixture | PM | Closed-loop RHP poles | Status |
|---|---|---|---|
| stable | 86.57° | 0 | PASS |
| unstable | -28.05° | 2 | PASS |
| positive_feedback | 266.57° | 1 | PASS |

Runner exit: `0` (0 = all controls pass).

## Scope and caveats

- These are **schematic-level** results with real GF180 MOS/poly/MIM models. The 1.2 V reference and 1 µA bias are ideal; mismatch, layout parasitics and package models are not included in these runs.
- The extracted-layout PEX netlist exists, but no post-layout AC/transient/dropout/startup simulations are included here.
- Physical/layout sign-off is summarized in `layout/STATUS.md`: KLayout geometry DRC 0, LVS 92/92 devices and 52/52 nets uniquely, PEX 1829 R / 2368 C, Magic antenna 0. The integrated harness top adds no new violations and has 0 antenna items; the standalone slot still has 25 cell-local KLayout antenna markers on EN/VSS.
- PSRR, line-step and output-noise limits above are provisional; they are not part of the five-item proposal. The load's supply/noise sensitivity must set the final targets.
- The exact-step checker applies a 0↔100 mA external current ramp on top of the RUN preload. The committed matrix is the full 270-case PVT run; no load-step cases are omitted. The 1.62–1.98 V gate is not the ±3% DC band.
- The on-die NMOS load is disabled in the broad matrix (`LDENB=1`). A nominal `LDENB=0` operating point draws about 97.8 mA, not 100 mA; load-mirror PVT/mismatch coverage remains a pre-tapeout item.

## Artifacts

- `line/results.json`
- `load-steps/results.json`
- `loopgain/results.json`
- `noise/results.json`
- `plots/ldo_bias.png`
- `plots/ldo_error_amp.png`
- `plots/ldo_loopgain.png`
- `plots/ldo_pgood.png`
- `plots/ldo_power_stage.png`
- `plots/ldo_results.png`
- `plots/ldo_softstart.png`
- `plots/ldo_startup.png`
- `plots/ldo_tb.png`
- `plots/ldo_top.png`
- `psrr/results.json`
- `run/ac.csv`
- `run/dc.csv`
- `run/dropout.csv`
- `run/results.json`
- `run/sources.json`
- `stability/ERROR.txt`
- `review/` — design-review figure pack (see `review/README.md`)

