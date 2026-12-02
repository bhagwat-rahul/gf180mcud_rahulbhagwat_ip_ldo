#!/usr/bin/env bash
# Fetch the published GF180MCU PDK documentation into docs/gf180mcu-pdk/.
# The snapshot is intentionally untracked; this script makes it reproducible.
set -euo pipefail

ROOT="$(cd "$(dirname "${BASH_SOURCE[0]}")/.." && pwd)"
DEST="$ROOT/docs/gf180mcu-pdk"
TMP="$(mktemp -d)"
trap 'rm -rf "$TMP"' EXIT

echo "Fetching gf180mcu-pdk docs..."
git clone --depth 1 --filter=blob:none --sparse \
    https://github.com/fossi-foundation/gf180mcu-pdk.git "$TMP/pdk"
git -C "$TMP/pdk" sparse-checkout set docs

echo "Fetching open-source-pdks docs..."
git clone --depth 1 --filter=blob:none --sparse \
    https://github.com/google/open-source-pdks.git "$TMP/open-source-pdks"
git -C "$TMP/open-source-pdks" sparse-checkout set docs

rm -rf "$DEST"
mkdir -p "$DEST"
cp -R "$TMP/pdk/docs/." "$DEST/"
rm -f "$DEST/open-source-pdks"
cp -R "$TMP/open-source-pdks/docs" "$DEST/open-source-pdks"
cp "$ROOT/docs/PDK_DOCS.md" "$DEST/README.md"

python3 - "$DEST" <<'PY'
import sys
from pathlib import Path

root = Path(sys.argv[1])
rows = []
for path in sorted(root.rglob('*.rst')):
    rel = path.relative_to(root)
    lines = path.read_text(errors='replace').splitlines()
    title = None
    for i in range(len(lines) - 1):
        a, b = lines[i].strip(), lines[i + 1].strip()
        if (a and b and len(b) >= len(a) and len(set(b)) == 1
                and b[0] in '=-~^"*+#' and not a.startswith(('..', ':'))):
            title = a
            break
    if not title:
        for a in lines:
            a = a.strip()
            if a and not a.startswith(('..', ':')):
                title = a
                break
    rows.append((str(rel), title or path.stem))

out = ['# GF180MCU PDK documentation index', '',
       'Generated from the local `.rst` snapshot. Paths are relative to',
       '`docs/gf180mcu-pdk/`.', '']
groups = {}
for rel, title in rows:
    key = rel.split('/')[0] if '/' in rel else '(root)'
    groups.setdefault(key, []).append((rel, title))
for key in sorted(groups):
    out += [f'## {key}', '']
    for rel, title in groups[key]:
        out.append(f'- [`{rel}`]({rel}) — {title}')
    out.append('')
(root / 'INDEX.md').write_text('\n'.join(out) + '\n')
print(f'indexed {len(rows)} pages')
PY

echo "pdk docs commit:  $(git -C "$TMP/pdk" rev-parse HEAD)"
echo "open-pdks commit: $(git -C "$TMP/open-source-pdks" rev-parse HEAD)"
echo "snapshot written to $DEST"
