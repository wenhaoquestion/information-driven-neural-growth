"""Render already-reviewed pilot results; no fitting or raw data access."""
from pathlib import Path
import json, hashlib

ROOT = Path(__file__).resolve().parents[1]

def read(path):
    return json.loads(path.read_text())

def sha(path):
    return hashlib.sha256(path.read_bytes()).hexdigest()

def number_or_na(value, digits=6):
    return 'n/a' if value is None else f'{value:.{digits}f}'


def configuration_rows(records, labels):
    """Group display rows by method alias and selected request, never across aliases."""
    rows = []
    for label in labels:
        groups = {}
        for record in records:
            if label not in record['labels']:
                continue
            c = record['request']; key = (c['width'], c['lr'], c['schedule'])
            groups.setdefault(key, []).append(record)
        for (width, lr, schedule), group in sorted(groups.items()):
            seeds = ', '.join(str(r['seed']) for r in sorted(group, key=lambda r: r['seed']))
            selected = ', '.join(str(v) for v in sorted({r['width'] for r in group}))
            boundary = 'yes' if lr in [.003, .03] else 'no'
            rows.append(f'| {label} | {seeds} | {width} | {lr:g} | {schedule} | {selected} | {boundary} |')
    return rows


def render():
    control = ROOT.parents[1] / 'research/continuous_20261012'
    assert not (control / 'STOP.json').exists()
    status = read(control / 'CONTROL.json')
    assert status['mode'] == 'active' and status['round'] == 'round04'
    summary_path = ROOT / 'results/analysis/summary.json'
    audit_path = ROOT / 'review/TEST_AUDIT.json'
    records_path = ROOT / 'results/analysis/seed_records.json'
    assert summary_path.exists() and audit_path.exists() and records_path.exists(), 'Wait for frozen analysis and independent TEST_AUDIT.'
    s = read(summary_path)
    audit = read(audit_path)
    assert audit['status'] == 'passed' and audit['frozen_analyzer_agrees']
    assert audit['frozen_analyzer_summary_sha256'] == sha(ROOT / 'results/analysis/summary.json')
    assert s['complete_failure_free_primary_cohort'] and not s['failures']
    assert audit['evaluation_lock_sha256'] == s['evaluation_lock_sha256'] == sha(ROOT / 'EVALUATION_LOCK.json')
    assert s['analyzer_sha256'] == sha(ROOT / 'code/analyze.py')
    records = read(records_path)
    assert len(records) == s['unique_evaluated_models']
    for label, method in s['methods'].items():
        rows = sorted((r for r in records if label in r['labels']), key=lambda r: r['seed'])
        checked = audit['method_rows'][label]
        assert [r['seed'] for r in rows] == s['seeds']
        assert [r['stem'] for r in rows] == method['models'] == [r['stem'] for r in checked]
        assert [r['selected_epoch'] for r in rows] == method['selected_epochs']
        for record, verified in zip(rows, checked):
            c = record['request']
            assert record['stem'] == f"{c['arm']}_h{c['width']}_lr{c['lr']}_{c['schedule']}_s{record['seed']}"
            assert all(record[key] == verified[key] for key in ['seed', 'width', 'params', 'fit_work'])
            assert record['model_sha256'] == verified['parameter_sha256']
    p = s['primary']; ci = p['ce']; decision = p['classification']; methods = s['methods']
    outcomes = {
        'useful_conditional_scratch_alternative': 'The prespecified criterion supports a useful scratch alternative when the dynamic-selected width is supplied.',
        'useful_dynamic_path_on_this_task': 'The prespecified criterion supports the screened procedure on this fixed task at its allowed fitting-work premium.',
        'path_associated_quality_advantage_with_work_tradeoff': 'The screened procedure has a path-associated CE advantage on this fixed task, but fails the prespecified fitting-work premium limit.',
        'unresolved_or_quality_cost_tradeoff': 'The prespecified primary criterion remains unresolved or exposes a quality–cost tradeoff.',
    }
    lines = ['# R04 Landsat Satellite prospective pilot', '', outcomes[decision['outcome']], '',
        f"The primary paired difference is scratch minus screened CE: **{ci['mean']:+.6f}**, optimizer-seed 95% t(7) interval **[{ci['lower']:+.6f}, {ci['upper']:+.6f}]**. The scratch/screened ratio of mean complete fitting work is **{decision['scratch_work_ratio_of_means']:.6f}**. These figures come from all eight prespecified seeds; the numerical-failure-free cohort and independent reconstruction are required for this classification.", '',
        'This is one dataset/split with eight optimization randomizations. It does not establish a general benchmark advantage, independent geographical generalization, or the isolated causal effect of growing rather than training at fixed size.', '',
        '## Design and provenance', '',
        'The public UCI Statlog Landsat Satellite task was selected for feasibility before downloading or observing its held-out outcomes. Source: Srinivasan (1993), DOI [10.24432/C55887](https://doi.org/10.24432/C55887), [UCI dataset and CC BY 4.0 licence](https://archive.ics.uci.edu/dataset/146/statlog+landsat+satellite). It has 36 inputs and six present classes. The official 4,435 training rows were split once into 3,102 fit, 662 gate and 671 outer-development rows, stratified with RNG 20114001. Mean and population standard deviation were estimated only on fit rows. The official 2,000-row test was opened only after all models/configurations and source lineage were locked. Its nearby image patches may overlap; row randomization does not establish spatial independence.', '',
        'All procedures use the same fit/gate/development rows, 120-epoch horizon, three learning rates [.003,.01,.03], and constant/cosine schedules. Each configuration is tuned on seeds 20114100/101 and final comparisons use 20114200–20114207. Gate-best checkpoints from epochs 0, 5, …, 120 are returned, with earlier ties; the full 120-epoch fitting tail is charged. Dynamic methods make additional adaptive gate queries, recorded below. Equal label access does not imply equal query counts or adaptivity.', '',
        'Dynamic arms start at width 8 and are bounded by 4–48. The inherited zero-incoming/nonzero-outgoing birth rule uses class-adapted growth counts 4/5 for six classes, further capped by remaining width headroom; it is not exact-duplicate splitting or random-incoming/zero-outgoing birth. Cached refits all proposed branches for two epochs; screened retains continuation plus one structural candidate for the second epoch; grow-only removes deletion candidates. The fixed grid covers widths 8, 12, 16, 24, 32 with all six configurations and both tuning seeds. Same-width scratch receives each screened-selected width and is tuned at that exact width, reusing identical grid trials when available. Grid best and smallest-within .005-CE grid compact are both reported.', '',
        'The primary .005-CE margin and work limits were frozen before test outcomes. Conditional scratch qualifies only if the upper paired CE bound is ≤.005 and its ratio of mean full fitting work is ≤.85. A screened CE advantage requires the lower bound to exceed .005; useful dynamic performance additionally requires screened/scratch mean fitting work ≤1.15. All secondary comparisons are descriptive without a multiplicity-adjusted success claim.', '',
        '## Held-out results', '',
        '| Procedure | CE | Accuracy | Selected width | Allocated parameters | Full fit work (B) | Brier | ECE10 |',
        '|---|---:|---:|---:|---:|---:|---:|---:|']
    for label, m in methods.items():
        q = m['probability_means']; v = m['means']
        lines.append(f"| {label} | {q['ce']:.6f} | {q['accuracy']:.4%} | {v['width']:.3f} | {v['params']:.3f} | {v['fit_work']/1e9:.6f} | {q['brier']:.6f} | {q['ece10']:.6f} |")
    lines += ['', 'Values are means over eight seeds; B denotes one billion proxy units. Full fitting work includes the complete training horizon, structural candidates, gate selection/copies and one outer-development score; HPO/discovery is separate. Brier is the mean sum over six classes. ECE10 uses the fixed bins [0,.1), …, [.9,1] and is descriptive.', '',
        '| Procedure | Mean confidence | Correct-prediction CE | Error-prediction CE |',
        '|---|---:|---:|---:|']
    for label, m in methods.items():
        lines.append(f"| {label} | {m['probability_means']['confidence']:.6f} | {number_or_na(m['pooled_correct']['ce'])} | {number_or_na(m['pooled_error']['ce'])} |")
    lines += ['', 'Correct/error subset CE pools predictions across the eight seeds, weighting by subset size. These reuse the same test examples; they are not independent additional observations. Empty subsets are n/a.']
    ac = p['accuracy']
    lines += ['', f"Paired scratch minus screened accuracy: {100*ac['mean']:+.4f} percentage points, descriptive 95% interval [{100*ac['lower']:+.4f}, {100*ac['upper']:+.4f}] percentage points. CE and accuracy measure different prediction properties; neither replaces the frozen primary endpoint.", '',
        '![Quality, size and full fitting work](results/analysis/quality_size_cost.png)', '',
        '| Secondary contrast (left minus right) | Mean CE difference | CE 95% interval | Accuracy difference (pp) | Accuracy 95% interval (pp) | Work ratio (left/right) |',
        '|---|---:|---:|---:|---:|---:|']
    for name, q in s['secondary'].items():
        v = q['ce']; a = q['accuracy']
        lines.append(f"| {name} | {v['mean']:+.6f} | [{v['lower']:+.6f}, {v['upper']:+.6f}] | {100*a['mean']:+.4f} | [{100*a['lower']:+.4f}, {100*a['upper']:+.4f}] | {q['work_ratio_of_means']:.6f} |")
    lines += ['', '## Selection, query access and state identity', '',
        'All secondary intervals are descriptive. Their independent unit is the optimization seed.', '',
        '| Method alias | Seeds | Initial width | LR | Schedule | Selected widths | LR-grid boundary |',
        '|---|---|---:|---:|---|---|---|']
    lines += configuration_rows(records, methods)
    lines += ['', 'This table groups identical configurations within each method alias. Shared fixed requests remain visible under every alias and count only once in actual executed-fit totals. Initial width equals supplied architecture for fixed procedures; dynamic procedures can change width. Boundary selections are reported without extending the search.', '',
        '| Procedure | Selected epochs | Mean terminal width | Mean gate loss calls | Mean gate rows | Mean learner seconds | Mean recorded trial seconds |',
        '|---|---|---:|---:|---:|---:|---:|']
    for label, m in methods.items():
        v = m['means']; lines.append(f"| {label} | {m['selected_epochs']} | {v['terminal_width']:.3f} | {v['gate_calls']:.3f} | {v['gate_rows']:.3f} | {v['learner_seconds']:.3f} | {v['whole_trial_seconds']:.3f} |")
    lines += ['', 'Selected epoch 0 or 120 marks a horizon boundary; all runs still execute through epoch 120. Gate loss calls and rows are cumulative query access, not distinct examples.', '',
        '| Procedure | Mean nonzero parameters | Dense forward proxy/row | Selected full state (KiB) | Peak live branch states (KiB) | Rank array bound (MiB) | Test-batch inference (ms) |',
        '|---|---:|---:|---:|---:|---:|---:|']
    for label, m in methods.items():
        v = m['means']
        lines.append(f"| {label} | {v['nonzero_params']:.3f} | {v['dense_forward_work_per_row']:.1f} | {v['selected_state_bytes']/1024:.3f} | {v['peak_branch_state_bytes']/1024:.3f} | {v['rank_working_array_upper_bytes']/1024**2:.3f} | {v['inference_seconds_full_test']*1000:.3f} |")
    lines += ['', 'Resource columns are eight-seed means; the peak columns average each run’s reported maximum. Memory columns are distinct reported state/array accounting quantities, not measured process RSS or an additive peak-memory estimate. Test-batch timing averages 20 dense forward calls per checkpoint path on the same 2,000 rows; it is descriptive shared-machine timing.']
    ids = audit['identity_counts']
    lines += ['', f"There are {ids['labelled_seed_records']} labelled seed records represented by {ids['checkpoint_paths']} evaluated checkpoint paths (one returned checkpoint per executed final-cohort fit), containing {ids['distinct_parameter_states']} distinct parameter states and {ids['distinct_full_states']} distinct full optimizer/metadata states. The frozen analyzer's field `unique_evaluated_models` means checkpoint paths; the content-based counts above provide the stricter identity denominators. Identical parameters may arise through different charged fitting paths. These counts describe the final evaluation cohort, not all tuning checkpoints. Actual study costs retain every executed fit, including fits whose parameter states coincide.", '',
        'The returned checkpoint can precede the terminal state; selected widths, identities and parameter counts must not be replaced by terminal values. Dense allocated parameters are 43h+6, including zero-valued trainable coordinates. Wall time is descriptive on this shared local machine; the operation proxy is not a literal hardware FLOP count.', '',
        '## Search and amortized accounting', '',
        '| Procedure/scenario | M=1 (B) | M=10 (B) | M=100 (B) |',
        '|---|---:|---:|---:|']
    scenarios = s['scenario_costs']['scenarios']
    for label in dict.fromkeys(v['label'] for v in scenarios):
        vals = [next(v['total_work'] for v in scenarios if v['label'] == label and v['delivered_fits'] == n)/1e9 for n in [1,10,100]]
        lines.append('| '+label+' | '+' | '.join(f'{v:.6f}' for v in vals)+' |')
    cost = s['actual_costs']
    historical = 'unavailable' if cost['historical_diagnostics_work'] is None else f"{cost['historical_diagnostics_work']:,}"
    lines += ['', 'These are arithmetic reuse scenarios, not additional trainings. Supplied-architecture scratch excludes discovery; the conservative discovery scenario charges dynamic tuning, one dynamic width-discovery fit per delivery, all requested-width tuning, and scratch fitting. The supplied-width scenario still includes tuning at every requested width, including reused grid evidence. The incremental scenario assumes dynamic tuning, width discovery and reused fixed-width search evidence already paid. All scenarios reuse the observed requested-width pool and eight-seed mean costs; they do not forecast which widths future runs would discover. Never add these overlapping scenarios to actual study totals. The fixed grid receives the same finite ceiling as a dynamic tuning arm, but its actual search expenditure is not matched to dynamic search expenditure.', '',
        f"Actual pre-test training/search work: **{cost['pretest_training_search_work']:,}** proxy units, including **{cost['hpo_and_selection_work']:,}** HPO/selection and **{cost['pilot_complete_fit_work']:,}** final-cohort fitting. Locked evaluator work: **{cost['single_locked_evaluation_work']:,}**. Probability-summary analysis proxy: **{cost['analysis_probability_statistics_proxy']:,}**. Independent test reconstruction proxy: **{audit['audit_probability_proxy_work']:,}**. Audit hashing/IO/interval arithmetic and accumulated earlier research/design costs are not fully metered and are not assumed zero. The analyzer-recorded historical diagnostics ledger is {historical} proxy units, reported separately with the versioned corrections in historical_diagnostics/. Separate training-side audit ledgers are retained in review/. None of these categories is treated as a fully metered grand total.", '',
        '## Stage wall times and instrumentation', '',
        '| Stage | Runner lineage | Trials | Work (B) | Sum learner seconds | Sum recorded trial seconds | Recorded stage seconds | Outside trial timers (s) |',
        '|---|---|---:|---:|---:|---:|---:|---:|']
    legacy_stages = {'tune_cached', 'tune_screened', 'tune_grow_only', 'tune_fixed'}
    for stage, record in s['stages'].items():
        wall = record['completion']['batch_seconds_this_invocation']
        trial = record['whole_trial_seconds_sum']
        version = 'v3' if stage in legacy_stages else 'v4'
        lines.append(f"| {stage} | {version} | {record['trial_count']} | {record['executed_work']/1e9:.6f} | {record['learner_seconds_sum']:.3f} | {trial:.3f} | {wall:.3f} | {wall-trial:.3f} |")
    lines += ['', 'The learner timer covers the numerical kernel plus its instrumentation. The recorded trial timer adds the outer-development score and model/checkpoint serialization, but stops before receipt hash calculation and the final JSON receipt write. Stage timers include repeated guard/ledger checks, setup, bookkeeping and some final-summary processing; the difference above is not pure guard overhead or additional training. The stage field covers its final invocation, not end-to-end process lifetime; if saved completed trials were resumed, their recorded trial totals may span invocations and the residual is not directly comparable.', '',
        'Stage timing endpoints differ by runner version: v3 records after writing the full summary, while v4 records before writing the already-serialized summary/completion pair. Neither includes pre-stage review validation or the final completion write. Host contention and changed JSON bookkeeping prevent interpreting cross-version wall-time ratios as algorithmic speedups.', '',
        '## Review, deviations and scope', '',
        'The resource/orchestration amendment, prepared after development-side tuning and before test decoding, increased cumulative retained artifacts from the implemented 1 GiB ceiling to 2 GiB, preserving 1 GiB per stage, 1,800 seconds per stage and 1.5T training/search work. It followed a measured storage underestimate before held-out access. A compact in-memory ledger metadata cache was added after read-only timing showed repeated JSON parsing could exceed the unchanged batch time limit; each cache access still hashes all current receipt bytes and model/checkpoint hashes remain freshly validated. Original v3 HPO and v4 downstream wall times therefore include different bookkeeping overhead. No model, seed, margin, schedule, horizon, numerical kernel or analyzer changed. Original v3 stages retain their original signatures and completion hashes. The reviewed v4 lineage and coordinator storage decision are bound by the evaluation lock. The complete frozen cohort contains no retained failures or seed replacements.', '',
        'Independent audits recompute checkpoint and test metrics and check saved full-state identities, recorded proposal/selection decisions, minibatch streams and declared cost ledgers. They also reconstruct the primary interval and classification from saved evidence; they do not replay every training gradient. This is an implementation/evidence audit of the same experiment, not independent dataset replication. Test access consists of the single locked evaluator pass and one authorized independent reconstruction; neither permits subsequent outcome-driven tuning.', '',
        'Historical unit deletion/recovery diagnostics are reported separately in historical_diagnostics/REPORT.md with corrected identity denominators. They do not demonstrate necessity of every unit in this new task. Neither compactness nor survival alone proves useful causal contribution. The present procedure comparison also does not isolate SVD direction optimality or growth-path causality.', '',
        f"Evaluation lock SHA256: `{s['evaluation_lock_sha256']}`. Frozen analyzer SHA256: `{s['analyzer_sha256']}`. Report formatter SHA256: `{sha(Path(__file__))}`. Independent test audit SHA256: `{sha(ROOT / 'review/TEST_AUDIT.json')}`.", '']
    target = ROOT / 'REPORT.md'
    assert not target.exists(), 'Version existing reports instead of silently replacing them.'
    target.write_text('\n'.join(lines))
    print(target)

if __name__ == '__main__':
    render()
