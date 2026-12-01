#!/usr/bin/env python3
"""R-matched 3k resistor swaps for the error-amp passives."""
import json
import sys
from concurrent.futures import ThreadPoolExecutor
from pathlib import Path

ROOT = Path(__file__).resolve().parents[1]
sys.path.insert(0, str(ROOT / 'sim'))
import res_sweep as rs  # noqa: E402
from run import netlist  # noqa: E402


VARIANTS = {
    'RA_RB_3k_W2_Rmatch': lambda n: rs.swap_model(
        rs.swap_model(n, 'RA', 'ppolyf_u_3k', 2, 53.35),
        'RB', 'ppolyf_u_3k', 2, 53.35),
    'RA_RB_3k_W4_Rmatch': lambda n: rs.swap_model(
        rs.swap_model(n, 'RA', 'ppolyf_u_3k', 4, 108.1),
        'RB', 'ppolyf_u_3k', 4, 108.1),
    'RZB_3k_W2_Rmatch': lambda n: rs.swap_model(
        n, 'RZB', 'ppolyf_u_3k', 2, 15.58),
    'RBLEED_3k_W1_Rmatch': lambda n: rs.swap_model(
        n, 'RBLEED', 'ppolyf_u_3k', 1, 114.05),
    'RBLEED_3k_W2_Rmatch': lambda n: rs.swap_model(
        n, 'RBLEED', 'ppolyf_u_3k', 2, 233.7),
}


def main():
    out_root = (ROOT / '.amp/res_3k').resolve()
    base = netlist(out_root / 'base')
    (out_root / 'base.spice').write_text(base)
    with ThreadPoolExecutor(max_workers=5) as pool:
        results = list(pool.map(
            lambda kv: rs.run_variant(base, out_root, kv[0], kv[1]),
            VARIANTS.items()))
    (out_root / 'sweep.json').write_text(json.dumps(results, indent=2) + '\n')
    for r in results:
        if 'error' in r:
            print(f"{r['name']:24s} ERROR {r['error']}", flush=True)
            continue
        pmw = r['pm_worst'].get('pm_deg')
        f = lambda x: 'None' if x is None else f'{x:6.2f}'
        print(f"{r['name']:24s} PMw={f(pmw)} PMn={f(r['pm_nom'].get('pm_deg'))} "
              f"up={r['load_up']['min_V']:.4f}-{r['load_up']['max_V']:.4f} "
              f"dn={r['load_down']['min_V']:.4f}-{r['load_down']['max_V']:.4f} "
              f"PSRR1M={r['psrr']['1m_dB']:5.1f} "
              f"Iq={r['dc']['standby']['isup_mA']*1e3:5.1f}uA", flush=True)


if __name__ == '__main__':
    main()
