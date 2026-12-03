#!/usr/bin/env python3
"""Build a hierarchical Magic device inventory from the current SPICE netlist.

This is intentionally NOT a wired layout and NOT a DRC/LVS signoff.  It creates:
  * one real GF180 Magic cell per unique MOS/resistor/cap value,
  * real finger-grid cells for m > 1,
  * one block cell per SPICE subcircuit, with child instances placed in rows,
    instance/net text labels, and block ports,
  * ldo_top instantiating the block cells.

The SPICE netlist is used as the source of device values and hierarchy only.
Magic's readspice command cannot do this (it only annotates ports on existing
layout cells).
"""
import re
import shutil
import sys
from pathlib import Path

ROOT = Path(__file__).resolve().parents[1]
sys.path.insert(0, str(ROOT / 'scripts'))
import magcanvas  # noqa: E402
from magcanvas import Canvas, cell_bbox  # noqa: E402
import build_devices as bd  # noqa: E402
import build_mim_tiles as bm  # noqa: E402

MANUAL = ROOT / 'manual-layout'
NETLIST = ROOT / '.amp/xs_bulk/ldo_tb.spice'
DEVICE_MODELS = {
    'nfet_03v3', 'pfet_03v3', 'ppolyf_u', 'ppolyf_u_1k',
    'pplus_u', 'nplus_u', 'cap_mim_2f0_m4m5_noshield',
}
BLOCK_ORDER = ['ldo_softstart', 'ldo_error_amp', 'ldo_power_stage',
               'ldo_bias', 'ldo_pgood', 'ldo_startup', 'ldo_load', 'ldo_top']


def safe(value):
    return re.sub(r'[^A-Za-z0-9_]', 'p', value)


def um(value):
    value = value.strip("'\"")
    if value.endswith('u'):
        return float(value[:-1])
    if value.endswith('n'):
        return float(value[:-1]) * 1e-3
    if value.endswith('p'):
        return float(value[:-1]) * 1e-6
    return float(value)


def param(params, key, default=None):
    for token in params:
        if token.startswith(key + '='):
            return token.split('=', 1)[1].strip("'\"")
    return default


def add_diff_res_ports(path, length_um):
    """Add P/N/B ports to a copied straight nplus/pplus resistor cell.

    The diffusion resistor gencells put the two terminal contacts at
    y = +/- (L/2 + 0.45) um and the body/guard-ring metal at
    y = +/- (L/2 + 1.26) um.  These coordinates are visible in the
    checked-in cells and are stable for this width.
    """
    half = length_um / 2.0
    yp = int(round((half + 0.45) * 200))
    yb = int(round((half + 1.26) * 200))
    text = Path(path).read_text()
    labels = f'''<< labels >>
flabel metal1 -40 {yp - 20} 40 {yp + 20} 0 FreeSans 700 0 0 0 P
port 0 nsew
flabel metal1 -40 {-yp - 20} 40 {-yp + 20} 0 FreeSans 700 0 0 0 N
port 1 nsew
flabel metal1 -40 {yb - 20} 40 {yb + 20} 0 FreeSans 700 0 0 0 B
port 2 nsew
<< properties >>'''
    if '<< labels >>' in text:
        return
    text = text.replace('<< properties >>', labels, 1)
    Path(path).write_text(text)


def parse_netlist(path):
    text = path.read_text()
    names = set(re.findall(r'^\.subckt\s+(\S+)', text, re.M))
    lines = []
    for raw in text.splitlines():
        stripped = raw.strip()
        if stripped.startswith('+') and lines:
            lines[-1] += ' ' + stripped[1:].strip()
        else:
            lines.append(raw)
    subckts = {}
    current = None
    for raw in lines:
        line = raw.strip()
        if not line or line.startswith('*'):
            continue
        if line.lower().startswith('.subckt'):
            fields = line.split()
            current = {'pins': fields[2:], 'items': []}
            subckts[fields[1]] = current
            continue
        if line.lower().startswith('.ends'):
            current = None
            continue
        if current is None or not line.startswith('X'):
            continue
        tokens = line.split()
        model = None
        model_index = None
        for i, token in enumerate(tokens[1:], 1):
            if token in DEVICE_MODELS or token in names:
                model = token
                model_index = i
                break
        if model is None:
            raise ValueError(f'no model in: {line[:120]}')
        current['items'].append({
            'inst': tokens[0],
            'nodes': tokens[1:model_index],
            'model': model,
            'params': tokens[model_index + 1:],
            'raw': line,
        })
    return subckts


