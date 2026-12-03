"""Preregistered, paired controlled study of residual-based pair nomination."""

from collections import Counter
from concurrent.futures import ProcessPoolExecutor
import hashlib
import importlib.util
from itertools import combinations
import json
import math
import os
from pathlib import Path
import platform
import random
import statistics
import sys
import tempfile
from time import perf_counter_ns

import numpy as np


HERE = Path(__file__).resolve().parent
PROJECT = HERE.parents[3]
INHERITED_CHECK = HERE.parents[1] / 'round_09/prototype/study.py'
spec = importlib.util.spec_from_file_location('round9_evidence_reconstruction', INHERITED_CHECK)
legacy = importlib.util.module_from_spec(spec)
spec.loader.exec_module(legacy)
SEEDS = tuple(range(91000, 91024))
LAWS = ('parity18', 'parity075', 'two_edges', 'linear18', 'stationary')
SEARCH = ('compressed', 'exact', 'permutation', 'lex64', 'early')
POLICIES = SEARCH + ('linear', 'fixed4', 'full', 'factor', 'base')
CONTRASTS = (('compressed','lex64'),) + tuple(('compressed', m) for m in POLICIES if m not in ('lex64','compressed')) + (('exact','lex64'), ('permutation','lex64'))
J, WARM, T, ONSET = 12, 384, 12288, 2049
PAIRS = tuple(combinations(range(J), 2))
PAIR_IDS = {pair: n for n,pair in enumerate(PAIRS)}
PERIODS = {'all':slice(None), 'pre':slice(0, ONSET-1), 'post':slice(ONSET-1, None)}
THRESHOLDS = (.20, .50, .80)
FIELDS = ('bases','feature_masks','labels','probabilities','probe_ids','shadow_probabilities','parent_logits','log_e4','log_e5')


def sha(path):
    with path.open('rb') as stream:
        return hashlib.file_digest(stream, 'sha256').hexdigest()


def frozen():
    manifest = HERE/'freeze.json'
    pinned = json.loads(manifest.read_text())['sha256']
    required = [HERE/f for f in ('PROTOCOL.md','API.md','study.py','nomination_head.py')] + [INHERITED_CHECK]
    for path in required:
        if path.relative_to(PROJECT).as_posix() not in pinned:
            raise RuntimeError(f'missing frozen source {path.name}')
    for path, digest in pinned.items():
        if sha(PROJECT/path) != digest:
            raise RuntimeError(f'changed frozen source {path}')
    return sha(manifest)


def inputs(seed, law):
    if law not in LAWS:
        raise ValueError(law)
    ids = list(range(J))
    random.Random(seed+1_000_000).shuffle(ids)
    anchor,a,b,c,d = ids[:5]
    rng = random.Random(seed)
    n = WARM + T
    bits = np.empty((n,J), dtype=np.uint8)
    bases = np.empty(n)
    labels = np.empty(n, dtype=np.uint8)
    for i in range(n):
        x = tuple(rng.getrandbits(1) for _ in range(J))
        baseline = .4*(2*rng.getrandbits(1)-1)
        uniform = rng.random()
        eta = baseline + .65*(2*x[anchor]-1)
        if i >= WARM+ONSET-1:
            if law in ('parity18','parity075','two_edges'):
                amplitude = {'parity18':1.8,'parity075':.75,'two_edges':1.2}[law]
                eta += amplitude*(2*x[a]-1)*(2*x[b]-1)
                if law == 'two_edges':
                    eta -= 1.2*(2*x[c]-1)*(2*x[d]-1)
            elif law == 'linear18':
                eta += 1.8*(2*x[a]-1)
        bits[i] = x
        bases[i] = 1/(1+math.exp(-baseline))
        labels[i] = uniform < 1/(1+math.exp(-eta))
    rows = np.empty(n, dtype=[('base','>f8'),('bits','u1',(J,)),('label','u1')])
    rows['base'],rows['bits'],rows['label'] = bases,bits,labels
    hashes = {'input_sha256':hashlib.sha256(rows.tobytes()).hexdigest(),
              'warm_sha256':hashlib.sha256(rows[:WARM].tobytes()).hexdigest(),
              'through_pre_sha256':hashlib.sha256(rows[:WARM+ONSET-1].tobytes()).hexdigest(),
              'features_base_sha256':hashlib.sha256(bits.tobytes()+bases.astype('>f8').tobytes()).hexdigest()}
    return dict(zip(('anchor','A','B','C','D'), ids[:5],strict=True)),bases,bits,labels,hashes


