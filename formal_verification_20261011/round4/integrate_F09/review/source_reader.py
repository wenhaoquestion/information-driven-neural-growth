#!/usr/bin/env python3
"""Read-only source discovery and review; records the original 15-second command budget."""
import datetime, hashlib, json, subprocess, sys, time
from pathlib import Path
START = time.monotonic()
START_UTC = datetime.datetime.now(datetime.timezone.utc).isoformat()
OUT = Path(__file__).resolve().parent
ROOT = OUT.parents[3]
LEDGER = OUT / 'DG_COMMAND_LEDGER.jsonl'
prior = [json.loads(s) for s in LEDGER.read_text().splitlines()] if LEDGER.exists() else []
assert sum(x['elapsed_monotonic_seconds'] for x in prior) < 15
result = 'passed'
try:
    c = ROOT / 'research/continuous_20261012'
    control = json.loads((c / 'CONTROL.json').read_text())
    assert control['mode'] == 'active' and not any((c / n).exists() for n in ['STOP', 'STOP.json'])
    print('CONTROL', json.dumps({'mode': control['mode'], 'updated_at_utc': control['updated_at_utc'], 'live_stop_absent': True}))
    if sys.argv[1] == 'discover':
        command = ['rg', '--files', '-g', '*DG*', '-g', '*PROOF_NOTE*', '-g', '*SOURCE_INTERFACE*', '-g', '*DELETE_GAUGE*', '-g', '*main.tex']
        q = subprocess.run(command, cwd=ROOT, capture_output=True, text=True, timeout=5)
        print(q.stdout)
        assert q.returncode in [0, 1]
    elif sys.argv[1] == 'headings':
        p = ROOT / sys.argv[2]
        for i, line in enumerate(p.read_text().splitlines(), 1):
            if line.startswith(('\\section', '\\subsection', '\\subsubsection', '\\appendix', '\\bibitem')):
                print(f'{i}: {line}')
    else:
        for spec in sys.argv[1:]:
            bits = spec.split('::'); p = ROOT / bits[0]
            if p.is_dir():
                print('DIRECTORY', p.relative_to(ROOT)); print('\n'.join(x.name + ('/' if x.is_dir() else '') for x in sorted(p.iterdir()))); continue
            raw = p.read_bytes(); lines = raw.decode().splitlines()
            first = int(bits[1]) if len(bits) > 1 else 1; last = int(bits[2]) if len(bits) > 2 else len(lines)
            print('FILE', p.relative_to(ROOT), 'SHA256', hashlib.sha256(raw).hexdigest(), 'TOTAL_LINES', len(lines))
            print('\n'.join(f'{i}: {s}' for i, s in enumerate(lines, 1) if first <= i <= last))
except BaseException:
    result = 'failed'; raise
finally:
    elapsed = time.monotonic() - START
    prior_now = [json.loads(s) for s in LEDGER.read_text().splitlines()] if LEDGER.exists() else []
    row = {'started_utc': START_UTC, 'finished_utc': datetime.datetime.now(datetime.timezone.utc).isoformat(), 'command': ['python3', str(Path(__file__).resolve())] + sys.argv[1:], 'elapsed_monotonic_seconds': elapsed, 'cumulative_monotonic_seconds': sum(x['elapsed_monotonic_seconds'] for x in prior_now) + elapsed, 'result': result, 'compiler_checker_build_experiment_commands': 0, 'local_compute_threads': 1}
    with LEDGER.open('a') as f: f.write(json.dumps(row, ensure_ascii=False) + '\n')
    print('COMMAND_LEDGER', json.dumps(row, ensure_ascii=False))
