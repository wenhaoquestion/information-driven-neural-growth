"""Freeze the R04-E02 text/scalar package; never decode data/model/predictions."""
from pathlib import Path
import hashlib
import json
import time
from datetime import datetime, timezone

BASE = Path(__file__).resolve().parent
ROOT = BASE.parents[2]
CONTROL = ROOT / 'research/continuous_20261012/CONTROL.json'
STOP = ROOT / 'research/continuous_20261012/STOP.json'


def digest(path):
    with path.open('rb') as stream:
        value = hashlib.sha256()
        for block in iter(lambda: stream.read(1024 * 1024), b''):
            value.update(block)
    return value.hexdigest()


def write(name, value):
    path = BASE / name
    assert not path.exists(), f'Immutable packaging output already exists: {name}'
    path.write_text(json.dumps(value, indent=2, ensure_ascii=False) + '\n')


def run():
    start, cpu = time.perf_counter(), time.process_time()
    control = json.loads(CONTROL.read_text())
    assert not STOP.exists() and control['mode'] == 'active' and control['round'] == 'round04'
    now = datetime.now(timezone.utc).isoformat()
    expected = {
        'research/continuous_20261012/EXPERIMENT_COST_CONTRACT_R04_E02_EN.md': '6b9245a23fd4378267fa19dd150ba84808dc7a33f9af644cc72c42f0c42735e0',
        'experiment_line_20261011/round4/FINAL_MANIFEST.json': '03f5c7572c29a3907bf2c2a15835bf7f4506cf4010533c61ebb8e3da0e5af5f4',
        'experiment_line_20261011/round4/EVALUATION_LOCK.json': 'fc01843f455a6b345603c95d64b98f82f2a94446de244609a4f47945fc16e776',
        'experiment_line_20261011/round4/REPORT.md': '9def737f136a2230ee42cc87d4a8e902af409fbd22e3b2310f5529ea0158968d',
        'experiment_line_20261011/round4/RESULTS_INTERFACE.md': 'ce53e36779e7fc620ba64a8feb34f32a3ba15db0dbbada53c74c3fbdecdd1630',
        'experiment_line_20261011/round4/code/kernel.py': '221ae546ba0f37c8de8aaf722ddf56479712d348d7cbd4c86f7a7c983969806b',
        'experiment_line_20261011/round4/code/study.py': '2d89331def7175b5e6eece4173951bb9f6d558397511caa9095525c67bf6e344',
        'experiment_line_20261011/round4/code/analyze.py': '14c58b9f660f59446e82dc4b713ea91e151f2b0a7cd9e8d4be90c301b18f6a05',
        'experiment_line_20261011/round2/code/controller.py': 'd84189630bfe0f88a9a330262f14d4ecb9bc04f3a54c91d06fb53dad14fe29fe',
        'experiment_line_20261011/round2/stage_a/code/cached_rank.py': 'e6a4b2694f0ed040e2169e0a2e75fdc4f91bedf6e81fe3feba5e02a4c08d68a9',
        'experiment_line_20261011/round2/stage_a/code/adaptive_original.py': 'f39cc01147953a3ebe924dc01df6a07464ff8f6b410cd469c788c7a210e49849',
        'theory_line_20261011/round4/pilot_review/INTERFACE_v1.md': '1c9c1ab432cf2bceea91ada9269e07dac2af0fab719181c2f94d48639c421ed1',
        'theory_line_20261011/round4/pilot_review/MANIFEST_v1.json': 'f4f88b474b5ae7c302794ea42005070bb2fcb6e37b7ef6b7ee0a74f06b6b0789',
        'research/continuous_20261012/reviews/HB04_THEORY_NEXT_QUESTION_AUDIT.md': '20a196a455294d51281425913c319491cfbba2e4a9fbc3b54075690c234ddc2a',
        'research/continuous_20261012/reviews/HB04_REDUNDANT_GATE_COST.json': '1c981a9bd1fb72eed11714217a56160b3f438ea0ea9a298b4d874df3b9473431',
    }
    for name, wanted in expected.items():
        assert digest(ROOT / name) == wanted, name
    theory_base = ROOT / 'theory_line_20261011/round4/pilot_review'
    theory = json.loads((theory_base / 'MANIFEST_v1.json').read_text())
    for name, wanted in theory['files'].items():
        assert digest(theory_base / name) == wanted, name
    old = json.loads((ROOT / 'experiment_line_20261011/round4/FINAL_MANIFEST.json').read_text())
    old_source_checks = {p: h for p, h in expected.items() if p in old['files']}
    assert all(old['files'][p] == h for p, h in old_source_checks.items())
    write('SOURCE_BINDINGS_v1.json', {
        'task_id': 'R04-E02', 'created_at_utc': now, 'manifest_base': str(ROOT),
        'inputs': expected, 'all_input_bindings_passed': True,
        'theory_package_files_byte_hash_verified': len(theory['files']),
        'theory_check_scope': 'Bytes only; no decoding or analysis of saved test results/predictions.',
        'e01_manifest_entry_count': len(old['files']),
        'e01_source_document_files_reverified': old_source_checks,
        'e01_scope': 'Original manifest identity and listed source/document bindings verified. The full 1216-file payload was NOT rehashed in E02; no raw dataset/model/prediction payload was opened. Earlier coordinator verification remains prior evidence, not a new E02 check.',
        'e01_or_peer_files_written': 0,
        'verification_wall_seconds': time.perf_counter() - start,
        'verification_cpu_seconds': time.process_time() - cpu,
    })
    attempts = [json.loads((BASE / f'runs/attempt_{i:03}/RESOURCE.json').read_text()) for i in (1, 2)]
    review = json.loads((BASE / 'review/ADVERSARIAL_REVIEW.json').read_text())
    prose = json.loads((BASE / 'review/FINAL_REVIEW_ADDENDUM.json').read_text())
    measured = [a['wall_seconds'] for a in attempts] + [
        .005405458, .002522, .000406, .000872375,
        review['resource']['scalar_wall_seconds'],
        review['resource']['this_binding_hash_seconds_before_write'],
        prose['measured_comparison_hash_seconds'], prose['binding_seconds_before_write'],
        time.perf_counter() - start,
    ]
    write('RESOURCE_ACCOUNTING_v1.json', {
        'task_id': 'R04-E02', 'created_at_utc': now,
        'limits': {'diagnostic_runtime_seconds': 600, 'compute_threads': 2, 'new_artifact_bytes': 52428800},
        'simulation_attempts': attempts,
        'independent_review_resource': review['resource'],
        'final_prose_review_resource': {k: v for k, v in prose.items() if 'seconds' in k},
        'source_cost_scalar_hash_seconds': .005405458,
        'source_state_hash_write_before_final_write_seconds': .002522,
        'source_state_final_hash_seconds': .000406,
        'final_interface_chinese_review_seconds': .000872375,
        'source_state_read_write_conservative_allowance_seconds': 6,
        'source_state_allowance_note': 'Round the source reviewer approximate five-second allowance upward; its separate 4+1+0.002522 terms exceed five slightly.',
        'packaging_seconds_before_resource_write': measured[-1],
        'known_metered_diagnostic_wall_subtotal_seconds': sum(measured),
        'source_shell_IO_and_reasoning_orchestration_overhead': 'Not exhaustively metered; unknown, not zero. Diagnostic subtotal is not end-to-end elapsed time. Short source-read calls and final packaging/delivery IO are separate overhead.',
        'known_numeric_thread_max': 1,
        'failed_scalar_attempts': 0, 'superseded_successful_scalar_attempts': 1,
        'current_successful_scalar_attempts': 1, 'independent_scalar_audit_attempts': 1,
        'learner_calls': 0, 'optimizer_updates': 0, 'model_forward_calls': 0,
        'model_array_loads': 0, 'raw_data_or_test_decodes': 0, 'test_prediction_analysis_calls': 0,
        'new_training_seed_executions': 0, 'training_proxy_executed_this_task': 0,
        'projected_W_values_are_not_executed_compute': True,
        'historical_costs_preserved_separately': 'lineage/R04_E01_STATUS_BEFORE_E02.json and frozen R04-E01 COMPUTE_LEDGER.json; not zeroed or added to hypothetical W.',
        'artifact_bytes_before_this_record': sum(p.stat().st_size for p in BASE.rglob('*') if p.is_file()),
        'post_freeze_hash_and_delivery_IO_record': 'PACKAGING_RECEIPT_v1.json and messages/ (outside the stable scientific manifest)',
    })
    excluded = {'MANIFEST_v1.json', 'PACKAGING_RECEIPT_v1.json', 'STATUS.json', 'LATEST.json'}
    files = {str(p.relative_to(BASE)): digest(p) for p in sorted(BASE.rglob('*'))
             if p.is_file() and p.name not in excluded and '__pycache__' not in p.parts and 'messages' not in p.relative_to(BASE).parts}
    bound_bytes = sum((BASE / name).stat().st_size for name in files)
    assert bound_bytes < 52428800
    write('MANIFEST_v1.json', {
        'schema_version': 1, 'task_id': 'R04-E02', 'created_at_utc': now,
        'state': 'ready_for_independent_design_review_only', 'candidate': 'single_challenger_v1',
        'manifest_base': str(BASE), 'files': files, 'bound_file_count': len(files),
        'bound_file_bytes': bound_bytes, 'excluded': sorted(excluded) + ['messages/', '**/__pycache__/'],
        'scope': 'One causal structural-search cost contract and scalar simulations; no numerical learner or rollout authorization.',
        'overall_research_acceptance': 'not_met', 'overall_full_formal_acceptance': 'not_met',
    })
    for name, wanted in files.items():
        assert digest(BASE / name) == wanted
    receipt = {
        'status': 'passed', 'manifest_sha256': digest(BASE / 'MANIFEST_v1.json'),
        'files_verified': len(files), 'bound_file_bytes': bound_bytes,
        'whole_directory_bytes_before_receipt': sum(p.stat().st_size for p in BASE.rglob('*') if p.is_file()),
        'packaging_wall_seconds_before_receipt_write': time.perf_counter() - start,
        'packaging_cpu_seconds_before_receipt_write': time.process_time() - cpu,
        'includes_source_verification_recorded_in_resource': True,
        'resource_subtotal_note': 'For an updated measured subtotal replace resource packaging_seconds_before_resource_write by this full packaging duration; do not add both.',
        'learner_calls': 0, 'array_loads': 0, 'raw_or_test_decodes': 0, 'test_prediction_analysis': 0,
        'future_file_mutations': 'New unbound messages/status only; scientific changes require a delta/new version.'
    }
    write('PACKAGING_RECEIPT_v1.json', receipt)
    print(json.dumps(receipt))


if __name__ == '__main__':
    run()
