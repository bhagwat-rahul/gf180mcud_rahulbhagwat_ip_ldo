# Layout hierarchy and legacy audit

Top cell: `slot_17` (GDS `gds/slot_17.gds`).

The delivered GDS contains **22 cells**. `layout/` has **165 tracked `.mag`
files** (166 on disk including the ignored `slot_17_pex.mag`), so most of the
directory is not in the hierarchy. This note separates three things that are
easy to confuse:

1. **Instanced cells** — actually present in the GDS hierarchy.
2. **Generator inputs** — flattened into an instanced cell by a build script,
   or part of the device/cap library used by those scripts. They are not
   instanced, but rebuilding the GDS needs them.
3. **Legacy/orphan cells** — not instanced and not referenced by the current
   build flow. These are the cleanup candidates.

## Delivered hierarchy (22 cells)

```text
slot_17
├── slot17_wrapper
└── ldo_top
    ├── ldo_caps
    │   ├── cap_bank_CC
    │   ├── cap_bank_CFF
    │   ├── cap_bank_CGF
    │   ├── cap_bank_CIREF
    │   ├── cap_bank_CM
    │   ├── cap_bank_CMODE_D
    │   ├── cap_bank_CPRE_D
    │   ├── cap_bank_CSS
    │   ├── cap_bank_CSWGC
    │   └── cap_bank_CSWGCC
    ├── ldo_load_active
    ├── ldo_error_amp_active
    ├── ldo_pgood
    ├── ldo_startup_active
    ├── ldo_softstart_active
    │   ├── ppolyf_u_3k_rss
    │   └── nfet_03v3_w2_l05_wide
    └── ldo_bias
```

`ldo_power_stage` and `ldo_preload` are **flattened into `ldo_top`** by
`scripts/build_top.py`, so they are not separate GDS cells. The pass FET,
preload, feedback divider, bleed, zero and compensation devices are therefore
inside `ldo_top` itself.

## Generator inputs (62 cells, not instanced)

These are loaded/flattened by the current build scripts or generated as part
of the device/cap library. They should stay with the live layout even though
they do not appear in the GDS hierarchy.

| Group | Cells |
|---|---|
| Active block device cells | `amp_n10_l05`, `amp_n16_l2`, `amp_n32_l2`, `amp_n40_l05`, `amp_p2_l2`, `amp_p20_l05`, `amp_p40_l05`, `amp_p40_l1`, `amp_p50_l05`, `amp_p50_l2`, `amp_p50_l028_n10`, `amp_p50_l028_n4` |
| FET arrays | `arr_n20_l05_n1`, `arr_n50_l05_n8`, `arr_n50_l1_n1`, `arr_n50_l1_n210`, `arr_p40_l05_n1`, `arr_p50_l028_n400`, `arr_p50_l05_n16`, `arr_p50_l05_n30` |
| Block sources flattened into top | `ldo_power_stage`, `ldo_preload` |
| MIM tiles | `mim_tile_22p199`, `mim_tile_49p932`, `mim_tile_54p720`, `mim_tile_70p713`, `mim_tile_88p096`, `mim_tile_92p498`, `mim_tile_97p817` |
| Named MOSFET library | `nfet_03v3_K8XTZ5` (wide-nfet template), `nfet_03v3_w1_l05`, `nfet_03v3_w2_l05`, `nfet_03v3_w2_l2`, `nfet_03v3_w4_l05`, `nfet_03v3_w8_l1`, `pfet_03v3_w022_l028`, `pfet_03v3_w10_l1`, `pfet_03v3_w2_l05`, `pfet_03v3_w2_l2`, `pfet_03v3_w4_l05`, `pfet_03v3_w4_l2`, `pfet_03v3_w8_l05` |
| Resistor / bleed library | `nplus_u_rzb`, `pplus_u_rbleed`, `ppolyf_u_3k_ra`, `ppolyf_u_3k_rbledpd1`, `ppolyf_u_3k_rbledpd2`, `ppolyf_u_3k_rbot`, `ppolyf_u_3k_rhys`, `ppolyf_u_3k_rlow`, `ppolyf_u_3k_rmode_d`, `ppolyf_u_3k_rpre_50`, `ppolyf_u_3k_rpre_d`, `ppolyf_u_3k_rswgc`, `ppolyf_u_3k_rswgcc`, `ppolyf_u_3k_rth`, `ppolyf_u_3k_rtop`, `ppolyf_u_3k_rzero`, `ppolyf_u_rbld`, `ppolyf_u_rz`, `ppolyf_u_xrdis`, `ppolyf_u_xrset` |

The exact lists come from `c.flatten(...)` / `c.use(...)` in
`scripts/build_slot17.py`, `build_top.py`, `build_load.py`, `build_amp.py`,
`build_softstart.py`, `build_startup_active.py`, `build_pgood.py`,
`build_bias.py`, `build_power.py`, `build_preload.py`, `build_devices.py` and
`build_mim_tiles.py`.

## Legacy/orphan cells (81 tracked files, about 1.8 MB)

Not instanced and not referenced by the current build flow. Including the
ignored 1 MB `slot_17_pex.mag`, the working tree has 82 orphan `.mag` files
and about 2.8 MB.

### Old full blocks (4 files, 451 KB)

`ldo_error_amp`, `ldo_load`, `ldo_softstart`, `ldo_startup`

