"""Package already-generated evidence. No numerical imports, raw-data decode or fit."""
from pathlib import Path
import datetime as dt
import hashlib
import json

ROOT = Path(__file__).resolve().parents[1]
PROJECT = ROOT.parents[1]


def read(rel):
    return json.loads((ROOT / rel).read_text())


def sha(path):
    h = hashlib.sha256()
    with path.open('rb') as f:
        for chunk in iter(lambda: f.read(1024 * 1024), b''):
            h.update(chunk)
    return h.hexdigest()


def binding(rel):
    p = ROOT / rel
    return {'path': str(p.relative_to(PROJECT)), 'sha256': sha(p)}


def write_new(rel, value):
    p = ROOT / rel
    assert not p.exists(), f'Preserve and version existing evidence: {p}'
    p.write_text(json.dumps(value, indent=2, ensure_ascii=False) + '\n')


def main():
    control = PROJECT / 'research/continuous_20261012'
    assert json.loads((control / 'CONTROL.json').read_text())['mode'] == 'active'
    assert not (control / 'STOP.json').exists()
    now = dt.datetime.now(dt.timezone.utc).isoformat()
    s = read('results/analysis/summary.json')
    lock = read('EVALUATION_LOCK.json')
    assert s['primary']['classification']['outcome'] == 'unresolved_or_quality_cost_tradeoff'
    assert s['complete_failure_free_primary_cohort']
    stage_order = ['tune_cached', 'tune_screened', 'tune_grow_only', 'tune_fixed',
                   'select_dynamic', 'pilot_dynamic', 'tune_conditional', 'select_fixed', 'pilot_fixed']
    stages = []
    for i, name in enumerate(stage_order):
        rel = f'results/{name}/completion.json'
        c = read(rel)
        assert c['failures'] == []
        stages.append({'stage': name, 'runner_lineage': 'v3' if i < 4 else 'v4',
                       'trials': c['trials'], 'work': c['executed_work'],
                       'selection_work_already_included': c['selection_work'],
                       'recorded_stage_seconds': c['batch_seconds_this_invocation'],
                       'source': binding(rel)})
    total = sum(x['work'] for x in stages)
    assert total == lock['all_pretest_work'] == s['actual_costs']['pretest_training_search_work']
    assert sum(x['trials'] for x in stages) == 190
    audit_names = ['audit_tune_cached.json', 'audit_tune_screened.json', 'audit_tune_grow_only.json',
                   'audit_tune_fixed.json', 'audit_pilot_dynamic.json', 'ALL_STAGE_AUDIT.json']
    audits = []
    for name in audit_names:
        rel = f'review/{name}'
        a = read(rel)
        assert a['status'] == 'passed' and not a['test_access'] and a['training_updates'] == 0
        audits.append({'work': a['audit_forward_proxy_work'], 'seconds': a['seconds'], 'source': binding(rel)})
    audit_work = sum(a['work'] for a in audits)
    assert audit_work == 5415088155
    e = read('results/evaluation/completion.json')
    a = read('results/analysis/completion.json')
    t = read('review/TEST_AUDIT.json')
    h = read('historical_diagnostics/summary.json')
    categories = {
        'prospective_training_and_selection': total,
        'locked_evaluation_including_repeated_inference_timing': e['executed_work'],
        'probability_analysis_declared_proxy': a['analysis_probability_statistics_proxy'],
        'independent_training_reconstruction': audit_work,
        'independent_test_reconstruction': t['audit_probability_proxy_work'],
        'historical_diagnostics_corrected': h['corrected_total_work'],
    }
    assert categories['historical_diagnostics_corrected'] == 3461197364
    ledger = {
        'schema_version': 1, 'task_id': 'R04-E01', 'created_at_utc': now,
        'scope': 'Partial metered operation-proxy subtotal for enumerated completed work, not total research cost or hardware FLOPs.',
        'categories': categories, 'partial_metered_subtotal': sum(categories.values()),
        'unmetered_or_not_aggregated_work': [
            'Accumulated prior-round method development and research design.',
            'Synthetic implementation/fault checks and auxiliary reviews are preserved separately and not fully aggregated here.',
            'Hashing, serialization, I/O, report writing, manifest construction, plotting and some statistical/review arithmetic.'
        ],
        'unknown_cost_is_not_zero': True,
        'pretest_breakdown': {k: s['actual_costs'][k] for k in ['hpo_and_selection_work', 'pilot_complete_fit_work']},
        'stages': stages, 'independent_training_audit_invocations': audits,
        'independent_training_audit_reuse': 'ALL_STAGE_AUDIT charges only its 70 newly reconstructed fits; prior five audit receipts are reused without recounting their predictions.',
        'timings_seconds': {
            'sum_recorded_stage_invocations': sum(x['recorded_stage_seconds'] for x in stages),
            'locked_evaluation': e['seconds'], 'probability_analysis': a['seconds'],
            'independent_training_reconstruction': sum(x['seconds'] for x in audits),
            'independent_test_reconstruction': t['seconds'],
            'independent_test_wrapper_inclusive_alternative': read('review/TEST_AUDIT_RUN.json')['seconds'],
            'historical_forward': h['forward_completion']['seconds'],
            'historical_recovery': h['recovery_completion_raw']['seconds'],
        },
        'timing_scope': 'Scopes overlap; do not sum wrapper with enclosed test audit. v3 stage timer ends after summary writing; v4 ends before final serialized summary/completion writes. Neither includes pre-stage review validation or final completion write. These are not end-to-end or controlled algorithmic-speed measurements.',
        'scenario_costs': binding('results/analysis/scenarios.json'),
        'scenario_warning': 'The 27 prespecified M=1/10/100 scenarios overlap, use observed requested widths and seed means, and must not be added to executed study totals.',
        'evidence': [binding(p) for p in ['EVALUATION_LOCK.json', 'results/analysis/summary.json',
                    'results/evaluation/completion.json', 'results/analysis/completion.json',
                    'review/TEST_AUDIT.json', 'review/TEST_AUDIT_RUN.json', 'historical_diagnostics/summary.json']],
    }
    write_new('COMPUTE_LEDGER.json', ledger)
    access = read('results/evaluation/TEST_ACCESS.json')
    exposure = {
        'schema_version': 1, 'task_id': 'R04-E01', 'created_at_utc': now,
        'dataset': 'UCI Statlog Landsat Satellite 146; official sat.tst, 2000 rows',
        'test_sha256': lock['test_sha256'], 'current_status': 'exposed',
        'pretest_record': {'previously_decoded_at_lock': lock['test_previously_decoded'], 'evidence': binding('EVALUATION_LOCK.json'),
                           'preparation': 'Raw bytes were downloaded and hashed, not decoded, during task selection and pretest preparation.'},
        'events': [
            {'order': 1, 'kind': 'locked_evaluation',
             'started_at_utc': dt.datetime.fromtimestamp(access['unix_time'], dt.timezone.utc).isoformat(),
             'raw_test_decode_count': 1, 'checkpoint_paths_evaluated': e['unique_models'],
             'details': 'One locked evaluator invocation. Each path includes metric/loss/probability forwards and 20 additional dense-forward timing repeats, all within the charged evaluator work. This is not one forward call.',
             'evidence': [binding('results/evaluation/TEST_ACCESS.json'), binding('results/evaluation/completion.json')]},
            {'order': 2, 'kind': 'frozen_probability_analysis', 'raw_test_decode_count': a['raw_test_files_loaded'],
             'details': 'Prespecified frozen analysis of saved evaluation arrays; no fitting/reselection.',
             'evidence': [binding('results/analysis/completion.json'), binding('results/analysis/summary.json')]},
            {'order': 3, 'kind': 'authorized_independent_reconstruction', 'raw_test_decode_count': t['official_test_decodes'],
             'distinct_parameter_prediction_calls': t['actual_prediction_calls'],
             'coincident_path_reuses': t['numerically_identical_parameter_paths_reused'],
             'details': 'One explicitly authorized independent decode after root evaluation/analysis. Saved probabilities and per-example CE matched bitwise. No model update or selection.',
             'evidence': [binding('review/TEST_AUDIT_RUN.json'), binding('review/TEST_AUDIT.json')]}
        ],
        'completed_raw_test_decodes': 2, 'post_exposure_training_or_reselection': 0,
        'further_test_decode_planned': False,
        'ongoing_evidence_use': 'Reports, peer reviews and arithmetic checks may read saved metrics/predictions. Such reuse is exposed-data analysis, not a fresh holdout.',
        'inference_scope': 'Eight optimizer seeds reuse this fixed test; they do not create independent datasets or examples.',
        'future_boundary': 'A new seed/split/method cannot make this dataset pristine. Any future work must disclose this history and follow a separately assigned development/evaluation plan.',
        'historical_task': {'dataset': 'Pendigits', 'status_before_round4': 'already exposed in prior rounds',
                            'round4_historical_diagnostic_new_test_accesses': h['test_files_accessed'],
                            'evidence': binding('historical_diagnostics/INTERFACE.md'),
                            'scope': 'Historical diagnostics use saved states and fit/development data; this ledger does not replace older rounds test-exposure records.'},
    }
    assert exposure['completed_raw_test_decodes'] == sum(x['raw_test_decode_count'] for x in exposure['events'])
    write_new('TEST_EXPOSURE_HISTORY.json', exposure)
    print(json.dumps({'partial_metered_subtotal': ledger['partial_metered_subtotal'],
                      'training_search': total, 'audit_training': audit_work,
                      'stage_seconds': ledger['timings_seconds']['sum_recorded_stage_invocations'],
                      'test_decodes': exposure['completed_raw_test_decodes']}))


if __name__ == '__main__':
    main()
