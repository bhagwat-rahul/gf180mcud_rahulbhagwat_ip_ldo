#!/usr/bin/env python3
"""Generate the GF180MCU-D LDO layout pcells and block inventory.

This is the single layout starting-point generator.  It reads the current
xschem/SPICE netlist and creates:

  * single MOSFETs and folded finger arrays with D/G/S/B ports,
  * standard PRES, 1 kohm HRES and the diffusion resistors,
  * MIM cap banks with <CELL>_TOP/_BOT ports,
  * one labelled, unwired Magic cell per schematic block,
  * ldo_top with the block instances and top-level passives.

It does not route, floorplan, or sign off the layout.  It preserves
slot17.mag and slot17_wrapper.mag; the other Magic cells in the target
directory are regenerated.  Temporary MIM unit tiles are removed after the
cap banks are flattened, so the layout directory contains only the block
cells, the top cell and the 55 leaf cells.

Usage (on the host, with the IIC-OSIC container running):
    python3 scripts/gen_layout.py
    python3 scripts/gen_layout.py --out .amp/layout-test
"""
import argparse
from fractions import Fraction
import math
import os
import re
import shutil
import subprocess
import sys
import time
from pathlib import Path

ROOT = Path(__file__).resolve().parents[1]
LAYOUT = ROOT / 'layout'
NETLIST = ROOT / '.amp/xs_bulk/ldo_tb.spice'
RC = '/foss/pdks/gf180mcuD/libs.tech/magic/gf180mcuD.magicrc'
CONTAINER = 'iic-osic-tools_xserver_uid_501'
DEVICE_MODELS = {
    'nfet_03v3', 'pfet_03v3', 'ppolyf_u', 'ppolyf_u_1k',
    'pplus_u', 'nplus_u', 'cap_mim_2f0_m4m5_noshield',
}
BLOCK_ORDER = ['ldo_softstart', 'ldo_error_amp', 'ldo_power_stage',
               'ldo_bias', 'ldo_pgood', 'ldo_startup', 'ldo_load', 'ldo_top']

# ---------------------------------------------------------------------------
# Magic .mag writer and resistor pcells
# ---------------------------------------------------------------------------
UNITS_PER_UM = 200
TECH = 'gf180mcuD'
ROT = {
    0:   (1, 0, 0, 1),
    90:  (0, -1, 1, 0),
    180: (-1, 0, 0, -1),
    270: (0, 1, -1, 0),
}


def u(v):
    return int(round(v * UNITS_PER_UM))


def mag_scale_factor(path):
    """Factor converting this file's raw coordinates to 5 nm units.

    Magic writes a cell at the coarsest file scale that represents its
    geometry.  magscale 1 10 is 5 nm/unit, 1 5 is 10 nm/unit, 1 1 or no
    header is 50 nm/unit.  Emit a Fraction so the conversion is exact.
    """
    text = Path(path).read_text()
    m = re.search(r'(?m)^magscale\s+(\d+)\s+(\d+)\s*$', text)
    n, d = (int(m.group(1)), int(m.group(2))) if m else (1, 1)
    return Fraction(10 * n, d)


def scale_coord(value, factor):
    result = int(value) * factor
    if result.denominator != 1:
        raise ValueError(f'coordinate {value} cannot be represented on a 5 nm grid')
    return int(result)


def normalize_mag_scale(path):
    """Rewrite a .mag file on the 5 nm grid (magscale 1 10), preserving text.

    Magic can normalize a cell to 10 nm or 50 nm file units.  Direct text
    helpers (ppolyf pads, MIM tile fix) use 5 nm constants, so normalize the
    file before touching it.  All coordinates are scaled; properties and
    layer names are kept.
    """
    text = Path(path).read_text()
    factor = mag_scale_factor(path)
    if factor == 1 and re.search(r'(?m)^magscale 1 10$', text):
        return
    out = []
    for line in text.splitlines():
        if line.startswith('magscale '):
            continue
        m = re.match(r'^rect (-?\d+) (-?\d+) (-?\d+) (-?\d+)$', line)
        if m:
            vals = [scale_coord(v, factor) for v in m.groups()]
            line = 'rect ' + ' '.join(map(str, vals))
        else:
            m = re.match(r'^box (-?\d+) (-?\d+) (-?\d+) (-?\d+)$', line)
            if m:
                vals = [scale_coord(v, factor) for v in m.groups()]
                line = 'box ' + ' '.join(map(str, vals))
            else:
                m = re.match(r'^transform (\S+) (\S+) (-?\d+) (\S+) (\S+) (-?\d+)$', line)
                if m:
                    a, b, c, d, e, f = m.groups()
                    line = f'transform {a} {b} {scale_coord(c, factor)} {d} {e} {scale_coord(f, factor)}'
                else:
                    m = re.match(r'^((?:f?r?)label\s+\S+\s+)(-?\d+)\s+(-?\d+)\s+(-?\d+)\s+(-?\d+)(.*)$',
                                 line)
                    if m:
                        vals = [scale_coord(v, factor) for v in m.groups()[1:5]]
                        line = m.group(1) + ' '.join(map(str, vals)) + m.group(6)
                    else:
                        m = re.match(r'^(string FIXED_BBOX\s+)(-?\d+)\s+(-?\d+)\s+(-?\d+)\s+(-?\d+)$',
                                     line)
                        if m:
                            vals = [scale_coord(v, factor) for v in m.groups()[1:5]]
                            line = m.group(1) + ' '.join(map(str, vals))
        out.append(line)
    text = '\n'.join(out) + '\n'
    if not re.search(r'(?m)^magscale 1 10$', text):
        text = re.sub(r'(?m)^(tech .+)$', r'\1\nmagscale 1 10', text, count=1)
    Path(path).write_text(text)


def parse_mag(path):
    """Return (layers, uses, labels) for a .mag file, in 5 nm units."""
    layers, uses, labels = {}, [], []
    factor = mag_scale_factor(path)
    def sc(value):
        return scale_coord(value, factor)
    layer = None
    pending_use = None
    for line in open(path):
        line = line.rstrip('\n')
        m = re.match(r'<< (.+) >>', line)
        if m:
            layer = m.group(1)
            layers.setdefault(layer, [])
            continue
        m = re.match(r'rect (-?\d+) (-?\d+) (-?\d+) (-?\d+)$', line)
        if m and layer:
            layers[layer].append(tuple(sc(x) for x in m.groups()))
            continue
        m = re.match(r'use (\S+) (\S+)$', line)
        if m:
            pending_use = [m.group(1), None, None]
            uses.append(pending_use)
            continue
        m = re.match(r'transform (.*)$', line)
        if m and pending_use is not None:
            vals = [int(v) for v in m.group(1).split()]
            vals[2] = sc(vals[2])
            vals[5] = sc(vals[5])
            pending_use[1] = tuple(vals)
            continue
        m = re.match(r'box (-?\d+) (-?\d+) (-?\d+) (-?\d+)$', line)
        if m and pending_use is not None:
            pending_use[2] = tuple(sc(x) for x in m.groups())
            continue
        m = re.match(r'(?:f?r?)label (\S+) (-?\d+) (-?\d+) (-?\d+) (-?\d+) \d+ \S+ \d+'
                     r' -?\d+ -?\d+ -?\d+ (.+)$', line)
        if m:
            labels.append((m.group(1), sc(m.group(2)), sc(m.group(3)),
                           sc(m.group(4)), sc(m.group(5)), m.group(6)))
    return layers, uses, labels


