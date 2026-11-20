#!/usr/bin/env python3
import sys
from pathlib import Path
sys.path.insert(0, str(Path(__file__).resolve().parent))
from magcanvas import Canvas
from build_softstart import wire, via
LAYOUT = Path(__file__).resolve().parents[1] / 'layout'
c = Canvas(library_dir=str(LAYOUT))
# single row of four RPRE halves
for cx in (90.0, 142.0, 194.0, 246.0):
    c.flatten('ppolyf_u_3k_rpre_50', cx, 100.0)
c.flatten('arr_p50_l05_n30', 10.0, 20.0)
c.flatten('pfet_03v3_w10_l1', 250.0, 20.0)
c.flatten('ppolyf_u_3k_rpre_d', 130.0, 155.0, rot=90)

# PRE: MPPRE drain -> y=40 row -> four bottom pads (65.61)
c.rect('metal3', 9.0, -8.85, 50.2, -8.05)
via(c, 50.0, -8.6, 'metal2', 'metal3', enc=0.07)
wire(c, 'metal2', (50.0, -8.6), (50.0, 40.0))
via(c, 50.0, 40.0, 'metal2', 'metal3', enc=0.07)
wire(c, 'metal3', (10.0, 40.0), (246.0, 40.0), width=0.6)
for cx in (90.0, 142.0, 194.0, 246.0):
    via(c, cx, 65.61, 'metal1', 'metal2')
    wire(c, 'metal2', (cx, 65.61), (cx, 40.0))
    via(c, cx, 40.0, 'metal2', 'metal3', enc=0.07)
wire(c, 'metal2', (20.0, 40.0), (20.0, 160.0))
via(c, 20.0, 40.0, 'metal2', 'metal3', enc=0.07)
c.label('metal2', 19.0, 159.6, 21.0, 160.4, 'PRE', port='PRE')

# VOUT: source bus + bulk
c.rect('metal3', 9.0, -7.65, 100.2, -6.85)
via(c, 26.7, 46.6, 'metal1', 'metal2')
wire(c, 'metal2', (26.7, 46.6), (26.7, -7.4))
via(c, 26.7, -7.4, 'metal2', 'metal3', enc=0.07)
via(c, 100.0, -7.4, 'metal2', 'metal3', enc=0.07)
wire(c, 'metal2', (100.0, -7.4), (100.0, 160.0))
c.label('metal2', 99.0, 159.6, 101.0, 160.4, 'VOUT', port='VOUT')

# PREG: gate, MPDIO D/G, RPRE_D right
via(c, 9.45, 45.87, 'metal2', 'metal3', enc=0.07)
wire(c, 'metal2', (9.45, 45.87), (9.45, 55.0))
via(c, 9.45, 55.0, 'metal2', 'metal3', enc=0.07)
wire(c, 'metal3', (9.45, 55.0), (258.935, 55.0), width=0.6)
wire(c, 'metal2', (60.0, 55.0), (60.0, 160.0))
via(c, 60.0, 55.0, 'metal2', 'metal3', enc=0.07)
c.label('metal2', 59.0, 159.6, 61.0, 160.4, 'PREG', port='PREG')
via(c, 252.715, 25.89, 'metal1', 'metal2')
wire(c, 'metal2', (252.715, 25.89), (252.715, 26.71))
wire(c, 'metal2', (252.715, 26.71), (250.0, 26.71))
wire(c, 'metal2', (250.0, 26.71), (250.0, 55.0))
via(c, 250.0, 55.0, 'metal2', 'metal3', enc=0.07)
via(c, 258.935, 155.0, 'metal1', 'metal2')
wire(c, 'metal2', (258.935, 155.0), (258.935, 55.0))
via(c, 258.935, 55.0, 'metal2', 'metal3', enc=0.07)

# VSS: four top pads (134.39) -> y=145 row; RPRE_D left
wire(c, 'metal3', (1.065, 145.0), (250.0, 145.0), width=0.6)
for cx in (90.0, 142.0, 194.0, 246.0):
    via(c, cx, 134.39, 'metal1', 'metal2')
    wire(c, 'metal2', (cx, 134.39), (cx, 145.0))
    via(c, cx, 145.0, 'metal2', 'metal3', enc=0.07)
via(c, 1.065, 155.0, 'metal1', 'metal2')
wire(c, 'metal2', (1.065, 155.0), (1.065, 145.0))
via(c, 1.065, 145.0, 'metal2', 'metal3', enc=0.07)
wire(c, 'metal2', (140.0, 145.0), (140.0, 160.0))
via(c, 140.0, 145.0, 'metal2', 'metal3', enc=0.07)
c.label('metal2', 139.0, 159.6, 141.0, 160.4, 'VSS', port='VSS')

# STBY: MPDIO R straight up at x=252.7
via(c, 247.285, 25.89, 'metal1', 'metal2')
wire(c, 'metal2', (247.285, 25.89), (240.0, 25.89))
wire(c, 'metal2', (240.0, 25.89), (240.0, 160.0))
c.label('metal2', 239.0, 159.6, 241.0, 160.4, 'STBY', port='STBY')
# VIN: MPDIO B -> x=230 up
via(c, 248.055, 14.78, 'metal1', 'metal2')
wire(c, 'metal2', (248.055, 14.78), (248.055, 10.0))
wire(c, 'metal2', (248.055, 10.0), (230.0, 10.0))
wire(c, 'metal2', (230.0, 10.0), (230.0, 160.0))
c.label('metal2', 229.0, 159.6, 231.0, 160.4, 'VIN', port='VIN')

# substrate tap (free area left of the RPRE row)
c.rect('pwell', 34.0, 114.0, 46.0, 126.0)
c.rect('psubdiff', 35.0, 115.0, 45.0, 125.0)
c.rect('psubdiffcont', 36.0, 116.0, 44.0, 124.0)
c.rect('metal1', 35.5, 115.5, 44.5, 124.5)
via(c, 40.0, 120.0, 'metal1', 'metal2')
wire(c, 'metal2', (40.0, 120.0), (40.0, 145.0))
via(c, 40.0, 145.0, 'metal2', 'metal3', enc=0.07)

c.write(str(LAYOUT / 'ldo_preload.mag'))
print('wrote single-row compact ldo_preload')
