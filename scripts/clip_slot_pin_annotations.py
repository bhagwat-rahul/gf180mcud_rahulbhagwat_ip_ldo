"""Keep Magic M1 pin boundary polygons on drawn metal for stock GDS readback.

Usage: python clip_slot_pin_annotations.py magic.gds slot_17.gds
Only edit 34/10 boundaries. These are annotations, but the GF180 Magic
reader paints them as M1. Keep instances and text; never flatten the output.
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
    layout.write(destination)


if __name__ == "__main__":
    clip(*sys.argv[1:])