def cell_bbox(path, cache=None):
    cache = cache if cache is not None else {}
    if path in cache:
        return cache[path]
    layers, uses, _ = parse_mag(path)
    xs, ys = [], []
    for rects in layers.values():
        for x0, y0, x1, y1 in rects:
            xs += [x0, x1]
            ys += [y0, y1]
    for _, (a, b, c, d, e, f), (bx0, by0, bx1, by1) in uses:
        for x, y in ((bx0, by0), (bx0, by1), (bx1, by0), (bx1, by1)):
            xs.append(a * x + b * y + c)
            ys.append(d * x + e * y + f)
    result = (min(xs), min(ys), max(xs), max(ys)) if xs else (0, 0, 0, 0)
    cache[path] = result
    return result


class Canvas:
    def __init__(self, library_dir=None):
        self.rects = {}
        self.uses = []
        self.labels = []
        self.library_dir = Path(library_dir) if library_dir else LAYOUT

    def rect(self, layer, x0, y0, x1, y1):
        self.rects.setdefault(layer, []).append((u(x0), u(y0), u(x1), u(y1)))

    def remove_rect(self, layer, x0, y0, x1, y1):
        target = (u(x0), u(y0), u(x1), u(y1))
        self.rects[layer] = [r for r in self.rects.get(layer, []) if r != target]

    def use(self, cell, name, x, y, rot=0, mirror=False):
        a, b, d, e = ROT[rot]
        if mirror:
            a = -a
            d = -d
        bb = cell_bbox(self.library_dir / f'{cell}.mag')
        self.uses.append((cell, name, (a, b, u(x), d, e, u(y)), bb))
        return self

    def flatten(self, cell, x=0.0, y=0.0, rot=0):
        layers, uses, _ = parse_mag(self.library_dir / f'{cell}.mag')
        a, b, d, e = ROT[rot]
        c, f = u(x), u(y)
        for layer, rects in layers.items():
            for x0, y0, x1, y1 in rects:
                pts = [(a * px + b * py + c, d * px + e * py + f)
                       for px, py in ((x0, y0), (x1, y1), (x0, y1), (x1, y0))]
                xs = [pt[0] for pt in pts]
                ys = [pt[1] for pt in pts]
                self.rects.setdefault(layer, []).append(
                    (min(xs), min(ys), max(xs), max(ys)))
        return self

    def label(self, layer, x0, y0, x1, y1, text, port=None, size=700):
        self.labels.append((layer, u(x0), u(y0), u(x1), u(y1), text, port))

    def bounds(self):
        xs, ys = [], []
        for rects in self.rects.values():
            for x0, y0, x1, y1 in rects:
                xs += [x0, x1]
                ys += [y0, y1]
        for _, _, (a, b, c, d, e, f), (bx0, by0, bx1, by1) in self.uses:
            for x, y in ((bx0, by0), (bx0, by1), (bx1, by0), (bx1, by1)):
                xs.append(a * x + b * y + c)
                ys.append(d * x + e * y + f)
        return (min(xs), min(ys), max(xs), max(ys)) if xs else (0, 0, 0, 0)

    def write(self, path):
        lines = [f'magic\ntech {TECH}\nmagscale 1 10\ntimestamp {int(time.time())}']
        for layer, rects in self.rects.items():
            if layer in ('properties', 'end') or not rects:
                continue
            lines.append(f'<< {layer} >>')
            lines.extend(f'rect {x0} {y0} {x1} {y1}' for x0, y0, x1, y1 in rects)
        for cell, name, (a, b, c, d, e, f), (bx0, by0, bx1, by1) in self.uses:
            lines.append(f'use {cell} {name}')
            lines.append('timestamp 0')
            lines.append(f'transform {a} {b} {c} {d} {e} {f}')
            lines.append(f'box {bx0} {by0} {bx1} {by1}')
        if self.labels:
            lines.append('<< labels >>')
            port = 0
            for layer, x0, y0, x1, y1, text, port_name in self.labels:
                lines.append(f'flabel {layer} {x0} {y0} {x1} {y1} 0 FreeSans 700 0 0 0 {text}')
                if port_name is not None:
                    lines.append(f'port {port} nsew')
                    port += 1
        lines += ['<< properties >>', '<< end >>']
        with open(path, 'w') as stream:
            stream.write('\n'.join(lines) + '\n')
        return path


def resistor_geometry(width_um, length_um, max_seg_um=100.0):
    if width_um < 0.8:
        raise ValueError('PPOLYRES minimum width is 0.8 um (PRES.1)')
    if length_um <= 0.0:
        raise ValueError('PPOLYRES length must be positive')
    nseg = max(1, int(math.ceil(length_um / max_seg_um)))
    seg = length_um / nseg
    return nseg, seg, width_um / 2.0, seg / 2.0, width_um + 0.6


def resistor_terminals(width_um, length_um, max_seg_um=100.0):
    nseg, seg, hw, hl, pitch = resistor_geometry(width_um, length_um, max_seg_um)
    last_side = -1 if (nseg - 2) % 2 == 0 else 1
    free_side = -last_side
    return ((hl + 0.4, 0.0), (free_side * (hl + 0.4), (nseg - 1) * pitch))


