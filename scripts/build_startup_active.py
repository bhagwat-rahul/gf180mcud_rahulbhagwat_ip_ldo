#!/usr/bin/env python3
"""Build layout/ldo_startup_active.mag -- the startup block's m1-m3 content.

The four MIM arrays (CC, CGF, CSWGC, CSWGCC) move to the chip-level cap
overlay (`ldo_caps`), so this cell keeps only the three switched pfet
arrays, the nfet, the five poly resistors and their routing.  Cap nets
end at labelled m3 ports:

    CCF     (CC bottom)      CGFF  (CGF bottom)
    SWGC    (CSWGC top)      SWGCC (CSWGCC top)

Topology (from the clean ldo_startup extraction):
    MPCC   CCF  - VOUT, gate SWGCC   (10 fingers)
    MPCG   CGFF - VOUT, gate SWGC    (4 fingers)
    MNBLD  BLD  - VSS,  gate BLED
    R1 VSS-BLED, R2 SWGCC-ENB, R3 SWGC-ENB, R4 SWGCC-BLED, R5 BLD-VOUT
"""
import sys
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parent))
from magcanvas import Canvas
from build_bias import wire, via

ROOT = Path(__file__).resolve().parents[1]
LAYOUT = ROOT / 'layout'


def m12(c, x, y):
    via(c, x, y, 'metal1', 'metal2', enc=0.07)


def m23(c, x, y):
    via(c, x, y, 'metal2', 'metal3', enc=0.07)


