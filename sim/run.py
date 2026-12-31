#!/usr/bin/env python3
"""Netlist the editable Xschem design and characterize it with real GF180 models.

Run inside IIC-OSIC after `iic-pdk gf180mcuD`. --full expands the DC/AC/PVT
matrix, not the transient matrix. All simulation inputs, logs, and data are kept.
No implementation netlist is maintained separately from the schematics.
"""

import argparse
from concurrent.futures import ThreadPoolExecutor
import csv
import hashlib
from itertools import product
import json
import os
from pathlib import Path
import re
import subprocess

import numpy as np

from loopgain import margins, tian


ROOT = Path(__file__).resolve().parents[1]
SCHEMATICS = ROOT / 'schematics'
LOW, HIGH = 1.8 * 0.97, 1.8 * 1.03
STANDBY_IQ_MAX = 20e-6
STARTUP_MIN = -0.05  # bounded negative tolerance during startup; target is 0 V


def dc_metrics(d, standby):
    maximum = .001 if standby else .1
    if len(d) != 101 or not np.allclose(d[:, 0], np.linspace(0, maximum, 101), rtol=1e-8, atol=1e-12):
        raise ValueError('Incomplete DC load sweep')
    iq_vin = -d[:, 2] - d[:, 0]
    iq_total = iq_vin + 1e-6 - d[:, 3]  # imported bias and reference current
    return dict(vout_min_V=float(d[:, 1].min()), vout_max_V=float(d[:, 1].max()),
                iq_vin_max_A=float(iq_vin.max()), iq_total_max_A=float(iq_total.max()),
                dc_ok=bool(np.all((d[:, 1] >= LOW) & (d[:, 1] <= HIGH))),
                iq_ok=bool(not standby or iq_total.max() <= STANDBY_IQ_MAX))


def replace_once(text, old, new):
    if text.count(old) != 1:
        raise ValueError(f'Expected one occurrence of {old!r}; recheck schematic interface')
    return text.replace(old, new)


def netlist(out, schematics=SCHEMATICS):
    """Netlist the editable hierarchy and record its source/model provenance."""
    schematics = schematics.resolve()
    out.mkdir(parents=True, exist_ok=True)
    models = Path(os.environ['PDK_ROOT']) / 'gf180mcuD/libs.tech/ngspice'
    if not (models / 'sm141064.spice').exists():
        raise FileNotFoundError(f'GF180MCU-D not installed under {models}')
    with (out / 'netlist.log').open('w') as log:
        subprocess.run(['xschem', '-n', '-q', '-x', '-b', '--rcfile', './xschemrc',
                        '-o', str(out), '-N', 'ldo_tb.spice', 'ldo_tb.sch'],
                       cwd=schematics, stdout=log, stderr=log, check=True)
    base = (out / 'ldo_tb.spice').read_text()
    base = re.sub(r'(?ims)^\.control\s*$.*?^\.endc\s*$', '', base)
    base = re.sub(r'(?im)^\.end\s*$', '', base)
    base = base.replace('/foss/pdks/gf180mcuD/libs.tech/ngspice', str(models))
    manifest = {str(p.relative_to(ROOT) if p.is_relative_to(ROOT) else p):
                hashlib.sha256(p.read_bytes()).hexdigest()
                for p in sorted(schematics.iterdir()) if p.is_file()}
    manifest['model_sha256'] = hashlib.sha256((models / 'sm141064.spice').read_bytes()).hexdigest()
    manifest['mim_model_sha256'] = hashlib.sha256(
        (models / 'sm141064_mim.spice').read_bytes()).hexdigest()
    manifest['design_sha256'] = hashlib.sha256(
        (models / 'design.ngspice').read_bytes()).hexdigest()
    (out / 'sources.json').write_text(json.dumps(manifest, indent=2) + '\n')
    return base


def corner_net(base, corner):
    """Apply one MOS corner and the matching available passive corner.

    The passive decks define typical/ff/ss and statistical. Mixed MOS corners
    (fs/sf) leave the passives at typical instead of inventing a skew.
    """
    net = replace_once(base, 'sm141064.spice typical', f'sm141064.spice {corner}')
    passive = corner if corner in ('typical', 'ff', 'ss', 'statistical') else 'typical'
    net = replace_once(net, 'sm141064.spice res_typical',
                       f'sm141064.spice res_{passive}')
    net = replace_once(net, 'sm141064.spice mimcap_typical',
                       f'sm141064.spice mimcap_{passive}')
    return net


