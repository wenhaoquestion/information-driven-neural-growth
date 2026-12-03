"""Standard-library immutable evidence manifest; no numerical execution."""
from pathlib import Path
import datetime
import hashlib
import json
import time

ROOT = Path(__file__).resolve().parent


def main():
    start = time.perf_counter(); output = ROOT / 'MANIFEST_E03_v1.json'
    if output.exists():
        raise RuntimeError('Manifest already exists; never rewrite a frozen package')
    latest = ROOT / 'check_runs/attempt_1791877080748174000/admission.json'
    admission = json.loads(latest.read_text())
    for name in ('engine.py','numerics.py','costs.py','durability.py','synthetic.py','run_checks.py',
                 'tests/test_engine.py','tests/test_numerics.py','tests/test_costs.py','tests/test_durability.py'):
        assert hashlib.sha256((ROOT / name).read_bytes()).hexdigest() == admission['source_sha256'][name], name
        compile((ROOT / name).read_text(), str(ROOT / name), 'exec')
    prior = []
    for p in (ROOT.parent / 'cost_contract/MANIFEST_v1.json', ROOT.parent / 'cost_contract/revisions/r1/MANIFEST_R1.json'):
        m = json.loads(p.read_text())
        for rel, expected in m['files'].items():
            assert hashlib.sha256((Path(m['manifest_base']) / rel).read_bytes()).hexdigest() == expected, rel
        prior.append({'path': str(p), 'sha256': hashlib.sha256(p.read_bytes()).hexdigest(), 'files': len(m['files'])})
    files = {}; total = 0
    for p in sorted(ROOT.rglob('*')):
        if not p.is_file() or p.name in ('.batch.lock', 'MANIFEST_E03_v1.json', 'FREEZE_RECEIPT_E03_v1.json') or 'messages' in p.relative_to(ROOT).parts:
            continue
        raw = p.read_bytes(); files[str(p.relative_to(ROOT))] = hashlib.sha256(raw).hexdigest(); total += len(raw)
    assert total < 256 * 1024**2
    report = {'task_id': 'R04-E03', 'created_utc': datetime.datetime.now(datetime.timezone.utc).isoformat(),
              'manifest_base': str(ROOT), 'disposition': 'partial_software_milestone_full_cohort_unverified',
              'real_data_rollout_authorized': False, 'source_matches_final_focused_71_test_batch': True,
              'complete_three_arm_plus_utility_end_to_end_passed': False, 'files': files,
              'file_count': len(files), 'bound_bytes': total, 'prior_packages_unchanged': prior,
              'exclusions': ['this manifest and its freeze receipt', 'messages handoff intents/receipts', 'empty batch lease lock']}
    output.write_text(json.dumps(report, indent=2))
    for rel, expected in files.items():
        assert hashlib.sha256((ROOT / rel).read_bytes()).hexdigest() == expected
    receipt = {'manifest_sha256': hashlib.sha256(output.read_bytes()).hexdigest(), 'file_count': len(files),
               'bound_bytes': total, 'read_only_packaging_and_recheck_seconds': time.perf_counter() - start,
               'aggregate_bytes_before_this_receipt': sum(p.stat().st_size for p in ROOT.rglob('*') if p.is_file()),
               'numerical_execution': False}
    (ROOT / 'FREEZE_RECEIPT_E03_v1.json').write_text(json.dumps(receipt, indent=2)); print(json.dumps(receipt, indent=2))


if __name__ == '__main__': main()
