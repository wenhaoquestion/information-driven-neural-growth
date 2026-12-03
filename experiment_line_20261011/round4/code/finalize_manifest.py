"""Hash stable evidence only; never decode a dataset or execute a learner."""
from pathlib import Path
import datetime as dt
import hashlib
import json

ROOT = Path(__file__).resolve().parents[1]
PROJECT = ROOT.parents[1]


def sha(p):
    h = hashlib.sha256()
    with p.open('rb') as f:
        for chunk in iter(lambda: f.read(1024 * 1024), b''):
            h.update(chunk)
    return h.hexdigest()


def main():
    control = PROJECT / 'research/continuous_20261012'
    assert not (control / 'STOP.json').exists()
    assert json.loads((control / 'CONTROL.json').read_text())['mode'] == 'active'
    target = ROOT / 'FINAL_MANIFEST.json'
    assert not target.exists(), 'Version later deliveries; preserve this manifest.'
    package_review = json.loads((ROOT / 'data_checks/FINAL_PACKAGE_REVIEW.json').read_text())
    assert package_review['status'] == 'passed'
    lock = json.loads((ROOT / 'EVALUATION_LOCK.json').read_text())
    for rel, digest in lock['files'].items():
        assert sha(ROOT / rel) == digest, rel
    external = {**lock['signature']['sources'], **lock['lineage_artifacts']}
    for rel, digest in external.items():
        assert sha(PROJECT / rel) == digest, rel
    assert sha(ROOT / 'PROTOCOL.md') == lock['signature']['protocol_sha256']
    assert sha(ROOT / 'configs/satellite_split.json') == lock['signature']['split_sha256']
    assert sha(ROOT / 'REVIEW_CLEARANCE.json') == lock['clearance_sha256']
    review = json.loads((ROOT / 'review/RESULT_REVIEW_BINDING.json').read_text())
    for rel, digest in review['files'].items():
        assert sha(ROOT / rel) == digest, rel
    files = {}
    excluded = []
    paths = sorted(p for p in ROOT.rglob('*') if p.is_file())
    for p in paths:
        rel = p.relative_to(ROOT)
        if rel == Path('STATUS.md') or '__pycache__' in rel.parts or any(x in rel.parts for x in ['mplcache', 'cache']):
            excluded.append(str(rel))
            continue
        files[str(p.relative_to(PROJECT))] = sha(p)
    for rel, digest in external.items():
        assert files.get(rel, digest) == digest
        files[rel] = digest
    bytes_before = sum(p.stat().st_size for p in paths)
    stages = {p.name: sum(q.stat().st_size for q in p.rglob('*') if q.is_file())
              for p in (ROOT / 'results').iterdir() if p.is_dir()}
    payload = {
        'schema_version': 1, 'task_id': 'R04-E01',
        'created_at_utc': dt.datetime.now(dt.timezone.utc).isoformat(),
        'state': 'completed_pilot_ready_for_coordinator_review',
        'primary_classification': 'unresolved_or_quality_cost_tradeoff',
        'manifest_base': str(PROJECT),
        'scope': 'Stable Round4 delivery, plus external frozen source/clearance/lineage references. Hashing reads bytes only; no dataset decoding, prediction, fitting or analyzer rerun.',
        'files': files, 'file_count': len(files),
        'excluded_round4_paths': excluded,
        'mutable_operational_status': 'STATUS.md and research/continuous_20261012/status/experiments.json are outside the scientific snapshot.',
        'pretest_lock_reverified': {'training_selection_files': len(lock['files']), 'lineage_artifacts': len(lock['lineage_artifacts']),
                                    'sha256': sha(ROOT / 'EVALUATION_LOCK.json')},
        'independent_result_binding_reverified': sha(ROOT / 'review/RESULT_REVIEW_BINDING.json'),
        'final_package_review_sha256': sha(ROOT / 'data_checks/FINAL_PACKAGE_REVIEW.json'),
        'storage': {'retained_bytes_before_this_manifest': bytes_before,
                    'stage_directory_bytes': stages, 'cumulative_limit_bytes': 2 * 1024**3,
                    'per_stage_limit_bytes': 1024**3},
        'scientific_numerical_failures': 0, 'further_raw_test_decodes_planned': 0,
        'overall_research_acceptance': 'not_met', 'full_formal_coverage_acceptance': 'not_met',
    }
    blob = (json.dumps(payload, indent=2, ensure_ascii=False) + '\n').encode()
    assert bytes_before + len(blob) < 2 * 1024**3
    assert max(stages.values()) < 1024**3
    target.write_bytes(blob)
    print(json.dumps({'path': str(target), 'sha256': sha(target), 'files': len(files),
                      'retained_bytes_with_manifest': bytes_before + len(blob),
                      'max_stage_bytes': max(stages.values())}))


if __name__ == '__main__':
    main()
