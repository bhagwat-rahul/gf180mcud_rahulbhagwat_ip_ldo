#!/usr/bin/env python3
"""Collect sim/run_all.sh outputs into a local results bundle.

Reads the JSON/CSV files written by run.py and the standalone checkers, then
writes results/SUMMARY.md, results/manifest.json and copies only the small
summary artifacts (no raw decks, logs or per-case .dat files).
"""
import argparse
import hashlib
import json
import os
import re
import shutil
import subprocess
import sys
from datetime import datetime, timezone
from pathlib import Path

import numpy as np

from check_line import LINE_TRAN_MAX_MV, LINE_TRAN_RECOVERY_US
from loopgain import PM_MIN_DEG

ROOT = Path(__file__).resolve().parents[1]


def load(path):
    try:
        return json.loads(Path(path).read_text())
    except (FileNotFoundError, json.JSONDecodeError):
        return None


def run_data_dir(work):
    """Return the directory holding raw run.py data.

    run_all.sh uses ``<work>/run``; a hand-assembled review tree may keep the
    same files directly under ``<work>``.
    """
    run = Path(work) / 'run'
    return run if run.is_dir() else Path(work)


def zero_load_stats(work):
    """Extract the 0 A external-load point from the DC sweeps.

    The first DC sweep point is ILOAD = 0.  The RUN preload is still on, so
    this is a minimum-load measurement, not a zero-supply-current point.
    """
    files = sorted(run_data_dir(work).glob('dc_*_0.dat'))
    if not files:
        return None
    vout, iq = [], []
    for path in files:
        data = np.loadtxt(path, skiprows=1, ndmin=2)
        if data.size == 0:
            continue
        vout.append(float(data[0, 1]))
        iq.append(float(-data[0, 2] + 1e-6 - data[0, 3]))
    if not vout:
        return None
    return dict(n=len(vout), vout_min=min(vout), vout_max=max(vout),
                iq_min=min(iq), iq_max=max(iq))


def read_exit(work, name):
    try:
        return int((Path(work) / f'{name}.exit').read_text().strip())
    except (FileNotFoundError, ValueError):
        return None


def sha256(path):
    h = hashlib.sha256()
    with open(path, 'rb') as f:
        for block in iter(lambda: f.read(1 << 20), b''):
            h.update(block)
    return h.hexdigest()


def copy(src, dst):
    src, dst = Path(src), Path(dst)
    if not src.is_file():
        return None
    dst.parent.mkdir(parents=True, exist_ok=True)
    shutil.copy2(src, dst)
    return dst


def fmt(value, digits=4, unit=''):
    if value is None:
        return 'n/a'
    if isinstance(value, (int, bool)):
        return f'{value}'
    return f'{value:.{digits}f}{unit}'


