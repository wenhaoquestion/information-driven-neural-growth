"""Read-only integrity checks; numerical/proof audits are separate scripts."""
from pathlib import Path
import hashlib
import json
import sys

ROOT = Path(__file__).resolve().parents[1]
WORKSPACE = ROOT.parent


def sha(path):
    h = hashlib.sha256()
    with path.open('rb') as stream:
        for block in iter(lambda: stream.read(1024*1024), b''):
            h.update(block)
    return h.hexdigest()


def main():
    failures = []
    checked = 0

    def check(path, expected, context):
        nonlocal checked
        checked += 1
        if not path.is_file():
            failures.append(f'{context}: missing {path}')
        elif sha(path) != expected:
            failures.append(f'{context}: changed {path}')

    baseline = json.loads((ROOT/'baseline_manifest.json').read_text())
    for item in baseline['files']:
        check(WORKSPACE/item['path'], item['sha256'], 'prior artifact')
    freezes = list((ROOT/'experiments').glob('*frozen.json'))
    for freeze in freezes:
        for path, expected in json.loads(freeze.read_text())['files'].items():
            check(WORKSPACE/path, expected, freeze.name)
    counts = {}
    for study in ['confirmation', 'adaptive_confirmation', 'fullbatch_confirmation']:
        index_path = ROOT/'experiments'/study/'results/run_index.json'
        if not index_path.exists():
            continue
        index = json.loads(index_path.read_text())
        trajectories = events = branches = 0
        for run in index['runs']:
            path = ROOT/run['file']
            check(path, run['sha256'], study+' result')
            result = json.loads(path.read_text())
            check(ROOT/result['data_file'], result['data_sha256'], study+' data')
            check(ROOT/result['access_file'], result['access_sha256'], study+' access')
            trajectories += len(result['methods'])
            events += sum(len(m['events']) for m in result['methods'].values())
            branches += sum(len(c['choices']) for c in result.get('paired_checkpoint_diagnostics', []))
        counts[study] = dict(task_seeds=len(index['runs']), trajectories=trajectories,
                             events=events, paired_checkpoint_branches=branches)
    execution = json.loads((ROOT/'results/moments/execution.json').read_text())
    check(ROOT/'results/moments/runner_snapshot.py', execution['source_sha256'],
          'original moment execution snapshot')
    moment_rows = len((ROOT/'results/moments/raw.jsonl').read_text().splitlines())
    moment_files = len(list((ROOT/'results/moments/raw').glob('*.npz')))
    if (moment_rows, moment_files) != (1024, 128):
        failures.append('moment diagnostic inventory mismatch')
    for name in ['empirical_audit.json', 'empirical_replay_check.json',
                 'adaptive_empirical_audit.json', 'fullbatch_audit.json']:
        path = ROOT/'reviews'/name
        if not path.exists():
            failures.append(f'missing independent audit: {name}')
        elif json.loads(path.read_text()).get('errors'):
            failures.append(f'audit reports errors: {name}')
    report = dict(status='PASS' if not failures else 'FAIL',
                  scope='Hashes, inventories, and saved independent audit error fields; not a new proof or numerical replay',
                  prior_files_preserved=len(baseline['files']), sha256_checks=checked,
                  protocol_freezes=len(freezes), studies=counts,
                  diagnostic_datasets=moment_files, diagnostic_stages=moment_rows,
                  failures=failures)
    print(json.dumps(report, indent=2))
    return 1 if failures else 0


if __name__ == '__main__':
    sys.exit(main())