def add_ppolyf_ports(path):
    """Add real P/N pads and ports to a PDK ppolyf_u gencell.

    The gencell's terminal metal is a one-unit line at the cell edge, and the
    P label on it does not survive extraction.  A 0.30 um metal1 pad over each
    poly contact, extending outward, gives both terminals a solid port without
    touching the resistor body.
    """
    normalize_mag_scale(path)
    layers, _, _ = parse_mag(path)
    contacts = layers.get('polycontact', [])
    if len(contacts) < 2:
        raise ValueError(f'{path}: cannot find ppolyf_u contacts')
    order = sorted(contacts, key=lambda r: (r[1] + r[3]) / 2)
    bottom, top = order[0], order[-1]
    pads, labels = [], []
    for tag, r, outward in (('P', top, 1), ('N', bottom, -1)):
        cx = (r[0] + r[2]) // 2
        if outward > 0:
            y0, y1 = r[3] - 10, r[3] + 50
        else:
            y0, y1 = r[1] - 50, r[1] + 10
        pads.append((cx - 30, y0, cx + 30, y1))
        ly = (y0 + y1) // 2
        labels.append(f'flabel metal1 {cx-10} {ly-5} {cx+10} {ly+5} '
                      f'0 FreeSans 700 0 0 0 {tag}')
    lines = path.read_text().splitlines()
    out, in_metal, inserted = [], False, False
    for line in lines:
        if line.startswith('<< metal1 >>'):
            in_metal = True
            out.append(line)
            continue
        if in_metal and line.startswith('<<'):
            if not inserted:
                out.extend(f'rect {x0} {y0} {x1} {y1}' for x0, y0, x1, y1 in pads)
                inserted = True
            in_metal = False
            out.append(line)
            continue
        out.append(line)
    text = '\n'.join(out) + '\n'
    text = re.sub(r'(?ms)^<< labels >>\n.*?(?=^<< )', '', text)
    block = ('<< labels >>\n' + labels[0] + '\nport 0 nsew\n' +
             labels[1] + '\nport 1 nsew\n')
    path.write_text(text.replace('<< properties >>', block + '<< properties >>', 1))


def resistor_cell(width_um, length_um, path, max_seg_um=100.0, ports=False):
    nseg, seg, hw, hl, pitch = resistor_geometry(width_um, length_um, max_seg_um)
    c = Canvas()
    top = (nseg - 1) * pitch
    c.rect('pwell', -hl - 1.21, -hw - 0.7, hl + 1.21, top + hw + 0.7)
    for i in range(nseg):
        y = i * pitch
        c.rect('ppolyres', -hl, y - hw, hl, y + hw)
        for sign in (1, -1):
            c.rect('polysilicon', min(sign * hl, sign * (hl + 0.80)), y - hw,
                   max(sign * hl, sign * (hl + 0.80)), y + hw)
            c.rect('polycontact', min(sign * (hl + 0.30), sign * (hl + 0.53)), y - 0.115,
                   max(sign * (hl + 0.30), sign * (hl + 0.53)), y + 0.115)
            c.rect('metal1', min(sign * (hl - 0.05), sign * (hl + 0.95)), y - hw - 0.15,
                   max(sign * (hl - 0.05), sign * (hl + 0.95)), y + hw + 0.15)
    for i in range(nseg - 1):
        side = -1 if i % 2 == 0 else 1
        c.rect('metal1', min(side * (hl + 0.60), side * (hl + 0.85)),
               i * pitch - hw - 0.15,
               max(side * (hl + 0.60), side * (hl + 0.85)),
               (i + 1) * pitch + hw + 0.15)
    if ports:
        (xp, yp), (xn, yn) = resistor_terminals(width_um, length_um, max_seg_um)
        c.label('metal1', xp - 0.4, yp - 0.2, xp + 0.4, yp + 0.2, 'P', port='P')
        c.label('metal1', xn - 0.4, yn - 0.2, xn + 0.4, yn + 0.2, 'N', port='N')
    c.write(path)
    return path


def hres_resistor_geometry(width_um, length_um, max_seg_um=100.0):
    if width_um < 1.0:
        raise ValueError('HRES minimum width is 1.0 um (HRES.3)')
    if length_um <= 0.0:
        raise ValueError('HRES length must be positive')
    nseg = max(1, int(math.ceil(length_um / max_seg_um)))
    seg = length_um / nseg
    return nseg, seg, width_um / 2.0, seg / 2.0, width_um + 1.2


def hres_resistor_terminals(width_um, length_um, max_seg_um=100.0):
    nseg, seg, hw, hl, pitch = hres_resistor_geometry(width_um, length_um, max_seg_um)
    last_side = -1 if (nseg - 2) % 2 == 0 else 1
    free_side = -last_side
    return ((hl + 0.5, 0.0), (free_side * (hl + 0.5), (nseg - 1) * pitch))


def hres_resistor_cell(width_um, length_um, path, max_seg_um=100.0, ports=False):
    nseg, seg, hw, hl, pitch = hres_resistor_geometry(width_um, length_um, max_seg_um)
    top = (nseg - 1) * pitch
    c = Canvas()
    c.rect('pwell', -hl - 1.68, -hw - 1.68, hl + 1.68, top + hw + 1.68)
    for sign in (1, -1):
        c.rect('psubdiff', min(sign * (hl + 1.31), sign * (hl + 1.67)),
               -hw - 1.56, max(sign * (hl + 1.31), sign * (hl + 1.67)),
               top + hw + 1.56)
        c.rect('metal1', min(sign * (hl + 1.29), sign * (hl + 1.62)),
               -hw - 1.56, max(sign * (hl + 1.29), sign * (hl + 1.62)),
               top + hw + 1.56)
    c.rect('psubdiff', -hl - 1.67, -hw - 1.56, hl + 1.67, -hw - 1.2)
    c.rect('psubdiff', -hl - 1.67, top + hw + 1.2, hl + 1.67, top + hw + 1.56)
    c.rect('psubdiffcont', -hl - 1.56, -hw - 1.495, hl + 1.56, -hw - 1.265)
    c.rect('psubdiffcont', -hl - 1.56, top + hw + 1.265, hl + 1.56, top + hw + 1.495)
    c.rect('metal1', -hl - 1.62, -hw - 1.56, hl + 1.62, -hw - 1.18)
    c.rect('metal1', -hl - 1.62, top + hw + 1.18, hl + 1.62, top + hw + 1.56)
    for i in range(nseg):
        y = i * pitch
        c.rect('nhighres', -hl, y - hw, hl, y + hw)
        for sign in (1, -1):
            head = (min(sign * hl, sign * (hl + 0.315)), y - hw,
                    max(sign * hl, sign * (hl + 0.315)), y + hw)
            cap = (min(sign * (hl + 0.545), sign * (hl + 0.61)), y - hw,
                   max(sign * (hl + 0.545), sign * (hl + 0.61)), y + hw)
            c.rect('polysilicon', *head)
            c.rect('polysilicon', *cap)
            for sy in (1, -1):
                y0, y1 = sorted((y + sy * (hw - 0.065), y + sy * hw))
                c.rect('polysilicon', min(sign * (hl + 0.315), sign * (hl + 0.545)),
                       y0, max(sign * (hl + 0.315), sign * (hl + 0.545)), y1)
            c.rect('polycontact', min(sign * (hl + 0.315), sign * (hl + 0.545)),
                   y - hw + 0.065, max(sign * (hl + 0.315), sign * (hl + 0.545)),
                   y + hw - 0.065)
            for sy in (1, -1):
                y0, y1 = sorted((y + sy * (hw - 0.065), y + sy * (hw - 0.01)))
                c.rect('metal1', min(sign * (hl + 0.315), sign * (hl + 0.545)),
                       y0, max(sign * (hl + 0.315), sign * (hl + 0.545)), y1)
            c.rect('metal1', min(sign * (hl + 0.20), sign * (hl + 0.80)),
                   y - 0.55, max(sign * (hl + 0.20), sign * (hl + 0.80)), y + 0.55)
    for i in range(nseg - 1):
        side = -1 if i % 2 == 0 else 1
        c.rect('metal1', min(side * (hl + 0.20), side * (hl + 0.80)),
               i * pitch - 0.55, max(side * (hl + 0.20), side * (hl + 0.80)),
               (i + 1) * pitch + 0.55)
    if ports:
        (xp, yp), (xn, yn) = hres_resistor_terminals(width_um, length_um, max_seg_um)
        c.label('metal1', xp - 0.4, yp - 0.2, xp + 0.4, yp + 0.2, 'P', port='P')
        c.label('metal1', xn - 0.4, yn - 0.2, xn + 0.4, yn + 0.2, 'N', port='N')
        yb = top + hw + 1.37
        c.label('metal1', -0.4, yb - 0.2, 0.4, yb + 0.2, 'B', port='B')
    c.write(path)
    return path

