"""Bounded independent AST/scalar recheck; no learner, NumPy or data imports."""
import ast
import difflib
import hashlib
import json
import math
from pathlib import Path
import time

HERE = Path(__file__).resolve().parent
ROOT = HERE.parents[2]
V1 = ROOT / 'experiment_line_20261011/round4/cost_contract'
R1 = V1 / 'revisions/r1'

def main():
    start = time.perf_counter()
    ctl = ROOT / 'research/continuous_20261012/CONTROL.json'
    assert json.loads(ctl.read_text())['mode'] == 'active'
    assert not ctl.with_name('STOP.json').exists()
    checks = []
    def check(name, predicate):
        assert predicate, name
        checks.append(name)
    digest = lambda p: hashlib.sha256(p.read_bytes()).hexdigest()
    check('v1_manifest', digest(V1/'MANIFEST_v1.json') == '02639ca4852720b4172b2f9b16d1e8becdb8466d568cf6d2153f2b7b149e1cc7')
    check('r1_manifest', digest(R1/'MANIFEST_R1.json') == '8e3e0c5986c86b34057b8ea96b118d2f48561f4193c952dcaadb0dea1c307137')
    for base, manifest in [(V1,'MANIFEST_v1.json'), (R1,'MANIFEST_R1.json')]:
        files = json.loads((base/manifest).read_text())['files']
        check(manifest+'_all_members', all(digest(base/p) == h for p,h in files.items()))
    old, new = (V1/'contract.py').read_text(), (R1/'contract.py').read_text()
    patch = ''.join(difflib.unified_diff(old.splitlines(True), new.splitlines(True),
                    fromfile='cost_contract/contract.py (frozen v1)',
                    tofile='cost_contract/revisions/r1/contract.py'))
    check('exact_source_diff', patch == (R1/'SOURCE_DIFF.patch').read_text())
    trees = [ast.parse(old), ast.parse(new)]
    changed = []
    for a,b in zip(trees[0].body, trees[1].body):
        if ast.dump(a,include_attributes=False) != ast.dump(b,include_attributes=False):
            changed.append(a.name if isinstance(a,ast.FunctionDef) else 'module_docstring')
    check('only_two_helpers_and_docstring_change',
          len(trees[0].body) == len(trees[1].body) and changed == ['module_docstring','choose_challenger','accept_challenger'])
    spaces = []
    for tree in trees:
        ns = {'math':math, 'C':6, 'MAX_H':48, 'MIN_H':4}
        nodes = [n for n in tree.body if isinstance(n,ast.FunctionDef)
                 and n.name in ('accept_challenger','choose_challenger')]
        exec(compile(ast.Module(body=nodes,type_ignores=[]), '<source scalar helpers>', 'exec'), ns)
        spaces.append(ns)
    old_accept, accept = spaces[0]['accept_challenger'], spaces[1]['accept_challenger']
    choose = spaces[1]['choose_challenger']
    c0=c1=.1; q0=.08; q1=.10400000000000001
    g0,g1=c0-q0,c1-q1; gain=(g0+g1)/2
    se=math.sqrt((g0-gain)**2+(g1-gain)**2)/math.sqrt(2)
    cm,qm=(c0+c1)/2,(q0+q1)/2
    check('historical_scalar_witness_preserved', old_accept('grow',8,12,cm,qm,se) is True)
    check('corrected_paired_witness_rejects', accept('grow',8,12,cm,qm,gain,se) is False)
    # Isolated scalar API sentinels below need not be realizable loss vectors.
    # They verify statistic dependencies and boundary/tie logic, not models.
    check('growth_exact_threshold_rejects', accept('grow',8,12,.2,.1,.002,0.) is False)
    check('growth_next_float_above_accepts', accept('grow',8,12,.2,.1,math.nextafter(.002,math.inf),0.) is True)
    check('deletion_exact_inclusive_threshold', accept('delete',8,7,.1,.1,-.002,0.) is True)
    check('deletion_next_float_below_rejects', accept('delete',8,7,.1,.1,math.nextafter(-.002,-math.inf),0.) is False)
    check('eligible_but_bad_score_rejects', accept('grow',8,12,.1,.2,.02,0.) is False)
    check('growth_score_tie_prefers_smaller_continuation', accept('grow',8,12,.125,.121,.005,0.) is False)
    check('deletion_score_tie_prefers_smaller_challenger', accept('delete',8,7,0.,.001,-.001,0.) is True)
    check('equal_width_score_order_prefers_continuation', accept('delete',8,8,.1,.1,0.,0.) is False)
    for i in range(4):
        for label,bad in [('nan',math.nan),('pos_inf',math.inf),('neg_inf',-math.inf)]:
            args=[.2,.1,.01,0.]; args[i]=bad
            try: accept('grow',8,12,*args)
            except FloatingPointError: failed=True
            else: failed=False
            check(f'nonfinite_stat_{i}_{label}_fails',failed)
    try: accept('grow',8,12,.2,.1,.01,-math.ulp(0.))
    except FloatingPointError: failed=True
    else: failed=False
    check('negative_standard_error_fails',failed)
    units=[{'id':i,'born':0,'norm2':1.} for i in [70,20,60,10,30,50,40,80]]
    check('norm_tie_uses_stable_id',choose(1,8,units)==('delete',1,10))
    check('norm_tie_ignores_row_order',choose(1,8,list(reversed(units)))==('delete',1,10))
    for label,bad in [('nan',math.nan),('pos_inf',math.inf),('negative',-1.)]:
        amended=[dict(u) for u in units]
        amended[0].update(born=8,norm2=bad)  # ineligible but actually computed
        try: choose(1,8,amended)
        except FloatingPointError: failed=True
        else: failed=False
        check('computed_ineligible_norm_'+label+'_fails',failed)
    for event,born in [(8,4),(16,12),(24,20)]:
        check(f'default_clock_{event}_probation',event-born>=2)
    check('selection_proxy_envelope_covered',8*662+35 <= 2*(6*662+14)+3)
    result={'review_id':'R04-E02-R1-THEORY-01','status':'pass','checks':len(checks),'check_names':checks,
            'changed_ast_nodes':changed,'source_sha256':{'v1_contract.py':digest(V1/'contract.py'),'r1_contract.py':digest(R1/'contract.py'),'SOURCE_DIFF.patch':digest(R1/'SOURCE_DIFF.patch')},
            'witness':{'paired_mean_gain':gain,'paired_se':se,'mean_ce_difference':cm-qm,'old_accepts':True,'r1_accepts':False,'scope':'Synthetic two-scalar interface fixture, not a 662-row gate or historical numerical learner error.'},
            'sentinel_scope':'Other synthetic scalar inputs isolate API inequalities/dependencies; they are not asserted to be realizable paired loss vectors or legal full trajectories.',
            'cost_selection_envelope':5331,'retained_selection_charge':7975,'cost_formula_delta':0,
            'measured_wall_seconds':time.perf_counter()-start,'numeric_threads':1,'script_invocations':1,
            'learner_numpy_imports':0,'model_arrays_raw_data_predictions_read':0,'training_calls':0,'full_history_simulations':0,
            'overhead':'Source reading, prose, orchestration and process startup not fully metered.'}
    with (HERE/'INDEPENDENT_RECHECK.json').open('x') as f:
        json.dump(result,f,indent=2);f.write('\n')
    print(json.dumps(result))

if __name__=='__main__':
    main()
