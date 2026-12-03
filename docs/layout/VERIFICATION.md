# Leaf verification

Run from the project root with the IIC-OSIC container. Source cells are the
generated `layout/` cells.

## Results

| Check | Result |
|---|---|
| Magic full DRC, native 5 nm grid | **55 / 55 leaves pass** |
| Netgen LVS, independent per-cell reference | **55 / 55 leaves pass** |
| Magic full DRC after `scripts/save_layout.sh` | **55 / 55 leaves pass** |
| Netgen LVS after `scripts/save_layout.sh` | **55 / 55 leaves pass** |
| Magic full DRC after exact GUI save-all via `layout/.magicrc` | **55 / 55 leaves pass** |
| Netgen LVS after exact GUI save-all via `layout/.magicrc` | **55 / 55 leaves pass** |
| `ldo_top` Magic DRC | **0** |

The 55 leaves are 19 single MOSFETs, 12 MOSFET arrays, 8 MIM banks,
7 HRES resistors, 7 PRES resistors and the two diffusion resistors.

Commands:

```sh
python3 scripts/check_leaf_drc.py --src layout --out .amp/in/leaf_drc
python3 scripts/check_leaf_lvs.py --src layout --out .amp/in/leaf_lvs

# GUI: start Magic from layout/; it reads layout/.magicrc automatically.
# Fallback in a live console (saves current edits at 5 nm):
#   source scripts/save_all.tcl
# Batch save of the on-disk hierarchy:
scripts/save_layout.sh
```

## Do not save at 50 nm

A default Magic session is on the 50 nm lambda grid. Saving the hierarchy
there rounds 0.28 µm gates to 0.30 µm and 0.23 µm contacts to 0.06 µm. In a
50 nm sweep, 45 of the 55 leaves fail DRC (CO.1/CO.3/CO.4/CO.6, V1.1,
M1.1 and PRES.7). That is not a cell bug; it is the wrong grid for this PDK.
Starting Magic from `layout/` reads `layout/.magicrc`, which re-sources the
GF180 PDK startup; the GUI save-all is then 5 nm. `scripts/save_layout.sh` is
the batch equivalent. `RBLEED` and `RZB` are additionally 50 nm-safe, but the
rest of the design is 5 nm-only.

## Sizes and fold choices

| Cell | Size (µm) | Notes |
|---|---:|---|
| `cap_w97p817_l97p817_m21` | 711.49 × 310.89 | 402 pF bank; a grid, not a wire |
| `arr_pfet_03v3_w50_l0p28_m400` | 370.86 × 57.04 | 400-finger power grid |
| `arr_nfet_03v3_w50_l1_m210` | 347.26 × 57.04 | 210-finger power grid |
| `res_ppolyf_u_w1_l222p66` | 3.80 × 76.54 | 3-finger PDK snake; extracts exactly 222.66 µm |
| `res_nplus_u_w0p5_l179p5` | 3.60 × 184.60 | `RZB`; straight because it fits |
| `cap_w70p713_l70p713_m2` | 148.69 × 80.35 | 20 pF bank |
| `res_ppolyf_u_w100_l34p114` | 120.00 × 54.11 | low-value PRES |
| `res_ppolyf_u_1k_w1_l198p805` | 102.76 × 6.56 | HRES, folded |
| `res_pplus_u_w0p5_l863p541` | 16.10 × 100.75 | `RBLEED`, 9-strip fold |
| `res_ppolyf_u_1k_w1_l3038p21` | 101.37 × 70.36 | 3 MΩ HRES, folded |

All HRES bodies over 100 µm are split into equal straight series segments;
the pplus `RBLEED` is nine straight strips. The 222.66 µm PRES uses the PDK
snake (3 fingers); `RZB` stays straight because it fits. The large MIM banks
and power arrays are grids, not long routing wires.
