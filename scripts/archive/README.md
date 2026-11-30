# Archived build scripts

`build_startup.py` builds the old `ldo_startup` block, which included its MIM
arrays inside the block. It is superseded by `build_startup_active.py`; the
current flow places the caps in the chip-level `ldo_caps` overlay.

The script expects the old cap cells that now live in `layout/archive/`
(`cap_80`, `cap_62`, `cap_40`, `cap_205`). It is kept for historical
reproduction only and is not used by `sim/run_all.sh` or by the delivered GDS.
To rerun it, point `LAYOUT` at a temporary directory containing symlinks to
both `layout/*.mag` and `layout/archive/*.mag`; `Canvas` takes only one
library directory.
