#!/usr/bin/env python3
"""Run Magic full DRC on every generated leaf at its native 5 nm grid."""
import argparse
import concurrent.futures
import re
import shutil
import subprocess
from pathlib import Path

ROOT = Path(__file__).resolve().parents[1]
SRC = ROOT / 'layout'
OUT = ROOT / '.amp/in/leaf_drc'
CONTAINER = 'iic-osic-tools_xserver_uid_501'
CONTAINER_ROOT = '/foss/designs/current-designs/chipalooza3/gf180mcud_rahulbhagwat_ip_ldo'
RC = '/foss/pdks/gf180mcuD/libs.tech/magic/gf180mcuD.magicrc'
LEAF = re.compile(r'^(dev_|arr_|cap_|res_|mim_tile_)')

TCL = '''crashbackups stop
drc off
load {cell}
select top cell
drc style drc(full)
drc on
drc check
drc catchup
puts "COUNT [drc listall count total]"
puts "WHY [drc listall why]"
quit -noprompt
'''


def run(cell):
    d = OUT / cell
    d.mkdir(parents=True, exist_ok=True)
    shutil.copyfile(SRC / f'{cell}.mag', d / f'{cell}.mag')
    (d / 'drc.tcl').write_text(TCL.format(cell=cell))
    rel = OUT.relative_to(ROOT)
    proc = subprocess.run(
        ['docker', 'exec', '-w', f'{CONTAINER_ROOT}/{rel}/{cell}',
         CONTAINER, 'bash', '-lc',
         f'magic -dnull -noconsole -rcfile {RC} drc.tcl'],
        capture_output=True, text=True, timeout=180)
    text = proc.stdout + proc.stderr
    m = re.search(r'^COUNT (\d+)', text, re.M)
    count = int(m.group(1)) if m else -1
    w = re.search(r'^WHY (.*)$', text, re.M)
    return cell, count, (w.group(1) if w else '')


def main():
    global SRC, OUT
    ap = argparse.ArgumentParser(description=__doc__)
    ap.add_argument('--src', type=Path, default=ROOT / 'layout')
    ap.add_argument('--out', type=Path, default=ROOT / '.amp/in/leaf_drc')
    ap.add_argument('--jobs', type=int, default=8)
    args = ap.parse_args()
    SRC, OUT = args.src.resolve(), args.out.resolve()
    if OUT.exists():
        shutil.rmtree(OUT)
    cells = sorted(p.stem for p in SRC.glob('*.mag') if LEAF.match(p.stem))
    print(f'{len(cells)} leaves from {SRC}')
    rows = []
    with concurrent.futures.ThreadPoolExecutor(max_workers=args.jobs) as pool:
        for row in pool.map(run, cells):
            rows.append(row)
            print(f'{row[0]:44} DRC {row[1]:4}', flush=True)
    print('\nFAILURES')
    for cell, count, why in rows:
        if count != 0:
            print(f'{cell}: {count} {why[:400]}')
    print(f'\npass={sum(c == 0 for _, c, _ in rows)} fail={sum(c != 0 for _, c, _ in rows)}')
    return 0 if all(c == 0 for _, c, _ in rows) else 1


if __name__ == '__main__':
    raise SystemExit(main())
