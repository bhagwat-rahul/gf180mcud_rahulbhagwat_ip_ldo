#!/usr/bin/env bash
# Batch-save every layout cell on the GF180MCU-D 5 nm grid.
#
# Usage: scripts/save_layout.sh
#   (run on the host; requires the IIC-OSIC container)
#
# This loads the on-disk layout/ldo_top hierarchy.  If you have UNSAVED edits
# in a live Magic GUI, use the in-session guard instead, from the Magic
# console:
#
#   source scripts/save_all.tcl
#
# A default Magic session is 50 nm, which silently rounds 0.28 um gates and
# 0.23 um contacts.  Always finish with one of these two paths.
set -euo pipefail

CONTAINER="${CONTAINER:-iic-osic-tools_xserver_uid_501}"
CONTAINER_ROOT="${CONTAINER_ROOT:-/foss/designs/current-designs/chipalooza3/gf180mcud_rahulbhagwat_ip_ldo}"
RC="${RC:-/foss/pdks/gf180mcuD/libs.tech/magic/gf180mcuD.magicrc}"

docker exec -w "$CONTAINER_ROOT" "$CONTAINER" \
    bash -lc "magic -dnull -noconsole -rcfile $RC scripts/batch_save.tcl"
