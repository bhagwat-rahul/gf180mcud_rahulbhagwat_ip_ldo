#!/usr/bin/env python3
"""Build the design-review figure pack from the raw characterization data.

Reads `.amp/in/run-all/` (written by sim/run_all.sh) and writes
`results/review/*.png` plus an index.  The raw decks are not committed; the
PNGs are, so the review pack is usable without re-running the matrix.

Run inside the IIC-OSIC container:

    python3 sim/make_review_plots.py
"""
import argparse
import csv
import json
from pathlib import Path

import matplotlib
matplotlib.use('Agg')
import matplotlib.pyplot as plt
import numpy as np

ROOT = Path(__file__).resolve().parents[1]
WORK_DEFAULT = ROOT / '.amp/in/run-all'
RES = ROOT / 'results'
OUT_DEFAULT = RES / 'review'

COL = {
    'blue': '#1c638c',
    'orange': '#b5651d',
    'green': '#2f7d4f',
    'red': '#a63a3a',
    'gray': '#666666',
}

plt.rcParams.update({
    'font.size': 10,
    'axes.grid': True,
    'grid.alpha': 0.22,
    'axes.titlesize': 11,
    'axes.labelsize': 10,
    'legend.fontsize': 8,
})


def load(path):
    return np.loadtxt(path, skiprows=1, ndmin=2)


def run_data_dir(work):
    """run_all.sh writes raw run data under <work>/run; hand-built trees may
    keep the same files directly under <work>."""
    run = work / 'run'
    return run if run.is_dir() else work


def interp(f, y, grid):
    return np.interp(grid, f, y)


def dc_curves(work, mode):
    """mode 0 = RUN, 1 = STANDBY. Returns (load_mA, vout, iq_uA)."""
    out = []
    for p in sorted(run_data_dir(work).glob(f'dc_*_{mode}.dat')):
        d = load(p)
        load_a = d[:, 0]
        vout = d[:, 1]
        iq = -d[:, 2] - load_a
        out.append((load_a * 1e3, vout, iq * 1e6))
    return out


def envelope(curves, xmax, n=240):
    grid = np.linspace(0, xmax, n)
    ys = np.vstack([interp(x, y, grid) for x, y, _ in curves])
    return grid, ys.min(axis=0), np.median(ys, axis=0), ys.max(axis=0)


def plot_dc_iq(work, out):
    run = dc_curves(work, 0)
    stby = dc_curves(work, 1)
    fig, axes = plt.subplots(2, 2, figsize=(13, 8), constrained_layout=True)
    for ax, curves, xmax, title in [
            (axes[0, 0], run, 100, 'RUN: VOUT vs load'),
            (axes[0, 1], stby, 1, 'STANDBY: VOUT vs load')]:
        for x, y, _ in curves:
            ax.plot(x, y, color=COL['gray'], lw=0.5, alpha=0.45)
        g, lo, med, hi = envelope(curves, xmax)
        ax.plot(g, med, color=COL['blue'], lw=2, label='median')
        ax.fill_between(g, lo, hi, color=COL['blue'], alpha=0.15, label='PVT min-max')
        ax.set(xlabel='Load current (mA)', ylabel='VOUT (V)', title=title)
        ax.set_xlim(0, xmax)
        ax.legend(loc='lower left')
    axes[0, 0].set_ylim(1.7995, 1.8015)
    axes[0, 1].set_ylim(1.800, 1.825)
    axes[0, 0].text(0.98, 0.05, '1.80040–1.80099 V over 45 PVT rows',
                    transform=axes[0, 0].transAxes, ha='right', fontsize=9)
    axes[0, 1].text(0.98, 0.05, '1.80358–1.82283 V over 45 PVT rows',
                    transform=axes[0, 1].transAxes, ha='right', fontsize=9)

    ax = axes[1, 0]
    for curves, color, label in [(run, COL['blue'], 'RUN'), (stby, COL['orange'], 'STANDBY')]:
        for x, _, y in curves:
            ax.plot(x, y, color=color, lw=0.5, alpha=0.35)
        g, lo, med, hi = envelope([(x, y, y) for x, _, y in curves],
                                  max(x.max() for x, _, _ in curves))
        ax.plot(g, med, color=color, lw=2, label=f'{label} median')
    ax.axhline(20, color=COL['red'], ls='--', lw=1, label='20 µA limit')
    ax.set(xlabel='Load current (mA)', ylabel='Quiescent current (µA)',
           title='Quiescent current: worst 19.26 µA in STANDBY')
    ax.set_xscale('symlog', linthresh=0.01)
    ax.set_xlim(0, 100)
    ax.set_ylim(13, 21)
    ax.legend(loc='upper left')

    axes[1, 1].axis('off')
    axes[1, 1].text(0.02, 0.95,
                    'DC regulation\n'
                    '• RUN 0–100 mA: 1.80040–1.80099 V\n'
                    '• STANDBY 0–1 mA: 1.80358–1.82283 V\n'
                    '• ±3% window: 1.746–1.854 V\n'
                    '• Worst IQ: 19.26 µA (limit 20 µA)\n\n'
                    'Loop gain\n'
                    '• 1,080 Tian cases, all valid\n'
                    '• Worst PM: 62.54°\n'
                    '  (ss, −40 °C, 3.6 V, 1 nF, STANDBY 0 A)\n\n'
                    'Dropout\n'
                    '• VOUT 1.80020–1.80042 V at VIN = 2.1 V, 100 mA\n'
                    '• <300 mV headroom',
                    va='top', fontsize=10, linespacing=1.5)
    fig.suptitle('DC regulation, quiescent current and loop-gain margin — full PVT',
                 fontsize=13)
    fig.savefig(out / '01_dc_iq_pm_summary.png', dpi=170)
    plt.close(fig)


