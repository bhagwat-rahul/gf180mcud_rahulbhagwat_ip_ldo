#!/usr/bin/env python3
"""Sweep MIM capacitor multipliers and measure the proposal-critical specs.

The schematic/layout are not modified.  Each variant edits the capacitor
instance's `m` factor in a generated SPICE deck, then re-runs:
  * Tian loop gain / phase margin (worst standby and nominal full load)
  * exact 0<->100 mA / 100 ns load steps
  * PSRR at 1 kHz / 1 MHz
The script is intentionally a study tool, not a signoff runner.
"""
import argparse
import json
import re
import sys
from pathlib import Path

import numpy as np

ROOT = Path(__file__).resolve().parents[1]
sys.path.insert(0, str(ROOT / 'sim'))
from run import netlist, replace_once, corner_net, LOW, HIGH  # noqa: E402
from check_loopgain import simulate, read  # noqa: E402
from loopgain import tian, margins  # noqa: E402
import check_load_steps  # noqa: E402
import check_psrr  # noqa: E402


def set_cap(net, name, m):
    """Set the MIM instance multiplier for X<name>; m may be fractional."""
    pattern = re.compile(rf'^(X{re.escape(name)}\s+.*cap_mim[^\n]*)$', re.M)
    found = pattern.findall(net)
    if len(found) != 1:
        raise ValueError(f'expected one cap instance X{name}, found {len(found)}')
    old = found[0]
    if ' m=' in old:
        new = re.sub(r'\bm=\d+(?:\.\d+)?', f'm={m:g}', old)
    else:
        new = old + f' m={m:g}'
    return net.replace(old, new, 1)


def ac_case(base, out, corner, temp, vin, cap, load, standby, tag):
    net = corner_net(base, corner)
    net = replace_once(net, 'VSUP VIN 0 3.3', f'VSUP VIN 0 {vin}')
    net = replace_once(net, 'VEN EN 0 3.3', f'VEN EN 0 {vin}')
    net = replace_once(net, 'VSTBY STBY 0 0',
                       f'VSTBY STBY 0 {vin if standby else 0}')
    net = replace_once(net, 'ILOAD VOUT 0 1m', f'ILOAD VOUT 0 {load:g}')
    net = replace_once(net, 'CLOAD VOUT 0 100p', f'CLOAD VOUT 0 {cap:g}')
    net += f'\n.temp {temp:g}\n.nodeset v(vout)=1.8\n'
    net = replace_once(net, 'VREF_SS VFB GATE ldo_error_amp',
                       'VREF_SS VFB_TEST GATE ldo_error_amp')
    responses = []
    for excitation in ('voltage', 'current'):
        probe = f'VTEST VFB_TEST VFB dc 0 ac {int(excitation == "voltage")}\n'
        probe += f'ITEST VSS VFB_TEST dc 0 ac {int(excitation == "current")}\n'
        measured = replace_once(net, 'XEA VIN', probe + 'XEA VIN')
        sample = f'{tag}_{excitation}'
        simulate(out, sample, measured,
                 f'op\n'
                 f'ac dec 200 1 1e9\n'
                 f'wrdata {out / (sample + ".dat")} '
                 'real(v(xdut.vfb_test)) imag(v(xdut.vfb_test)) '
                 'real(i(v.xdut.vtest)) imag(i(v.xdut.vtest)) '
                 'real(v(xdut.vfb)) imag(v(xdut.vfb))')
        responses.append(read(out, sample))
    v, i = responses
    vv = v[:, 1] + 1j * v[:, 2]
    iv = v[:, 3] + 1j * v[:, 4]
    vi = i[:, 1] + 1j * i[:, 2]
    ii = i[:, 3] + 1j * i[:, 4]
    measured = margins(v[:, 0], tian(vv, iv, vi, ii))
    return {
        'pm_deg': measured.get('min_pm_deg'),
        'pm_ok': measured.get('pm_ok'),
        'crossings': measured.get('crossings_Hz_deg'),
    }


def metrics(base, out, tag, full=False):
    result = {}
    for label, args in (
            ('pm_worst', ('ss', -40, 3.6, 1e-9, 0, True)),
            ('pm_nom', ('typical', 27, 3.3, 1e-10, 0.1, False))):
        result[label] = ac_case(base, out, *args, f'{tag}_{label}')
    # Load step: up and down at the nominal proposal corner.
    for direction in ('up', 'down'):
        r = check_load_steps.check(base, out, 'typical', 27, 3.3, 100,
                                   direction, 2)
        result[f'load_{direction}'] = {
            'min_V': r['min_V'], 'max_V': r['max_V'],
            'recovery_us': r['recovery_us'], 'ok': r['ok'],
        }
    psrr = check_psrr.one(base, out, 'typical', 27, 3.3, 0.1, 100e-12)
    result['psrr'] = {
        '1k_dB': psrr.get('psrr_1k_db'),
        '100k_dB': psrr.get('psrr_100k_db'),
        '1m_dB': psrr.get('psrr_1m_db'),
    }
    if full:
        import check_noise
        import check_line
        noise = check_noise.one(base, out, 'typical', 27, 3.3, 0.1, 100e-12)
        result['noise'] = {
            'rms_uv': noise.get('rms_10_100k_uv'),
            'vn_1m_nv': noise.get('vn_1m_nv'),
        }
        line = check_line.tran_case(base, out, 'typical', 27, 0.1, 'down', 100)
        result['line'] = {
            'dev_mV': line.get('deviation_mV'),
            'recovery_us': line.get('recovery_us'),
        }
    return result


def main():
    p = argparse.ArgumentParser(description=__doc__)
    p.add_argument('--out', type=Path, default=ROOT / '.amp/cap_sweep')
    p.add_argument('--full', action='store_true',
                   help='also run noise and line for the baseline')
    args = p.parse_args()
    out = args.out.resolve()
    out.mkdir(parents=True, exist_ok=True)
    base = netlist(out / 'base')
    (out / 'base.spice').write_text(base)

    baseline = metrics(base, out, 'baseline', full=args.full)
    variants = []

    def try_cap(name, values):
        for m in values:
            vbase = set_cap(base, name, m)
            tag = f'{name}_m{m:g}'
            r = metrics(vbase, out, tag)
            r.update(cap=name, m=m, scale=m / (
                int(re.search(rf'^X{re.escape(name)}\s+.*?m=(\d+)',
                              base, re.M).group(1))
                if re.search(rf'^X{re.escape(name)}\s+.*?m=(\d+)', base, re.M)
                else 1))
            variants.append(r)
            print(json.dumps({'cap': name, 'm': m,
                              'pm_worst': r['pm_worst']['pm_deg'],
                              'load_up_ok': r['load_up']['ok'],
                              'psrr_1m': r['psrr']['1m_dB']}), flush=True)

    # Start with the dominant cap.  Integer multipliers keep the layout
    # tile-count interpretation unambiguous.
    try_cap('CC', [21, 16, 12, 8, 4, 2, 1])
    try_cap('CSWGCC', [6, 4, 3, 2, 1])
    try_cap('CIREF', [6, 4, 3, 2, 1])
    try_cap('CSWGC', [2, 1])
    try_cap('CGF', [2, 1])
    try_cap('CSS', [2, 1])

    (out / 'sweep.json').write_text(json.dumps(
        {'baseline': baseline, 'variants': variants}, indent=2) + '\n')
    print(f'wrote {out / "sweep.json"}')


if __name__ == '__main__':
    main()
