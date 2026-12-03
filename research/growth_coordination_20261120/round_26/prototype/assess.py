"""Assess the 96 original streams only after authenticating their global ex-ante seal."""
import argparse
from collections import Counter, defaultdict
from concurrent.futures import ProcessPoolExecutor
from contextlib import ExitStack, contextmanager
import csv
import gzip
import io
import json
import math
from pathlib import Path
import tempfile
import time
import numpy as np
from study import (ALL,ARMS,COHORT,ENDPOINTS,FLOATS,HASHES,HERE,INTS,N,NATIVE,ORIG,OUT,SEEDS,STOP,
                   VECTORS,WARM,WINDOWS,WORK,commit,cpu_times,issue_values,original_forecasts,rss,sha,verify_issuance)
from transform import EPSILON

SHEETS=('seed_scores','seed_contrasts','issue_bounds','seed_exposure','seed_native_service')
METRICS=('a_loss','zero_loss','one_loss','expected_a_loss','expected_zero_loss','expected_one_loss','joint_loss',
         'expected_joint_loss','mean_loss','brier','expected_brier','binned_absolute_error','true_binned_absolute_error','absolute_probability_error')
PAIRS=tuple((a,b) for a in ARMS for b in NATIVE)+(
    ('casewise','uniform'),('common_hour','uniform'),('common_subset','uniform'),('casewise','common_hour'),
    ('casewise','common_subset'),('common_subset','common_hour'))
FRAMES=('held','all','released_a')
CATEGORIES=('all_native','changed_native','unchanged_native','retained_full','retained_partial','retained_none')
RESIDUAL=('global','staged','direct','fixed_stump','fixed_pair','domain_staged','domain_direct','domain_pair','band')


@contextmanager
def compressed(path):
    with path.open('wb') as raw, gzip.GzipFile(fileobj=raw,filename='',mode='wb',mtime=0,compresslevel=4) as gz, io.TextIOWrapper(gz,newline='') as file:
        yield file


def divide(x,n):
    return float(x/n) if n else None


def replay(out,law,delay,seed):
    (q,g),(joint,_),source=original_forecasts(seed,law,delay)
    si=SEEDS.index(seed);stem=f'{law}_d{delay}'
    with np.load(out/(stem+'_issues.npz')) as z:old={k:z[k][si] for k in z.files}
    assert np.array_equal(source,old['source_hash'])
    shape=(len(ARMS),STOP,N)
    a=np.empty(shape);p=np.empty((*shape,4))
    for t in range(STOP):
        for i,(_,v,sc,hh,_,_) in enumerate(issue_values(q[t],g[t],joint[t],t)):
            for k,val in sc.items():
                x=old[k][i,t]
                assert (np.isnan(x) if val is None else x==val),(stem,seed,t,k)
            for k in HASHES:assert np.array_equal(old[k][i,t],hh[k])
            for k in VECTORS:assert np.array_equal(old[k][i,t],getattr(v,k))
            assert set(v.work)<=set(WORK)
            assert np.array_equal(old['work'][i,t],[v.work.get(k,0) for k in WORK])
            a[i,t]=v.a_probabilities;p[i,t]=v.probabilities
    return a,p,old


def terms(a,j,y,state,theta,jtrue):
    l0=-np.log1p(-a);l1=-np.log(a);zero=(~y)*l0;one=y*l1;e0=(1-theta)*l0;e1=theta*l1
    jn=-np.log(j)
    return dict(zero_loss=zero,one_loss=one,a_loss=zero+one,expected_zero_loss=e0,expected_one_loss=e1,expected_a_loss=e0+e1,
        joint_loss=np.take_along_axis(jn,state[...,None],axis=-1)[...,0],expected_joint_loss=(jn*jtrue).sum(-1),
        sum_predicted=a,sum_true=theta,brier_sum=(a-y)**2,expected_brier_sum=(a-theta)**2+theta*(1-theta),
        sum_abs_true=np.abs(a-theta),sum_predicted_on_zero=a*(~y),sum_predicted_on_one=a*y)


def select_scopes(held,release):
    out={}
    for f,mask in zip(FRAMES,(held,np.ones_like(held,dtype=bool),release)):
        for w,(lo,hi) in WINDOWS.items():
            use=mask.copy();use[:lo]=False;use[hi:]=False;out[f,w]=use
    return out


