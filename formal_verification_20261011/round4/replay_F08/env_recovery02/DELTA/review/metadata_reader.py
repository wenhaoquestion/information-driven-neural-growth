#!/usr/bin/env python3
"""Metadata-only source reader for the explicitly authorized ENV-RECOVERY02 review."""
import datetime, hashlib, json, sys, time
from pathlib import Path

START = time.monotonic()
START_UTC = datetime.datetime.now(datetime.timezone.utc).isoformat()
OUT = Path(__file__).resolve().parent
ROOT = OUT.parents[4]
LEDGER = OUT / 'REVIEW_COMMAND_LEDGER.jsonl'
PRIOR_REVIEWER_CHARGE = 15.106170668383129
assert ROOT.name == '信息论驱动的神经元分裂和结构自适应'
prior = [json.loads(s) for s in LEDGER.read_text().splitlines()] if LEDGER.exists() else []
assert PRIOR_REVIEWER_CHARGE + sum(x['elapsed_monotonic_seconds'] for x in prior) < 30
result = 'passed'
try:
    c = ROOT / 'research/continuous_20261012'
    control = json.loads((c / 'CONTROL.json').read_text())
    assert control['mode'] == 'active'
    assert not any((c / n).exists() for n in ['STOP', 'STOP.json'])
    print('CONTROL', json.dumps({'mode': control['mode'], 'updated_at_utc': control['updated_at_utc'], 'live_stop_absent': True}))
    for spec in sys.argv[1:]:
        if spec == '--final-boundary':
            E = OUT.parent
            W = E.parent
            read = lambda p: json.loads(p.read_text())
            digest = lambda p: hashlib.sha256(p.read_bytes()).hexdigest()
            policy = read(E / 'ENVIRONMENT_POLICY.json')
            fresh_path = E / 'runs/001_inspector/stdout.log'
            fresh = read(fresh_path)
            old_path = W / 'helpers/003_runtime_inspector_repaired/stdout.log'
            old = read(old_path)
            assert digest(old_path) == '79c5a6c2a81750f03b5bdece20fa491a31d96b912d0bf18b3516d32f7f0199aa'
            fields = ['sysroot', 'cwd', 'search_path', 'targets', 'imported_modules']
            equal = {k: fresh[k] == old[k] for k in fields}
            assert all(equal.values())
            assert all(fresh['environment'][k] == v for k, v in policy['effective_environment'].items())
            assert all(fresh['environment'][k] is None for k in policy['probe_absent_names'])
            expected = ['Project.BirthWitness' + s for s in ['Geometry', 'Spectral', 'Model', 'Bounds']] + ['VerifyBirthWitness']
            assert [x['target'] for x in fresh['targets']] == expected
            assert all(x['matched_names'] == [x['target']] for x in fresh['targets'])
            receipts = [read(E / ('runs/' + n + '/RECEIPT.json')) for n in ['001_inspector', '002_bind_refresh']]
            assert receipts[0]['success'] and not receipts[1]['success'] and receipts[1]['returncode'] == 1
            assert all(x['process_reaped'] and x['group_absent'] and x['within_cap'] for x in receipts)
            assert all(x['environment'] == policy['effective_environment'] for x in receipts)
            assert all(x['environment_policy_sha256'] == digest(E / 'ENVIRONMENT_POLICY.json') and x['supervisor_sha256'] == digest(E / 'runner.py') for x in receipts)
            drivers = [read(E / n) for n in ['DRIVER_1792047081082568000.json', 'DRIVER_1792047094687596000.json']]
            for receipt, driver in zip(receipts, drivers):
                assert abs(driver['elapsed_seconds'] - receipt['elapsed_seconds_including_cleanup'] - driver['uncovered_driver_overhead_seconds']) < 1e-9
            assert not (E / 'BINDINGS.json').exists() and not (E / 'NATIVE_PROVENANCE.json').exists()
            assert not list((E / 'runs').glob('diagnostic*')) and not list((E / 'runs').glob('fresh*'))
            names = ['runner.py', 'RuntimeInspect.lean', 'ENVIRONMENT_POLICY.json', 'ADMISSION.json', 'bind_refresh.py', 'SETUP_FAILURE.json', 'FAILURE_1792047094685738000.json', 'DRIVER_1792047081082568000.json', 'DRIVER_1792047094687596000.json', 'forecasts/000_initial.json']
            names += ['runs/' + n + '/' + f for n in ['001_inspector', '002_bind_refresh'] for f in ['RECEIPT.json', 'stdout.log', 'stderr.log']]
            p = OUT / 'FINAL_BOUNDARY_REVIEW.json'
            d = read(p)
            d['evidence_bindings'] = [{'path': n, 'sha256': digest(E / n), 'bytes': (E / n).stat().st_size} for n in names]
            d['useful_metadata_observation'] = {'observed_utc': START_UTC, 'inspector_output_sha256': digest(fresh_path), 'supplied_child_map_matches_both_receipts': True, 'all_nine_allowlisted_fields_observed_equal_in_Lean': True, 'five_probed_loader_variables_observed_absent': policy['probe_absent_names'], 'actual_singleton_targets': {x['target']: x['matched_names'] for x in fresh['targets']}, 'serialized_import_module_count': len(fresh['imported_modules']), 'comparison_with_prior_raw_metadata': equal, 'old_raw_metadata_sha256': digest(old_path), 'comparison_performed_by_reviewer_only_after_failed_helper': True, 'full_object_hash_sweep_performed_by_reviewer': False, 'binding_overlay_absent': True, 'native_provenance_absent': True, 'diagnostic_or_fresh_attempt_directories_absent': True}
            admission = read(E / 'ADMISSION.json')
            new_review_before = sum(x['elapsed_monotonic_seconds'] for x in prior)
            d['accounting_at_boundary_before_this_final_metadata_call'] = {'accepted_prior_seconds': admission['accepted_prior_seconds'], 'recovery_misc_allowance_seconds': admission['recovery_conservative_misc_seconds'], 'child_seconds': sum(x['elapsed_seconds_including_cleanup'] for x in receipts), 'uncovered_driver_seconds': sum(x['uncovered_driver_overhead_seconds'] for x in drivers), 'new_reviewer_seconds_before_final_call': new_review_before, 'total_before_final_call_and_later_packaging': admission['accepted_prior_seconds'] + admission['recovery_conservative_misc_seconds'] + sum(x['elapsed_seconds'] for x in drivers) + new_review_before, 'later_final_call_charge_location': 'REVIEW_COMMAND_LEDGER.jsonl', 'not_final_packaging_total': True}
            p.write_text(json.dumps(d, ensure_ascii=False, indent=2) + '\n')
            print('FINAL_BOUNDARY_REVIEW_SHA256', digest(p))
            print('USEFUL_METADATA', json.dumps(d['useful_metadata_observation'], ensure_ascii=False))
            print('ACCOUNTING', json.dumps(d['accounting_at_boundary_before_this_final_metadata_call']))
            continue
        bits = spec.split('::')
        p = ROOT / bits[0]
        if p.is_dir():
            print('DIRECTORY', p.relative_to(ROOT))
            print('\n'.join(x.name + ('/' if x.is_dir() else '') for x in sorted(p.iterdir())))
            continue
        raw = p.read_bytes()
        lines = raw.decode().splitlines()
        first = int(bits[1]) if len(bits) > 1 else 1
        last = int(bits[2]) if len(bits) > 2 else len(lines)
        print('FILE', p.relative_to(ROOT), 'SHA256', hashlib.sha256(raw).hexdigest(), 'TOTAL_LINES', len(lines))
        print('\n'.join(f'{i}: {s}' for i, s in enumerate(lines, 1) if first <= i <= last))
except BaseException:
    result = 'failed'
    raise
finally:
    elapsed = time.monotonic() - START
    prior_now = [json.loads(s) for s in LEDGER.read_text().splitlines()] if LEDGER.exists() else []
    new_total = sum(x['elapsed_monotonic_seconds'] for x in prior_now) + elapsed
    row = {'started_utc': START_UTC, 'finished_utc': datetime.datetime.now(datetime.timezone.utc).isoformat(), 'command': ['python3', str(Path(__file__).resolve())] + sys.argv[1:], 'elapsed_monotonic_seconds': elapsed, 'env_recovery02_reviewer_seconds': new_total, 'original_reviewer_cumulative_charged_seconds': PRIOR_REVIEWER_CHARGE + new_total, 'result': result, 'compiler_checker_build_test_replay_commands': 0}
    with LEDGER.open('a') as f:
        f.write(json.dumps(row, ensure_ascii=False) + '\n')
    print('HELPER_LEDGER', json.dumps(row, ensure_ascii=False))
