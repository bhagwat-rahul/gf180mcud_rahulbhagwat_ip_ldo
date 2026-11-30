#!/usr/bin/env python3
"""Summarize a full run.py matrix for the cap study."""
import json
import sys
from pathlib import Path

path = Path(sys.argv[1] if len(sys.argv) > 1 else
            '.amp/cap_sweep/full_candidate3/results.json')
j = json.load(open(path))
ac = [r for r in j['ac'] if r.get('valid')]
worst = min(ac, key=lambda r: r['min_pm_deg'])
dc = j['dc']
print(json.dumps({
    'file': str(path),
    'ac_cases': len(ac),
    'worst_pm': worst['min_pm_deg'],
    'worst_case': {k: worst[k] for k in
                   ('corner', 'temp_C', 'vin_V', 'cap_F', 'load_A',
                    'standby', 'min_pm_deg', 'pm_ok')},
    'dc': {
        'run_min_V': min(r['vout_min_V'] for r in dc if not r['standby']),
        'run_max_V': max(r['vout_max_V'] for r in dc if not r['standby']),
        'stby_min_V': min(r['vout_min_V'] for r in dc if r['standby']),
        'stby_max_V': max(r['vout_max_V'] for r in dc if r['standby']),
        'worst_iq_A': max(r['iq_total_max_A'] for r in dc),
    },
    'dropout': {
        'min_V': min(r['vout_at_2p1V'] for r in j['dropout']),
        'max_V': max(r['vout_at_2p1V'] for r in j['dropout']),
        'failures': sum(not r['headroom_300mV_ok'] for r in j['dropout']),
    },
    'transient_failures': [r for r in j['transient']
                           if not r.get('ok', r.get('settled_ok', True))],
    'failures': j['failures'],
}, indent=2) + '\n')
