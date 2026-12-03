"""Audit protected issues with exact-rational reconstruction, then independently price assessor rows."""
import argparse
from collections import Counter
from concurrent.futures import ProcessPoolExecutor
import csv
import functools
import gzip
import hashlib
import itertools
import json
import math
from pathlib import Path
import resource
import struct
import sys
import time
import numpy as np
import transform_fixture as f

HERE=f.HERE;ROOT=HERE.parents[3];ORIG=HERE.parents[1]/'round_25/prototype/results';OUT=HERE/'results'
COHORT=(('band',2),('band',1),('threshold',2),('stationary',2))
ARMS=f.MODES
SEEDS=tuple(range(92500,92524));B,N,W=216,64,24
NATIVE=('base','root','immediate','guarded','unguarded','bank','pooled','rolling','global','staged','direct','fixed_stump','fixed_pair','domain_staged','domain_direct','domain_pair','band','truth')
ALL=(*NATIVE,*ARMS)
WINDOWS={'full':(24,216),'stable':(24,56),'changed':(56,216),'early_changed':(56,72),'post_early':(72,216),'late':(120,216)}
EPS=math.log1p(1/20)
f.frac=functools.lru_cache(maxsize=8192)(f.frac)
f.log_fraction=functools.lru_cache(maxsize=8192)(f.log_fraction)
def eq(a,b,msg=''):assert a==b,(msg,a,b)
def same(a,b,msg=''):assert np.array_equal(a,b,equal_nan=True),msg
def near(a,b,key,err,tol=1e-12):
    x=np.asarray(a);y=np.asarray(b);assert np.array_equal(np.isnan(x),np.isnan(y)),key
    delta=float(np.nanmax(np.abs(x-y),initial=0));assert delta<=tol,(key,delta,tol,a,b);err[key]=max(err[key],delta)
def sha(p):
    with p.open('rb') as h:return hashlib.file_digest(h,'sha256').hexdigest()
def raw_hash(a):return hashlib.sha256(np.ascontiguousarray(a).view('u1')).hexdigest()
def stamp(tag,t,*vals):
    h=hashlib.sha256(tag.encode()+b'\0'+struct.pack('<i',t))
    for a in vals:h.update(np.asarray(a,dtype=np.asarray(a).dtype.newbyteorder('<')).tobytes(order='C'))
    return np.frombuffer(h.digest(),np.uint8)
def neutral(q,mode,k):
    row=list(map(float,q));n=len(q);zs=[0.]*n;w=1/21 if mode=='uniform' else 1.;cm=mode in ('common_hour','common_subset')
    return dict(p=row,k=k,weights=[w]*n,effective=zs,severity=zs,lower=1. if cm else None,upper=1. if cm else None,
        common=None if mode=='casewise' else w,binding=False,residual=(k if mode=='common_subset' else 1)*EPS if cm else None,
        so=list(range(n)),wo=list(range(n)),zero=zs,one=zs,worst=zs,top=0.,maximum=0.)
def exact_guards(q,g,p,mode,u,sev):
    values=[]
    for a,b,new,s in zip(q,g,p,sev):
        if a==b:values.append(0);continue
        aa,bb=f.frac(a),f.frac(b)
        if mode=='casewise':v=min(f.F(1),f.ALLOWANCE/f.severity(aa,bb))
        else:v=f.ALLOWANCE if mode=='uniform' else f.frac(u)
        values.append(int(f.corrected(aa,bb,v)!=new))
    return np.array(values,dtype='<i8')
