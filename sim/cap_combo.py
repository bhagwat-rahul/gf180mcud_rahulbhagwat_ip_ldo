#!/usr/bin/env python3
"""Combine the best cap cuts and check PM/load/PSRR/startup/on-die noise."""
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


def total_cap(settings):
    total = 0.0
    for name, (base, m0) in BASE_CAP.items():
        m = settings.get(name, m0)
        total += base * m / m0
    return total


def make(base, settings):
    net = base
    for name, m in settings.items():
        if m != BASE_CAP[name][1]:
            net = cs.set_cap(net, name, m)
    return net


def main():
    out = (ROOT / '.amp/cap_sweep').resolve()
    base = netlist(out / 'base3')
    (out / 'base3.spice').write_text(base)
    free_m1 = {'CSWGCC': 1, 'CIREF': 1, 'CSWGC': 1, 'CGF': 1, 'CSS': 1}
    free_m0 = {'CSWGCC': 1e-3, 'CIREF': 1e-3, 'CSWGC': 1e-3,
               'CGF': 1e-3, 'CSS': 1e-3}
    variants = {
        'baseline': {},
        'free_m1': free_m1,
        'free_m1_CC20': {**free_m1, 'CC': 20},
        'free_m1_CC19': {**free_m1, 'CC': 19},
        'free_m1_CC18': {**free_m1, 'CC': 18},
        'free_m0': free_m0,
        'free_m0_CC20': {**free_m0, 'CC': 20},
        'free_m0_CC19': {**free_m0, 'CC': 19},
    }
    results = {}
    for tag, settings in variants.items():
        net = make(base, settings)
        r = cs.metrics(net, out, tag)
        r['total_cap_pF'] = total_cap(settings)
        r['saved_pF'] = 700.353 - r['total_cap_pF']
        r['saved_pct'] = 100 * r['saved_pF'] / 700.353
        results[tag] = r
        print(tag, json.dumps({
            'total_pF': round(r['total_cap_pF'], 1),
            'saved_pct': round(r['saved_pct'], 1),
            'pm_worst': round(r['pm_worst']['pm_deg'], 2),
            'pm_nom': round(r['pm_nom']['pm_deg'], 2),
            'load_up': [round(r['load_up']['min_V'], 4),
                        round(r['load_up']['max_V'], 4)],
            'load_down': [round(r['load_down']['min_V'], 4),
                          round(r['load_down']['max_V'], 4)],
            'psrr_1m': round(r['psrr']['1m_dB'], 2),
        }), flush=True)
    best = 'free_m1_CC19'
    for tag in ('free_m1', best):
        net = make(base, variants[tag])
        for load, res in (('noload', '1e12'), ('100mA', '18')):
            results[tag][f'startup_{load}'] = cc.startup(
                net, out, f'start_{tag}_{load}', res)
        results[tag]['ondie'] = cc.ondie_noise(net, out, f'ondie_{tag}')
    (out / 'combo.json').write_text(json.dumps(results, indent=2) + '\n')
    print('wrote', out / 'combo.json')


if __name__ == '__main__':
    main()
