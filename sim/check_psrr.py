#!/usr/bin/env python3
"""Measure LDO power-supply rejection (PSRR) across PVT, load and capacitance.

PSRR is -20*log10(|Vout|/|Vin|) with a 1 V AC source on VIN.  The default
matrix is the nominal corner with 0/1 mA/100 mA and 10/100/1000 pF; --full
expands to all MOS corners, temperatures and supplies.

The pass/fail gate is provisional: >=40 dB at 1 kHz and >=20 dB at 1 MHz.
No PSRR limit is part of the current proposal, so the measured values are
reported even when the provisional gate fails.
"""
import argparse
import json
import os
import sys
from concurrent.futures import ThreadPoolExecutor
from itertools import product
from pathlib import Path

import numpy as np

sys.path.insert(0, str(Path(__file__).resolve().parent))
from ldo_tb_utils import base, make_net
from check_loopgain import simulate

ROOT = Path(__file__).resolve().parents[1]
F_1K, F_100K, F_1M, F_10M = 1e3, 1e5, 1e6, 1e7
PSRR_1K_MIN = 40.0
PSRR_1M_MIN = 20.0


def one(base_text, out, corner, temp, vin, load, cap):
    name = f'psrr_{corner}_{temp:g}_{vin:g}_{load:g}_{cap:g}'
    net = make_net(base_text, corner, temp, vin, load, cap, ac=True)
    try:
        simulate(out, name, net,
                 f'op\nac dec 50 10 1e8\nwrdata {out / (name + ".dat")} v(vout)')
        d = np.loadtxt(out / f'{name}.dat', skiprows=1, ndmin=2)
        f = d[:, 0]
        vout = np.hypot(d[:, 1], d[:, 2])
        psrr = -20.0 * np.log10(np.maximum(vout, 1e-30))
        at = lambda x: float(np.interp(x, f, psrr))
        good = f[psrr >= 40.0]
        result = dict(
            name=name, corner=corner, temp_C=temp, vin_V=vin,
            load_A=load, cap_F=cap,
            psrr_1k_db=at(F_1K), psrr_100k_db=at(F_100K),
            psrr_1m_db=at(F_1M), psrr_10m_db=at(F_10M),
            psrr_min_db=float(psrr.min()),
            last_freq_40db_hz=float(good.max()) if len(good) else 0.0,
            ok=bool(at(F_1K) >= PSRR_1K_MIN and at(F_1M) >= PSRR_1M_MIN),
        )
    except Exception as exc:
        result = dict(name=name, corner=corner, temp_C=temp, vin_V=vin,
                      load_A=load, cap_F=cap, error=str(exc), ok=False)
    print(json.dumps({k: result[k] for k in ('name', 'ok') if k in result}),
          flush=True)
    return result


def main():
    p = argparse.ArgumentParser(description=__doc__)
    p.add_argument('--out', type=Path, default=ROOT / '.amp/in/psrr')
    p.add_argument('--jobs', type=int, default=8)
    p.add_argument('--full', action='store_true')
    p.add_argument('--corners', nargs='+', default=None)
    p.add_argument('--temps', nargs='+', type=float, default=None)
    p.add_argument('--volts', nargs='+', type=float, default=None)
    p.add_argument('--loads', nargs='+', type=float, default=None)
    p.add_argument('--caps-pf', nargs='+', type=float, default=None)
    args = p.parse_args()

    out = args.out.resolve()
    out.mkdir(parents=True, exist_ok=True)
    b = base(out)

    if args.full:
        corners = args.corners or ['typical', 'ff', 'ss', 'fs', 'sf']
        temps = args.temps or [-40, 27, 125]
        volts = args.volts or [3.0, 3.3, 3.6]
        loads = args.loads or [0.0, 1e-3, 0.1]
        caps = args.caps_pf or [10.0, 100.0, 1000.0]
    else:
        corners = args.corners or ['typical']
        temps = args.temps or [27.0]
        volts = args.volts or [3.3]
        loads = args.loads or [0.0, 1e-3, 0.1]
        caps = args.caps_pf or [10.0, 100.0, 1000.0]

    cases = list(product(corners, temps, volts, loads, caps))
    with ThreadPoolExecutor(max_workers=args.jobs) as pool:
        results = list(pool.map(
            lambda c: one(b, out, c[0], c[1], c[2], c[3], c[4] * 1e-12),
            cases))
    (out / 'results.json').write_text(json.dumps(results, indent=2) + '\n')
    failed = [r for r in results if not r.get('ok')]
    print(f'{len(results)} PSRR cases; {len(failed)} outside provisional gate')
    raise SystemExit(0 if not failed else 1)


if __name__ == '__main__':
    main()