def scores(key,models,joint,y,state,theta,jtrue,scopes):
    rows={};loss={};expected={}
    for i,name in enumerate(ALL):
        a=models[i];terms0=terms(a,joint[i],y,state,theta,jtrue)
        loss[name]=terms0['a_loss'];expected[name]=terms0['expected_a_loss']
        for (f,w),use in scopes.items():
            n=int(use.sum());o=int(np.count_nonzero(y&use))
            v={k:float(arr[use].sum()) for k,arr in terms0.items()}
            pred=a[use];obs=y[use];truth=theta[use];code=np.searchsorted(np.arange(1,10)/10,pred,side='right')
            total=lambda arr:np.bincount(code,weights=arr,minlength=10)
            pp=total(pred);yr=total(obs);gt=total(truth)
            rows[name,f,w]=dict(**key,policy=name,window=w,frame=f,n=n,zero_n=n-o,one_n=o,**v,
                mean_loss=divide(v['a_loss'],n),brier=divide(v['brier_sum'],n),expected_brier=divide(v['expected_brier_sum'],n),
                mean_prediction=divide(v['sum_predicted'],n),observed_rate=divide(o,n),generating_rate=divide(v['sum_true'],n),
                signed_calibration=divide(o-v['sum_predicted'],n),binned_absolute_error=divide(np.abs(yr-pp).sum(),n),
                true_binned_absolute_error=divide(np.abs(gt-pp).sum(),n),absolute_probability_error=divide(v['sum_abs_true'],n),
                prediction_sd=float(pred.std()) if n else None,expected_zero_n=n-v['sum_true'],expected_one_n=v['sum_true'],
                predicted_zero_n=n-v['sum_predicted'],predicted_one_n=v['sum_predicted'])
    return rows,loss,expected


def contrasts(key,scopes,y,rows,loss,expected):
    for policy,ref in PAIRS:
        gain=loss[ref]-loss[policy];eg=expected[ref]-expected[policy]
        for (f,w),use in scopes.items():
            p=rows[policy,f,w];r=rows[ref,f,w]
            v={k:r[k]-p[k] if r[k] is not None else None for k in METRICS}
            zero=use&~y;one=use&y
            yield dict(**key,policy=policy,reference=ref,frame=f,window=w,n=p['n'],zero_n=p['zero_n'],one_n=p['one_n'],**v,
                gain_sd=float(gain[use].std()) if p['n'] else None,zero_gain_sd=float(gain[zero].std()) if p['zero_n'] else None,
                one_gain_sd=float(gain[one].std()) if p['one_n'] else None,expected_gain_sd=float(eg[use].std()) if p['n'] else None)