def alarm_counts(p, y):
    result = {}
    n, events = len(y), int(y.sum())
    for threshold in THRESHOLDS:
        issued = p>=threshold
        alarms,hits = int(issued.sum()),int(issued[y==1].sum())
        result[f'{threshold:.2f}'] = dict(visits=n,events=events,nonevents=n-events,alarms=alarms,hits=hits,
            false_alarms=alarms-hits,misses=events-hits,correct_rejections=n-events-alarms+hits)
    return result


def changes(first, second, y):
    deltas = first-second
    result = dict(visits=len(y),changed=int(np.count_nonzero(deltas)),signed_sum=float(deltas.sum()),
                  absolute_sum=float(np.abs(deltas).sum()),maximum_absolute=float(np.abs(deltas).max()),
                  mean_signed=float(deltas.mean()),mean_absolute=float(np.abs(deltas).mean()),actions={})
    for threshold in THRESHOLDS:
        a,b = first>=threshold,second>=threshold
        up, down = a & ~b,b & ~a
        result['actions'][f'{threshold:.2f}'] = dict(up=int(up.sum()),down=int(down.sum()),
            up_event=int(np.sum(up & (y==1))),down_event=int(np.sum(down & (y==1))),
            up_nonevent=int(np.sum(up & (y==0))),down_nonevent=int(np.sum(down & (y==0))))
    return result


def first(iterable):
    return next(iter(iterable), None)


def delay(visit):
    return max(0,visit-ONSET) if visit is not None else None


def acquisition(events, partial, probe, targets, influences):
    windows = events + ([partial] if partial else [])
    admissions = [e for e in events if e['outcome']=='admitted']
    wrong = [e for e in admissions if e['end']<ONSET or tuple(e['pair']) not in targets.values()]
    filled = admissions[3]['end'] if len(admissions)==4 else None
    edges = {}
    post = np.arange(1,T+1)>=ONSET
    for name, pair in targets.items():
        edge = [e for e in windows if tuple(e['pair'])==pair]
        attempted = np.flatnonzero(probe==PAIR_IDS[pair])+1
        attempted_post = np.flatnonzero((probe==PAIR_IDS[pair]) & post)+1
        trained = influences[name]
        admit = first(e['end'] for e in edge if e['outcome']=='admitted')
        starts = [e['start'] for e in edge if e['start']>=ONSET]
        edges[name] = dict(pair=list(pair), attempted=int(attempted[0]) if len(attempted) else None,
            attempted_post=int(attempted_post[0]) if len(attempted_post) else None,
            first_fresh_start=first(starts),fresh_starts=starts,
            first_fresh_full_close=first(e['end'] for e in edge if e['start']>=ONSET and e['age']==64),
            admitted=admit,admitted_pre_onset=admit is not None and admit<ONSET,
            admitted_post=admit if admit is not None and admit>=ONSET else None,
            admission_delay=delay(admit),first_served=admit+1 if admit is not None and admit<T else None,
            first_nonzero_post=trained,nonzero_delay=delay(trained),influence_censored=trained is None,
            attempt_censored=not len(attempted),admission_censored=admit is None,
            capacity_limited_miss=admit is None and filled is not None and filled<T)
    order = {}
    for key in ('attempted','attempted_post','admitted','admitted_post','first_nonzero_post'):
        observed = sorted((e[key],name) for name,e in edges.items() if e[key] is not None)
        # Equal times, like first post-onset influence for two already trained terms, share a rank.
        order[key] = dict(groups=[list(sorted(name for t,name in observed if t==v)) for v in sorted({t for t,_ in observed})],
            count=len(observed),all_reached=bool(edges) and len(observed)==len(edges),
            all_visit=observed[-1][0] if edges and len(observed)==len(edges) else None)
    return dict(edges=edges,order=order,admissions=[dict(pair=e['pair'],visit=e['end']) for e in admissions],
        false_fills=[dict(pair=e['pair'],visit=e['end']) for e in wrong],false_pre=sum(e['end']<ONSET for e in wrong),
        false_post=sum(e['end']>=ONSET for e in wrong),capacity_visit=filled,unused_slots=4-len(admissions),
        distinct_probed=int(np.unique(probe[probe>=0]).size),probe_visits=int((probe>=0).sum()),
        closed_tests=len(events),partial_age=partial['age'] if partial else 0,right_censor_visit=T)


