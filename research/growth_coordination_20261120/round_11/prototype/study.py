"""Paired controlled study of forecast-preserving factor birth on a changing law."""

from collections import Counter
from concurrent.futures import ProcessPoolExecutor
import hashlib
import importlib.util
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
PREVIOUS = HERE.parents[1]/'round_10/prototype/study.py'
spec = importlib.util.spec_from_file_location('round10_reporting',PREVIOUS)
r10 = importlib.util.module_from_spec(spec)
spec.loader.exec_module(r10)
J,WARM,T,ONSET = 12,384,12_288,2049
LAWS = ('strong_disjoint','weak_disjoint','linear_c','reverse_ab','stationary')
SEEDS = tuple(range(91100,91124))
GATED = ('selected','blind','explicit')
POLICIES = GATED + ('rank1','rank2','cut','exact','linear','full_scaled','base')
SEARCH = GATED + ('exact',)
PERIODS = r10.PERIODS
CONTRASTS = (('selected','rank2'),) + tuple(('selected',m) for m in POLICIES if m not in ('selected','rank2')) + tuple((m,r) for m in ('blind','explicit') for r in ('rank1','rank2')) + (('rank2','rank1'),('cut','rank2'))
FOLLOWUP = (('selected','blind'),('selected','explicit'),('blind','explicit'),('selected','rank1'),('selected','rank2'),('blind','rank1'),('explicit','rank1'))
HORIZONS = (1,2,8,64,256,1024,'remaining')
FIELDS = ('bases','feature_masks','labels','probabilities','probe_ids','shadow_probabilities','parent_logits','log_e4','log_e5','effective_pairs')
SNAPSHOTS = (1,ONSET-1,ONSET,ONSET+63,ONSET+255,ONSET+1023,T)


def frozen():
    path=HERE/'freeze.json'
    sources=json.loads(path.read_text())['sha256']
    for required in (HERE/'study.py',HERE/'API.md',HERE/'PROTOCOL.md',HERE/'birth_head.py',PREVIOUS,r10.INHERITED_CHECK):
        if required.relative_to(PROJECT).as_posix() not in sources:
            raise RuntimeError(f'missing frozen source {required}')
    for source,digest in sources.items():
        if r10.sha(PROJECT/source)!=digest:
            raise RuntimeError(f'changed frozen source {source}')
    return r10.sha(path)


def inputs(seed,law):
    if law not in LAWS:
        raise ValueError(law)
    coords=list(range(J))
    random.Random(seed+1_000_000).shuffle(coords)
    anchor,a,b,c,d=coords[:5]
    rng=random.Random(seed)
    n=WARM+T
    bits,bases,labels=np.empty((n,J),dtype=np.uint8),np.empty(n),np.empty(n,dtype=np.uint8)
    for k in range(n):
        x=tuple(rng.getrandbits(1) for _ in range(J))
        baseline=.4*(2*rng.getrandbits(1)-1)
        u=rng.random()
        ab=(2*x[a]-1)*(2*x[b]-1)
        cd=(2*x[c]-1)*(2*x[d]-1)
        eta=baseline+.65*(2*x[anchor]-1)+1.2*ab
        if k>=WARM+ONSET-1:
            if law in ('strong_disjoint','weak_disjoint'):
                eta-=(1.2 if law=='strong_disjoint' else .6)*cd
            elif law=='linear_c':
                eta+=1.2*(2*x[c]-1)
            elif law=='reverse_ab':
                eta-=2.4*ab
        bits[k],bases[k],labels[k]=x,1/(1+math.exp(-baseline)),u<1/(1+math.exp(-eta))
    raw=np.empty(n,dtype=[('base','>f8'),('bits','u1',(J,)),('label','u1')])
    raw['base'],raw['bits'],raw['label']=bases,bits,labels
    sha=lambda a:hashlib.sha256(a).hexdigest()
    hashes=dict(input_sha256=sha(raw.tobytes()),warm_sha256=sha(raw[:WARM].tobytes()),
        through_pre_sha256=sha(raw[:WARM+ONSET-1].tobytes()),features_base_sha256=sha(bits.tobytes()+bases.astype('>f8').tobytes()))
    return dict(zip(('anchor','A','B','C','D'),coords[:5],strict=True)),bases,bits,labels,hashes


