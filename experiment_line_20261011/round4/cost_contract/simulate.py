"""Scalar-only exhaustive budget simulation for the ONE frozen design intent.

Never imports a learner or reads data/model/test arrays or prediction records.
Every attempted invocation receives its own retained resource receipt.
"""
from pathlib import Path
import ast
import datetime as dt
import hashlib
import itertools
import json
import sys
import time
import traceback

import contract as c

ROOT = Path(__file__).resolve().parent
PROJECT = ROOT.parents[2]
CONTROL = PROJECT / 'research/continuous_20261012'


def sha(p):
    return hashlib.sha256(p.read_bytes()).hexdigest()


def guard(start):
    assert not (CONTROL / 'STOP.json').exists(), 'Human STOP overrides simulation'
    assert json.loads((CONTROL / 'CONTROL.json').read_text())['mode'] == 'active'
    assert time.perf_counter() - start <= 120, 'Bounded scalar simulation'


def write(p, data):
    p.write_text(json.dumps(data, indent=2, ensure_ascii=False) + '\n')


def run():
    start, cpu = time.perf_counter(), time.process_time()
    guard(start)
    runs = ROOT / 'runs'
    runs.mkdir(exist_ok=True)
    dest = runs / f'attempt_{len(list(runs.glob("attempt_*"))) + 1:03d}'
    dest.mkdir(exist_ok=False)
    rec = {'status': 'started', 'created_at_utc': dt.datetime.now(dt.timezone.utc).isoformat(),
           'source_sha256': {'contract.py': sha(ROOT / 'contract.py'), 'simulate.py': sha(Path(__file__)),
                             'DESIGN_INTENT_v1.json': sha(ROOT / 'DESIGN_INTENT_v1.json')},
           'numeric_threads': 1, 'learner_calls': 0, 'optimizer_updates': 0, 'model_forward_calls': 0,
           'raw_data_or_test_decodes': 0, 'model_array_loads': 0, 'test_prediction_reads': 0,
           'cost_scope': 'Measured standard-library scalar diagnostic runtime; projected learner proxy values are hypothetical, not executed training charges. Source/reasoning/orchestration overhead is not fully metered.'}
    write(dest / 'RESOURCE.json', rec)
    try:
        tests = []
        def check(name, cond):
            assert cond, name
            tests.append(name)
        # Independent closed forms of inherited formulas, before new checks.
        for h in (4, 8, 12, 16, 20, 48):
            check(f'parameters_{h}', c.parameters(h) == 43 * h + 6)
            check(f'forward_{h}', c.forward_cost(h, 662) == 662 * (89 * h + 30))
            inherited_epoch = c.epoch_cost(h) - (2*c.N * (h + 2*c.C) + 25*(2*c.parameters(h)+c.state_check(h)+12))
            check(f'epoch_source_{h}', inherited_epoch == 860484*h+296088)
            check(f'copy_source_{h}', c.copy_cost(h, h+4) == 696*(2*h+4)+208)
        # Norm ties and probation depend only on current metadata and original clock.
        units = [dict(id=i, born=0, norm2=2.) for i in range(8)]
        check('tie_to_smallest_stable_id', c.choose_challenger(1, 8, units)[2] == 0)
        young = [dict(id=i, born=8, norm2=0.) for i in range(8)]
        check('no_eligible_delete_no_fallback', c.challenger_shape(1, 8, young) is None)
        full = [dict(id=i, born=0, norm2=1.) for i in range(48)]
        check('no_growth_headroom_skip', c.challenger_shape(0, 4, full) is None)
        check('growth_headroom_clip_predeclared', c.challenger_shape(0, 4, full[:46])[1] == 2)
        check('growth_positive_margin', c.accept_challenger('grow', 8, 12, .5, .48, .005))
        check('small_growth_gain_rejected', not c.accept_challenger('grow', 8, 12, .5, .499, .01))
        check('deletion_can_accept_small_increase', c.accept_challenger('delete', 12, 11, .5, .5005, .01))
        check('deletion_large_increase_rejected', not c.accept_challenger('delete', 12, 11, .5, .51, .01))
        try:
            c.accept_challenger('grow', 8, 12, float('nan'), .4, .1)
        except FloatingPointError:
            tests.append('nonfinite_gate_is_failure_not_rejection')
        else:
            raise AssertionError('nonfinite gate accepted')
        check('both_budget_boundaries_inclusive', c.affordable(10,90,100,5,10,5,20))
        check('total_reservation_over_cap_skips', not c.affordable(10,91,100,5,10,5,20))
        check('extra_reservation_over_cap_skips', not c.affordable(10,90,100,5,11,5,20))
        ledger = c.Ledger(100)
        ledger.add('prefix', 10)
        ledger.fail('synthetic_partial_call', 60, 15)
        check('partial_lower_bound', ledger.failure['completed_lower_bound'] == 25)
        check('partial_unknown_residual', ledger.failure['remaining_declared_proxy_reservation_upper'] == 45)
        check('partial_conservative_charge', ledger.failure['conservative_charged_total'] == 70)
        try:
            ledger.add('forbidden_retry', 1)
        except AssertionError:
            tests.append('failed_ledger_blocks_continuation')
        else:
            raise AssertionError('failed ledger continued')

        paths = []
        for flags in itertools.product((False, True), repeat=6):
            guard(start)
            path = c.simulate(flags)
            check(f'full_horizon_{len(paths)}', path['selected_checkpoint_options'][-1]['selected_epoch'] == 120)
            check(f'full_streams_{len(paths)}', path['projected_ledger_before_output']['epoch_streams'] == 120*c.stream_epoch())
            check(f'extra_budget_{len(paths)}', path['extra_used'] <= path['extra_cap'])
            check(f'all_selection_choices_within_absolute_budget_{len(paths)}', all(o['projected_complete_fit_work'] <= path['total_cap'] for o in path['selected_checkpoint_options']))
            # Historical flags never affect whether this slot was budgeted.
            paths.append(path)
        for i, a in enumerate(paths):
            for j, b in enumerate(paths):
                for slot in range(6):
                    if a['flags'][:slot] == b['flags'][:slot]:
                        check(f'no_future_outcome_in_budget_{i}_{j}_{slot}',
                              a['events'][slot]['budget_permitted'] == b['events'][slot]['budget_permitted'] and
                              a['events'][slot]['choice'] == b['events'][slot]['choice'])
        fixed = {str(h): c.fixed_cost(h) for h in range(4, 49)}
        named = {}
        for name, flags in [('all_rejected', (False,)*6), ('all_accepted', (True,)*6),
                            ('growth_only_accepted', (True,False)*3),
                            ('deletion_only_accepted', (False,True)*3)]:
            p = next(p for p in paths if tuple(p['flags']) == flags)
            named[name] = {'terminal': p['selected_checkpoint_options'][-1],
                           'earliest_checkpoint': p['selected_checkpoint_options'][0],
                           'executed_contests': sum(e['budget_permitted'] for e in p['events']),
                           'accepted_growths': sum(e['adopted']=='grow' for e in p['events']),
                           'accepted_deletions': sum(e['adopted']=='delete' for e in p['events']),
                           'extra_used': p['extra_used'],
                           'minimum_ratio_all_checkpoints': min(o['ratio'] for o in p['selected_checkpoint_options']),
                           'maximum_ratio_all_checkpoints': max(o['ratio'] for o in p['selected_checkpoint_options'])}
        all_options = [o for p in paths for o in p['selected_checkpoint_options']]
        summary = {
            'candidate': 'single_challenger_v1', 'hypothetical_flag_histories': len(paths),
            'checkpoint_choices_per_history': 25,
            'simulated_costs_are_not_measured_training': True,
            'same_fixed_rule_for_every_history': True,
            'fixed16_reference_work': c.fixed_cost(16), 'total_cap': paths[0]['total_cap'],
            'extra_cap': paths[0]['extra_cap'], 'fixed_scratch_by_width': fixed,
            'named_regimes': named,
            'terminal_cost_pass_histories': sum(p['selected_checkpoint_options'][-1]['passes_cost_only'] for p in paths),
            'terminal_cost_fail_histories': sum(not p['selected_checkpoint_options'][-1]['passes_cost_only'] for p in paths),
            'all_checkpoint_choices_cost_pass': sum(o['passes_cost_only'] for o in all_options),
            'all_checkpoint_choices_cost_fail': sum(not o['passes_cost_only'] for o in all_options),
            'ratio_range_over_all_hypothetical_choices': [min(o['ratio'] for o in all_options),max(o['ratio'] for o in all_options)],
            'choices_are_correlated_and_not_probabilities': True,
            'guarantee': 'Absolute declared-proxy cap with full tail and chosen-output reserve; no guarantee of 1.15 relative to returned-width scratch, quality, useful deletions or hardware runtime.',
            'quality_metrics': 'not computed', 'further_training_authorized': False,
            'checks_passed': len(tests), 'partial_failure_example': ledger.failure,
        }
        write(dest/'SIMULATION.json', {'summary': summary, 'paths': paths})
        write(dest/'CHECKS.json', {'status': 'passed', 'checks': tests})
        rec.update(status='passed', wall_seconds=time.perf_counter()-start, cpu_seconds=time.process_time()-cpu,
                   projected_scenarios=len(paths), scalar_checks=len(tests),
                   output_sha256={'SIMULATION.json':sha(dest/'SIMULATION.json'),'CHECKS.json':sha(dest/'CHECKS.json')})
        write(dest/'RESOURCE.json',rec)
        print(json.dumps({'attempt':str(dest.relative_to(PROJECT)),'summary':summary,'resources':rec},ensure_ascii=False))
    except BaseException as exc:
        rec.update(status='failed_preserved', error=repr(exc), traceback=traceback.format_exc(),
                   wall_seconds=time.perf_counter()-start,cpu_seconds=time.process_time()-cpu)
        write(dest/'RESOURCE.json',rec)
        raise


if __name__ == '__main__':
    run()