# ---------------------------------------------------------------------------
# MOSFET gencells and finger arrays
# ---------------------------------------------------------------------------
def _container_path(path):
    return str(path).replace(str(ROOT),
                             '/foss/designs/current-designs/chipalooza3/gf180mcud_rahulbhagwat_ip_ldo')


def gencell(workdir, lines, pattern):
    workdir = ROOT / 'checks' / 'gen' / workdir
    workdir.mkdir(parents=True, exist_ok=True)
    for stale in workdir.glob('*.mag'):
        stale.unlink()
    tcl = workdir / 'gen.tcl'
    tcl.write_text(f'drc off\ncd {{{_container_path(workdir)}}}\n' + lines +
                   '\nwriteall force\nquit -noprompt\n')
    subprocess.run(['docker', 'exec', CONTAINER, 'bash', '-lc',
                    f'magic -dnull -noconsole -rcfile {RC} {_container_path(tcl)}'],
                   check=True, stdout=subprocess.DEVNULL, stderr=subprocess.DEVNULL)
    hits = [p for p in workdir.glob(pattern)]
    if len(hits) != 1:
        raise RuntimeError(f'expected one cell matching {pattern}, got {hits}')
    return hits[0]


def _strip(canvas, layer):
    canvas.rects[layer] = []


def _rect_center(r):
    return ((r[0] + r[2]) / 2.0, (r[1] + r[3]) / 2.0)


def _extend_well(rects, dy):
    for i, r in enumerate(rects):
        rects[i] = (r[0], r[1] - dy, r[2], r[3] + dy)


def _raise_guard(rects, dy):
    """Move the top/bottom guard rails outward by dy, keeping the ring closed."""
    if not rects:
        return
    top = max(r[3] for r in rects)
    bot = min(r[1] for r in rects)
    for i, r in enumerate(rects):
        if r[3] == top:
            rects[i] = (r[0], r[1] + dy, r[2], r[3] + dy)
    for i, r in enumerate(rects):
        if top - 120 < r[3] < top and (r[0] < -100 or r[2] > 100):
            rects[i] = (r[0], r[1], r[2], r[3] + dy)
    for i, r in enumerate(rects):
        if r[1] == bot:
            rects[i] = (r[0], r[1] - dy, r[2], r[3] - dy)
    for i, r in enumerate(rects):
        if bot < r[1] < bot + 120 and (r[0] < -100 or r[2] > 100):
            rects[i] = (r[0], r[1] - dy, r[2], r[3])


def _vertical_sd(rects):
    return [r for r in rects
            if 7 <= (r[2] - r[0]) <= 15 and 35 <= (r[3] - r[1]) <= 60
            and abs((r[1] + r[3]) / 2.0) < 50
            and abs((r[0] + r[2]) / 2.0) > 40]