def aligned(pair,coordinate,ids):
    ab={ids['A'],ids['B']}
    cd={ids['C'],ids['D']}
    choice=set(pair) if pair is not None else set()
    return dict(pair_is_ab=choice==ab,pair_is_cd=choice==cd,pair_overlap_ab=len(choice&ab),pair_overlap_cd=len(choice&cd),
        pair_contains_c=ids['C'] in choice,pair_contains_warm_anchor=ids['anchor'] in choice,
        coordinate_on_ab=coordinate in ab if coordinate is not None else None,
        coordinate_on_cd=coordinate in cd if coordinate is not None else None,
        coordinate_on_c=coordinate==ids['C'] if coordinate is not None else None,
        coordinate_is_warm_anchor=coordinate==ids['anchor'] if coordinate is not None else None,
        coordinate_on_confirmed=coordinate in choice if coordinate is not None and pair is not None else None)


def classify(e,law,ids):
    if e is None:
        return None
    align=aligned(e['pair'],e['coordinate'],ids)
    post=e['route_visit']>=ONSET
    added=law in ('strong_disjoint','weak_disjoint') and post and align['pair_is_cd']
    changed=added or (law=='reverse_ab' and post and align['pair_is_ab'])
    return dict(**e,**align,pre_onset=not post,new_edge_confirmed=added,changed_pair_confirmed=changed,
        currently_true_pair_confirmed=added or align['pair_is_ab'],false_new_pair_birth=not added)


def quantify_followup(birth,p,coef,loss,y,q):
    t=birth['route_visit'] if birth else T
    report=dict(observed=birth is not None,birth_visit=t if birth else None,remaining=T-t,
                no_birth_censor_visit=T if not birth else None,subsequent={},first_difference={},windows={})
    # Global rank1 gives the observed untreated trajectory for this controlled comparison.
    for a,b in FOLLOWUP:
        aa,bb=POLICIES.index(a),POLICIES.index(b)
        ix=np.flatnonzero(p[aa,t:]!=p[bb,t:])
        report['first_difference'][f'{a}_minus_{b}']=int(t+ix[0]+1) if len(ix) else None
    for age in (1,2):
        i=t+age-1
        step=None
        if i<T:
            step=dict(visit=i+1,label=int(y[i]),base=float(q[i]),
                probabilities={m:float(p[k,i]) for k,m in enumerate(POLICIES)},
                effective_pairs={m:coef[k,:,i].tolist() for k,m in enumerate(POLICIES)},
                differences={f'{a}_minus_{b}':dict(probability=float(p[POLICIES.index(a),i]-p[POLICIES.index(b),i]),
                    loss=float(loss[POLICIES.index(a),i]-loss[POLICIES.index(b),i])) for a,b in FOLLOWUP})
        report['subsequent'][str(age)]=step
    for horizon in HORIZONS:
        n=T-t if horizon=='remaining' else min(horizon,T-t)
        span=slice(t,t+n)
        L=loss[:,span].sum(axis=1)
        report['windows'][str(horizon)]=dict(n=n,complete=birth is not None and (horizon=='remaining' or n==horizon),
            loss={m:float(L[k]) for k,m in enumerate(POLICIES)},
            contrasts={f'{a}_minus_{b}':float(L[POLICIES.index(a)]-L[POLICIES.index(b)]) for a,b in FOLLOWUP})
    return report