def plot_pm(out, res):
    rows = list(csv.DictReader(open(res / 'run' / 'ac.csv')))
    rows = [r for r in rows if r['valid'] == 'True']
    pm = np.array([float(r['min_pm_deg']) for r in rows])
    load = np.array([float(r['load_A']) for r in rows])
    cap = np.array([float(r['cap_F']) for r in rows])

    fig, axes = plt.subplots(1, 2, figsize=(13, 5), constrained_layout=True)
    for cap_f, color, label in [(1e-11, COL['blue'], '10 pF'),
                                (1e-10, COL['orange'], '100 pF'),
                                (1e-9, COL['green'], '1 nF')]:
        m = np.isclose(cap, cap_f)
        xs = np.unique(load[m])
        lo, med, hi = [], [], []
        for x in xs:
            v = pm[m & np.isclose(load, x)]
            lo.append(v.min()); med.append(np.median(v)); hi.append(v.max())
        xx = np.where(xs == 0, 1e-6, xs)
        axes[0].plot(xx, med, marker='o', ms=4, color=color, label=label)
        axes[0].fill_between(xx, lo, hi, color=color, alpha=0.15)
    axes[0].axhline(60, color=COL['red'], ls='--', lw=1, label='60° target')
    axes[0].set_xscale('log')
    axes[0].set(xlabel='Load current (A; 0 plotted at 1 µA)', ylabel='Phase margin (deg)',
                title='PM vs load and output capacitance')
    axes[0].set_xlim(8e-7, 0.2)
    axes[0].set_ylim(55, 105)
    axes[0].legend(loc='lower left')
    axes[0].text(0.02, 0.05, 'bands: min–max over corners / temperatures / supplies',
                 transform=axes[0].transAxes, fontsize=8, color=COL['gray'])

    axes[1].hist(pm, bins=np.arange(55, 106, 2.5), color=COL['blue'], alpha=0.8)
    axes[1].axvline(60, color=COL['red'], ls='--', lw=1, label='60° target')
    axes[1].axvline(pm.min(), color=COL['orange'], ls=':', lw=1.5,
                    label=f'worst {pm.min():.2f}°')
    axes[1].set(xlabel='Phase margin (deg)', ylabel='Cases',
                title='All 1,080 Tian cases are above 60°')
    axes[1].legend(loc='upper left')
    fig.suptitle('Loop-gain margin across PVT, load and output capacitance', fontsize=13)
    fig.savefig(out / '02_phase_margin.png', dpi=170)
    plt.close(fig)