def transistor_cell(model, w, l, name, workdir, gencell_proc, ports=False):
    """Use the PDK gencell, add ports, and fix the L=0.5 gate-pad area."""
    gen = gencell(workdir, f'''load tgen
box 0 0 400000 400000
gencell {gencell_proc} T1 w {w} l {l} nf 1''',
                  f'{model}_*.mag')
    layers, _, _ = parse_mag(gen)
    c = Canvas(library_dir=str(LAYOUT))
    for layer, rects in layers.items():
        c.rects.setdefault(layer, []).extend(rects)
    metal1 = c.rects.get('metal1', [])
    pfet = model.startswith('pfet')

    # L=0.5 gencells have a gate pad just below the M1.3 minimum area.
    # Grow the guard ring by 0.4um on both sides and add a gate landing
    # bus; this keeps the pad inside the cell and connects to the gate.
    if l <= 0.5 + 1e-9:
        gate_pads = [r for r in metal1
                     if 7 <= (r[2] - r[0]) <= 18 and 35 <= (r[3] - r[1]) <= 65]
        tops = [r for r in gate_pads if (r[1] + r[3]) / 2.0 > 0]
        bots = [r for r in gate_pads if (r[1] + r[3]) / 2.0 < 0]
        sdc_v = _vertical_sd(metal1)
        bus_half = 60 if sdc_v else 100
        dy = 80
        for layer in ('pwell', 'nwell'):
            if layer in c.rects:
                _extend_well(c.rects[layer], dy)
        for layer in ('psubdiff', 'nsubdiff', 'psubdiffcont',
                      'nsubdiffcont', 'metal1'):
            if layer in c.rects:
                _raise_guard(c.rects[layer], dy)
        if tops:
            pad_top = max(r[3] for r in tops)
            guard_bot = min(r[1] for r in c.rects['metal1']
                            if r[1] > pad_top and (r[2] - r[0]) > 400)
            bus_bot, bus_top = pad_top - 30, guard_bot - 48
            if bus_top - bus_bot >= 46:
                c.rects['metal1'].append((-bus_half, bus_bot, bus_half, bus_top))
        if bots:
            pad_bot = min(r[1] for r in bots)
            guard_top = max(r[3] for r in c.rects['metal1']
                            if r[3] < pad_bot and (r[2] - r[0]) > 400)
            bus_bot, bus_top = guard_top + 48, pad_bot + 30
            if bus_top - bus_bot >= 46:
                c.rects['metal1'].append((-bus_half, bus_bot, bus_half, bus_top))
        if sdc_v and tops:
            gate_bottom = min(r[1] for r in tops)
            rails = [r for r in c.rects['metal1']
                     if (r[3] - r[1]) > 100 and (r[0] > 100 or r[2] < -100)]
            if rails:
                guard_r = min(r[0] for r in rails if r[0] > 0)
                guard_l = max(r[2] for r in rails if r[2] < 0)
                right = [r for r in sdc_v if (r[0] + r[2]) / 2.0 > 0]
                left = [r for r in sdc_v if (r[0] + r[2]) / 2.0 < 0]
                if right:
                    attach = max(r[0] for r in right)
                    y0 = min(r[1] for r in right)
                    x1 = guard_r - 46
                    if x1 - attach >= 46:
                        c.rects['metal1'].append((attach, y0, x1, gate_bottom))
                if left:
                    attach = min(r[2] for r in left)
                    y0 = min(r[1] for r in left)
                    x0 = guard_l + 46
                    if attach - x0 >= 46:
                        c.rects['metal1'].append((x0, y0, attach, gate_bottom))

    if ports:
        sdc = [r for r in metal1
               if 35 <= (r[2] - r[0]) <= 60 and 7 <= (r[3] - r[1]) <= 15]
        sdc_v = _vertical_sd(metal1)
        if sdc_v:
            left = min([r for r in sdc_v if (r[0] + r[2]) / 2.0 < 0],
                       key=lambda r: r[0])
            right = max([r for r in sdc_v if (r[0] + r[2]) / 2.0 > 0],
                        key=lambda r: r[2])
            for tag, r in (('S', left), ('D', right)):
                c.label('metal1', (r[0] + 1) / 200.0, (r[1] + 1) / 200.0,
                        (r[2] - 1) / 200.0, (r[3] - 1) / 200.0, tag, port=tag)
        top = [r for r in sdc if (r[1] + r[3]) / 2.0 > 0]
        if len(top) >= 2:
            left = min(top, key=lambda r: r[0])
            right = max(top, key=lambda r: r[0])
            for tag, r in (('S', left), ('D', right)):
                x, y = _rect_center(r)
                c.label('metal1', x / 200.0 - 0.4, y / 200.0 - 0.2,
                        x / 200.0 + 0.4, y / 200.0 + 0.2, tag, port=tag)
        gate_pads = [r for r in metal1
                     if 7 <= (r[2] - r[0]) <= 18 and 35 <= (r[3] - r[1]) <= 65]
        top_gate = [r for r in gate_pads if (r[1] + r[3]) / 2.0 > 0]
        if top_gate:
            r = min(top_gate, key=lambda r: r[0])
            y = (r[1] + r[3]) / 2.0 / 200.0
            c.label('metal1', -0.08, y - 0.08, 0.08, y + 0.08, 'G', port='G')
        bulk = [r for r in metal1
                if (r[2] - r[0]) > 400 and (r[1] + r[3]) / 2.0 > 0]
        if bulk:
            r = min(bulk, key=lambda r: r[1])
            x0 = r[0] + 0.15 * (r[2] - r[0])
            x1 = r[0] + 0.35 * (r[2] - r[0])
            y0 = r[1] + 0.20 * (r[3] - r[1])
            y1 = r[1] + 0.80 * (r[3] - r[1])
            c.label('metal1', x0 / 200.0, y0 / 200.0,
                    x1 / 200.0, y1 / 200.0, 'B', port='B')
    c.write(str(LAYOUT / f'{name}.mag'))
    print(f'  MOS {name} {model} w={w} l={l}')

def array_fet(model, w, l, n, name, ports=False):
    pfet = model.startswith('pfet')
    diff = 'pdiff' if pfet else 'ndiff'
    diffc = 'pdiffc' if pfet else 'ndiffc'
    marker = 'pmos' if pfet else 'nmos'
    well = 'nwell' if pfet else 'pwell'
    ring = 'nsubdiff' if pfet else 'psubdiff'
    ringc = 'nsubdiffcont' if pfet else 'psubdiffcont'
    P = l + 0.64
    hw = w / 2.0
    xl = -0.32 - 0.23
    xr = (n - 1) * P + l + 0.32 + 0.23
    c = Canvas(library_dir=str(LAYOUT))
    c.rect(well, xl - 1.2, -hw - 2.2, xr + 1.2, hw + 2.2)
    for x0, x1 in ((xl - 0.95, xl - 0.50), (xr + 0.50, xr + 0.95)):
        c.rect(ring, x0, -hw - 1.9, x1, hw + 1.9)
        c.rect(ringc, (x0 + x1) / 2.0 - 0.115, -hw - 1.4,
               (x0 + x1) / 2.0 + 0.115, hw + 1.73)
        c.rect('metal1', x0 - 0.06, -hw - 1.6, x1 + 0.06, hw + 1.80)
    c.rect(ring, xl - 0.95, hw + 1.4, xr + 0.95, hw + 1.85)
    c.rect(ringc, xl - 0.70, hw + 1.50, xr + 0.70, hw + 1.73)
    c.rect('metal1', xl - 1.01, hw + 1.34, xr + 1.01, hw + 1.91)
    c.rect(diff, xl, -hw, xr, hw)
    for k in range(n + 1):
        x0 = (k - 1) * P + l + 0.32
        c.rect(diffc, x0 - 0.115, -hw + 0.30, x0 + 0.115, hw - 0.30)
        c.rect('metal1', x0 - 0.20, -hw - 0.02, x0 + 0.20, hw - 0.24)
        yend = -hw - (1.55 if k % 2 == 0 else 2.75)
        c.rect('metal1', x0 - 0.17, yend, x0 + 0.17, -hw + 0.05)
        c.rect('metal1', x0 - 0.20, yend - 0.06, x0 + 0.20, yend + 0.36)
        c.rect('via1', x0 - 0.13, yend + 0.03, x0 + 0.13, yend + 0.29)
        c.rect('metal2', x0 - 0.20, yend - 0.06, x0 + 0.20, yend + 0.36)
    for i in range(n):
        x0 = i * P
        c.rect(marker, x0, -hw, x0 + l, hw)
        c.rect('polysilicon', x0, -hw - 0.46, x0 + l, hw + 0.46)
        cx = x0 + l / 2.0
        if l < 0.36:
            c.rect('polysilicon', cx - 0.18, hw + 0.10,
                   cx + 0.18, hw + 0.46)
        c.rect('polycontact', cx - 0.115, hw + 0.165, cx + 0.115, hw + 0.395)
        c.rect('metal1', cx - 0.17, hw + 0.05, cx + 0.17, hw + 0.65)
    c.rect('metal1', xl - 0.2, hw + 0.65, xr + 0.2, hw + 1.05)
    ys, yd = -hw - 3.6, -hw - 4.8
    for k in range(n + 1):
        x0 = (k - 1) * P + l + 0.32
        yvia = -hw - (1.55 if k % 2 == 0 else 2.75)
        ybus = ys if k % 2 == 0 else yd
        c.rect('metal2', x0 - 0.21, min(ybus, yvia) - 0.04, x0 + 0.21,
               max(ybus, yvia) + 0.32)
        c.rect('via2', x0 - 0.15, ybus + 0.01, x0 + 0.15, ybus + 0.29)
        c.rect('metal3', x0 - 0.21, ybus, x0 + 0.21, ybus + 0.38)
    c.rect('metal3', xl - 0.4, ys, xr + 0.4, ys + 0.5)
    c.rect('metal3', xl - 0.4, yd, xr + 0.4, yd + 0.5)
    c.rect('via1', xl - 0.13, hw + 0.72, xl + 0.13, hw + 0.98)
    c.rect('metal2', xl - 0.21, hw + 0.65, xl + 0.21, hw + 1.05)
    if ports:
        xc = (xl + xr) / 2.0
        c.label('metal2', xl - 0.21, hw + 0.69, xl + 0.21, hw + 1.05, 'G', port='G')
        c.label('metal3', xc - 0.8, ys + 0.05, xc + 0.8, ys + 0.45, 'S', port='S')
        c.label('metal3', xc - 0.8, yd + 0.05, xc + 0.8, yd + 0.45, 'D', port='D')
        c.label('metal1', xc - 0.8, hw + 1.36, xc + 0.8, hw + 1.88, 'B', port='B')
    c.write(str(LAYOUT / f'{name}.mag'))
    print(f'  ARR {name} {model} w={w} l={l} n={n}')