def main():
    c = Canvas(library_dir=str(LAYOUT))

    # ---- resistors (horizontal) -------------------------------------
    c.flatten('ppolyf_u_3k_rswgc', 130.0, 0.0, rot=90)     # R1 SWGC-VSS
    c.flatten('ppolyf_u_3k_rswgc', 130.0, 8.0, rot=90)     # R2 SWGCC-ENB
    c.flatten('ppolyf_u_3k_rswgc', 130.0, 16.0, rot=90)    # R3 SWGC-ENB
    c.flatten('ppolyf_u_3k_rbledpd1', 33.0, 26.0, rot=90)  # R4 SWGCC-SWGC
    c.flatten('ppolyf_u_rbld', 100.0, 36.0, rot=90)        # R5 BLD-VOUT

    # ---- switches ----------------------------------------------------
    c.flatten('amp_p50_l028_n10', 290.0, 60.0)   # MPCC
    c.flatten('amp_p50_l028_n4', 305.0, 60.0)    # MPCG
    c.flatten('amp_n10_l05', 320.0, 60.0)        # MNBLD

    # ---- resistor pad escapes (m1 out, then m2 up) -------------------
    def escape_left(x, y, xd, yt):
        wire(c, 'metal1', (x, y), (xd, y))
        m12(c, xd, y)
        wire(c, 'metal2', (xd, y), (xd, yt))
        m23(c, xd, yt)

    def escape_right(x, y, xd, yt):
        escape_left(x, y, xd, yt)

    escape_left(0.6, 0.0, -6.0, 52.0)      # R1.A BLED
    escape_left(0.6, 8.0, -10.0, 68.0)     # R2.A SWGCC
    escape_left(0.6, 16.0, -14.0, 72.0)    # R3.A SWGC
    escape_right(259.4, 0.0, 266.0, 56.0)  # R1.B VSS
    # R2.B / R3.B are both ENB: one m2 vertical ties them
    m12(c, 259.4, 8.0)
    m12(c, 259.4, 16.0)
    wire(c, 'metal2', (259.4, 8.0), (259.4, 16.0))
    c.label('metal2', 258.8, 11.6, 260.0, 12.4, 'ENB', port='ENB')
    escape_left(0.6, 26.0, -2.0, 68.0)     # R4.A SWGCC
    escape_right(65.4, 26.0, 65.4, 52.0)   # R4.B BLED
    escape_right(71.15, 36.0, 71.15, 44.0)  # R5.A VOUT
    escape_right(128.85, 36.0, 128.85, 48.0)  # R5.B BLD

    # ---- horizontal m3 tracks ---------------------------------------
    def track(net, y, x0, x1, lx=None):
        wire(c, 'metal3', (x0, y), (x1, y), width=0.5)
        if lx is not None:
            c.label('metal3', lx, y - 0.4, lx + 2.0, y + 0.4, net, port=net)

    track('VOUT', 44.0, 71.15, 312.0, 200.0)
    track('BLD', 48.0, 128.85, 326.0, 200.0)
    track('BLED', 52.0, -6.0, 317.5, 10.0)
    track('VSS', 56.0, 266.0, 330.0, 270.0)
    track('CCF', 60.0, 250.0, 280.0, 252.0)
    track('CGFF', 64.0, 250.0, 315.0, 252.0)
    track('SWGCC', 68.0, -10.0, 312.0, 240.0)
    track('SWGC', 72.0, -14.0, 326.0, 236.0)

    # ---- switch gate / S-D connections -------------------------------
    # gate pads are metal2 at (cell_x-0.55, cell_y+25.87); go up over the
    # cell, cross on metal3 at y=90, come down outside the array
    # MPCC gate SWGCC: x=289.45 -> left to 282 -> SWGCC track y=68
    wire(c, 'metal2', (289.45, 85.87), (289.45, 90.0))
    m23(c, 289.45, 90.0)
    wire(c, 'metal3', (282.0, 90.0), (289.45, 90.0))
    m23(c, 282.0, 90.0)
    wire(c, 'metal2', (282.0, 90.0), (282.0, 68.0))
    m23(c, 282.0, 68.0)
    # MPCG gate SWGC: x=304.45 -> right to 312 -> SWGC track y=72
    wire(c, 'metal2', (304.45, 85.87), (304.45, 90.0))
    m23(c, 304.45, 90.0)
    wire(c, 'metal3', (304.45, 90.0), (312.0, 90.0))
    m23(c, 312.0, 90.0)
    wire(c, 'metal2', (312.0, 90.0), (312.0, 72.0))
    m23(c, 312.0, 72.0)
    # MNBLD gate BLED: left outside the cell, down to y=52
    wire(c, 'metal2', (319.45, 65.87), (317.0, 65.87))
    wire(c, 'metal2', (317.0, 65.87), (317.0, 52.0))
    m23(c, 317.0, 52.0)
    # VOUT source buses (y=31.65): bridge MPCC/MPCG and go right to 312
    wire(c, 'metal3', (289.05, 31.65), (312.0, 31.65))
    m23(c, 312.0, 31.65)
    wire(c, 'metal2', (312.0, 31.65), (312.0, 44.0))
    m23(c, 312.0, 44.0)
    # CCF drain bus (y=30.45): left to 280, up to y=60
    wire(c, 'metal3', (280.0, 30.45), (289.05, 30.45))
    m23(c, 280.0, 30.45)
    wire(c, 'metal2', (280.0, 30.45), (280.0, 60.0))
    m23(c, 280.0, 60.0)
    # CGFF drain bus (y=30.45): right to 315, up to y=64
    wire(c, 'metal3', (309.0, 30.45), (315.0, 30.45))
    m23(c, 315.0, 30.45)
    wire(c, 'metal2', (315.0, 30.45), (315.0, 64.0))
    m23(c, 315.0, 64.0)
    # BLD drain bus (y=50.45): right to 326, down to y=48
    wire(c, 'metal3', (321.45, 50.45), (326.0, 50.45))
    m23(c, 326.0, 50.45)
    wire(c, 'metal2', (326.0, 50.45), (326.0, 48.0))
    m23(c, 326.0, 48.0)
    # VSS source bus (y=51.65): right to 330, up to y=56
    wire(c, 'metal3', (321.45, 51.65), (330.0, 51.65))
    m23(c, 330.0, 51.65)
    wire(c, 'metal2', (330.0, 51.65), (330.0, 56.0))
    m23(c, 330.0, 56.0)

    # ---- nfet p-substrate ring tied to VSS -----------------------------
    wire(c, 'metal1', (313.0, 66.6), (318.6, 66.6))
    m12(c, 313.0, 66.6)
    wire(c, 'metal2', (313.0, 66.6), (313.0, 56.0))
    m23(c, 313.0, 56.0)

    # ---- pfet bulk rings -> VOUT -------------------------------------
    for x in (288.55, 303.55):
        c.rect('metal1', x - 0.3, 59.6, x + 0.3, 60.4)
        m12(c, x, 60.0)
        m23(c, x, 60.0)
        wire(c, 'metal2', (x, 60.0), (x, 44.0))
        m23(c, x, 44.0)

    c.write(str(LAYOUT / 'ldo_startup_active.mag'))
    print('wrote layout/ldo_startup_active.mag')


if __name__ == '__main__':
    main()