def issue_bounds(key,models,y,theta,held,old):
    q=models[ALL.index('bank')];g=models[ALL.index('domain_direct')]
    for i,name in enumerate(ARMS):
        p=models[ALL.index(name)]
        for t in range(WARM,STOP):
            take=held[t];zero=take&~y[t];one=take&y[t];m=int(take.sum());zc=int(zero.sum());oc=m-zc
            c0=old['excess_zero'][i,t];c1=old['excess_one'][i,t]
            high=np.maximum(c0,c1);low=np.minimum(c0,c1);act=np.where(y[t],c1,c0);exp=(1-theta[t])*c0+theta[t]*c1
            k=int(old['k'][i,t]);bound=math.fsum(high[take]);any_m=math.fsum(np.sort(high)[N-m:]);real=math.fsum(act[take])
            cz0=np.log1p((g[t]-q[t])/(1-g[t]));cz1=np.log1p((q[t]-g[t])/g[t])
            raw=np.where(y[t],cz1,cz0);rawexpected=(1-theta[t])*cz0+theta[t]*cz1
            assert real<=bound+2e-14 and bound<=any_m+2e-14
            assert old['top_k_cost'][i,t]<=k*EPSILON+2e-14
            if name!='common_subset':assert high.max()<=EPSILON+2e-15
            if m>=k:assert any_m<=m*EPSILON+2e-14
            native=g[t]!=q[t];moved=p[t]!=q[t]
            yield dict(**key,issue=t,policy=name,n=N,k=k,held_n=m,held_zero_n=zc,held_one_n=oc,held_below_k=int(m<k),
                held_bound=bound,held_any_m_bound=any_m,held_min=math.fsum(low[take]),held_mean_bound=divide(bound,m),
                held_realized_excess=real,held_expected_excess=math.fsum(exp[take]),held_zero_excess=math.fsum(c0[zero]),held_one_excess=math.fsum(c1[one]),
                held_zero_bound=math.fsum(high[zero]),held_one_bound=math.fsum(high[one]),held_unobserved_outcome_excess=math.fsum(np.where(y[t],c0,c1)[take]),
                held_true_zero_excess=math.fsum(((1-theta[t])*c0)[take]),held_true_one_excess=math.fsum((theta[t]*c1)[take]),
                held_raw_excess=math.fsum(raw[take]),held_raw_expected_excess=math.fsum(rawexpected[take]),
                held_worse_zero_possible_n=int(np.count_nonzero(take&(c0>0))),held_worse_one_possible_n=int(np.count_nonzero(take&(c1>0))),
                held_harmed_n=int(np.count_nonzero(take&(act>0))),held_helped_n=int(np.count_nonzero(take&(act<0))),
                held_unchanged_n=int(np.count_nonzero(take&~moved)),held_changed_native=int(np.count_nonzero(take&native)),
                held_partial_n=int(np.count_nonzero(take&moved&(p[t]!=g[t]))),held_full_n=int(np.count_nonzero(take&native&(p[t]==g[t]))),
                held_none_n=int(np.count_nonzero(take&native&~moved)),held_observed_at_bound_n=int(np.count_nonzero(take&(act==high))),
                held_changed_observed_at_bound_n=int(np.count_nonzero(take&moved&(act==high))),
                full_bound=math.fsum(high),full_min=math.fsum(low),full_realized_excess=math.fsum(act),full_expected_excess=math.fsum(exp),
                top_k_cost=old['top_k_cost'][i,t],max_cost=old['max_cost'][i,t],k_budget=k*EPSILON,held_size_budget=m*EPSILON,
                point_budget=EPSILON,held_max_cost=float(np.max(high[take],initial=0)),
                held_mean_realized_excess=divide(real,m),held_above_point_budget_n=int(np.count_nonzero(take&(high>EPSILON+2e-15))))


def exposure(key,scopes,models,y,theta,old,loss,expected,structure):
    q=models[ALL.index('bank')];g=models[ALL.index('domain_direct')];changed=q!=g
    for i,name in enumerate(ARMS):
        p=models[ALL.index(name)]
        masks=(np.ones_like(changed),changed,~changed,changed&(p==g),changed&(p!=g)&(p!=q),changed&(p==q))
        gain=loss['bank']-loss[name];native=loss['bank']-loss['domain_direct'];eg=expected['bank']-expected[name]
        eraw=expected['bank']-expected['domain_direct']
        c0=old['excess_zero'][i];c1=old['excess_one'][i];high=np.maximum(c0,c1)
        for (f,w),sel in scopes.items():
            for cat,cases in zip(CATEGORIES,masks):
                ix=sel&cases;z=ix&~y;b=ix&y;n=int(ix.sum())
                sumat=lambda a,mask=ix:float(a[mask].sum())
                yield dict(**key,policy=name,window=w,frame=f,category=cat,n=n,zero_n=int(z.sum()),one_n=int(b.sum()),
                    structural_service_n=int(np.count_nonzero(ix&structure[:,None])),gain_vs_bank=sumat(gain),gain_vs_grown=sumat(gain-native),
                    raw_gain=sumat(native),expected_gain=sumat(eg),raw_expected_gain=sumat(eraw),expected_gain_vs_grown=sumat(eg-eraw),
                    zero_gain=sumat(gain,z),one_gain=sumat(gain,b),raw_zero_gain=sumat(native,z),raw_one_gain=sumat(native,b),
                    expected_zero_gain=-sumat((1-theta)*c0),expected_one_gain=-sumat(theta*c1),
                    predicted_one_n=sumat(p),expected_one_n=sumat(theta),zero_loss=sumat(loss[name],z),one_loss=sumat(loss[name],b),
                    nominal_weight=sumat(old['weights'][i]),effective_weight=sumat(old['effective_weights'][i]),
                    raw_movement=sumat(np.abs(g-q)),issued_movement=sumat(np.abs(p-q)),max_harm=sumat(high),best_excess=sumat(np.minimum(c0,c1)),
                    harmed_n=int(np.count_nonzero(ix&(gain<0))),helped_n=int(np.count_nonzero(ix&(gain>0))))


