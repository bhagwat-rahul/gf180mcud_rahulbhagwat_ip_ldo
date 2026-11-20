#!/usr/bin/env python3
import sys
from pathlib import Path
sys.path.insert(0, str(Path(__file__).resolve().parent))
from magcanvas import Canvas
from build_softstart import wire, via

LAYOUT = Path(__file__).resolve().parents[1] / 'layout'
c = Canvas(library_dir=str(LAYOUT))

# devices
c.flatten('arr_p50_l05_n30', 100.0, 100.0)          # MPPRE
for cx in (170.0, 222.0, 274.0, 326.0):
    c.flatten('ppolyf_u_3k_rpre_50', cx, 200.0)      # RPRE x4
c.flatten('pfet_03v3_w10_l1', 420.0, 200.0)          # MPDIO
c.flatten('ppolyf_u_3k_rpre_d', 250.0, 300.0, rot=90)

# PRE: MPPRE drain bus -> row y=180 -> four RPRE bottom pads
c.rect('metal3', 99.0, 69.95, 140.2, 70.75)          # extend drain bus
via(c, 140.0, 70.2, 'metal2', 'metal3', enc=0.07)
wire(c, 'metal2', (140.0, 70.2), (140.0, 180.0))
via(c, 140.0, 180.0, 'metal2', 'metal3', enc=0.07)
wire(c, 'metal3', (140.0, 180.0), (350.0, 180.0), width=0.6)
for cx in (170.0, 222.0, 274.0, 326.0):
    via(c, cx, 165.61, 'metal1', 'metal2')
    wire(c, 'metal2', (cx, 165.61), (cx, 180.0))
    via(c, cx, 180.0, 'metal2', 'metal3', enc=0.07)
c.label('metal3', 142.0, 179.6, 144.0, 180.4, 'PRE', port='PRE')

# VOUT: source bus + bulk ring
c.rect('metal3', 80.0, 71.15, 99.2, 71.95)
via(c, 116.0, 126.6, 'metal1', 'metal2')
wire(c, 'metal2', (116.0, 126.6), (116.0, 71.4))
via(c, 116.0, 71.4, 'metal2', 'metal3', enc=0.07)
c.label('metal3', 81.0, 71.0, 83.0, 71.8, 'VOUT', port='VOUT')

# PREG: MPPRE gate, MPDIO D/G, RPRE_D right end
via(c, 99.45, 125.87, 'metal2', 'metal3', enc=0.07)
wire(c, 'metal3', (99.45, 125.87), (99.45, 140.0), width=0.6)
wire(c, 'metal3', (99.45, 140.0), (420.0, 140.0), width=0.6)
# MPDIO diode D+G
via(c, 417.285, 205.89, 'metal1', 'metal2')
via(c, 417.285, 205.89, 'metal2', 'metal3', enc=0.07)
via(c, 420.0, 206.71, 'metal2', 'metal3', enc=0.07)
wire(c, 'metal3', (417.285, 205.89), (420.0, 205.89), width=0.4)
wire(c, 'metal3', (420.0, 205.89), (420.0, 206.71), width=0.4)
wire(c, 'metal2', (420.0, 206.71), (420.0, 140.0))
via(c, 420.0, 140.0, 'metal2', 'metal3', enc=0.07)
# RPRE_D PREG end
via(c, 378.94, 300.0, 'metal1', 'metal2')
wire(c, 'metal2', (378.94, 300.0), (378.94, 140.0))
via(c, 378.94, 140.0, 'metal2', 'metal3', enc=0.07)
c.label('metal3', 100.45, 139.6, 102.45, 140.4, 'PREG', port='PREG')

# VSS: four RPRE top pads + RPRE_D left end
wire(c, 'metal3', (120.0, 250.0), (350.0, 250.0), width=0.6)
for cx in (170.0, 222.0, 274.0, 326.0):
    via(c, cx, 234.39, 'metal1', 'metal2')
    wire(c, 'metal2', (cx, 234.39), (cx, 250.0))
    via(c, cx, 250.0, 'metal2', 'metal3', enc=0.07)
via(c, 121.06, 300.0, 'metal1', 'metal2')
wire(c, 'metal2', (121.06, 300.0), (121.06, 250.0))
via(c, 121.06, 250.0, 'metal2', 'metal3', enc=0.07)
c.label('metal3', 130.0, 249.6, 132.0, 250.4, 'VSS', port='VSS')

# STBY / VIN
via(c, 422.715, 205.89, 'metal1', 'metal2')
wire(c, 'metal2', (422.715, 205.89), (422.715, 215.0))
c.label('metal2', 421.7, 214.6, 423.7, 215.4, 'STBY', port='STBY')
via(c, 418.055, 194.78, 'metal1', 'metal2')
wire(c, 'metal2', (418.055, 194.78), (418.055, 180.0))
wire(c, 'metal2', (418.055, 180.0), (410.0, 180.0))
c.label('metal2', 409.0, 179.6, 411.0, 180.4, 'VIN', port='VIN')

# substrate tap so the p-substrate extracts as VSS, not VSUBS
c.rect('pwell', 100.0, 260.0, 112.0, 272.0)
c.rect('psubdiff', 101.0, 261.0, 111.0, 271.0)
c.rect('psubdiffcont', 102.0, 262.0, 110.0, 270.0)
c.rect('metal1', 101.5, 261.5, 110.5, 270.5)
via(c, 106.0, 266.0, 'metal1', 'metal2')
wire(c, 'metal2', (106.0, 266.0), (106.0, 250.0))
via(c, 106.0, 250.0, 'metal2', 'metal3', enc=0.07)
wire(c, 'metal3', (100.0, 250.0), (120.0, 250.0), width=0.6)

c.write(str(LAYOUT / 'ldo_preload.mag'))
print('wrote layout/ldo_preload.mag')
