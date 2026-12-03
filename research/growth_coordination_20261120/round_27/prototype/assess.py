"""Price only after original deployment commitments are globally closed; isolate the homogeneous oracle call."""
import argparse
from collections import Counter,defaultdict
from concurrent.futures import ProcessPoolExecutor
from contextlib import ExitStack,contextmanager
import csv
import gzip
import io
import json
import math
from pathlib import Path
import tempfile
import time
import numpy as np
from study import (ALL,BOUNDED,COHORT,EPSILON,HERE,ISSUED,KEYS,N,NEW,OLD,OUT,R25,R26,SEEDS,STOP,WARM,WINDOWS,as_arrays,captured_account,
                   commit,cpu_times,digest,flatten,input_forecasts,one_issue,prior,publish_archive,rss,selection,sha,timed,verify_issuance,xentropy)
NATIVE=prior.NATIVE
SHEETS=('seed_scores','seed_contrasts','issue_bounds','schedules','seed_schedules','seed_exposure')
METRICS=('a_loss','zero_loss','one_loss','expected_a_loss','expected_zero_loss','expected_one_loss','joint_loss','expected_joint_loss',
         'mean_loss','brier','expected_brier','binned_absolute_error','true_binned_absolute_error','absolute_probability_error')
PAIRS=tuple((a,b) for a in (*NEW,'oracle') for b in (*NATIVE,*OLD))+(('allocator','menu'),('oracle','allocator'),('oracle','menu'))+tuple((a,b) for a in OLD for b in ('bank','domain_direct'))
FRAMES=('held','all','released_a')

@contextmanager
def compressed(path):
    with path.open('wb') as raw, gzip.GzipFile(fileobj=raw,filename='',mode='wb',mtime=0,compresslevel=4) as gz, io.TextIOWrapper(gz,newline='') as file:
        yield file


def divide(x,n):
    return float(x/n) if n else None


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




def read_issued(out,l,d,s,q,g,j,src,old_hash):
    si=SEEDS.index(s)
    with np.load(out/f'{l}_d{d}_issues.npz') as z:
        stored={k:z[k][si] for k in z.files if k!='work'}
    assert np.array_equal(stored['source_hash'],src) and np.array_equal(stored['prior_hash'],old_hash)
    a=np.empty((len(BOUNDED),STOP,N));joint=np.empty((*a.shape,4));c0=np.empty_like(a);c1=np.empty_like(a)
    for t in range(STOP):
        modes,recs,_=one_issue(q[t],g[t],j[t],t,old_hash[:,t])
        for mi,m in enumerate(NEW):
            for k in KEYS:
                current,expected=np.asarray(recs[mi][k]),np.asarray(stored[k][mi,t])
                if current.dtype.kind=='f':assert np.array_equal(current,expected,equal_nan=True),(l,d,s,t,m,k)
                else:assert np.array_equal(current,expected),(l,d,s,t,m,k)
        for mi,m in enumerate(ISSUED):
            v=modes[m];a[mi,t]=v.a_probabilities;joint[mi,t]=v.probabilities;c0[mi,t]=v.excess_zero;c1[mi,t]=v.excess_one
            assert selection(v.a_probabilities,v.k)==stored['schedule_mask'][mi,t]
    return a,joint,c0,c1


def read_assessment(l,d,s):
    with np.load(R25/f'{l}_d{d}.npz') as src:
        get=lambda k:src[f'seed_{s}_{k}']
        y=get('labels');held=get('assessment_mask');released=get('released_labels')
        theta=get('true_a');jt=get('true_probabilities');a=get('a_probabilities');j=get('probabilities');h=get('forecast_hash')
        for i in range(len(NATIVE)):
            for t in range(STOP):assert np.array_equal(commit('forecast',t,j[i,t],a[i,t]),h[i,t])
        assert np.array_equal(held,released[...,0]<0) and get('native_valid').all() and np.array_equal(a[NATIVE.index('truth')],theta)
    return y,held,released[...,0]>=0,theta,jt,a,j


