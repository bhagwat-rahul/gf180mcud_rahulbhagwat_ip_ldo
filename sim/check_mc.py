#!/usr/bin/env python3
"""Seeded GF180MCU-D DC load sweeps. Each draw uses one circuit for both modes."""
import argparse
import csv
import hashlib
import json
import subprocess
from concurrent.futures import ThreadPoolExecutor
from datetime import datetime, timezone
from itertools import product
from pathlib import Path
from statistics import mean, stdev

import numpy as np

from check_loopgain import read, simulate
from ldo_tb_utils import make_net
from run import ROOT, dc_metrics, netlist, replace_once

CORNERS = ('tt', 'ss', 'ff', 'sf', 'fs')
FIELDS = ['corner', 'temp_C', 'vin_V', 'seed', 'status', 'run_min_V', 'run_max_V',
          'standby_min_V', 'standby_max_V', 'standby_iq_uA']


def prepare(work, extra_scripts=()):
    base = netlist(work)
    sources = json.loads((work / 'sources.json').read_text())
    for script in ('check_mc', 'run', 'check_loopgain', 'ldo_tb_utils', *extra_scripts):
        path = ROOT / 'sim' / (script + '.py')
        sources[str(path.relative_to(ROOT))] = hashlib.sha256(path.read_bytes()).hexdigest()
    sources['netlist'] = hashlib.sha256(base.encode()).hexdigest()
    version = subprocess.check_output(['ngspice', '-v'], text=True).strip()
    fingerprint = hashlib.sha256((version + json.dumps(sources, sort_keys=True)).encode()).hexdigest()
    return base, sources, version, work / fingerprint[:16]


def checkpoint(path, row):
    temp = path.with_suffix('.tmp')
    temp.write_text(json.dumps(row, allow_nan=False))
    temp.replace(path)


def seeded(net, mode, seed):
    if mode != 'mismatch':
        net = replace_once(net, 'sw_stat_global=0', 'sw_stat_global=1')
    if mode != 'process':
        net = replace_once(net, 'sw_stat_mismatch=0', 'sw_stat_mismatch=1')
    return net + f'\n.option seed={seed}\n'


