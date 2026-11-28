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



CHILD_M2 = []


def _m2_clear(c, xd, y, span=4.0):
    """Nearest x to xd whose 1.6x0.5 bridge at y avoids all m2/via2."""
    step = 0.2
    for k in range(0, int(span / step) + 1):
        for s in ((0,) if k == 0 else (-1, 1)):
            x = xd + s * k * step
            x0, x1 = (x - 1.18) * 200, (x + 1.18) * 200
            y0, y1 = (y - 0.5) * 200, (y + 0.5) * 200
            ok = True
            for lay in ('metal2', 'via2'):
                for r in c.rects.get(lay, []):
                    if r[2] > x0 and r[0] < x1 and r[3] > y0 and r[1] < y1:
                        ok = False
                        break
                if not ok:
                    break
            if ok:
                for rx0, ry0, rx1, ry1 in CHILD_M2:
                    if rx1 > x0 / 200.0 and rx0 < x1 / 200.0 and ry1 > y0 / 200.0 and ry0 < y1 / 200.0:
                        ok = False
                        break
            if ok:
                return x
    return None


def split_m3_run(c, x0, x1, y, maxlen=8.0):
    """Split a long m3 run into short antenna planes bridged on m2."""
    import math
    n = max(1, int(math.ceil((x1 - x0) / maxlen)))
    step = (x1 - x0) / n
    breaks = []
    for i in range(1, n):
        xb = _m2_clear(c, x0 + i * step, y)
        if xb is None or not (x0 + 1.0 < xb < x1 - 1.0):
            continue
        if all(abs(xb - b) > 1.5 for b in breaks):
            breaks.append(xb)
    edges = [x0] + sorted(breaks) + [x1]
    for i in range(len(edges) - 1):
        a = edges[i] + (0.45 if i > 0 else 0.0)
        b = edges[i + 1] - (0.45 if i < len(edges) - 2 else 0.0)
        wire(c, 'metal3', (a, y), (b, y), width=0.6)
    for i in range(1, len(edges) - 1):
        xb = edges[i]
        via(c, xb - 0.65, y, 'metal2', 'metal3', enc=0.07)
        via(c, xb + 0.65, y, 'metal2', 'metal3', enc=0.07)
        wire(c, 'metal2', (xb - 0.65, y), (xb + 0.65, y))


