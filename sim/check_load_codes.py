"""Check all static load settings on the complete LDO, measuring the bank branch alone."""
import tempfile
from pathlib import Path

from check_loopgain import read, simulate
from run import HIGH, LOW, corner_net, netlist, replace_once


def check(base, out, corner, temp, vin, bias):
    base = replace_once(corner_net(base, corner), 'XLOAD VIN VSS IBIAS LDENB PGOOD STBY VOUT',
                        'VSENSE VOUT BANK 0\nXLOAD VIN VSS IBIAS LDENB PGOOD STBY BANK')
    currents, outputs, flags = [], [], []
    regulation_ok = True
    settings = [(i, 0, 0, 1) for i in range(16)] + [(15, 1, 0, 1), (15, 0, 1, 1), (15, 0, 0, 0)]
    for index, (code, standby, disable, en) in enumerate(settings):
        deck = base
        for old, new in [('VSUP VIN 0 3.3', f'VSUP VIN 0 {vin}'),
                         ('VEN EN 0 3.3', f'VEN EN 0 {vin*en}'),
                         ('IBIAS 0 IBIAS 1u', f'IBIAS 0 IBIAS {bias}u'),
                         ('ILOAD VOUT 0 1m', 'ILOAD VOUT 0 0'),
                         ('VLDENB LDENB 0 3.3', f'VLDENB LDENB 0 {disable*vin}'),
                         ('VSTBY STBY 0 0', f'VSTBY STBY 0 {standby*vin}'),
                         ('PGOOD VIN VIN VIN VIN ldo_top', 'PGOOD ' + ' '.join(
                             'VIN' if code & (1 << i) else '0' for i in range(4)) + ' ldo_top')]:
            deck = replace_once(deck, old, new)
        deck += f'\n.temp {temp}\n.nodeset v(vout)={1.8*en} v(pgood)={vin*en} v(xdut.vref_ss)={1.2*en}\n'
        name = f'code_{index}'
        simulate(out, name, deck, f'op\nwrdata {out}/{name}.dat v(vout) v(pgood) i(v.xdut.vsense)')
        _, vout, pgood, bank = read(out, name)[0]
        regulation_ok &= (LOW <= vout <= HIGH and pgood > .8*vin if en
                          else abs(vout) < .18 and pgood < .2*vin)
        currents.append(float(bank))
        outputs.append(float(vout))
        flags.append(float(pgood))
    enabled = currents[:16]
    step = enabled[-1] / 16
    steps_ok = all(abs(b-a-step) < .25*step for a, b in zip([0]+enabled, enabled))
    overrides_ok = all(abs(i) < 100e-6 for i in currents[16:])
    return dict(bias_uA=bias, codes_A=enabled, vout_V=outputs, pgood_V=flags,
                standby_A=currents[16], disabled_A=currents[17],
                off_A=currents[18], regulation_ok=bool(regulation_ok), steps_ok=steps_ok,
                ok=bool(regulation_ok and enabled[-1] > .100 and steps_ok and overrides_ok))


def main():
    with tempfile.TemporaryDirectory() as work:
        out = Path(work)
        base = netlist(out)
        for corner, temp, vin, bias in [('typical', 27, 3.3, 1), ('ss', -40, 3, .95),
                                        ('ff', 125, 3.6, 1.05)]:
            row = check(base, out, corner, temp, vin, bias)
            print(f'{corner} {temp} C: bank mA by code: ' + ' '.join(f'{a*1000:.2f}' for a in row['codes_A']))
            if not row['ok']:
                raise SystemExit(f'Failed load bank: {row}')


if __name__ == '__main__':
    main()
