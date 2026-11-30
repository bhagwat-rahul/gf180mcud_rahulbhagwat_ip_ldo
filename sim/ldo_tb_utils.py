"""Shared testbench construction for the LDO characterization scripts."""
from pathlib import Path

from run import netlist, replace_once, corner_net, SCHEMATICS
from check_loopgain import simulate


def base(out):
    """Netlist the editable hierarchy once; returns the common SPICE deck."""
    return netlist(Path(out), SCHEMATICS)


def make_net(base_text, corner='typical', temp=27, vin=3.3,
             load=1e-3, cap=100e-12, standby=False, ac=False,
             supply=None, en=3.3):
    """Apply corner, supply, mode and load to the common testbench."""
    net = corner_net(base_text, corner)
    if supply is None:
        source = f'{vin:g}'
        if ac:
            source += ' ac 1'
        net = replace_once(net, 'VSUP VIN 0 3.3', f'VSUP VIN 0 {source}')
    else:
        net = replace_once(net, 'VSUP VIN 0 3.3', f'VSUP VIN 0 {supply}')
    net = replace_once(net, 'VEN EN 0 3.3', f'VEN EN 0 {en:g}')
    net = replace_once(net, 'VSTBY STBY 0 0',
                       f'VSTBY STBY 0 {3.3 if standby else 0:g}')
    net = replace_once(net, 'ILOAD VOUT 0 1m', f'ILOAD VOUT 0 {load:g}')
    net = replace_once(net, 'CLOAD VOUT 0 100p', f'CLOAD VOUT 0 {cap:g}')
    return net + f'\n.temp {temp:g}\n.nodeset v(vout)=1.8\n'


def pwl_line(direction, t0=50e-6, edge=100e-9, t1=90e-6, t2=130e-6):
    """VIN line step: 3.3 -> 3.0/3.6 -> 3.3, with a finite edge."""
    low, high = 3.0, 3.6
    target = low if direction == 'down' else high
    points = [(0, 3.3), (t0, 3.3), (t0 + edge, target),
              (t1, target), (t1 + edge, 3.3), (t2, 3.3)]
    return 'PWL(' + ' '.join(f'{t:.9g} {v:.9g}' for t, v in points) + ')'


def rms_noise(freq, density, f_hi):
    """Integrate a V/sqrt(Hz) density from its start to f_hi."""
    import numpy as np
    f = np.asarray(freq)
    v = np.asarray(density)
    mask = f <= f_hi
    trap = getattr(np, 'trapezoid', None) or getattr(np, 'trapz')
    return float(np.sqrt(trap(v[mask] ** 2, f[mask])))