# ---------------------------------------------------------------------------
# MIM cap banks
# ---------------------------------------------------------------------------
COX = 1.99e-3
CPER = 2.383e-4
GAP = 1.2
PAD = 0.3
BUS = 5.9
_TILES = {}


def cap_pf(w, l):
    return COX * w * l + CPER * 2.0 * (w + l)


def solve_tile(target):
    n = max(1, int(math.ceil(target / cap_pf(99.9, 99.9))))
    a = COX * n
    b = CPER * 4.0 * n
    c = -target
    s = (-b + math.sqrt(b * b - 4 * a * c)) / (2 * a)
    s = min(s, 99.9)
    assert cap_pf(s, s) * n <= target * 1.000001
    return n, round(s, 3)


def _fix_mim_tile(text):
    """Enlarge the MIM bottom plate around the right-side via4 by 0.4um.

    The PDK gencell leaves only ~0.31um, which Magic flags as MIMTM.2.
    """
    lines = text.splitlines()
    via4 = None
    in_via4 = False
    for line in lines:
        if line.startswith('<< via4 >>'):
            in_via4 = True
            continue
        if in_via4:
            if line.startswith('<<'):
                break
            m = re.match(r'rect (-?\d+) (-?\d+) (-?\d+) (-?\d+)', line)
            if m:
                via4 = tuple(map(int, m.groups()))
                break
    if not via4:
        return text
    vx0, vy0, vx1, vy1 = via4
    out = []
    in_m4 = False
    for line in lines:
        if line.startswith('<< metal4 >>'):
            in_m4 = True
            out.append(line)
            continue
        if in_m4 and line.startswith('<<'):
            in_m4 = False
            out.append(line)
            continue
        if in_m4:
            m = re.match(r'rect (-?\d+) (-?\d+) (-?\d+) (-?\d+)', line)
            if m:
                x0, y0, x1, y1 = map(int, m.groups())
                if x1 == vx1 + 62:
                    x1 = vx1 + 80
                if y1 == vy1 + 67:
                    y1 = vy1 + 80
                    if x1 >= vx1:
                        x1 = max(x1, vx1 + 80)
                if y0 == vy0 - 67:
                    y0 = vy0 - 80
                    if x1 >= vx1:
                        x1 = max(x1, vx1 + 80)
                line = f'rect {x0} {y0} {x1} {y1}'
        out.append(line)
    return '\n'.join(out) + ('\n' if text.endswith('\n') else '')


def tile(s):
    if s in _TILES:
        return _TILES[s]
    name = 'mim_tile_' + f'{s:.3f}'.replace('.', 'p')
    out = LAYOUT / f'{name}.mag'
    cell = gencell('mim_tile_' + name,
                   f'''load capgen
box 0 0 400000 400000
gencell gf180mcu::cap_mim_2p0fF C1 w {s} l {s} nx 1 ny 1''',
                   'cap_mim_2p0fF_*.mag')
    normalize_mag_scale(cell)
    out.write_text(_fix_mim_tile(cell.read_text()))
    _TILES[s] = name
    return name


def cap_bank(name, s, count, nx):
    """Array MIM tiles with the PDK 2-terminal strap pattern.

    Top plate: wide m5 strap down each column centre, directly over the
    tile's mimcapcontact interior (no via4).  Bottom plate: wide m5 strap
    over each column's right-side via4 pad.  The straps are laterally
    offset so they never short.  Strap/bus widths are chosen for the
    compensation-capacitor transient current, not the 100 mA load path.
    """
    t = tile(s)
    p = s + 2.4 + GAP + PAD
    ny = (count + nx - 1) // nx
    y_hi = (ny - 1) * p
    pad_x = s / 2.0 + 0.67
    pad_y = s / 2.0 + 0.32
    top_y = y_hi + pad_y + 3.0
    bot_y = -pad_y - 3.0
    strap = 0.75            # 1.5 um m5 strap
    bus = 1.5               # 3.0 um m5 bus
    c = Canvas(library_dir=str(LAYOUT))
    for idx in range(count):
        j, i = divmod(idx, nx)
        c.flatten(t, i * p, j * p)
    for i in range(nx):
        c.rect('metal5', i * p - strap, -s / 2.0, i * p + strap, top_y)
        bx = i * p + pad_x
        c.rect('metal5', bx - strap, bot_y, bx + strap, y_hi + pad_y)
    c.rect('metal5', -bus, top_y - bus, (nx - 1) * p + bus, top_y + bus)
    c.rect('metal5', -bus, bot_y - bus, (nx - 1) * p + pad_x + bus,
           bot_y + bus)
    tag = name.replace('cap_bank_', '').upper()
    c.label('metal5', -bus + 0.2, top_y - 0.2, -bus + 0.6, top_y + 0.2,
            tag + '_TOP', port=tag + '_TOP')
    c.label('metal5', (nx - 1) * p + pad_x - 0.2, bot_y - 0.2,
            (nx - 1) * p + pad_x + 0.2, bot_y + 0.2,
            tag + '_BOT', port=tag + '_BOT')
    c.write(str(LAYOUT / f'{name}.mag'))
    print(f'  CAP {name} {count} x {s:g} um')