class Bench:
    def __init__(self, base, out, schematics=SCHEMATICS):
        self.base = base
        self.out = out
        self.schematics = schematics.resolve()

    def run(self, name, net, commands):
        out = self.out
        path = out / f'{name}.spice'
        path.write_text(net + '\n.control\nset num_threads=1\nset wr_singlescale\nset wr_vecnames\n'
                        'set numdgt=17\n' + commands + '\n.endc\n.end\n')
        with (out / f'{name}.log').open('w') as log:
            subprocess.run(['ngspice', '-b', str(path)], cwd=self.schematics,
                           stdout=log, stderr=log, check=True)
        log = (out / f'{name}.log').read_text()
        # GF180MCU-D uses BSIM models.  This ngspice build also probes
        # optional IHP OSDI libraries; their absence is not a design error.
        # Drop only those loader messages before the fatal-error check.
        log = '\n'.join(line for line in log.splitlines()
                        if 'osdi' not in line.lower())
        # ngspice can exit successfully after errors in a .control command.
        if re.search(r'(?im)^\s*(error\b|fatal\b)|timestep too small|analysis aborted', log):
            raise RuntimeError(f'Simulation error; inspect {name}.log')

    def data(self, name):
        values = np.loadtxt(self.out / f'{name}.dat', skiprows=1, ndmin=2)
        if not np.isfinite(values).all():
            raise RuntimeError(f'Non-finite results in {name}')
        return values

    def circuit(self, corner='typical', temp=27, vin=3.3, current=.001, cap=100e-12, standby=False):
        net = corner_net(self.base, corner)
        net = replace_once(net, 'VSUP VIN 0 3.3', f'VSUP VIN 0 {vin}')
        net = replace_once(net, 'VEN EN 0 3.3', f'VEN EN 0 {vin}')
        net = replace_once(net, 'VSTBY STBY 0 0', f'VSTBY STBY 0 {vin if standby else 0}')
        net = replace_once(net, 'ILOAD VOUT 0 1m', f'ILOAD VOUT 0 {current}')
        net = replace_once(net, 'CLOAD VOUT 0 100p', f'CLOAD VOUT 0 {cap}')
        return net + f'\n.temp {temp}\n'

    def dc_case(self, case):
        corner, temp, vin, standby = case
        name = f'dc_{corner}_{temp}_{vin}_{int(standby)}'
        maximum, step = (.001, .00001) if standby else (.1, .001)
        self.run(name, self.circuit(corner, temp, vin, standby=standby),
                 f'dc ILOAD 0 {maximum} {step}\nwrdata {self.out / (name + ".dat")} '
                 'v(vout) i(vsup) i(vref) v(pgood) v(xdut.gate)')
        return dict(name=name, corner=corner, temp_C=temp, vin_V=vin, standby=standby,
                    **dc_metrics(self.data(name), standby))

    def ac_case(self, case):
        out, run, data = self.out, self.run, self.data
        corner, temp, vin, cap, current, standby = case
        name = f'ac_{corner}_{temp}_{vin}_{cap}_{current}_{int(standby)}'
        net = self.circuit(corner, temp, vin, current, cap, standby)
        # Tian's two-source probe keeps DC closed and accounts for loading
        # in both directions. Adaptive bias/local compensation remain closed;
        # this is an outer-loop measurement, not whole-circuit signoff.
        # An ideal full-load sink can make Newton converge to an unphysical
        # negative-output solution. A nodeset is a solver guess, not a clamp.
        # Startup tests below intentionally have no nodeset or forced IC.
        net += '\n.nodeset v(vout)=1.8\n'
        net = replace_once(net, 'VREF_SS VFB GATE ldo_error_amp',
                           'VREF_SS VFB_TEST GATE ldo_error_amp')
        for excitation in ['voltage', 'current']:
            probe = f'VTEST VFB_TEST VFB dc 0 ac {int(excitation == "voltage")}\n'
            probe += f'ITEST VSS VFB_TEST dc 0 ac {int(excitation == "current")}\n'
            measured = replace_once(net, 'XEA VIN', probe + 'XEA VIN')
            sample = f'{name}_{excitation}'
            run(sample, measured, f'op\nwrdata {out / (sample + "_op.dat")} '
                'v(vout) v(xdut.gate) v(xdut.pb) v(xdut.xea.ea)\n'
                f'ac dec 200 1 1e9\nwrdata {out / (sample + ".dat")} '
                'real(v(xdut.vfb_test)) imag(v(xdut.vfb_test)) '
                'real(i(v.xdut.vtest)) imag(i(v.xdut.vtest)) '
                'real(v(xdut.vfb)) imag(v(xdut.vfb))')
        voltage, current_data = data(name + '_voltage'), data(name + '_current')
        np.testing.assert_array_equal(voltage[:, 0], current_data[:, 0])
        np.testing.assert_allclose(voltage[:, 0], np.logspace(0, 9, 1801))
        np.testing.assert_allclose(data(name + '_voltage_op'), data(name + '_current_op'),
                                   rtol=1e-6, atol=1e-8)
        op = float(data(name + '_voltage_op')[0, 1])
        vv, iv = voltage[:, 1] + 1j * voltage[:, 2], voltage[:, 3] + 1j * voltage[:, 4]
        vi, ii = current_data[:, 1] + 1j * current_data[:, 2], current_data[:, 3] + 1j * current_data[:, 4]
        loop = tian(vv, iv, vi, ii)
        measured = margins(voltage[:, 0], loop)
        legacy = -(voltage[:, 5] + 1j * voltage[:, 6]) / vv
        # Preserve the existing plotting interface; raw probe responses are
        # also retained so orientation/sign and the old approximation can be audited.
        np.savetxt(out / (name + '.dat'), np.column_stack((voltage[:, 0], loop.real, loop.imag)),
                   header='frequency_Hz loop_real loop_imag')
        measured['valid'] = bool(LOW <= op <= HIGH and measured['valid'])
        measured['pm_ok'] = bool(measured['valid'] and measured['pm_ok'])
        return dict(name=name, corner=corner, temp_C=temp, vin_V=vin, cap_F=cap,
                    load_A=current, standby=standby, op_vout_V=op,
                    method='Tian two-excitation', **measured,
                    voltage_only_crossings_Hz_deg=margins(voltage[:, 0], legacy)['crossings_Hz_deg'])

    def startup(self, name, resistance, corner, temp, vin=3.3):
        net = replace_once(self.circuit(corner, temp, vin), 'ILOAD VOUT 0 0.001', f'RLOAD VOUT 0 {resistance}')
        net = replace_once(net, f'VEN EN 0 {vin}',
                           f'VEN EN 0 PWL(0 0 10u 0 11u {vin} 800u {vin} 801u 0)')
        self.run(name, net, f'tran 20n 1.2m\nwrdata {self.out / (name + ".dat")} '
                 'v(vout) v(pgood) v(en) v(xdut.vref_ss)')
        d = self.data(name)
        if d[-1, 0] < .0012 * .999:
            raise ValueError('Truncated startup')
        settled = float(d[np.argmin(abs(d[:, 0] - .00075)), 1])
        discharged = d[(d[:, 0] >= .000801) & (d[:, 1] < .18), 0]
        discharge_us = float((discharged[0] - .000801) * 1e6) if len(discharged) else None
        off_pgood = float(d[-1, 2])
        min_v, max_v = float(d[:, 1].min()), float(d[:, 1].max())
        settled_ok = bool(LOW <= settled <= HIGH and d[-1, 1] < .01
                          and off_pgood < .33 and discharge_us is not None
                          and discharge_us < 10)
        return dict(name=name, min_V=min_v, max_V=max_v, settled_V=settled, off_V=float(d[-1, 1]),
                    off_pgood_V=off_pgood, discharge_90pct_us=discharge_us, settled_ok=settled_ok,
                    startup_ok=bool(min_v >= STARTUP_MIN and max_v <= HIGH and settled_ok))

    def modes(self, corner='typical', temp=27, vin=3.3):
        net = replace_once(self.circuit(corner, temp, vin), 'VSTBY STBY 0 0',
                           f'VSTBY STBY 0 PWL(0 0 200u 0 201u {vin} 600u {vin} 601u 0)')
        self.run('modes', net, f'tran 20n 1m\nwrdata {self.out / "modes.dat"} v(vout) v(stby) i(vsup) v(pgood)')
        d = self.data('modes')
        if d[-1, 0] < .001 * .999:
            raise ValueError('Truncated mode change')
        return dict(name='modes', min_V=float(d[:, 1].min()), max_V=float(d[:, 1].max()),
                    settled_ok=bool(np.all((d[:, 1] >= LOW) & (d[:, 1] <= HIGH))))

    def pgood(self, corner='typical', temp=27, vin=3.3):
        net = replace_once(self.circuit(corner, temp, vin),
                           'XDUT VIN 0 VREF IBIAS EN STBY LDENB VOUT PGOOD VIN VIN VIN VIN ldo_top',
                           f'XBIAS VIN 0 IBIAS EN STBY GATE ENB PB ldo_bias\nVGATE GATE 0 {vin}\n'
                           'XPG VIN 0 PB EN ENB VREF VFB PGOOD ldo_pgood\n'
                           'VFB VFB 0 PWL(0 .9 100u .9 1.1m 1.2 1.2m 1.2 2.2m .9)')
        net = replace_once(net, 'ILOAD VOUT 0 0.001', 'RLOAD VOUT 0 1k')
        self.run('pgood', net, f'tran 100n 2.3m\nwrdata {self.out / "pgood.dat"} v(vfb) v(pgood)')
        d = self.data('pgood')
        if d[-1, 0] < .0023 * .999:
            raise ValueError('Truncated PGOOD ramp')
        high = d[:, 2] > vin / 2
        rises = np.where(~high[:-1] & high[1:])[0] + 1
        falls = np.where(high[:-1] & ~high[1:])[0] + 1
        rising = [float(1.5 * d[i, 1]) for i in rises]
        falling = [float(1.5 * d[i, 1]) for i in falls]
        return dict(rising_equivalent_vout_V=rising, falling_equivalent_vout_V=falling,
                    ok=len(rising) == len(falling) == 1 and 1.59 < rising[0] < 1.65 and 1.50 < falling[0] < 1.56)


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument('--full', action='store_true')
    subset = parser.add_mutually_exclusive_group()
    subset.add_argument('--dc-only', action='store_true')
    subset.add_argument('--ac-only', action='store_true')
    parser.add_argument('--jobs', type=int, default=4)
    parser.add_argument('--out', type=Path, default=ROOT / '.amp/in/sim')
    parser.add_argument('--schematics', type=Path, default=SCHEMATICS)
    args = parser.parse_args()
    out = args.out.resolve()
    bench = Bench(netlist(out, args.schematics), out, args.schematics)
    circuit, run, data = bench.circuit, bench.run, bench.data
    corners = ['typical', 'ff', 'ss', 'fs', 'sf'] if args.full else ['typical']
    temps = [-40, 27, 125] if args.full else [27]
    volts = [3.0, 3.3, 3.6] if args.full else [3.3]
    caps = [10e-12, 100e-12, 1e-9] if args.full else [100e-12]
    loads = [0, 1e-5, 1e-4, .001, .01, .1]
    pvts = list(product(corners, temps, volts))
    failures = {}
    results = dict(full=args.full, failures=failures)

    def finish():
        (out / 'results.json').write_text(json.dumps(results, indent=2) + '\n')
        for name in ('dc', 'ac', 'dropout'):
            if name in results:
                rows = results[name]
                with (out / f'{name}.csv').open('w') as f:
                    writer = csv.DictWriter(f, fieldnames=list(rows[0]))
                    writer.writeheader()
                    writer.writerows(rows)
        print('Failures:', failures)
        print('Outputs:', out)
        raise SystemExit(int(any(failures.values())))

    with ThreadPoolExecutor(max_workers=args.jobs) as pool:
        if not args.ac_only:
            dc = list(pool.map(bench.dc_case, [(*pvt, mode) for pvt in pvts for mode in [False, True]]))
            results['dc'] = dc
            failures['dc'] = sum(not r['dc_ok'] for r in dc)
            failures['standby_iq'] = sum(not r['iq_ok'] for r in dc)
        if not args.dc_only:
            cases = [(*pvt, cap, current, mode) for pvt in pvts for cap in caps
                     for mode in [False, True] for current in (loads if not mode else [0, .001])]
            ac = list(pool.map(bench.ac_case, cases))
            results['ac'] = ac
            failures['ac'] = sum(not r['pm_ok'] for r in ac)
    if args.ac_only:
        finish()

    # Dropout characterization uses a fresh DC sweep, not an AC operating point.
    dropout = []
    for corner, temp in product(corners, temps):
        name = f'drop_{corner}_{temp}'
        net = circuit(corner, temp, current=.1)
        # EN tracks VIN during the supply sweep instead of exceeding its rail.
        net = replace_once(net, 'VEN EN 0 3.3', 'EEN EN 0 VIN 0 1')
        net += '\n.nodeset v(vout)=1.8\n'
        run(name, net, f'dc VSUP 3.3 1.7 -0.005\nwrdata {out / (name + ".dat")} v(vout)')
        d = data(name)
        at_21 = float(d[np.argmin(abs(d[:, 0] - 2.1)), 1])
        good = d[(d[:, 1] >= LOW) & (d[:, 1] <= HIGH)]
        dropout.append(dict(corner=corner, temp_C=temp, vout_at_2p1V=at_21,
                            lowest_VIN_in_band=float(good[:, 0].min()) if len(good) else None,
                            headroom_300mV_ok=LOW <= at_21 <= HIGH))

    results['dropout'] = dropout
    failures['dropout'] = sum(not r['headroom_300mV_ok'] for r in dropout)
    if args.dc_only:
        finish()

    transient = []
    for name, edge in [('load_10us', 10e-6), ('load_100ns', 100e-9)]:
        points = [(0, 0), (.0002, 0), (.0002 + edge, .001), (.0005, .001),
                  (.0005 + edge, .1), (.0008, .1), (.0008 + edge, .001),
                  (.0011, .001), (.0011 + edge, 0)]
        pwl = ' '.join(f'{t:.9g} {i:.9g}' for t, i in points)
        net = replace_once(circuit(current=0), 'ILOAD VOUT 0 0',
                           f'VCMD LOAD_CMD 0 PWL({pwl})\n'
                           'VLOAD_SENSE VOUT LOAD_TOP 0\n'
                           'BLOAD LOAD_TOP 0 I=v(LOAD_CMD)*min(max(v(VOUT)/0.1,0),1)')
        run(name, net, f'tran 20n 1.5m\nwrdata {out / (name + ".dat")} '
            'v(vout) v(pgood) i(vload_sense) v(xdut.gate)')
        d = data(name)
        settled = [float(d[np.argmin(abs(d[:, 0] - t)), 1]) for t in [.00045, .00075, .00105, .00145]]
        transient.append(dict(name=name, min_V=float(d[:, 1].min()), max_V=float(d[:, 1].max()),
                              settled_V=settled, settled_ok=all(LOW <= v <= HIGH for v in settled)))

    startups = [('startup_no_load', 1e12, 'typical', 27),
                ('startup_1mA', 1800, 'typical', 27), ('startup_100mA', 18, 'typical', 27)]
    if args.full:
        startups += [('startup_hot_ff', 1e12, 'ff', 125),
                     ('startup_cold_tt', 18, 'typical', -40),
                     ('startup_ss_27', 18, 'ss', 27), ('startup_ss_125', 18, 'ss', 125)]
    transient.extend(bench.startup(*case) for case in startups)
    transient.append(bench.modes())
    pgood = bench.pgood()

    results.update(transient=transient, pgood=pgood)
    failures.update(transient=sum(not r['settled_ok'] for r in transient),
                    startup=sum(not r.get('startup_ok', True) for r in transient
                                if r['name'].startswith('startup')),
                    pgood=int(not pgood['ok']))
    print(json.dumps({k: results[k] for k in ['failures', 'transient', 'pgood']}, indent=2))
    print('DC range:', min(r['vout_min_V'] for r in dc), max(r['vout_max_V'] for r in dc))
    print('Max STANDBY Iq (VIN + imported bias/reference):', max(r['iq_total_max_A'] for r in dc if r['standby']))
    print('Worst valid Tian outer-loop margin:', min((r for r in ac if r['valid']),
                                                   key=lambda r: r['min_pm_deg'], default=None))
    finish()


if __name__ == '__main__':
    main()
