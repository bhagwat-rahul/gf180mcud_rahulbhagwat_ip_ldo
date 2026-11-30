# Layout hierarchy and legacy audit

Top cell: `slot_17` (GDS `gds/slot_17.gds`).

The delivered GDS contains **22 cells**. `layout/` now has **125 tracked
`.mag` files**: 84 live cells (22 instanced + 62 generator inputs) and 41
archived legacy cells. The 40 unreferenced hashed PDK imports have been
deleted; the ignored 1 MB `slot_17_pex.mag` remains on disk as PEX evidence.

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

## Live generator inputs (62 cells, not instanced)

These are loaded/flattened by the current build scripts or generated as part
of the device/cap library. They stay in `layout/` even though they do not
appear in the GDS hierarchy.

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

## Archived cells (41 files, about 1.2 MB)

These are in `layout/archive/`. They are not instanced and not referenced by
the current `slot_17` flow. See `layout/archive/README.md` for how to open
them in Magic.

### Old full blocks (4 files, 451 KB)

`ldo_error_amp`, `ldo_load`, `ldo_softstart`, `ldo_startup`

Pre-cap-overlay versions with their MIM arrays inside the block. The current
flow uses the `*_active` versions plus `ldo_caps`.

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

### Misc/test/old wrapper (11 files, about 20 KB)

`amp_n40_l1`, `arr_n50_l1_n2`, `arr_p50_l028_n2`, `dtest_l`,
`dtest_rbleed`, `dtest_rzb`, `ppolyf_u_3k`, `ppolyf_u_3k_rpre`,
`ppolyf_u_3k_rpre_100`, `slot17`, `test_pdk_array`

`slot17` is the old wrapper; the live one is `slot17_wrapper`.

## Deleted cells (40 files, about 600 KB)

The first `import_layout.sh` pass produced hashed PDK copies such as
`pfet_03v3_PX7D9K` and `nfet_03v3_WRPDZE`. They had no users and no script
references, so they were removed. `nfet_03v3_K8XTZ5` is the one exception and
remains as the wide-nfet template.

The deleted set is recoverable from git history if an old check needs it.

## PEX view

`slot_17_pex.mag` (about 1 MB) is ignored by `.gitignore` and is not part of
the GDS hierarchy. It is kept on disk next to `slot_17_pex.ext`,
`slot_17_pex.res.ext`, `slot_17_pex.sim` and `slot_17_pex.nodes` so the
extracted evidence can be inspected without re-running PEX.

## Generated artifacts

These are local build/check outputs, not committed: `.gitignore` covers
`*.ext`, `*.nodes`, `*.sim`, `*_pex.mag` and `*_flat.mag`.

| Artifact | Status |
|---|---|
| `slot_17.ext`, `slot_17_pex.ext`, `slot_17_pex.res.ext`, `slot_17_pex.sim`, `slot_17_pex.nodes` | Current physical/PEX evidence; keep |
| `ldo_top.ext`, `ldo_top.spice`, `ldo_top.png` | Current top-level check/render; keep |
| `ldo_caps.ext`, `ldo_caps.spice`, `ldo_caps.png` | Current cap overlay check/render; keep |
| `ldo_bias.ext`, `ldo_pgood.ext`, `ldo_*_active.ext`, `cap_bank_*.ext`, `nfet_03v3_w2_l05_wide.ext`, `ppolyf_u_3k_rss.ext` | Current block/device extracts; keep |
| `ldo_power_stage.ext`, `ldo_preload.ext` | Source-block extracts, not final cells; keep for block checks |

Removed locally: `slot_17_nowrap_flat.ext`, the 0-byte `slot_17_flat.nodes`
and `slot_17_flat.sim`, and the extracts of archived cells (`dtest_*.ext`,
`test_pdk_array.ext`, `cap_100x100_unit.ext`).

## Build notes

- `scripts/build_slot17.py` and `scripts/build_top.py` work from `layout/`;
  none of the archived cells are in the current path.
- `scripts/archive/build_startup.py` is the old full-block builder. Its cap
  cells are now in `layout/archive/`.
- The non-active branches of `scripts/build_amp.py`, `build_load.py` and
  `build_softstart.py` still name the old cap cells; they are historical and
  need `layout/archive` in the library path if rerun. The active (`LDO_ACTIVE=1`)
  path is the one used by the delivered GDS.

The counts in this note come from parsing the `use` lines of every `.mag`,
walking the hierarchy from `slot_17`, and cross-checking the GDS cell list
(22 cells, top `slot_17`).
