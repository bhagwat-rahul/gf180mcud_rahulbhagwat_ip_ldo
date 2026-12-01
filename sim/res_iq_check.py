#!/usr/bin/env python3
"""Standby-Iq contribution of each resistor value cut."""
import json
import re
import sys
from pathlib import Path

ROOT = Path(__file__).resolve().parents[1]
sys.path.insert(0, str(ROOT / 'sim'))
import res_sweep as rs  # noqa: E402
import res_followup as rf  # noqa: E402
from run import netlist  # noqa: E402


def area_only(net):
    net = rs.swap_model(net, 'RZA', 'ppolyf_u', 5, 14.114)
    net = rs.swap_model(net, 'RBLD', 'ppolyf_u', 5, 28.571)
    net = rs.swap_model(net, 'RDIS', 'ppolyf_u', 10, 14.114)
    net = rs.swap_model(net, 'RSET', 'ppolyf_u', 10, 9.829)
    net = rs.swap_model(net, 'RPRE', 'ppolyf_u', 100, 34.114)
    return net


def combo_no_pgood(net):
    net = rf.combo(net)
    for inst, length in (('RTH', 65.022), ('RLOW', 586.046),
                         ('RHYS', 996.352)):
        line = [x for x in net.splitlines()
                if x.startswith('X' + inst + ' ')][0]
        new = re.sub(r'r_length=[0-9.]+u', f'r_length={length:g}u', line)
        net = net.replace(line, new, 1)
    return net


def main():
    out = (ROOT / '.amp/res_iq').resolve()
    base = netlist(out / 'base')
    variants = {
        'base': lambda n: n,
        'PGOOD_x0.5': lambda n: rs.scale_length(
            n, ['RTH', 'RLOW', 'RHYS'], 0.5),
        'PGOOD_x0.75': lambda n: rs.scale_length(
            n, ['RTH', 'RLOW', 'RHYS'], 0.75),
        'RSWGC_x0.5': lambda n: rs.scale_length(
            n, ['RSWGC', 'RSWGCC'], 0.5),
        'RMODE_x0.5': lambda n: rs.scale_length(n, ['RMODE_D'], 0.5),
        'RBLEDPD_x0.5': lambda n: rs.scale_length(
            n, ['RBLEDPD1', 'RBLEDPD2'], 0.5),
        'area_only': area_only,
        'combo': rf.combo,
        'combo_no_pgood': combo_no_pgood,
    }
    results = {}
    for name, edit in variants.items():
        d = rs.dc_case(edit(base), out, 'iq_' + name, True, 0)
        iq = d['isup_mA'] * 1e3 + d['ivref_uA'] + 1.0
        results[name] = dict(d, iq_uA=iq)
        print('%-20s Vout=%.5f VIN=%6.2fuA VREF=%5.2fuA total=%6.2fuA'
              % (name, d['vout_V'], d['isup_mA'] * 1e3,
                 d['ivref_uA'], iq), flush=True)
    (out / 'iq.json').write_text(json.dumps(results, indent=2) + '\n')


if __name__ == '__main__':
    main()
