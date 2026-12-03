"""Independent scalar review; imports only the frozen shape-only cost module."""
import ast
import collections
import datetime
import hashlib
import itertools
import json
import pathlib
import runpy
import sys
import time
import traceback

HERE = pathlib.Path(__file__).resolve().parent
ROOT = HERE.parents[2]
OUT = HERE / 'attempt_001'
OUT.mkdir(exist_ok=False)
(OUT / 'check_costs.py').write_bytes(pathlib.Path(__file__).read_bytes())
start = time.perf_counter()
receipt = {'review_id': 'R04-E03-COST-T01', 'numeric_threads': 1,
           'training_calls': 0, 'model_data_array_access': 0,
           'numpy_or_learner_imports': 0, 'projected_work_is_executed': False}
checks = 0


def check(predicate, label):
    global checks
    checks += 1
    if not predicate:
        raise AssertionError(label)


try:
    control = ROOT / 'research/continuous_20261012'
    check(json.loads((control / 'CONTROL.json').read_text())['mode'] == 'active', 'active')
    check(not (control / 'STOP.json').exists(), 'STOP absent')
    source = HERE / 'snapshot/costs.py'
    digest = hashlib.sha256(source.read_bytes()).hexdigest()
    check(digest == '5c6949a696ee4a3e938d5b85d5429d82f621ab6f7958e0797d042062bb09ece1', 'snapshot hash')
    tree = ast.parse(source.read_text())
    imports = [ast.unparse(n) for n in ast.walk(tree) if isinstance(n, (ast.Import, ast.ImportFrom))]
    check(imports == ['from dataclasses import dataclass'], 'standard-library-only import')
    check(all(isinstance(n, (ast.Expr, ast.ImportFrom, ast.Assign, ast.FunctionDef, ast.ClassDef))
              for n in tree.body), 'reviewed top-level forms')
    # Text inspection establishes only definitions, literal VERSION, docstrings
    # and the standard dataclass decorator run at module load.
    module = runpy.run_path(str(source))
    c = module['Costs']()
    check('numpy' not in sys.modules, 'no numerical package imported')

    # Independently collected affine expansions at the frozen main dimensions.
    formulas = {
        'P': (43, 6), 'A': (528, 354), 'epoch_preamble': (528, 236169),
        'epoch': (963036, 800192), 'gate': (62094, 144723),
        'checkpoint': (64014, 149926), 'development': (62931, 151387),
        'output': (64851, 151949), 'init': (872, 346412),
        'fixed': (117230393, 102138551), 'norm': (562, 365),
    }
    old = {'A': (352, 128), 'epoch': (877638, 374336),
           'gate': (60242, 55621), 'checkpoint': (61634, 60467),
           'development': (61061, 61076), 'output': (62805, 61412),
           'init': (696, 346170), 'fixed': (106920911, 48708577),
           'norm': (370, 136)}
    for h in range(4, 49):
        for name, (a, b) in formulas.items():
            check(getattr(c, name)(h) == a*h+b, f'{name} affine h={h}')
        for m in (1, 30, 128):
            check(c.train_batch(h, m) == 279*m*h + 174*m + 3882*h + 971,
                  f'batch expansion h={h} m={m}')
        for r in (662, 671, 3102):
            check(c.evaluate(h, r) == (93*r+528)*h + 218*r+407,
                  f'CE evaluation h={h} r={r}')
            check(c.evaluate(h, r, True) == (93*r+528)*h + 225*r+412,
                  f'accuracy evaluation h={h} r={r}')
        check(c.copy_state(h,h) == 1920*h+562, 'clone expansion')
        for k in (1, 4, 5):
            check(c.proposal(h,k) == 289030*h + 1885520 + 26*k*k + 84*k,
                  f'proposal expansion h={h} k={k}')
    check(c.stream() == 15575, 'stream unchanged')
    for h in range(4,49):
        for hp in range(4,49):
            check(c.copy_state(h,hp) <= c.copy_bound(max(h,hp)), 'copy envelope')
            check(c.selection_pair(h,hp) == 528*(h+hp)+8852, 'pair expansion')
    check(c.selection_screened([48,48]) == 66205, 'screened two max rows')
    for h in range(4,49):
        for e in range(h+1):
            check(c.rank_cached(h,e) <= c.rank_cached(48,48), 'cache upper')
            check(c.rank_fallback(h,e) <= c.rank_fallback(48,48), 'fallback upper')
        check(c.utility(h) <= c.utility(48), 'utility max monotonic domain')

    # Independent hypothetical shape recurrence, never a fitted decision rule.
    ends = (20,40,60,80,100,120)
    old_r16 = 106920911*16 + 48708577
    cap_old, extra_old = 115*old_r16//100, 15*old_r16//100

    def scenario(flags, mode):
        cap, extra_cap = ((cap_old, extra_old) if mode == 'new_cost_old_absolute_caps'
                          else (115*c.fixed(16)//100, 15*c.fixed(16)//100))
        h = largest = 8
        spent = c.init(h)+c.checkpoint(h)
        initial_feasible = spent+c.candidate_tail(h,0,h) <= cap
        extra_used = actual_extra = 0
        points = [(0,h)]
        events = []
        epoch = 0
        while epoch < 120:
            if epoch+2 not in ends:
                spent += c.epoch(h)+c.stream()
                epoch += 1
                if epoch % 5 == 0:
                    spent += c.checkpoint(h); points.append((epoch,h))
                continue
            end = epoch+2; slot = ends.index(end)
            kind = 'grow' if slot % 2 == 0 else 'delete'
            hp = h+4 if kind == 'grow' else h-1
            legal = kind == 'grow' or h > 4
            detector = c.decision(h)
            spent += detector; extra_used += detector; actual_extra += detector
            x = c.contest_extra(h,hp,kind) if legal else 0
            gap = c.selection_pair()-c.selection_pair(h,hp) if legal else 0
            reserved_x = x+gap if mode == 'consistent_max_width_charge' else x
            charged_x = x+gap if mode in ('snapshot_calls','consistent_max_width_charge') else x
            w = max(h,hp); future = (5-slot)*c.decision(48)
            full = 2*(c.epoch(h)+c.stream())+reserved_x+c.checkpoint(w)+c.candidate_tail(w,end,max(largest,w))
            admitted = legal and spent+full <= cap and extra_used+reserved_x+future <= extra_cap
            record = {'end':end,'h':h,'hp':hp,'admitted':admitted,
                      'full_slack':cap-spent-full,'extra_slack':extra_cap-extra_used-reserved_x-future,
                      'charge_minus_reserved_selector':gap if mode=='snapshot_calls' and admitted else 0}
            spent += 2*(c.epoch(h)+c.stream())
            if admitted:
                spent += charged_x
                extra_used += reserved_x
                actual_extra += charged_x
                if flags[slot]: h=hp
            largest=max(largest,h)
            spent += c.checkpoint(h); points.append((end,h)); epoch=end
            events.append(record)
        options = [{'epoch':e,'width':w,'work':spent+c.output(w),'scratch':c.fixed(w),
                    'ratio':(spent+c.output(w))/c.fixed(w),
                    'passes_cost_only':100*(spent+c.output(w))<=115*c.fixed(w)} for e,w in points]
        check(len(points)==25, 'all checkpoints retained')
        check(h<=20 and max(w for _,w in points)<=20, 'candidate max width20')
        return {'flags':list(flags),'initial_tail_fits':initial_feasible,'events':events,
                'terminal_width':h,'extra_used':extra_used,'actual_extra_charged':actual_extra,
                'extra_gap':actual_extra-extra_used,'total_cap':cap,'extra_cap':extra_cap,
                'max_output_exceeds_cap':max(r['work'] for r in options)>cap,
                'actual_extra_exceeds_cap':actual_extra>extra_cap,'selected_options':options}

    modes = ('corrected_actual_width_charge','snapshot_calls','consistent_max_width_charge','new_cost_old_absolute_caps')
    histories = {mode:[scenario(flags,mode) for flags in itertools.product((False,True),repeat=6)] for mode in modes}
    summaries = {}
    for mode, hs in histories.items():
        opts = [o for row in hs for o in row['selected_options']]
        patterns=collections.Counter(''.join('1' if e['admitted'] else '0' for e in row['events']) for row in hs)
        summaries[mode]={'histories':len(hs),'initial_tail_feasible_count':sum(r['initial_tail_fits'] for r in hs),
            'admission_patterns':dict(patterns),'hypothetical_admitted_events':sum(e['admitted'] for r in hs for e in r['events']),
            'terminal_width_min':min(r['terminal_width'] for r in hs),'terminal_width_max':max(r['terminal_width'] for r in hs),
            'ratio_min':min(o['ratio'] for o in opts),'ratio_max':max(o['ratio'] for o in opts),
            'checkpoint_options_passing_cost_only':sum(o['passes_cost_only'] for o in opts),'checkpoint_options':len(opts),
            'cap_violating_histories':sum(r['max_output_exceeds_cap'] for r in hs),
            'extra_cap_violating_histories':sum(r['actual_extra_exceeds_cap'] for r in hs),
            'max_unrecorded_extra':max(r['extra_gap'] for r in hs),
            'minimum_full_reservation_slack':min(e['full_slack'] for r in hs for e in r['events']),
            'deletion_only':next(r for r in hs if r['flags']==[False,True,False,True,False,True]),
            'growth_only':next(r for r in hs if r['flags']==[True,False,True,False,True,False])}
    block={'ten_epochs':10*c.epoch(48),'five_constructions':5*c.copy_bound(48),
           'proposal':c.proposal(48,5),'cached_rank':c.rank_cached(48,48),
           'full_fallback':c.rank_fallback(48,48),'six_gates':6*c.gate(48),
           'full_screened_two_row_selection':c.selection_screened([48,48]),
           'shortlist_sort':c.screen_sort(4),'detector':c.decision(48)}
    check(sum(block.values())==c.screened_event_bound(), 'block decomposition')
    screen=c.init(8)+120*c.stream()+24*sum(block.values())+25*c.checkpoint(48)+c.output(48)
    check(screen==c.screened_fit_bound(),'screened fit partition')
    h=20
    utility={'two_streams':2*c.stream(),'continuation_clone':c.copy_state(h,h),
             'two_continuation_epochs':2*c.epoch(h),'continuation_CE':c.evaluate(h,671),
             'all_unit_removals':h*c.copy_state(h,h-1),'all_unit_recovery_epochs':h*2*c.epoch(h-1),
             'all_unit_immediate_and_recovered_CE':h*2*c.evaluate(h-1,671),
             'bookkeeping_reserved_but_not_charged_by_snapshot_engine':c.utility_bookkeeping(h)}
    check(sum(utility.values())==c.utility(h),'utility branch partition')
    bound=c.cohort_bounds()
    check(bound['fitting_12_upper']==4*(screen+c.candidate_fit_bound()+c.fixed(20)),'12 fit partition')
    check(bound['utility_8_upper']==8*sum(utility.values()),'8 utility partition')
    receipt.update(status='pass',source_sha256=digest,checked_cost_version=module['VERSION'],
        import_audit=imports,affine_formulas=formulas,prior_affine_formulas=old,
        affine_deltas={n:[formulas[n][i]-ab[i] for i in (0,1)] for n,ab in old.items()},
        fixed16={'old':old_r16,'new':c.fixed(16),'delta':c.fixed(16)-old_r16,
                 'old_cap':cap_old,'new_cap':c.candidate_fit_bound(),
                 'old_extra_cap':extra_old,'new_extra_cap':15*c.fixed(16)//100},
        screened_block=block,screened_block_total=sum(block.values()),utility20_components=utility,
        cohort_bounds=bound,scenario_summaries=summaries,
        conditional_scope='Shape/proxy scenarios only, not observed frequencies, quality, actual fits or final adapter acceptance.')
    (OUT/'HISTORIES.json').write_text(json.dumps(histories,indent=2)+'\n')
except BaseException as exc:
    receipt.update(status='failed_preserved',error=repr(exc),traceback=traceback.format_exc())
finally:
    receipt.update(checks=checks,measured_wall_seconds=time.perf_counter()-start,
                   recorded_at_utc=datetime.datetime.now(datetime.timezone.utc).isoformat(),
                   overhead='Process startup, manual review, noninstrumented hashes/I/O, authoring and orchestration unknown.')
    (OUT/'RECEIPT.json').write_text(json.dumps(receipt,indent=2)+'\n')
    print(json.dumps({k:receipt[k] for k in ('status','checks','measured_wall_seconds')},indent=2))
    if receipt['status']!='pass':
        print(receipt['traceback']); sys.exit(1)