def summarize_seed(key,a,j,labels,theta,jtrue,held,release,old,structure):
    y=labels[...,0].astype(bool);state=labels[...,0]+2*labels[...,1]
    scopes=select_scopes(held,release)
    rows,loss,expected=scores(key,a,j,y,state,theta,jtrue,scopes)
    return dict(seed_scores=rows.values(),seed_contrasts=contrasts(key,scopes,y,rows,loss,expected),
                issue_bounds=issue_bounds(key,a,y,theta,held,old),seed_exposure=exposure(key,scopes,a,y,theta,old,loss,expected,structure))


def original_outcomes(seed,law,delay):
    stem=f'{law}_d{delay}'
    with np.load(ORIG/(stem+'.npz')) as orig:
        take=lambda n:orig[f'seed_{seed}_'+n]
        a=take('a_probabilities');j=take('probabilities');h=take('forecast_hash')
        for i in range(len(NATIVE)):
            for t in range(STOP):assert np.array_equal(h[i,t],commit('forecast',t,j[i,t],a[i,t]))
        y=take('labels');held=take('assessment_mask');r=take('released_labels');th=take('true_a');jt=take('true_probabilities')
        ids=take('residual_state_ids')[RESIDUAL.index('domain_direct')]
        assert np.array_equal(a[NATIVE.index('truth')],th) and np.array_equal(j[NATIVE.index('truth')],jt)
        assert np.array_equal(held,r[...,0]<0) and np.all(r[WARM:,:,1]<0) and take('native_valid').all()
    return a,j,y,th,jt,held,r[...,0]>=0,ids


def first(v):
    hit=np.flatnonzero(v[WARM:]);return int(WARM+hit[0]) if len(hit) else None


def seed_job(args):
    out,law,delay,s,catalog,events,temp=args;started=time.perf_counter_ns();cpu=time.process_time_ns();key=dict(law=law,delay=delay,seed=s)
    trans,jtrans,old=replay(out,law,delay,s)
    a,j,y,theta,jtrue,held,released,ids=original_outcomes(s,law,delay)
    structure=np.array([ix>=0 and bool(catalog[ix][0]) for ix in ids],bool)
    a=np.concatenate((a,trans));j=np.concatenate((j,jtrans));changed=a[ALL.index('bank')]!=a[ALL.index('domain_direct')]
    fs=first(structure);fm=first(changed.any(1))
    rev=events['reviews'];srvs=events['first_service']
    native=dict(**key,scored_issues=STOP-WARM,first_structural_service=fs,structural_service_censored=int(fs is None),
                first_nonzero_issue=fm,nonzero_censored=int(fm is None),structural_service_issues=int(structure[WARM:].sum()),
                changed_issues=int(changed[WARM:].any(1).sum()),changed_hours=int(changed[WARM:].sum()),
                native_openings=len(events['openings']),native_closed_reviews=len(rev),native_first_services=len(srvs),
                native_terminal_reviews=sum(bool(v.get('terminal')) for v in rev),native_structural_installs=sum(v.get('installed_role')=='T' for v in rev),
                native_terminal_censored=sum(v.get('decision_role')=='censored' for v in rev))
    groups=summarize_seed(key,a,j,y,theta,jtrue,held,released,old,structure);groups['seed_native_service']=[native]
    counts={}
    for name,records in groups.items():
        path=Path(temp)/f'{law}_{delay}_{s}_{name}.csv'
        with path.open('w',newline='') as f:
            w=None;n=0
            for r in records:
                if w is None:w=csv.DictWriter(f,fieldnames=list(r),lineterminator='\n');w.writeheader()
                w.writerow(r);n+=1
        counts[name]=n
    return counts,dict(**key,wall_ns=time.perf_counter_ns()-started,cpu_ns=time.process_time_ns()-cpu,peak_rss_bytes=rss())