def draw(base, mode, work, case, force):
    corner, temp, vin, seed = case
    row = dict(corner=corner, temp_C=temp, vin_V=vin, seed=seed)
    out = work / f'{corner}_{temp}_{vin}_{seed}'
    saved = out / 'result.json'
    if saved.exists() and not force:
        return json.loads(saved.read_text()), True
    saved.unlink(missing_ok=True)
    net = make_net(base, 'typical' if corner == 'tt' else corner, temp, vin, en=vin)
    net = seeded(net, mode, seed)
    for name in ('run', 'standby'):
        (out / f'{name}.dat').unlink(missing_ok=True)
    try:
        simulate(out, 'dc', net, f'''dc ILOAD 0 0.1 0.001
wrdata {out}/run.dat v(vout) i(vsup) i(vref) v(stby)
alter VSTBY = {vin}
dc ILOAD 0 0.001 0.00001
wrdata {out}/standby.dat v(vout) i(vsup) i(vref) v(stby)''')
        run, standby = read(out, 'run'), read(out, 'standby')
        if not np.allclose(run[:, 4], 0) or not np.allclose(standby[:, 4], vin):
            raise ValueError('STBY drive did not switch')
        r, s = dc_metrics(run, False), dc_metrics(standby, True)
    except (subprocess.CalledProcessError, OSError, RuntimeError, ValueError, IndexError) as exc:
        print(f'ERROR {out}: {exc}', flush=True)
        return dict(row, status='ERROR'), False
    ok = r['dc_ok'] and s['dc_ok'] and s['iq_ok']
    row.update(status='PASS' if ok else 'FAIL', run_min_V=r['vout_min_V'], run_max_V=r['vout_max_V'],
               standby_min_V=s['vout_min_V'], standby_max_V=s['vout_max_V'],
               standby_iq_uA=s['iq_total_max_A'] * 1e6)
    checkpoint(saved, row)
    return row, False


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument('--mc', required=True, choices=['mismatch', 'process', 'combined'])
    parser.add_argument('--corners', nargs='+', choices=CORNERS)
    parser.add_argument('--temps', nargs='+', type=int, default=[27])
    parser.add_argument('--volts', nargs='+', type=float, default=[3.3])
    parser.add_argument('--samples', type=int, required=True)
    parser.add_argument('--first-seed', type=int, default=1)
    parser.add_argument('--jobs', type=int, default=8)
    parser.add_argument('--force', action='store_true')
    parser.add_argument('--out', type=Path, default=ROOT / 'verification/mc')
    args = parser.parse_args()
    if args.mc != 'mismatch' and args.corners:
        parser.error('fixed corners apply only to local mismatch')
    if args.jobs < 1 or args.samples < 1 or not 1 <= args.first_seed <= 2**31 - args.samples:
        parser.error('use positive jobs and samples, with seeds in 1..2147483647')
    if not all(3 <= v <= 3.6 for v in args.volts) or not all(-40 <= t <= 125 for t in args.temps):
        parser.error('use 3.0–3.6 V and −40 to 125 °C')
    corners = (args.corners or CORNERS) if args.mc == 'mismatch' else ['statistical']
    conditions = list(dict.fromkeys(product(corners, args.temps, args.volts)))
    seeds = range(args.first_seed, args.first_seed + args.samples)
    base, sources, version, work = prepare(ROOT / '.amp/in/mc' / args.mc)
    out = args.out / args.mc
    out.mkdir(parents=True, exist_ok=True)
    lines = [f'# LDO DC Monte Carlo: {args.mc}', '',
             f'Seeds {seeds.start}–{seeds.stop - 1} per condition. Each seed covers 101 load points per mode. '
             'Errors count as attempts. Statistics include all completed draws, including failures.', '',
             '[Per-seed data](samples.csv) · [Inputs](manifest.json)', '',
             '| Corner | °C | VIN (V) | Pass / attempted | Errors | RUN range (V) | Standby range (V) | Peak IQ mean ± sample SD (µA) | Worst IQ (µA) |',
             '|---|---:|---:|---:|---:|---|---|---|---:|']
    rows = []
    with ThreadPoolExecutor(args.jobs) as pool:
        for condition in conditions:
            cases = [(*condition, seed) for seed in seeds]
            completed = pool.map(lambda c: draw(base, args.mc, work, c, args.force), cases)
            group, reused = zip(*completed)
            rows.extend(group)
            valid = [r for r in group if r['status'] != 'ERROR']
            passed = sum(r['status'] == 'PASS' for r in group)
            print(args.mc, *condition, f'{passed}/{len(group)} passed; {sum(reused)} reused', flush=True)
            stats = []
            for mode in ('run', 'standby'):
                low = min((r[mode + '_min_V'] for r in valid), default=None)
                high = max((r[mode + '_max_V'] for r in valid), default=None)
                stats.append(f'{low:.6f}–{high:.6f}' if valid else 'N/A')
            iq = [r['standby_iq_uA'] for r in valid]
            stats.append(f'{mean(iq):.4f} ± {stdev(iq):.4f}' if len(iq) > 1 else 'N/A')
            stats.append(f'{max(iq):.4f}' if iq else 'N/A')
            lines.append('| ' + ' | '.join(map(str, [*condition, f'{passed}/{len(group)}',
                                                     len(group) - len(valid), *stats])) + ' |')
    with (out / 'samples.csv').open('w', newline='') as f:
        writer = csv.DictWriter(f, FIELDS, lineterminator='\n')
        writer.writeheader()
        writer.writerows(rows)
    manifest = dict(exported_utc=datetime.now(timezone.utc).isoformat(), mode=args.mc,
                    conditions=conditions, first_seed=seeds.start, samples=args.samples,
                    ngspice=version, sources=sources,
                    csv_sha256=hashlib.sha256((out / 'samples.csv').read_bytes()).hexdigest())
    (out / 'manifest.json').write_text(json.dumps(manifest, indent=2) + '\n')
    (out / 'README.md').write_text('\n'.join(lines) + '\n')
    print(out / 'README.md')
    return int(any(r['status'] != 'PASS' for r in rows))


if __name__ == '__main__':
    raise SystemExit(main())
