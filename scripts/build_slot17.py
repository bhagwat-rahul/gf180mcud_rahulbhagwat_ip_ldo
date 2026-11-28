#!/usr/bin/env python3
"""Assemble slot_17: harness wrapper + narrowed ldo_top + pin breakout.

Reads the harness wrapper view (copied read-only into layout/) and places
ldo_top at (4.6,2.0).  The LDO is 1265.7 um wide, so it ends at x=1270.3,
inside the wrapper's usable width (4.6..1271.9).

Every breakout starts on the LDO pin's own rail and ends on the wrapper
pad's actual layer.  The wrapper's power pads (vdd_3v3 / vss_3v3) are
metal5; the signal pads are metal3.

Pin map (LDO -> slot):
  VOUT -> s17_an[0] (left, m3)       m3 y4 -> m2 x3.9 -> m3 pad
  VIN  -> vdd_3v3  (right, m5)       m3 y12 -> x1256 -> m5 y73.4
  VSS  -> vss_3v3  (right, m5)       m3 y8  -> x1268 -> m5 y128.4
  PGOOD-> dig_out[0](right, m3)      m3 y22 -> m2 x1264 -> m3 y150.5
  EN   -> dig_in[0] (right, m3)      via2 from m2 rail x1227.1 -> m3 y158.385
  STBY -> dig_in[4] (right, m3)      via2 from m2 rail x1268.6 -> m3 y160.695
  LDENB-> dig_in[8] (right, m3)      m3 y139 -> m5 x1270 -> m3 y163
  VREF -> analog_bus0 (right, m3)    m3 y278 -> x1269.5 -> y204.8
  IBIAS-> ibias0    (right, m3)      via2 from m2 rail y199.1 -> x1270 -> pad
"""
import os
import sys
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parent))
from magcanvas import Canvas
from build_softstart import wire, via

LAYOUT = Path(__file__).resolve().parents[1] / 'layout'

DX, DY = 4.6, 2.0          # ldo_top placement in the slot
ENC = 0.07


def stack(c, x, y, top, bottom):
    """Via stack with explicit enclosure on every cut."""
    order = ['metal1', 'metal2', 'metal3', 'metal4', 'metal5']
    i, j = order.index(bottom), order.index(top)
    while i < j:
        via(c, x, y, order[i], order[i + 1], enc=ENC)
        i += 1


