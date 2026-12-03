"""Independently recover original prices and bound every estimator's convex optimality gap."""
import argparse
from collections import Counter
from concurrent.futures import ProcessPoolExecutor
import csv
from fractions import Fraction as F
import gzip
import hashlib
import importlib.util
import json
import math
from pathlib import Path
import resource
import sys
import time
import numpy as np
import allocator_oracle as opt
HERE=Path(__file__).resolve().parent;ROOT=HERE.parents[3];R26=HERE.parents[1]/'round_26/prototype';R25=HERE.parents[1]/'round_25/prototype/results';OUT=HERE/'results'
sys.path.insert(0,str(R26))
legacy=importlib.util.spec_from_file_location('archive_score_tools',R26/'check_ledgers.py');prior=importlib.util.module_from_spec(legacy);legacy.loader.exec_module(prior)
OLD=prior.ARMS;NATIVE=prior.NATIVE;NEW=('menu','allocator','oracle');BOUNDED=(*OLD,*NEW);ALL=(*NATIVE,*BOUNDED);prior.ALL=ALL
from allocator import allocate,oracle
B,N,W,K=216,64,24,6
def sha(p):return prior.sha(p)
def eq(a,b,label=''):assert a==b,(label,a,b)
def same(a,b,label=''):assert np.array_equal(a,b,equal_nan=True),label
def near(a,b,tag,err,tol):
    delta=float(np.max(np.abs(np.asarray(a)-np.asarray(b)),initial=0.));assert delta<=tol,(tag,delta,tol);err[tag]=max(err[tag],delta)
def packed(q,p,j):
    out=j.copy();m=q!=p
    out[m,0]=out[m,2]=.5*(1-p[m]);out[m,1]=out[m,3]=.5*p[m]
    return out
def extract(q,g,j,z,o,commit,t,fallback,c):
    for p in (q+q*np.expm1(-o),q-(1-q)*np.expm1(-z)):
        p[q==g]=q[q==g];pj=packed(q,p,j)
        if np.array_equal(commit,prior.stamp('forecast',t,pj,p)):c['forecasts_decoded_from_signed_prices']+=1;return p,pj
    p=fallback();pj=packed(q,p,j);same(commit,prior.stamp('forecast',t,pj,p),'fallback authenticates original');c['pinned_decoder_fallbacks']+=1
    return p,pj
def menu_preference(g,a,b):
    # With equal arrays or a score separation exceeding a conservative float error bound this is immediate.
    if np.array_equal(a,b):return 'casewise'
    diff=opt.price(a,g)-opt.price(b,g)
    if abs(diff)>3e-12:return 'casewise' if diff<0 else 'common_subset'
    terms=Counter()
    for (u,v,t),n in Counter(zip(map(F,a),map(F,b),map(F,g))).items():
        if u==v:continue
        for ratio,w in ((v/u,t),((1-v)/(1-u),1-t)):
            if ratio<1:terms[1/ratio]-=n*w
            else:terms[ratio]+=n*w
    low=high=F(0)
    for r,w in terms.items():
        l,h=opt.log_interval(r);low+=min(w*l,w*h);high+=max(w*l,w*h)
    assert low>0 or high<=0,('unresolved comparison',float(low),float(high))
    return 'common_subset' if low>0 else 'casewise'
def mask(p):return sum(1<<int(i) for i in np.argsort(-p,kind='stable')[:K])
def read_arch(directory,meta):
    file=directory/meta['file'];eq(sha(file),meta['sha256'])
    with np.load(file,allow_pickle=False) as fp:arr={n:fp[n] for n in fp.files}
    eq(set(arr),set(meta['array_sha256']));eq(set(arr),set(meta['arrays']))
    for key,v in arr.items():
        eq(prior.raw_hash(v),meta['array_sha256'][key],key);eq(meta['arrays'][key],dict(shape=list(v.shape),dtype=v.dtype.str),key)
    return arr
