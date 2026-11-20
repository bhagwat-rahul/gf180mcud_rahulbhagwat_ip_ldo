#!/usr/bin/env python3
"""One validated m2/m3 occupancy checker for ldo_top routing.

Flattens ldo_top (all levels) into absolute-um rectangles and answers
axis-aligned clearance queries with a halo.  Self-tests against points
whose state is known from the extraction:
  - y=6   x=600  -> blocked (VSS bottom rail is m3)
  - x=0   y=200  -> blocked (left-edge VSS escape)
  - y=266 x=700  -> clear  (top band above the actives)
  - x=1100 y=200 -> clear  (right-middle column)
"""
import sys
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parent))
from magcanvas import parse_mag

ROOT = Path(__file__).resolve().parents[1]
K = 1.0 / 200.0


def build(cell='ldo_top'):
    sh = []

    def add(c, tf):
        a, b, cc, d, e, f = tf
        layers, uses, _ = parse_mag(ROOT / 'layout' / f'{c}.mag')
        for layer in ('metal2', 'metal3', 'via2', 'via3', 'metal1', 'polysilicon', 'ndiff', 'pdiff', 'psubdiff', 'nsubdiff'):
            for r in layers.get(layer, []):
                xs = [a * r[0] + b * r[1] + cc, a * r[2] + b * r[1] + cc,
                      a * r[0] + b * r[3] + cc, a * r[2] + b * r[3] + cc]
                ys = [d * r[0] + e * r[1] + f, d * r[2] + e * r[1] + f,
                      d * r[0] + e * r[3] + f, d * r[2] + e * r[3] + f]
                sh.append((layer, min(xs) * K, min(ys) * K,
                           max(xs) * K, max(ys) * K))
        for name, (ga, gb, gc, gd, ge, gf), bb in uses:
            add(name, (a * ga + b * gd, a * gb + b * ge, a * gc + b * gf + cc,
                       d * ga + e * gd, d * gb + e * ge, d * gc + e * gf + f))

    add(cell, (1, 0, 0, 0, 1, 0))
    return sh


def hits(sh, layer, x0, y0, x1, y1, halo=0.5):
    want = {layer, 'via2'}
    return [s for s in sh if s[0] in want and
            s[1] - halo < x1 and x0 < s[3] + halo and
            s[2] - halo < y1 and y0 < s[4] + halo]


def main():
    sh = build()
    print(f'shapes: {len(sh)}')
    # self-tests
    t = [
        ('metal3', 599, 5, 601, 7, True, 'VSS bottom rail y=6'),
        ('metal2', 0.9, 19, 1.1, 21, True, 'left VSS escape x=1,y=20'),
        ('metal3', 699, 265, 701, 267, False, 'top band y=266'),
        ('metal2', 1099, 199, 1101, 201, False, 'column x=1100'),
    ]
    ok = True
    for layer, x0, y0, x1, y1, expect, name in t:
        got = bool(hits(sh, layer, x0, y0, x1, y1))
        flag = 'OK ' if got == expect else 'BAD'
        ok &= got == expect
        print(f'  {flag} {name:24s} expect={expect} got={got}')
    print('self-test', 'PASS' if ok else 'FAIL')
    if not ok:
        return
    print('--- vertical columns clear from both pads to y=266 ---')
    for x in range(452, 1260, 2):
        if not hits(sh, 'metal2', x - 0.2, 66.8, x + 0.2, 266) and \
           not hits(sh, 'metal2', x - 0.2, 179.2, x + 0.2, 266):
            print(f'  x={x}')
    print('--- horizontal rows clear 452..1250 ---')
    for y in range(180, 300):
        if not hits(sh, 'metal3', 452, y - 0.2, 1250, y + 0.2):
            print(f'  y={y}')
    print('--- rows clear 1003..1250 (pgood pad reach) ---')
    for y in range(160, 200):
        if not hits(sh, 'metal3', 1003, y - 0.2, 1250, y + 0.2):
            print(f'  y={y}')


if __name__ == '__main__':
    main()
