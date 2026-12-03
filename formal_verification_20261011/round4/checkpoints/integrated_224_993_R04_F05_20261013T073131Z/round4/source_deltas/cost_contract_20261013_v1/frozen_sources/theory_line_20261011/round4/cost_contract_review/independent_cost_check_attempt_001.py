"""Read-only source review plus independent scalar accounting; no learner imports."""
import ast
import hashlib
import itertools
import json
from pathlib import Path
import sys
import time
import traceback
import types

sys.dont_write_bytecode = True
HERE = Path(__file__).resolve().parent
PROJECT = HERE.parents[2]
PEER = PROJECT / 'experiment_line_20261011/round4/cost_contract'


def main():
    start, cpu = time.perf_counter(), time.process_time()
    control = PROJECT / 'research/continuous_20261012'
    assert json.loads((control/'CONTROL.json').read_text())['mode'] == 'active'
    assert not (control/'STOP.json').exists()
    attempt = len(list(HERE.glob('independent_attempt_*.json'))) + 1
    output = HERE / f'independent_attempt_{attempt:03d}.json'
    record = {'status':'started','one_standard_library_thread':True,'learner_imports':0,
              'array_loads':0,'data_loads':0,'training_updates':0,'test_prediction_reads':0}
    output.write_text(json.dumps(record,indent=2)+'\n')
    checks = []
    hashes = {}

    def digest(path):
        path = Path(path)
        assert path.suffix not in {'.npz','.npy'} and path.name not in {'sat.tst','sat.trn'}
        value = hashlib.sha256(path.read_bytes()).hexdigest()
        hashes[str(path.relative_to(PROJECT))] = value
        return value

    def check(name, condition):
        assert condition, name
        checks.append(name)

    try:
        manifest = PEER/'MANIFEST_v1.json'
        check('exact_frozen_manifest',digest(manifest)=='02639ca4852720b4172b2f9b16d1e8becdb8466d568cf6d2153f2b7b149e1cc7')
        m = json.loads(manifest.read_text())
        for name, expected in m['files'].items():
            check('manifest_member:'+name,digest(PEER/name)==expected)
        bindings = json.loads((PEER/'SOURCE_BINDINGS_v1.json').read_text())
        for name, expected in bindings['inputs'].items():
            check('source_binding:'+name,digest(PROJECT/name)==expected)
        text = (PEER/'contract.py').read_text()
        tree = ast.parse(text)
        for node in ast.walk(tree):
            if isinstance(node,(ast.Import,ast.ImportFrom)):
                names = [node.module] if isinstance(node,ast.ImportFrom) else [x.name for x in node.names]
                check('standard_library_only:'+str(names),all(x in {'dataclasses','fractions','math'} for x in names))
        # Execute only the reviewed scalar contract. No importlib bytecode or learner module.
        module = types.ModuleType('_independent_scalar_contract')
        module.__file__ = str(PEER/'contract.py')
        sys.modules[module.__name__] = module
        exec(compile(tree,str(PEER/'contract.py'),'exec'),module.__dict__)
        c = module

        # Independently expanded polynomials from inherited source primitives and declared scans.
        E = lambda h: 877638*h+374336
        U = 15575
        A = lambda h: 352*h+128
        K = lambda h,hp: 696*(h+hp)+208
        Q = lambda h: 61634*h+60467
        L = lambda h: 60242*h+55621
        O = lambda h: 62805*h+61412
        I = lambda h: 696*h+346170
        S = lambda h: 106920911*h+48708577
        T = lambda h: 512+6*h
        Pg = lambda h,k: 282650*h+1521292+24*k*k+48*k
        Pd = lambda h: 370*h+136
        X = lambda h,hp,kind: 2*E(hp)+K(h,h)+K(h,hp)+A(h)+A(hp)+(Pg(h,hp-h) if kind=='grow' else Pd(h))+L(h)+L(hp)+7975
        # Scan all admitted widths, but do not repeat the owner's 26,894 comparison suite.
        for h in range(4,49):
            expected = [A(h),E(h),U,Q(h),L(h),O(h),I(h),S(h),T(h),Pd(h)]
            actual = [c.state_check(h),c.epoch_cost(h),c.stream_epoch(),c.checkpoint(h),c.gate(h),c.output_cost(h),c.initialization(h),c.fixed_cost(h),c.decision_cost(h),c.proposal_cost(h,h-1,'delete')]
            check(f'polynomial_width_{h}',actual==expected)
            for k in range(1,min(4,48-h)+1):
                check(f'growth_width_{h}_k_{k}',c.proposal_cost(h,h+k,'grow')==Pg(h,k) and c.contest_extra(h,h+k,'grow')==X(h,h+k,'grow'))
            if h>4:check(f'deletion_extra_{h}',c.contest_extra(h,h-1,'delete')==X(h,h-1,'delete'))

        def direct(flags):
            # Independent 120-epoch time line. Events add only disjoint challenger costs.
            width=8;total=I(8)+Q(8);checkpoints={0:8};extras=0
            for epoch in range(1,121):
                total += E(width)+U
                if epoch in [20,40,60,80,100,120]:
                    slot=epoch//20-1;kind='grow' if slot%2==0 else 'delete'
                    hp=width+4 if kind=='grow' else width-1
                    total += T(width)+X(width,hp,kind)
                    extras += T(width)+X(width,hp,kind)
                    if flags[slot]:width=hp
                if epoch%5==0:
                    total += Q(width);checkpoints[epoch]=width
            return total,checkpoints,extras

        counts={'histories':0,'all_slots_admitted':0,'terminal_pass':0,'checkpoint_pass':0}
        worst_reservation_slack=None;cases={}
        for flags in itertools.product((False,True),repeat=6):
            path=c.simulate(flags)
            total,checkpoints,extra=direct(flags)
            check('independent_full_path:'+str(flags),path['executed_projected_before_output']==total and path['checkpoint_widths']==checkpoints and path['extra_used']==extra)
            check('all_six_slots_admitted:'+str(flags),all(e['budget_permitted'] for e in path['events']))
            counts['histories']+=1;counts['all_slots_admitted']+=6
            for option in path['selected_checkpoint_options']:
                h=option['selected_width'];ep=option['selected_epoch']
                check(f'independent_selected_output:{flags}:{ep}',option['projected_complete_fit_work']==total+O(h) and option['matched_scratch_work']==S(h))
                counts['checkpoint_pass']+=100*(total+O(h))<=115*S(h)
                # Exact selected-width threshold, with signed ceiling handled by integer arithmetic.
                numerator=100*(total+61412)-115*48708577
                denominator=115*106920911-100*62805
                hmin=-(-numerator//denominator)
                check(f'selected_width_threshold:{flags}:{ep}',(100*(total+O(h))<=115*S(h))==(h>=hmin))
            counts['terminal_pass']+=path['selected_checkpoint_options'][-1]['passes_cost_only']
            if flags in [(False,)*6,(True,)*6,(True,False)*3,(False,True)*3]:
                cases[str(flags)]={'terminal':path['selected_checkpoint_options'][-1], 'initial_checkpoint':path['selected_checkpoint_options'][0]}
            for event in path['events']:
                slack=event['total_cap']-event['total_if_reserved_with_tail']
                worst_reservation_slack=slack if worst_reservation_slack is None else min(worst_reservation_slack,slack)

        # Full-tail allowance must cover previously larger selected checkpoints after deletion.
        check('historical_larger_selected_state_at_terminal',c.tail_bound(4,120,20)==O(20)>O(4))
        check('full_tail_terminal_contains_output',c.tail_bound(4,120,20)>0)
        check('full_tail_counts_future_detector',c.tail_bound(8,20,12)==100*(E(8)+U)+20*Q(8)+O(12)+5*T(48))
        check('integer_budget_equality_allowed',c.affordable(10,90,100,3,14,3,20))
        check('one_unit_total_overrun_rejected',not c.affordable(10,91,100,3,14,3,20))
        check('one_unit_extra_overrun_rejected',not c.affordable(10,90,100,3,15,3,20))
        for completed in [0,1,60]:
            ledger=c.Ledger(100);ledger.add('prefix',10);ledger.fail('scalar_fault',60,completed)
            check(f'partial_reservation_{completed}',ledger.failure['conservative_charged_total']==70 and ledger.failure['remaining_declared_proxy_reservation_upper']==60-completed)
        check('complete_counts',counts=={'histories':64,'all_slots_admitted':384,'terminal_pass':52,'checkpoint_pass':892})
        record.update(status='passed',checks=len(checks),check_names=checks,source_sha256=hashes,
                      independent_counts=counts,named_cases=cases,minimum_total_reservation_slack=worst_reservation_slack,
                      full_tail_scope='Continuation-only tail; every later edit must replace it through a fresh reservation.',
                      declared_proxy_not_hardware_bound=True, numerical_adapter_not_tested=True)
    except BaseException as exc:
        record.update(status='failed_preserved',error=repr(exc),traceback=traceback.format_exc(),checks=len(checks),check_names=checks,source_sha256=hashes)
        raise
    finally:
        record.update(wall_seconds=time.perf_counter()-start,cpu_seconds=time.process_time()-cpu)
        output.write_text(json.dumps(record,indent=2)+'\n')
        print(json.dumps({k:v for k,v in record.items() if k not in ['source_sha256','check_names','named_cases','traceback']},indent=2))


if __name__=='__main__':main()
