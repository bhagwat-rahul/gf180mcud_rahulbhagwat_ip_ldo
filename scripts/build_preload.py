#!/usr/bin/env python3
import sys
from pathlib import Path
sys.path.insert(0, str(Path(__file__).resolve().parent))
from magcanvas import Canvas
from build_softstart import wire, via
LAYOUT = Path(__file__).resolve().parents[1] / 'layout'
c = Canvas(library_dir=str(LAYOUT))

# RPRE row (four 50-wide halves) at y=40, MPPRE beside it at (10,35)
for cx in (84.0, 136.0, 188.0, 240.0):
    c.flatten('ppolyf_u_3k_rpre_50', cx, 40.0)
c.flatten('arr_p50_l05_n30', 10.0, 35.0)
c.flatten('pfet_03v3_w10_l1', 53.0, 67.0)
c.flatten('ppolyf_u_3k_rpre_d', 130.0, 88.0, rot=90)

# PRE: drain bus -> row y=12 -> four bottom pads (5.61)
c.rect('metal3', 9.0, 6.15, 50.2, 6.65)
via(c, 50.0, 6.4, 'metal2', 'metal3', enc=0.07)
wire(c, 'metal2', (50.0, 6.4), (50.0, 12.0))
via(c, 50.0, 12.0, 'metal2', 'metal3', enc=0.07)
wire(c, 'metal3', (10.0, 12.0), (246.0, 12.0), width=0.6)
for cx in (84.0, 136.0, 188.0, 240.0):
    via(c, cx, 5.61, 'metal1', 'metal2')
    wire(c, 'metal2', (cx, 5.61), (cx, 12.0))
    via(c, cx, 12.0, 'metal2', 'metal3', enc=0.07)
wire(c, 'metal2', (20.0, 12.0), (20.0, 90.0))
via(c, 20.0, 12.0, 'metal2', 'metal3', enc=0.07)
c.label('metal2', 19.0, 89.6, 21.0, 90.4, 'PRE', port='PRE')

# VOUT: source bus + bulk, pad x=70
c.rect('metal3', 9.0, 4.95, 70.2, 5.75)
via(c, 26.7, 61.6, 'metal1', 'metal2')
wire(c, 'metal2', (26.7, 61.6), (26.7, 5.2))
via(c, 26.7, 5.2, 'metal2', 'metal3', enc=0.07)
via(c, 70.0, 5.2, 'metal2', 'metal3', enc=0.07)
wire(c, 'metal2', (70.0, 5.2), (70.0, 90.0))
c.label('metal2', 69.0, 89.6, 71.0, 90.4, 'VOUT', port='VOUT')

# PREG: gate, MPDIO D+G, RPRE_D right; row y=28
via(c, 9.45, 60.87, 'metal2', 'metal3', enc=0.07)
wire(c, 'metal2', (9.45, 60.87), (9.45, 28.0))
via(c, 9.45, 28.0, 'metal2', 'metal3', enc=0.07)
wire(c, 'metal3', (9.45, 28.0), (258.935, 28.0), width=0.6)
wire(c, 'metal2', (30.0, 28.0), (30.0, 90.0))
via(c, 30.0, 28.0, 'metal2', 'metal3', enc=0.07)
c.label('metal2', 29.0, 89.6, 31.0, 90.4, 'PREG', port='PREG')
# MPDIO: R (drain) tied to G = PREG; L (source) = STBY
via(c, 55.715, 72.89, 'metal1', 'metal2')
wire(c, 'metal2', (55.715, 72.89), (55.715, 73.71))
wire(c, 'metal2', (55.715, 73.71), (53.0, 73.71))
wire(c, 'metal2', (53.0, 73.71), (53.0, 28.0))
via(c, 53.0, 28.0, 'metal2', 'metal3', enc=0.07)
# RPRE_D PREG end
via(c, 258.935, 88.0, 'metal1', 'metal2')
wire(c, 'metal2', (258.935, 88.0), (258.935, 28.0))
via(c, 258.935, 28.0, 'metal2', 'metal3', enc=0.07)

# VSS: four top pads (74.39) -> row y=60; RPRE_D left
wire(c, 'metal3', (1.065, 60.0), (250.0, 60.0), width=0.6)
for cx in (84.0, 136.0, 188.0, 240.0):
    via(c, cx, 74.39, 'metal1', 'metal2')
    wire(c, 'metal2', (cx, 74.39), (cx, 60.0))
    via(c, cx, 60.0, 'metal2', 'metal3', enc=0.07)
via(c, 1.065, 88.0, 'metal1', 'metal2')
wire(c, 'metal2', (1.065, 88.0), (1.065, 60.0))
via(c, 1.065, 60.0, 'metal2', 'metal3', enc=0.07)
wire(c, 'metal2', (110.0, 60.0), (110.0, 90.0))
via(c, 110.0, 60.0, 'metal2', 'metal3', enc=0.07)
c.label('metal2', 109.0, 89.6, 111.0, 90.4, 'VSS', port='VSS')

# STBY: MPDIO L -> m3 row y=73 -> pad x=200
via(c, 50.285, 72.89, 'metal1', 'metal2')
via(c, 50.285, 72.89, 'metal2', 'metal3', enc=0.07)
wire(c, 'metal3', (50.285, 72.89), (200.0, 72.89), width=0.6)
via(c, 200.0, 72.89, 'metal2', 'metal3', enc=0.07)
wire(c, 'metal2', (200.0, 72.89), (200.0, 90.0))
c.label('metal2', 199.0, 89.6, 201.0, 90.4, 'STBY', port='STBY')

# VIN: MPDIO B -> m3 row y=19 -> pad x=220
via(c, 51.055, 61.78, 'metal1', 'metal2')
wire(c, 'metal2', (51.055, 61.78), (51.055, 19.0))
via(c, 51.055, 19.0, 'metal2', 'metal3', enc=0.07)
wire(c, 'metal3', (51.055, 19.0), (220.0, 19.0), width=0.6)
via(c, 220.0, 19.0, 'metal2', 'metal3', enc=0.07)
wire(c, 'metal2', (220.0, 19.0), (220.0, 90.0))
c.label('metal2', 219.0, 89.6, 221.0, 90.4, 'VIN', port='VIN')

# substrate tap (standalone LVS): p-well tied to the VSS row
c.rect('pwell', 57.0, 76.0, 64.0, 84.0)
c.rect('psubdiff', 58.0, 77.0, 63.0, 83.0)
c.rect('psubdiffcont', 58.5, 77.5, 62.5, 82.5)
c.rect('metal1', 58.2, 77.2, 62.8, 82.8)
via(c, 60.0, 80.0, 'metal1', 'metal2')
wire(c, 'metal2', (60.0, 80.0), (60.0, 60.0))
via(c, 60.0, 60.0, 'metal2', 'metal3', enc=0.07)

c.write(str(LAYOUT / 'ldo_preload.mag'))
print('wrote 260x90 ldo_preload')
