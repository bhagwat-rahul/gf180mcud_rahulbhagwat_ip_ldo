#!/usr/bin/env python3
"""Startup check for the individual resistor value cuts."""
import json
import sys
from pathlib import Path

ROOT = Path(__file__).resolve().parents[1]
sys.path.insert(0, str(ROOT / 'sim'))
import cap_candidates as cc
import res_sweep as rs
import res_followup as rf
from run import netlist


def main():
    out = (ROOT / '.amp/res_startup').resolve()
    base = netlist(out / 'base')
    variants = {
        'base': lambda n: n,
        'RTH_RLOW_RHYS_x0.5': lambda n: rs.scale_length(
            n, ['RTH', 'RLOW', 'RHYS'], 0.5),
        'RSWGC_RSWGCC_x0.5': lambda n: rs.scale_length(
            n, ['RSWGC', 'RSWGCC'], 0.5),
        'RMODE_D_x0.5': lambda n: rs.scale_length(n, ['RMODE_D'], 0.5),
        'RBLEDPD1_x0.5': lambda n: rs.scale_length(n, ['RBLEDPD1'], 0.5),
        'RBLEDPD2_x0.5': lambda n: rs.scale_length(n, ['RBLEDPD2'], 0.5),
        'RPRE_area_half': lambda n: rs.swap_model(
            n, 'RPRE', 'ppolyf_u', 100, 34.114),
        'free_area_combo': rf.combo,
    }
    results = {}
    for name, edit in variants.items():
        vnet = edit(base)
        r = {}
        for load, resistance in (('noload', '1e12'), ('100mA', '18')):
            r[f'startup_{load}'] = cc.startup(
                vnet, out, f'{name}_{load}', resistance)
        results[name] = r
        print(name, json.dumps(r), flush=True)
    (out / 'startup.json').write_text(json.dumps(results, indent=2) + '\n')


if __name__ == '__main__':
    main()
