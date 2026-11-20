#!/usr/bin/env python3
"""Assemble ldo_top: the ldo_caps m4/m5 overlay with every block's
metal1-3 active content underneath it.

The caps are one hierarchical cell (`ldo_caps`, 1270.3 x 381.6 um) whose
banks expose <CAP>_TOP/<CAP>_BOT pins.  The seven active cells are
shelf-packed inside that footprint; they contain no m4/m5, so they sit
under the plates (MIMTM.10 only forbids via3 under the bottom plate).
Inter-block routing is not drawn yet.
"""
import sys
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parent))
from magcanvas import Canvas, parse_mag

ROOT = Path(__file__).resolve().parents[1]
LAYOUT = ROOT / 'layout'
K = 1.0 / 200.0


def bbox(cell):
    """Content bbox in um, applying each use's full 2x3 transform."""
    layers, uses, _ = parse_mag(LAYOUT / f'{cell}.mag')
    xs, ys = [], []
    for rs in layers.values():
        for r in rs:
            xs += [r[0], r[2]]
            ys += [r[1], r[3]]
    for _, (a, b, c, d, e, f), bb in uses:
        for x, y in ((bb[0], bb[1]), (bb[0], bb[3]),
                     (bb[2], bb[1]), (bb[2], bb[3])):
            xs.append(a * x + b * y + c)
            ys.append(d * x + e * y + f)
    return min(xs) * K, min(ys) * K, max(xs) * K, max(ys) * K


def main():
    # slot placement of the actives (shelf pack): (cell, x, y)
    PLAN = [
        ('ldo_load_active', 0.0, 0.0),
        ('ldo_power_stage', 450.0, 0.0),
        ('ldo_error_amp_active', 876.0, 0.0),
        ('ldo_pgood', 0.0, 140.0),
        ('ldo_startup_active', 0.0, 175.0),
        ('ldo_softstart_active', 348.0, 175.0),
        ('ldo_bias', 744.0, 175.0),
    ]
    c = Canvas(library_dir=str(LAYOUT))
    c.use('ldo_caps', 'CAPS', 0.0, 0.0)
    maxx = maxy = 0.0
    print('active placement:')
    for cell, x, y in PLAN:
        x0, y0, x1, y1 = bbox(cell)
        c.use(cell, cell.upper(), x - x0, y - y0)
        w, h = x1 - x0, y1 - y0
        maxx = max(maxx, x + w)
        maxy = max(maxy, y + h)
        print(f'  {cell:24s} {w:7.1f} x {h:6.1f} at ({x:6.1f},{y:6.1f})')
    cx0, cy0, cx1, cy1 = bbox('ldo_caps')
    print(f'actives extend to {maxx:.1f} x {maxy:.1f} um')
    print(f'ldo_caps bbox {cx1-cx0:.2f} x {cy1-cy0:.2f} um at ({cx0:.2f},{cy0:.2f})')
    print(f'union bbox {max(maxx,cx1-cx0):.1f} x {max(maxy,cy1-cy0):.1f} um')
    assert maxx <= 1274.27 and maxy <= 412.71, 'actives exceed the slot'
    c.write(str(LAYOUT / 'ldo_top.mag'))
    print('wrote layout/ldo_top.mag')


if __name__ == '__main__':
    main()