def intervals(out):
    groups=defaultdict(list)
    with gzip.open(out/'seed_contrasts.csv.gz','rt',newline='') as f:
        for r in csv.DictReader(f):
            k=tuple(r[k] for k in ('law','delay','policy','reference','frame','window'))
            groups[k].append((int(r['seed']),int(r['n']),[float(r[m]) for m in METRICS]))
    n=0
    with compressed(out/'paired_intervals.csv.gz') as f:
        writer=None
        for k,val in groups.items():
            assert [v[0] for v in val]==list(SEEDS)
            vals=np.array([v[2] for v in val]);targets=sum(v[1] for v in val)
            for col,m in enumerate(METRICS):
                x=vals[:,col];avg=float(x.mean());sd=float(x.std(ddof=1));half=1.96*sd/math.sqrt(len(x))
                r=dict(zip(('law','delay','policy','reference','frame','window'),k))
                r.update(metric=m,seeds=len(x),n=targets,mean=avg,sd=sd,low=avg-half,high=avg+half,
                    wins=int((x>1e-8).sum()),ties=int((abs(x)<=1e-8).sum()),losses=int((x< -1e-8).sum()),
                    per_target=divide(x.sum(),targets) if m in METRICS[:8] else None)
                if writer is None:writer=csv.DictWriter(f,fieldnames=list(r),lineterminator='\n');writer.writeheader()
                writer.writerow(r);n+=1
    return n


def run(out,workers):
    start=time.perf_counter_ns();u0,s0=cpu_times()
    if (out/'assessment.json').exists():raise FileExistsError('Assessment exists in this destination')
    manifest=verify_issuance(out);issue_sha=sha(out/'issuance.json');assert tuple(manifest['work_fields'])==WORK
    counts=Counter();timings=[]
    with tempfile.TemporaryDirectory(dir=out) as tmp, ExitStack() as stack, ProcessPoolExecutor(max_workers=workers,max_tasks_per_child=1) as pool:
        streams={k:stack.enter_context(compressed(out/(k+'.csv.gz'))) for k in SHEETS}
        for l,d in COHORT:
            stem=f'{l}_d{d}';args=[]
            with gzip.open(ORIG/(stem+'.jsonl.gz'),'rt') as f:
                for s,line in zip(SEEDS,f,strict=True):
                    r=json.loads(line);assert (r['law'],r['delay'],r['seed'])==(l,d,s)
                    ev=r['policies']['domain_direct']
                    args.append((out,l,d,s,r['residual_states'],{k:ev[k] for k in ('reviews','first_service','openings')},tmp))
            for s,(nc,tm) in zip(SEEDS,pool.map(seed_job,args),strict=True):
                for sheet in SHEETS:
                    p=Path(tmp)/f'{l}_{d}_{s}_{sheet}.csv'
                    with p.open(newline='') as src:
                        if counts[sheet]:next(src)
                        for line in src:streams[sheet].write(line)
                    p.unlink()
                    counts[sheet]+=nc[sheet]
                timings.append(tm)
            print(stem,'reissued, verified and scored',flush=True)
    counts['paired_intervals']=intervals(out)
    files={k+'.csv.gz':sha(out/(k+'.csv.gz')) for k in counts}
    report=dict(status='PASS',issuance_sha256=issue_sha,freeze_sha256=manifest['freeze_sha256'],source_manifest_sha256=manifest['source_manifest_sha256'],
        policies=ALL,frames=FRAMES,windows=WINDOWS,cohort=COHORT,seeds=SEEDS,paired_seed_metrics=METRICS,rows=counts,assessed_exports=files,
        scored_issues_per_stream=STOP-WARM,replayed_transform_issues=len(SEEDS)*len(COHORT)*len(ARMS)*STOP,
        reproduced_original_comparator_issues=len(SEEDS)*len(COHORT)*len(NATIVE)*STOP,original_native_resources='../../round_25/prototype/results/seed_resources.csv')
    (out/'assessment.json').write_text(json.dumps(report,indent=2)+'\n')
    (out/'controlled.json').write_text(json.dumps(dict(**report,assessment_sha256=sha(out/'assessment.json')),indent=2)+'\n')
    u1,s1=cpu_times()
    runtime=dict(freeze_sha256=manifest['freeze_sha256'],issuance_sha256=issue_sha,controlled_sha256=sha(out/'controlled.json'),
        workers=workers,wall_ns=time.perf_counter_ns()-start,user_cpu_seconds=u1-u0,system_cpu_seconds=s1-s0,
        peak_worker_rss_bytes=max(t['peak_rss_bytes'] for t in timings),streams=timings)
    (out/'assessment_runtime.json').write_text(json.dumps(runtime,separators=(',',':'))+'\n')


if __name__=='__main__':
    p=argparse.ArgumentParser();p.add_argument('workers',nargs='?',type=int,default=6);p.add_argument('--output-dir',type=Path,default=OUT)
    args=p.parse_args()
    if not 1<=args.workers<=6:p.error('Choose one to six workers')
    run(args.output_dir,args.workers)