def status(ok):
    if ok is None:
        return 'N/A'
    return 'PASS' if ok else 'FAIL'


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument('--work', type=Path, default=ROOT / '.amp/in/run-all')
    parser.add_argument('--out', type=Path, default=ROOT / 'results')
    parser.add_argument('--mode', default='full')
    parser.add_argument('--load-steps', default='nominal')
    args = parser.parse_args()

    work = args.work.resolve()
    out = args.out.resolve()
    out.mkdir(parents=True, exist_ok=True)

    run = load(work / 'run' / 'results.json')
    sources = load(work / 'run' / 'sources.json')
    steps = load(work / 'load-steps' / 'results.json')
    stability = load(work / 'stability' / 'results.json')
    loopgain = load(work / 'loopgain' / 'results.json')
    psrr = load(work / 'psrr' / 'results.json')
    slot_psrr = load(work / 'slot-psrr' / 'results.json')
    line = load(work / 'line' / 'results.json')
    noise = load(work / 'noise' / 'results.json')
    zero = zero_load_stats(work)

    exits = {name: read_exit(work, name) for name in
             ('loopgain', 'load-codes', 'run', 'load-steps', 'psrr', 'slot-psrr', 'line', 'noise',
              'stability', 'plots', 'schematics')}

    # ---------------- copy the small artifacts ----------------
    copied = []
    for src, rel in [
        (work / 'run' / 'results.json', 'run/results.json'),
        (work / 'run' / 'dc.csv', 'run/dc.csv'),
        (work / 'run' / 'ac.csv', 'run/ac.csv'),
        (work / 'run' / 'dropout.csv', 'run/dropout.csv'),
        (work / 'run' / 'sources.json', 'run/sources.json'),
        (work / 'load-codes.log', 'load-codes.log'),
        (work / 'load-steps' / 'results.json', 'load-steps/results.json'),
        (work / 'stability' / 'results.json', 'stability/results.json'),
        (work / 'stability' / 'ERROR.txt', 'stability/ERROR.txt'),
        (work / 'loopgain' / 'results.json', 'loopgain/results.json'),
        (work / 'psrr' / 'results.json', 'psrr/results.json'),
        (work / 'slot-psrr' / 'results.json', 'slot-psrr/results.json'),
        (work / 'line' / 'results.json', 'line/results.json'),
        (work / 'noise' / 'results.json', 'noise/results.json'),
    ]:
        if copy(src, out / rel):
            copied.append(rel)
    for png in sorted((work / 'artifacts').glob('*.png')):
        if copy(png, out / 'plots' / png.name):
            copied.append(f'plots/{png.name}')

    # ---------------- derive the headline numbers ----------------
    dc = (run or {}).get('dc', [])
    ac = (run or {}).get('ac', [])
    dropout = (run or {}).get('dropout', [])
    transient = (run or {}).get('transient', [])
    pgood = (run or {}).get('pgood')

    run_dc = [r for r in dc if not r.get('standby')]
    stby_dc = [r for r in dc if r.get('standby')]
    dc_run = (min((r['vout_min_V'] for r in run_dc), default=None),
              max((r['vout_max_V'] for r in run_dc), default=None))
    dc_stby = (min((r['vout_min_V'] for r in stby_dc), default=None),
               max((r['vout_max_V'] for r in stby_dc), default=None))
    iq_max = max((r.get('iq_total_max_A', 0) for r in stby_dc), default=None)
    valid_ac = [r for r in ac if r.get('valid')]
    worst = min(valid_ac, key=lambda r: r['min_pm_deg'], default=None)
    ac_zero = [r for r in valid_ac
               if not r.get('standby') and r.get('load_A') == 0]
    worst_zero = min(ac_zero, key=lambda r: r['min_pm_deg'], default=None)
    drop_21 = [r.get('vout_at_2p1V') for r in dropout if r.get('vout_at_2p1V') is not None]
    failures = (run or {}).get('failures', {})

    def by_name(name):
        return next((r for r in transient if r.get('name') == name), None)

    load_10us = by_name('load_10us')
    load_100ns = by_name('load_100ns')
    startups = [r for r in transient if str(r.get('name', '')).startswith('startup_')]
    modes = by_name('modes')

    def bench_ok(name, rows):
        if exits[name] is None:
            return None
        return exits[name] == 0 and bool(rows) and all(r.get('ok') for r in rows)

    load_ok = bench_ok('load-steps', steps)
    codes_ok = None if exits['load-codes'] is None else exits['load-codes'] == 0
    stability_exit = exits.get('stability')
    stability_ok = None if stability_exit is None else (
        stability_exit == 0 and bool(stability) and all(
            r.get('agreement_ok') and r.get('pulses') and all(p.get('decayed') for p in r['pulses'])
            for r in stability))
    stability_label = ('ABORTED'
                       if stability is None and stability_exit not in (None, 0)
                       else status(stability_ok))
    loopgain_ok = None if exits['loopgain'] is None else (
        exits['loopgain'] == 0 and bool(loopgain) and all(r.get('pm_ok') for r in loopgain if r.get('label') == 'stable'))
    psrr_ok = bench_ok('psrr', psrr)
    slot_ok = bench_ok('slot-psrr', slot_psrr)
    line_dc = [] if line is None else line.get('dc', [])
    line_tr = [] if line is None else line.get('transient', [])
    line_ok = bench_ok('line', line_dc) and bench_ok('line', line_tr)
    noise_ok = bench_ok('noise', noise)

    # ---------------- manifest ----------------
    def cmd_out(cmd):
        try:
            p = subprocess.run(cmd, capture_output=True, text=True, timeout=20)
            return (p.stdout or p.stderr).strip().splitlines()[0] if (p.stdout or p.stderr) else ''
        except Exception:
            return ''

    def version_out(cmd, needle):
        try:
            p = subprocess.run(cmd, capture_output=True, text=True, timeout=20)
            text = (p.stdout or '') + '\n' + (p.stderr or '')
            for line in text.splitlines():
                if needle.lower() in line.lower():
                    return line.strip()
            return text.strip().splitlines()[0] if text.strip() else ''
        except Exception:
            return ''

    git_sha = cmd_out(['git', '-C', str(ROOT), 'rev-parse', 'HEAD'])
    # The generated results themselves are expected to be dirty while the
    # summary is being written.  Only source/schematic edits should mark the
    # run as dirty.
    git_dirty = bool(cmd_out(
        ['git', '-C', str(ROOT), 'status', '--porcelain', '--', '.',
         ':!results']))
    manifest = {
        'generated_utc': datetime.now(timezone.utc).isoformat(),
        'mode': args.mode,
        'load_steps': args.load_steps,
        'git_sha': git_sha,
        'git_dirty_at_generation': git_dirty,
        'pdk_root': os.environ.get('PDK_ROOT'),
        # This repository only targets GF180MCU-D.  Do not let a stale PDK
        # variable from another project leak into the manifest.
        'pdk': 'gf180mcuD',
        'python': sys.version.split()[0],
        'ngspice': version_out(['ngspice', '-v'], 'ngspice-'),
        'xschem': version_out(['xschem', '--version'], 'XSCHEM'),
        'step_exit_codes': exits,
        'sources': sources,
        'artifacts': sorted(copied),
        'artifact_sha256': {rel: sha256(out / rel) for rel in copied},
    }

    # ---------------- SUMMARY.md ----------------
    lines = []
    add = lines.append
    add('# LDO characterization results')
    add('')
    add(f'Generated: `{manifest["generated_utc"]}`  ')
    add(f'Git: `{git_sha}`{" (dirty at generation)" if git_dirty else ""}  ')
    add(f'Mode: **{args.mode}**; exact load-step matrix: **{args.load_steps}**  ')
    add(f'PDK: `{manifest["pdk_root"]}` / `{manifest["pdk"]}`  ')
    add(f'Runner: `sim/run_all.sh --{args.mode} --load-steps {args.load_steps}`  ')
    add('')
    add(f'Raw decks, logs and per-case `.dat` files: `{os.path.relpath(work, ROOT)}`.')
    add('Figures: [corner summary](plots/corner_summary.png), '
        '[DC and transient waveforms](plots/ldo_results.png), '
        '[loop gain](plots/ldo_loopgain.png).')
    add('')
    add('## Verdict')
    add('')
    run_exit = exits.get('run')
    broad_ok = (bool(failures) and not any(failures.values()) and run_exit == 0
                and run.get('full') == (args.mode == 'full'))
    checks = [broad_ok, codes_ok, load_ok, stability_ok, loopgain_ok, psrr_ok, line_ok, noise_ok]
    if args.mode == 'full':
        checks.append(slot_ok)
    verdict = 'FAIL' if False in checks else 'PARTIAL' if None in checks or args.mode != 'full' or args.load_steps != 'full' else 'PASS'
    manifest['electrical_verdict'] = verdict
    (out / 'manifest.json').write_text(json.dumps(manifest, indent=2) + '\n')
    add(f'Electrical suite: **{verdict}**')
    add('')
    add(f'- Programmable load, codes and overrides: **{status(codes_ok)}** ([currents](load-codes.log))')
    add(f'- Broad DC/AC/dropout/transient/startup/PGOOD matrix: **{status(broad_ok)}**')
    add(f'- Exact 0↔100 mA / 100 ns load steps: **{status(load_ok)}**')
    add(f'- Stability numerical validation: **{stability_label}**')
    add(f'- Analytical loop-gain fixtures: **{status(loopgain_ok)}**')
    add(f'- Schematic PSRR (provisional): **{status(psrr_ok)}**')
    if args.mode == 'full':
        add(f'- Extracted slot PSRR, hot SS/FS: **{status(slot_ok)}**')
        if slot_ok:
            add(f'  {len(slot_psrr)} cases, minima {min(r["psrr_1k_db"] for r in slot_psrr):.2f} dB at 1 kHz '
                f'and {min(r["psrr_1m_db"] for r in slot_psrr):.2f} dB at 1 MHz.')
    add(f'- Line regulation/transient (provisional): **{status(line_ok)}**')
    add(f'- Output noise (provisional): **{status(noise_ok)}**')
    add('')
    if not broad_ok or load_ok is False:
        add('> The proposal target set includes the 0↔100 mA / 100 ns '
            'transition. The dedicated exact-step check above is the relevant '
            'gate; a pass of the broad matrix does not satisfy it.')
        add('')
    add('## Load-current convention and 0 A external')
    add('')
    add('Except for the programmable-load check, loads are **external testbench sink currents**. '
        'The RUN preload (`MPPRE` + `RPRE`) is on in RUN and off in STANDBY/OFF, '
        'so a "0 mA" point is 0 A external, not zero total supply current. '
        'The preload is the specified RUN minimum load; true zero internal '
        'load is not a specified operating mode.')
    add('')
    if zero:
        add('| 0 A external, preload on | Result |')
        add('|---|---|')
        add(f'| DC VOUT, {zero["n"]} PVT rows | '
            f'{fmt(zero["vout_min"], 5, " V")} – {fmt(zero["vout_max"], 5, " V")} |')
        add(f'| RUN supply current, VIN + imported bias/reference | '
            f'{fmt(zero["iq_min"] * 1e3, 2, " mA")} – '
            f'{fmt(zero["iq_max"] * 1e3, 2, " mA")} |')
        if worst_zero:
            add(f'| AC at 0 A external, {len(ac_zero)} cases | '
                f'worst PM {fmt(worst_zero["min_pm_deg"], 2, "°")} '
                f'(`{worst_zero["name"]}`) |')
        add('')
    add('## Broad matrix')
    add('')
    if run is None:
        add('No `run/results.json`; the matrix did not complete. '
            f'`run` exit code: {exits.get("run")}.')
    else:
        add('| Check | Result | Status |')
        add('|---|---|---|')
        add(f'| DC RUN (0–100 mA), {len(run_dc)} PVT rows | '
            f'{fmt(dc_run[0], 5, " V")} – {fmt(dc_run[1], 5, " V")} | '
            f'{status(failures.get("dc") == 0)} |')
        add(f'| DC STANDBY (0–1 mA), {len(stby_dc)} PVT rows | '
            f'{fmt(dc_stby[0], 5, " V")} – {fmt(dc_stby[1], 5, " V")} | '
            f'{status(failures.get("dc") == 0)} |')
        add(f'| STANDBY IQ | worst {fmt(iq_max * 1e6 if iq_max is not None else None, 2, " µA")} | '
            f'{status(failures.get("standby_iq") == 0)} |')
        if worst:
            add(f'| AC loop gain, {len(ac)} cases ({len(valid_ac)} valid) | '
                f'worst PM {fmt(worst["min_pm_deg"], 2, "°")} '
                f'({worst["name"]}) | {status(failures.get("ac") == 0)} |')
        else:
            add(f'| AC loop gain, {len(ac)} cases | no valid case | FAIL |')
        add(f'| Dropout at VIN=2.1 V, {len(dropout)} PVT rows | '
            f'{fmt(min(drop_21) if drop_21 else None, 5, " V")} – '
            f'{fmt(max(drop_21) if drop_21 else None, 5, " V")} | '
            f'{status(failures.get("dropout") == 0)} |')
        if load_10us and load_100ns:
            add(f'| In-run transient, 10 µs edge | '
                f'{fmt(load_10us["min_V"], 4, " V")} – {fmt(load_10us["max_V"], 4, " V")} | '
                f'{status(load_10us.get("settled_ok"))} (settled) |')
            add(f'| In-run transient, 100 ns edge (1↔100 mA) | '
                f'{fmt(load_100ns["min_V"], 4, " V")} – {fmt(load_100ns["max_V"], 4, " V")} | '
                f'{status(load_100ns.get("settled_ok"))} (settled) |')
        if startups:
            smin = min(r['min_V'] for r in startups)
            smax = max(r['max_V'] for r in startups)
            add(f'| Startup/OFF, {len(startups)} cases | '
                f'{fmt(smin, 4, " V")} – {fmt(smax, 5, " V")} | '
                f'{status(failures.get("startup") == 0)} |')
        if modes:
            add(f'| RUN↔STANDBY↔RUN | '
                f'{fmt(modes["min_V"], 4, " V")} – {fmt(modes["max_V"], 4, " V")} | '
                f'{status(modes.get("settled_ok"))} |')
        if pgood:
            add(f'| PGOOD | rising '
                f'{fmt((pgood.get("rising_equivalent_vout_V") or [None])[0], 4, " V")}, '
                f'falling {fmt((pgood.get("falling_equivalent_vout_V") or [None])[0], 4, " V")} | '
                f'{status(pgood.get("ok"))} |')
        flagged = [r for r in ac if not r.get('pm_ok')]
        if flagged:
            add('')
            add(f'AC cases flagged: **{len(flagged)}**.  These are included in '
                '`run/ac.csv`; the count is not hidden in the verdict.')
            for r in flagged[:12]:
                reason = ('invalid OP/gain' if not r.get('valid') else 'not a single downward crossing'
                          if not r.get('single_crossover') else f'PM < {PM_MIN_DEG}°')
                add(f'- `{r["name"]}` — {reason}')
            if len(flagged) > 12:
                add(f'- … and {len(flagged) - 12} more in `run/ac.csv`.')
    add('')
    add('## Exact 0↔100 mA / 100 ns load step')
    add('')
    if steps is None:
        add('Not run (`--load-steps skip` or missing results).')
    else:
        add('Provisional engineering gate: VOUT 1.62–1.98 V, recovery ≤20 µs.')
        add('')
        add('| Case | Direction | Min | Max | Recovery | Status |')
        add('|---|---|---|---|---|---|')
        for r in steps:
            add(f'| {r.get("corner")}/{r.get("temp_C")} °C/{r.get("vin_V")} V/'
                f'{r.get("cap_pF")} pF | {r.get("direction")} | '
                f'{fmt(r.get("min_V"), 4, " V")} | {fmt(r.get("max_V"), 4, " V")} | '
                f'{fmt(r.get("recovery_us"), 2, " µs")} | {status(r.get("ok"))} |')
        add('')
        add(f'Overall: **{status(load_ok)}**')
        if steps:
            add('')
            add(f'Across all {len(steps)} cases: VOUT '
                f'{fmt(min(r.get("min_V") for r in steps), 5, " V")} – '
                f'{fmt(max(r.get("max_V") for r in steps), 5, " V")}, '
                f'recovery ≤ {fmt(max(r["recovery_us"] for r in steps), 3, " µs")}.'
                if all(r.get('recovery_us') is not None for r in steps)
                else 'At least one case did not recover within the simulated interval.')
        add('')
        add('The 1.62–1.98 V gate is a provisional large-signal gate, wider than '
            'the ±3% DC band (1.746–1.854 V). If the application requires ±3% '
            'throughout the 100 ns step, the measured excursions do not meet it.')
    add('')
    add('## Additional LDO characterization (provisional)')
    add('')
    add('These benches are not part of the five-item proposal. Their gates are '
        'provisional engineering targets added from the Razavi LDO review.')
    add('')

    add('### PSRR')
    add('')
    if psrr is None:
        add('Not run.')
    else:
        rows = [r for r in psrr if 'psrr_1k_db' in r]
        passed = sum(1 for r in rows if r.get('ok'))
        add(f'{len(rows)} cases; **{passed}** meet the provisional gate '
            '(≥40 dB at 1 kHz and ≥20 dB at 1 MHz).')
        add('')
        add('| Load | Cases | 1 kHz | 1 MHz | Last ≥40 dB |')
        add('|---|---:|---|---|---|')
        for load_a in sorted({r['load_A'] for r in rows}):
            sub = [r for r in rows if r['load_A'] == load_a]
            add(f'| {load_a*1e3:g} mA | {len(sub)} | '
                f'{min(r["psrr_1k_db"] for r in sub):.1f}–'
                f'{max(r["psrr_1k_db"] for r in sub):.1f} dB | '
                f'{min(r["psrr_1m_db"] for r in sub):.1f}–'
                f'{max(r["psrr_1m_db"] for r in sub):.1f} dB | '
                f'{min(r["last_freq_40db_hz"] for r in sub)/1e3:.1f}–'
                f'{max(r["last_freq_40db_hz"] for r in sub)/1e3:.1f} kHz |')
        worst = sorted(rows, key=lambda r: r['psrr_1m_db'])[:5]
        add('')
        add('Worst 1 MHz cases:')
        add('')
        add('| Case | Load | Cap | 1 MHz | Last ≥40 dB | Status |')
        add('|---|---|---|---|---|---|')
        for r in worst:
            add(f'| {r["corner"]}/{r["temp_C"]:g} °C/{r["vin_V"]:g} V | '
                f'{r["load_A"]*1e3:g} mA | {r["cap_F"]*1e12:g} pF | '
                f'{r["psrr_1m_db"]:.1f} dB | '
                f'{r["last_freq_40db_hz"]/1e3:.1f} kHz | '
                f'{status(r.get("ok"))} |')
    add('')

    add('### Line regulation and line step')
    add('')
    if line is None:
        add('Not run.')
    elif any('error' in r for r in line_dc + line_tr):
        add('Incomplete line measurements. See `line/results.json` for failed cases.')
    else:
        if line_dc:
            add(f'DC line regulation: **{sum(1 for r in line_dc if r.get("ok"))}'
                f'/{len(line_dc)}** pass the provisional ≤5 mV/V and ≤5 mV gate; '
                f'slope {min(r["slope_mV_per_V"] for r in line_dc):.3f}–'
                f'{max(r["slope_mV_per_V"] for r in line_dc):.3f} mV/V, '
                f'max deviation {min(r["max_dev_mV"] for r in line_dc):.3f}–'
                f'{max(r["max_dev_mV"] for r in line_dc):.3f} mV.')
        if line_tr:
            add('')
            add(f'VIN step 3.3↔3.0/3.6 V, 100 ns edge: '
                f'**{sum(1 for r in line_tr if r.get("ok"))}/{len(line_tr)}** '
                f'meet the ≤{LINE_TRAN_MAX_MV:g} mV / ≤{LINE_TRAN_RECOVERY_US:g} µs gate; '
                f'deviation {min(r["deviation_mV"] for r in line_tr):.1f}–'
                f'{max(r["deviation_mV"] for r in line_tr):.1f} mV, '
                f'recovery max {fmt(max((r["recovery_us"] for r in line_tr if r["recovery_us"] is not None), default=None), 2, " µs")}.')
            worst = sorted(line_tr, key=lambda r: -r['deviation_mV'])[:5]
            add('')
            add('| Case | Load | Direction | Deviation | Recovery | Status |')
            add('|---|---|---|---|---|---|')
            for r in worst:
                add(f'| {r["corner"]}/{r["temp_C"]:g} °C | '
                    f'{r["load_A"]*1e3:g} mA | {r["direction"]} | '
                    f'{r["deviation_mV"]:.1f} mV | '
                    f'{fmt(r["recovery_us"], 2, " µs")} | {status(r.get("ok"))} |')
    add('')

    add('### Output noise')
    add('')
    if noise is None:
        add('Not run.')
    elif not any('vn_1m_nv' in r for r in noise):
        add('No valid noise measurements. See `noise/results.json`.')
    else:
        rows = [r for r in noise if 'vn_1m_nv' in r]
        add(f'{len(rows)} cases; **{sum(1 for r in rows if r.get("ok"))}** meet '
            'the provisional ≤100 µVrms (10 Hz–100 kHz) and '
            '≤100 nV/√Hz at 1 MHz gate.')
        add('')
        add(f'Integrated 10 Hz–100 kHz: '
            f'{min(r["rms_10_100k_uv"] for r in rows):.1f}–'
            f'{max(r["rms_10_100k_uv"] for r in rows):.1f} µVrms; '
            f'spot at 1 MHz: {min(r["vn_1m_nv"] for r in rows):.1f}–'
            f'{max(r["vn_1m_nv"] for r in rows):.1f} nV/√Hz.')
        worst = sorted(rows, key=lambda r: -r['rms_10_100k_uv'])[:5]
        add('')
        add('| Case | Load | Cap | 1 kHz (nV/√Hz) | 1 MHz (nV/√Hz) | Integrated | Status |')
        add('|---|---|---|---|---|---|---|')
        for r in worst:
            add(f'| {r["corner"]}/{r["temp_C"]:g} °C/{r["vin_V"]:g} V | '
                f'{r["load_A"]*1e3:g} mA | {r["cap_F"]*1e12:g} pF | '
                f'{r["vn_1k_nv"]:.1f} | {r["vn_1m_nv"]:.1f} nV/√Hz | '
                f'{r["rms_10_100k_uv"]:.1f} µVrms | '
                f'{status(r.get("ok"))} |')
    add('')

    add('## Stability validation')
    add('')
    if stability is None:
        if stability_exit not in (None, 0):
            add('The stability checker exited without results. See `stability/ERROR.txt`.')
        else:
            add('No completed stability result available.')
    else:
        add('| Selected case | Refined PM | Probe reversal | Waveform agreement | Pulses decay |')
        add('|---|---|---|---|---|')
        for r in stability:
            case = r.get('case', {})
            add(f'| {case.get("name", "?")} | '
                f'{fmt(r.get("refined_pm_deg"), 2, "°")} | '
                f'{fmt(r.get("probe_reversal_error"), 2)} | '
                f'{status(r.get("agreement_ok"))} | '
                f'{status(all(p.get("decayed") for p in r.get("pulses", [])))} |')
        add('')
        add(f'Overall: **{status(stability_ok)}**')
    add('')
    add('## Analytical loop-gain fixtures')
    add('')
    if loopgain is None:
        add('Not run.')
    else:
        add('| Fixture | PM | Closed-loop RHP poles | Status |')
        add('|---|---|---|---|')
        for r in loopgain:
            add(f'| {r.get("label")} | {fmt(r.get("min_pm_deg"), 2, "°")} | '
                f'{r.get("closed_loop_RHP_poles")} | {status(r.get("pm_ok") if r.get("label") == "stable" else True)} |')
        add('')
        add(f'Runner exit: `{exits.get("loopgain")}` (0 = all controls pass).')
    add('')
    add('## Scope and caveats')
    add('')
    add('- Only the slot PSRR check uses extracted RC. All other benches use '
        'the schematic. Neither includes package effects or mismatch.')
    add('- Physical checks are documented separately in `layout/STATUS.md`.')
    add('- PSRR, line-step and output-noise limits above are provisional; '
        'they are not part of the five-item proposal. The load\'s '
        'supply/noise sensitivity must set the final targets.')
    add('- The exact-step checker applies a 0↔100 mA external current ramp on '
        'top of the RUN preload. The 1.62–1.98 V gate is not the '
        '±3% DC band.')
    add('- The on-die NMOS load is disabled in the broad matrix (`LDENB=1`).')
    add('')
    add('## Artifacts')
    add('')
    for rel in sorted(copied):
        add(f'- `{rel}`')
    add('')
    (out / 'SUMMARY.md').write_text('\n'.join(lines) + '\n')

    print(f'wrote {out / "SUMMARY.md"}')
    print(f'wrote {out / "manifest.json"}')
    print(f'artifacts: {len(copied)} files')
    print(f'verdict: broad={status(broad_ok)} load_steps={status(load_ok)} '
          f'stability={stability_label} loopgain={status(loopgain_ok)} '
          f'psrr={status(psrr_ok)} line={status(line_ok)} noise={status(noise_ok)}')
    return int(verdict == 'FAIL')


if __name__ == '__main__':
    raise SystemExit(main())