def audit_issue(source,archive,sidx,fields,err,c):
    """Only original q, g, their original joints/commitments and sealed numerical fields are in scope here."""
    scalar,joints,hashes=source
    Q,G=scalar;qj,gj=joints
    served=np.empty((4,B,N));joint=np.empty((4,B,N,4))
    for t in range(B):
        q=Q[t];g=G[t];j=qj[t];changed=q!=g;nchange=int(changed.sum());k=max(1,N//10)
        for side,(aa,jj) in enumerate(((q,j),(g,gj[t]))):
            digest=stamp('forecast',t,jj,aa);same(digest,hashes[side,t]);same(digest,archive['source_hash'][sidx,side,t])
        for arm,mode in enumerate(ARMS):
            ix=sidx,arm,t
            grab=lambda name:archive[name][ix]
            bracket=(float(grab('lower')),float(grab('upper'))) if mode.startswith('common_') else None
            v=f.plan(q,g,mode,bracket) if nchange else neutral(q,mode,k)
            p=np.asarray(v['p'],dtype='<f8');served[arm,t]=p
            # Original synthetic B conditionals are fair. Preserve unchanged original joint bits.
            pj=j.copy();mv=p!=q
            pj[mv,0]=pj[mv,2]=.5*(1-p[mv]);pj[mv,1]=pj[mv,3]=.5*p[mv];joint[arm,t]=pj
            same(grab('forecast_hash'),stamp('forecast',t,pj,p),(t,mode,'original forecast'))
            wf=np.asarray(v['weights'],dtype='<f8');ef=np.asarray(v['effective'],dtype='<f8');sv=np.asarray(v['severity'],dtype='<f8')
            same(wf,grab('weights'));same(ef,grab('effective_weights'));z=grab('excess_zero');o=grab('excess_one')
            near(z,v['zero'],'label_zero_nats',err,2e-13);near(o,v['one'],'label_one_nats',err,2e-13)
            worst=np.maximum(z,o);guard=exact_guards(q,g,p,mode,v['common'],sv) if nchange else np.zeros(N,dtype='<i8')
            so=np.asarray(v['so'],dtype='<i8');wo=np.asarray(v['wo'],dtype='<i8')
            h=hashlib.sha256(so.tobytes()+wo.tobytes()).digest();same(grab('order_hash'),np.frombuffer(h,np.uint8))
            same(grab('detail_hash'),stamp('protection',t,wf,ef,z,o,worst,sv,guard,so,wo),(t,mode,'signed prices, root and orders'))
            changed_full=int(np.count_nonzero(changed&(p==g)));partial=int(np.count_nonzero(changed&(p!=q)&(p!=g)))
            nn=nchange-partial-changed_full
            counts=dict(k=k,binding=int(v['binding']),guard_steps_total=int(guard.sum()),changed_native=nchange,unchanged_native=N-nchange,retained_full=changed_full,retained_partial=partial,retained_none=nn)
            for name,x in counts.items():eq(int(grab(name)),x,name)
            for name,oracle in [('lower',v['lower']),('upper',v['upper']),('common_weight',v['common'])]:
                if oracle is None:assert np.isnan(grab(name))
                else:eq(float(grab(name)),oracle)
            if v['residual'] is None:assert np.isnan(grab('residual'))
            else:near(grab('residual'),v['residual'],'root_slack',err,6e-15)
            for name,target in [('top_k_cost',v['top']),('max_cost',v['maximum']),('total_cost',math.fsum(v['worst'])),('total_issued_movement',np.abs(q-p).sum()),
                                ('total_raw_movement',np.abs(q-g).sum()),('max_severity',max(v['severity']))]:
                near(grab(name),target,name,err,1e-13)
            if mode=='casewise' and nchange:
                for a,b,pp in zip(q,g,p):
                    if pp!=b:
                        near_g=math.nextafter(pp,b);assert max(f.label_ratios(f.frac(a),f.frac(near_g)))>1/f.RATIO
                        c['casewise_adjacent_infeasible']+=1
            if v['binding']:c['common_adjacent_infeasible']+=1
            w=dict(zip(fields,grab('work')))
            for name,units in dict(input_rows=N,validated_direct_values=2*N,validated_joint_values=4*N,scored_binary_label_cases=2*N if nchange else 0,
                    ranked_severity_rows=N if nchange else 0,ranked_emitted_rows=N if nchange else 0,distinct_input_pairs=len(set(zip(q,g))) if nchange else 0,unchanged_input_rows=N-nchange,full_growth_rows=changed_full,
                    partial_growth_rows=partial,no_growth_despite_disagreement_rows=nn,joint_copy_rows=N,joint_lift_rows=int(mv.sum()),post_issue_state_bytes=0,
                    shared_input_array_bytes=6*N*8,order_commitment_bytes_hashed=2*N*8,near_endpoint_guarded_rows=int(guard.sum())).items():
                eq(w.get(name,0),units,(mode,name));c['work_cells']+=1
            c['issued_panels']+=1;c['binary_label_prices']+=2*N;c['source_issue_commitments']+=2 if arm==0 else 0
    return served,joint

def bin_cost(u,theta,y):
    z=-np.log1p(-u);o=-np.log(u);return (np.where(y,o,z),np.where(y,0,z),np.where(y,o,0),(1-theta)*z+theta*o,(1-theta)*z,theta*o)
def score_all(scalar,joint,labels,hold,theta,law):
    y=labels[...,0].astype(bool);symbol=labels[...,0]+2*labels[...,1];results={}
    for m,rate,pj in zip(ALL,scalar,joint):
        real,z,o,exp,ez,eo=bin_cost(rate,theta,y);logs=-np.log(pj)
        jloss=np.take_along_axis(logs,symbol[...,None],axis=-1)[...,0];je=(logs*law).sum(axis=-1)
        for frame,sieve in [('held',hold),('all',np.ones_like(hold)),('released_a',~hold)]:
            for win,(lo,hi) in WINDOWS.items():
                sl=slice(lo,hi);mask=sieve[sl]
                restrict=lambda v:v[sl][mask]
                u=restrict(rate);tru=restrict(theta);obs=restrict(y);n=len(u);ones=int(obs.sum())
                idx=np.searchsorted(np.arange(1,10)/10,u,side='right');cal=lambda v:float(abs(np.bincount(idx,weights=v,minlength=10)).sum()/n)
                totals={k:float(restrict(v).sum()) for k,v in zip(('a_loss','zero_loss','one_loss','expected_a_loss','expected_zero_loss','expected_one_loss','joint_loss','expected_joint_loss'),(real,z,o,exp,ez,eo,jloss,je))}
                results[m,frame,win]=dict(n=n,one_n=ones,zero_n=n-ones,busy=ones,quiet=n-ones,**totals,
                    mean_loss=totals['a_loss']/n,mean_prediction=float(u.mean()),observed_rate=ones/n,generating_rate=float(tru.mean()),
                    brier=float(np.mean((u-obs)**2)),expected_brier=float(np.mean((u-tru)**2+tru*(1-tru))),
                    signed_calibration=float((obs-u).mean()),binned_absolute_error=cal(obs-u),true_binned_absolute_error=cal(tru-u),
                    absolute_probability_error=float(abs(u-tru).mean()),prediction_sd=float(u.std()))
    return results
def add_source_arrays(data,seed,manifest):
    get=lambda n:data[f'seed_{seed}_{n}']
    keys=['a_probabilities','probabilities','forecast_hash','labels','assessment_mask','true_a','true_probabilities','released_labels']
    out={k:get(k) for k in keys}
    for k,a in out.items():eq(raw_hash(a),manifest[k],(seed,k))
    labels=out['labels'];r=out['released_labels'];hold=out['assessment_mask'];assert np.array_equal(hold[W:],r[W:,:,0]<0)
    assert np.array_equal(labels[~hold,0],r[~hold,0]) and (r[W:,:,1]==-1).all()
    return out
def read_csv(name):
    with gzip.open(OUT/name,'rt',newline='') as h:yield from csv.DictReader(h)
def seed_groups(name,law,delay):
    keys=lambda row:(row['law'],int(row['delay']),int(row['seed']))
    for (l,d,s),rows in itertools.groupby(read_csv(name),keys):
        if (l,d)==(law,delay):yield s,list(rows)
def check_export(row,values,tol,err,require=()):
    for key in require:assert key in row and key in values,key
    matched=0
    for key in values.keys()&row.keys():
        value=values[key];actual=row[key]
        if value is None:eq(actual,'',key)
        elif isinstance(value,(bool,int,np.integer)):eq(int(actual),int(value),key)
        else:
            d=abs(float(actual)-value);assert d<=tol,(key,actual,value,d,tol)
            err[key]=max(err[key],d)
        matched+=1
    return matched

METRICS=('a_loss','zero_loss','one_loss','expected_a_loss','expected_zero_loss','expected_one_loss','joint_loss','expected_joint_loss','mean_loss','brier','expected_brier','binned_absolute_error','true_binned_absolute_error','absolute_probability_error')
PAIRS=tuple(itertools.product(ARMS,NATIVE))+(('casewise','uniform'),('common_hour','uniform'),('common_subset','uniform'),('casewise','common_hour'),('casewise','common_subset'),('common_subset','common_hour'))
def bound_row(q,g,p,obs,truth,held,zero,one):
    h=np.maximum(zero,one);mn=np.minimum(zero,one);real=np.where(obs,one,zero);exp=(1-truth)*zero+truth*one;k=max(1,len(p)//10)
    raw0=np.log1p(-q)-np.log1p(-g);raw1=np.log(q)-np.log(g);n=int(held.sum());n1=int((held&obs).sum());moved=p!=q;grow=g!=q
    S=lambda a:float(a[held].sum())
    out=dict(n=len(p),k=k,held_n=n,held_one_n=n1,held_zero_n=n-n1,held_below_k=int(n<k),
        held_bound=S(h),held_any_m_bound=math.fsum(sorted(h,reverse=True)[:n]),held_min=S(mn),held_realized_excess=S(real),held_expected_excess=S(exp),
        held_zero_excess=S(np.where(obs,0,zero)),held_one_excess=S(np.where(obs,one,0)),held_zero_bound=S(np.where(obs,0,h)),held_one_bound=S(np.where(obs,h,0)),
        held_unobserved_outcome_excess=S(np.where(obs,zero,one)),held_true_zero_excess=S((1-truth)*zero),held_true_one_excess=S(truth*one),
        held_raw_excess=S(np.where(obs,raw1,raw0)),held_raw_expected_excess=S((1-truth)*raw0+truth*raw1),
        held_worse_zero_possible_n=S(zero>0),held_worse_one_possible_n=S(one>0),held_harmed_n=S(real>0),held_helped_n=S(real<0),
        held_unchanged_n=S(~moved),held_changed_native=S(grow),held_partial_n=S(moved&(p!=g)),held_full_n=S(grow&(p==g)),held_none_n=S(grow&~moved),
        held_observed_at_bound_n=S(real==h),held_changed_observed_at_bound_n=S(moved&(real==h)),
        full_bound=float(h.sum()),full_min=float(mn.sum()),full_realized_excess=float(real.sum()),full_expected_excess=float(exp.sum()),
        top_k_cost=math.fsum(sorted(h,reverse=True)[:k]),max_cost=float(max(h)),k_budget=k*EPS,held_size_budget=n*EPS,point_budget=EPS,
        held_max_cost=float(np.max(h[held],initial=0)),held_above_point_budget_n=S(h>EPS+2e-15))
    out['held_mean_bound']=out['held_bound']/n if n else None;out['held_mean_realized_excess']=out['held_realized_excess']/n if n else None
    assert out['held_min']-3e-13<=out['held_realized_excess']<=out['held_bound']+3e-13
    assert out['held_bound']<=out['held_any_m_bound']+3e-13 and (n<k or out['held_any_m_bound']<=n*EPS+3e-13)
    return out

def verify_subset_table(table,q,g,ps,y,theta,hold,archive,si,err,c):
    seen=set()
    for r in table:
        m=r['policy'];arm=ARMS.index(m);t=int(r['issue']);key=(m,t);assert key not in seen;seen.add(key);ix=si,arm,t
        vals=bound_row(q[t],g[t],ps[arm,t],y[t],theta[t],hold[t],archive['excess_zero'][ix],archive['excess_one'][ix])
        eq(len(vals),len(r)-5,'complete subset record coverage')
        check_export(r,vals,2e-12,err);c['held_set_bounds']+=1
        c['held_sets_smaller_than_k']+=int(vals['held_below_k'])
    eq(len(seen),len(ARMS)*(B-W))

def scope_masks(held):
    scopes={}
    allowed={'held':held,'released_a':~held,'all':np.ones_like(held)}
    for key,rows in allowed.items():
        for win,(lo,hi) in WINDOWS.items():
            use=np.zeros_like(held);use[lo:hi]=rows[lo:hi];scopes[key,win]=use
    return scopes
def verify_assessor(tabs,src,protected,pjoint,archive,si,structure,err,c):
    y=src['labels'][...,0].astype(bool);hold=src['assessment_mask'];truth=src['true_a'];native=src['a_probabilities']
    allp=np.concatenate([native,protected]);allj=np.concatenate([src['probabilities'],pjoint]);q=native[NATIVE.index('bank')];g=native[NATIVE.index('domain_direct')]
    scores=score_all(allp,allj,src['labels'],hold,truth,src['true_probabilities']);scopes=scope_masks(hold)
    seen=set()
    for row in tabs['seed_scores']:
        key=row['policy'],row['frame'],row['window'];v=scores[key];assert key not in seen;seen.add(key);nm,fr,win=key;p=allp[ALL.index(nm)]
        use=scopes[fr,win];one=y&use;n=v['n'];tru=truth[use];out=p[use]
        v.update(expected_one_n=float(tru.sum()),expected_zero_n=float((1-tru).sum()),predicted_one_n=float(out.sum()),predicted_zero_n=float((1-out).sum()),
            sum_predicted=float(out.sum()),sum_true=float(tru.sum()),sum_predicted_on_zero=float(p[use&~y].sum()),sum_predicted_on_one=float(p[one].sum()),
            brier_sum=v['brier']*n,expected_brier_sum=v['expected_brier']*n,sum_abs_true=v['absolute_probability_error']*n)
        check_export(row,v,1e-10,err);c['seed_scores']+=1
        assert not (set(row)-set(v)-{'law','seed','delay','frame','window','policy'})
    eq(set(scores),seen)
    verify_subset_table(tabs['issue_bounds'],q,g,protected,y,truth,hold,archive,si,err,c)
    ll={};ec={}
    for nm,a in zip(ALL,allp):
        real,_,_,ex,_,_=bin_cost(a,truth,y);ll[nm]=real;ec[nm]=ex
    seen=set()
    for r in tabs['seed_contrasts']:
        m,ref,fr,win=r['policy'],r['reference'],r['frame'],r['window'];key=(m,ref,fr,win);assert key not in seen;seen.add(key)
        l=scores[m,fr,win];rr=scores[ref,fr,win];use=scopes[fr,win];real=ll[ref]-ll[m];eg=ec[ref]-ec[m]
        spread=lambda a,mask:float(a[mask].std()) if mask.any() else None
        v={k:rr[k]-l[k] for k in METRICS};v.update(n=l['n'],zero_n=l['zero_n'],one_n=l['one_n'],gain_sd=spread(real,use),
            zero_gain_sd=spread(real,use&~y),one_gain_sd=spread(real,use&y),expected_gain_sd=spread(eg,use))
        eq(len(v),len(r)-7)
        check_export(r,v,1e-10,err);c['seed_contrasts']+=1
    eq(len(seen),len(PAIRS)*len(scopes))
    seen=set();nc=g!=q
    for r in tabs['seed_exposure']:
        m,cat,fr,win=r['policy'],r['category'],r['frame'],r['window'];idx=ARMS.index(m);p=protected[idx];key=m,cat,fr,win
        assert key not in seen;seen.add(key)
        categories={'all_native':np.ones_like(nc),'changed_native':nc,'unchanged_native':~nc,'retained_full':nc&(p==g),'retained_partial':(p!=q)&(p!=g),'retained_none':nc&(p==q)}
        use=scopes[fr,win]&categories[cat];S=lambda a:float(a[use].sum());busy=use&y;quiet=use&~y
        gain=ll['bank']-ll[m];native_gain=ll['bank']-ll['domain_direct'];eg=ec['bank']-ec[m];er=ec['bank']-ec['domain_direct']
        zero=archive['excess_zero'][si,idx];one=archive['excess_one'][si,idx]
        vals=dict(n=int(use.sum()),zero_n=int(quiet.sum()),one_n=int(busy.sum()),structural_service_n=int((use&structure[:,None]).sum()),
            gain_vs_bank=S(gain),gain_vs_grown=S(ll['domain_direct']-ll[m]),raw_gain=S(native_gain),expected_gain=S(eg),raw_expected_gain=S(er),
            expected_gain_vs_grown=S(ec['domain_direct']-ec[m]),zero_gain=float(gain[quiet].sum()),one_gain=float(gain[busy].sum()),
            raw_zero_gain=float(native_gain[quiet].sum()),raw_one_gain=float(native_gain[busy].sum()),expected_zero_gain=-S((1-truth)*zero),expected_one_gain=-S(truth*one),
            predicted_one_n=S(p),expected_one_n=S(truth),zero_loss=float(ll[m][quiet].sum()),one_loss=float(ll[m][busy].sum()),
            nominal_weight=S(archive['weights'][si,idx]),effective_weight=S(archive['effective_weights'][si,idx]),raw_movement=S(abs(g-q)),issued_movement=S(abs(p-q)),
            max_harm=S(np.maximum(zero,one)),best_excess=S(np.minimum(zero,one)),harmed_n=S(gain<0),helped_n=S(gain>0))
        eq(len(vals),len(r)-7);check_export(r,vals,1e-10,err);c['exposure_rows']+=1
    eq(len(seen),len(ARMS)*6*len(scopes))
    return scores

def verify_events(tab,rec,src,structure,c):
    eq(len(tab),1);row=tab[0];changed=src['a_probabilities'][NATIVE.index('bank')]!=src['a_probabilities'][NATIVE.index('domain_direct')]
    first=lambda v:next((t for t in range(W,B) if v[t]),None)
    a=first(structure);b=first(changed.any(axis=1));ev=rec['policies']['domain_direct']
    vs=dict(first_structural_service=a,structural_service_censored=int(a is None),first_nonzero_issue=b,nonzero_censored=int(b is None),
        structural_service_issues=int(structure[W:].sum()),changed_issues=int(changed[W:].any(axis=1).sum()),changed_hours=int(changed[W:].sum()),
        scored_issues=B-W,native_openings=len(ev['openings']),native_first_services=len(ev['first_service']),native_closed_reviews=len(ev['reviews']),
        native_terminal_reviews=sum(r['terminal'] for r in ev['reviews']),native_structural_installs=sum(r['installed_role']=='T' for r in ev['reviews']),
        native_terminal_censored=sum(r['decision_role']=='censored' for r in ev['reviews']))
    eq(len(vs),len(row)-3);check_export(row,vs,0,{});c['original_service_trajectories']+=1

def check_stem(args):
    stem,meta,shapes,fields,samples=args;law,d=meta['law'],meta['delay'];counts=Counter();err=Counter();export_errors=Counter();summaries=[]
    readers={n:seed_groups(n+'.csv.gz',law,d) for n in ['seed_scores','seed_contrasts','issue_bounds','seed_exposure','seed_native_service']}
    aidx=NATIVE.index('bank');gidx=NATIVE.index('domain_direct')
    with np.load(OUT/meta['file'],allow_pickle=False) as z:
        archive={key:z[key] for key in z.files}
    eq(set(archive),set(meta['array_sha256']));eq(set(archive),set(shapes))
    for key,v in archive.items():
        eq(raw_hash(v),meta['array_sha256'][key]);eq(shapes[key],dict(shape=list(v.shape),dtype=v.dtype.str))
    with np.load(ORIG/(stem+'.npz'),allow_pickle=False) as z,gzip.open(ORIG/(stem+'.jsonl.gz'),'rt') as ef:
        for i,(seed,sample,line) in enumerate(zip(SEEDS,samples,ef,strict=True)):
            eq(seed,sample['seed'])
            # Reconstruct and authenticate every original issue before joining any evaluator value for this stream.
            source=[]
            for key in ('a_probabilities','probabilities','forecast_hash'):
                values=z[f'seed_{seed}_'+key];eq(raw_hash(values),sample['array_sha256'][key]);source.append(values[[aidx,gidx]])
            ps,pj=audit_issue(source,archive,i,fields,err,counts)
            src=add_source_arrays(z,seed,sample['array_sha256'])
            for m,pa,joint,hh in zip(NATIVE,src['a_probabilities'],src['probabilities'],src['forecast_hash']):
                for t in range(B):same(stamp('forecast',t,joint[t],pa[t]),hh[t]);counts['all_native_comparator_issues']+=1
            same(src['true_a'],src['a_probabilities'][NATIVE.index('truth')]);same(src['true_probabilities'],src['probabilities'][NATIVE.index('truth')])
            tabs={}
            for name,stream in readers.items():
                sid,tabs[name]=next(stream);eq(sid,seed,(name,stem))
            orig=json.loads(line);eq((orig['law'],orig['delay'],orig['seed']),(law,d,seed))
            state=z[f'seed_{seed}_residual_state_ids'];eq(raw_hash(state),sample['array_sha256']['residual_state_ids'])
            structure=np.asarray([bool(orig['residual_states'][n][0]) for n in state[6]])
            verify_events(tabs['seed_native_service'],orig,src,structure,counts)
            summary=verify_assessor(tabs,src,ps,pj,archive,i,structure,export_errors,counts)
            summaries.append(summary)
            del tabs,src,orig
    for stream in readers.values():eq(next(stream,None),None)
    return stem,dict(counts=counts,errors=err,export_errors=export_errors,summaries=summaries)

def estimate(vals):
    mu=float(np.mean(vals));sd=float(np.std(vals,ddof=1));delta=1.96*sd/len(vals)**.5
    return dict(mean=mu,sd=sd,low=mu-delta,high=mu+delta,wins=int((vals>1e-8).sum()),ties=int((abs(vals)<=1e-8).sum()),losses=int((vals< -1e-8).sum()))
def check_intervals(groups,err):
    seen=set();prices={};nrow=0
    for r in read_csv('paired_intervals.csv.gz'):
        stem=r['law']+'_d'+r['delay'];k=(r['policy'],r['reference'],r['frame'],r['window'],r['metric']);tag=(stem,*k)
        assert tag not in seen;seen.add(tag);m,ref,fr,win,metric=k;data=groups[stem]['summaries']
        vals=np.asarray([z[ref,fr,win][metric]-z[m,fr,win][metric] for z in data])
        targets=sum(z[m,fr,win]['n'] for z in data);estimate_row=estimate(vals)
        estimate_row.update(seeds=len(vals),n=targets,per_target=float(vals.sum()/targets) if metric in METRICS[:8] else None)
        check_export(r,estimate_row,1e-10,err);nrow+=1
        if fr=='held' and win=='full' and (m,ref) in [('casewise','uniform'),('common_subset','common_hour')] and metric in METRICS[:8]:
            report=prices.setdefault(stem,{}).setdefault('primary' if m=='casewise' else 'secondary',{})
            report[metric]=dict(**estimate_row,per_seed=vals.tolist())
    eq(nrow,len(groups)*len(PAIRS)*3*len(WINDOWS)*len(METRICS));return nrow,prices
def cpu_time():
    usage=[resource.getrusage(who) for who in (resource.RUSAGE_SELF,resource.RUSAGE_CHILDREN)]
    return sum(v.ru_utime+v.ru_stime for v in usage)
def main():
    p=argparse.ArgumentParser();p.add_argument('--workers',type=int,default=4);args=p.parse_args()
    first=time.monotonic();cpu=cpu_time()
    man=json.loads((OUT/'issuance.json').read_text());ctrl=json.loads((OUT/'controlled.json').read_text());ass=json.loads((OUT/'assessment.json').read_text())
    original=json.loads((ORIG/'controlled.json').read_text());freeze=json.loads((HERE/'freeze.json').read_text());hs=sha(HERE/'freeze.json')
    for name,checksum in freeze['sha256'].items():eq(sha(ROOT/name),checksum,name)
    eq(man['freeze_sha256'],hs);eq(man['source_manifest_sha256'],sha(ORIG/'controlled.json'));eq(ass['issuance_sha256'],sha(OUT/'issuance.json'))
    eq(ctrl['assessment_sha256'],sha(OUT/'assessment.json'));eq(man['status'],'ISSUED');eq(ass['status'],'PASS')
    eq(tuple(man['seeds']),SEEDS);eq(tuple(man['arms']),ARMS);eq(tuple(man['native']),NATIVE);eq(tuple(original['policies']),NATIVE)
    eq(tuple(man['source_modes']),('bank','domain_direct'));eq(set(man['stems']),{f'{l}_d{d}' for l,d in COHORT})
    for name,val in ass['assessed_exports'].items():eq(sha(OUT/name),val)
    tasks=[]
    for stem,meta in man['stems'].items():
        eq(sha(OUT/meta['file']),meta['sha256']);eq(sha(ORIG/(stem+'.npz')),meta['source_file_sha256'])
        eq(meta['source_file_sha256'],original['ledgers'][stem+'.npz']);eq(sha(ORIG/(stem+'.jsonl.gz')),original['event_ledgers'][stem+'.jsonl.gz'])
        tasks.append((stem,meta,man['arrays'],man['work_fields'],original['conditions'][stem]['seeds']))
    with ProcessPoolExecutor(max_workers=args.workers) as pool:data=dict(pool.map(check_stem,tasks))
    c=Counter();er=Counter();ee=Counter()
    for v in data.values():
        c.update(v['counts'])
        for dest,items in [(er,v['errors']),(ee,v['export_errors'])]:
            for name,e in items.items():dest[name]=max(dest[name],e)
    c['paired_interval_rows'],prices=check_intervals(data,ee)
    report=dict(status='PASS',streams=len(data)*len(SEEDS),freeze_sha256=hs,issuance_sha256=sha(OUT/'issuance.json'),assessment_sha256=sha(OUT/'assessment.json'),
        source_sha256=sha(Path(__file__)),oracle_sha256=sha(HERE/'transform_fixture.py'),counts=c,primary_secondary=prices,max_abs_numerical_error=er,max_abs_export_error=ee,
        method='Read-and-verify only. The independent interval/price oracle uses exact rational binary64 arithmetic for clipping and the products that prove common-weight feasibility and next-float infeasibility. Both labels are priced separately. All direct/joint forecast and detail/order commitments precede this verifier’s outcome joins. Frozen native model code is never called.',
        measurement=dict(workers=args.workers,wall_seconds=time.monotonic()-first,cpu_seconds=cpu_time()-cpu,peak_worker_rss_bytes=resource.getrusage(resource.RUSAGE_CHILDREN).ru_maxrss*(1 if sys.platform=='darwin' else 1024),
             scope='complete original cohort, original files, all assessments and exported paired estimates; wall/CPU exclude development fixtures and any earlier runs'))
    (HERE/'ledger_verification.json').write_text(json.dumps(report,allow_nan=False,indent=2)+'\n');print(report['counts'],report['measurement'])
if __name__=='__main__':main()
