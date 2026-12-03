#!/usr/bin/env python3
"""Bounded read-only source helper; all outputs remain in the F10 corpus area."""
import time
START = time.monotonic()
import datetime, hashlib, json, subprocess, sys
from pathlib import Path

OUT = Path(__file__).resolve().parent
ROOT = OUT.parents[3]
LEDGER = OUT / 'COMMAND_LEDGER.jsonl'
prior = [json.loads(line) for line in LEDGER.read_text().splitlines()] if LEDGER.exists() else []
assert sum(row['elapsed_monotonic_seconds'] for row in prior) < 30
result = 'passed'
try:
    control_dir = ROOT / 'research/continuous_20261012'
    control = json.loads((control_dir / 'CONTROL.json').read_text())
    stops = [p.name for p in control_dir.iterdir() if p.name in ('STOP', 'STOP.json', 'STOP.md')]
    print('CONTROL', json.dumps({key: control.get(key) for key in ('mode', 'updated_at_utc', 'new_dispatch_allowed', 'resume_request')}, ensure_ascii=False))
    print('LIVE_STOP_FILES', stops)
    assert control['mode'] == 'active' and not stops
    if sys.argv[1] == 'discover':
        print('AUTHORIZATION_PATHS', [p.name for p in control_dir.iterdir() if 'AUTHORIZ' in p.name.upper()])
        command = ['rg', '--files', 'formal_verification_20261011', 'phase4', '-g', '*corpus*', '-g', '*coverage*', '-g', '*manual*', '-g', '*neural_table*', '-g', '*neural_experiments*', '-g', '*F10*']
        found = subprocess.run(command, cwd=ROOT, capture_output=True, text=True, timeout=5)
        print(found.stdout)
        assert found.returncode in (0, 1)
    elif sys.argv[1] == 'dedup':
        manual = json.loads((ROOT / 'formal_verification_20261011/round4/manual_semantic_reviews.json').read_text())
        for source in manual['sources']:
            for seg in source['segments']:
                s = json.dumps(seg).lower()
                if any(term in s for term in ('uniform objective', 'uniform score', 'approximate minim', 'approximate oracle', 'coreset', 'two-epsilon', '2epsilon', '2 epsilon')):
                    print('RELATED', json.dumps({'path': source['path'], 'id': seg.get('id'), 'lines': seg['lines'], 'title': seg.get('title'), 'parents': seg.get('parent_claim_ids'), 'dependencies': seg.get('dependencies'), 'hypotheses': seg.get('hypotheses'), 'scope_notes': seg.get('scope_notes')}, ensure_ascii=False))
        found = subprocess.run(['rg','--files','formal_verification_20261011','-g','*registry*.json','-g','*REGISTRY*.json','-g','claim*.json'], cwd=ROOT, capture_output=True, text=True, timeout=5)
        print(found.stdout); assert found.returncode in (0,1)
    elif sys.argv[1] == 'provenance_exact':
        import re
        paths = ['phase4/experiments/code/summarize.py', 'phase4/code/build_research_report.py']
        pattern = re.compile(r'run_summary|summary\s*=|summary\.append|DictReader|LABELS\s*=|METHODS\s*=|TASKS\s*=|out\s*=|for task in|for method in|final_risk.*mean|def main|p4\s*=')
        extra = []
        for name in paths:
            rows = (ROOT / name).read_text().splitlines()
            for i, line in enumerate(rows, 1):
                if pattern.search(line) and not ((name == paths[0] and 100 <= i <= 128) or (name == paths[1] and 20 <= i <= 30)):
                    extra.append({'path': name, 'line': i, 'text': line})
        assert len(extra) <= 38
        (OUT / 'PROVENANCE_SEARCH_ROWS.json').write_text(json.dumps(extra, indent=2) + '\n')
        print('EXTRA_PROVENANCE_LINES', json.dumps(extra, indent=2))
        manual = json.loads((ROOT / 'formal_verification_20261011/round4/manual_semantic_reviews.json').read_text())
        for source in manual['sources']:
            if source['path'] in ['phase3/manuscript/main.tex', 'phase4/new_research/evidence/manuscript/main.tex']:
                print('REVIEW_PARENTS', json.dumps({'path': source['path'], 'sha256': source['sha256'], 'segments': [{k: seg.get(k) for k in ('id','lines','title','classification','parent_claim_ids','dependencies')} for seg in source['segments']]}, ensure_ascii=False))
    elif sys.argv[1] == 'provenance':
        command = ['rg', '-n', 'neural_table|Generated from actual confirmation|Final risk & Tail risk', 'phase4', '-g', '*.py', '-g', '*.md']
        found = subprocess.run(command, cwd=ROOT, capture_output=True, text=True, timeout=5)
        print(found.stdout); assert found.returncode in (0, 1)
        manual = json.loads((ROOT / 'formal_verification_20261011/round4/manual_semantic_reviews.json').read_text())
        for source in manual['sources']:
            if source['path'].startswith('phase5/') or source['path'].endswith('neural_experiments.tex'):
                print('EXISTING_REVIEW', json.dumps({'path': source['path'], 'sha256': source['sha256'], 'segments': [{key: seg.get(key) for key in ('id', 'lines', 'title', 'classification', 'parent_claim_ids', 'dependencies')} for seg in source['segments']]}, ensure_ascii=False))
    elif sys.argv[1] == 'pending':
        coverage = json.loads((ROOT / 'formal_verification_20261011/round4/corpus_coverage.json').read_text())
        manual = json.loads((ROOT / 'formal_verification_20261011/round4/manual_semantic_reviews.json').read_text())
        print('LIVE_PRIORITY', json.dumps({k: manual[k] for k in ('next_priority_paths', 'next_task')}, ensure_ascii=False))
        print('F09_DELTA', json.dumps(coverage.get('F09_source_delta'), ensure_ascii=False))
        for group in coverage['frozen_groups']:
            if group['status'] != 'full_file_inventory_pass':
                p = ROOT / group['paths'][0]
                print('PENDING', json.dumps({**group, 'live_first_path_lines': len(p.read_bytes().splitlines()) if p.exists() else None}, ensure_ascii=False))
        for source in manual['sources']:
            if 'neural_experiments.tex' in source['path']:
                print('PARENT_EXISTING_REVIEW', json.dumps(source, ensure_ascii=False))
        command = ['rg', '-n', 'neural_table|run_summary.csv|Final risk|Tail risk', 'phase4/new_research', '-g', '*.py', '-g', '*.md', '-g', '*.tex']
        found = subprocess.run(command, cwd=ROOT, capture_output=True, text=True, timeout=5)
        print('PROVENANCE_SEARCH', found.stdout)
        assert found.returncode in (0, 1)
    elif sys.argv[1] == 'json_summary':
        for name in sys.argv[2:]:
            p = ROOT / name
            raw = p.read_bytes(); obj = json.loads(raw)
            print('JSON', name, 'SHA256', hashlib.sha256(raw).hexdigest())
            if isinstance(obj, dict):
                for key, value in obj.items():
                    print(key, json.dumps({'type': type(value).__name__, 'count': len(value), 'sample': value[:1] if isinstance(value, list) else list(value)[:12]}, ensure_ascii=False) if isinstance(value, (list, dict)) else json.dumps(value, ensure_ascii=False))
            else: print(json.dumps({'count': len(obj), 'sample': obj[:1]}, ensure_ascii=False))
    else:
        for spec in sys.argv[1:]:
            bits = spec.split('::')
            p = ROOT / bits[0]
            if p.is_dir():
                print('DIRECTORY', str(p.relative_to(ROOT)))
                print('\n'.join(q.name + ('/' if q.is_dir() else '') for q in sorted(p.iterdir())))
                continue
            raw = p.read_bytes()
            lines = raw.decode().splitlines()
            begin = int(bits[1]) if len(bits) > 1 else 1
            end = int(bits[2]) if len(bits) > 2 else len(lines)
            print('FILE', bits[0], 'SHA256', hashlib.sha256(raw).hexdigest(), 'TOTAL_LINES', len(lines))
            print('\n'.join(f'{i}: {line}' for i, line in enumerate(lines, 1) if begin <= i <= end))
except BaseException:
    result = 'failed'
    raise
finally:
    elapsed = time.monotonic() - START
    row = {'finished_utc': datetime.datetime.now(datetime.timezone.utc).isoformat(), 'command': ['python3', str(Path(__file__).resolve())] + sys.argv[1:], 'elapsed_monotonic_seconds': elapsed, 'cumulative_monotonic_seconds': sum(r['elapsed_monotonic_seconds'] for r in prior) + elapsed, 'result': result, 'compiler_checker_build_training_experiment_commands': 0, 'local_compute_threads': 1}
    with LEDGER.open('a') as stream: stream.write(json.dumps(row, ensure_ascii=False) + '\n')
    print('COMMAND_LEDGER', json.dumps(row, ensure_ascii=False))
