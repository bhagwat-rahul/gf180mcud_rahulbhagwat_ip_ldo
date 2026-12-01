#!/usr/bin/env python3
"""Sweep resistor sizes/values and measure the proposal-critical specs.

The study edits only the generated SPICE deck.  Two knobs are used:
  * r_length: shorter length lowers R and area (fixed width);
  * r_width:  narrower width raises R, lowers area, and lowers current.

Each variant gets its own output directory so load-step/PSRR files cannot
collide when variants run in parallel.
"""
import json
import re
import sys
from concurrent.futures import ThreadPoolExecutor
from pathlib import Path

ROOT = Path(__file__).resolve().parents[1]
sys.path.insert(0, str(ROOT / 'sim'))
import cap_sweep as cs  # noqa: E402
from run import netlist, replace_once, corner_net  # noqa: E402
from check_loopgain import simulate, read  # noqa: E402


def _line(net, inst):
    pattern = re.compile(rf'^X{re.escape(inst)}\s+.*$', re.M)
    found = pattern.findall(net)
    if len(found) != 1:
        raise ValueError(f'expected one X{inst}, found {len(found)}')
    return found[0]


def _replace_param(net, inst, param, value):
    line = _line(net, inst)
    pattern = re.compile(rf'(\b{param}=)([0-9.]+)([a-zA-Z]*)')
    m = pattern.search(line)
    if not m:
        raise ValueError(f'{inst}: {param} not found')
    new = line[:m.start(2)] + f'{value:g}' + m.group(3) + line[m.end(3):]
    return net.replace(line, new, 1)


def scale_length(net, insts, factor):
    for inst in insts:
        line = _line(net, inst)
        m = re.search(r'\br_length=([0-9.]+)([a-zA-Z]*)', line)
        if not m:
            raise ValueError(f'{inst}: r_length not found')
        new = (line[:m.start(1)] + f'{float(m.group(1)) * factor:g}'
               + m.group(2) + line[m.end(2):])
        net = net.replace(line, new, 1)
    return net


def swap_model(net, inst, model, width_um, length_um):
    """Change resistor model and set W/L to keep the same nominal R."""
    line = _line(net, inst)
    tokens = line.split()
    # X<name> n1 n2 n3 <model> ...
    if len(tokens) < 5:
        raise ValueError(f'{inst}: short line')
    tokens[4] = model
    line2 = ' '.join(tokens)
    line2 = re.sub(r'\br_width=[0-9.]+[a-zA-Z]*',
                   f'r_width={width_um:g}u', line2)
    line2 = re.sub(r'\br_length=[0-9.]+[a-zA-Z]*',
                   f'r_length={length_um:g}u', line2)
    return net.replace(line, line2, 1)


def set_width(net, inst, width_um):
    return _replace_param(net, inst, 'r_width', width_um)


def dc_case(base, out, tag, standby, load):
    net = corner_net(base, 'typical')
    net = replace_once(net, 'VSUP VIN 0 3.3', 'VSUP VIN 0 3.3')
    net = replace_once(net, 'VEN EN 0 3.3', 'VEN EN 0 3.3')
    net = replace_once(net, 'VSTBY STBY 0 0',
                       f'VSTBY STBY 0 {3.3 if standby else 0}')
    net = replace_once(net, 'ILOAD VOUT 0 1m', f'ILOAD VOUT 0 {load:g}')
    net += '\n.temp 27\n'
    simulate(out, tag, net,
             f'op\nwrdata {out / (tag + ".dat")} '
             'v(vout) i(vsup) i(vref) v(pgood)')
    d = read(out, tag)[0]
    return {'vout_V': float(d[1]), 'isup_mA': float(-d[2] * 1e3),
            'ivref_uA': float(-d[3] * 1e6), 'pgood_V': float(d[4])}


def run_variant(base, out_root, name, edit):
    out = out_root / name
    out.mkdir(parents=True, exist_ok=True)
    try:
        vnet = edit(base)
        (out / 'variant.spice').write_text(vnet)
        r = cs.metrics(vnet, out, name)
        r['dc'] = {
            'standby': dc_case(vnet, out, 'dc_standby', True, 0),
            'normal0': dc_case(vnet, out, 'dc_normal0', False, 0),
            'full': dc_case(vnet, out, 'dc_full', False, 0.1),
        }
        return {'name': name, **r}
    except Exception as exc:
        return {'name': name, 'error': str(exc)}


