# Archived layout cells

These cells are **not part of the delivered `slot_17` GDS**. They are kept for
history and for reproducing the block-level checks in `layout/STATUS.md`.

Contents:

- the four pre-cap-overlay full blocks: `ldo_error_amp`, `ldo_load`,
  `ldo_softstart`, `ldo_startup`;
- the old block-level MIM arrays (`cap_10`, `cap_20`, `cap_40`, `cap_62`,
  `cap_80`, `cap_205`, `cap_4`);
- the MIM density/retile experiments (`cap_205min`, `cap_205s`, `cap_205t`,
  `cap_20s`, `cap_62s`, `cap_80min`, `cap_80t`, `cap_100x100_unit`);
- the original PDK MIM import cells (`cap_mim_2p0fF_*`, `cap_mim_50x50_unit`,
  `cap_mim_array`);
- device test cells and the old wrapper (`dtest_*`, `test_pdk_array`,
  `slot17`);
- unused device/array variants (`amp_n40_l1`, `arr_n50_l1_n2`,
  `arr_p50_l028_n2`, `ppolyf_u_3k`, `ppolyf_u_3k_rpre`,
  `ppolyf_u_3k_rpre_100`).

The current flow uses `layout/*_active` plus the `layout/ldo_caps` overlay and
`layout/slot_17`. Do not use these cells for tapeout.

To open an old block in Magic, add both `layout` and `layout/archive` to the
library search path: the block uses device cells that remain in `layout/`.
The old full-block builder is in `scripts/archive/build_startup.py`; the
non-active branches of `scripts/build_amp.py`, `build_load.py` and
`build_softstart.py` also expect these cells.
