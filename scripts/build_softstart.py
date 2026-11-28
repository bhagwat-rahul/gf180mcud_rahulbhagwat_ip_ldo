#!/usr/bin/env python3
"""Build layout/ldo_softstart.mag: RSS + CSS + MNRESET, fully routed.

CSS is now a single dense bank (2 x 70.713 um tiles, 20.036 pF -- the
same capacitance the 40 x 20x12.2 array had) placed over the poly
resistor.  The bank is m4/m5 only, so the resistor and the m1-m3 routing
run underneath; the two cap ports leave through the bank's left edge and
drop to m2 outside the bottom plate (MIMTM.10).
"""
import os
import sys
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parent))
from magcanvas import Canvas

ROOT = Path(__file__).resolve().parents[1]
ACTIVE = os.environ.get('LDO_ACTIVE') == '1'
LAYOUT = ROOT / 'layout'

VIA_ORDER = ['metal5', 'metal4', 'metal3', 'metal2', 'metal1']
VIA_NAME = {('metal4', 'metal5'): 'via4', ('metal3', 'metal4'): 'via3',
            ('metal2', 'metal3'): 'via2', ('metal1', 'metal2'): 'via1'}


def wire(c, layer, a, b, width=0.4):
    (x0, y0), (x1, y1) = a, b
    h = width / 2.0
    if y0 == y1:
        c.rect(layer, min(x0, x1) - h, y0 - h, max(x0, x1) + h, y0 + h)
    elif x0 == x1:
        c.rect(layer, x0 - h, min(y0, y1) - h, x0 + h, max(y0, y1) + h)
    else:
        raise ValueError('wire must be Manhattan')


def via(c, x, y, lower, upper, size=0.30, enc=0.05):
    s, e = size / 2.0, enc
    c.rect(lower, x - s - e, y - s - e, x + s + e, y + s + e)
    c.rect(upper, x - s - e, y - s - e, x + s + e, y + s + e)
    c.rect(VIA_NAME[(lower, upper)], x - s, y - s, x + s, y + s)


def down_to(c, x, y, top, bottom):
    i = VIA_ORDER.index(top)
    j = VIA_ORDER.index(bottom)
    while i < j:
        c.rect(VIA_ORDER[i], x - 0.21, y - 0.21, x + 0.21, y + 0.21)
        c.rect(VIA_ORDER[i + 1], x - 0.21, y - 0.21, x + 0.21, y + 0.21)
        c.rect(VIA_NAME[(VIA_ORDER[i + 1], VIA_ORDER[i])],
               x - 0.15, y - 0.15, x + 0.15, y + 0.15)
        i += 1


def main():
    c = Canvas(library_dir=str(LAYOUT))

    # ---- CSS bank at (0,-30): ports TOP (-6,9.76), BOT (-6,-69.76) ----
    if not ACTIVE:
        c.use('cap_bank_CSS', 'C1', 0.0, -30.0)

    # ---- RSS: horizontal at y=0, pads at 20.2 and 278.6 ----
    c.use('ppolyf_u_3k_rss', 'R1', 149.4, 0.0, rot=90)
    # ---- MNRESET at (300,0) ----
    c.use('nfet_03v3_w2_l05_wide', 'M1', 300.0, 0.0)

    # ---- cap top -> VREF_SS: leave the bank left edge, drop outside m4 ----
    if not ACTIVE:
        wire(c, 'metal5', (-6.0, 9.76), (-6.0, 15.0), width=0.8)
        wire(c, 'metal5', (-6.0, 15.0), (-44.0, 15.0), width=0.8)
        down_to(c, -44.0, 15.0, 'metal5', 'metal2')
    wire(c, 'metal2', (-44.0, 15.0), (20.0, 15.0))
    if ACTIVE:
        c.label('metal2', -45.0, 14.6, -43.0, 15.4, 'VREF_SS', port='VREF_SS')
    wire(c, 'metal2', (20.0, 15.0), (20.0, 4.0))
    via(c, 20.0, 4.0, 'metal1', 'metal2')
    wire(c, 'metal1', (20.0, 4.0), (20.0, 0.0))
    # RSS pad1 is at (20.2,0): extend the m1 pad
    c.rect('metal1', 19.6, -0.4, 20.8, 0.4)
    # drain of MNRESET
    wire(c, 'metal2', (20.0, 15.0), (302.4, 15.0))
    wire(c, 'metal2', (302.4, 15.0), (302.4, 1.7))
    via(c, 302.4, 1.7, 'metal1', 'metal2')
    c.label('metal2', 120.0, 14.6, 122.0, 15.4, 'VREF_SS', port='VREF_SS')

    # ---- cap bottom -> VSS: below the bank, then around its left edge ----
    if not ACTIVE:
        wire(c, 'metal5', (-6.0, -69.76), (-6.0, -75.0), width=0.8)
        wire(c, 'metal5', (-6.0, -75.0), (-52.0, -75.0), width=0.8)
        down_to(c, -52.0, -75.0, 'metal5', 'metal2')
    wire(c, 'metal2', (-52.0, -75.0), (-52.0, -8.0)) if not ACTIVE else None
    wire(c, 'metal2', (-52.0, -8.0), (290.0, -8.0))
    wire(c, 'metal2', (290.0, -8.0), (290.0, -4.5))
    wire(c, 'metal2', (290.0, -4.5), (298.75, -4.5))
    wire(c, 'metal2', (297.6, -4.5), (297.6, 1.7))
    via(c, 297.6, 1.7, 'metal1', 'metal2')
    # bulk (same VSS net, tie from below)
    wire(c, 'metal2', (298.75, -4.5), (298.75, -1.1))
    via(c, 298.75, -1.1, 'metal1', 'metal2')
    c.label('metal2', 200.0, -8.4, 202.0, -7.6, 'VSS', port='VSS')

    # ---- VREF: RSS pad 2 ----
    wire(c, 'metal1', (278.6, 0.0), (278.6, -14.0))
    via(c, 278.6, -14.0, 'metal1', 'metal2')
    wire(c, 'metal2', (278.6, -14.0), (330.0, -14.0))
    wire(c, 'metal2', (330.0, -14.0), (330.0, 24.0))
    via(c, 330.0, 24.0, 'metal2', 'metal3')
    wire(c, 'metal3', (330.0, 24.0), (340.0, 24.0))
    c.label('metal3', 338.0, 23.6, 340.0, 24.4, 'VREF', port='VREF')

    # ---- ENB: MNRESET gate ----
    wire(c, 'metal2', (300.0, 2.25), (300.0, 12.0))
    via(c, 300.0, 12.0, 'metal2', 'metal3')
    wire(c, 'metal3', (300.0, 12.0), (340.0, 12.0))
    c.label('metal3', 338.0, 11.6, 340.0, 12.4, 'ENB', port='ENB')

    name = 'ldo_softstart_active.mag' if ACTIVE else 'ldo_softstart.mag'
    c.write(str(LAYOUT / name))
    print('wrote layout/' + name)


if __name__ == '__main__':
    main()