def flatten(d,pre=''):
    result={}
    for k,v in d.items():
        label=pre+k
        if isinstance(v,dict):result.update(flatten(v,label+'/'))
        elif isinstance(v,(int,bool)):result[label]=int(v)
    return result
def archive_forecasts(q,g,j,theta,old,issued,ora,si,fields,c,err):
    prices=np.empty((len(BOUNDED),B,N));joint=np.empty((len(BOUNDED),B,N,4));diffs=np.empty((len(BOUNDED),2,B,N))
    for t in range(B):
        b=q[t];gg=g[t];jj=j[t];changed=b!=gg
        for i,mode in enumerate(OLD):
            ix=si,i,t;z=old['excess_zero'][ix];o=old['excess_one'][ix];digest=old['forecast_hash'][ix];same(digest,issued['prior_hash'][ix])
            def restore():
                # The returned effective weight is tied to the as-issued float.
                return np.array([float(F(a)+F(w)*(F(v)-F(a))) for a,v,w in zip(b,gg,old['effective_weights'][ix])])
            p,pj=extract(b,gg,jj,z,o,digest,t,restore,c);prices[i,t]=p;joint[i,t]=pj;diffs[i,:,t]=[z,o]
            eq(mask(p),int(issued['schedule_mask'][si,i,t]));c['inherited_bounded_issues']+=1
        case,sub=prices[1,t],prices[3,t];selected=menu_preference(gg,case,sub);menu=case if selected=='casewise' else sub
        for mi,m in enumerate(NEW):
            data=issued if mi<2 else ora;ix=si,mi if mi<2 else 0,t;z=data['excess_zero'][ix];o=data['excess_one'][ix];receipt=json.loads(str(data['certificate_json'][ix]));work=json.loads(str(data['work_json'][ix]));val=gg if mi<2 else theta[t]
            recover=lambda:(menu if m=='menu' else allocate(b,gg,joint=jj).a_probabilities if m=='allocator' else oracle(b,gg,val,joint=jj).a_probabilities)
            p,pj=extract(b,gg,jj,z,o,data['forecast_hash'][ix],t,recover,c);prices[4+mi,t]=p;joint[4+mi,t]=pj;diffs[4+mi,:,t]=[z,o]
            lo,one=opt.both_losses(b,p);near(z,lo,'signed_binary_cost',err,3e-14);near(o,one,'signed_binary_cost',err,3e-14)
            worst=np.maximum(z,o);native_order=data['worst_order'][ix];path=str(data['path'][ix])
            if m=='menu':
                same(p,menu);eq(str(data['menu_choice'][ix]),selected);c['menu_'+selected]+=1
                exact=[opt.row_exact(float(a),float(v),float(v),float(u))[0] for a,v,u in zip(b,gg,p)]
                order=sorted(range(N),key=lambda n:-exact[n]);assert math.prod((exact[n] for n in order[:K]),start=F(1))<=opt.Q**K
            else:
                gap,order=opt.check(b,gg,val,p,K,receipt['dual_lambda']);assert gap<2e-8,(m,t,path,gap)
                err[m+'_independent_global_gap_upper']=max(err[m+'_independent_global_gap_upper'],gap)
                tag=m+'_'+path
                err[tag+'_global_gap_upper']=max(err[tag+'_global_gap_upper'],gap)
                # Every cross-entropy coordinate is at least 1-strongly convex on [min(q,g),max(q,g)].
                # The top-K bound is a maximum of convex functions of p, hence the constrained set is convex.
                # This gives a rigorous Euclidean point-distance bound to the unique continuous optimizer.
                err[tag+'_point_l2_upper']=max(err[tag+'_point_l2_upper'],math.nextafter(math.sqrt(2*gap),math.inf) if gap else 0.)
                near(z,lo,tag+'_label_cost_error',err,3e-14);near(o,one,tag+'_label_cost_error',err,3e-14)
                assert receipt['gap_bound']>=0 and receipt['tolerance_met'] and receipt['gap_bound']<=receipt['gap_target']
                assert float(data['gap_bound'][ix])==receipt['gap_bound']
                assert receipt['lower_bound']<=opt.price(p,val)+4e-13 and receipt['repair_objective_cost']>=0
                feasible=prices[4,t] if mi==1 else prices[5,t]
                advantage=opt.price(feasible,val)-opt.price(p,val)
                assert advantage>=-2e-8
                err[m+'_reported_gap_upper']=max(err[m+'_reported_gap_upper'],receipt['gap_bound'])
                c[m+'_proofs']+=1;c[m+'_'+path]+=1;c[m+'_repaired']+=int(bool(receipt['repair_steps']))
                c[m+'_fallback']+=int(bool(receipt.get('fallback_reason')))
            same(native_order,order);sched=mask(p);eq(sched,int(data['schedule_mask'][si,4+mi if mi<2 else 0,t]))
            schedule=np.array([sched],'<u8');same(data['schedule_hash'][ix],prior.stamp('schedule',t,schedule))
            same(data['detail_hash'][ix],prior.stamp('allocation',t,z,o,worst,np.asarray(order,'u1'),schedule,
                     np.frombuffer((str(data['certificate_json'][ix])+'\0'+str(data['work_json'][ix])).encode(),np.uint8)))
            near(data['objective'][ix],opt.price(p,val),'absolute_objective',err,2e-13)
            near(data['source_predicted_gain'][ix],opt.price(b,gg)-opt.price(p,gg),'predicted_gain',err,2e-13)
            for key,expected in [('k',K),('native_changed',changed.sum()),('retained_full',(changed&(p==gg)).sum()),('retained_none',(changed&(p==b)).sum()),
                ('retained_partial',((p!=b)&(p!=gg)).sum()),('diff_menu_exact',(p!=menu).sum()),('diff_casewise_exact',(p!=case).sum()),('diff_menu_1e12',(abs(p-menu)>1e-12).sum()),('diff_casewise_1e12',(abs(p-case)>1e-12).sum())]:
                eq(int(data[key][ix]),int(expected),key)
            for key,expected in [('top_k_cost',math.fsum(worst[n] for n in order[:K])),('max_cost',float(max(worst))),('total_cost',math.fsum(worst))]:
                near(float(data[key][ix]),expected,key,err,3e-14)
            names=fields[0 if mi<2 else 1];wd=flatten(work)
            same(data['work'][ix],[wd.get(k,0) for k in names]);c['new_issue_receipts']+=1
    return prices,joint,diffs

