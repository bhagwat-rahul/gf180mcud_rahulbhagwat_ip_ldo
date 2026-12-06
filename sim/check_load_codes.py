"""Check all static load settings on the complete LDO, measuring the bank branch alone."""
import re
import subprocess
import tempfile
from pathlib import Path

from run import corner_net, netlist, replace_once


def main():
    with tempfile.TemporaryDirectory() as work:
        base = netlist(Path(work))
        base = replace_once(base, 'XLOAD VIN VSS IBIAS LDENB PGOOD STBY VOUT',
                            'VSENSE VOUT BANK 0\nXLOAD VIN VSS IBIAS LDENB PGOOD STBY BANK')
        for corner, temp, vin, bias in [('typical', 27, 3.3, 1), ('ss', -40, 3, .95),
                                         ('ff', 125, 3.6, 1.05)]:
            enabled = []
            for code, standby, disable, en in ([(i, 0, 0, 1) for i in range(16)] +
                                               [(15, 1, 0, 1), (15, 0, 1, 1), (15, 0, 0, 0)]):
                deck = corner_net(base, corner)
                for old, new in [('VSUP VIN 0 3.3', f'VSUP VIN 0 {vin}'),
                                 ('VEN EN 0 3.3', f'VEN EN 0 {vin*en}'),
                                 ('IBIAS 0 IBIAS 1u', f'IBIAS 0 IBIAS {bias}u'),
                                 ('ILOAD VOUT 0 1m', 'ILOAD VOUT 0 0'),
                                 ('VLDENB LDENB 0 3.3', f'VLDENB LDENB 0 {disable*vin}'),
                                 ('VSTBY STBY 0 0', f'VSTBY STBY 0 {standby*vin}'),
                                 ('PGOOD VIN VIN VIN VIN ldo_top', 'PGOOD ' + ' '.join(
                                     'VIN' if code & (1 << i) else '0' for i in range(4)) + ' ldo_top')]:
                    deck = replace_once(deck, old, new)
                deck += (f'\n.temp {temp}\n.nodeset v(vout)={1.8*en} v(pgood)={vin*en} v(xdut.vref_ss)={1.2*en}\n'
                         '.control\nop\nprint v(vout) v(pgood) i(v.xdut.vsense)\nquit\n.endc\n.end\n')
                path = Path(work)/'case.spice'
                path.write_text(deck)
                log = subprocess.check_output(['ngspice', '-b', path], stderr=subprocess.STDOUT, text=True)
                vout, pgood, bank = [float(re.search(rf'(?m)^{p} = (\S+)', log)[1]) for p in
                                     (r'v\(vout\)', r'v\(pgood\)', r'i\(v.xdut.vsense\)')]
                if en:
                    assert 1.746 <= vout <= 1.854 and pgood > .8*vin, (corner, code, vout, pgood)
                else:
                    assert abs(vout) < .18 and pgood < .2*vin, (corner, vout, pgood)
                if standby or disable or not en:
                    assert abs(bank) < 100e-6, (corner, standby, disable, bank)
                else:
                    enabled.append(bank)
            step = enabled[-1]/16
            assert enabled[-1] > .100, (corner, enabled[-1])
            assert all(abs(b-a-step) < .25*step for a,b in zip([0]+enabled, enabled)), enabled
            print(f'{corner} {temp} C: bank mA by code: ' + ' '.join(f'{a*1000:.2f}' for a in enabled))


if __name__ == '__main__':
    main()
