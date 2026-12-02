# GF180MCU PDK documentation resource

Full local snapshot: `docs/gf180mcu-pdk/` (untracked, about 35 MB).
Refresh it with `scripts/fetch_pdk_docs.sh`.

## What is in the snapshot

- Full Sphinx `.rst` source and images from the published GF180MCU PDK
  docs: <https://gf180mcu-pdk.readthedocs.io/en/latest/>
- `open-source-pdks/` docs from `google/open-source-pdks`
- `INDEX.md` — generated index of every `.rst` page
- `README.md` — short snapshot note

Useful starting points:

- `physical_verification/design_manual/` — DRM chapters
  (poly resistors are section 10.1, `drm_10_01.rst`)
- `analog/` — device models, layout rules, SPICE parameters
- `digital/` and `IPs/` — standard-cell, IO and SRAM docs

## Versions and what is actually latest

Published docs snapshot:

- Source repo: `fossi-foundation/gf180mcu-pdk`, branch `main`
- Commit: `25ed9c64b64b8e1b93cc4d2d5cade4cd82383a9a` (2026-05-23)
- ReadTheDocs `latest` build: 2026-05-26
- Docs status: **Experimental Preview**
- `stable` docs version is not built; there are no release tags beyond
  `v0.0.0`

PDK actually installed in this container:

- Path: `/foss/pdks/gf180mcuD`
- open_pdks commit:
  `1689ac3f2dc763876eaf967227c7dfe831b031ae` (2026-08-27)

Latest upstream open_pdks:

- `main`: `c0b74da07d7b98cb322648dc9d940f13334ec910`
  (2026-11-26)
- Latest release tag: `1.0.620`

So the published docs are older than the installed PDK, and the
installed PDK is slightly behind current open_pdks `main`. Treat
`/foss/pdks/gf180mcuD` as authoritative for exact device models, layer
maps, Magic/KLayout rule decks, and PCells. Use the docs for the written
rules and flow explanations.

## Searching

```sh
rg -n "PRES\." docs/gf180mcu-pdk/physical_verification
rg -n "ppolyf_u|ppolyf_u_3k" docs/gf180mcu-pdk/analog
rg -n "MIM|mimcap" docs/gf180mcu-pdk/analog
```

The docs are plain `.rst`; images are next to the pages or in `_static/`.