def plot_load_step(work, out):
    data = {}
    for d in ('up', 'down'):
        matches = sorted((work / 'load-steps').glob(
            f'step_typical_27*_3.3_100*_{d}.dat'))
        if not matches:
            raise SystemExit(f'nominal {d} load-step data not found under '
                             f'{work / "load-steps"}')
        a = load(matches[0])
        data[d] = (a[:, 0] * 1e6, a[:, 1], a[:, 5] * 1e3)

    fig, axes = plt.subplots(2, 1, figsize=(12, 7), constrained_layout=True)
    for d, color in [('up', COL['blue']), ('down', COL['orange'])]:
        t, v, i = data[d]
        axes[0].plot(t, v, color=color, lw=1.6, label=f'{d} step')
        axes[1].plot(t, v, color=color, lw=1.8, label=f'{d} step')
    for ax in axes:
        ax.axhspan(1.71, 1.89, color=COL['orange'], alpha=0.06, label='±5%')
        ax.axhspan(1.746, 1.854, color=COL['green'], alpha=0.10, label='±3%')
        ax.axhline(1.8, color=COL['gray'], lw=0.8, ls=':')
        ax.set_ylabel('VOUT (V)')
    axes[0].set(xlabel='Time (µs)',
                title='0↔100 mA, 100 ns edge — full settling window')
    axes[0].set_xlim(0, 10)
    axes[0].legend(ncol=4, loc='lower right')
    axes[1].set(xlabel='Time (µs)',
                title='Zoom: 66 mV droop / 81 mV overshoot; recovery <0.1 µs')
    axes[1].set_xlim(4.98, 5.30)
    axes[1].set_ylim(1.70, 1.91)
    axes[1].legend(loc='lower right')
    ax_i = axes[1].twinx()
    for d, color in [('up', COL['blue']), ('down', COL['orange'])]:
        t, _, i = data[d]
        ax_i.plot(t, i, color=color, lw=0.9, ls='--', alpha=0.55,
                  label=f'{d} load')
    ax_i.set_ylabel('Load current (mA)', color=COL['gray'])
    ax_i.set_ylim(-5, 105)
    ax_i.grid(False)
    ax_i.legend(loc='upper right')
    fig.suptitle('Exact 0↔100 mA / 100 ns load step from a settled RUN point',
                 fontsize=13)
    fig.savefig(out / '03_load_step_100ns.png', dpi=170)
    plt.close(fig)


def psrr_curve(path):
    a = load(path)
    f = a[:, 0]
    v = np.hypot(a[:, 1], a[:, 2])
    return f, -20.0 * np.log10(np.maximum(v, 1e-30))


def plot_psrr(work, out):
    fig, axes = plt.subplots(1, 2, figsize=(13, 5), constrained_layout=True)
    nominal = [
        ('0 mA', work / 'psrr' / 'psrr_typical_27_3.3_0_1e-10.dat', COL['blue']),
        ('1 mA', work / 'psrr' / 'psrr_typical_27_3.3_0.001_1e-10.dat', COL['orange']),
        ('10 mA', ROOT / '.amp/in/research/psrr_10ma' /
         'psrr_typical_27_3.3_0.01_1e-10.dat', COL['green']),
        ('100 mA', work / 'psrr' / 'psrr_typical_27_3.3_0.1_1e-10.dat', COL['red']),
    ]
    for label, path, color in nominal:
        if not path.exists():
            continue
        f, p = psrr_curve(path)
        axes[0].semilogx(f, p, color=color, lw=1.5, label=label)
    for ax in axes:
        ax.axhline(40, color=COL['gray'], ls='--', lw=0.9, label='40 dB')
        ax.axhline(20, color=COL['gray'], ls=':', lw=0.9, label='20 dB')
        ax.axvline(1e3, color='k', lw=0.6, alpha=0.25)
        ax.axvline(1e6, color='k', lw=0.6, alpha=0.25)
        ax.set(xlabel='Frequency (Hz)', ylabel='PSRR (dB)')
        ax.set_xlim(10, 1e7)
        ax.set_ylim(0, 80)
    axes[0].set(title='Nominal 27 °C / 3.3 V / 100 pF')
    axes[0].legend(loc='upper right', ncol=2)
    axes[0].text(1e3, 4, '1 kHz', ha='center', fontsize=8)
    axes[0].text(1e6, 4, '1 MHz', ha='center', fontsize=8)

    files = sorted((work / 'psrr').glob('psrr_*_0.1_1e-10.dat'))
    if files:
        curves = [psrr_curve(p) for p in files]
        f = curves[0][0]
        stack = np.vstack([interp(fi, pi, f) for fi, pi in curves])
        axes[1].fill_between(f, stack.min(axis=0), stack.max(axis=0),
                             color=COL['blue'], alpha=0.18, label='PVT min-max')
        axes[1].semilogx(f, np.median(stack, axis=0), color=COL['blue'],
                         lw=2, label='median')
        axes[1].set(title=f'100 mA / 100 pF: {len(files)} PVT cases')
        axes[1].legend(loc='upper right')
    fig.suptitle('PSRR: 73.1 dB at 1 kHz, 44.2 dB at 100 kHz, 22.3 dB at 1 MHz (100 mA)',
                 fontsize=13)
    fig.savefig(out / '04_psrr.png', dpi=170)
    plt.close(fig)


