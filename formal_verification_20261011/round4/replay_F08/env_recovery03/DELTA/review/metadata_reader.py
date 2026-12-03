#!/usr/bin/env python3
"""Bounded metadata/source reader; writes only this recovery's review ledger."""
import datetime, hashlib, json, sys, time
from pathlib import Path
START = time.monotonic()
START_UTC = datetime.datetime.now(datetime.timezone.utc).isoformat()
OUT = Path(__file__).resolve().parent
ROOT = OUT.parents[4]
LEDGER = OUT / 'REVIEW_COMMAND_LEDGER.jsonl'
PRIOR_REVIEWER_CHARGE = 15.200386417505797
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
        if spec == '--final-launch':
            E = OUT.parent
            W = E.parent
            read = lambda p: json.loads(p.read_text())
            digest = lambda p: hashlib.sha256(p.read_bytes()).hexdigest()
            source = read(OUT / 'SOURCE_REVIEW_v1.json')
            for name, h in source['reviewed_hashes'].items():
                assert digest(E / name) == h, name
            admission = read(E / 'ADMISSION.json')
            policy = read(E / 'ENVIRONMENT_POLICY.json')
            bind = read(E / 'BINDINGS.json')
            assert digest(E / 'BINDINGS.json') == '70a3b0765acaf16d5c825272a745040e86efabdae394e48f91954bb29e476438'
            assert admission['accepted_prior_seconds'] == 247.31902724929387
            old_path = W / 'RUNTIME_BINDINGS.json'
            assert digest(old_path) == bind['prior_bindings_sha256'] == admission['original_runtime_bindings_sha256'] == '1117443344741a584f088e7d2c1be016518fa36442937bbfa787fefde4d11094'
            old = read(old_path)
            for ref in admission['preserved_references']:
                assert digest(ROOT / ref['path']) == ref['sha256'], ref['path']
            assert [x['sha256'] for x in admission['acknowledged_failures']] == ['0fc90029f0eef0a060b81c11221f07c60071f823d0ac0b9dd7fe2a76385670d6', '5778b70a7a16718e4fee6d77a5746f1ca7a8f792026a03ea68d63817edb96029']
            assert not list(E.glob('FAILURE_*.json'))
            reuse = admission['reused_inspector']
            for name in ['source', 'output', 'receipt']:
                assert digest(ROOT / reuse[name]) == reuse[name + '_sha256']
            assert digest(E / 'RuntimeInspect.lean') == reuse['source_sha256'] == bind['inspector_source_sha256']
            fresh = read(ROOT / reuse['output'])
            old_raw = read(W / 'helpers/003_runtime_inspector_repaired/stdout.log')
            assert all(fresh[k] == old_raw[k] for k in ['sysroot', 'cwd', 'search_path', 'targets', 'imported_modules'])
            requested = policy['effective_environment']
            role = read(E / 'PYTHON_ROLE_ENVIRONMENT.json')
            observed = role['observed_python_map']
            assert len(requested) == 9 and role['requested_child_map'] == requested == bind['requested_child_environment']
            assert all(k in observed and observed[k] == v for k, v in requested.items())
            assert set(observed) - set(requested) == {'__CF_USER_TEXT_ENCODING'}
            assert observed['__CF_USER_TEXT_ENCODING'] == role['allowed_exception']['value'] == '0x1F5:0x0:0x0'
            assert not any(k.startswith(('LD_', 'DYLD_')) for k in set(requested) | set(observed))
            assert role['missing_requested_keys'] == role['changed_requested_keys'] == []
            assert all(fresh['environment'][k] == v for k, v in requested.items())
            assert all(fresh['environment'][k] is None for k in policy['probe_absent_names'])
            assert bind['observed_Lean_environment_fields'] == fresh['environment']
            inspector_receipt = read(ROOT / reuse['receipt'])
            assert all(inspector_receipt[k] for k in ['success', 'normal_exit_zero', 'process_reaped', 'group_absent', 'within_cap'])
            assert inspector_receipt['environment'] == requested and inspector_receipt['cwd'] == policy['runtime_cwd']
            assert inspector_receipt['command'] == bind['inspector_command'] == [policy['pinned_binaries']['lean'], '--run', str(ROOT / reuse['source'])]
            assert bind['inspector_output_path'] == reuse['output'] and bind['inspector_output_sha256'] == reuse['output_sha256']
            assert bind['inspector_receipt_sha256'] == reuse['receipt_sha256']
            assert bind['environment_policy_sha256'] == digest(E / 'ENVIRONMENT_POLICY.json')
            assert bind['python_role_environment_sha256'] == digest(E / 'PYTHON_ROLE_ENVIRONMENT.json')
            assert bind['native_provenance_sha256'] == digest(E / 'NATIVE_PROVENANCE.json')
            assert bind['complete_bound_file_count'] == len(old['identities']) == 25175
            assert bind['absence_paths_rechecked'] == len(old['absent_paths']) == 92
            assert bind['serialized_imported_modules'] == len(fresh['imported_modules']) == 5036
            assert bind['complete_unchanged_file_hash_size_mtime_recheck'] and bind['same_runtime_cwd_search_paths_targets_imported_modules_as_prior']
            assert all(v == [k] for k, v in bind['actual_singleton_sets'].items()) and len(bind['actual_singleton_sets']) == 5
            deps = {x['name']: x for x in old['pinned_dependency_repositories']}
            assert len(bind['dependency_revision_and_tracked_clean_checks']) == len(deps) == 9
            for x in bind['dependency_revision_and_tracked_clean_checks']:
                assert x['outputs'][0].strip() == deps[x['name']]['pinned_revision'] and not x['outputs'][1].strip()
            native = read(E / 'NATIVE_PROVENANCE.json')
            assert native['requested_child_environment'] == requested and native['observed_python_environment'] == observed
            ids = {x['path']: x for x in old['identities']}
            links = native['linked_binary_file_identities_and_MachO_dependency_commands']
            assert len(links) == 8
            for x in links:
                assert x['sha256'] == ids[x['path']]['sha256'] and x['command'] == ['/usr/bin/otool', '-L', x['path']]
                assert x['returncode'] == 0 and x['stdout'] and not x['stderr']
            runs = sorted((E / 'runs').glob('*/RECEIPT.json'))
            assert len(runs) == 1 and runs[0].parent.name == '001_bind_refresh'
            receipt = read(runs[0])
            assert all(receipt[k] for k in ['success', 'normal_exit_zero', 'process_reaped', 'group_absent', 'cleanup_known', 'within_cap'])
            assert receipt['returncode'] == 0 and receipt['environment'] == requested and receipt['role'] == 'metadata'
            assert receipt['command'] == ['python3', str(E / 'bind_refresh.py')]
            assert receipt['execution_timeout_seconds'] == 24 and receipt['cap_seconds'] == 29 and receipt['elapsed_seconds_including_cleanup'] <= 29
            assert receipt['supervisor_sha256'] == digest(E / 'runner.py') and receipt['environment_policy_sha256'] == digest(E / 'ENVIRONMENT_POLICY.json')
            driver_paths = sorted(E.glob('DRIVER_*.json'))
            assert len(driver_paths) == 1
            driver = read(driver_paths[0])
            assert driver['failure'] is None and abs(driver['elapsed_seconds'] - receipt['elapsed_seconds_including_cleanup'] - driver['uncovered_driver_overhead_seconds']) < 1e-9
            store = read(E / 'forecasts/001_post_binding.json')
            assert sum(store[k] for k in ['retained_counted_once', 'remaining_metadata_bytes', 'remaining_checker_log_bytes', 'future_other_metadata_temp_bytes', 'new_delta_forecast_bytes', 'finalization_reserve_bytes']) == store['forecast_total_bytes'] < 256 * 1024**2
            assert store['finalization_reserve_bytes'] == 16 * 1024**2 and not store['old_delta_or_restart_bundle_copied']
            tf = read(E / 'PRELAUNCH_TIME_FORECAST.json')
            assert abs(sum(tf[k] for k in ['charged_seconds', 'all_remaining_diagnostic_and_fresh_caps', 'ten_guard_forecast_seconds', 'finalization_reserve_seconds', 'remaining_review_misc_forecast_seconds']) - tf['total_potential_seconds']) < 1e-8
            assert tf['total_potential_seconds'] < 1800 and tf['all_remaining_diagnostic_and_fresh_caps'] == 1380
            charged_now = admission['accepted_prior_seconds'] + admission['recovery_conservative_misc_seconds'] + receipt['elapsed_seconds_including_cleanup'] + driver['uncovered_driver_overhead_seconds'] + sum(x['elapsed_monotonic_seconds'] for x in prior) + time.monotonic() - START
            assert charged_now + 1380 + 108 + 12 + 2 < 1800
            names = ['runner.py', 'bind_refresh.py', 'ADMISSION.json', 'ENVIRONMENT_POLICY.json', 'RuntimeInspect.lean', 'BINDINGS.json', 'PYTHON_ROLE_ENVIRONMENT.json', 'NATIVE_PROVENANCE.json', 'forecasts/000_initial.json', 'forecasts/001_post_binding.json', 'PRELAUNCH_TIME_FORECAST.json']
            names += [str(p.relative_to(E)) for p in driver_paths]
            names += ['runs/001_bind_refresh/' + n for n in ['RECEIPT.json', 'RUNNING.json', 'stdout.log', 'stderr.log']]
            d = read(OUT / 'LAUNCH_REVIEW_DRAFT.json')
            d['reviewed_utc'] = START_UTC
            d['approved_hashes'] = {n: digest(E / n) for n in names}
            d['external_reference_bindings'] = admission['preserved_references'] + [{'path': str(old_path.relative_to(ROOT)), 'sha256': bind['prior_bindings_sha256']}]
            d['actual_binding_review'] = {'helper_elapsed_seconds': receipt['elapsed_seconds_including_cleanup'], 'helper_cleanup_passed': True, 'identity_check_seconds_nested_in_helper': bind['identity_recheck_nested_seconds'], 'bound_file_count': 25175, 'absence_count': 92, 'module_count': 5036, 'dependency_count': 9, 'static_native_file_count': 8, 'inspector_reused_not_rerun': True, 'full_identity_sweep_repeated_by_reviewer': False, 'observed_python_extra_value': observed['__CF_USER_TEXT_ENCODING']}
            d['resource_review'] = {'post_binding_storage_forecast_bytes': store['forecast_total_bytes'], 'fixed_time_forecast_seconds': tf['total_potential_seconds'], 'current_accounting_plus_all_forecast_work_seconds': charged_now + 1380 + 108 + 12 + 2, 'actual_step_admission_still_required': True}
            assert json.loads((c / 'CONTROL.json').read_text())['mode'] == 'active' and not any((c / n).exists() for n in ['STOP', 'STOP.json'])
            dest = OUT / 'LAUNCH_REVIEW.json'
            dest.write_text(json.dumps(d, ensure_ascii=False, indent=2) + '\n')
            print('LAUNCH_REVIEW_SHA256', digest(dest))
            print('REVIEW_RESULT', json.dumps({'launch_clearance': True, 'approved_file_count': len(names), 'actual_binding_review': d['actual_binding_review'], 'resource_review': d['resource_review']}))
            continue
        bits = spec.split('::')
        p = ROOT / bits[0]
        if p.is_dir():
            print('DIRECTORY', p.relative_to(ROOT))
            print('\n'.join(x.name + ('/' if x.is_dir() else '') for x in sorted(p.iterdir())))
            continue
        raw = p.read_bytes()
        if len(bits) > 1 and bits[1] == 'summary':
            d = json.loads(raw)
            bulky = {'effective_environment', 'requested_child_environment', 'observed_Lean_environment_fields', 'requested_child_map', 'observed_python_map', 'requested_child_environment', 'observed_python_environment', 'environment'}
            summary = {k: ({'keys': sorted(v), 'canonical_json_sha256': hashlib.sha256(json.dumps(v, sort_keys=True).encode()).hexdigest()} if k in bulky and isinstance(v, dict) else v) for k, v in d.items()}
            print('FILE', p.relative_to(ROOT), 'SHA256', hashlib.sha256(raw).hexdigest())
            print(json.dumps(summary, ensure_ascii=False, indent=2))
            continue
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
    row = {'started_utc': START_UTC, 'finished_utc': datetime.datetime.now(datetime.timezone.utc).isoformat(), 'command': ['python3', str(Path(__file__).resolve())] + sys.argv[1:], 'elapsed_monotonic_seconds': elapsed, 'env_recovery03_reviewer_seconds': new_total, 'original_reviewer_cumulative_charged_seconds': PRIOR_REVIEWER_CHARGE + new_total, 'result': result, 'compiler_checker_build_test_replay_commands': 0}
    with LEDGER.open('a') as f:
        f.write(json.dumps(row, ensure_ascii=False) + '\n')
    print('HELPER_LEDGER', json.dumps(row, ensure_ascii=False))