def ordinary(obj):
    if isinstance(obj, np.generic):
        return obj.item()
    if isinstance(obj, np.ndarray):
        return obj.tolist()
    raise TypeError(type(obj).__name__)


def run(seed, law):
    from nomination_head import commission
    if seed in SEEDS:
        frozen()
    ids,q,x,labels,hashes = inputs(seed,law)
    targets = {}
    if law in ('parity18','parity075','two_edges'):
        targets['AB'] = tuple(sorted((ids['A'],ids['B'])))
    if law == 'two_edges':
        targets['CD'] = tuple(sorted((ids['C'],ids['D'])))
    warm = list(zip([0]*WARM,q[:WARM].tolist(),x[:WARM],labels[:WARM].tolist(),strict=True))
    observed = list(zip(q[WARM:].tolist(),x[WARM:],labels[WARM:].tolist(),strict=True))
    y = labels[WARM:]
    p = np.empty((len(POLICIES),T))
    probes = np.full((len(SEARCH),T),-1,dtype=np.int16)
    shadow = np.full(probes.shape,np.nan)
    logits = np.empty_like(shadow)
    log4,log5 = np.full_like(shadow,np.nan),np.full_like(shadow,np.nan)
    rows,paths,timings = {},{},{}
    for k,mode in enumerate(POLICIES):
        item = {}
        fixed_coefficients = {}
        if mode == 'base':
            begin = perf_counter_ns()
            p[k] = q[WARM:]
            timings[mode] = dict(warm_ns=0,forecast_ns=perf_counter_ns()-begin,update_ns=0)
            item['work'] = dict(supplied_probability_reads=T,issued_predictions=T,parameter_count=0,
                                warm={},state_array_bytes=0,peak_state_array_bytes=0,optimizer_bytes=0)
        else:
            begin = perf_counter_ns()
            model = commission(J,[0],warm,mode=mode)
            warm_ns = perf_counter_ns()-begin
            initial = model.accounting()
            item['initial_work'] = initial
            events,nominations = [],[]
            influences = dict.fromkeys(targets)
            seats = {}
            predict_ns = update_ns = 0
            searching = mode in SEARCH
            if not searching:
                roster = [tuple(pair) for pair in initial['selected']['0']]
                seats = {edge:roster.index(pair) for edge,pair in targets.items() if pair in roster}
            for idx,(base,bits,label) in enumerate(observed):
                t = idx+1
                begin = perf_counter_ns()
                prob,ticket = model.forecast(0,base,bits)
                predict_ns += perf_counter_ns()-begin
                p[k,idx] = prob
                if searching:
                    logits[k,idx] = ticket.eta
                    if ticket.candidate_pair is not None:
                        probes[k,idx] = PAIR_IDS[tuple(ticket.candidate_pair)]
                        shadow[k,idx] = ticket.shadow_probability
                    if t>=ONSET:
                        for edge,seat in seats.items():
                            if influences[edge] is None and model.states[0].pair_weights[seat] != 0:
                                influences[edge] = t
                if not searching and t == ONSET:
                    for edge,pair in targets.items():
                        state = model.states[0]
                        coef = (state.factors[pair[0]]*state.factors[pair[1]] if mode=='factor'
                                else state.pair_weights[seats[edge]] if edge in seats else 0.)
                        fixed_coefficients[edge] = float(coef)
                begin = perf_counter_ns()
                model.update(0,base,bits,label,ticket)
                update_ns += perf_counter_ns()-begin
                if searching:
                    event = model.last_test
                    if event is not None and event['step']==t:
                        pair = tuple(event['pair'])
                        events.append(dict(start=event['start_route_visit'],end=event['route_visit'],age=event['age'],
                            pair=list(pair),outcome=event['status'],log_e4=event['log_e4'],log_e5=event['log_e5']))
                        if event['status']=='admitted':
                            for edge,target in targets.items():
                                if pair==target:
                                    seats[edge] = model.states[0].ids.tolist().index(list(target))
                    nomination = getattr(model,'last_nomination',None)
                    if nomination is not None and nomination['step']==t:
                        nominations.append(nomination.copy())
            timings[mode] = dict(warm_ns=warm_ns,forecast_ns=predict_ns,update_ns=update_ns)
            work = model.accounting()
            item['work'] = work
            assert work['forecast_calls']==work['update_calls']==T
            if searching:
                partial,log4[k],log5[k] = legacy.score_search_tests(mode,events,probes[k],shadow[k],p[k],logits[k],y,x[WARM:],model.window(0))
                assert work['closed_tests']==len(events)
                assert work['admissions']==sum(e['outcome']=='admitted' for e in events)
                assert work['shadow_component_forecasts']==5*int(np.sum(probes[k]>=0))
                assert probes[k,0]==0
                if mode in ('lex64','early'):
                    # The incumbent exposes candidate slots through its ticket. Reconstruct
                    # nomination times immediately before their first eligible visit.
                    nominations = [dict(step=e['start']-1,route=0,route_visit=e['start']-1,pair=e['pair'])
                                   for e in events+([partial] if partial else []) if e['start']>1]
                    final_window = model.window(0)
                    if final_window['kind']=='probe' and final_window['age']==0:
                        nominations.append(dict(step=T,route=0,route_visit=T,pair=final_window['candidate_pair']))
                else:
                    assert work['nominations']==1+len(nominations)
                    for n in nominations:
                        if n['step']<T:
                            assert probes[k,n['step']]==PAIR_IDS[tuple(n['pair'])]
                paths[mode] = dict(opening={'step':0,'pair':[0,1],'eligible_count':66},
                    nominations=nominations,tests=events,partial=partial,final_window=model.window(0),
                    acquisition=acquisition(events,partial,probes[k],targets,influences))
        if mode not in SEARCH:
            item['target_coefficients_at_onset'] = {edge:fixed_coefficients.get(edge,0.) for edge in targets}
        assert np.all((p[k]>0) & (p[k]<1))
        losses = legacy.loss(p[k],y)
        item['loss'] = {period:float(losses[span].sum()) for period,span in PERIODS.items()}
        item['forecast_sha256'] = legacy.forecast_digest(p[k])
        item['alarms'] = {period:alarm_counts(p[k,span],y[span]) for period,span in PERIODS.items()}
        rows[mode] = item
    contrasts = {}
    for a,b in CONTRASTS:
        ia,ib = POLICIES.index(a),POLICIES.index(b)
        contrasts[f'{a}_minus_{b}'] = dict(loss={period:rows[a]['loss'][period]-rows[b]['loss'][period] for period in PERIODS},
            changes={period:changes(p[ia,span],p[ib,span],y[span]) for period,span in PERIODS.items()})
    masks = np.packbits(x,axis=1,bitorder='little').view('<u2').ravel()
    row = dict(seed=seed,law=law,coordinates=ids,**hashes,policies=rows,search=paths,contrasts=contrasts,timing=timings)
    return row,(q,masks,labels,p,probes,shadow,logits,log4,log5)