def generate_cells(subckts):
    mos = {}
    caps = {}
    resistors = {}
    for block in subckts.values():
        for item in block['items']:
            model = item['model']
            if model in subckts:
                continue
            params = item['params']
            if model in ('nfet_03v3', 'pfet_03v3'):
                w = um(param(params, 'W'))
                l = um(param(params, 'L'))
                m = int(float(param(params, 'm', '1')))
                key = (model, w, l, m)
                if key not in mos:
                    tag = f'{model}_w{w:g}_l{l:g}_m{m}'
                    name = ('dev_' if m == 1 else 'arr_') + safe(tag)
                    mos[key] = name
                    bd.LAYOUT = MANUAL
                    if m == 1:
                        bd.transistor_cell(model, w, l, name,
                                           'manual_' + safe(name),
                                           'gf180mcu::' + model, ports=True)
                    else:
                        bd.array_fet(model, w, l, m, name, ports=True)
                    print('MOS  ', name)
                item['cell'] = mos[key]
            elif model == 'cap_mim_2f0_m4m5_noshield':
                w = um(param(params, 'c_width'))
                l = um(param(params, 'c_length'))
                m = int(float(param(params, 'm', '1')))
                key = (w, l, m)
                if key not in caps:
                    target = bm.cap_pf(w, l) * m
                    n, s = bm.solve_tile(target)
                    name = 'cap_' + safe(f'w{w:g}_l{l:g}_m{m}')
                    caps[key] = name
                    bm.LAYOUT = MANUAL
                    bd.LAYOUT = MANUAL
                    bm.cap_bank(name, s, n, min(n, 7))
                    print('CAP  ', name, f'{n} x {s:g} um')
                item['cell'] = caps[key]
            else:
                w = um(param(params, 'r_width'))
                l = um(param(params, 'r_length'))
                key = (model, w, l)
                if key not in resistors:
                    name = 'res_' + safe(f'{model}_w{w:g}_l{l:g}')
                    resistors[key] = name
                    path = MANUAL / f'{name}.mag'
                    # Poly resistors fold long bodies into series elements
                    # that netgen recombines: PRES via resistor_cell, and
                    # 1k HRES via hres_resistor_cell.  The two diffusion
                    # resistors keep their known-good straight layout cells.
                    if model == 'pplus_u' and abs(w - 0.5) < 1e-6 and abs(l - 863.541) < 1e-3:
                        shutil.copy(ROOT / 'layout/pplus_u_rbleed.mag', path)
                        add_diff_res_ports(path, l)
                    elif model == 'nplus_u' and abs(w - 0.5) < 1e-6 and abs(l - 179.5) < 1e-3:
                        shutil.copy(ROOT / 'layout/nplus_u_rzb.mag', path)
                        add_diff_res_ports(path, l)
                    elif model == 'ppolyf_u':
                        magcanvas.resistor_cell(w, l, path, ports=True)
                    elif model == 'ppolyf_u_1k':
                        magcanvas.hres_resistor_cell(w, l, path, ports=True)
                    else:
                        raise ValueError(
                            f'{name}: no generator for {model} w={w} l={l}')
                    print('RES  ', name)
                item['cell'] = resistors[key]