def run(seed,law):
    from birth_head import commission
    if seed in SEEDS:
        frozen()
    ids,q,x,labels,hashes=inputs(seed,law)
    edges=tuple(tuple(sorted((ids[a],ids[b]))) for a,b in (('A','B'),('C','D')))
    warm=list(zip([0]*WARM,q[:WARM].tolist(),x[:WARM],labels[:WARM].tolist(),strict=True))
    y=labels[WARM:]
    observed=list(zip(q[WARM:].tolist(),x[WARM:],y.tolist(),strict=True))
    p=np.empty((len(POLICIES),T))
    coef=np.zeros((len(POLICIES),2,T))
    probe=np.full((len(SEARCH),T),-1,dtype=np.int16)
    shadow=np.full(probe.shape,np.nan)
    logits=np.empty_like(shadow)
    log4,log5=np.full_like(shadow,np.nan),np.full_like(shadow,np.nan)
    arms,paths,times={},{},{}
    for k,mode in enumerate(POLICIES):
        item={}
        if mode=='base':
            start=perf_counter_ns()
            p[k]=q[WARM:]
            times[mode]=dict(warm_ns=0,forecast_ns=perf_counter_ns()-start,update_ns=0)
            item['work']=dict(supplied_probability_reads=T,issued_predictions=T,parameter_count=0,optimizer_scalar_count=0,
                              state_array_bytes=0,peak_state_array_bytes=0,warm={})
        else:
            start=perf_counter_ns()
            model=commission(J,[0],warm,mode=mode)
            warm_ns=perf_counter_ns()-start
            item['initial_work']=model.accounting()
            searching=mode in SEARCH
            if searching:
                h=SEARCH.index(mode)
                opening=model.last_nomination.copy()
                assert tuple(opening['pair'])==(0,1) and opening['step']==0
            tests,nominations=[],[]
            f_ns=u_ns=0
            for i,(base,bits,label) in enumerate(observed):
                start=perf_counter_ns()
                probability,ticket=model.forecast(0,base,bits)
                f_ns+=perf_counter_ns()-start
                p[k,i]=probability
                coef[k,0,i]=model.effective_pair(0,*edges[0])
                coef[k,1,i]=model.effective_pair(0,*edges[1])
                if searching:
                    logits[h,i]=ticket.eta
                    if ticket.candidate_pair is not None:
                        probe[h,i]=r10.PAIR_IDS[tuple(ticket.candidate_pair)]
                        shadow[h,i]=ticket.shadow_probability
                start=perf_counter_ns()
                model.update(0,base,bits,label,ticket)
                u_ns+=perf_counter_ns()-start
                if searching:
                    e=model.last_test
                    if e is not None and e['step']==i+1:
                        tests.append(dict(start=e['start_route_visit'],end=e['route_visit'],age=e['age'],pair=list(e['pair']),
                            outcome=e['status'],log_e4=e['log_e4'],log_e5=e['log_e5']))
                    event=model.last_nomination
                    if event is not None and event['step']==i+1:
                        nominations.append(event.copy())
            times[mode]=dict(warm_ns=warm_ns,forecast_ns=f_ns,update_ns=u_ns)
            item['work']=work=model.accounting()
            assert work['forecast_calls']==work['update_calls']==T
            if mode=='cut':
                coordinate=model.birth_coordinate(0)
                assert coordinate is not None
                item['cut_installation']=dict(route_visit=0,coordinate=coordinate,**aligned(None,coordinate,ids))
            if searching:
                window=model.window(0)
                partial,log4[h],log5[h]=r10.legacy.score_search_tests(mode,tests,probe[h],shadow[h],p[k],logits[h],y,x[WARM:],window)
                assert len(tests)==work['closed_tests'] and len(nominations)+1==work['nominations']
                assert sum(e['outcome']=='admitted' for e in tests)==work['admissions']
                assert int((probe[h]>=0).sum())*5==work['shadow_component_forecasts']
                assert all(n['step']==T or r10.PAIR_IDS[tuple(n['pair'])]==probe[h,n['step']] for n in nominations)
                admission_tests=[e for e in tests if e['outcome']=='admitted']
                paths[mode]=dict(opening=opening,nominations=nominations,tests=tests,partial=partial,final_window=window,
                    observation_end=T,attempts=len(tests)+int(partial is not None),
                    admissions=[dict(visit=e['end'],pair=e['pair'],**aligned(e['pair'],None,ids)) for e in admission_tests])
                windows=tests+([partial] if partial else [])
                paths[mode]['edge_attempts']={}
                for name,edge in zip(('AB','CD'),edges,strict=True):
                    matching=[e for e in windows if tuple(e['pair'])==edge]
                    post_indices=np.flatnonzero(probe[h,ONSET-1:]==r10.PAIR_IDS[edge])
                    paths[mode]['edge_attempts'][name]=dict(pair=list(edge),starts=[e['start'] for e in matching],
                        first_post_attempt=ONSET+int(post_indices[0]) if len(post_indices) else None,
                        first_fresh_post_start=next((e['start'] for e in matching if e['start']>=ONSET),None),
                        first_fresh_full_close=next((e['end'] for e in matching if e['start']>=ONSET and e['age']==64),None),
                        admitted=next((e['end'] for e in matching if e['outcome']=='admitted'),None))
                if mode in GATED:
                    birth=classify(model.last_birth,law,ids)
                    paths[mode]['birth']=birth
                    paths[mode]['censored_at']=None if birth else T
                    if birth:
                        assert len(admission_tests)==1 and birth['route_visit']==admission_tests[0]['end']
                        assert tuple(birth['pair'])==tuple(admission_tests[0]['pair'])
                    else:
                        assert not admission_tests
        assert np.all(np.isfinite(coef[k])) and np.all((p[k]>0)&(p[k]<1))
        losses=r10.legacy.loss(p[k],y)
        item['loss']={period:float(losses[span].sum()) for period,span in PERIODS.items()}
        item['loss_per_visit']={period:item['loss'][period]/len(y[span]) for period,span in PERIODS.items()}
        item['forecast_sha256']=r10.legacy.forecast_digest(p[k])
        item['coefficient_sha256']={name:r10.legacy.forecast_digest(coef[k,j]) for j,name in enumerate(('AB','CD'))}
        item['coefficients_at_visit']={str(t):coef[k,:,t-1].tolist() for t in SNAPSHOTS}
        item['alarms']={period:r10.alarm_counts(p[k,span],y[span]) for period,span in PERIODS.items()}
        arms[mode]=item
    birth=paths['selected']['birth']
    t=birth['route_visit'] if birth else T
    end=min(T,t+1)
    for mode in GATED:
        b=paths[mode]['birth']
        assert (b is None)==(birth is None)
        assert not b or (b['step'],b['pair'])==(birth['step'],birth['pair'])
        assert paths[mode]['nominations']==paths['selected']['nominations'] and paths[mode]['tests']==paths['selected']['tests']
        assert np.array_equal(p[POLICIES.index(mode),:end],p[POLICIES.index('rank1'),:end])
        assert np.array_equal(coef[POLICIES.index(mode),:,:end],coef[POLICIES.index('rank1'),:,:end])
    loss=r10.legacy.loss(p,y)
    contrasts={}
    for a,b in CONTRASTS:
        pa,pb=p[POLICIES.index(a)],p[POLICIES.index(b)]
        difference={per:arms[a]['loss'][per]-arms[b]['loss'][per] for per in PERIODS}
        contrasts[f'{a}_minus_{b}']=dict(loss=difference,loss_per_visit={per:difference[per]/len(y[span]) for per,span in PERIODS.items()},
            changes={per:r10.changes(pa[span],pb[span],y[span]) for per,span in PERIODS.items()})
    follow=quantify_followup(birth,p,coef,loss,y,q[WARM:])
    masks=np.packbits(x,axis=1,bitorder='little').view('<u2').ravel()
    row=dict(seed=seed,law=law,coordinates=ids,**hashes,policies=arms,search=paths,matched_rank1_prefix_visits=end,
             followup=follow,contrasts=contrasts,timing=times)
    return row,(q,masks,labels,p,probe,shadow,logits,log4,log5,coef)


