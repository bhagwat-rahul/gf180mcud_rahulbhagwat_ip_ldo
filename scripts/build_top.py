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
from build_softstart import wire, via, down_to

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
        ('ldo_error_amp_active', 876.0, 12.0),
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
    # ---- cap-net routing ------------------------------------------------
    # m3 horizontal track in the free band y=330..350 (above every active),
    # m2 risers at each end.  Cap ports drop from m5 only in the bank top
    # band, where the m4 plate is absent (MIMTM.10).
    ROUTES = [
        # net,     cap port          active pin        pin layer, track y, riser x
        ('CCF',    (709.99, 314.55), (267.25, 236.10), 'm3', 330.0, 267.0),
        ('CGFF',   (1250.71, 280.41), (267.25, 240.10), 'm3', 334.0, 271.0),
        ('SWGC',   (1142.77, 190.40), (251.25, 248.10), 'm3', 338.0, 251.0),
        ('SWGCC',  (755.44, 295.60), (255.25, 244.10), 'm3', 342.0, 255.0),
        ('IREF',   (950.21, 295.60), (94.30, 134.40), 'm2', 346.0, 94.0),
        ('VREF_SS', (1134.08, 364.42), (356.20, 204.20), 'm2', 350.0, 356.0),
    ]

    def cap_route(net, port, pin, pin_layer, ty, rx):
        px, py = port
        ax, ay = pin
        down_to(c, px, py, 'metal5', 'metal3')
        via(c, px, py, 'metal2', 'metal3', enc=0.07)
        wire(c, 'metal2', (px, py), (px, ty))
        via(c, px, ty, 'metal2', 'metal3', enc=0.07)
        wire(c, 'metal3', (min(px, rx), ty), (max(px, rx), ty))
        via(c, rx, ty, 'metal2', 'metal3', enc=0.07)
        wire(c, 'metal2', (rx, ty), (rx, ay))
        if pin_layer == 'm3':
            via(c, rx, ay, 'metal2', 'metal3', enc=0.07)
            if abs(rx - ax) > 0.01:
                wire(c, 'metal3', (min(rx, ax), ay), (max(rx, ax), ay))
        c.label('metal3' if pin_layer == 'm3' else 'metal2',
                min(px, rx) + 1, ty - 0.4, min(px, rx) + 3, ty + 0.4, net, port=net)

    for spec in ROUTES:
        cap_route(*spec)

    # error-amp pins exit on the chip-bottom side: run m3 down the right
    # edge, along the channel under the (raised) error-amp cell, then up.
    # these cross the m3 tracks, so they run on metal2 all the way
    for net, port, ay, xb, chan, edge, hy in (
            ('MC',    (744.54, 382.61), 12.2, 886.0, 4.0, 1240.0, 372.0),
            ('MODEG', (871.33, 361.82), 12.2, 896.0, 8.0, 1232.0, 368.0)):
        px, py = port
        down_to(c, px, py, 'metal5', 'metal3')
        via(c, px, py, 'metal2', 'metal3', enc=0.07)
        wire(c, 'metal2', (px, py), (px, hy))
        wire(c, 'metal2', (min(px, edge), hy), (max(px, edge), hy))
        wire(c, 'metal2', (edge, hy), (edge, chan))
        wire(c, 'metal2', (min(edge, xb), chan), (max(edge, xb), chan))
        wire(c, 'metal2', (xb, chan), (xb, ay))
        c.label('metal2', xb + 1, chan - 0.4, xb + 3, chan + 0.4, net, port=net)

    cx0, cy0, cx1, cy1 = bbox('ldo_caps')
    print(f'actives extend to {maxx:.1f} x {maxy:.1f} um')
    print(f'ldo_caps bbox {cx1-cx0:.2f} x {cy1-cy0:.2f} um at ({cx0:.2f},{cy0:.2f})')
    print(f'union bbox {max(maxx,cx1-cx0):.1f} x {max(maxy,cy1-cy0):.1f} um')
    assert maxx <= 1274.27 and maxy <= 412.71, 'actives exceed the slot'
    c.write(str(LAYOUT / 'ldo_top.mag'))
    print('wrote layout/ldo_top.mag')


if __name__ == '__main__':
    main()
