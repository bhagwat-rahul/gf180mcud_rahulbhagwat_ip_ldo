#!/usr/bin/env python3
"""Measure the final schematic cap-cut design and write a compact summary."""
import json
import sys
from pathlib import Path

ROOT = Path(__file__).resolve().parents[1]
sys.path.insert(0, str(ROOT / 'sim'))
import cap_sweep as cs
import cap_candidates as cc
from run import netlist

BASE_CAP = {
    'CC': (401.812, 21), 'CSWGCC': (102.686, 6), 'CIREF': (102.686, 6),
    'CSWGC': (31.056, 2), 'CGF': (20.036, 2), 'CSS': (20.036, 2),
    'CM': (10.018, 1), 'CPRE_D': (6.011, 1), 'CMODE_D': (5.009, 1),
    'CFF': (1.002, 1),
}
FINAL = {'CC': 20, 'CSWGCC': 0, 'CIREF': 0, 'CSWGC': 0,
         'CGF': 2, 'CSS': 1, 'CM': 1, 'CPRE_D': 1, 'CMODE_D': 1, 'CFF': 1}


def total(settings):
    return sum(BASE_CAP[name][0] * m / BASE_CAP[name][1]
               for name, m in settings.items())


def main():
    out = (ROOT / '.amp/cap_final').resolve()
    base = netlist(out / 'base')
    (out / 'base.spice').write_text(base)
    r = cs.metrics(base, out, 'final', full=True)
    for load, resistance in (('noload', '1e12'), ('100mA', '18')):
        r[f'startup_{load}'] = cc.startup(
            base, out, f'final_start_{load}', resistance)
    r['ondie'] = cc.ondie_noise(base, out, 'final_ondie')
    r['total_cap_pF'] = total(FINAL)
    r['saved_pF'] = 700.353 - r['total_cap_pF']
    r['saved_pct'] = 100 * r['saved_pF'] / 700.353
    (out / 'final.json').write_text(json.dumps(r, indent=2) + '\n')
    print(json.dumps({
        'total_pF': round(r['total_cap_pF'], 2),
        'saved_pct': round(r['saved_pct'], 2),
        'pm_worst': round(r['pm_worst']['pm_deg'], 3),
        'pm_nom': round(r['pm_nom']['pm_deg'], 3),
        'load_up': [round(r['load_up']['min_V'], 4),
                    round(r['load_up']['max_V'], 4)],
        'load_down': [round(r['load_down']['min_V'], 4),
                      round(r['load_down']['max_V'], 4)],
        'psrr': {k: round(v, 2) for k, v in r['psrr'].items()},
        'noise': r['noise'], 'line': r['line'],
        'startup_noload': r['startup_noload'],
        'startup_100mA': r['startup_100mA'],
        'ondie': r['ondie'],
    }, indent=2), flush=True)


if __name__ == '__main__':
    main()