def noise_curve(path):
    a = load(path)
    return a[:, 0], a[:, 2]


def rms(f, vn, f_hi):
    mask = f <= f_hi
    trap = getattr(np, 'trapezoid', None) or getattr(np, 'trapz')
    return float(np.sqrt(trap(vn[mask] ** 2, f[mask])))


def plot_noise(work, out):
    nominal = [
        ('0 mA', work / 'noise' / 'noise_typical_27_3.3_0_1e-10.dat', COL['blue']),
        ('1 mA', work / 'noise' / 'noise_typical_27_3.3_0.001_1e-10.dat', COL['orange']),
        ('10 mA', ROOT / '.amp/in/research/noise_10ma' /
         'noise_typical_27_3.3_0.01_1e-10.dat', COL['green']),
        ('100 mA', work / 'noise' / 'noise_typical_27_3.3_0.1_1e-10.dat', COL['red']),
    ]
    fig, axes = plt.subplots(1, 2, figsize=(13, 5), constrained_layout=True)
    labels, rms_uv = [], []
    for label, path, color in nominal:
        if not path.exists():
            continue
        f, vn = noise_curve(path)
        axes[0].loglog(f, vn * 1e9, color=color, lw=1.5, label=label)
        labels.append(label)
        rms_uv.append(rms(f, vn, 1e5) * 1e6)
    axes[0].set(xlabel='Frequency (Hz)', ylabel='Noise density (nV/√Hz)',
                title='Output noise spectral density')
    axes[0].set_xlim(10, 1e6)
    axes[0].set_ylim(10, 3000)
    axes[0].legend(loc='upper right', ncol=2)

    axes[1].bar(labels, rms_uv, color=COL['blue'], alpha=0.85)
    axes[1].axhline(100, color=COL['red'], ls='--', lw=1, label='100 µVrms gate')
    for i, v in enumerate(rms_uv):
        axes[1].text(i, v + 2, f'{v:.1f}', ha='center', fontsize=9)
    axes[1].set(ylabel='Integrated RMS (µVrms)', title='10 Hz–100 kHz integrated noise')
    axes[1].set_ylim(0, 110)
    axes[1].legend(loc='upper left')
    fig.suptitle('Output noise: 27.7–34.8 µVrms (10 Hz–100 kHz), 10.6–19.5 nV/√Hz at 1 MHz',
                 fontsize=13)
    fig.savefig(out / '05_noise.png', dpi=170)
    plt.close(fig)


