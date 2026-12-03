"""Single-use, stdlib-only evidence closure. No imported project executables."""
from pathlib import Path
from datetime import datetime, timezone
import gzip
import hashlib
import json
import time

started = time.monotonic()
out = Path(__file__).resolve().parent
root = out.parents[2]
control_dir = root / 'research/continuous_20261012'
status_path = control_dir / 'status/formal.json'
def read(path):
    return json.loads(Path(path).read_text())
def digest(path):
    return hashlib.sha256(Path(path).read_bytes()).hexdigest()
def put(path, obj):
    Path(path).write_text(json.dumps(obj, ensure_ascii=False, indent=2) + '\n')
def binding(path):
    path = Path(path)
    return {'path': str(path.relative_to(root)), 'sha256': digest(path), 'bytes': path.stat().st_size}
def check(path, expected, size=None):
    assert digest(path) == expected, str(path)
    if size is not None:
        assert Path(path).stat().st_size == size, str(path)

assert not (out/'MANIFEST.json').exists(), 'Frozen package must not be overwritten'
assert read(control_dir/'CONTROL.json')['mode'] == 'active'
assert not any((control_dir/n).exists() for n in ['STOP','STOP.json'])
status = read(status_path)
assert status['task_id'] == 'R04-F19-FAIR-CLAIM-AUDIT01'
prior = json.loads(gzip.decompress((out/'PRIOR_FORMAL_STATUS.json.gz').read_bytes()))
assert all(status['cumulative_compute'].get(k) == v for k,v in prior['cumulative_compute'].items())
baseline = read(out/'CANONICAL_BASELINE.json')
for b in baseline['bindings']:
    check(root/b['path'], b['sha256'])
assert len(baseline['bindings']) == 26
check(root/baseline['accepted_F18_manifest']['path'], baseline['accepted_F18_manifest']['sha256'])
gate = out/'PROTOCOL_DESIGN_REVIEW.json'
gate_hash = '8edeadb4b8014fc05632c79ebfa6685518e703b73f47cd6396c4453e00ce25d9'
check(gate, gate_hash)
g = read(gate)
assert g['passed'] and not g['execution_admission_granted'] and not g['numerical_executable_approved']
design_manifest = root/g['design_manifest']['path']
check(design_manifest, g['design_manifest_sha256'])
check(out/'source/frozen_design/DESIGN_MANIFEST_v1.json', g['design_manifest_sha256'])
design = read(design_manifest)
design_root = design_manifest.parent
for b in design['files']:
    source = root/b['path']
    check(source, b['sha256'], b['bytes'])
    check(out/'source/frozen_design'/source.relative_to(design_root), b['sha256'], b['bytes'])
assert len(design['files']) == 31
inputs = read(out/'source/frozen_design/design_v1/INPUT_BINDINGS.json')['allowed_source_and_metadata']
for b in inputs:
    check(root/b['path'], b['sha256'], b['bytes'])
assert len(inputs) == 13
hist = read(out/'historical/SOURCE_BINDINGS.json')
for b in hist['bindings']:
    check(root/b['path'], b['sha256'], b['bytes'])
    check(out/'historical'/b['snapshot'], b['sha256'], b['bytes'])
assert len(hist['bindings']) == 20
for b in read(out/'SOURCE_BASELINE.json')['bindings']:
    check(root/b['path'], b['sha256'], b['bytes'])
    check(out/b['snapshot'], b['sha256'], b['bytes'])
sem = read(out/'semantic/SOURCE_BINDINGS.json')
for b in sem['bindings']:
    check(root/b['path'], b['sha256'])
    check(out/'semantic'/b['snapshot'], b['sha256'])
line_ledger = read(out/'semantic/LINE_ACCOUNTING.json')
assert line_ledger['conservative_lines_charged_against_new_line_cap_including_known_overlap_and_search_hits'] == 683

