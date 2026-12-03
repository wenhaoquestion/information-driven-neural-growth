"""Read-only hash checks for R04 handoff; writes only R04 QA.

No optimizer/model/test-data execution. The previous QA manifests and executed
diagnostic summaries provide the expected hashes; this is not a clean rebuild.
"""
from pathlib import Path
import hashlib
import json
from datetime import datetime, timezone

ROOT = Path(__file__).resolve().parents[1]
PROJECT = ROOT.parents[1]


def read(path):
    return json.loads(path.read_text())


def digest(path):
    return hashlib.sha256(path.read_bytes()).hexdigest()


def main():
    control = PROJECT / 'research/continuous_20261012'
    assert not (control / 'STOP.json').exists()
    assert read(control / 'CONTROL.json')['mode'] == 'active'
    historical = {}
    for base in [ROOT.parent, ROOT.parent / 'round2', ROOT.parent / 'round3']:
        manifest = read(base / 'results/QA.json')
        historical[str(base.relative_to(PROJECT))] = {
            p: digest(base / p) == h for p, h in manifest['sha256'].items()
        }
    checks = {}
    for folder, protocol, script in [
        ('duplication', 'DUPLICATION_PROTOCOL.md', 'duplicate_control_diagnostic.py'),
        ('birth_geometry', 'BIRTH_GEOMETRY_PROTOCOL.md', 'birth_geometry_diagnostic.py'),
    ]:
        summary = read(ROOT / 'results' / folder / 'summary.json')
        checks[folder] = {
            'protocol_matches_execution': digest(ROOT / protocol) == summary['protocol_sha256'],
            'source_matches_execution': digest(ROOT / 'code' / script) == summary['script_sha256'],
            'inputs': {p: digest(PROJECT / p) == h for p, h in summary['inputs_sha256'].items()},
            'reference': {p: digest(ROOT.parent / 'round3/reference' / p) == h
                          for p, h in summary['reference_source_sha256'].items()},
        }
        if 'helper_sha256' in summary:
            checks[folder]['helper_matches_execution'] = (
                digest(ROOT / 'code/duplicate_control_diagnostic.py') == summary['helper_sha256'])
    costs = {name: read(ROOT / 'results' / name / 'COST_ADDENDUM.json')['adjusted_declared_subtotal']
             for name in ['duplication', 'birth_geometry']}
    assert sum(costs.values()) == 4798549752

    def all_true(value):
        return all(all_true(v) for v in value.values()) if isinstance(value, dict) else value is True

    qa = {
        'created_at_utc': datetime.now(timezone.utc).isoformat(),
        'status': 'passed' if all_true(historical) and all_true(checks) else 'failed',
        'historical_manifests_preserved': historical,
        'executed_protocol_source_and_inputs': checks,
        'adjusted_declared_costs': costs,
        'combined_adjusted_root_proxy': sum(costs.values()),
        'scope': 'Hash/protocol/source consistency only; no training, hidden-test access or Lean build. '
                 'Existing independent numerical and source-fidelity reviews are separate evidence.',
        'script_sha256': digest(Path(__file__)),
    }
    path = ROOT / 'results/CHECKPOINT_QA.json'
    path.write_text(json.dumps(qa, indent=2) + '\n')
    print(json.dumps({'status': qa['status'], 'historical_files': sum(map(len, historical.values())),
                      'path': str(path)}))
    assert qa['status'] == 'passed'


if __name__ == '__main__':
    main()
