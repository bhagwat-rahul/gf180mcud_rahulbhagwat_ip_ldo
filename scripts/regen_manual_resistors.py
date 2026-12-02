#!/usr/bin/env python3
"""Regenerate manual-layout resistor cells from the current xschem netlist.

Only resistor cells are touched; MOS and capacitor cells are left alone.
Standard poly uses magcanvas.resistor_cell (PRES, 350 ohm/sq).  The
high-res ppolyf_u_1k devices use magcanvas.hres_resistor_cell (HRES,
1000 ohm/sq).  Both fold long bodies into series segments that pass DRC
and are recombined by netgen.  The two diffusion resistors use the
known-good straight layout cells.

Usage:  python3 scripts/regen_manual_resistors.py [netlist]
"""
import shutil
import sys
from pathlib import Path

ROOT = Path(__file__).resolve().parents[1]
sys.path.insert(0, str(ROOT / 'scripts'))
import magcanvas  # noqa: E402
from build_manual_inventory import parse_netlist, param, um, safe  # noqa: E402

MANUAL = ROOT / 'manual-layout'
DEFAULT_NETLIST = ROOT / '.amp/xs_bulk/ldo_tb.spice'
DIFFUSION = {
    ('pplus_u', 0.5, 863.541): ROOT / 'layout/pplus_u_rbleed.mag',
    ('nplus_u', 0.5, 179.5): ROOT / 'layout/nplus_u_rzb.mag',
}


def main():
    netlist = Path(sys.argv[1]) if len(sys.argv) > 1 else DEFAULT_NETLIST
    if not netlist.is_file():
        raise SystemExit(f'netlist not found: {netlist}')
    if not netlist.read_text().strip():
        raise SystemExit(f'empty netlist: {netlist}')

    seen = {}
    for block in parse_netlist(netlist).values():
        for item in block['items']:
            model = item['model']
            if model not in ('ppolyf_u', 'ppolyf_u_1k', 'pplus_u', 'nplus_u'):
                continue
            w = um(param(item['params'], 'r_width'))
            l = um(param(item['params'], 'r_length'))
            seen[(model, w, l)] = item['inst']

    if not seen:
        raise SystemExit(f'no resistors found in {netlist}')

    expected = set()
    name_map = {}
    for (model, w, l), inst in sorted(seen.items()):
        name = 'res_' + safe(f'{model}_w{w:g}_l{l:g}')
        if name in name_map and name_map[name] != (model, w, l):
            raise SystemExit(
                f'cell-name collision: {name} for {name_map[name]} and '
                f'{(model, w, l)}')
        name_map[name] = (model, w, l)
        expected.add(name)
        path = MANUAL / f'{name}.mag'
        if model == 'ppolyf_u':
            nseg, seg, _, _, _ = magcanvas.resistor_geometry(w, l)
            magcanvas.resistor_cell(w, l, path)
            print(f'{name}: {nseg} x {seg:.3f} um PRES ({inst})')
        elif model == 'ppolyf_u_1k':
            nseg, seg, _, _, _ = magcanvas.hres_resistor_geometry(w, l)
            magcanvas.hres_resistor_cell(w, l, path)
            print(f'{name}: {nseg} x {seg:.3f} um HRES ({inst})')
        elif (model, w, l) in DIFFUSION:
            shutil.copy(DIFFUSION[(model, w, l)], path)
            print(f'{name}: copied {DIFFUSION[(model, w, l)].name} ({inst})')
        else:
            raise SystemExit(f'no generator for {model} w={w} l={l} ({inst})')

    for path in sorted(MANUAL.glob('res_*.mag')):
        if path.stem not in expected:
            print(f'STALE (not in netlist): {path.name}')


if __name__ == '__main__':
    main()