now = datetime.now(timezone.utc).isoformat()
admission = read(out/'ADMISSION.json')
alloc = admission['allocations_charged_in_full_seconds']
assert sum(alloc.values()) == 900
resources = {
    'task_id': status['task_id'], 'aggregate_command_seconds_cap': 900,
    'allocations_charged_in_full_seconds': alloc, 'conservative_charged_seconds': 900,
    'accounting_basis': 'Conservative full allocations cover all reads, writes, scalar arithmetic, failed delegation/path discovery/script attempts, hash checks and closure. This is not a claim of 900 measured wall seconds.',
    'compute_threads': 1, 'new_artifact_bytes_cap': 33554432,
    'closure_seconds_charged_in_full': 120, 'closure_byte_reserve': 1048576,
    'child_capacity_failures': {'historical': 2, 'additional_review': 1, 'optional_semantic': 1},
    'additional_independent_child_signoff': False,
    'root_independent_of_historical_experiment_and_theory_protocol_authors': True,
    'historical_scalar_attempts': 2, 'historical_scalar_failed_attempts': 1,
    'new_training_runs': 0, 'new_RNG_runs': 0, 'new_test_runs': 0, 'new_raw_test_reads': 0,
    'new_Lean_or_fresh_attempts': 0, 'new_full_union_replays': 0, 'scientific_validator_executions': 0,
    'paper_compiles': 0, 'dependency_installs': 0,
    'numerical_execution_admission_granted': False,
    'prior_cumulative_compute_fields_exactly_preserved': True,
    'prior_F13_charge_seconds': 1769.512128876002,
    'prior_F13_exit_reap_still_unknown': True,
    'prior_F14_through_F18_charge_seconds_each': 1800,
    'unused_old_allowances_reused': False,
    'owned_persistent_processes_started_in_F19': 0,
    'owned_persistent_process_groups_started_in_F19': 0,
    'process_scope': 'Only short completed file/scalar shell commands; no supervised or background scientific job started. No claim to resolve old F13 exit/reap uncertainty.',
    'cross_chat_correction_attempts': 1, 'cross_chat_correction_delivered': False,
    'cross_chat_correction_retried': False,
}
put(out/'RESOURCE_LEDGER.json', resources)
put(out/'PRE_FREEZE_VERIFICATION.json', {
    'passed': True, 'checked_at_utc': now, 'canonical_bindings_unchanged': 26,
    'frozen_design_payloads_checked_live_and_snapshot': 31, 'frozen_design_bytes': 662523,
    'live_metadata_source_inputs_checked': 13, 'historical_selected_live_and_snapshot_bindings_checked': 20,
    'historical_full_manifest_reaudit': False, 'semantic_live_and_snapshot_bindings_checked': 3,
    'protocol_gate_immutable_sha256': gate_hash, 'prior_cumulative_compute_exactly_preserved': True,
    'all_checks_file_hash_size_and_JSON_arithmetic_only': True,
    'no_raw_training_or_test_payload_hashed': True,
    'no_new_numerical_outcomes_read': True,
    'canonical_partition': [242,38,1,4,199], 'canonical_semantics': [107,153,24481],
    'canonical_partial_lines': 40, 'canonical_proof_or_semantic_credit_added': 0,
})

excluded = {'MANIFEST.json','FINAL_CLOSURE.json','FINAL_VERIFICATION.json'}
files = [binding(p) for p in sorted(out.rglob('*')) if p.is_file() and str(p.relative_to(out)) not in excluded]
payload_bytes = sum(b['bytes'] for b in files)
assert payload_bytes + 1048576 < 33554432
manifest = {
    'schema': 'F19-immutable-file-review-package-v1', 'task_id': status['task_id'],
    'frozen_at_utc': now, 'files': files, 'bound_file_count': len(files), 'bound_bytes': payload_bytes,
    'path_base': 'workspace_root', 'excluded_closure_receipts': sorted(excluded),
    'scope': 'Historical scalar/report audit, exact pre-outcome scientific-design gate, optional staged semantic reading; no numerical execution admission or new proof credit.',
    'design_manifest': g['design_manifest'], 'stable_protocol_design_gate': binding(gate),
    'canonical_baseline': binding(out/'CANONICAL_BASELINE.json'),
    'conservative_command_seconds': 900,
}
put(out/'MANIFEST.json', manifest)
manifest_binding = binding(out/'MANIFEST.json')
for b in files:
    check(root/b['path'], b['sha256'], b['bytes'])