def table_rows(name):
    with gzip.open(OUT/(name+'.csv.gz'),'rt',newline='') as src:yield from csv.DictReader(src)
def by_seed(name,law,d):
    from itertools import groupby
    for (ll,dd,ss),records in groupby(table_rows(name),lambda r:(r['law'],int(r['delay']),int(r['seed']))):
        if (ll,dd)==(law,d):yield ss,list(records)
def check_values(orig,expect,err,tol=1e-10):
    for k,z in expect.items():
        if z is None:eq(orig[k],'',k)
        elif isinstance(z,(int,np.integer)):eq(int(orig[k]),int(z),k)
        else:
            delta=abs(float(orig[k])-z);assert delta<=tol,(k,delta,float(orig[k]),z);err[k]=max(err[k],delta)
def audit_prices(tabs,src,newp,newj,diffs,c,e):
    scalar=np.concatenate((src['a_probabilities'],newp));joint=np.concatenate((src['probabilities'],newj));y=src['labels'][...,0].astype(bool)
    theta=src['true_a'];held=src['assessment_mask'];q=src['a_probabilities'][NATIVE.index('bank')];g=src['a_probabilities'][NATIVE.index('domain_direct')]
    scopes=prior.scope_masks(held);scores=prior.score_all(scalar,joint,src['labels'],held,theta,src['true_probabilities'])
    for row in tabs['seed_scores']:
        nm,fr,win=row['policy'],row['frame'],row['window'];v=scores[nm,fr,win].copy()
        use=scopes[fr,win];p=scalar[ALL.index(nm)];n=v['n'];ys=y[use];tr=theta[use];pa=p[use]
        v.update(expected_one_n=float(tr.sum()),expected_zero_n=float((1-tr).sum()),predicted_one_n=float(pa.sum()),predicted_zero_n=float((1-pa).sum()),
            sum_predicted=float(pa.sum()),sum_true=float(tr.sum()),sum_predicted_on_zero=float(pa[~ys].sum()),sum_predicted_on_one=float(pa[ys].sum()),
            brier_sum=v['brier']*n,expected_brier_sum=v['expected_brier']*n,sum_abs_true=v['absolute_probability_error']*n)
        assert set(row)-set(v)=={'law','seed','delay','frame','window','policy'}
        check_values(row,{k:x for k,x in v.items() if k in row},e);c['absolute_score_rows']+=1
    eq(len(tabs['seed_scores']),len(ALL)*len(scopes))
    loss={};exp={}
    for i,m in enumerate(ALL):
        loss[m],_,_,exp[m],_,_=prior.bin_cost(scalar[i],theta,y)
    for row in tabs['seed_contrasts']:
        nm,ref,fr,win=(row[k] for k in ('policy','reference','frame','window'));s=scores[nm,fr,win];r=scores[ref,fr,win]
        v={k:r[k]-s[k] for k in prior.METRICS};v.update(n=s['n'],zero_n=s['zero_n'],one_n=s['one_n'])
        h=scopes[fr,win];delta=loss[ref]-loss[nm];ed=exp[ref]-exp[nm]
        for name,val,select in [('gain_sd',delta,h),('zero_gain_sd',delta,h&~y),('one_gain_sd',delta,h&y),('expected_gain_sd',ed,h)]:
            if name in row:v[name]=float(val[select].std()) if select.any() else None
        check_values(row,v,e);c['contrast_rows']+=1
    eq(len(tabs['seed_contrasts']),77*len(scopes))
    for row in tabs['issue_bounds']:
        m=row['policy'];t=int(row['issue']);i=BOUNDED.index(m);z,o=diffs[i,:,t];w=np.maximum(z,o);h=held[t];n=int(h.sum());ys=y[t];rate=newp[i,t]
        base=prior.bound_row(q[t],g[t],rate,ys,theta[t],h,z,o)
        vals={k:x for k,x in base.items() if k in row}
        vals.update({'any_'+str(s)+'_bound':math.fsum(sorted(w,reverse=True)[:s]) for s in range(K)})
        check_values(row,vals,e,1e-11);c['original_held_envelopes']+=1
    eq(len(tabs['issue_bounds']),len(BOUNDED)*(B-W))
    ranking=np.argsort(-scalar,axis=-1,kind='stable')[:,:,:K];membership=np.zeros((len(ALL),B,N),bool)
    np.put_along_axis(membership,ranking,True,axis=-1)
    menu_id=ALL.index('menu');alloc_id=ALL.index('allocator');zm,om=diffs[4];za,oa=diffs[5];z=zm-za;o=om-oa;point=np.minimum(z,o);upper=np.maximum(z,o)
    totals={}
    for row in tabs['schedules']:
        m=row['policy'];t=int(row['issue']);mi=ALL.index(m);sel=membership[mi,t];menu=membership[menu_id,t];a=sel&~menu;r=menu&~sel
        h=sel&held[t];u=sel&~held[t];bits=y[t];bank=loss['bank'][t];lm=loss['menu'][t];la=loss['allocator'][t];obs=int((a&held[t]&bits).sum()-(r&held[t]&bits).sum())
        ids=ranking[mi,t];eq(row['schedule_mask'],f'{sum(1<<int(i) for i in ids):016x}')
        diff=float((lm[h]-la[h]).sum())
        v=dict(full_hits=int((sel&bits).sum()),held_hits=int((h&bits).sum()),held_n=int(h.sum()),unmeasured_n=int(u.sum()),
            overlap_menu_n=int((sel&menu).sum()),expected_hits=float(theta[t,sel].sum()),held_expected_hits=float(theta[t,h].sum()),
            hit_diff_low=obs-int((r&~held[t]).sum()),hit_diff_high=obs+int((a&~held[t]).sum()),
            full_hit_diff_vs_menu=int((sel&bits).sum()-(menu&bits).sum()),held_hit_diff_vs_menu=obs,own_full_loss=float(loss[m][t,sel].sum()),
            menu_full_loss=float(lm[sel].sum()),allocator_full_loss=float(la[sel].sum()),bank_full_loss=float(bank[sel].sum()),
            menu_held_loss=float(lm[h].sum()),allocator_held_loss=float(la[h].sum()),bank_held_loss=float(bank[h].sum()),
            menu_minus_allocator_full=float((lm[sel]-la[sel]).sum()),menu_minus_allocator_held=diff,
            menu_minus_allocator_completion_low=diff+float(point[t,u].sum()),menu_minus_allocator_completion_high=diff+float(upper[t,u].sum()),
            menu_held_bound=float(np.maximum(zm[t,h],om[t,h]).sum()),allocator_held_bound=float(np.maximum(za[t,h],oa[t,h]).sum()),
            menu_set_bound=float(np.maximum(zm[t,sel],om[t,sel]).sum()),allocator_set_bound=float(np.maximum(za[t,sel],oa[t,sel]).sum()))
        v.update(k=K,different_from_menu=int(not np.array_equal(sel,menu)),different_from_allocator=int(not np.array_equal(sel,membership[alloc_id,t])),
                 hits_low=v['held_hits'],hits_high=v['held_hits']+v['unmeasured_n'],alone_added_n=int(a.sum()),alone_removed_n=int(r.sum()),added_unknown_n=int((a&~held[t]).sum()),removed_unknown_n=int((r&~held[t]).sum()),
                 expected_hit_diff_vs_menu=float(theta[t,a].sum()-theta[t,r].sum()),own_held_loss=float(loss[m][t,h].sum()),oracle_full_loss=float(loss['oracle'][t,sel].sum()),
                 menu_expected_loss=float(exp['menu'][t,sel].sum()),allocator_expected_loss=float(exp['allocator'][t,sel].sum()))
        assert set(row)-set(v)=={'law','delay','seed','issue','policy','schedule_mask'}
        check_values(row,v,e,1e-11);c['same_set_and_different_schedule_rows']+=1
        for win,(lo_t,hi_t) in prior.WINDOWS.items():
            if lo_t<=t<hi_t:
                wv=totals.setdefault((m,win),Counter());wv.update(v);wv['issues']+=1
    eq(len(tabs['schedules']),len(ALL)*(B-W))
    seen=set()
    for r in tabs['seed_schedules']:
        key=r['policy'],r['window'];assert key not in seen;seen.add(key)
        v=totals[key];assert set(r)-set(v)=={'law','seed','delay','policy','window'}
        check_values(r,v,e,1e-10);c['pooled_schedule_rows']+=1
    eq(seen,set(totals))
    changed=q!=g;raw=loss['bank']-loss['domain_direct'];rawex=exp['bank']-exp['domain_direct']
    for r in tabs['seed_exposure']:
        m,fr,win,cat=(r[k] for k in ('policy','frame','window','category'));i=BOUNDED.index(m);p=newp[i]
        cats={'all_native':np.ones_like(changed),'changed_native':changed,'unchanged_native':~changed,
              'retained_full':changed&(p==g),'retained_none':changed&(p==q),'retained_partial':(p!=q)&(p!=g)}
        h=scopes[fr,win]&cats[cat];s0=diffs[i,0];s1=diffs[i,1];bits=y[h];P=lambda x:float(x[h].sum())
        ag=loss['bank']-loss[m];eg=exp['bank']-exp[m];rnum=P(raw);den=P(rawex);mg=P(loss['menu']-loss[m]);em=P(exp['menu']-exp[m])
        v=dict(n=int(h.sum()),one_n=int(bits.sum()),zero_n=int((~bits).sum()),gain_vs_bank=P(ag),raw_gain=rnum,
               gain_vs_grown=P(ag)-rnum,gain_vs_menu=mg,expected_gain=P(eg),raw_expected_gain=den,expected_gain_vs_grown=P(eg)-den,
               expected_gain_vs_menu=em,expected_oracle_minus_served_gain=P(exp[m]-exp['oracle']),gain_fraction_of_raw=P(ag)/rnum if rnum else None,
               increment_fraction_of_raw=mg/rnum if rnum else None,expected_fraction_of_raw=P(eg)/den if den else None,expected_increment_fraction_of_raw=em/den if den else None,
               zero_gain=float(ag[h&~y].sum()),one_gain=float(ag[h&y].sum()),expected_zero_gain=-P((1-theta)*s0),expected_one_gain=-P(theta*s1),
               raw_movement=P(abs(q-g)),issued_movement=P(abs(q-p)),max_harm=P(np.maximum(s0,s1)),best_excess=P(np.minimum(s0,s1)),
               helped_n=int((h&(ag>0)).sum()),harmed_n=int((h&(ag<0)).sum()))
        assert set(r)-set(v)=={'law','seed','delay','policy','window','frame','category'}
        check_values(r,v,e,1e-10);c['seed_exposure_rows']+=1
    eq(len(tabs['seed_exposure']),len(BOUNDED)*6*len(scopes))
    return scores

