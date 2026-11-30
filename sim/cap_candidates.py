#!/usr/bin/env python3
"""Candidate cap cuts: near-baseline CC trims, combined free cuts, startup."""
import json
import sys
from pathlib import Path

import numpy as np

ROOT = Path(__file__).resolve().parents[1]
sys.path.insert(0, str(ROOT / 'sim'))
import cap_sweep as cs
from run import netlist, replace_once, corner_net
from check_loopgain import simulate, read


def startup(vbase, out, tag, resistance):
    net = corner_net(vbase, 'typical')
    net = replace_once(net, 'ILOAD VOUT 0 1m', f'RLOAD VOUT 0 {resistance}')
    net = replace_once(net, 'VEN EN 0 3.3',
                       'VEN EN 0 PWL(0 0 10u 0 11u 3.3 800u 3.3 801u 0)')
    net += '\n.temp 27\n'
    simulate(out, tag, net,
             f'tran 20n 1.2m\nwrdata {out / (tag + ".dat")} '
             'v(vout) v(pgood) v(en) v(xdut.vref_ss)')
    d = read(out, tag)
    t, v = d[:, 0], d[:, 1]
    settle = float(np.interp(750e-6, t, v))
    off = float(v[-1])
    dis = t[(t >= 801e-6) & (v < 0.18)]
    return {'min': float(v.min()), 'max': float(v.max()),
            'settle_750us': settle, 'off': off,
            'discharge_us': float((dis[0] - 801e-6) * 1e6) if len(dis) else None,
            'ok': bool(1.746 <= settle <= 1.854 and off < 0.01)}


def ondie_noise(vbase, out, tag):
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
    base = netlist(out / 'base2')
    (out / 'base2.spice').write_text(base)
    for tag, cap, m in (('CC_m20', 'CC', 20), ('CC_m19', 'CC', 19),
                        ('CC_m18', 'CC', 18)):
        v = cs.set_cap(base, cap, m)
        r = cs.metrics(v, out, tag)
        print(tag, json.dumps({k: r[k] for k in
              ('pm_worst', 'pm_nom', 'load_up', 'load_down', 'psrr')}),
              flush=True)
    combined = base
    for cap, m in (('CSWGCC', 1), ('CIREF', 1), ('CSWGC', 1),
                   ('CGF', 1), ('CSS', 1)):
        combined = cs.set_cap(combined, cap, m)
    r = cs.metrics(combined, out, 'combined_free')
    print('combined_free', json.dumps({k: r[k] for k in
          ('pm_worst', 'pm_nom', 'load_up', 'load_down', 'psrr')}), flush=True)
    for tag, vbase in (('base', base), ('combined_free', combined)):
        for load, res in (('noload', '1e12'), ('100mA', '18')):
            try:
                print('startup', tag, load,
                      json.dumps(startup(vbase, out, f'start_{tag}_{load}', res)),
                      flush=True)
            except Exception as exc:
                print('startup', tag, load, 'ERR', exc, flush=True)
        try:
            print('ondie', tag, json.dumps(ondie_noise(vbase, out, f'ondie_{tag}')),
                  flush=True)
        except Exception as exc:
            print('ondie', tag, 'ERR', exc, flush=True)


if __name__ == '__main__':
    main()