def make_snake_resistor(model, w, l, name):
    """Deprecated: PDK snake cells short the terminal contacts to the guard
    ring and do not extract as the intended resistor; kept for reference."""
    if model == 'ppolyf_u':
        gencell, rho = 'ppolyf_u', 350.0
    elif model == 'pplus_u':
        gencell, rho = 'pplus_u', 185.0
    elif model == 'nplus_u':
        gencell, rho = 'nplus_u', 60.0
    else:
        return None
    target = rho * l / w
    best = None
    for nx in range(max(2, int(l / 80.0) + 1), 33):
        lines = f'''set p [gf180mcu::{gencell}_defaults]
dict set p rho {rho:g}
dict set p val {target:g}
dict set p w {w:g}
dict set p nx {nx}
dict set p snake 1
set p [gf180mcu::res_recalc val $p]
puts "PARAMS $p"
set cell [magic::gencell_makecell gf180mcu::{gencell} {{*}}$p]
puts "CELL $cell"
'''
        try:
            gen = bd.gencell(f'snake_{safe(name)}_{nx}', lines,
                             f'{gencell}_*.mag')
        except Exception:
            continue
        raw = cell_bbox(str(gen))
        x0, y0, x1, y1 = (v / 200.0 for v in raw)
        bw, bh = x1 - x0, y1 - y0
        best = (max(bw, bh), gen, bw, bh, nx)
        if max(bw, bh) <= 100.0:
            shutil.copy(gen, MANUAL / f'{name}.mag')
            print(f'SNAKE {name} nx={nx} bbox={bw:.1f}x{bh:.1f} um')
            return name
    if best is not None:
        _, gen, bw, bh, nx = best
        shutil.copy(gen, MANUAL / f'{name}.mag')
        print(f'SNAKE {name} nx={nx} bbox={bw:.1f}x{bh:.1f} um (best)')
        return name
    return None

def build_blocks(subckts):
    for name in BLOCK_ORDER:
        if name not in subckts:
            continue
        block = subckts[name]
        c = Canvas(library_dir=str(MANUAL))
        x = y = 0.0
        row_height = 0.0
        for item in block['items']:
            cell = item.get('cell')
            if cell is None and item['model'] in subckts:
                cell = item['model']
            if cell is None:
                raise ValueError(f'{name}/{item["inst"]}: no cell')
            raw_bbox = cell_bbox(str(MANUAL / f'{cell}.mag'))
            x0, y0, x1, y1 = (v / 200.0 for v in raw_bbox)
            w, h = x1 - x0, y1 - y0
            if x > 0 and x + w > 1200:
                x = 0.0
                y += row_height + 18
                row_height = 0.0
            c.use(cell, item['inst'], x - x0, y - y0)
            nets = ' '.join(item['nodes'])
            text = f'{item["inst"]} {item["model"]} | {nets}'
            c.label('metal1', x, y + h + 2, x + max(w, 20), y + h + 4, text)
            x += w + 18
            row_height = max(row_height, h)
        top = y + row_height + 14
        for i, pin in enumerate(block['pins']):
            c.label('metal1', i * 24, top, i * 24 + 18, top + 2,
                    pin, port=pin)
        c.write(MANUAL / f'{name}.mag')
        print('BLOCK', name, len(block['items']), 'items')


def main():
    if not NETLIST.is_file():
        raise SystemExit(f'missing netlist: {NETLIST}')
    MANUAL.mkdir(parents=True, exist_ok=True)
    # Preserve hand-written documentation and the top-level placeholder
    # cells; regenerate only the generated inventory cells.
    preserve = {'slot17.mag', 'slot17_wrapper.mag'}
    for old in MANUAL.glob('*.mag'):
        if old.name not in preserve:
            old.unlink()
    subckts = parse_netlist(NETLIST)
    generate_cells(subckts)
    build_blocks(subckts)
    readme = MANUAL / 'README.md'
    if not readme.exists():
        readme.write_text(
            '# Manual-layout device inventory\n\n'
            'Generated from `.amp/xs_bulk/ldo_tb.spice` with the GF180MCU-D\n'
            'Magic rcfile. Each block is a real Magic cell with child device/cap/\n'
            'resistor instances and text net labels. There is **no wiring** and no\n'
            'DRC/LVS claim yet; this is the starting hierarchy for manual placement\n'
            'and routing.\n\n'
            'Large `m` devices are real finger-grid cells. MIM capacitors are\n'
            'generated as cap banks with `m` unit tiles. `ldo_top` instantiates the\n'
            'block cells.\n')
    print('wrote', MANUAL)


if __name__ == '__main__':
    main()