# ---------------------------------------------------------------------------
# Netlist -> block inventory
# ---------------------------------------------------------------------------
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
    half = length_um / 2.0
    yp = int(round((half + 0.45) * 200))
    yb = int(round((half + 1.26) * 200))
    text = Path(path).read_text()
    if '<< labels >>' in text:
        return
    labels = f'''<< labels >>
flabel metal1 -40 {yp - 20} 40 {yp + 20} 0 FreeSans 700 0 0 0 P
port 0 nsew
flabel metal1 -40 {-yp - 20} 40 {-yp + 20} 0 FreeSans 700 0 0 0 N
port 1 nsew
flabel metal1 -40 {yb - 20} 40 {yb + 20} 0 FreeSans 700 0 0 0 B
port 2 nsew
<< properties >>'''
    Path(path).write_text(text.replace('<< properties >>', labels, 1))


def folded_pplus_cell(width_um, length_um, path):
    """Straight unsalicided P+ stripes, series-connected in one tapped n-well.

    Every edge is placed on a 50 nm grid.  A GUI "save all" on Magic's default
    lambda grid then rounds nothing: the 0.23 um contacts used elsewhere would
    collapse below CO.1/CO.4 and the cell would fail DRC.  The strip length is
    therefore the nearest 50 nm multiple (863.55 um, 0.001% long).
    """
    if width_um < 0.5 or length_um < 0.42:
        raise ValueError('folded pplus_u needs width >= 0.5 um for the 0.30 um contact')
    grid = 0.05

    def snap(value):
        return round(value / grid) * grid

    width_um = snap(width_um)
    count = math.ceil(length_um / 100.0)
    total_ticks = max(count, round(length_um / grid))
    ticks, extra = divmod(total_ticks, count)
    lengths = [(ticks + int(i < extra)) * grid for i in range(count)]
    pitch = snap(width_um + 1.0)  # leaves room between the adjacent SAB edges
    span = snap((count - 1) * pitch + width_um)
    x0 = -snap(span / 2)
    x1 = x0 + span
    bottom = -snap(max(lengths) / 2)
    top = bottom + max(lengths)
    first_x = x0 + snap(width_um / 2)
    c = Canvas()

    # Four contacted n+ rails join in a closed n-well tap (B).  The 0.50 um
    # rails give the 0.30 um contacts CO.4 margin on every side.
    xl, xr = x0 - 1.30, x1 + 1.30
    yb, yt = bottom - 1.90, top + 1.90
    c.rect('nwell', xl - 0.50, yb - 0.50, xr + 0.50, yt + 0.50)
    for x in (xl, xr):
        c.rect('nsubdiff', x - 0.25, yb - 0.25, x + 0.25, yt + 0.25)
        c.rect('nsubdiffcont', x - 0.15, yb + 0.45, x + 0.15, yt - 0.45)
        c.rect('metal1', x - 0.25, yb - 0.25, x + 0.25, yt + 0.25)
    for y in (yb, yt):
        c.rect('nsubdiff', xl - 0.25, y - 0.25, xr + 0.25, y + 0.25)
        c.rect('nsubdiffcont', xl + 0.45, y - 0.15, xr - 0.45, y + 0.15)
        c.rect('metal1', xl - 0.25, y - 0.25, xr + 0.25, y + 0.25)

    for i, length in enumerate(lengths):
        x = x0 + i * pitch
        cx = first_x + i * pitch
        end = bottom + length
        c.rect('pdiffres', x, bottom, x + width_um, end)
        c.rect('pdiff', x, bottom - 0.65, x + width_um, bottom)
        c.rect('pdiff', x, end, x + width_um, end + 0.65)
        for y in (bottom - 0.40, end + 0.40):
            c.rect('pdiffc', cx - 0.15, y - 0.15, cx + 0.15, y + 0.15)
            c.rect('metal1', cx - 0.30, y - 0.30, cx + 0.30, y + 0.30)
        # P at the first upper end; first bridge at the bottom, next at the top.
        if i + 1 < count:
            y = bottom - 0.40 if i % 2 == 0 else end + 0.40
            c.rect('metal1', cx, y - 0.15, cx + pitch, y + 0.15)
    last_x = first_x + (count - 1) * pitch
    last_y = bottom - 0.40 if count % 2 else bottom + lengths[-1] + 0.40
    for pin, x, y in (('P', first_x, bottom + lengths[0] + 0.40),
                      ('N', last_x, last_y), ('B', (xl + xr) / 2, yt)):
        c.label('metal1', x - 0.15, y - 0.10, x + 0.15, y + 0.10, pin, port=pin)
    c.write(path)


def folded_ppolyf_cell(width_um, length_um, path):
    """Fold a long PRES resistor with the PDK snake gencell.

    The PDK's `snake` geometry keeps the SAB/contact rules; a hand-drawn
    folded cell did not.  Odd finger counts put the two terminals on opposite
    ends, which the P/N pad helper can label.  The 0.171 um/finger offset is
    the measured snake-end contribution; it makes the extracted series total
    match the schematic length (222.660 um for nx=3).
    """
    nx = max(3, math.ceil(length_um / 100.0))
    if nx % 2 == 0:
        nx += 1
    finger = (length_um - 0.171 * (nx - 1)) / nx
    gen = gencell(
        'pres_snake_' + safe(path.stem) + f'_n{nx}',
        f'''load tgen
box 0 0 400000 400000
gencell gf180mcu::ppolyf_u R1 w {width_um:g} l {finger:.3f} nx {nx} snake 1 guard 0''',
        'ppolyf_u_*.mag')
    path.write_text(gen.read_text())
    add_ppolyf_ports(path)