def run_stem(args):
    stem,meta,om,oldm,srcmeta=args;law=meta['law'];d=meta['delay'];c=Counter();err=Counter();ee=Counter();summaries=[]
    dep=read_arch(OUT,meta);oracle_records=read_arch(OUT,om)
    with np.load(R26/'results'/oldm['file']) as f:
        old={k:f[k] for k in ('forecast_hash','source_hash','effective_weights','excess_zero','excess_one')}
    tabs={n:by_seed(n,law,d) for n in ('seed_scores','seed_contrasts','schedules','issue_bounds','seed_schedules','seed_exposure')}
    with np.load(R25/srcmeta['archive']) as raw:
        for si,seed in enumerate(prior.SEEDS):
            checksum=srcmeta['seeds'][si]['array_sha256'];src=prior.add_source_arrays(raw,seed,checksum)
            native=src['a_probabilities'];jj=src['probabilities'];hs=src['forecast_hash']
            for i in range(len(NATIVE)):
                for t in range(B):same(hs[i,t],prior.stamp('forecast',t,jj[i,t],native[i,t]));c['original_native_issues']+=1
            same(hs[[NATIVE.index('bank'),NATIVE.index('domain_direct')]],dep['source_hash'][si]);same(old['source_hash'][si],dep['source_hash'][si])
            newjidx=NATIVE.index('bank');gidx=NATIVE.index('domain_direct')
            pp,pj,dc=archive_forecasts(native[newjidx],native[gidx],jj[newjidx],src['true_a'],old,dep,oracle_records,si,(meta['work_fields'],om['work_fields']),c,err)
            tables={}
            for name,gen in tabs.items():
                sid,tables[name]=next(gen);eq(sid,seed)
            summaries.append(audit_prices(tables,src,pp,pj,dc,c,ee))
    for name,gen in tabs.items():eq(next(gen,None),None)
    return (stem,dict(summaries=summaries,counts=c,numeric=err,prices=ee))

