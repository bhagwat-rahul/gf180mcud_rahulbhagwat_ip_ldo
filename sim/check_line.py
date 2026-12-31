#!/usr/bin/env python3
"""Line regulation and VIN line-step transient for the LDO.

DC: sweep VIN 3.0-3.6 V at 0/1 mA/100 mA and report the slope and maximum
deviation from the 3.3 V value.  Transient: step VIN 3.3 -> 3.0/3.6 -> 3.3
with a 100 ns edge at selected PVT points.

Provisional gates (not part of the proposal): |slope| <= 5 mV/V,
max deviation <= 5 mV; line-step deviation <= 40 mV, recovery <= 20 us.
"""
import argparse
import json
import sys
from concurrent.futures import ThreadPoolExecutor
from itertools import product
from pathlib import Path

import numpy as np

sys.path.insert(0, str(Path(__file__).resolve().parent))
from ldo_tb_utils import base, make_net, pwl_line
from check_loopgain import simulate
from run import replace_once

ROOT = Path(__file__).resolve().parents[1]
LINE_SLOPE_MAX_MV_PER_V = 5.0
LINE_DEV_MAX_MV = 5.0
LINE_TRAN_MAX_MV = 40.0
LINE_TRAN_RECOVERY_US = 20.0


def dc_case(base_text, out, corner, temp, load):
    name = f'line_dc_{corner}_{temp:g}_{load:g}'
    net = make_net(base_text, corner, temp, 3.3, load, 100e-12)
    try:
        simulate(out, name, net,
                 f'dc VSUP 3.0 3.6 0.01\nwrdata {out / (name + ".dat")} v(vout)')
        d = np.loadtxt(out / f'{name}.dat', skiprows=1, ndmin=2)
        x, y = d[:, 0], d[:, 1]
        slope = np.polyfit(x, y, 1)[0] * 1e3
        at33 = float(np.interp(3.3, x, y))
        dev = float(np.max(np.abs(y - at33))) * 1e3
        result = dict(
            name=name, corner=corner, temp_C=temp, load_A=load,
            slope_mV_per_V=float(slope), max_dev_mV=dev,
            vout_3p0_V=float(np.interp(3.0, x, y)),
            vout_3p3_V=at33,
            vout_3p6_V=float(np.interp(3.6, x, y)),
            ok=bool(abs(slope) <= LINE_SLOPE_MAX_MV_PER_V
                    and dev <= LINE_DEV_MAX_MV),
        )
    except Exception as exc:
        result = dict(name=name, corner=corner, temp_C=temp, load_A=load,
                      error=str(exc), ok=False)
    print(json.dumps({k: result[k] for k in ('name', 'ok') if k in result}),
          flush=True)
    return result


def tran_case(base_text, out, corner, temp, load, direction, edge_ns, cap_pf=100):
    name = f'line_tran_{corner}_{temp:g}_{load:g}_{direction}_{edge_ns:g}'
    edge = edge_ns * 1e-9
    net = make_net(base_text, corner, temp, 3.3, load, cap_pf * 1e-12,
                   supply=pwl_line(direction, edge=edge))
    try:
        simulate(out, name, net,
                 f'tran 20n 140u\nwrdata {out / (name + ".dat")} v(vout)')
        d = np.loadtxt(out / f'{name}.dat', skiprows=1, ndmin=2)
        t, v = d[:, 0], d[:, 1]
        if not np.isfinite(d).all() or t[-1] < 140e-6 * .999:
            raise ValueError('Invalid VIN pulse trace')
        pre = float(np.interp(49e-6, t, v))
        active = (t >= 50e-6) & (t <= 130e-6)
        dev = float(np.max(np.abs(v[active] - pre))) * 1e3
        after = t >= 90e-6 + edge
        outside = np.flatnonzero(after & (np.abs(v - pre) > 1e-3))
        recovery = 0.0
        if len(outside):
            nxt = outside[-1] + 1
            recovery = ((t[nxt] - (90e-6 + edge)) * 1e6
                        if nxt < len(t) else None)
        result = dict(
            name=name, corner=corner, temp_C=temp, load_A=load,
            direction=direction, edge_ns=edge_ns,
            pre_V=pre, min_V=float(v[active].min()),
            max_V=float(v[active].max()), deviation_mV=dev,
            recovery_us=recovery, settled_V=float(v[-1]),
            ok=bool(dev <= LINE_TRAN_MAX_MV
                    and recovery is not None
                    and recovery <= LINE_TRAN_RECOVERY_US),
        )
    except Exception as exc:
        result = dict(name=name, corner=corner, temp_C=temp, load_A=load,
                      direction=direction, edge_ns=edge_ns,
                      error=str(exc), ok=False)
    print(json.dumps({k: result[k] for k in ('name', 'ok') if k in result}),
          flush=True)
    return result