def plot_noise_pvt(work, res, out):
    files = sorted((work / 'noise').glob('noise_*_0.1_1e-10.dat'))
    fig, axes = plt.subplots(1, 2, figsize=(13, 5), constrained_layout=True)
    if files:
        curves = [noise_curve(p) for p in files]
        f = curves[0][0]
        stack = np.vstack([interp(fi, vi, f) for fi, vi in curves])
        axes[0].fill_between(f, stack.min(axis=0) * 1e9,
                             stack.max(axis=0) * 1e9,
                             color=COL['blue'], alpha=0.18,
                             label='PVT min-max')
        axes[0].loglog(f, np.median(stack, axis=0) * 1e9,
                       color=COL['blue'], lw=2, label='median')
        axes[0].set(title=f'100 mA / 100 pF: {len(files)} PVT cases')
    axes[0].set(xlabel='Frequency (Hz)', ylabel='Noise density (nV/√Hz)')
    axes[0].set_xlim(10, 1e6)
    axes[0].set_ylim(10, 3000)
    axes[0].legend(loc='upper right')

    rows = json.load(open(res / 'noise' / 'results.json'))
    rms = [r['rms_10_100k_uv'] for r in rows if 'rms_10_100k_uv' in r]
    if rms:
        axes[1].hist(rms, bins=np.arange(0, 40, 1), color=COL['blue'], alpha=0.85)
        axes[1].axvline(100, color=COL['red'], ls='--', lw=1,
                        label='100 µVrms gate')
        axes[1].set_xlim(0, 110)
        axes[1].set(xlabel='Integrated RMS, 10 Hz–100 kHz (µVrms)',
                    ylabel='Cases',
                    title=f'All {len(rms)} cases are below 35 µVrms')
        axes[1].text(0.98, 0.95,
                     f'range {min(rms):.1f}–{max(rms):.1f} µVrms\n'
                     f'1 MHz spot 10.6–19.5 nV/√Hz',
                     transform=axes[1].transAxes, ha='right', va='top',
                     fontsize=9)
        axes[1].legend(loc='center right')
    fig.suptitle('Noise across PVT: 27.7–34.8 µVrms; 10.6–19.5 nV/√Hz at 1 MHz',
                 fontsize=13)
    fig.savefig(out / '05b_noise_pvt.png', dpi=170)
    plt.close(fig)


def plot_line_pvt(res, out):
    rows = [r for r in json.load(open(res / 'line' / 'results.json'))['transient']
            if 'deviation_mV' in r]
    fig, axes = plt.subplots(1, 2, figsize=(13, 5), constrained_layout=True)

    groups = [
        ('0 mA up', lambda r: r['load_A'] == 0 and r['direction'] == 'up'),
        ('0 mA down', lambda r: r['load_A'] == 0 and r['direction'] == 'down'),
        ('100 mA up', lambda r: r['load_A'] == 0.1 and r['direction'] == 'up'),
        ('100 mA down', lambda r: r['load_A'] == 0.1 and r['direction'] == 'down'),
    ]
    data = [[r['deviation_mV'] for r in rows if pred(r)] for _, pred in groups]
    axes[0].boxplot(data, tick_labels=[g[0] for g in groups], patch_artist=True,
                    boxprops={'facecolor': '#cfe0ea', 'color': COL['blue']},
                    medianprops={'color': COL['blue'], 'lw': 2},
                    whiskerprops={'color': COL['blue']},
                    capprops={'color': COL['blue']},
                    flierprops={'marker': 'o', 'ms': 3,
                                'markerfacecolor': COL['orange'],
                                'markeredgecolor': COL['orange']})
    axes[0].axhline(20, color=COL['red'], ls='--', lw=1,
                    label='20 mV provisional gate')
    axes[0].set(ylabel='Peak deviation (mV)',
                title='60 PVT line steps, 0.3 V / 100 ns')
    axes[0].legend(loc='upper right')
    axes[0].text(0.02, 0.95,
                 '0 mA: 57–132 mV\n100 mA: 26–71 mV',
                 transform=axes[0].transAxes, va='top', fontsize=9)

    corners = ['typical', 'ff', 'ss', 'fs', 'sf']
    xpos = {c: i for i, c in enumerate(corners)}
    load_color = {0: COL['blue'], 0.1: COL['orange']}
    temp_marker = {-40: 'o', 27: 's', 125: '^'}
    for load in (0, 0.1):
        for temp in (-40, 27, 125):
            sub = [r for r in rows if r['load_A'] == load and r['temp_C'] == temp]
            xs = [xpos[r['corner']] + (0.08 if load == 0 else -0.08) for r in sub]
            ys = [r['deviation_mV'] for r in sub]
            axes[1].scatter(xs, ys, s=28, marker=temp_marker[temp],
                            color=load_color[load], alpha=0.8,
                            label=f'{load*1e3:g} mA, {temp:g} °C')
    axes[1].axhline(20, color=COL['red'], ls='--', lw=1)
    axes[1].set_xticks(range(len(corners)))
    axes[1].set_xticklabels(corners)
    axes[1].set(xlabel='Corner', ylabel='Peak deviation (mV)',
                title='Corner/temperature/load distribution')
    axes[1].legend(ncol=2, fontsize=7, loc='upper right')
    fig.suptitle('Line-step PVT: worst 132 mV at 0 mA/125 °C; all 60 above the 20 mV gate',
                 fontsize=13)
    fig.savefig(out / '06b_line_pvt.png', dpi=170)
    plt.close(fig)