def mean_interval(values):
    if len(values)>=2:
        return r10.interval(values)
    return dict(mean=values[0] if values else None,approx_95=None)


def aggregate_followup(rows):
    result={}
    for horizon in HORIZONS:
        key=str(horizon)
        records=[r['followup']['windows'][key] for r in rows]
        born=sum(r['followup']['observed'] for r in rows)
        complete=sum(w['complete'] for w in records)
        item=dict(seeds=len(rows),born=born,unborn=len(rows)-born,with_exposure=sum(w['n']>0 for w in records),
            complete=complete,exposure_visits=sum(w['n'] for w in records),contrasts={})
        for a,b in FOLLOWUP:
            policy=f'{a}_minus_{b}'
            values=[w['contrasts'][policy] for w in records]
            item['contrasts'][policy]=dict(unconditional_total_nats=r10.interval(values),
                conditional_exposed_nats=mean_interval([v for v,w in zip(values,records,strict=True) if w['n']]),
                conditional_complete_nats=mean_interval([v for v,w in zip(values,records,strict=True) if w['complete']]),
                pooled_nats_per_exposed_visit=sum(values)/item['exposure_visits'] if item['exposure_visits'] else None)
        result[key]=item
    return result


def summary(rows):
    arms,comparisons,search={},{},{}
    for mode in POLICIES:
        rr=[r['policies'][mode] for r in rows]
        ws=[arm['work'] for arm in rr]
        arms[mode]=dict(loss={per:r10.interval([arm['loss'][per] for arm in rr]) for per in PERIODS},
            loss_per_visit={per:r10.interval([arm['loss_per_visit'][per] for arm in rr]) for per in PERIODS},
            mean_work=r10.mean_numbers(ws),mean_warm_work=r10.mean_numbers([w['warm'] for w in ws]),
            mean_lifetime_work=r10.mean_numbers([arm['lifetime'] for arm in rr]),mean_elapsed_ns=r10.mean_numbers([r['timing'][mode] for r in rows]),
            alarms={per:{f'{t:.2f}':r10.totals([arm['alarms'][per][f'{t:.2f}'] for arm in rr]) for t in r10.THRESHOLDS} for per in PERIODS},
            mean_coefficients_at_visit={str(t):[statistics.mean(arm['coefficients_at_visit'][str(t)][edge] for arm in rr) for edge in (0,1)] for t in SNAPSHOTS})
        if mode in SEARCH:
            paths=[r['search'][mode] for r in rows]
            histogram=Counter()
            for w in ws:
                histogram.update(w.get('eligible_pool_histogram',{}).get('0',{}))
            search[mode]=dict(closed_tests=sum(len(h['tests']) for h in paths),total_admissions=sum(len(h['admissions']) for h in paths),
                partial_windows=sum(h['partial'] is not None for h in paths),eligible_nomination_histogram=dict(histogram),
                edge_attempts={name:{k:r10.censored([h['edge_attempts'][name][k] for h in paths])
                    for k in ('first_post_attempt','first_fresh_post_start','first_fresh_full_close','admitted')} for name in ('AB','CD')})
            if mode in GATED:
                births=[h['birth'] for h in paths if h['birth'] is not None]
                post=sum(not b['pre_onset'] for b in births)
                birth_fields=('new_edge_confirmed','changed_pair_confirmed','currently_true_pair_confirmed','false_new_pair_birth',
                    'pair_is_ab','pair_is_cd','pair_contains_c','pair_contains_warm_anchor','coordinate_on_ab','coordinate_on_cd',
                    'coordinate_on_c','coordinate_is_warm_anchor','coordinate_on_confirmed')
                search[mode]['gates']=dict(seeds=len(rows),births=len(births),censored=len(rows)-len(births),pre_onset=len(births)-post,
                    post_onset=post,without_subsequent_issue=sum(b['route_visit']==T for b in births),
                    dates=r10.censored([h['birth']['route_visit'] if h['birth'] else None for h in paths]),
                    birth_counts={key:sum(b[key] is True for b in births) for key in birth_fields},
                    pair_overlap_ab_histogram=dict(Counter(b['pair_overlap_ab'] for b in births)),
                    pair_overlap_cd_histogram=dict(Counter(b['pair_overlap_cd'] for b in births)))
    for a,b in CONTRASTS:
        key=f'{a}_minus_{b}'
        rr=[r['contrasts'][key] for r in rows]
        comparisons[key]={}
        for per,span in PERIODS.items():
            ch=[r['changes'][per] for r in rr]
            comparisons[key][per]=dict(loss=r10.paired([r['loss'][per] for r in rr],len(range(T)[span])),
                loss_per_visit=r10.interval([r['loss_per_visit'][per] for r in rr]),
                probability=dict(visits=sum(c['visits'] for c in ch),changed=sum(c['changed'] for c in ch),
                    maximum_absolute=max(c['maximum_absolute'] for c in ch),mean_signed=statistics.mean(c['mean_signed'] for c in ch),
                    mean_absolute=statistics.mean(c['mean_absolute'] for c in ch)),
                alarm_crossings={f'{t:.2f}':r10.totals([c['actions'][f'{t:.2f}'] for c in ch]) for t in r10.THRESHOLDS})
    return dict(policies=arms,search=search,contrasts=comparisons,followup=aggregate_followup(rows))