def interval(values):
    avg = statistics.mean(values)
    margin = 1.96*statistics.stdev(values)/math.sqrt(len(values))
    return dict(mean=avg,approx_95=[avg-margin,avg+margin])


def paired(values, n_visits):
    return dict(**interval(values),mean_per_visit=statistics.mean(values)/n_visits,seed_ordered=values,
            wins_ties_losses=[sum(v < -1e-8 for v in values),sum(abs(v)<=1e-8 for v in values),sum(v>1e-8 for v in values)])


def totals(records):
    return {key:sum(r[key] for r in records) for key in records[0]}


def mean_numbers(records):
    return {key:statistics.mean(r[key] for r in records) for key,value in records[0].items()
            if type(value) in (int,float) and all(key in r for r in records)}


def censored(values):
    obs = [x for x in values if x is not None]
    return dict(observed=len(obs),censored=len(values)-len(obs),median_observed=statistics.median(obs) if obs else None,
                minimum=min(obs,default=None),maximum=max(obs,default=None))


def lifetime(work, mode):
    warm = work['warm']
    total = dict(warm_fit_visits=warm.get('fit_visits',0),warm_selection_visits=warm.get('selection_visits',0),
        scored_visits=T,feature_reads=sum(warm.get(k,0) for k in ('fit_main_bit_reads','selection_main_bit_reads','buffered_warm_feature_bytes'))
             +work.get('forecast_bit_reads',0)+work.get('validation_bit_reads',0),
        main_slope_updates=sum(warm.get(k,0) for k in ('fit_main_slope_updates','selection_main_slope_updates'))+work.get('main_slope_updates',0),
        intercept_updates=sum(warm.get(k,0) for k in ('fit_bias_updates','selection_bias_updates'))+work.get('intercept_updates',0),
        main_optimizer_updates=sum(warm.get(k,0) for k in ('fit_accumulator_updates','selection_accumulator_updates'))+work.get('accumulator_updates',0),
        explicit_pair_products=sum(warm.get(k,0) for k in ('fit_pair_products','selection_pair_products'))
            +sum(work.get(k,0) for k in ('served_pair_products','shadow_pair_products','exact_sign_products')),
        explicit_served_pair_coefficient_updates=warm.get('fit_pair_coefficient_updates',0)+work.get('served_pair_coefficient_updates',0),
        issued_or_warm_parent_predictions=sum(warm.get(k,0) for k in ('fit_predictions','selection_parent_predictions'))+work['issued_predictions'],
        optimizer_bytes=0 if mode=='base' else 8*work.get('optimizer_scalar_count',1),
        warm_selection_evidence_additions=warm.get('selection_pair_offset_evidence_additions',0))
    for key in ('factor_projection_terms','factor_norm_terms','factor_gradient_coordinates','factor_parameter_updates','factor_accumulator_updates'):
        total[key]=warm.get('fit_'+key,0)+work.get(key,0)
    return total


