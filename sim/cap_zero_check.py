#!/usr/bin/env python3
"""Check whether the soft-start / reference caps can be removed entirely."""
import json
import sys
from pathlib import Path

import numpy as np

ROOT = Path(__file__).resolve().parents[1]
sys.path.insert(0, str(ROOT / 'sim'))
import cap_sweep as cs
from run import netlist, replace_once, corner_net
from check_loopgain import simulate, read

KEEP = {'CC': 20, 'CSWGCC': 1, 'CIREF': 1, 'CSWGC': 1, 'CSS': 1}
CASES = {
    'base': {},
    'zero_CSWGCC': {'CSWGCC': 1e-3},
    'zero_CSWGC': {'CSWGC': 1e-3},
    'zero_CSS': {'CSS': 1e-3},
    'zero_CIREF': {'CIREF': 1e-3},
    'zero_all4': {'CSWGCC': 1e-3, 'CSWGC': 1e-3, 'CSS': 1e-3,
                  'CIREF': 1e-3},
}


def make(base, settings):
    net = base
    for name, m in {**KEEP, **settings}.items():
        net = cs.set_cap(net, name, m)
    return net


def startup(vbase, out, tag, resistance):
    net = corner_net(vbase, 'typical')
    net = replace_once(net, 'ILOAD VOUT 0 1m', f'RLOAD VOUT 0 {resistance}')
    net = replace_once(net, 'VEN EN 0 3.3',
                       'VEN EN 0 PWL(0 0 10u 0 11u 3.3 800u 3.3 801u 0)')
    net += '\n.temp 27\n'
    simulate(out, tag, net,
             f'tran 20n 1.2m\nwrdata {out / (tag + ".dat")} '
             'v(vout) v(pgood) v(xdut.vref_ss) i(vsup)')
    d = read(out, tag)
    t, v, pgood, vref, isup = (d[:, i] for i in range(5))
    settle = float(np.interp(750e-6, t, v))
    on = (t > 10e-6) & (t < 800e-6)
    t95 = t[on][np.argmax(v[on] >= 0.95 * settle)]
    return {'max': float(v[on].max()), 'settle_750us': settle,
            'overshoot_mV': float((v[on].max() - settle) * 1e3),
            'peak_isup_mA': float(isup[on].max() * 1e3),
            't95_us': float((t95 - 10e-6) * 1e6),
            'vref_750us': float(np.interp(750e-6, t, vref)),
            'off': float(v[-1]),
            'ok': bool(1.746 <= settle <= 1.854 and v[-1] < 0.01)}


def ondie(vbase, out, tag):
    net = corner_net(vbase, 'typical')
    net = replace_once(net, 'VSUP VIN 0 3.3', 'VSUP VIN 0 3.3 ac 1')
    net = replace_once(net, 'ILOAD VOUT 0 1m', 'ILOAD VOUT 0 0')
    net = replace_once(net, 'VLDENB LDENB 0 3.3', 'VLDENB LDENB 0 0')
    net += '\n.temp 27\n.nodeset v(vout)=1.8\n'
    simulate(out, tag, net,
             f'op\nwrdata {out / (tag + "_op.dat")} v(vout) i(vsup)\n'
             f'noise v(vout) VSUP dec 30 10 1e5\n'
             'setplot noise1\n'
             f'wrdata {out / (tag + ".dat")} frequency onoise_spectrum')
    d = read(out, tag)
    f, vn = d[:, 0], d[:, 2]
    trap = getattr(np, 'trapezoid', None) or getattr(np, 'trapz')
    rms = float(np.sqrt(trap(vn[f <= 1e5] ** 2, f[f <= 1e5]))) * 1e6
    op = read(out, tag + '_op')[0]
    return {'vout': float(op[1]), 'isup_mA': float(-op[2] * 1e3),
            'rms_uv': rms}


def main():
    out = (ROOT / '.amp/cap_sweep').resolve()
    base = netlist(out / 'base9')
    (out / 'base9.spice').write_text(base)
    results = {}
    for tag, settings in CASES.items():
        net = make(base, settings)
        r = {}
        for load, resistance in (('noload', '1e12'), ('100mA', '18')):
            r[f'startup_{load}'] = startup(
                net, out, f'zstart_{tag}_{load}', resistance)
        r['ondie'] = ondie(net, out, f'zondie_{tag}')
        results[tag] = r
        print(tag, json.dumps(r), flush=True)
    (out / 'zero_check.json').write_text(json.dumps(results, indent=2) + '\n')


if __name__ == '__main__':
    main()