def retrospective(q,g,j,theta,a,joint,c0,c1):
    from allocator import oracle
    rows=[];tm=dict(issue_time_ns=[],cpu_time_ns=[])
    for t in range(STOP):
        v,w,c=timed(oracle,q[t],g[t],theta[t],joint=j[t])
        tm['issue_time_ns'].append(w);tm['cpu_time_ns'].append(c)
        a[-1,t]=v.a_probabilities;joint[-1,t]=v.probabilities;c0[-1,t]=v.excess_zero;c1[-1,t]=v.excess_one
        rows.append(captured_account(v,q[t],g[t],t,a[ISSUED.index('casewise'),t],a[ISSUED.index('menu'),t]))
    pack=as_arrays([rows],KEYS);pack['schedule_mask']=np.array([[selection(p,N//10) for p in a[-1]]],dtype='<u8')
    return pack,tm


def issue_bounds(key,cost0,cost1,held,y,theta):
    k=N//10
    for i,mode in enumerate(BOUNDED):
        for t in range(WARM,STOP):
            z=cost0[i,t];o=cost1[i,t];hi=np.maximum(z,o);low=np.minimum(z,o);desc=np.sort(hi)[::-1]
            take=held[t];bits=y[t];truth=theta[t];sz=int(take.sum());exact=math.fsum(hi[take])
            env=math.fsum(desc[:sz]);allk=math.fsum(desc[:k]);actual=np.where(bits,o,z);ex=(1-truth)*z+truth*o
            realized=math.fsum(actual[take]);minimum=math.fsum(low[take]);all_worst=math.fsum(hi)
            assert minimum-2e-14<=realized<=exact+2e-14 and exact<=env+2e-14 and allk<=k*EPSILON+2e-14
            if sz>=k:assert env<=sz*EPSILON+2e-14
            keepzero=take&~bits;keepone=take&bits
            yield dict(**key,issue=t,policy=mode,n=N,k=k,held_n=sz,held_zero_n=int(keepzero.sum()),held_one_n=int(keepone.sum()),
                held_below_k=int(sz<k),held_bound=exact,held_any_m_bound=env,held_min=minimum,held_mean_bound=divide(exact,sz),
                held_realized_excess=realized,held_expected_excess=math.fsum(ex[take]),held_zero_excess=math.fsum(z[keepzero]),held_one_excess=math.fsum(o[keepone]),
                held_zero_bound=math.fsum(hi[keepzero]),held_one_bound=math.fsum(hi[keepone]),held_true_zero_excess=math.fsum(((1-truth)*z)[take]),
                held_true_one_excess=math.fsum((truth*o)[take]),held_harmed_n=int((take&(actual>0)).sum()),held_helped_n=int((take&(actual<0)).sum()),
                held_max_cost=float(np.max(hi[take],initial=0)),full_bound=all_worst,full_min=math.fsum(low),full_realized_excess=math.fsum(actual),
                full_expected_excess=math.fsum(ex),top_k_cost=allk,max_cost=float(desc[0]),k_budget=k*EPSILON,held_size_budget=sz*EPSILON,
                **{f'any_{m}_bound':math.fsum(desc[:m]) for m in range(k)})


def exposures(key,scopes,a,y,theta,loss,ex,c0,c1):
    q=a[ALL.index('bank')];g=a[ALL.index('domain_direct')];mov=q!=g
    categories=('all_native','changed_native','unchanged_native','retained_full','retained_partial','retained_none')
    for i,mode in enumerate(BOUNDED):
        p=a[ALL.index(mode)];gains=loss['bank']-loss[mode];raw=loss['bank']-loss['domain_direct'];eraw=ex['bank']-ex['domain_direct']
        pos=np.maximum(c0[i],c1[i]);neg=np.minimum(c0[i],c1[i]);exp=ex['bank']-ex[mode]
        for (f,w),take in scopes.items():
            filters=(np.ones_like(y),mov,~mov,mov&(p==g),mov&(p!=q)&(p!=g),mov&(p==q))
            for cat,b in zip(categories,filters):
                ix=take&b;z=ix&~y;o=ix&y
                signed=float(gains[ix].sum());native=float(raw[ix].sum());exg=float(exp[ix].sum());native_e=float(eraw[ix].sum())
                extra=float((loss['menu']-loss[mode])[ix].sum());extra_e=float((ex['menu']-ex[mode])[ix].sum())
                yield dict(**key,policy=mode,window=w,frame=f,category=cat,n=int(ix.sum()),zero_n=int(z.sum()),one_n=int(o.sum()),
                    gain_vs_bank=signed,raw_gain=native,gain_vs_grown=signed-native,gain_vs_menu=extra,expected_gain=exg,raw_expected_gain=native_e,
                    expected_gain_vs_grown=exg-native_e,expected_gain_vs_menu=extra_e,expected_oracle_minus_served_gain=float((ex[mode]-ex['oracle'])[ix].sum()),
                    gain_fraction_of_raw=divide(signed,native),increment_fraction_of_raw=divide(extra,native),
                    expected_fraction_of_raw=divide(exg,native_e),expected_increment_fraction_of_raw=divide(extra_e,native_e),
                    zero_gain=float(gains[z].sum()),one_gain=float(gains[o].sum()),expected_zero_gain=-float(((1-theta)*c0[i])[ix].sum()),
                    expected_one_gain=-float((theta*c1[i])[ix].sum()),raw_movement=float(abs(q-g)[ix].sum()),issued_movement=float(abs(q-p)[ix].sum()),
                    max_harm=float(pos[ix].sum()),best_excess=float(neg[ix].sum()),helped_n=int(np.sum(ix&(gains>0))),harmed_n=int(np.sum(ix&(gains<0))))


def schedules(key,a,held,y,theta,loss,ex,c0,c1):
    k=N//10;mi=ALL.index('menu');ai=ALL.index('allocator');ci=BOUNDED.index('menu');ca=BOUNDED.index('allocator')
    hi_m=np.maximum(c0[ci],c1[ci]);hi_a=np.maximum(c0[ca],c1[ca])
    # A positive comparison always means menu loss exceeds allocator loss, on this exact selection.
    delta0=c0[ci]-c0[ca];delta1=c1[ci]-c1[ca]
    for t in range(WARM,STOP):
        top=np.argsort(-a[:,t],axis=1,kind='stable')[:,:k];chosen=np.zeros((len(ALL),N),bool)
        np.put_along_axis(chosen,top,True,axis=1)
        ms=chosen[mi];bits=y[t];hs=held[t];truth=theta[t]
        for i,name in enumerate(ALL):
            mask=chosen[i];h=mask&hs;u=mask&~hs;add=mask&~ms;drop=ms&~mask
            actual=int((mask&bits).sum());known=int((h&bits).sum());dn=int((drop&~hs).sum());an=int((add&~hs).sum())
            observed=int((add&hs&bits).sum())-int((drop&hs&bits).sum());true_diff=actual-int((ms&bits).sum())
            assert observed-dn<=true_diff<=observed+an
            sel=np.flatnonzero(mask);schedule=sum(1<<int(v) for v in sel)
            served=loss[name][t];m=loss['menu'][t];alloc=loss['allocator'][t];bank=loss['bank'][t]
            oracle=loss['oracle'][t];em=ex['menu'][t];ea=ex['allocator'][t]
            known_gain=float((m[h]-alloc[h]).sum());lower=known_gain+math.fsum(np.minimum(delta0[t],delta1[t])[u]);upper=known_gain+math.fsum(np.maximum(delta0[t],delta1[t])[u])
            gain=float((m[mask]-alloc[mask]).sum());assert lower-2e-13<=gain<=upper+2e-13
            yield dict(**key,issue=t,policy=name,k=k,schedule_mask=f'{schedule:016x}',overlap_menu_n=int((ms&mask).sum()),
                different_from_menu=int(np.any(mask!=ms)),different_from_allocator=int(np.any(mask!=chosen[ai])),
                full_hits=actual,expected_hits=float(truth[mask].sum()),held_n=int(h.sum()),held_hits=known,held_expected_hits=float(truth[h].sum()),
                unmeasured_n=int(u.sum()),hits_low=known,hits_high=known+int(u.sum()),alone_added_n=int(add.sum()),alone_removed_n=int(drop.sum()),
                added_unknown_n=an,removed_unknown_n=dn,held_hit_diff_vs_menu=observed,full_hit_diff_vs_menu=true_diff,
                hit_diff_low=observed-dn,hit_diff_high=observed+an,expected_hit_diff_vs_menu=float(truth[add].sum()-truth[drop].sum()),
                own_full_loss=float(served[mask].sum()),own_held_loss=float(served[h].sum()),bank_full_loss=float(bank[mask].sum()),bank_held_loss=float(bank[h].sum()),
                menu_full_loss=float(m[mask].sum()),allocator_full_loss=float(alloc[mask].sum()),menu_held_loss=float(m[h].sum()),allocator_held_loss=float(alloc[h].sum()),
                menu_expected_loss=float(em[mask].sum()),allocator_expected_loss=float(ea[mask].sum()),oracle_full_loss=float(oracle[mask].sum()),
                menu_set_bound=math.fsum(hi_m[t,mask]),allocator_set_bound=math.fsum(hi_a[t,mask]),menu_held_bound=math.fsum(hi_m[t,h]),allocator_held_bound=math.fsum(hi_a[t,h]),
                menu_minus_allocator_full=gain,menu_minus_allocator_held=known_gain,menu_minus_allocator_completion_low=lower,menu_minus_allocator_completion_high=upper)


def sum_schedules(key,per_issue):
    table=defaultdict(Counter)
    for r in per_issue:
        for nm,(lo,hi) in WINDOWS.items():
            if lo<=r['issue']<hi:
                group=table[nm,r['policy']];group['issues']+=1
                for k,v in r.items():
                    if k not in ('issue','law','delay','seed','policy','schedule_mask'):group[k]+=v
    for (w,m),item in table.items():
        yield dict(**key,policy=m,window=w,**item)


def seed_job(args):
    out,l,d,s,temp=args;tic=time.perf_counter_ns();cpu=time.process_time_ns();key=dict(law=l,delay=d,seed=s)
    q,g,j,source,prior_hash=input_forecasts(l,d,s)
    protected,joints,c0,c1=read_issued(out,l,d,s,q,g,j,source,prior_hash)
    labels,held,release,theta,jtrue,natives,nativej=read_assessment(l,d,s)
    assert np.array_equal(q,natives[NATIVE.index('bank')]) and np.array_equal(g,natives[NATIVE.index('domain_direct')])
    oracle,tm=retrospective(q,g,j,theta,protected,joints,c0,c1)
    a=np.concatenate((natives,protected));joint=np.concatenate((nativej,joints));y=labels[...,0].astype(bool);state=labels[...,0]+2*labels[...,1]
    scopes=select_scopes(held,release);rs,loss,expected=scores(key,a,joint,y,state,theta,jtrue,scopes)
    jobs=dict(seed_scores=rs.values(),seed_contrasts=contrasts(key,scopes,y,rs,loss,expected),issue_bounds=issue_bounds(key,c0,c1,held,y,theta),
              seed_exposure=exposures(key,scopes,a,y,theta,loss,expected,c0,c1))
    per=list(schedules(key,a,held,y,theta,loss,expected,c0,c1));jobs['schedules']=per;jobs['seed_schedules']=sum_schedules(key,per)
    counts={}
    for name,rows in jobs.items():
        p=Path(temp)/f'{l}_{d}_{s}_{name}.csv';n=0
        with p.open('w',newline='') as f:
            writer=None
            for r in rows:
                if writer is None:writer=csv.DictWriter(f,fieldnames=list(r),lineterminator='\n');writer.writeheader()
                writer.writerow(r);n+=1
        counts[name]=n
    return counts,oracle,dict(**key,wall_ns=time.perf_counter_ns()-tic,cpu_ns=time.process_time_ns()-cpu,peak_rss_bytes=rss(),policies=dict(oracle=tm))


def run(out,workers):
    start=time.perf_counter_ns();u0,s0=cpu_times()
    if (out/'assessment.json').exists():raise FileExistsError('Assessment already exists here')
    manifest=verify_issuance(out);stamps={};totals=Counter();timings=[]
    with tempfile.TemporaryDirectory(dir=out) as tmp,ExitStack() as stack,ProcessPoolExecutor(max_workers=workers,max_tasks_per_child=1) as pool:
        files={k:stack.enter_context(compressed(out/(k+'.csv.gz'))) for k in SHEETS}
        for l,d in COHORT:
            stem=f'{l}_d{d}';cubes=[]
            for s,(cc,oracle,tm) in zip(SEEDS,pool.map(seed_job,[(out,l,d,s,tmp) for s in SEEDS]),strict=True):
                assert tm['seed']==s;cubes.append(oracle);timings.append(tm)
                for sheet in SHEETS:
                    p=Path(tmp)/f'{l}_{d}_{s}_{sheet}.csv'
                    with p.open(newline='') as f:
                        if totals[sheet]:next(f)
                        for line in f:files[sheet].write(line)
                    p.unlink();totals[sheet]+=cc[sheet]
            stamps[stem]=publish_archive(out/(stem+'_oracle.npz'),cubes)
            print(stem,'reissued and assessed including oracle',flush=True)
    totals['paired_intervals']=intervals(out)
    report=dict(status='PASS',freeze_sha256=manifest['freeze_sha256'],issuance_sha256=sha(out/'issuance.json'),policies=ALL,
                frames=FRAMES,windows=WINDOWS,cohort=COHORT,seeds=SEEDS,paired_seed_metrics=METRICS,rows=totals,oracle=stamps,
                assessed_exports={k+'.csv.gz':sha(out/(k+'.csv.gz')) for k in totals})
    (out/'assessment.json').write_text(json.dumps(report,indent=2)+'\n')
    (out/'controlled.json').write_text(json.dumps(dict(**report,assessment_sha256=sha(out/'assessment.json')),indent=2)+'\n')
    u1,s1=cpu_times()
    timing=dict(freeze_sha256=manifest['freeze_sha256'],issuance_sha256=report['issuance_sha256'],controlled_sha256=sha(out/'controlled.json'),
        wall_ns=time.perf_counter_ns()-start,user_cpu_seconds=u1-u0,system_cpu_seconds=s1-s0,workers=workers,
        peak_worker_rss_bytes=max(r['peak_rss_bytes'] for r in timings),streams=timings)
    (out/'assessment_runtime.json').write_text(json.dumps(timing,separators=(',',':'))+'\n')


if __name__=='__main__':
    parser=argparse.ArgumentParser();parser.add_argument('workers',nargs='?',type=int,default=6,choices=range(1,7))
    parser.add_argument('--output-dir',type=Path,default=OUT);a=parser.parse_args();run(a.output_dir,a.workers)
