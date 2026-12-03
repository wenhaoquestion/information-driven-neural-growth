"""Text/hash packaging for R04-E02-R1; no numerical learner imports."""
from pathlib import Path
from datetime import datetime, timezone
import hashlib
import json
import time

HERE = Path(__file__).resolve().parent
V1 = HERE.parents[1]
ROOT = V1.parents[2]


def sha(path):
    return hashlib.sha256(path.read_bytes()).hexdigest()


def put(name, value):
    path = HERE / name
    assert not path.exists(), name
    path.write_text(json.dumps(value, indent=2, ensure_ascii=False) + '\n')


def guard():
    folder = ROOT / 'research/continuous_20261012'
    assert not (folder / 'STOP.json').exists()
    control = json.loads((folder / 'CONTROL.json').read_text())
    assert control['mode'] == 'active' and control['round'] == 'round04'


def main():
    started, cpu = time.perf_counter(), time.process_time()
    guard()
    original_hash = '02639ca4852720b4172b2f9b16d1e8becdb8466d568cf6d2153f2b7b149e1cc7'
    assert sha(V1 / 'MANIFEST_v1.json') == original_hash
    original = json.loads((V1 / 'MANIFEST_v1.json').read_text())
    for name, expected in original['files'].items():
        assert sha(V1 / name) == expected, name
    regression = json.loads((HERE / 'review/REGRESSION.json').read_text())
    review = json.loads((HERE / 'review/REVIEW_BINDING.json').read_text())
    prose = json.loads((HERE / 'review/FINAL_PROSE_BINDING.json').read_text())
    assert regression['status'] == 'passed' and regression['checks_passed'] == 151
    assert regression['source_sha256']['r1_contract'] == sha(HERE / 'contract.py')
    for name, expected in review['evidence'].items():
        assert sha(HERE / name) == expected
    for name, expected in prose['bindings'].items():
        assert sha(ROOT / name) == expected
    external = [
        'research/continuous_20261012/EXPERIMENT_COST_REVISION_R04_E02_R1_EN.md',
        'research/continuous_20261012/reviews/HB05_PAIRED_SELECTION_AUDIT.md',
        'research/continuous_20261012/reviews/HB05_PAIRED_SELECTION_AUDIT.json',
        'theory_line_20261011/round4/cost_contract_review/DESIGN_DISPOSITION_v1.md',
        'experiment_line_20261011/round2/code/controller.py',
        'experiment_line_20261011/round4/code/kernel.py',
        'experiment_line_20261011/round4/cost_contract/MANIFEST_v1.json',
    ]
    inputs = {name: sha(ROOT / name) for name in external}
    assert inputs[external[3]] == 'fbd3c9789f4d43a220db0926029f044010378240ff680e9788da6ee893066d4b'
    assert inputs[external[2]] == regression['source_sha256']['coordinator_paired_witness']
    assert inputs[external[4]] == regression['source_sha256']['original_selector_source']
    guard()
    put('SOURCE_BINDINGS_R1.json', {
        'task_id': 'R04-E02-R1', 'inputs_project_relative': inputs,
        'original_v1_files_reverified': len(original['files']),
        'original_manifest_unchanged': True,
        'original_files_written': 0,
        'scope': 'Only source, specification, scalar receipt and integrity reads; no data/model/prediction payload.',
    })
    initial = json.loads((HERE / 'INITIAL_INTEGRITY.json').read_text())
    known_before_pack = (initial['hash_and_copy_wall_seconds'] +
                         regression['wall_seconds'] + review['report_hash_seconds_before_write'] +
                         prose['measured_static_read_hash_seconds'])
    put('RESOURCE_R1.json', {
        'task_id': 'R04-E02-R1',
        'limits': {'executed_checks_seconds': 300, 'compute_threads': 1, 'new_artifact_bytes': 20971520},
        'scalar_regression_attempts': 1, 'successful': 1, 'failed': 0,
        'packaging_attempts': 2, 'failed_packaging_attempts': 1,
        'failed_packaging_record': 'packaging_attempts/attempt_001/FAILURE.json',
        'failed_packaging_internal_seconds': 'unknown, not zero; first path-resolution failure preceded timer receipt',
        'failed_packaging_budget_accounting_allowance_seconds': 1,
        'scalar_regression_wall_seconds': regression['wall_seconds'],
        'scalar_regression_cpu_seconds': regression['cpu_seconds'],
        'root_initial_integrity_hash_copy_seconds': initial['hash_and_copy_wall_seconds'],
        'independent_review_binding_hash_seconds': review['report_hash_seconds_before_write'],
        'final_prose_static_read_hash_seconds': prose['measured_static_read_hash_seconds'],
        'known_measured_wall_seconds_before_packaging': known_before_pack,
        'packaging_time_record': 'FREEZE_RECEIPT_R1.json; add once to this subtotal',
        'other_source_read_write_reasoning_orchestration_seconds': 'unknown, not zero; no end-to-end time claim',
        'active_diagnostic_compute_threads_max': 1,
        'full_64_history_reruns': 0,
        'new_learner_optimizer_forward_calls': 0, 'numpy_imports': 0,
        'model_array_raw_data_official_test_saved_prediction_reads': 0,
        'adapter_implementations': 0, 'new_training_seed_executions': 0,
        'proxy_formula_delta': 0,
        'unchanged_projected_costs_are_not_new_executed_work': True,
        'prior_resource_records': '../../RESOURCE_ACCOUNTING_v1.json and PRIOR_EXPERIMENT_STATUS.json; preserved, not zeroed',
        'bytes_before_resource_record': sum(p.stat().st_size for p in HERE.rglob('*') if p.is_file()),
    })
    excluded = {'MANIFEST_R1.json', 'FREEZE_RECEIPT_R1.json', 'STATUS.json'}
    files = {str(p.relative_to(HERE)): sha(p) for p in sorted(HERE.rglob('*'))
             if p.is_file() and p.name not in excluded and '__pycache__' not in p.parts
             and 'messages' not in p.relative_to(HERE).parts}
    size = sum((HERE / name).stat().st_size for name in files)
    assert size < 20971520
    guard()
    put('MANIFEST_R1.json', {
        'schema_version': 1, 'task_id': 'R04-E02-R1',
        'created_at_utc': datetime.now(timezone.utc).isoformat(),
        'state': 'ready_for_independent_source_recheck',
        'manifest_base': str(HERE), 'files': files,
        'file_count': len(files), 'bound_bytes': size,
        'baseline_manifest_sha256': original_hash,
        'original_files_verified_unchanged': len(original['files']),
        'changed_helper_functions': ['choose_challenger', 'accept_challenger'],
        'cost_formula_delta': 0, 'full_64_history_reruns': 0,
        'numerical_adapter_or_fitting_authorized': False,
        'overall_research_acceptance': 'not_met', 'full_formal_coverage': 'not_met',
        'excluded': sorted(excluded) + ['messages/', '**/__pycache__/'],
    })
    for name, expected in files.items():
        assert sha(HERE / name) == expected
    receipt = {
        'status': 'passed', 'manifest_sha256': sha(HERE / 'MANIFEST_R1.json'),
        'file_count_verified': len(files), 'bound_bytes': size,
        'original_manifest_and_30_files_unchanged': True,
        'packaging_wall_seconds_before_receipt_write': time.perf_counter() - started,
        'packaging_cpu_seconds_before_receipt_write': time.process_time() - cpu,
        'total_measured_seconds_before_receipt_write': known_before_pack + time.perf_counter() - started,
        'whole_directory_bytes_before_receipt': sum(p.stat().st_size for p in HERE.rglob('*') if p.is_file()),
        'adapter_learner_array_data_prediction_calls': 0,
        'later_saves': 'New unbound status/messages only; further source edits require a new version.'
    }
    guard()
    put('FREEZE_RECEIPT_R1.json', receipt)
    print(json.dumps(receipt))


if __name__ == '__main__':
    main()