def job(args):
    row,trace=run(*args)
    if args[0]==SEEDS[0]:
        repeat,other=run(*args)
        assert {k:v for k,v in row.items() if k!='timing'}=={k:v for k,v in repeat.items() if k!='timing'}
        assert all(np.array_equal(a,b,equal_nan=True) for a,b in zip(trace,other,strict=True))
    return row,trace


def main():
    digest=frozen()
    workers=int(sys.argv[1]) if len(sys.argv)==2 else 6
    out=HERE/'results'
    out.mkdir(exist_ok=True)
    result=dict(freeze_sha256=digest,python=platform.python_version(),numpy=np.__version__,workers=workers,policies=POLICIES,
        search_policies=SEARCH,gated=GATED,fields=FIELDS,edge_order=['AB','CD'],seeds=SEEDS,laws=LAWS,width=J,warm=WARM,
        visits=T,onset=ONSET,issued_thresholds=r10.THRESHOLDS,repeat_seed=SEEDS[0],coefficient_snapshots=SNAPSHOTS,
        primary='strong_disjoint/selected_minus_rank2',conditions={},ledgers={})
    prefixes={}
    with tempfile.TemporaryDirectory(dir=out) as directory,ProcessPoolExecutor(max_workers=workers) as pool:
        tmp=Path(directory)
        for law in LAWS:
            arrays,rows={},[]
            for row,trace in pool.map(job,[(s,law) for s in SEEDS]):
                seed=row['seed']
                pre=hashlib.sha256(trace[3][:,:ONSET-1].astype('>f8').tobytes()).hexdigest()
                signing=row['coordinates'],row['features_base_sha256'],row['through_pre_sha256'],row['warm_sha256'],pre
                assert prefixes.setdefault(seed,signing)==signing
                for mode,arm in row['policies'].items():
                    arm['lifetime']=r10.lifetime(arm['work'],mode)
                rows.append(row)
                for field,array in zip(FIELDS,trace,strict=True):
                    arrays[f'seed_{seed}_{field}']=array
            assert [r['seed'] for r in rows]==list(SEEDS)
            result['conditions'][law]=dict(seeds=rows,summary=summary(rows))
            name=f'{law}.npz'
            np.savez_compressed(tmp/name,**arrays)
            result['ledgers'][name]=r10.sha(tmp/name)
            with np.load(tmp/name,allow_pickle=False) as ledger:
                assert set(ledger.files)==set(arrays)
                assert all(np.array_equal(ledger[key],a,equal_nan=True) for key,a in arrays.items())
            print(f'{law}: {len(rows)} paired seed ledgers verified',flush=True)
        assert frozen()==digest
        (tmp/'controlled.json').write_text(json.dumps(result,default=r10.ordinary,separators=(',',':'),allow_nan=False)+'\n')
        for name in (*result['ledgers'],'controlled.json'):
            os.replace(tmp/name,out/name)


if __name__=='__main__':
    main()