def plot_line_step(work, out):
    fig, axes = plt.subplots(1, 2, figsize=(13, 5), constrained_layout=True)
    ax_vin = axes[0].twinx()
    for d, color in [('up', COL['blue']), ('down', COL['orange'])]:
        path = work / 'line' / f'line_tran_typical_27_0.1_{d}_100.dat'
        if not path.exists():
            continue
        a = load(path)
        t = (a[:, 0] - 50e-6) * 1e9
        vout = a[:, 1]
        axes[0].plot(t, vout, color=color, lw=1.6, label=f'VOUT {d}')
        vin = 3.3 + (0.3 if d == 'up' else -0.3) * np.clip((a[:, 0] - 50e-6) / 100e-9, 0, 1)
        ax_vin.plot(t, vin, color=color, lw=0.8, ls='--', alpha=0.45,
                    label=f'VIN {d}')
    axes[0].axhline(1.8, color=COL['gray'], lw=0.8, ls=':')
    axes[0].set(xlabel='Time from edge (ns)', ylabel='VOUT (V)',
                title='100 mA, typical/27 °C, 0.3 V / 100 ns')
    axes[0].set_xlim(-50, 250)
    axes[0].set_ylim(1.74, 1.88)
    axes[0].legend(loc='lower right')
    ax_vin.set_ylabel('VIN (V)', color=COL['gray'])
    ax_vin.set_ylim(2.95, 3.65)
    ax_vin.grid(False)
    ax_vin.legend(loc='upper right')

    edges = ['100 ns', '1 µs', '10 µs']
    vals = []
    nominal_100 = []
    for d in ('up', 'down'):
        a = load(work / 'line' / f'line_tran_typical_27_0.1_{d}_100.dat')
        pre = np.interp(49e-6, a[:, 0], a[:, 1])
        act = (a[:, 0] >= 50e-6) & (a[:, 0] <= 130e-6)
        nominal_100.append(float(np.max(np.abs(a[act, 1] - pre))) * 1e3)
    vals.append(max(nominal_100))
    for d in ('1us', '10us'):
        j = ROOT / '.amp/in/research' / f'line_{d}' / 'results.json'
        if j.exists():
            tr = json.load(open(j))['transient']
            sub = [r for r in tr if r.get('load_A') == 0.1 and
                   r.get('corner') == 'typical' and r.get('temp_C') == 27]
            vals.append(max(r['deviation_mV'] for r in sub) if sub else np.nan)
        else:
            vals.append(np.nan)
    axes[1].bar(edges, vals, color=COL['blue'], alpha=0.85)
    for i, v in enumerate(vals):
        if np.isfinite(v):
            axes[1].text(i, v + 1, f'{v:.1f}', ha='center', fontsize=9)
    axes[1].set(ylabel='Peak deviation (mV)',
                title='100 mA, typical/27 °C: deviation vs edge')
    axes[1].set_ylim(0, max(v for v in vals if np.isfinite(v)) * 1.25)
    axes[1].text(0.02, 0.95,
                 'Full 100 ns PVT range: 26–132 mV\n'
                 '(worst at 0 mA / 125 °C)',
                 transform=axes[1].transAxes, va='top', fontsize=9)
    fig.suptitle('Line step: 40 mV at 100 ns/100 mA, ≤10 mV at 1 µs, <1 mV at 10 µs',
                 fontsize=13)
    fig.savefig(out / '06_line_step.png', dpi=170)
    plt.close(fig)