closure = {
    'task_id': status['task_id'], 'state': 'completed_ready_for_coordinator_review', 'closed_at_utc': now,
    'manifest': manifest_binding, 'payload_files_verified': len(files), 'payload_bytes': payload_bytes,
    'protocol_design_approval': {'acceptance_id': g['acceptance_id'], **binding(gate)},
    'historical_audit': binding(out/'historical/HISTORICAL_AUDIT.json'),
    'report': binding(out/'REPORT.md'), 'resource_ledger': binding(out/'RESOURCE_LEDGER.json'),
    'historical_conclusion': 'No prespecified overall advantage; quality-cost tradeoff remains.',
    'new_protocol_scientific_design_approved': True,
    'numerical_executable_or_execution_admission_approved': False,
    'full_plan_logical_fits': 20, 'current_E14_conditional_fit_allocation': 3,
    'current_E14_conditional_seed': 20114300, 'later_blocks_require_separate_allocation': True,
    'semantic_stage': binding(out/'semantic/STAGED_MANUAL_REVIEW.json'),
    'semantic_target_fulltext_and_direct_context_read': True,
    'semantic_target_new_lines_read': 174, 'semantic_conservative_lines_charged': 683,
    'semantic_stage_accepted_into_canonical': False,
    'canonical_26_bindings_unchanged': True, 'partition': [242,38,1,4,199],
    'independent_original_credit': 0, 'modules': 83, 'declarations': 1466,
    'accepted_full_semantics': [107,153,24481], 'accepted_partial_lines': 40,
    'paper_pages_unchanged': 167, 'global_research_gate': 'not_met', 'global_full_formal_gate': 'not_met',
    'charged_seconds': 900, 'prior_cumulative_compute_preserved': True,
    'payload_plus_1MiB_closure_external_status_reserve_below_32MiB': True,
    'owned_persistent_processes': 0, 'owned_live_process_groups': 0,
    'child_capacity_failures': 4, 'extra_independent_child_QA_completed': False,
    'cross_chat_correction_send_rejected_not_delivered': True,
    'shared_file_handoff': 'research/continuous_20261012/messages/formal/R04-F19_HANDOFF.json',
    'final_verification': str((out/'FINAL_VERIFICATION.json').relative_to(root)),
}
put(out/'FINAL_CLOSURE.json', closure)
status.update({
    'state': 'ready_for_review', 'status': 'ready_for_review', 'updated_at_utc': now,
    'current_milestone': 'F19_historical_audit_and_design_gate_complete_semantic_staged',
    'current_package': str(out.relative_to(root)),
    'current_batch_admission': str((out/'ADMISSION.json').relative_to(root)),
    'closure_manifest': manifest_binding['path'], 'closure_manifest_sha256': manifest_binding['sha256'],
    'current_batch_command_wall_seconds': 900,
    'next_action': 'Coordinator intake of F19 package and staged semantic record; E14 independently reviews exact executable/observer/resources before any allocated launch. No new scientific work started under consumed F19 allowance.',
    'remaining': [
        'F19 optional coordinate-obstruction fulltext/direct-context read is staged, pending coordinator intake; canonical accepted partial boundary remains lines1-40 of214 until acceptance.',
        'Full finite-law raw partition/chain arrays, numerical reproduction/precision certificates, OP1-OP4 dependencies and global dedup remain unresolved.',
        'All five IC records remain pending; no IC proof was admitted.',
        'Both global acceptance gates remain not_met; no new overall empirical advantage established.',
    ],
    'child_states': {
        '/root/dg3_fidelity': 'F19_two_capacity_failures_root_takeover',
        '/root/supervisor_review': 'F19_capacity_failure_no_extra_child_signoff',
        '/root/semantic_intake': 'F19_capacity_failure_root_staging',
    },
    'owned_running_processes': 0, 'owned_live_process_groups': 0,
    'coordinator_accepted_partition': [242,38,1,4,199],
    'last_delivery': {'message_id': 'R04-F19-C001', 'state': 'shared_file_ready_pending_coordinator_intake',
                      'stable_handoff': closure['shared_file_handoff'], 'retry_count': 0,
                      'cross_chat_correction_rejected_not_delivered': True},
})
status['cumulative_compute']['current_F19'] = resources
status['current_batch_evidence'].update({
    'closure': binding(out/'FINAL_CLOSURE.json'),
    'semantic_staged_pending_coordinator': binding(out/'semantic/STAGED_MANUAL_REVIEW.json'),
    'semantic_new_target_lines_read': 174, 'canonical_semantic_credit_added': 0,
    'final_verification_path': closure['final_verification'],
})
for p in [out/'MANIFEST.json', out/'FINAL_CLOSURE.json', out/'REPORT.md']:
    status['artifacts'].append(binding(p))