These are the pre-cap-overlay versions with their MIM arrays inside the block.
The current flow uses the `*_active` versions plus `ldo_caps`.

### Cap arrays and retile experiments (26 files, 714 KB)

`cap_4`, `cap_10`, `cap_20`, `cap_40`, `cap_62`, `cap_80`, `cap_205`,
`cap_205min`, `cap_205s`, `cap_205t`, `cap_20s`, `cap_62s`, `cap_80min`,
`cap_80t`, `cap_100x100_unit`, `cap_mim_2p0fF_2RK4ZH`,
`cap_mim_2p0fF_4MF6DU`, `cap_mim_2p0fF_FHE4DD`, `cap_mim_2p0fF_G48NVF`,
`cap_mim_2p0fF_KSMLQR`, `cap_mim_2p0fF_QYWT93`, `cap_mim_2p0fF_UFNFZK`,
`cap_mim_2p0fF_WBQCER`, `cap_mim_2p0fF_unit`, `cap_mim_50x50_unit`,
`cap_mim_array`

The first seven are the old block-level arrays. The `*min/*s/*t` cells are
density/retile experiments. The `cap_mim_2p0fF_*` set is the original PDK
gencell import. The live cap path is `mim_tile_*` → `cap_bank_*` →
`ldo_caps`.

### Hashed PDK import cells (40 files, 602 KB)

`nfet_03v3_*`, `pfet_03v3_*`, `ppolyf_u_*`, `nplus_u_*`, `pplus_u_*` with
random six-character suffixes (for example `pfet_03v3_PX7D9K`). These came
from the first `import_layout.sh` pass and were replaced by the named device
library. `nfet_03v3_K8XTZ5` is the one exception: it is the template for the
wide nfet and is kept in the generator set.

### Misc/test/old wrapper (11 tracked files, about 20 KB)

`amp_n40_l1`, `arr_n50_l1_n2`, `arr_p50_l028_n2`, `dtest_l`,
`dtest_rbleed`, `dtest_rzb`, `ppolyf_u_3k`, `ppolyf_u_3k_rpre`,
`ppolyf_u_3k_rpre_100`, `slot17`, `test_pdk_array`

`slot17` is the old wrapper; the live one is `slot17_wrapper`. The ignored
`slot_17_pex.mag` is the 1 MB PEX view, not part of the GDS hierarchy. Keep it
if you want the exact extracted view next to the PEX netlist; otherwise it
can be regenerated.

## Generated artifacts

These are local build/check outputs, not committed: `.gitignore` covers
`*.ext`, `*.nodes`, `*.sim`, `*_pex.mag` and `*_flat.mag`.

| Artifact | Status |
|---|---|
| `slot_17.ext`, `slot_17_pex.ext`, `slot_17_pex.res.ext`, `slot_17_pex.sim`, `slot_17_pex.nodes` | Current physical/PEX evidence; keep |
| `ldo_top.ext`, `ldo_top.spice`, `ldo_top.png` | Current top-level check/render; keep |
| `ldo_caps.ext`, `ldo_caps.spice`, `ldo_caps.png` | Current cap overlay check/render; keep |
| `ldo_bias.ext`, `ldo_pgood.ext`, `ldo_*_active.ext`, `cap_bank_*.ext`, `nfet_03v3_w2_l05_wide.ext`, `ppolyf_u_3k_rss.ext` | Current block/device extracts; keep |
| `ldo_power_stage.ext`, `ldo_preload.ext` | Source-block extracts, not final cells; keep for block checks or archive |
| `slot_17_nowrap_flat.ext` | Old flat extraction; archive/delete |
| `slot_17_flat.nodes`, `slot_17_flat.sim` | **0 bytes**; delete |
| `dtest_*.ext`, `test_pdk_array.ext`, `cap_100x100_unit.ext` | Extracts of orphan cells; delete with them |

`layout/README.md` describes the first import baseline and is now historical.
`layout/STATUS.md` is the chronological sign-off log, including the earlier
"does not fit" measurements that were superseded by the cap-overlay floorplan.
Neither is part of the GDS hierarchy.

## Cleanup recommendation

Safest order:

1. **Delete now (no references, no rebuild value):** the 40 tracked hashed
   PDK import cells (about 600 KB); locally, also remove the 0-byte
   `slot_17_flat.*` and the ignored extracts of orphan cells (`dtest_*.ext`,
   `test_pdk_array.ext`, `cap_100x100_unit.ext`).
2. **Archive:** the four old full blocks, their cap arrays, the retile
   experiments, and the 11 tracked misc/test/old-wrapper cells (41 tracked
   files, about 1.2 MB). Move them to `layout/archive/` rather than deleting,
   because `layout/STATUS.md` and the historical `checks/` reports reference
   them.
3. **Keep:** the 22 instanced cells, the 62 generator inputs, the current
   `.ext/.spice/.png` evidence, and `slot_17_pex.*` if the PEX view is part of
   the delivery record.
4. **Rewrite later:** replace the stale parts of `layout/README.md` with the
   current `slot_17` → `ldo_top` → active/cap hierarchy; keep `STATUS.md` as
   history but add a one-paragraph "current state" header.

The counts in this note come from parsing the `use` lines of every `.mag`,
walking the hierarchy from `slot_17`, and cross-checking the GDS cell list
(22 cells, top `slot_17`).