def main():
    out_root = (ROOT / '.amp/res_sweep2').resolve()
    base = netlist(out_root / 'base')
    (out_root / 'base.spice').write_text(base)

    def scale(insts, factor):
        return lambda net: scale_length(net, insts, factor)

    variants = {
        'RTOP_RBOT_x0.5': scale(['RTOP', 'RBOT'], 0.5),
        'RTOP_RBOT_x0.25': scale(['RTOP', 'RBOT'], 0.25),
        'RTH_RLOW_RHYS_x0.5': scale(['RTH', 'RLOW', 'RHYS'], 0.5),
        'RA_RB_x0.5': scale(['RA', 'RB'], 0.5),
        'RSWGC_RSWGCC_x0.5': scale(['RSWGC', 'RSWGCC'], 0.5),
        'RSS_x0.5': scale(['RSS'], 0.5),
        'RSS_x0.25': scale(['RSS'], 0.25),
        'RPRE_D_x0.5': scale(['RPRE_D'], 0.5),
        'RMODE_D_x0.5': scale(['RMODE_D'], 0.5),
        'RZERO_x0.5': scale(['RZERO'], 0.5),
        'RZERO_x2': scale(['RZERO'], 2),
        'RZB_x0.5': scale(['RZB'], 0.5),
        'RZB_x2': scale(['RZB'], 2),
        'RPRE_Wx2': lambda net: set_width(net, 'RPRE', 100),
        'RPRE_Wx4': lambda net: set_width(net, 'RPRE', 50),
        'RBLD_x0.5': scale(['RBLD'], 0.5),
        'RBLEDPD1_x0.5': scale(['RBLEDPD1'], 0.5),
        'RBLEDPD2_x0.5': scale(['RBLEDPD2'], 0.5),
        'RBLEED_x0.5': scale(['RBLEED'], 0.5),
        'RDIS_x0.5': scale(['RDIS'], 0.5),
        'RZA_x0.5': scale(['RZA'], 0.5),
        'RA_RB_3k_W2': lambda net: swap_model(
            swap_model(net, 'RA', 'ppolyf_u_3k', 2, 51.954),
            'RB', 'ppolyf_u_3k', 2, 51.954),
        'RZB_3k_W2': lambda net: swap_model(
            net, 'RZB', 'ppolyf_u_3k', 2, 14.36),
        'RBLEED_3k_W1': lambda net: swap_model(
            net, 'RBLEED', 'ppolyf_u_3k', 1, 106.503),
        'RZA_W5_sameR': lambda net: swap_model(
            net, 'RZA', 'ppolyf_u', 5, 14.114),
        'RBLD_W5_sameR': lambda net: swap_model(
            net, 'RBLD', 'ppolyf_u', 5, 28.571),
        'RDIS_W10_sameR': lambda net: swap_model(
            net, 'RDIS', 'ppolyf_u', 10, 14.114),
        'RSET_W10_sameR': lambda net: swap_model(
            net, 'RSET', 'ppolyf_u', 10, 9.829),
        'RPRE_area_half': lambda net: swap_model(
            net, 'RPRE', 'ppolyf_u', 100, 34.114),
        'RPRE_area_quarter': lambda net: swap_model(
            net, 'RPRE', 'ppolyf_u', 50, 17.057),
    }
    with ThreadPoolExecutor(max_workers=6) as pool:
        results = list(pool.map(
            lambda kv: run_variant(base, out_root, kv[0], kv[1]),
            variants.items()))
    (out_root / 'sweep.json').write_text(json.dumps(results, indent=2) + '\n')
    for r in results:
        if 'error' in r:
            print(f"{r['name']:24s} ERROR {r['error']}", flush=True)
            continue
        print(f"{r['name']:24s} "
              f"PMw={r['pm_worst']['pm_deg']:6.2f} "
              f"PMn={r['pm_nom']['pm_deg']:6.2f} "
              f"up={r['load_up']['min_V']:.4f}-{r['load_up']['max_V']:.4f} "
              f"dn={r['load_down']['min_V']:.4f}-{r['load_down']['max_V']:.4f} "
              f"PSRR1M={r['psrr']['1m_dB']:5.1f} "
              f"Iq={r['dc']['standby']['isup_mA'] * 1e3:5.1f}uA "
              f"In0={r['dc']['normal0']['isup_mA']:6.2f}mA", flush=True)


if __name__ == '__main__':
    main()