def summary(rows):
    arms,search,comparisons = {},{},{}
    for mode in POLICIES:
        rr = [r['policies'][mode] for r in rows]
        work = [r['work'] for r in rr]
        alarms = {period:{f'{t:.2f}':totals([r['alarms'][period][f'{t:.2f}'] for r in rr]) for t in THRESHOLDS} for period in PERIODS}
        arms[mode] = dict(loss={period:interval([r['loss'][period] for r in rr]) for period in PERIODS},
            alarms=alarms,mean_work=mean_numbers(work),mean_warm_work=mean_numbers([w['warm'] for w in work]),
            mean_lifetime_work=mean_numbers([r['lifetime'] for r in rr]),
            mean_elapsed_ns=mean_numbers([r['timing'][mode] for r in rows]))
        if mode in SEARCH:
            acqs = [r['search'][mode]['acquisition'] for r in rows]
            edges = {name:{metric:censored([a['edges'][name][metric] for a in acqs])
                for metric in ('attempted','attempted_post','first_fresh_start','first_fresh_full_close','admitted','admitted_post','admission_delay','first_nonzero_post','nonzero_delay')}
                for name in acqs[0]['edges']}
            order = {}
            for metric in acqs[0]['order']:
                groups = Counter(' > '.join('='.join(g) for g in a['order'][metric]['groups']) or 'none' for a in acqs)
                order[metric] = dict(groups=dict(groups),all_visit=censored([a['order'][metric]['all_visit'] for a in acqs]))
            histogram = Counter()
            for w in work:
                histogram.update(w.get('eligible_pool_histogram',{}).get('0',{}))
            search[mode] = dict(edges=edges,order=order,total_admissions=sum(len(a['admissions']) for a in acqs),
                total_false_fills=sum(len(a['false_fills']) for a in acqs),total_false_pre=sum(a['false_pre'] for a in acqs),
                total_false_post=sum(a['false_post'] for a in acqs),capacity=censored([a['capacity_visit'] for a in acqs]),
                filled_before_onset=sum(a['capacity_visit'] is not None and a['capacity_visit']<ONSET for a in acqs),
                total_unused_slots=sum(a['unused_slots'] for a in acqs),partial_windows=sum(a['partial_age']>0 for a in acqs),
                total_partial_labels=sum(a['partial_age'] for a in acqs),eligible_nomination_histogram=dict(histogram))
    for first_arm,second_arm in CONTRASTS:
        name=f'{first_arm}_minus_{second_arm}'
        rr=[r['contrasts'][name] for r in rows]
        comparison={}
        for period,span in PERIODS.items():
            n=len(range(T)[span])
            ch=[r['changes'][period] for r in rr]
            comparison[period]=dict(loss=paired([r['loss'][period] for r in rr],n),
                probability=dict(visits=n*len(rr),changed=sum(c['changed'] for c in ch),mean_signed=statistics.mean(c['mean_signed'] for c in ch),
                    mean_absolute=statistics.mean(c['mean_absolute'] for c in ch),maximum_absolute=max(c['maximum_absolute'] for c in ch)),
                alarm_crossings={f'{t:.2f}':totals([c['actions'][f'{t:.2f}'] for c in ch]) for t in THRESHOLDS})
        comparisons[name]=comparison
    return dict(policies=arms,search=search,contrasts=comparisons)