def paired(groups,errors):
    prices={};count=0;seen=set()
    for r in table_rows('paired_intervals'):
        stem=r['law']+'_d'+r['delay'];m,ref,metric,fr,w=(r[k] for k in ('policy','reference','metric','frame','window'));key=(stem,m,ref,metric,fr,w);assert key not in seen;seen.add(key)
        g=groups[stem]['summaries'];v=np.array([rr[ref,fr,w][metric]-rr[m,fr,w][metric] for rr in g]);n=sum(rr[m,fr,w]['n'] for rr in g)
        summary=prior.estimate(v);summary.update(n=n,seeds=len(g),per_target=float(v.sum()/n) if metric in prior.METRICS[:8] else None)
        check_values(r,summary,errors);count+=1
        if fr=='held' and w=='full' and (m,ref) in [('allocator','menu'),('oracle','allocator'),('allocator','bank'),('menu','bank'),('allocator','domain_direct')] and metric in prior.METRICS[:8]:
            prices.setdefault(stem,{}).setdefault(ref+'_minus_'+m,{})[metric]=dict(**summary,per_seed=v.tolist())
    eq(count,len(groups)*77*3*len(prior.WINDOWS)*len(prior.METRICS));return prices,count
def main():
    p=argparse.ArgumentParser();p.add_argument('--workers',type=int,default=4);args=p.parse_args();tic=time.monotonic();cpu=prior.cpu_time()
    m=json.loads((OUT/'issuance.json').read_text());a=json.loads((OUT/'assessment.json').read_text());ctrl=json.loads((OUT/'controlled.json').read_text());freeze=json.loads((HERE/'freeze.json').read_text())
    for name,h in freeze['sha256'].items():eq(sha(ROOT/name),h)
    old=json.loads((R26/'results/issuance.json').read_text());raw=json.loads((R25/'controlled.json').read_text())
    eq(m['freeze_sha256'],sha(HERE/'freeze.json'));eq(m['prior_issuance_sha256'],sha(R26/'results/issuance.json'));eq(a['issuance_sha256'],sha(OUT/'issuance.json'));eq(ctrl['assessment_sha256'],sha(OUT/'assessment.json'))
    eq(m['status'],'ISSUED');eq(a['status'],'PASS');eq(set(m['stems']),{f'{l}_d{d}' for l,d in prior.COHORT})
    eq(tuple(m['native']),NATIVE);eq(tuple(a['policies']),ALL);eq(tuple(m['seeds']),prior.SEEDS)
    for name,h in a['assessed_exports'].items():eq(sha(OUT/name),h)
    jobs=[]
    for stem,meta in m['stems'].items():
        sr=raw['conditions'][stem];r=old['stems'][stem];eq(sha(R25/sr['archive']),meta['source_file_sha256']);eq(sha(R26/'results'/r['file']),meta['prior_file_sha256'])
        jobs.append((stem,meta,a['oracle'][stem],r,sr))
    with ProcessPoolExecutor(max_workers=args.workers) as pool:groups=dict(pool.map(run_stem,jobs))
    counts=Counter();err=Counter();prices=Counter()
    for group in groups.values():
        counts.update(group['counts'])
        for sink,src in [(err,group['numeric']),(prices,group['prices'])]:
            for k,v in src.items():sink[k]=max(sink[k],v)
    signed,counts['paired_intervals']=paired(groups,prices)
    report=dict(status='PASS',streams=len(prior.SEEDS)*len(groups),counts=counts,maximum_numerical=err,maximum_assessor_price=prices,full_held=signed,
        source_sha256=sha(Path(__file__)),oracle_sha256=sha(HERE/'allocator_oracle.py'),original_sha256=sha(OUT/'controlled.json'),freeze_sha256=sha(HERE/'freeze.json'),
        method='Every allocation and oracle point is decoded and authenticated, then independently certified in adverse-risk coordinates with feasible dual multipliers, exact rational top-K products, and outward high-precision log intervals. The same-set and scheduling comparisons are checked on original row IDs. Pinned native families may reconstruct an ambiguous signed-price inverse only after checking its forecast commitment.',
        timing=dict(workers=args.workers,wall_seconds=time.monotonic()-tic,cpu_seconds=prior.cpu_time()-cpu,max_worker_rss_bytes=resource.getrusage(resource.RUSAGE_CHILDREN).ru_maxrss*(1 if sys.platform=='darwin' else 1024)))
    (HERE/'ledger_verification.json').write_text(json.dumps(report,indent=2,allow_nan=False)+'\n');print(counts,err,report['timing'])
if __name__=='__main__':main()
