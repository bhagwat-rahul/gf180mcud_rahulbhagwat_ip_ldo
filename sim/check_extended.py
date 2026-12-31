#!/usr/bin/env python3
"""Additional deterministic PVT and targeted fixed-corner mismatch measurements."""
import argparse
import csv
import hashlib
import json
from concurrent.futures import ThreadPoolExecutor
from datetime import datetime, timezone
from itertools import product
from pathlib import Path

import check_line
import check_load_codes
import check_load_steps
import check_noise
import check_psrr
from check_mc import checkpoint, prepare, seeded
from run import Bench, ROOT


def matrices():
    corners = ['typical', 'ff', 'ss', 'fs', 'sf']
    temps = [-40, 27, 125]
    volts = [3.0, 3.3, 3.6]

    def grid(**axes):
        return [dict(zip(axes, point)) for point in product(*axes.values())]

    pvt = dict(corner=corners, temp_C=temps, vin_V=volts)
    # The original suite already covers 0, 1 and 100 mA, and VIN steps at 100 pF.
    extra = grid(**pvt, load_mA=[.01, .1, 10], cap_pF=[10, 100, 1000])
    # Fixed points from verification/pvt: weakest standby and RUN margins,
    # hot light-load PSRR and the largest undershoot and overshoot.
    return {
        'startup': grid(**pvt, load_mA=[0, 1, 100]),
        'modes': grid(**pvt),
        'pgood': grid(**pvt),
        'codes': grid(**pvt),
        'vin': grid(corner=corners, temp_C=temps, vin_V=[3.3], load_mA=[0, 100],
                    direction=['down', 'up'], cap_pF=[10, 1000]),
        'psrr': extra, 'noise': extra,
        'step-1nf': grid(**pvt, cap_pF=[1000], direction=['down', 'up']),
        'mc-pm': [dict(corner=c, temp_C=t, vin_V=v, standby=s, load_mA=0, cap_pF=1000)
                  for c, t, v, s in [('ss', -40, 3.6, True), ('ss', -40, 3.3, True),
                                     ('ss', -40, 3.0, True), ('ss', 125, 3.6, True),
                                     ('fs', -40, 3.6, True), ('ff', 125, 3.0, False)]],
        'mc-psrr': [dict(corner=c, temp_C=125, vin_V=v, load_mA=i, cap_pF=cap)
                    for c, v, i, cap in [('ss', 3.0, 0, 1000), ('ss', 3.0, 0, 100),
                                         ('ss', 3.0, 0, 10), ('ss', 3.0, 1, 1000),
                                         ('fs', 3.0, 0, 1000), ('ss', 3.3, 0, 1000)]],
        'mc-step': [dict(corner='ss', temp_C=125, vin_V=3.0, cap_pF=cap, direction=d)
                    for cap, d in [(10, 'down'), (300, 'up')]],
    }


def measure(name, case, base, out):
    if 'seed' in case:
        base = seeded(base, 'mismatch', case['seed'])
    bench = Bench(base, out)
    c, t, v = case['corner'], case['temp_C'], case['vin_V']
    load = case.get('load_mA', 0) / 1000
    cap = case.get('cap_pF', 100)
    if name == 'startup':
        r = bench.startup('startup', {0: 1e12, 1: 1800, 100: 18}[case['load_mA']], c, t, v)
        return dict(r, ok=r['startup_ok'])
    if name == 'modes':
        r = bench.modes(c, t, v)
        return dict(r, ok=r['settled_ok'])
    if name == 'pgood':
        return bench.pgood(c, t, v)
    if name == 'codes':
        return check_load_codes.check(base, out, c, t, v, {'ss': .95, 'ff': 1.05}.get(c, 1))
    if name == 'vin':
        return check_line.tran_case(base, out, c, t, load, case['direction'], 100, cap)
    if name == 'mc-pm':
        r = bench.ac_case((c, t, v, cap * 1e-12, load, case['standby']))
        return dict(ok=r['pm_ok'], min_pm_deg=r['min_pm_deg'], op_vout_V=r['op_vout_V'],
                    single_crossover=r['single_crossover'], valid=r['valid'])
    if name in ('mc-step', 'step-1nf'):
        return check_load_steps.check(base, out, c, t, v, cap, case['direction'], 2)
    if name in ('psrr', 'mc-psrr', 'noise'):
        module = check_noise if name == 'noise' else check_psrr
        return module.one(base, out, c, t, v, load, cap * 1e-12)
    raise ValueError(name)


