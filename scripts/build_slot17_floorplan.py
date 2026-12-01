#!/usr/bin/env python3
"""Provisional slot17 floorplan: wrapper + ldo_top inventory + comment boxes."""
import shutil
import sys
from pathlib import Path

ROOT = Path(__file__).resolve().parents[1]
sys.path.insert(0, str(ROOT / 'scripts'))
from magcanvas import Canvas  # noqa: E402

MANUAL = ROOT / 'manual-layout'
WRAPPER = ROOT / 'layout/slot17_wrapper.mag'

# Core (non-cap) provisional boxes, micrometres. Caps are expected to overlap
# these blocks, so the cap banks are not included in these sizes.
# name, x, y, w, h, measured non-cap child area (um2)
# Signal-flow placement:
#   VOUT pad is LEFT; VIN/VSS/VREF/IBIAS/digital pads are RIGHT.
#   Power stage sits between the right-side VIN and left-side VOUT.
#   Load sits next to VOUT; error amp/startup near the pass gate + VFB.
#   Bias/softstart sit near the right-side VIN/VREF/EN.
BOXES = [
    ('ldo_power_stage', 400.0, 10.0, 450.0, 65.0, 21696),
    ('ldo_pgood', 860.0, 100.0, 160.0, 55.0, 3162),
    ('ldo_bias', 1030.0, 10.0, 70.0, 20.0, 315),
    ('ldo_softstart', 1110.0, 10.0, 80.0, 40.0, 293),
    ('ldo_load', 10.0, 100.0, 450.0, 70.0, 21417),
    ('ldo_error_amp', 470.0, 100.0, 220.0, 60.0, 4734),
    ('ldo_startup', 700.0, 100.0, 150.0, 60.0, 2189),
]


def main():
    if not (MANUAL / 'slot17_wrapper.mag').is_file():
        shutil.copy(WRAPPER, MANUAL / 'slot17_wrapper.mag')

    c = Canvas(library_dir=str(MANUAL))
    c.use('slot17_wrapper', 'W', 0.0, 0.0)
    # Editable inventory placed outside the slot for reference/review.
    c.use('ldo_top', 'L', 1300.0, 0.0)

    for name, x, y, w, h, area in BOXES:
        c.rect('comment', x, y, x + w, y + h)
        c.label('comment', x + 2, y + h - 10, x + w - 2, y + h - 2,
                name, size=500)
        c.label('comment', x + 2, y + 2, x + w - 2, y + 10,
                f'{w:.0f} x {h:.0f} um target, {area/1000:.1f}k um2 core',
                size=300)

    c.label('comment', 520, 170, 1240, 185,
            'CAP OVERLAY REGION (m4/m5 over m1-m3)', size=450)
    c.label('comment', 520, 190, 1240, 205,
            'Boxes exclude cap banks; caps can overlap the active blocks',
            size=350)
    c.label('comment', 10, 380, 900, 395,
            'PROVISIONAL FLOORPLAN - comment boxes only; move blocks as needed',
            size=450)
    c.write(str(MANUAL / 'slot17.mag'))
    print('wrote', MANUAL / 'slot17.mag')


if __name__ == '__main__':
    main()