def main():
    p = argparse.ArgumentParser(description=__doc__)
    p.add_argument('--out', type=Path, default=ROOT / '.amp/in/line')
    p.add_argument('--jobs', type=int, default=8)
    p.add_argument('--full', action='store_true')
    p.add_argument('--power-stage-pex', action='store_true',
                   help='Use the routed power-stage RC model in the otherwise schematic LDO')
    p.add_argument('--edge-ns', type=float, default=100.0)
    p.add_argument('--corners', nargs='+', default=None)
    p.add_argument('--temps', nargs='+', type=float, default=None)
    p.add_argument('--loads', nargs='+', type=float, default=None)
    args = p.parse_args()

    out = args.out.resolve()
    out.mkdir(parents=True, exist_ok=True)
    b = base(out)
    if args.power_stage_pex:
        pex = ROOT / 'layout/pex/ldo_power_stage_rc.spice'
        pins = 'VIN VSS EN ENB GATE VOUT PB STBY PGOOD'
        if f'.subckt ldo_power_stage_rc {pins}' not in pex.read_text().splitlines():
            raise ValueError('Power-stage PEX port order changed; check the XPWR connection')
        b = replace_once(b, f'XPWR {pins} ldo_power_stage\n',
                         f'XPWR {pins} ldo_power_stage_rc\n')
        b += f'\n.include "{pex}"\n.save v(vout)\n'

    if args.full:
        corners = args.corners or ['typical', 'ff', 'ss', 'fs', 'sf']
        temps = args.temps or [-40, 27, 125]
        dc_loads = args.loads or [0.0, 1e-3, 0.1]
        tran_pvt = list(product(corners, temps))
        tran_loads = args.loads or [0.0, 0.1]
    else:
        corners = args.corners or ['typical']
        temps = args.temps or [27.0]
        dc_loads = args.loads or [0.0, 1e-3, 0.1]
        tran_pvt = [('typical', 27.0), ('ss', -40.0), ('ff', 125.0)]
        tran_loads = [0.0, 0.1]

    dc_cases = list(product(corners, temps, dc_loads))
    tran_cases = [(c, t, load, direction)
                  for c, t in tran_pvt for load in tran_loads
                  for direction in ('down', 'up')]

    with ThreadPoolExecutor(max_workers=args.jobs) as pool:
        dc = list(pool.map(lambda c: dc_case(b, out, *c), dc_cases))
        tran = list(pool.map(
            lambda c: tran_case(b, out, c[0], c[1], c[2], c[3], args.edge_ns),
            tran_cases))
    (out / 'results.json').write_text(
        json.dumps(dict(dc=dc, transient=tran), indent=2) + '\n')
    failed = [r for r in dc + tran if not r.get('ok')]
    print(f'{len(dc)} DC + {len(tran)} transient line cases; '
          f'{len(failed)} outside provisional gate')
    raise SystemExit(0 if not failed else 1)


if __name__ == '__main__':
    main()