def main():
    # slot placement of the actives (shelf pack): (cell, x, y)
    PLAN = [
        ('ldo_load_active', 0.0, 12.0),
        ('ldo_power_stage', 456.0, 12.0),
        ('ldo_error_amp_active', 876.0, 24.0),
        ('ldo_pgood', 0.0, 152.0),
        ('ldo_startup_active', 0.0, 187.0),
        ('ldo_softstart_active', 348.0, 187.0),
        ('ldo_bias', 744.0, 187.0),
    ]
    c = Canvas(library_dir=str(LAYOUT))
    c.use('ldo_caps', 'CAPS', 0.0, 0.0)
    maxx = maxy = 0.0
    print('active placement:')
    for cell, x, y in PLAN:
        x0, y0, x1, y1 = bbox(cell)
        dx, dy = x - x0, y - y0
        Lc, _, _ = parse_mag(str(LAYOUT / (cell + '.mag')))
        for r in Lc.get('metal2', []) + Lc.get('via2', []):
            CHILD_M2.append((r[0] / 200.0 + dx, r[1] / 200.0 + dy,
                             r[2] / 200.0 + dx, r[3] / 200.0 + dy))
        if cell == 'ldo_power_stage':
            # flatten so the internal DIS node is not promoted to a boundary pin
            c.flatten(cell, x - x0, y - y0)
        else:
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
        ('CCF',    (709.99, 314.55), (267.25, 248.10), 'm3', 330.0, 267.0),
        ('CGFF',   (1250.71, 280.41), (267.25, 252.10), 'm3', 326.0, 271.0),
        ('SWGC',   (1142.77, 190.40), (251.25, 260.10), 'm3', 338.0, 251.0),
        ('SWGCC',  (755.44, 295.60), (255.25, 256.10), 'm3', 342.0, 255.0),
        ('LOAD_IREF', (950.21, 295.60), (94.30, 134.40), 'm2', 346.0, 94.0),
        ('VREF_SS', (1134.08, 364.42), (356.20, 216.20), 'm2', 350.0, 356.0),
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
                min(px, rx) + 1, ty - 0.4, min(px, rx) + 3, ty + 0.4, net,
                port=net if net == 'IBIAS' else None)

    for spec in ROUTES:
        cap_route(*spec)

    # error-amp pins exit on the chip-bottom side: run m3 down the right
    # edge, along the channel under the (raised) error-amp cell, then up.
    # MC/MODEG exit on the error-amp's bottom edge.  Cross the chip on
    # m3 at y=380/376 (above every other m3 run), then descend on m2 in
    # the right-edge columns x=1225/1233 (right of pgood and error-amp),
    # and enter the pins from the bottom channel.
    for net, port, ay, xb, chan, edge, hy3 in (
            ('MC',    (744.54, 382.61), 24.2, 886.0, 4.0, 1225.0, 380.0),):
        px, py = port
        down_to(c, px, py, 'metal5', 'metal3')
        wire(c, 'metal3', (px, min(py, hy3)), (px, max(py, hy3)))
        wire(c, 'metal3', (min(px, edge), hy3), (max(px, edge), hy3))
        via(c, edge, hy3, 'metal2', 'metal3', enc=0.07)
        wire(c, 'metal2', (edge, hy3), (edge, chan))
        wire(c, 'metal2', (min(edge, xb), chan), (max(edge, xb), chan))
        wire(c, 'metal2', (xb, chan), (xb, ay))
        c.label('metal2', xb + 1, chan - 0.4, xb + 3, chan + 0.4, net)
    # The error-amp cell exposes two MC stubs: the labelled MC pin (lower,
    # y<=24.4) and the internal compensation node a_55000_8823# (upper,
    # y>=24.0).  Bridge both at the parent level.
    c.rect('metal2', 885.8, 23.6, 886.4, 24.6)

    # ---- VSS strap (pilot for the global network) ----------------------
    # bottom rail y=6, right-edge m2 riser x=1240, top segment y=270;
    # every VSS pin is escaped to one of those.
    def vss_pin(x, y):
        via(c, x, y, 'metal2', 'metal3', enc=0.07)

    def m2v(x, y0, y1):
        wire(c, 'metal2', (x, min(y0, y1)), (x, max(y0, y1)))

    # bottom pins -> y=6
    for x, y in ((1.0, 36.0), (848.0, 23.0), (917.0, 26.0)):
        vss_pin(x, y); m2v(x, y, 6.0)
        via(c, x, 6.0, 'metal2', 'metal3', enc=0.07)
    # pgood -> band y=145
    wire(c, 'metal3', (97.0, 154.0), (99.0, 154.0))
    vss_pin(97.0, 154.0); m2v(97.0, 154.0, 145.0)
    via(c, 97.0, 145.0, 'metal2', 'metal3', enc=0.07)
    # softstart VSS: its pin bar runs to x=690, so leave at x=705 and
    # rise to the y=230 stitch.  (x=601 crosses the cell's VREF_SS bar
    # at y=216.2 - that was a VREF_SS-to-VSS short.)
    wire(c, 'metal2', (601.0, 193.2), (705.0, 193.2))
    wire(c, 'metal2', (705.0, 193.2), (705.0, 230.0))
    via(c, 705.0, 230.0, 'metal2', 'metal3', enc=0.07)
    # bias VSS: its bottom m3 bar ends at x=795.6; extend it to x=797.5
    # and rise there (the x=795 riser crossed the cell's IBIAS pin bar).
    wire(c, 'metal3', (795.0, 187.3), (797.5, 187.3), width=0.6)
    via(c, 797.5, 187.3, 'metal2', 'metal3', enc=0.07)
    wire(c, 'metal2', (797.5, 187.3), (797.5, 210.0))
    via(c, 797.5, 210.0, 'metal2', 'metal3', enc=0.07)
    # startup -> top segment
    vss_pin(285.0, 244.0); m2v(285.0, 244.0, 270.0)
    via(c, 285.0, 270.0, 'metal2', 'metal3', enc=0.07)
    # horizontal stitches
    wire(c, 'metal3', (97.0, 145.0), (1236.0, 145.0), width=0.6)
    wire(c, 'metal3', (601.0, 230.0), (1062.0, 230.0), width=0.6)
    wire(c, 'metal3', (795.0, 210.0), (1062.0, 210.0), width=0.6)
    wire(c, 'metal3', (285.0, 270.0), (1236.0, 270.0), width=0.6)
    # risers at x=1062 joining 230/210 down to 145 (clear of MPPRE pads)
    via(c, 1062.0, 230.0, 'metal2', 'metal3', enc=0.07)
    m2v(1062.0, 230.0, 145.0)
    via(c, 1062.0, 145.0, 'metal2', 'metal3', enc=0.07)
    via(c, 1062.0, 210.0, 'metal2', 'metal3', enc=0.07)
    # right-edge riser and bottom rail
    via(c, 1236.0, 270.0, 'metal2', 'metal3', enc=0.07)
    m2v(1236.0, 270.0, 6.0)
    via(c, 1236.0, 6.0, 'metal2', 'metal3', enc=0.07)
    via(c, 1236.0, 145.0, 'metal2', 'metal3', enc=0.07)
    wire(c, 'metal3', (1.0, 6.0), (1236.0, 6.0), width=0.6)
    # tie the cap-side VSS rail (y=324) into the strap at x=1236
    vss_pin(1240.0, 324.0)
    via(c, 1236.0, 324.0, 'metal2', 'metal3', enc=0.07)
    m2v(1236.0, 324.0, 270.0)
    c.label('metal3', 600.0, 5.6, 602.0, 6.4, 'VSS', port='VSS')

    # ---- VIN strap -----------------------------------------------------
    for x, y in ((3.0, 38.0), (842.0, 43.0)):
        via(c, x, y, 'metal2', 'metal3', enc=0.07); m2v(x, y, 10.0)
        via(c, x, 10.0, 'metal2', 'metal3', enc=0.07)
    # error-amp VIN sits at x=917, same column as its VSS pin: jog to 921
    wire(c, 'metal3', (917.0, 28.0), (921.0, 28.0))
    via(c, 921.0, 28.0, 'metal2', 'metal3', enc=0.07)
    m2v(921.0, 28.0, 10.0)
    via(c, 921.0, 10.0, 'metal2', 'metal3', enc=0.07)
    # pgood VIN -> y=149 -> right riser
    via(c, 1.0, 152.0, 'metal2', 'metal3', enc=0.07); m2v(1.0, 152.0, 149.0)
    via(c, 1.0, 149.0, 'metal2', 'metal3', enc=0.07)
    wire(c, 'metal3', (1.0, 149.0), (1245.0, 149.0), width=0.6)
    via(c, 1245.0, 149.0, 'metal2', 'metal3', enc=0.07)
    # bias VIN -> y=186 -> right riser
    via(c, 745.0, 189.0, 'metal2', 'metal3', enc=0.07); m2v(745.0, 189.0, 204.0)
    via(c, 745.0, 204.0, 'metal2', 'metal3', enc=0.07)
    wire(c, 'metal3', (745.0, 204.0), (1245.0, 204.0), width=0.6)
    via(c, 1245.0, 204.0, 'metal2', 'metal3', enc=0.07)
    # cap VIN rail (y=320) into the riser
    wire(c, 'metal3', (1193.0, 320.0), (1245.0, 320.0), width=0.6)
    via(c, 1245.0, 320.0, 'metal2', 'metal3', enc=0.07)
    m2v(1245.0, 320.0, 10.0)
    via(c, 1245.0, 10.0, 'metal2', 'metal3', enc=0.07)
    wire(c, 'metal3', (3.0, 10.0), (1245.0, 10.0), width=0.6)
    c.label('metal3', 600.0, 9.6, 602.0, 10.4, 'VIN', port='VIN')

    # ---- VOUT strap ----------------------------------------------------
    # bottom rail y=2 (below VSS y=6 / VIN y=10), top segment y=274
    for x, y, ty in ((445.0, 12.0, 2.0), (864.0, 41.2, 2.0),
                     (215.0, 232.0, 274.0)):
        via(c, x, y, 'metal2', 'metal3', enc=0.07); m2v(x, y, ty)
        via(c, x, ty, 'metal2', 'metal3', enc=0.07)
    wire(c, 'metal3', (215.0, 274.0), (1235.0, 274.0), width=0.6)
    via(c, 1235.0, 274.0, 'metal2', 'metal3', enc=0.07)
    m2v(1235.0, 274.0, 2.0)
    via(c, 1235.0, 2.0, 'metal2', 'metal3', enc=0.07)
    wire(c, 'metal3', (445.0, 2.0), (1235.0, 2.0), width=0.6)
    # cap-side VOUT rail (single pad at 913,308) into the riser
    wire(c, 'metal3', (913.0, 308.0), (1235.0, 308.0), width=0.6)
    via(c, 1235.0, 308.0, 'metal2', 'metal3', enc=0.07)
    m2v(1235.0, 308.0, 274.0)
    c.label('metal3', 600.0, 1.6, 602.0, 2.4, 'VOUT', port='VOUT')

    # ---- GATE strap ----------------------------------------------------
    # right riser x=1220 (between the error-amp 1216 and MC 1225),
    # bottom rail y=8, mid stitches y=130 (power) and y=206 (bias)
    via(c, 456.0, 119.0, 'metal2', 'metal3', enc=0.07)
    m2v(456.0, 119.0, 130.0)
    via(c, 456.0, 130.0, 'metal2', 'metal3', enc=0.07)
    wire(c, 'metal3', (456.0, 130.0), (1218.0, 130.0), width=0.6)
    via(c, 876.0, 24.0, 'metal2', 'metal3', enc=0.07)
    m2v(876.0, 24.0, 8.0)
    via(c, 876.0, 8.0, 'metal2', 'metal3', enc=0.07)
    # second error-amp GATE pad: step on m3 away from the pad's m2 edge
    wire(c, 'metal3', (1030.0, 42.0), (1035.0, 42.0))
    via(c, 1035.0, 42.0, 'metal2', 'metal3', enc=0.07)
    m2v(1035.0, 42.0, 8.0)
    via(c, 1035.0, 8.0, 'metal2', 'metal3', enc=0.07)
    via(c, 779.0, 201.0, 'metal2', 'metal3', enc=0.07)
    m2v(779.0, 201.0, 208.0)
    via(c, 779.0, 208.0, 'metal2', 'metal3', enc=0.07)
    wire(c, 'metal3', (779.0, 208.0), (1218.0, 208.0), width=0.6)
    # right riser x=1218 from the cap rail down to the bottom rail
    via(c, 1218.0, 300.0, 'metal2', 'metal3', enc=0.07)
    m2v(1218.0, 300.0, 8.0)
    via(c, 1218.0, 130.0, 'metal2', 'metal3', enc=0.07)
    via(c, 1218.0, 208.0, 'metal2', 'metal3', enc=0.07)
    via(c, 1218.0, 8.0, 'metal2', 'metal3', enc=0.07)
    wire(c, 'metal3', (876.0, 8.0), (1218.0, 8.0), width=0.6)
    # cap GATE rail (1134,304) into the riser
    wire(c, 'metal3', (1134.0, 304.0), (1218.0, 304.0), width=0.6)
    wire(c, 'metal3', (1218.0, 300.0), (1218.0, 304.0), width=0.6)
    c.label('metal3', 1000.0, 7.6, 1002.0, 8.4, 'GATE')

    # ---- ENB strap (power escape raised to y=50, clear of VOUT) --------
    via(c, 848.65, 45.2, 'metal2', 'metal3', enc=0.07)
    wire(c, 'metal3', (849.0, 45.0), (849.0, 50.0), width=0.6)
    wire(c, 'metal3', (849.0, 50.0), (875.0, 50.0), width=0.6)
    via(c, 875.0, 50.0, 'metal2', 'metal3', enc=0.07)
    m2v(875.0, 50.0, 14.0); via(c, 875.0, 14.0, 'metal2', 'metal3', enc=0.07)
    via(c, 69.0, 172.0, 'metal2', 'metal3', enc=0.07)
    m2v(69.0, 172.0, 185.2); via(c, 69.0, 185.2, 'metal2', 'metal3', enc=0.07)
    for x, y in ((274.0, 200.0), (739.0, 213.0), (764.0, 201.0)):
        via(c, x, y, 'metal2', 'metal3', enc=0.07); m2v(x, y, 185.2)
        via(c, x, 185.2, 'metal2', 'metal3', enc=0.07)
    wire(c, 'metal3', (69.0, 185.2), (1230.0, 185.2), width=0.6)
    via(c, 1230.0, 185.2, 'metal2', 'metal3', enc=0.07)
    m2v(1230.0, 185.2, 14.0); via(c, 1230.0, 14.0, 'metal2', 'metal3', enc=0.07)
    wire(c, 'metal3', (875.0, 14.0), (1230.0, 14.0), width=0.6)
    c.label('metal3', 1000.0, 13.6, 1002.0, 14.4, 'ENB')

    # ---- PGOOD: load cell-edge pad at (452.3,66.8) ---------------------
    via(c, 452.3, 66.8, 'metal2', 'metal3', enc=0.07)
    m2v(452.3, 66.8, 16.8); via(c, 452.3, 16.8, 'metal2', 'metal3', enc=0.07)
    wire(c, 'metal3', (452.3, 16.8), (600.0, 16.8), width=0.6)
    c.label('metal3', 500.0, 16.4, 502.0, 17.2, 'PGOOD', port='PGOOD')

    # PGOOD join: bar -> y=169.18 -> x=1015 -> y=20 -> load rail
    c.rect('metal3', 100.0, 168.98, 120.0, 169.38)
    wire(c, 'metal3', (120.0, 169.18), (1015.0, 169.18), width=0.6)
    via(c, 1015.0, 169.18, 'metal2', 'metal3', enc=0.07)
    m2v(1015.0, 169.18, 20.0)
    via(c, 1015.0, 20.0, 'metal2', 'metal3', enc=0.07)
    wire(c, 'metal3', (452.3, 20.0), (1015.0, 20.0), width=0.6)
    wire(c, 'metal3', (452.3, 16.8), (452.3, 20.0), width=0.6)

    # MODEG now exits on the error-amp top edge at (896,132.0): cross on
    # m3 at y=376, descend on m2 at x=1010 (right of pgood), come back on
    # m3 at y=136 (between the error-amp top and pgood) to the pin.
    mpx, mpy = 871.33, 361.82
    max_, may = 896.0, 132.0   # error-amp at y=24
    down_to(c, mpx, mpy, 'metal5', 'metal3')
    wire(c, 'metal3', (mpx, mpy), (mpx, 376.0))
    wire(c, 'metal3', (min(mpx, 1007.0), 376.0), (max(mpx, 1007.0), 376.0))
    via(c, 1007.0, 376.0, 'metal2', 'metal3', enc=0.07)
    wire(c, 'metal2', (1007.0, 376.0), (1007.0, 136.0))
    via(c, 1007.0, 136.0, 'metal2', 'metal3', enc=0.07)
    wire(c, 'metal3', (max_, 136.0), (1007.0, 136.0))
    via(c, max_, 136.0, 'metal2', 'metal3', enc=0.07)
    wire(c, 'metal2', (max_, 136.0), (max_, 128.0))  # 4 um into the pin stub (pin y=132)

    # ---- VFB net --------------------------------------------------------
    # pgood VFB pin top (51.8,172.58) -> m3 y=174 channel -> right-edge
    # column x=1252 -> cap VFB rail y=312.  The error-amp VFB pin
    # (1001.65,107.2) taps the same column along y=107.2.  Every segment
    # was verified clear by occ.py before drawing.
    via(c, 51.8, 172.4, 'metal2', 'metal3', enc=0.07)
    wire(c, 'metal3', (51.8, 172.4), (51.8, 174.0), width=0.6)
    wire(c, 'metal3', (51.8, 174.0), (1249.0, 174.0), width=0.6)
    wire(c, 'metal3', (1001.65, 107.2), (1249.0, 107.2), width=0.6)
    via(c, 1249.0, 107.2, 'metal2', 'metal3', enc=0.07)
    wire(c, 'metal2', (1249.0, 107.2), (1249.0, 312.0))
    via(c, 1249.0, 174.0, 'metal2', 'metal3', enc=0.07)
    via(c, 1249.0, 312.0, 'metal2', 'metal3', enc=0.07)
    wire(c, 'metal3', (931.0, 312.0), (1249.0, 312.0), width=0.6)

    # ---- PB net ---------------------------------------------------------
    # pgood pin -> m3 y=178 -> m2 right-edge column x=1253 (crosses the
    # m3 rows above/below without vias) -> m3 y=202.5 -> bias PB pin;
    # the error-amp PB pin taps the column at y=97.2.
    via(c, 18.3, 172.4, 'metal2', 'metal3', enc=0.07)
    wire(c, 'metal3', (18.3, 172.4), (18.3, 178.0), width=0.6)
    wire(c, 'metal3', (18.3, 178.0), (1253.0, 178.0), width=0.6)
    via(c, 1253.0, 178.0, 'metal2', 'metal3', enc=0.07)
    wire(c, 'metal2', (1253.0, 97.2), (1253.0, 202.5))
    via(c, 1253.0, 97.2, 'metal2', 'metal3', enc=0.07)
    wire(c, 'metal3', (938.65, 97.2), (1253.0, 97.2), width=0.6)
    via(c, 1253.0, 202.5, 'metal2', 'metal3', enc=0.07)
    wire(c, 'metal3', (805.8, 202.5), (1253.0, 202.5), width=0.6)
    via(c, 805.8, 201.1, 'metal2', 'metal3', enc=0.07)
    wire(c, 'metal3', (805.8, 201.1), (805.8, 202.5), width=0.6)

    # ---- VREF net -------------------------------------------------------
    # pgood pin -> m2 jog to x=10 (left of the startup cell) -> m2 column
    # to the y=276 bus; softstart pin -> m2 riser at x=739.2; error-amp
    # pin's m2 column ends at y=86.87 -> m3 row to x=1257 -> m2 column up.
    wire(c, 'metal2', (8.3, 183.4), (10.0, 183.4))
    wire(c, 'metal2', (10.0, 183.4), (10.0, 276.0))
    via(c, 10.0, 276.0, 'metal2', 'metal3', enc=0.07)
    via(c, 739.2, 225.2, 'metal2', 'metal3', enc=0.07)
    wire(c, 'metal2', (739.2, 225.2), (739.2, 276.0))
    via(c, 739.2, 276.0, 'metal2', 'metal3', enc=0.07)
    wire(c, 'metal3', (10.0, 276.0), (739.2, 276.0), width=0.6)
    c.label('metal3', 600.0, 275.6, 602.0, 276.4, 'VREF', port='VREF')
    # The error-amp VREF input is the soft-start ramp (VREF_SS), not the
    # external VREF: tap the existing VREF_SS m3 track at y=350.
    via(c, 992.65, 86.87, 'metal2', 'metal3', enc=0.07)
    wire(c, 'metal3', (992.65, 86.87), (1257.0, 86.87), width=0.6)
    via(c, 1257.0, 86.87, 'metal2', 'metal3', enc=0.07)
    wire(c, 'metal2', (1257.0, 86.87), (1257.0, 350.0))
    via(c, 1257.0, 350.0, 'metal2', 'metal3', enc=0.07)
    wire(c, 'metal3', (1134.08, 350.0), (1257.0, 350.0), width=0.6)

    # ---- EN net ---------------------------------------------------------
    # pgood pin -> y=176 channel -> m2 column x=1222.5 (crosses the
    # VSS/VIN/VFB m3 rows) -> m3 y=111.2 -> power pin; bias branch at
    # x=741 (m2) up to y=202.3.
    wire(c, 'metal2', (92.8, 172.4), (92.8, 176.0))
    via(c, 92.8, 176.0, 'metal2', 'metal3', enc=0.07)
    wire(c, 'metal3', (92.8, 176.0), (1222.5, 176.0), width=0.6)
    via(c, 1222.5, 176.0, 'metal2', 'metal3', enc=0.07)
    wire(c, 'metal2', (1222.5, 111.2), (1222.5, 176.0))
    via(c, 1222.5, 111.2, 'metal2', 'metal3', enc=0.07)
    wire(c, 'metal3', (838.65, 111.2), (1222.5, 111.2), width=0.6)
    via(c, 838.65, 111.2, 'metal2', 'metal3', enc=0.07)
    via(c, 741.0, 176.0, 'metal2', 'metal3', enc=0.07)
    wire(c, 'metal2', (741.0, 176.0), (741.0, 202.3))
    via(c, 741.0, 202.3, 'metal2', 'metal3', enc=0.07)
    wire(c, 'metal3', (741.0, 202.3), (749.3, 202.3), width=0.6)
    wire(c, 'metal3', (749.3, 202.3), (749.3, 201.0), width=0.6)

    # ---- ENB: error-amp and power pins ----------------------------------
    wire(c, 'metal2', (929.65, 88.5), (929.65, 91.87))
    via(c, 929.65, 88.5, 'metal2', 'metal3', enc=0.07)
    wire(c, 'metal3', (929.65, 88.5), (1260.0, 88.5), width=0.6)
    via(c, 1260.0, 88.5, 'metal2', 'metal3', enc=0.07)
    wire(c, 'metal2', (1260.0, 88.5), (1260.0, 185.2))
    via(c, 1260.0, 185.2, 'metal2', 'metal3', enc=0.07)
    wire(c, 'metal3', (1230.0, 185.2), (1260.0, 185.2), width=0.6)

    # ---- IBIAS: external bias input, bias block only -------------------
    # (the load's IREF is its own mirror node with the CIREF cap; it must
    # not be tied to the external IBIAS pin)
    wire(c, 'metal2', (791.3, 201.3), (791.3, 204.8))
    c.label('metal2', 790.3, 204.4, 792.3, 205.2, 'IBIAS', port='IBIAS')

    # ---- STBY: bias and error-amp (load pin escape still open) ----------
    via(c, 771.8, 201.1, 'metal2', 'metal3', enc=0.07)
    wire(c, 'metal2', (771.8, 201.1), (771.8, 205.5))
    via(c, 771.8, 205.5, 'metal2', 'metal3', enc=0.07)
    wire(c, 'metal3', (771.8, 205.5), (1264.0, 205.5), width=0.6)
    via(c, 1264.0, 205.5, 'metal2', 'metal3', enc=0.07)
    wire(c, 'metal2', (1264.0, 134.5), (1264.0, 205.5))
    via(c, 1264.0, 134.5, 'metal2', 'metal3', enc=0.07)
    wire(c, 'metal3', (1200.2, 134.5), (1264.0, 134.5), width=0.6)
    via(c, 1200.2, 134.5, 'metal2', 'metal3', enc=0.07)
    wire(c, 'metal2', (1200.2, 121.4), (1200.2, 134.5))
    c.label('metal3', 600.0, 134.1, 602.0, 134.9, 'STBY', port='STBY')
    c.label('metal3', 600.0, 175.6, 602.0, 176.4, 'EN', port='EN')

    # VLOAD tied to VREF (drawn before the LDENB split so its m2 is avoided)
    wire(c, 'metal2', (102.1, 74.37), (102.1, 80.2))
    via(c, 102.1, 80.2, 'metal2', 'metal3', enc=0.07)
    wire(c, 'metal3', (102.1, 80.2), (455.0, 80.2), width=0.6)

    # ---- load-side taps: STBY / LDENB / VLOAD ---------------------------
    # The load's STBY/LDENB tracks and VLOAD bus are m3 inside the cell.
    # Lift them on m2 (clear columns at x=453/454/455), run above the
    # local x=125 wall to the right edge, then up to the y=134..138 band.
    via(c, 75.3, 55.8, 'metal2', 'metal3', enc=0.07)
    wire(c, 'metal2', (75.3, 55.8), (75.3, 76.2))
    via(c, 75.3, 76.2, 'metal2', 'metal3', enc=0.07)
    wire(c, 'metal3', (75.3, 76.2), (453.0, 76.2), width=0.6)
    via(c, 453.0, 76.2, 'metal2', 'metal3', enc=0.07)
    wire(c, 'metal2', (453.0, 76.2), (453.0, 134.5))
    via(c, 453.0, 134.5, 'metal2', 'metal3', enc=0.07)
    wire(c, 'metal3', (453.0, 134.5), (1200.2, 134.5), width=0.6)

    via(c, 77.3, 56.8, 'metal2', 'metal3', enc=0.07)
    wire(c, 'metal2', (77.3, 56.8), (77.3, 78.2))
    via(c, 77.3, 78.2, 'metal2', 'metal3', enc=0.07)
    wire(c, 'metal3', (77.3, 78.2), (454.0, 78.2), width=0.6)
    via(c, 454.0, 78.2, 'metal2', 'metal3', enc=0.07)
    wire(c, 'metal2', (454.0, 78.2), (454.0, 136.5))
    via(c, 454.0, 136.5, 'metal2', 'metal3', enc=0.07)
    wire(c, 'metal3', (454.0, 136.5), (740.0, 136.5), width=0.6)
    c.label('metal3', 600.0, 136.1, 602.0, 136.9, 'LDENB', port='LDENB')
    # antenna diode on LDENB: non-fet diffusion tiedown (tech: alldiffnonfet)
    c.rect('pwell', 592.0, 122.0, 612.0, 140.0)
    c.rect('pdiode', 594.0, 124.0, 610.0, 138.0)
    c.rect('pdiodec', 595.0, 125.0, 609.0, 137.0)
    c.rect('metal1', 594.2, 124.2, 609.8, 137.8)
    via(c, 602.0, 130.0, 'metal1', 'metal2')
    wire(c, 'metal2', (602.0, 130.0), (602.0, 136.5))
    via(c, 602.0, 136.5, 'metal2', 'metal3', enc=0.07)


    # VLOAD is tied to VREF (README).  The bus is the m3 at y=72.3; one
    # of its m2 fingers at x=102.1 is extended up and across to the
    # VREF bus at y=276 (via x=742, right of the softstart cell).
    via(c, 455.0, 80.2, 'metal2', 'metal3', enc=0.07)
    wire(c, 'metal2', (455.0, 80.2), (455.0, 138.5))
    via(c, 455.0, 138.5, 'metal2', 'metal3', enc=0.07)
    wire(c, 'metal3', (455.0, 138.5), (742.0, 138.5), width=0.6)
    via(c, 742.0, 138.5, 'metal2', 'metal3', enc=0.07)
    wire(c, 'metal2', (742.0, 138.5), (742.0, 276.0))
    via(c, 742.0, 276.0, 'metal2', 'metal3', enc=0.07)
    wire(c, 'metal3', (739.2, 276.0), (742.0, 276.0), width=0.6)

    # ---- remaining cap terminals onto net rails -------------------------
    RAILS = {'GATE': 304.0, 'VOUT': 308.0, 'VFB': 312.0,
             'VIN': 320.0, 'VSS': 324.0}
    TERMS = [
        ('VIN',  (904.75, 298.60), None), ('VIN',  (1193.49, 193.40), None),
        ('VSS',  (1099.52, 298.60), None), ('VSS',  (1250.71, 367.42), 1249.4),
        ('VSS',  (847.16, 369.62), None), ('VSS',  (902.96, 364.82), None),
        ('GATE', (1134.08, 277.41), None), ('GATE', (786.57, 385.61), None),
        ('VOUT', (913.26, 334.10), None), ('VFB', (931.03, 337.10), None),
    ]
    rail_x = {}
    for net, (px, py), xo in TERMS:
        ty = RAILS[net]
        x = xo if xo else px
        down_to(c, px, py, 'metal5', 'metal3')
        via(c, px, py, 'metal2', 'metal3', enc=0.07)
        if abs(x - px) > 0.01:
            wire(c, 'metal3', (min(px, x), py), (max(px, x), py))
            via(c, x, py, 'metal2', 'metal3', enc=0.07)
        wire(c, 'metal2', (x, py), (x, ty))
        via(c, x, ty, 'metal2', 'metal3', enc=0.07)
        rail_x.setdefault(net, []).append(x)
    for net, y in RAILS.items():
        xs = rail_x[net]
        wire(c, 'metal3', (min(xs), y), (max(xs), y), width=0.5)
        c.label('metal3', min(xs) - 1, y - 0.4, min(xs) + 1, y + 0.4, net,
                port=net if net in ('VOUT', 'VIN', 'VSS') else None)
    # COMP2 and PREG are internal cap-only nets: bring them to the top
    # edge for observation, but do not make them chip pins.
    for net, (px, py) in (('COMP2', (44.11, 311.55)),
                          ('PREG', (813.13, 366.62))):
        down_to(c, px, py, 'metal5', 'metal3')
        via(c, px, py, 'metal2', 'metal3', enc=0.07)
        wire(c, 'metal2', (px, py), (px, 392.0))
        c.label('metal2', px - 1.0, 391.0, px + 1.0, 392.0, net)

    # ---- top-level discretes: feedback divider + output bleed ----------
    # RTOP/RBOT in the bottom channel between the VOUT/VSS/VIN rails;
    # RBLEED in the free top band y=282..302.  (The zero/preload devices
    # follow in the same cell once these are verified.)
    c.flatten('ppolyf_u_3k_rtop', 400.0, 4.0, rot=90)
    c.flatten('ppolyf_u_3k_rbot', 600.0, 8.0, rot=90)
    # VFB midpoint: tie both left pads, then an m3 row at y=4 to the
    # existing VFB column at x=1249 (extended down to the channel).
    via(c, 199.735, 4.0, 'metal1', 'metal2')
    via(c, 199.735, 8.0, 'metal1', 'metal2')
    wire(c, 'metal2', (199.735, 4.0), (199.735, 8.0))
    via(c, 199.735, 4.0, 'metal2', 'metal3', enc=0.07)
    wire(c, 'metal3', (199.735, 4.0), (1249.0, 4.0), width=0.6)
    via(c, 1249.0, 4.0, 'metal2', 'metal3', enc=0.07)
    wire(c, 'metal2', (1249.0, 4.0), (1249.0, 107.2))
    # RTOP -> VOUT rail y=2
    via(c, 600.265, 4.0, 'metal1', 'metal2')
    wire(c, 'metal2', (600.265, 4.0), (600.265, 2.0))
    via(c, 600.265, 2.0, 'metal2', 'metal3', enc=0.07)
    # RBOT -> VSS rail y=6
    via(c, 1000.265, 8.0, 'metal1', 'metal2')
    wire(c, 'metal2', (1000.265, 8.0), (1000.265, 6.0))
    via(c, 1000.265, 6.0, 'metal2', 'metal3', enc=0.07)

    # RBLEED (pplus_u W=0.5 L=863.541) in the free top band.
    # The gencell end metal is two tiny strips; extend it over the body
    # and via1 there (the left end is otherwise boxed by the guard ring).
    c.flatten('pplus_u_rbleed', 541.0, 292.0, rot=90)
    c.rect('metal1', 108.60, 291.40, 110.20, 292.60)
    c.rect('metal1', 971.80, 291.40, 973.40, 292.60)
    via(c, 109.80, 292.0, 'metal1', 'metal2')
    via(c, 972.20, 292.0, 'metal1', 'metal2')
    # left end -> VSS segment y=270
    wire(c, 'metal2', (109.80, 292.0), (109.80, 279.0))
    via(c, 109.80, 279.0, 'metal2', 'metal3', enc=0.07)
    wire(c, 'metal3', (109.80, 279.0), (980.0, 279.0), width=0.6)
    via(c, 980.0, 279.0, 'metal2', 'metal3', enc=0.07)
    wire(c, 'metal2', (980.0, 279.0), (980.0, 270.0))
    via(c, 980.0, 270.0, 'metal2', 'metal3', enc=0.07)
    # right end -> VOUT rail y=308
    wire(c, 'metal2', (972.20, 292.0), (972.20, 308.0))
    via(c, 972.20, 308.0, 'metal2', 'metal3', enc=0.07)
    # body (n-well ring) -> VIN cap riser at x=1193.49
    via(c, 500.0, 290.86, 'metal1', 'metal2')
    wire(c, 'metal2', (500.0, 290.86), (500.0, 280.5))
    via(c, 500.0, 280.5, 'metal2', 'metal3', enc=0.07)
    wire(c, 'metal3', (500.0, 280.5), (1193.49, 280.5), width=0.6)
    via(c, 1193.49, 280.5, 'metal2', 'metal3', enc=0.07)

    # ---- compensation zero: RZB (nplus) and RZERO (ppolyf) --------------
    c.flatten('nplus_u_rzb', 1100.0, 292.0, rot=90)
    c.rect('metal1', 1009.50, 291.40, 1011.50, 292.60)
    c.rect('metal1', 1188.50, 291.40, 1190.50, 292.60)
    via(c, 1011.00, 292.0, 'metal1', 'metal2')
    via(c, 1189.00, 292.0, 'metal1', 'metal2')
    c.flatten('ppolyf_u_3k_rzero', 1222.0, 292.0, rot=90)
    via(c, 1210.7, 292.0, 'metal1', 'metal2')
    via(c, 1233.3, 292.0, 'metal1', 'metal2')
    # COMP between the RZB right end and the RZERO left end
    # (m3 across the VIN cap riser at x=1193.49)
    via(c, 1189.0, 292.0, 'metal2', 'metal3', enc=0.07)
    via(c, 1210.7, 292.0, 'metal2', 'metal3', enc=0.07)
    wire(c, 'metal3', (1189.0, 292.0), (1210.7, 292.0), width=0.6)
    # GATE: RZERO right end up to the GATE rail (extended to x=1233.3)
    wire(c, 'metal2', (1233.3, 292.0), (1233.3, 304.0))
    via(c, 1233.3, 304.0, 'metal2', 'metal3', enc=0.07)
    wire(c, 'metal3', (1218.0, 304.0), (1233.3, 304.0), width=0.6)
    # COMP2: RZB left end up to y=305.5, across to the CC cap top pad
    wire(c, 'metal2', (1011.0, 292.0), (1011.0, 305.5))
    via(c, 1011.0, 305.5, 'metal2', 'metal3', enc=0.07)
    wire(c, 'metal3', (44.11, 305.5), (1011.0, 305.5), width=0.6)
    wire(c, 'metal3', (44.11, 305.5), (44.11, 311.55), width=0.6)
    # RZB body (p-well ring) -> VSS
    via(c, 1100.0, 290.87, 'metal1', 'metal2')
    wire(c, 'metal2', (1100.0, 290.87), (1100.0, 279.0))
    via(c, 1100.0, 279.0, 'metal2', 'metal3', enc=0.07)
    wire(c, 'metal3', (980.0, 279.0), (1100.0, 279.0), width=0.6)

    # ---- MSWZ: pfet array 16 x W=50 L=0.5 (zero switch) ----------------
    # clean bay above pgood, left of the preload; bottom bus clear of ENB y=185.2
    c.flatten('arr_p50_l05_n16', 970.0, 221.0)
    # gate -> STBY row (the array gate pad is already m2)
    wire(c, 'metal2', (969.45, 247.0), (969.45, 205.5))
    via(c, 969.45, 205.5, 'metal2', 'metal3', enc=0.07)
    # bulk ring + source bus (y=191.2) -> COMP; riser clears RBLEED end
    c.rect('metal3', 968.4, 190.95, 969.2, 191.75)
    via(c, 968.7, 247.6, 'metal1', 'metal2')
    wire(c, 'metal2', (968.7, 247.6), (968.7, 191.2))
    via(c, 968.7, 191.2, 'metal2', 'metal3', enc=0.07)
    wire(c, 'metal2', (968.7, 191.2), (968.7, 290.0))
    wire(c, 'metal2', (968.7, 290.0), (975.0, 290.0))
    wire(c, 'metal2', (975.0, 290.0), (975.0, 292.0))
    via(c, 975.0, 292.0, 'metal2', 'metal3', enc=0.07)
    wire(c, 'metal3', (975.0, 292.0), (1189.0, 292.0), width=0.6)
    # drain bus (y=192.4) -> COMP2; extend the bus right, riser at 989
    c.rect('metal3', 988.40, 192.15, 989.60, 192.95)
    via(c, 989.0, 192.4, 'metal2', 'metal3', enc=0.07)
    wire(c, 'metal2', (989.0, 192.4), (989.0, 305.5))
    via(c, 989.0, 305.5, 'metal2', 'metal3', enc=0.07)

    # ---- preload (flattened 260x90 cell) at (1008,185) ---------------
    c.flatten('ldo_preload', 1000.0, 185.0)
    # PREG pad (1030,275) -> right of MPPRE -> parent PREG row y=187.5
    wire(c, 'metal2', (1030.0, 274.0), (1058.0, 274.0))
    wire(c, 'metal2', (1058.0, 274.0), (1058.0, 187.5))
    via(c, 1058.0, 187.5, 'metal2', 'metal3', enc=0.07)
    wire(c, 'metal3', (813.13, 187.5), (1058.0, 187.5), width=0.6)
    wire(c, 'metal2', (813.13, 366.62), (813.13, 187.5))
    via(c, 813.13, 187.5, 'metal2', 'metal3', enc=0.07)
    # VOUT pad -> VOUT segment y=274
    via(c, 1070.0, 274.0, 'metal2', 'metal3', enc=0.07)
    # VSS pad vertical -> VSS segment y=270
    via(c, 1110.0, 270.0, 'metal2', 'metal3', enc=0.07)
    # STBY pad (1200,275) -> STBY row y=205.5
    wire(c, 'metal2', (1200.0, 275.0), (1200.0, 205.5))
    via(c, 1200.0, 205.5, 'metal2', 'metal3', enc=0.07)

    # VSS antenna nwell tie (kept inside ldo_top so the cell-local
    # KLayout antenna check sees the nwell area on VSS).
    c.rect('nwell', 1176.4, 21.0, 1179.4, 24.0)
    c.rect('ndiff', 1177.5, 22.1, 1178.3, 22.9)
    c.rect('ndiffc', 1177.6, 22.2, 1178.2, 22.8)
    c.rect('metal1', 1177.3, 21.9, 1178.5, 23.1)
    via(c, 1177.9, 22.5, 'metal1', 'metal2')
    wire(c, 'metal2', (1177.9, 22.5), (1177.9, 6.0))
    via(c, 1177.9, 6.0, 'metal2', 'metal3', enc=0.07)

    # Fill a same-net metal3 notch on the flattened power-stage VSS bus.
    # Two adjacent landing fingers leave a 0.105 um gap (M3.2a); both
    # touch the same bus, so bridging the gap changes no connectivity.
    c.rect('metal3', 847.60, 15.60, 848.55, 16.14)

    cx0, cy0, cx1, cy1 = bbox('ldo_caps')
    print(f'actives extend to {maxx:.1f} x {maxy:.1f} um')
    print(f'ldo_caps bbox {cx1-cx0:.2f} x {cy1-cy0:.2f} um at ({cx0:.2f},{cy0:.2f})')
    print(f'union bbox {max(maxx,cx1-cx0):.1f} x {max(maxy,cy1-cy0):.1f} um')
    assert maxx <= 1274.27 and maxy <= 412.71, 'actives exceed the slot'
    c.write(str(LAYOUT / 'ldo_top.mag'))
    print('wrote layout/ldo_top.mag')


if __name__ == '__main__':
    main()