def plot_dropout_startup(work, out):
    fig, axes = plt.subplots(1, 2, figsize=(13, 5), constrained_layout=True)
    files = sorted(run_data_dir(work).glob('drop_*.dat'))
    for p in files:
        a = load(p)
        axes[0].plot(a[:, 0], a[:, 1], color=COL['gray'], lw=0.7, alpha=0.45)
    axes[0].axvline(2.1, color=COL['red'], ls='--', lw=1, label='VIN = 2.1 V')
    axes[0].axhline(1.8, color=COL['blue'], ls=':', lw=1, label='VOUT = 1.8 V')
    axes[0].set(xlabel='VIN (V)', ylabel='VOUT (V)',
                title=f'Dropout: {len(files)} PVT sweeps, 100 mA')
    axes[0].set_xlim(1.7, 3.3)
    axes[0].set_ylim(1.60, 1.85)
    axes[0].legend(loc='lower right')
    axes[0].text(0.02, 0.95,
                 'At VIN = 2.1 V: 1.80020–1.80042 V\n'
                 'Dropout < 300 mV',
                 transform=axes[0].transAxes, va='top', fontsize=9)

    ax_pg = axes[1].twinx()
    for name, label, color, ls in [
            ('startup_no_load', 'no load', COL['blue'], '-'),
            ('startup_100mA', '100 mA', COL['orange'], '--')]:
        p = run_data_dir(work) / f'{name}.dat'
        if not p.exists():
            continue
        a = load(p)
        axes[1].plot(a[:, 0] * 1e6, a[:, 1], color=color, lw=1.5, ls=ls,
                     label=f'VOUT {label}')
        ax_pg.plot(a[:, 0] * 1e6, a[:, 2], color=color, lw=0.9, ls=':',
                   alpha=0.7, label=f'PGOOD {label}')
    axes[1].axhline(1.8, color=COL['gray'], lw=0.8, ls=':')
    axes[1].set(xlabel='Time (µs)', ylabel='VOUT (V)',
                title='Startup: 99% at ~34 µs (no load / 100 mA)')
    axes[1].set_xlim(0, 160)
    axes[1].set_ylim(0, 1.9)
    axes[1].legend(loc='lower right')
    ax_pg.set_ylabel('PGOOD (V)')
    ax_pg.set_ylim(0, 3.6)
    ax_pg.grid(False)
    axes[1].text(0.02, 0.92, 'dotted: PGOOD', transform=axes[1].transAxes,
                 fontsize=8, color=COL['gray'])
    fig.suptitle('Dropout and startup: <300 mV at 100 mA; soft-start reaches 99% in ~34 µs',
                 fontsize=13)
    fig.savefig(out / '07_dropout_startup.png', dpi=170)
    plt.close(fig)


def plot_floorplan(out):
    top = plt.imread(ROOT / 'layout' / 'ldo_top.png')
    caps = plt.imread(ROOT / 'layout' / 'ldo_caps.png')
    fig, axes = plt.subplots(1, 2, figsize=(16, 5), constrained_layout=True)
    axes[0].imshow(top)
    axes[0].set_title('Active blocks under the MIM overlay — 1,246.85 × 382.20 µm')
    axes[0].axis('off')
    axes[1].imshow(caps)
    axes[1].set_title('MIM layout overlay — 484.7k µm²; schematic needs 504 pF / 0.252 mm²')
    axes[1].axis('off')
    fig.suptitle('Die floorplan: cap banks on m4/m5 over m1–m3 active circuitry',
                 fontsize=13)
    fig.savefig(out / '08_floorplan.png', dpi=170)
    plt.close(fig)


def main():
    p = argparse.ArgumentParser(description=__doc__)
    p.add_argument('--work', type=Path, default=WORK_DEFAULT)
    p.add_argument('--results', type=Path, default=RES)
    p.add_argument('--out', type=Path, default=OUT_DEFAULT)
    args = p.parse_args()
    work = args.work.resolve()
    res = args.results.resolve()
    out = args.out.resolve()
    out.mkdir(parents=True, exist_ok=True)
    if not (run_data_dir(work) / 'dc_typical_27_3.3_0.dat').exists():
        raise SystemExit(f'raw characterization data not found under {work}; '
                         'run sim/run_all.sh --full first')
    plot_dc_iq(work, out)
    plot_pm(out, res)
    plot_load_step(work, out)
    plot_psrr(work, out)
    plot_noise(work, out)
    plot_noise_pvt(work, res, out)
    plot_line_step(work, out)
    plot_line_pvt(res, out)
    plot_dropout_startup(work, out)
    plot_floorplan(out)
    print(f'wrote review figures to {out}')


if __name__ == '__main__':
    main()
