#!/usr/bin/env python3
"""LDO output-noise spectrum and integrated RMS across PVT/load/capacitance.

Uses ngspice `.noise` with VSUP as the input reference.  The 1.2 V reference
and 1 uA bias are ideal in this testbench, so the result is the regulator's
own noise, not the system reference noise.

Provisional gates (not part of the proposal): integrated 10 Hz-100 kHz
<= 100 uVrms and spot noise at 1 MHz <= 100 nV/sqrt(Hz).
"""
import argparse
import json
import sys
from concurrent.futures import ThreadPoolExecutor
from itertools import product
from pathlib import Path

import numpy as np

sys.path.insert(0, str(Path(__file__).resolve().parent))
from ldo_tb_utils import base, make_net, rms_noise
from check_loopgain import simulate

ROOT = Path(__file__).resolve().parents[1]
NOISE_RMS_MAX_UV = 100.0
NOISE_1M_MAX_NV = 100.0


def one(base_text, out, corner, temp, vin, load, cap):
    name = f'noise_{corner}_{temp:g}_{vin:g}_{load:g}_{cap:g}'
    net = make_net(base_text, corner, temp, vin, load, cap, ac=True)
    try:
        simulate(out, name, net,
                 'noise v(vout) VSUP dec 50 10 1e6\n'
                 'setplot noise1\n'
                 f'wrdata {out / (name + ".dat")} frequency onoise_spectrum')
        d = np.loadtxt(out / f'{name}.dat', skiprows=1, ndmin=2)
        f, vn = d[:, 0], d[:, 2]
        np.testing.assert_allclose(f, np.logspace(1, 6, 251))
        if not np.isfinite(vn).all():
            raise ValueError('Non-finite noise spectrum')
        at = lambda x: float(np.interp(x, f, vn))
        rms_100k = rms_noise(f, vn, 1e5) * 1e6
        rms_1m = rms_noise(f, vn, 1e6) * 1e6
        result = dict(
            name=name, corner=corner, temp_C=temp, vin_V=vin,
            load_A=load, cap_F=cap,
            vn_1k_nv=at(1e3) * 1e9,
            vn_100k_nv=at(1e5) * 1e9,
            vn_1m_nv=at(1e6) * 1e9,
            rms_10_100k_uv=rms_100k,
            rms_10_1m_uv=rms_1m,
            ok=bool(rms_100k <= NOISE_RMS_MAX_UV
                    and at(1e6) * 1e9 <= NOISE_1M_MAX_NV),
        )
    except Exception as exc:
        result = dict(name=name, corner=corner, temp_C=temp, vin_V=vin,
                      load_A=load, cap_F=cap, error=str(exc), ok=False)
    print(json.dumps({k: result[k] for k in ('name', 'ok') if k in result}),
          flush=True)
    return result


def main():
    p = argparse.ArgumentParser(description=__doc__)
    p.add_argument('--out', type=Path, default=ROOT / '.amp/in/noise')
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
        caps = args.caps_pf or [100.0]

    cases = list(product(corners, temps, volts, loads, caps))
    with ThreadPoolExecutor(max_workers=args.jobs) as pool:
        results = list(pool.map(
            lambda c: one(b, out, c[0], c[1], c[2], c[3], c[4] * 1e-12),
            cases))
    (out / 'results.json').write_text(json.dumps(results, indent=2) + '\n')
    failed = [r for r in results if not r.get('ok')]
    print(f'{len(results)} noise cases; {len(failed)} outside provisional gate')
    raise SystemExit(0 if not failed else 1)


if __name__ == '__main__':
    main()
