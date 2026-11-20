#!/usr/bin/env python3
"""Exact-capacitance MIM retile + chip cap floorplan.

MIMTM.8b caps a single MIM at 10,000 um2, so the densest legal tile is a
~100x100 square (94% of the slot is plate with the 1.2 um m4 gap).  The
PDK model is area + perimeter:

    C = 1.99e-3*W*L + 2.383e-4*2*(W+L)     [pF, um]

so for every schematic cap (m units of 50x50 or 20x12.2) we solve the tile
side that reproduces the *original capacitance exactly*, then use m equal
tiles.  Electrically the netlist is unchanged; only the geometry of the
same capacitor is retiled, which is what MIMTM.8b asks for.

Outputs one `cap_bank_<name>` cell per capacitor and `ldo_caps.mag`, a
skyline-packed cap-only floorplan for the 1274.27 x 412.71 um slot.
"""
import math
import sys
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parent))
from magcanvas import Canvas, parse_mag
import build_devices as bd

ROOT = Path(__file__).resolve().parents[1]
LAYOUT = ROOT / 'layout'

COX = 1.99e-3      # pF/um2  (cap_mim_2f0_m4m5_noshield)
CPER = 2.383e-4    # pF/um of perimeter
GAP = 1.2          # MIMTM.1 min m4-to-m4 spacing
PAD = 0.3          # extra pitch margin
BUS = 5.9          # m5 bus band offset outside the tile array

# name, m, unit W, unit L, preferred columns
CAPS = [
    ('CC',       80, 50.0, 50.0, 7),
    ('CSWGCC',  205, 20.0, 12.2, 2),
    ('CIREF',   205, 20.0, 12.2, 2),
    ('CSWGC',    62, 20.0, 12.2, 1),
    ('CGF',      40, 20.0, 12.2, 2),
    ('CSS',      40, 20.0, 12.2, 2),
    ('CM',       20, 20.0, 12.2, 1),
    ('CMODE_D',  10, 20.0, 12.2, 1),
    ('CPRE_D',   12, 20.0, 12.2, 1),
    ('CFF',       2, 20.0, 12.2, 1),
]


def cap_pf(w, l):
    return COX * w * l + CPER * 2.0 * (w + l)


def solve_tile(target):
    """Smallest tile count, then exact side length for the target C."""
    n = max(1, math.ceil(target / cap_pf(99.9, 99.9)))
    a = COX * n
    b = CPER * 4.0 * n
    c = -target
    s = (-b + math.sqrt(b * b - 4 * a * c)) / (2 * a)
    s = min(s, 99.9)
    assert cap_pf(s, s) * n <= target * 1.000001
    return n, round(s, 3)


_TILES = {}


def tile(s):
    """PDK gencell MIM of side s, saved as layout/mim_tile_<s>.mag."""
    if s in _TILES:
        return _TILES[s]
    name = 'mim_tile_' + f'{s:.3f}'.replace('.', 'p')
    out = LAYOUT / f'{name}.mag'
    cell = bd.gencell('mim_tile_' + name,
                      f'''load capgen
box 0 0 400000 400000
gencell gf180mcu::cap_mim_2p0fF C1 w {s} l {s} nx 1 ny 1''',
                      'cap_mim_2p0fF_*.mag')
    out.write_text(cell.read_text())
    _TILES[s] = name
    return name


def cap_bank(name, s, count, nx):
    """count tiles in nx columns, m5 top/bottom buses + TOP/BOT pads."""
    t = tile(s)
    p = s + 2.4 + GAP + PAD   # m4 is s+2.4 wide; MIMTM.1 needs 1.2
    ny = (count + nx - 1) // nx
    y_hi = (ny - 1) * p
    c = Canvas(library_dir=str(LAYOUT))
    for idx in range(count):
        j, i = divmod(idx, nx)
        c.flatten(t, i * p, j * p)
    # top plate: stub through each column's mimcapcontact, bus above
    for i in range(nx):
        cx = i * p
        c.rect('metal5', cx - 0.3, -s / 2 + 0.4, cx + 0.3, y_hi + s / 2 + 5.0)
        for j in range(ny):
            cy = j * p
            c.rect('metal5', cx - 8.0, cy - 4.0, cx + 8.0, cy + 4.0)
    c.rect('metal5', -0.3, y_hi + s / 2 + 2.9, (nx - 1) * p + 6.0, y_hi + s / 2 + 5.9)
    # bottom plate: trunk on each column's via4 bar, bus below
    for i in range(nx):
        cx = i * p
        c.rect('metal5', cx + s / 2 + 0.45, -s / 2 - 5.9, cx + s / 2 + 0.89,
               y_hi + s / 2 + 1.9)
    c.rect('metal5', s / 2 + 0.45, -s / 2 - 5.9,
           (nx - 1) * p + s / 2 + 0.89, -s / 2 - 2.9)
    # TOP pad on the top-left
    c.rect('metal5', -8.0, y_hi + s / 2 + 3.4, -4.0, y_hi + s / 2 + 5.4)
    c.rect('metal5', -8.0, y_hi + s / 2 + 4.1, -0.3, y_hi + s / 2 + 4.7)
    # BOT brought to the TOP-RIGHT: extend the rightmost via4 trunk above
    # the top bus and land a pad there, so both terminals are reachable
    # from above (the bottom edge of a packed bank sits inside the
    # active row and cannot be used as a drop point).
    xr = (nx - 1) * p + s / 2 + 0.67
    c.rect('metal5', xr - 0.22, y_hi + s / 2 + 1.9, xr + 0.22,
           y_hi + s / 2 + 8.4)
    c.rect('metal5', xr - 2.0, y_hi + s / 2 + 6.4, xr + 2.0,
           y_hi + s / 2 + 8.4)
    tag = name.replace('cap_bank_', '').upper()
    c.label('metal5', -6.2, y_hi + s / 2 + 4.2, -5.8, y_hi + s / 2 + 4.6,
            tag + '_TOP', port=tag + '_TOP')
    c.label('metal5', xr - 0.2, y_hi + s / 2 + 7.2, xr + 0.2,
            y_hi + s / 2 + 7.6, tag + '_BOT', port=tag + '_BOT')
    c.write(str(LAYOUT / f'{name}.mag'))
    return name