if 'R04-F19-C001' not in status['message_ids']:
    status['message_ids'].append('R04-F19-C001')
assert all(status['cumulative_compute'].get(k) == v for k,v in prior['cumulative_compute'].items())
put(status_path, status)
handoff_path = root/closure['shared_file_handoff']
put(handoff_path, {
    'message_id': 'R04-F19-C001', 'task_id': status['task_id'], 'created_at_utc': now,
    'state': 'shared_file_ready_pending_coordinator_intake',
    'manifest': manifest_binding, 'closure': binding(out/'FINAL_CLOSURE.json'),
    'protocol_design_approval': closure['protocol_design_approval'],
    'report': binding(out/'REPORT.md'), 'final_verification_path': closure['final_verification'],
    'design_approval_effective_as_exact_scientific_design_gate': True,
    'numerical_execution_admission': False, 'extra_independent_child_signoff': False,
    'historical_no_overall_advantage_preserved': True,
    'canonical_partition_unchanged': [242,38,1,4,199],
    'canonical_full_semantics_unchanged': [107,153,24481], 'canonical_partial_lines_unchanged': 40,
    'optional_semantic_stage': binding(out/'semantic/STAGED_MANUAL_REVIEW.json'),
    'optional_semantic_promotion_pending_coordinator': True,
    'current_charge_seconds': 900, 'prior_costs_failures_and_uncertainty_preserved': True,
    'cross_chat_correction_attempt': 'rejected_not_delivered; shared finding retained and resolved in frozen design',
    'outgoing_ack_required': False,
})
current_files = [p for p in out.rglob('*') if p.is_file()]
external_files = [status_path] + list((control_dir/'messages/formal').glob('R04-F19*'))
observed_bytes = sum(p.stat().st_size for p in current_files + external_files)
assert observed_bytes + 65536 <= payload_bytes + 1048576 < 33554432
for b in baseline['bindings']:
    check(root/b['path'], b['sha256'])
for b in files:
    check(root/b['path'], b['sha256'], b['bytes'])
assert {str(p.relative_to(root)) for p in out.rglob('*') if p.is_file() and str(p.relative_to(out)) not in excluded} == {b['path'] for b in files}
put(out/'FINAL_VERIFICATION.json', {
    'passed': True, 'checked_at_utc': datetime.now(timezone.utc).isoformat(),
    'manifest': manifest_binding, 'manifest_file_set_exact': True,
    'payload_files_verified': len(files), 'payload_bytes': payload_bytes,
    'closure': binding(out/'FINAL_CLOSURE.json'), 'own_status': binding(status_path),
    'handoff': binding(handoff_path), 'canonical_bindings_unchanged': 26,
    'stable_design_gate_sha256': gate_hash, 'prior_compute_fields_unchanged': True,
    'package_and_external_F19_receipts_and_full_status_bytes_before_this_receipt': observed_bytes,
    'additional_receipt_byte_reserve': 65536, 'artifact_cap_bytes': 33554432,
    'within_cap_including_reserve': True, 'conservative_charged_seconds': 900,
    'finalizer_elapsed_seconds': time.monotonic()-started,
    'no_background_jobs_or_scientific_executables_started': True,
})
print(json.dumps({'passed': True, 'manifest_sha256': manifest_binding['sha256'],
    'closure_sha256': digest(out/'FINAL_CLOSURE.json'), 'verification_sha256': digest(out/'FINAL_VERIFICATION.json'),
    'files': len(files), 'payload_bytes': payload_bytes, 'all_artifact_bytes_with_external_status': observed_bytes+(out/'FINAL_VERIFICATION.json').stat().st_size,
    'charged_seconds': 900, 'canonical_partition': [242,38,1,4,199]}))
