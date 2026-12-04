#!/usr/bin/env python3
"""Plot schematic corner measurements against the bench limits."""
import argparse
import json
from pathlib import Path

import matplotlib
matplotlib.use('Agg')
import matplotlib.pyplot as plt

from check_line import LINE_TRAN_MAX_MV
from loopgain import PM_MIN_DEG

ROOT = Path(__file__).resolve().parents[1]


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument('--results', type=Path, default=ROOT / 'results')
    args = parser.parse_args()

    def read(bench):
        path = args.results / bench / 'results.json'
        return json.loads(path.read_text()) if path.exists() else None

    run = read('run') or {}
    dc = [r for r in run.get('dc', []) if r['standby']]
    ac = [r for r in run.get('ac', []) if r['valid']]
    line = (read('line') or {}).get('transient', [])
    psrr = read('psrr') or []
    metrics = [
        (dc, 'iq_total_max_A', 1e6, 'Standby current (µA)', 20),
        (ac, 'min_pm_deg', 1, 'Phase margin, valid AC cases (°)', PM_MIN_DEG),
        (line, 'deviation_mV', 1, 'VIN-step output excursion (mV)', LINE_TRAN_MAX_MV),
        (psrr, 'psrr_1k_db', 1, 'PSRR at 1 kHz (dB)', 40),
        (psrr, 'psrr_1m_db', 1, 'PSRR at 1 MHz (dB)', 20),
        (read('noise') or [], 'rms_10_100k_uv', 1, 'Noise, 10 Hz–100 kHz (µVrms)', 100),
    ]
    fig, axes = plt.subplots(2, 3, figsize=(12, 6), constrained_layout=True)
    fig.suptitle('Slot 17 LDO · schematic characterization')
    for ax, (rows, key, scale, label, gate) in zip(axes.flat, metrics):
        values = sorted(r[key] * scale for r in rows if r.get(key) is not None)
        ax.plot(range(1, len(values) + 1), values, '.-', markersize=2)
        ax.axhline(gate, color='firebrick', linestyle='--', label=f'Limit: {gate:g}')
        ax.set(xlabel='Measured case, sorted', ylabel=label,
               title=f'{min(values):.2f}–{max(values):.2f} · {len(values)} cases'
               if values else 'No measurements')
        ax.legend()
    out = args.results / 'plots'
    out.mkdir(parents=True, exist_ok=True)
    fig.savefig(out / 'corner_summary.png', dpi=160)
    plt.close(fig)


if __name__ == '__main__':
    main()