def bbox_of(cell):
    layers, _, _ = parse_mag(LAYOUT / f'{cell}.mag')
    xs, ys = [], []
    for rs in layers.values():
        for r in rs:
            xs += [r[0], r[2]]
            ys += [r[1], r[3]]
    k = 1.0 / 200.0
    return (min(xs) * k, min(ys) * k, max(xs) * k, max(ys) * k)


def pack(rects, width):
    """Skyline bottom-left: rects are (name, w, h)."""
    sky = [(0.0, width, 0.0)]
    out = {}
    for name, w, h in sorted(rects, key=lambda r: -r[2]):
        best = None
        for i in range(len(sky)):
            x0 = sky[i][0]
            if x0 + w > width:
                continue
            y = 0.0
            j = i
            while j < len(sky) and sky[j][0] < x0 + w - 1e-9:
                y = max(y, sky[j][2])
                j += 1
            key = (round(y + h, 3), round(x0, 3))
            if best is None or key < best[0]:
                best = (key, x0, y)
        if best is None:
            raise RuntimeError(f'{name}: does not fit width {width}')
        _, x, y = best
        out[name] = (x, y)
        # rebuild skyline: cut [x, x+w) to y+h
        new = []
        for (a0, a1, ay) in sky:
            if a1 <= x + 1e-9 or a0 >= x + w - 1e-9:
                new.append((a0, a1, ay))
            else:
                if a0 < x - 1e-9:
                    new.append((a0, x, ay))
                new.append((max(a0, x), min(a1, x + w), y + h))
                if a1 > x + w + 1e-9:
                    new.append((x + w, a1, ay))
        new.sort()
        merged = []
        for seg in new:
            if merged and abs(merged[-1][1] - seg[0]) < 1e-6 and \
                    abs(merged[-1][2] - seg[2]) < 1e-6:
                merged[-1] = (merged[-1][0], seg[1], seg[2])
            else:
                merged.append(seg)
        sky = merged
    return out


def main():
    specs = []
    total_c = 0.0
    print(f"{'cap':9s} {'target pF':>10s} {'m':>3s} {'tile':>7s} {'C_new pF':>9s}")
    for name, m, w, l, nx in CAPS:
        target = m * cap_pf(w, l)
        total_c += target
        n, s = solve_tile(target)
        got = n * cap_pf(s, s)
        print(f'{name:9s} {target:10.3f} {n:3d} {s:7.3f} {got:9.3f}')
        assert abs(got - target) < 1e-3 + 1e-6 * target, (name, got, target)
        cap_bank(f'cap_bank_{name}', s, n, min(nx, n))
        specs.append((f'cap_bank_{name}', n))
    print(f'total C = {total_c:.3f} pF')

    W = 1274.27
    H = 412.71
    boxes = {}
    for cell, _ in specs:
        x0, y0, x1, y1 = bbox_of(cell)
        boxes[cell] = (x1 - x0, y1 - y0, x0, y0)
        print(f'  {cell:18s} {x1-x0:8.2f} x {y1-y0:7.2f} um')
    BG = 2.0   # bank-to-bank keep-out (m4 1.2 + m5 margin)
    rects = [(c, boxes[c][0] + BG, boxes[c][1] + BG) for c, _ in specs]
    pos = pack(rects, W - 4.0)
    c = Canvas(library_dir=str(LAYOUT))
    used = 0.0
    max_h = 0.0
    print('placement:')
    for cell, n in specs:
        w, h, x0, y0 = boxes[cell]
        x, y = pos[cell]
        c.use(cell, cell.replace('cap_bank_', 'XB_').upper(), x - x0, y - y0)
        used += w * h
        max_h = max(max_h, y + h)
        print(f'  {cell:18s} at ({x:7.2f},{y:7.2f})  {w:7.2f} x {h:6.2f}')
    c.write(str(LAYOUT / 'ldo_caps.mag'))
    print(f'cap bbox: {W-4:.1f} x {max_h:.2f} um = {(W-4)*max_h/1e3:.1f}k um2 '
          f'({(W-4)*max_h/(W*H)*100:.1f}% of slot); bank area {used/1e3:.1f}k '
          f'({used/((W-4)*max_h)*100:.1f}% pack)')


if __name__ == '__main__':
    main()