def straight_nplus_cell(width_um, length_um, path):
    """Straight unsalicided N+ resistor in a contacted p-well guard.

    The PDK gencell clamps W=0.5 to its 1.0 um minimum, so it does not match
    the schematic.  This cell keeps the schematic width and puts every edge on
    a 50 nm grid, including the 0.30 um contacts, so a default-grid save-all
    cannot collapse it below CO.1/CO.4.
    """
    grid = 0.05

    def snap(value):
        return round(value / grid) * grid

    width_um = snap(width_um)
    length_um = snap(length_um)
    if width_um < 0.30 or length_um < 0.42:
        raise ValueError('nplus_u dimensions must be at least 0.30 x 0.42 um')
    x0 = -snap(width_um / 2)
    x1 = x0 + width_um
    bottom = -snap(length_um / 2)
    top = bottom + length_um
    c = Canvas()

    # P+ guard ring tied to VSS; the p-well is the resistor body.
    xl, xr = x0 - 0.90, x1 + 0.90
    yb, yt = bottom - 1.90, top + 1.90
    c.rect('pwell', xl - 0.65, yb - 0.65, xr + 0.65, yt + 0.65)
    for x in (xl, xr):
        c.rect('psubdiff', x - 0.25, yb - 0.25, x + 0.25, yt + 0.25)
        c.rect('psubdiffcont', x - 0.15, yb + 0.45, x + 0.15, yt - 0.45)
        c.rect('metal1', x - 0.25, yb - 0.25, x + 0.25, yt + 0.25)
    for y in (yb, yt):
        c.rect('psubdiff', xl - 0.25, y - 0.25, xr + 0.25, y + 0.25)
        c.rect('psubdiffcont', xl + 0.45, y - 0.15, xr - 0.45, y + 0.15)
        c.rect('metal1', xl - 0.25, y - 0.25, xr + 0.25, y + 0.25)

    cx = x0 + width_um / 2
    c.rect('ndiffres', x0, bottom, x1, top)
    c.rect('ndiff', x0, bottom - 0.65, x1, bottom)
    c.rect('ndiff', x0, top, x1, top + 0.65)
    for y in (bottom - 0.40, top + 0.40):
        c.rect('ndiffc', cx - 0.15, y - 0.15, cx + 0.15, y + 0.15)
        c.rect('metal1', cx - 0.30, y - 0.30, cx + 0.30, y + 0.30)
    for pin, x, y in (('P', cx, top + 0.40), ('N', cx, bottom - 0.40),
                      ('B', (xl + xr) / 2, yt)):
        c.label('metal1', x - 0.15, y - 0.10, x + 0.15, y + 0.10, pin, port=pin)
    c.write(path)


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
    mos, caps, resistors = {}, {}, {}
    for block in subckts.values():
        for item in block['items']:
            model = item['model']
            if model in subckts:
                continue
            params = item['params']
            if model in ('nfet_03v3', 'pfet_03v3'):
                w, l = um(param(params, 'W')), um(param(params, 'L'))
                m = int(float(param(params, 'm', '1')))
                key = (model, w, l, m)
                if key not in mos:
                    tag = f'{model}_w{w:g}_l{l:g}_m{m}'
                    name = ('dev_' if m == 1 else 'arr_') + safe(tag)
                    mos[key] = name
                    if m == 1:
                        transistor_cell(model, w, l, name, 'manual_' + safe(name),
                                        'gf180mcu::' + model, ports=True)
                    else:
                        array_fet(model, w, l, m, name, ports=True)
                item['cell'] = mos[key]
            elif model == 'cap_mim_2f0_m4m5_noshield':
                w, l = um(param(params, 'c_width')), um(param(params, 'c_length'))
                m = int(float(param(params, 'm', '1')))
                key = (w, l, m)
                if key not in caps:
                    target = cap_pf(w, l) * m
                    n, s = solve_tile(target)
                    name = 'cap_' + safe(f'w{w:g}_l{l:g}_m{m}')
                    caps[key] = name
                    cap_bank(name, s, n, min(n, 7))
                item['cell'] = caps[key]
            else:
                w, l = um(param(params, 'r_width')), um(param(params, 'r_length'))
                key = (model, w, l)
                if key not in resistors:
                    name = 'res_' + safe(f'{model}_w{w:g}_l{l:g}')
                    resistors[key] = name
                    path = LAYOUT / f'{name}.mag'
                    if model == 'pplus_u':
                        folded_pplus_cell(w, l, path)
                        print(f'  DIFF {name} (series folded)')
                    elif model == 'nplus_u':
                        straight_nplus_cell(w, l, path)
                        print(f'  DIFF {name} (straight 50nm grid)')
                    elif model == 'ppolyf_u':
                        if l > 100:
                            folded_ppolyf_cell(w, l, path)
                            print(f'  RES {name} (PDK snake fold)')
                        else:
                            gen = gencell(
                                'ppoly_' + safe(name),
                                f'''load tgen
box 0 0 400000 400000
gencell gf180mcu::ppolyf_u R1 w {w} l {l} guard 0''',
                                'ppolyf_u_*.mag')
                            path.write_text(gen.read_text())
                            add_ppolyf_ports(path)
                            print(f'  RES {name} (PDK gencell)')
                    elif model == 'ppolyf_u_1k':
                        hres_resistor_cell(w, l, path, ports=True)
                        print(f'  HRES {name}')
                    else:
                        raise ValueError(f'{name}: no generator for {model} w={w} l={l}')
                item['cell'] = resistors[key]


def build_blocks(subckts):
    for name in BLOCK_ORDER:
        if name not in subckts:
            continue
        block = subckts[name]
        c = Canvas(library_dir=str(LAYOUT))
        x = y = 0.0
        row_height = 0.0
        for item in block['items']:
            cell = item.get('cell')
            if cell is None and item['model'] in subckts:
                cell = item['model']
            if cell is None:
                raise ValueError(f'{name}/{item["inst"]}: no cell')
            raw_bbox = cell_bbox(str(LAYOUT / f'{cell}.mag'))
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
            c.label('metal1', i * 24, top, i * 24 + 18, top + 2, pin, port=pin)
        c.write(LAYOUT / f'{name}.mag')
        print(f'BLOCK {name} {len(block["items"])} items')


def main():
    global LAYOUT
    p = argparse.ArgumentParser(description=__doc__,
                                formatter_class=argparse.RawDescriptionHelpFormatter)
    p.add_argument('--out', type=Path, default=LAYOUT,
                   help='layout directory (default: layout/)')
    p.add_argument('--netlist', type=Path, default=NETLIST,
                   help='SPICE netlist (default: .amp/xs_bulk/ldo_tb.spice)')
    args = p.parse_args()
    LAYOUT = args.out.resolve()
    if not args.netlist.is_file():
        raise SystemExit(f'missing netlist: {args.netlist}')
    LAYOUT.mkdir(parents=True, exist_ok=True)
    preserve = {'slot17.mag', 'slot17_wrapper.mag'}
    for old in LAYOUT.glob('*.mag'):
        if old.name not in preserve:
            old.unlink()
    subckts = parse_netlist(args.netlist)
    generate_cells(subckts)
    build_blocks(subckts)
    for tile in LAYOUT.glob('mim_tile_*.mag'):
        tile.unlink()
    print(f'wrote {LAYOUT}')


if __name__ == '__main__':
    main()