def job(args):
    row,trace = run(*args)
    if args[0]==SEEDS[0]:
        repeat,arrays = run(*args)
        assert {k:v for k,v in row.items() if k!='timing'}=={k:v for k,v in repeat.items() if k!='timing'}
        assert all(np.array_equal(a,b,equal_nan=True) for a,b in zip(trace,arrays,strict=True))
    return row,trace


def main():
    lock = frozen()
    workers = int(sys.argv[1]) if len(sys.argv)==2 else 6
    out = HERE/'results'
    out.mkdir(exist_ok=True)
    result = dict(freeze_sha256=lock,python=platform.python_version(),numpy=np.__version__,workers=workers,
        policies=POLICIES,search_policies=SEARCH,fields=FIELDS,seeds=SEEDS,laws=LAWS,width=J,warm=WARM,visits=T,onset=ONSET,
        issued_thresholds=THRESHOLDS,repeat_seed=SEEDS[0],conditions={},ledgers={})
    common = {}
    with tempfile.TemporaryDirectory(dir=out) as directory, ProcessPoolExecutor(max_workers=workers) as pool:
        tmp=Path(directory)
        for law in LAWS:
            rows,arrays = [],{}
            for row,trace in pool.map(job,[(s,law) for s in SEEDS]):
                seed=row['seed']
                pairing = row['coordinates'],row['features_base_sha256'],row['through_pre_sha256'],row['warm_sha256']
                assert common.setdefault(seed,pairing)==pairing
                for mode,item in row['policies'].items():
                    item['lifetime']=lifetime(item['work'],mode)
                rows.append(row)
                for field,array in zip(FIELDS,trace,strict=True):
                    arrays[f'seed_{seed}_{field}']=array
            assert [r['seed'] for r in rows]==list(SEEDS)
            result['conditions'][law]=dict(seeds=rows,summary=summary(rows))
            name=f'{law}.npz'
            np.savez_compressed(tmp/name,**arrays)
            result['ledgers'][name]=sha(tmp/name)
            with np.load(tmp/name,allow_pickle=False) as ledger:
                assert len(ledger.files)==len(arrays)
                for key,original in arrays.items():
                    assert np.array_equal(ledger[key],original,equal_nan=True)
            print(f'{law}: {len(rows)} seed ledgers verified',flush=True)
        assert frozen()==lock
        (tmp/'controlled.json').write_text(json.dumps(result,default=ordinary,allow_nan=False,separators=(',',':'))+'\n')
        for name in (*result['ledgers'],'controlled.json'):
            os.replace(tmp/name,out/name)


if __name__=='__main__':
    main()
