"""DC metal/via estimate on slot_17 GDS; run with IIC Python (klayout.db, scipy).

Uniform current per physical active contact within each power bank. Pin faces
are equipotential; switch, packaging, diffusion/contact and transistor channel
resistance are outside this model. Finite-volume resolution is in microns;
compare two resolutions before using the result. This is not EM signoff.
"""

import argparse

import klayout.db as db
import numpy as np
from scipy.sparse import coo_matrix, diags
from scipy.sparse.csgraph import connected_components
from scipy.sparse.linalg import spsolve


def run(path, step):
    ly = db.Layout()
    ly.read(path)
    top = ly.cell("slot_17")
    unit = ly.dbu
    s = round(step / unit)
    nx, ny = (int(np.ceil(n / step)) for n in (1274.27, 412.71))

    def mask(layer):
        return db.Region(top.begin_shapes_rec(ly.layer(layer, 0))).merged()

    metal = [mask(n) for n in (34, 36, 42, 46, 81)]
    vias = [mask(n) for n in (35, 38, 40, 41)]
    vias[3] -= mask(75)  # MIM top contacts do not short the capacitor plates.
    contacts = mask(33)
    ex = db.LayoutToNetlist("rails", unit)
    for i, r in enumerate(metal + vias + [contacts]):
        ex.register(r, str(i))
        ex.connect(r)
    for z, cut in enumerate(vias):
        ex.connect(metal[z], cut)
        ex.connect(cut, metal[z + 1])
    ex.connect(metal[0], contacts)
    ex.extract_netlist()

    def inst(cell, name):
        return [i for i in cell.each_inst() if i.cell.name == name]

    def group(block, leaf=None):
        (i,) = inst(top, block)
        if leaf is None:
            return db.Region(i.bbox())
        return db.Region([q.bbox().transformed(i.trans) for q in inst(i.cell, leaf)])

    groups = {
        "pass": group("ldo_power_stage", "arr_pfet_03v3_w50_l0p28_m400") & mask(31),
        "load": group("ldo_load", "arr_nfet_03v3_w50_l1_m105") & mask(32),
        "pre_p": group("arr_pfet_03v3_w50_l0p5_m30") & mask(31),
        "pre_r": group("preload_handoff", "handoff_rkeep") & mask(30),
    }

    def raster(r, ox=0, oy=0, w=s, h=s):
        return np.array(
            r.rasterize(db.Point(ox, oy), db.Vector(s, s), db.Vector(w, h), nx, ny)
        )

    # Bank currents from full-slot FF/125 °C loaded DC. The pad is open;
    # this three-bank estimate excludes bias and other distributed loads.
    load, preload = 0.118244, 0.004432
    for name, pz, px, py, receive in [
        ("VIN", 4, 1273, 73, {"pass": load + preload}),
        ("VSS", 4, 1273, 128, {"load": load, "pre_r": preload}),
        ("VOUT", 2, 2.5, 198, {"pass": load + preload, "load": -load, "pre_p": -preload}),
    ]:
        node = ex.probe_net(metal[pz], db.Point(round(px / unit), round(py / unit)))

        def shapes(r):
            return ex.shapes_of_net(node, r, True).merged()

        regions = [shapes(r) for r in metal]
        tile_area = np.array([raster(r) for r in regions])
        active = tile_area > 0
        ids = np.full(active.shape, -1, dtype=np.int32)
        ids[active] = np.arange(active.sum())
        I = []
        J = []
        G = []

        def edges(a, b, g):
            good = (a >= 0) & (b >= 0) & (g > 0)
            I.extend(a[good])
            J.extend(b[good])
            G.extend(g[good])

        for z, r in enumerate(regions):
            # Resistances from the GF180D Magic high-R extraction style, ohms/square.
            sheet = 0.049 if z == 4 else 0.104
            gx = raster(r, s - 1, 0, 1, s)[:, :-1] / (s * sheet)
            gy = raster(r, 0, s - 1, s, 1)[:-1, :] / (s * sheet)
            edges(ids[z, :, :-1], ids[z, :, 1:], gx)
            edges(ids[z, :-1], ids[z, 1:], gy)
        for z, r in enumerate(vias):
            cuts = np.zeros((ny, nx))
            for poly in shapes(r).each():
                c = poly.bbox().center()
                cuts[c.y // s, c.x // s] += 1
            edges(ids[z], ids[z + 1], cuts / 15.0)  # high-R cut resistance (ohms)
        n = active.sum()
        adj = coo_matrix((G, (I, J)), shape=(n, n)).tocsr()
        adj = adj + adj.T
        lap = diags(np.asarray(adj.sum(axis=1)).ravel()) - adj

        def terminal(z, x1, y1, x2, y2):
            rect = db.Box(*(round(v / unit) for v in (x1, y1, x2, y2)))
            return np.unique(ids[z][raster(regions[z] & rect) > 0])

        fixed = terminal(pz, px - 0.15, py - 0.15, px + 0.15, py + 0.15)
        if name == "VIN":
            fixed = terminal(4, 1273.8, 8.875, 1274.25, 96.21)
        east = fixed
        if name == "VSS":
            east = terminal(4, 1273.8, 113.405, 1274.25, 143.405)
            west = terminal(4, 0.5, 331.715, 2.3, 403.995)
            fixed = np.r_[east, west]
        if name == "VOUT":
            fixed = terminal(2, 0.4, 175.7, 3.9, 220)
        assert fixed.size and np.all(fixed >= 0)
        rhs = np.zeros(n)
        samples = {}
        co = shapes(contacts)
        for bank, amps in receive.items():
            cut = co.interacting(groups[bank])
            points = [p.bbox().center() for p in cut.each()]
            assert points, (name, bank, "no contacts at current injection")
            jj = np.array([ids[0, p.y // s, p.x // s] for p in points])
            assert np.all(jj >= 0)
            np.add.at(rhs, jj, amps / len(points))
            samples[bank] = jj
        _, labels = connected_components(adj, directed=False)
        live = np.isin(labels, labels[fixed])
        assert np.all(live[rhs != 0]), name
        live[fixed] = False
        v = np.zeros(n)
        v[live] = spsolve(lap[live][:, live], rhs[live])
        out = rhs - lap @ v
        assert abs(out[fixed].sum() - sum(receive.values())) < 1e-6
        print(
            f"{name}   mesh {step:g} µm   bank metal voltages relative to pin(s), mV (min, mean, max):"
        )
        for bank, jj in samples.items():
            print(
                f"  {bank} ({len(jj)} contacts):",
                np.round(1000 * np.array([v[jj].min(), v[jj].mean(), v[jj].max()]), 2),
            )
        if name == "VSS":
            print(
                "  return east / west mA:",
                np.round(1000 * np.array([out[east].sum(), out[west].sum()]), 2),
            )


if __name__ == "__main__":
    p = argparse.ArgumentParser(description=__doc__)
    p.add_argument("gds")
    p.add_argument("--step", type=float, default=2)
    a = p.parse_args()
    run(a.gds, a.step)