def main():
    c = Canvas(library_dir=str(LAYOUT))
    if os.environ.get('NO_WRAPPER') != '1':
        c.use('slot17_wrapper', 'W', 0.0, 0.0)
    c.use('ldo_top', 'L', DX, DY)

    # ---------------- VOUT -> s17_an[0] (left edge, m3) ----------------
    wire(c, 'metal3', (3.9, 4.0), (455.0, 4.0), width=0.6)   # on the rail
    via(c, 3.9, 4.0, 'metal2', 'metal3', enc=ENC)
    wire(c, 'metal2', (3.9, 4.0), (3.9, 198.0), width=0.4)
    via(c, 3.9, 198.0, 'metal2', 'metal3', enc=ENC)

    # ---------------- VIN -> vdd_3v3 (right, metal5) ----------------
    wire(c, 'metal3', (1242.0, 12.0), (1256.0, 12.0), width=0.6)
    wire(c, 'metal3', (1256.0, 12.0), (1256.0, 73.4), width=0.6)
    stack(c, 1256.0, 73.4, 'metal5', 'metal3')
    wire(c, 'metal5', (1256.0, 73.4), (1273.5, 73.4), width=0.6)

    # ---------------- VSS -> vss_3v3 (right, metal5) ----------------
    wire(c, 'metal3', (1238.0, 8.0), (1268.0, 8.0), width=0.6)
    wire(c, 'metal3', (1268.0, 8.0), (1268.0, 128.4), width=0.6)
    stack(c, 1268.0, 128.4, 'metal5', 'metal3')
    wire(c, 'metal5', (1268.0, 128.4), (1273.5, 128.4), width=0.6)

    # ---------------- PGOOD -> dig_out[0] (right, m3) ----------------
    wire(c, 'metal3', (1012.0, 22.0), (1252.5, 22.0), width=0.6)
    via(c, 1251.5, 22.0, 'metal2', 'metal3', enc=ENC)
    wire(c, 'metal2', (1251.5, 22.0), (1251.5, 150.5), width=0.4)
    
    via(c, 1251.5, 150.5, 'metal2', 'metal3', enc=ENC)
    wire(c, 'metal3', (1251.5, 150.5), (1273.5, 150.5), width=0.29)

    # ---------------- EN -> dig_in[0] (right, m3) ----------------
    # EN pin is the metal2 rail at x=1227.1.
    via(c, 1227.1, 158.385, 'metal2', 'metal3', enc=ENC)
    wire(c, 'metal3', (1227.1, 158.385), (1273.5, 158.385), width=0.29)

    # ---------------- STBY -> dig_in[4] (right, m3) ----------------
    # STBY pin is the metal2 rail at x=1268.6.
    via(c, 1268.6, 160.695, 'metal2', 'metal3', enc=ENC)
    wire(c, 'metal3', (1268.6, 160.695), (1273.5, 160.695), width=0.29)

    # ---------------- LDENB -> dig_in[8] (right, m3) ----------------
    # Pin rail ends at x=744.9, y=138.5.  Run just above it (y=139.0),
    # then cross the EN branch on metal5 at x=1270.
    wire(c, 'metal3', (744.7, 138.5), (744.7, 139.0), width=0.6)
    wire(c, 'metal3', (744.5, 139.0), (1270.0, 139.0), width=0.6)
    stack(c, 1270.0, 139.0, 'metal5', 'metal3')
    wire(c, 'metal5', (1270.0, 139.0), (1270.0, 163.0), width=0.6)
    stack(c, 1270.0, 163.0, 'metal5', 'metal3')
    wire(c, 'metal3', (1270.0, 163.0), (1273.5, 163.0), width=0.29)

    # ---------------- VREF -> analog_bus0 (right, m3) ----------------
    wire(c, 'metal3', (740.0, 278.0), (1269.5, 278.0), width=0.6)
    wire(c, 'metal3', (1269.5, 278.0), (1269.5, 204.8), width=0.6)
    wire(c, 'metal3', (1269.5, 204.8), (1273.5, 204.8), width=0.6)

    # ---------------- IBIAS -> ibias0 (right, m3) ----------------
    # IBIAS pin is metal2; its rail is at y=198.9..199.3.  Drop to the
    # clear m3 channel at y=199.1, then run to the right edge.
    via(c, 795.7, 199.1, 'metal2', 'metal3', enc=ENC)
    wire(c, 'metal3', (795.7, 199.1), (795.7, 196.5), width=0.6)
    wire(c, 'metal3', (795.7, 196.5), (1270.0, 196.5), width=0.6)
    wire(c, 'metal3', (1270.0, 196.5), (1270.0, 181.65), width=0.6)
    wire(c, 'metal3', (1270.0, 181.65), (1273.5, 181.65), width=0.6)


    # ---------------- antenna diodes ----------------
    # Same pdiode/pdiodec pattern the LDO already uses on LDENB.
    def antenna_diode(x0, y0):
        # Nwell tie: the KLayout antenna deck credits area(nwell) to the
        # net when an n+ tap connects the well to that net.
        c.rect('nwell', x0, y0, x0 + 3.0, y0 + 3.0)
        c.rect('ndiff', x0 + 1.1, y0 + 1.1, x0 + 1.9, y0 + 1.9)
        c.rect('ndiffc', x0 + 1.2, y0 + 1.2, x0 + 1.8, y0 + 1.8)
        c.rect('metal1', x0 + 0.9, y0 + 0.9, x0 + 2.1, y0 + 2.1)
        via(c, x0 + 1.5, y0 + 1.5, 'metal1', 'metal2')
        return x0 + 1.5, y0 + 1.5

    # PGOOD
    x, y = antenna_diode(458.0, 23.0)
    wire(c, 'metal2', (x, y), (x, 22.0), width=0.4)
    via(c, x, 22.0, 'metal2', 'metal3', enc=ENC)
    # LDENB
    x, y = antenna_diode(901.0, 152.0)
    wire(c, 'metal2', (x, y), (x, 139.0), width=0.4)
    via(c, x, 139.0, 'metal2', 'metal3', enc=ENC)

    # ---------------- top-level port labels (for LVS) ----------------
    def port(layer, x, y, name):
        c.label(layer, x - 0.5, y - 0.5, x + 0.5, y + 0.5, name, port=name)

    port('metal3', 100.0, 4.0, 'VOUT')
    port('metal3', 600.0, 12.0, 'VIN')
    port('metal3', 600.0, 8.0, 'VSS')
    port('metal3', 600.0, 22.0, 'PGOOD')
    port('metal2', 1227.1, 150.0, 'EN')
    port('metal2', 1268.6, 150.0, 'STBY')
    port('metal3', 600.0, 138.5, 'LDENB')
    port('metal3', 700.0, 278.0, 'VREF')
    port('metal2', 795.7, 199.1, 'IBIAS')

    c.write(str(LAYOUT / 'slot_17.mag'))
    print('wrote layout/slot_17.mag')


if __name__ == '__main__':
    main()
