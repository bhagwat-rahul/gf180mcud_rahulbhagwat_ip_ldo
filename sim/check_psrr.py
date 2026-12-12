#!/usr/bin/env python3
"""Measure LDO power-supply rejection (PSRR) across PVT, load and capacitance.

PSRR is -20*log10(|Vout|/|Vin|) with a 1 V AC source on VIN.  The default
matrix is the nominal corner with 0/1 mA/100 mA and 10/100/1000 pF; --full
expands to all MOS corners, temperatures and supplies.

The provisional limits are >=40 dB at 1 kHz and >=20 dB at 1 MHz.
--slot-pex checks the hot light-load corners on the saved full-slot RC deck.
"""
import argparse
import json
import sys
from concurrent.futures import ThreadPoolExecutor
from itertools import product
from pathlib import Path

import numpy as np

sys.path.insert(0, str(Path(__file__).resolve().parent))
from ldo_tb_utils import base, make_net
from check_loopgain import read, simulate
from run import HIGH, LOW, replace_once

ROOT = Path(__file__).resolve().parents[1]
F_1K, F_100K, F_1M, F_10M = 1e3, 1e5, 1e6, 1e7
PSRR_1K_MIN = 40.0
PSRR_1M_MIN = 20.0


def slot_bench(text):
    deck = ROOT / 'layout/pex/slot_17_rc.spice'
    outputs = ' '.join(f'dig_out[{i}]' for i in range(1, 12))
    pins = f'VIN VSS VREF IBIAS EN STBY LDENB VOUT PGOOD {outputs} LSEL0 LSEL1 LSEL2 LSEL3'
    lines = deck.read_text().replace('\n+ ', ' ').splitlines()
    if f'.subckt slot_17_rc {pins}' not in lines:
        raise ValueError('Check the slot_17_rc port order')
    text = replace_once(text, 'PGOOD VIN VIN VIN VIN ldo_top',
                        f'PGOOD {outputs} 0 0 0 0 slot_17_rc')
    # Only capacitively coupled frame islands need a DC reference. Keep these
    # resistors open in AC so the supply transfer includes the floating metal.
    caps, connected = set(), set(pins.split())
    for line in lines:
        if line.startswith('C'):
            caps.update(line.split()[1:3])
        elif line.startswith(('X', 'R')):
            connected.update(line.split()[1:])
    text += f'\n.include "{deck}"\n.options klu reltol=0.0001\n.nodeset v(pgood)=3\n'
    for i, node in enumerate(sorted(caps - connected)):
        text += f'Rfloat{i} xdut.{node} 0 1e12 ac=1e99 noisy=0\n'
    return text


def one(base_text, out, corner, temp, vin, load, cap):
    name = f'psrr_{corner}_{temp:g}_{vin:g}_{load:g}_{cap:g}'
    net = make_net(base_text, corner, temp, vin, load, cap, ac=True)
    try:
        simulate(out, name, net, f'op\nwrdata {out / (name + "_op.dat")} v(vout) v(pgood)\n'
                 f'ac dec 50 10 1e8\nwrdata {out / (name + ".dat")} v(vout)')
        _, dc, pgood = read(out, name + '_op')[0]
        if not LOW <= dc <= HIGH or pgood < 0.8 * vin:
            raise ValueError(f'Unregulated bias: VOUT={dc:g}, PGOOD={pgood:g}')
        d = read(out, name)
        f = d[:, 0]
        np.testing.assert_allclose(f, np.logspace(1, 8, 351))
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
    p.add_argument('--slot-pex', action='store_true')
    p.add_argument('--corners', nargs='+', default=None)
    p.add_argument('--temps', nargs='+', type=float, default=None)
    p.add_argument('--volts', nargs='+', type=float, default=None)
    p.add_argument('--loads', nargs='+', type=float, default=None)
    p.add_argument('--caps-pf', nargs='+', type=float, default=None)
    args = p.parse_args()

    out = args.out.resolve()
    out.mkdir(parents=True, exist_ok=True)
    b = base(out)

    if args.slot_pex:
        b = slot_bench(b)
        corners, temps, volts = ['ss', 'fs'], [125], [3.0]
        loads, caps = [0.0, 1e-3], [10.0, 100.0, 1000.0]
    elif args.full:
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
    for row in failed:
        print(row)
    if not failed:
        print(f'Minimum PSRR: {min(r["psrr_1k_db"] for r in results):.2f} dB at 1 kHz, '
              f'{min(r["psrr_1m_db"] for r in results):.2f} dB at 1 MHz')
    raise SystemExit(0 if not failed else 1)


if __name__ == '__main__':
    main()
