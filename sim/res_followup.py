#!/usr/bin/env python3
"""Follow-up resistor geometries: wider 3k swaps and the free-area combo."""
import json
import sys
from concurrent.futures import ThreadPoolExecutor
from pathlib import Path

ROOT = Path(__file__).resolve().parents[1]
sys.path.insert(0, str(ROOT / 'sim'))
import res_sweep as rs  # noqa: E402
from run import netlist  # noqa: E402


def combo(net):
    net = rs.scale_length(net, ['RTH', 'RLOW', 'RHYS'], 0.5)
    net = rs.scale_length(net, ['RSWGC', 'RSWGCC'], 0.5)
    net = rs.scale_length(net, ['RMODE_D'], 0.5)
    net = rs.scale_length(net, ['RBLEDPD1', 'RBLEDPD2'], 0.5)
    net = rs.swap_model(net, 'RZA', 'ppolyf_u', 5, 14.114)
    net = rs.swap_model(net, 'RBLD', 'ppolyf_u', 5, 28.571)
    net = rs.swap_model(net, 'RDIS', 'ppolyf_u', 10, 14.114)
    net = rs.swap_model(net, 'RSET', 'ppolyf_u', 10, 9.829)
    net = rs.swap_model(net, 'RPRE', 'ppolyf_u', 100, 34.114)
    return net


VARIANTS = {
    'RPRE_Rx2': lambda n: rs.swap_model(n, 'RPRE', 'ppolyf_u', 100, 68.229),
    'RPRE_Rx4': lambda n: rs.swap_model(n, 'RPRE', 'ppolyf_u', 50, 68.229),
    'RA_RB_3k_W4': lambda n: rs.swap_model(
        rs.swap_model(n, 'RA', 'ppolyf_u_3k', 4, 103.908),
        'RB', 'ppolyf_u_3k', 4, 103.908),
    'RA_RB_3k_W1': lambda n: rs.swap_model(
        rs.swap_model(n, 'RA', 'ppolyf_u_3k', 1, 25.977),
        'RB', 'ppolyf_u_3k', 1, 25.977),
    'RZB_3k_W4': lambda n: rs.swap_model(n, 'RZB', 'ppolyf_u_3k', 4, 28.72),
    'RZB_3k_W1': lambda n: rs.swap_model(n, 'RZB', 'ppolyf_u_3k', 1, 7.18),
    'RBLEED_3k_W2': lambda n: rs.swap_model(
        n, 'RBLEED', 'ppolyf_u_3k', 2, 213.006),
    'free_area_combo': combo,
}


def main():
    out_root = (ROOT / '.amp/res_followup').resolve()
    base = netlist(out_root / 'base')
    (out_root / 'base.spice').write_text(base)
    with ThreadPoolExecutor(max_workers=6) as pool:
        results = list(pool.map(
            lambda kv: rs.run_variant(base, out_root, kv[0], kv[1]),
            VARIANTS.items()))
    (out_root / 'sweep.json').write_text(json.dumps(results, indent=2) + '\n')
    for r in results:
        if 'error' in r:
            print(f"{r['name']:22s} ERROR {r['error']}", flush=True)
            continue
        pmw = r['pm_worst'].get('pm_deg')
        pmn = r['pm_nom'].get('pm_deg')
        f = lambda x: 'None' if x is None else f'{x:6.2f}'
        print(f"{r['name']:22s} PMw={f(pmw)} PMn={f(pmn)} "
              f"up={r['load_up']['min_V']:.4f}-{r['load_up']['max_V']:.4f} "
              f"dn={r['load_down']['min_V']:.4f}-{r['load_down']['max_V']:.4f} "
              f"PSRR1M={r['psrr']['1m_dB']:5.1f} "
              f"Iq={r['dc']['standby']['isup_mA']*1e3:5.1f}uA "
              f"In0={r['dc']['normal0']['isup_mA']:6.2f}mA", flush=True)


if __name__ == '__main__':
    main()
