#!/usr/bin/env python3
"""Export worst-case margins from one saved run_all.sh bundle, without simulation."""
import argparse
import csv
import hashlib
import json
import math
from pathlib import Path

from check_line import (LINE_DEV_MAX_MV, LINE_SLOPE_MAX_MV_PER_V,
                        LINE_TRAN_MAX_MV, LINE_TRAN_RECOVERY_US)
from check_load_steps import RECOVERY, TRANSIENT_HIGH, TRANSIENT_LOW
from check_noise import NOISE_1M_MAX_NV, NOISE_RMS_MAX_UV
from check_psrr import PSRR_1K_MIN, PSRR_1M_MIN
from loopgain import PM_MIN_DEG
from run import HIGH, LOW, STANDBY_IQ_MAX, STARTUP_MIN


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument('--results', type=Path, default=Path('results'))
    parser.add_argument('--out', type=Path, default=Path('verification/performance'))
    args = parser.parse_args()
    source = args.results / 'manifest.json'
    if not source.is_file():
        parser.error(f'No {source}. Run make test first or set RESULTS to a saved bundle.')
    raw = source.read_bytes()
    manifest = json.loads(raw)
    exits = manifest['step_exit_codes']
    hashes = manifest['artifact_sha256']
    benches = 'run load-steps line psrr slot-psrr noise stability loopgain load-codes'.split()
    data = {}
    missing = []
    for bench in benches:
        rel = 'load-codes.log' if bench == 'load-codes' else f'{bench}/results.json'
        if rel not in hashes or exits.get(bench) is None:
            missing.append(bench)
            continue
        payload = (args.results / rel).read_bytes()
        if hashlib.sha256(payload).hexdigest() != hashes[rel]:
            parser.error(f'{rel} does not match the saved manifest; refusing mixed results')
        if bench != 'load-codes':
            data[bench] = json.loads(payload)

    rows = []

    def metric(label, cases, key, op, limit, unit, scale=1):
        values = []
        for case in cases:
            value = case.get(key)
            if value is None or not math.isfinite(value):
                continue
            value *= scale
            margin = value - limit if op == '≥' else limit - value
            name = case.get('name', '')
            if 'corner' in case:
                name = f"{case['corner']} {case['temp_C']:g} °C"
                for field, factor, suffix in [('vin_V', 1, 'V'), ('load_A', 1e3, 'mA'),
                                              ('cap_F', 1e12, 'pF'), ('cap_pF', 1, 'pF')]:
                    if field in case:
                        name += f' / {case[field] * factor:g} {suffix}'
                if 'standby' in case:
                    name += ' / STBY' if case['standby'] else ' / RUN'
                if 'direction' in case:
                    name += ' / ' + case['direction']
            values.append((margin, value, name))
        if len(values) != len(cases) or not values:
            rows.append([label, op, limit, unit, '', '', '', 'N/A'])
            return
        margin, value, name = min(values)
        ok = margin > 0 if op == '<' else margin >= 0
        rows.append([label, op, limit, unit, f'{value:.7g}', f'{margin:.6g}', name,
                     'PASS' if ok else 'FAIL'])

    run = data.get('run', {})
    for standby, mode in [(False, 'RUN'), (True, 'Standby')]:
        dc = [r for r in run.get('dc', []) if r['standby'] == standby]
        metric(mode + ' minimum', dc, 'vout_min_V', '≥', LOW, 'V')
        metric(mode + ' maximum', dc, 'vout_max_V', '≤', HIGH, 'V')
        if standby:
            metric('Standby IQ', dc, 'iq_total_max_A', '≤', STANDBY_IQ_MAX * 1e6, 'µA', 1e6)
    for op, limit in [('≥', LOW), ('≤', HIGH)]:
        metric('Dropout at 2.1 V', run.get('dropout', []), 'vout_at_2p1V', op, limit, 'V')
    metric('Phase margin', run.get('ac', []), 'min_pm_deg', '≥', PM_MIN_DEG, '°')
    errors = [dict(r['case'], error=max(e for group in r['waveform_errors'].values() for e in group))
              for r in data.get('stability', [])]
    metric('Pulse waveform error', errors, 'error', '<', 5, '%', 100)
    modes = [r for r in run.get('transient', []) if r['name'] == 'modes']
    metric('Mode change minimum', modes, 'min_V', '≥', LOW, 'V')
    metric('Mode change maximum', modes, 'max_V', '≤', HIGH, 'V')
    starts = [r for r in run.get('transient', []) if r['name'].startswith('startup_')]
    metric('Startup minimum', starts, 'min_V', '≥', STARTUP_MIN, 'V')
    metric('Startup maximum', starts, 'max_V', '≤', HIGH, 'V')
    metric('Discharge', starts, 'discharge_90pct_us', '<', 10, 'µs')
    metric('OFF output', starts, 'off_V', '<', 10, 'mV', 1e3)
    steps = data.get('load-steps', [])
    metric('Load step minimum', steps, 'min_V', '≥', TRANSIENT_LOW, 'V')
    metric('Load step maximum', steps, 'max_V', '≤', TRANSIENT_HIGH, 'V')
    metric('Load recovery', steps, 'recovery_us', '≤', RECOVERY * 1e6, 'µs')
    line = data.get('line', {})
    dc = line.get('dc', [])
    for r in dc:
        if 'slope_mV_per_V' in r:
            r['abs_slope'] = abs(r['slope_mV_per_V'])
    metric('Absolute line slope', dc, 'abs_slope', '≤', LINE_SLOPE_MAX_MV_PER_V, 'mV/V')
    metric('Line deviation', dc, 'max_dev_mV', '≤', LINE_DEV_MAX_MV, 'mV')
    pulses = line.get('transient', [])
    metric('VIN excursion', pulses, 'deviation_mV', '≤', LINE_TRAN_MAX_MV, 'mV')
    metric('VIN recovery', pulses, 'recovery_us', '≤', LINE_TRAN_RECOVERY_US, 'µs')
    for bench, label in [('psrr', 'Schematic'), ('slot-psrr', 'Extracted')]:
        metric(label + ' PSRR 1 kHz', data.get(bench, []), 'psrr_1k_db', '≥', PSRR_1K_MIN, 'dB')
        metric(label + ' PSRR 1 MHz', data.get(bench, []), 'psrr_1m_db', '≥', PSRR_1M_MIN, 'dB')
    noise = data.get('noise', [])
    metric('Noise 10 Hz–100 kHz', noise, 'rms_10_100k_uv', '≤', NOISE_RMS_MAX_UV, 'µVrms')
    metric('Noise 1 MHz', noise, 'vn_1m_nv', '≤', NOISE_1M_MAX_NV, 'nV/√Hz')

    verdict = manifest.get('electrical_verdict', 'PARTIAL')
    failed = [b for b in benches if exits.get(b)]
    if failed or any(r[-1] == 'FAIL' for r in rows):
        verdict = 'FAIL'
    elif verdict != 'FAIL' and (missing or manifest['mode'] != 'full' or
                                manifest['load_steps'] != 'full' or any(r[-1] == 'N/A' for r in rows)):
        verdict = 'PARTIAL'
    header = ['Metric', 'Rule', 'Limit', 'Unit', 'Worst', 'Margin', 'Case', 'Status']
    out = args.out
    out.mkdir(parents=True, exist_ok=True)
    (out / 'manifest.json').write_bytes(raw)
    with (out / 'margins.csv').open('w', newline='') as f:
        csv.writer(f, lineterminator='\n').writerows([header, *rows])

    # Keep the measurements reviewers need, without waveforms or nested crossing data.
    tables = []
    def export(name, cases, fields):
        path = out / f'{name}.csv'
        if not cases:
            path.unlink(missing_ok=True)
            return
        columns = ['corner', 'temp_C', *fields.split()]
        with path.open('w', newline='') as f:
            writer = csv.writer(f, lineterminator='\n')
            writer.writerow(columns)
            for case in cases:
                writer.writerow(f'{v:.9g}' if isinstance(v, float) else v
                                for v in (case.get(k) for k in columns))
        tables.append(f'[{name} ({len(cases)})]({path.name})')

    export('dc', run.get('dc'), 'vin_V standby vout_min_V vout_max_V iq_total_max_A dc_ok iq_ok')
    export('dropout', run.get('dropout'), 'vout_at_2p1V lowest_VIN_in_band headroom_300mV_ok')
    export('ac', run.get('ac'), 'vin_V standby load_A cap_F min_pm_deg valid single_crossover pm_ok')
    export('load-steps', steps, 'vin_V cap_pF direction min_V max_V recovery_us ok')
    export('line', dc, 'load_A slope_mV_per_V max_dev_mV ok')
    export('vin-steps', pulses, 'load_A direction deviation_mV recovery_us ok')
    for bench in ('psrr', 'slot-psrr'):
        export(bench, data.get(bench), 'vin_V load_A cap_F psrr_1k_db psrr_1m_db ok')
    export('noise', noise, 'vin_V load_A cap_F rms_10_100k_uv vn_1m_nv ok')
    dirty = ' (dirty)' if manifest['git_dirty_at_generation'] else ''
    lines = ['# Slot 17 LDO performance', '', f'Saved electrical suite: **{verdict}**. '
             f"Run: {manifest['mode']}. Load steps: {manifest['load_steps']}.", '',
             f"{manifest['generated_utc']} · `{manifest['git_sha']}`{dirty} · {manifest['pdk']}", '',
             f"Failed benches: {', '.join(failed) or 'none'}. Missing: {', '.join(missing) or 'none'}.", '',
             'Margins use the current limits. Positive means headroom. The suite also checks '
             'waveforms, crossings, mode changes, PGOOD and load codes.', '',
             '[Margins CSV](margins.csv) · [Original run manifest](manifest.json)', '',
             'Per-corner CSVs (case counts): ' + ' · '.join(tables), '',
             '| ' + ' | '.join(header) + ' |', '|' + '---|' * len(header)]
    lines.extend('| ' + ' | '.join(map(str, row)) + ' |' for row in rows)
    (out / 'README.md').write_text('\n'.join(lines) + '\n')
    print(f'{verdict}: {out / "README.md"}')


if __name__ == '__main__':
    main()