def run_case(name, case, base, work, force):
    out = work / name / '_'.join(map(str, case.values()))
    saved = out / 'result.json'
    if not force and saved.exists():
        return json.loads(saved.read_text()), True
    out.mkdir(parents=True, exist_ok=True)
    saved.unlink(missing_ok=True)
    for trace in out.glob('*.dat'):
        trace.unlink()
    try:
        r = measure(name, case, base, out)
        if 'error' in r:
            raise RuntimeError(r['error'])
        r.pop('name', None)
        status = 'PASS' if r.pop('ok') else 'FAIL'
        if name == 'step-1nf' and status == 'FAIL' and r['stimulus_ok'] and r['initial_ok']:
            status = 'OUTSIDE_WINDOW'
        row = dict(case, status=status, **r)
        checkpoint(saved, row)
    except Exception as exc:
        print(f'ERROR {out}: {exc}', flush=True)
        row = dict(case, status='ERROR', error=str(exc))
    return row, False


def main():
    plans = matrices()
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument('suite', choices=['pvt', 'mc', *plans])
    parser.add_argument('--jobs', type=int, default=8)
    parser.add_argument('--first-seed', type=int, default=1)
    parser.add_argument('--samples', type=int, default=100, help='seeds per PM and PSRR condition')
    parser.add_argument('--step-samples', type=int, default=30)
    parser.add_argument('--pilot', action='store_true', help='first condition and one seed per bench')
    parser.add_argument('--force', action='store_true')
    parser.add_argument('--out', type=Path, default=ROOT / 'verification/extended')
    args = parser.parse_args()
    if min(args.jobs, args.samples, args.step_samples, args.first_seed) < 1:
        parser.error('jobs, counts and seeds must be positive')
    if args.suite in plans:
        plans = {args.suite: plans[args.suite]}
    else:
        plans = {k: v for k, v in plans.items() if k.startswith('mc-') == (args.suite == 'mc')}
    cases = []
    for name, points in plans.items():
        count = args.step_samples if name == 'mc-step' else args.samples
        if args.pilot:
            points, count = points[:1], 1
        if name.startswith('mc-'):
            if args.first_seed + count > 2**31:
                parser.error('last seed exceeds 2147483647')
            points = [dict(p, seed=s) for p in points for s in range(args.first_seed, args.first_seed + count)]
        cases.extend((name, p) for p in points)

    base, sources, version, work = prepare(ROOT / '.amp/in/extended', (
        'check_extended', 'loopgain', 'check_psrr', 'check_load_steps', 'check_line',
        'check_noise', 'check_load_codes'))
    out = args.out / ('pilot' if args.pilot else 'full') / args.suite
    out.mkdir(parents=True, exist_ok=True)
    (out / 'README.md').unlink(missing_ok=True)
    (out / 'manifest.json').unlink(missing_ok=True)
    groups = {name: [] for name in plans}
    reused = 0
    with ThreadPoolExecutor(args.jobs) as pool:
        results = pool.map(lambda item: run_case(*item, base, work, args.force), cases)
        for index, ((name, _), (row, cached)) in enumerate(zip(cases, results), 1):
            groups[name].append(row)
            reused += cached
            if index % 25 == 0 or row['status'] == 'FAIL':
                print(f'{index}/{len(cases)} {name}: {row["status"]} ({reused} reused)', flush=True)
    title = 'Pilot' if args.pilot else 'Extended verification'
    lines = [f'# {title}: {args.suite}', '', 'MC rows use fixed-corner local mismatch. '
             'The 1 nF step window is informational. Errors are retried on resume.', '',
             '| Bench | Cases | Passed | Failed | Errors | Outside window |', '|---|---:|---:|---:|---:|---:|']
    failed = False
    hashes = {}
    for name, rows in groups.items():
        path = out / f'{name}.csv'
        with path.open('w', newline='') as f:
            writer = csv.DictWriter(f, list(dict.fromkeys(k for row in rows for k in row)), lineterminator='\n')
            writer.writeheader()
            writer.writerows(rows)
        hashes[path.name] = hashlib.sha256(path.read_bytes()).hexdigest()
        states = [r['status'] for r in rows]
        failed |= 'FAIL' in states or 'ERROR' in states
        lines.append(f'| [{name}]({path.name}) | {len(rows)} | {states.count("PASS")} | '
                     f'{states.count("FAIL")} | {states.count("ERROR")} | {states.count("OUTSIDE_WINDOW")} |')
    manifest = dict(exported_utc=datetime.now(timezone.utc).isoformat(), sources=sources,
                    ngspice=version, pilot=args.pilot, csv_sha256=hashes,
                    seed_ranges={name: [rows[0]['seed'], rows[-1]['seed']]
                                 for name, rows in groups.items() if 'seed' in rows[0]})
    (out / 'manifest.json').write_text(json.dumps(manifest, indent=2) + '\n')
    (out / 'README.md').write_text('\n'.join(lines) + '\n')
    print(f'{out}: {reused}/{len(cases)} cases reused')
    return int(failed)


if __name__ == '__main__':
    raise SystemExit(main())
