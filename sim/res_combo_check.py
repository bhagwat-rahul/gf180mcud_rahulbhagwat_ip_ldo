#!/usr/bin/env python3
"""Full metric check for the free-area resistor combination."""
import json
import sys
from pathlib import Path

ROOT = Path(__file__).resolve().parents[1]
sys.path.insert(0, str(ROOT / 'sim'))
import cap_sweep as cs
import cap_candidates as cc
import res_followup as rf
from run import netlist


def main():
    out = (ROOT / '.amp/res_combo_check').resolve()
    base = netlist(out / 'base')
    vnet = rf.combo(base)
    (out / 'combo.spice').write_text(vnet)
    r = cs.metrics(vnet, out, 'combo', full=True)
    for load, resistance in (('noload', '1e12'), ('100mA', '18')):
        r[f'startup_{load}'] = cc.startup(
            vnet, out, f'combo_start_{load}', resistance)
    r['ondie'] = cc.ondie_noise(vnet, out, 'combo_ondie')
    (out / 'combo.json').write_text(json.dumps(r, indent=2) + '\n')
    print(json.dumps({
        'pm_worst': r['pm_worst']['pm_deg'],
        'pm_nom': r['pm_nom']['pm_deg'],
        'load_up': [r['load_up']['min_V'], r['load_up']['max_V']],
        'load_down': [r['load_down']['min_V'], r['load_down']['max_V']],
        'psrr': r['psrr'], 'noise': r['noise'], 'line': r['line'],
        'startup_noload': r['startup_noload'],
        'startup_100mA': r['startup_100mA'],
        'ondie': r['ondie'],
    }, indent=2), flush=True)


if __name__ == '__main__':
    main()
