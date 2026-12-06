"""Keep Magic M1 pin boundary polygons on drawn metal for stock GDS readback.

Usage: python clip_slot_pin_annotations.py magic.gds slot_17.gds
Clip 34/10 pin boundaries and complete the top-level M3 resistor markers
needed for GF180 Magic readback. Keep instances and text; never flatten.
"""

import sys
from pathlib import Path

import klayout.db as db


def clip(source, destination):
    if Path(source).resolve() == Path(destination).resolve():
        raise ValueError("use a separate output file")
    layout = db.Layout()
    layout.read(source)
    top = layout.top_cell()
    m1, pins = (layout.layer(34, datatype) for datatype in (0, 10))
    supported = db.Region(top.begin_shapes_rec(pins)) & db.Region(
        top.begin_shapes_rec(m1)
    )
    for cell in layout.each_cell():
        shapes = cell.shapes(pins)
        bounds = [s for s in shapes.each() if s.is_box() or s.is_polygon()]
        if not bounds:
            continue
        metal = db.Region(cell.begin_shapes_rec(m1)).merged()
        for shape in bounds:
            annotation = db.Region(shape.polygon)
            if not (annotation - metal).is_empty():
                shape.delete()
                shapes.insert(annotation & metal)
    # Restore annotations supported by metal drawn only at the parent level.
    top.shapes(pins).insert(supported - db.Region(top.begin_shapes_rec(pins)))
    # The PDK writes MET3RES but its reader recognizes rm3 only where both
    # MET3RES and RESDEF cover M3. This adds identification, not conductor.
    m3res, resdef = layout.layer(110, 13), layout.layer(110, 5)
    top.shapes(resdef).insert(db.Region(top.shapes(m3res)) - db.Region(top.shapes(resdef)))
    layout.write(destination)


if __name__ == "__main__":
    clip(*sys.argv[1:])
