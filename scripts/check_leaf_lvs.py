#!/usr/bin/env python3
"""Extract every generated leaf and run Netgen against an independent
reference built from the cell name.  This is the per-leaf LVS sweep the block
wiring will rely on."""
import argparse
import concurrent.futures
import re
import shutil
import subprocess
from pathlib import Path

ROOT = Path(__file__).resolve().parents[1]
SRC = ROOT / 'layout'
OUT = ROOT / '.amp/in/leaf_lvs'
CONTAINER = 'iic-osic-tools_xserver_uid_501'
CONTAINER_ROOT = '/foss/designs/current-designs/chipalooza3/gf180mcud_rahulbhagwat_ip_ldo'
RC = '/foss/pdks/gf180mcuD/libs.tech/magic/gf180mcuD.magicrc'
LEAF = re.compile(r'^(dev_|arr_|cap_|res_)')

EXTRACT = '''crashbackups stop
drc off
load {cell}
select top cell
extract all
ext2spice lvs
ext2spice subcircuit top on
ext2spice -o extracted.spice
quit -noprompt
'''


def num(text):
    return float(text.replace('p', '.'))


def ref_for(cell, pins):
    # _sb = source/bulk tied, _dg = drain/gate tied, _sb_dg = both.
    base = re.sub(r'_(sb_)?dg$|_sb$', '', cell)
    m = re.match(r'^(dev|arr)_(.+)_w(\d+p?\d*)_l(\d+p?\d*)_m(\d+)$', base)
    if m:
        kind, model, w, l, count = m.groups()
        w, l, count = num(w), num(l), int(count)
        p = {name.upper(): name for name in pins}
        # Tied leaves lose the merged port(s); infer the device nodes from
        # whichever pins survive extraction.
        s = p['S']
        g = p.get('G', p.get('D'))
        d = p.get('D', p.get('G'))
        b = p.get('B', s)
        if d is None or g is None:
            raise ValueError(f'{cell}: cannot infer D/G from {pins}')
        lines = [f'.subckt {cell} ' + ' '.join(pins)]
        if kind == 'dev':
            lines.append(f'X0 {d} {g} {s} {b} {model} w={w:g}u l={l:g}u')
        else:
            for i in range(count):
                if i % 2 == 0:
                    lines.append(f'X{i} {s} {g} {d} {b} {model} w={w:g}u l={l:g}u')
                else:
                    lines.append(f'X{i} {d} {g} {s} {b} {model} w={w:g}u l={l:g}u')
        lines += ['.ends', '.end']
        return '\n'.join(lines) + '\n'

    m = re.match(r'^cap_w(\d+p?\d*)_l(\d+p?\d*)_m(\d+)$', cell)
    if m:
        w, l, count = num(m.group(1)), num(m.group(2)), int(m.group(3))
        top, bot = pins[0], pins[1]
        return (f'.subckt {cell} {top} {bot}\n'
                f'X0 {top} {bot} cap_mim_2f0_m4m5_noshield '
                f'c_width={w:g}u c_length={l:g}u m={count}\n.ends\n.end\n')

    m = re.match(r'^res_(.+)_w(\d+p?\d*)_l(\d+p?\d*)$', cell)
    if m:
        model, w, l = m.group(1), num(m.group(2)), num(m.group(3))
        p = {name.upper(): name for name in pins}
        if 'B' in p:
            nodes = f'{p["P"]} {p["N"]} {p["B"]}'
        else:
            nodes = f'{p["P"]} {p["N"]} VSUBS'
        return (f'.subckt {cell} ' + ' '.join(pins) + '\n'
                f'X0 {nodes} {model} r_width={w:g}u r_length={l:g}u\n'
                '.ends\n.end\n')
    raise ValueError(cell)


def run(cell):
    d = OUT / cell
    d.mkdir(parents=True, exist_ok=True)
    shutil.copyfile(SRC / f'{cell}.mag', d / f'{cell}.mag')
    (d / 'extract.tcl').write_text(EXTRACT.format(cell=cell))
    rel = OUT.relative_to(ROOT)
    subprocess.run(
        ['docker', 'exec', '-w', f'{CONTAINER_ROOT}/{rel}/{cell}',
         CONTAINER, 'bash', '-lc',
         f'magic -dnull -noconsole -rcfile {RC} extract.tcl'],
        capture_output=True, text=True, timeout=180)
    extracted = d / 'extracted.spice'
    if not extracted.exists():
        return cell, 'EXTRACT-FAIL', ''
    text = extracted.read_text()
    m = re.search(r'(?m)^\.subckt\s+(\S+)\s*(.*)$', text)
    if not m:
        return cell, 'NO-SUBCKT', ''
    pins = m.group(2).split()
    (d / 'reference.spice').write_text(ref_for(cell, pins))
    subprocess.run(
        ['docker', 'exec', '-w', f'{CONTAINER_ROOT}/{rel}/{cell}',
         CONTAINER, 'bash', '-lc',
         f'netgen -batch lvs "extracted.spice {cell}" "reference.spice {cell}" '
         f'{CONTAINER_ROOT}/scripts/netgen_setup.tcl netgen.log'],
        capture_output=True, text=True, timeout=180)
    log = d / 'netgen.log'
    body = log.read_text() if log.exists() else ''
    ok = 'Circuits match uniquely' in body
    return cell, 'PASS' if ok else 'FAIL', body


def main():
    global SRC, OUT
    ap = argparse.ArgumentParser(description=__doc__)
    ap.add_argument('--src', type=Path, default=ROOT / 'layout')
    ap.add_argument('--out', type=Path, default=ROOT / '.amp/in/leaf_lvs')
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
            print(f'{row[0]:44} {row[1]}', flush=True)
    print('\nFAILURES')
    for cell, status, body in rows:
        if status != 'PASS':
            tail = '\n'.join(body.splitlines()[-8:])
            print(f'--- {cell}: {status}\n{tail}')
    print(f'\npass={sum(r[1] == "PASS" for r in rows)} fail={sum(r[1] != "PASS" for r in rows)}')
    return 0 if all(r[1] == 'PASS' for r in rows) else 1


if __name__ == '__main__':
    raise SystemExit(main())
