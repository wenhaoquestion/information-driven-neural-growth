"""Independent hybrid reconstruction, present/future attribution and full original all-cutoff verification."""
from collections import Counter,defaultdict
import argparse
import csv
import gzip
import hashlib
import itertools
import json
import math
from pathlib import Path
import resource
import sys
import subprocess
import time
import numpy as np
import literal_replay as v
HERE=v.HERE;OUT=HERE/'results';ROOT=HERE.parents[3];SOURCE=v.OLD/'results';W=24;T=192;B=W+T
NATIVE={'unguarded':6,'guarded':7};DELAYS=(2,1);M=v.METRICS
CASES=(('common_subgroup',2),('common_subgroup',1),('persistent',2),('stationary',2))
WINDOWS={'full':(24,216),'stable':(24,56),'changed':(56,216),'phase_one':(56,120),'phase_two':(120,216),'early_phase_one':(56,72),'early_phase_two':(120,136),'transient_after':(72,216)}
def sha(p):
    with p.open('rb') as f:return hashlib.file_digest(f,'sha256').hexdigest()
def eq(x,y,tag=''):assert x==y,(tag,x,y)
def near(x,y,tag,err,tol=2e-8):
    a,b=np.asarray(x,float),np.asarray(y,float);eq(a.shape,b.shape,tag)
    delta=float(np.max(np.abs(a-b),initial=0.));assert math.isfinite(delta) and delta<=tol,(tag,delta,tol)
    err[tag]=max(err[tag],delta)
def tree(t):return tuple(tree(vv) if isinstance(vv,(list,tuple)) else vv for vv in t)
def truth(vv):return vv in ('True','true','1',1,True)
def key(row):return row['law'],int(row['seed']),int(row['delay']),row['order']
def rows(p):
    op=gzip.open if p.suffix=='.gz' else open
    with op(p,'rt',newline='') as f:yield from csv.DictReader(f)
def by_key(path):return itertools.groupby(rows(OUT/path),key)
def perf():
    r=resource.getrusage(resource.RUSAGE_SELF);return (time.perf_counter(),r.ru_utime,r.ru_stime,r.ru_maxrss)
def elapsed(start):
    end=perf();return dict(wall_seconds=end[0]-start[0],user_cpu_seconds=end[1]-start[1],system_cpu_seconds=end[2]-start[2],
                           process_high_water_rss_bytes=int(end[3] if sys.platform=='darwin' else end[3]*1024))
def load(z,seed,delay):
    a=lambda k:z[f'seed_{seed}_{k}'];ci=DELAYS.index(delay)
    masks=a('feature_masks');x=((masks[...,None]>>np.arange(12))&1).astype(np.uint8)
    tape=v.Tape(a('bases'),a('base_a'),x,a('released_labels'),a('labels')[...,0],a('assessment_mask'),a('true_a'),W)
    ns=[NATIVE[v.G],NATIVE[v.U]];aa=a('a_probabilities')[ci,ns,W:];qq=a('probabilities')[ci,ns,W:]
    hh=a('forecast_hash')[ci,ns,W:];trees=a('tree_ids')[ci,ns,W:]
    return tape,{m:dict(a=aa[j],q=qq[j],hash=[bytes(x).hex() for x in hh[j]],ids=trees[j]) for j,m in enumerate((v.G,v.U))}
def predict(tape,t,tr):
    x=tape.x[t];m=tape.m[t];q=tape.q[t];ks=np.empty(len(m),np.int32)
    def assign(node,idx):
        if node[0]==0:ks[idx]=node[1];return
        on=x[idx,node[1]]==1;assign(node[2],idx[~on]);assign(node[3],idx[on])
    assign(tr,np.arange(len(x)));grid=np.asarray([-1.5,-1.,-.5,-.25,-.125,0.,.125,.25,.5,1.,1.5])
    alpha=m.copy();n=ks!=5;tilted=m[n]*np.exp(grid[ks[n]]);alpha[n]=tilted/((1.-m[n])+tilted)
    joint=q.copy();n=(q[:,1]+q[:,3])!=alpha
    if n.any():
        u=q[n];a=alpha[n];zero=u[:,0]+u[:,2];one=u[:,1]+u[:,3]
        for j in range(4):joint[n,j]=(a if j%2 else 1-a)*(u[:,j]/(one if j%2 else zero))
    return alpha,joint

def original(tape,native,raw,d,errors):
    cat=list(map(tree,raw['tree_catalog']));out={}
    for mode,data in native.items():
        rec=raw['clocks'][str(d)]['policies'][mode];ranks={r['block_id']:{k:v for k,v in r.items() if k!='history_sha256'} for r in rec['rankings']}
        operating=[cat[i] for i in data['ids']];hh=[];ss=[];prices=[]
        for j,(av,qv,tr) in enumerate(zip(data['a'],data['q'],operating,strict=True)):
            t=j+W;p,q=predict(tape,t,tr);assert np.array_equal(p,av) and np.array_equal(q,qv),(mode,t)
            hh.append(v.forecast_hash(t,q,p));ss.append(v.search_hash(t,ranks.get(t)));prices.append(v.evaluate(p,tape,t))
        eq(hh,data['hash']);out[mode]=dict(h=hh,s=ss,tree=operating,loss=np.array(prices),reviews={r['release_before_issue']:r for r in rec['reviews'] if not r['terminal']},
                                             terminal=[r for r in rec['reviews'] if r['terminal']])
    return out

def representative(tape,d,order,transitions,orig,errors,c):
    from literal_case import digest_trees
    doc=json.loads((HERE/'literal_representative.json').read_text());records=doc['orders'][order]
    eq(len(records),T)
    for k,(actual,row) in enumerate(zip(records,transitions,strict=True),1):
        eq(actual['k'],k);eq(actual['hybrid_sha256'],row['hybrid_sha256']);eq(actual['hybrid_search_sha256'],row['hybrid_search_sha256'])
        eq(actual['served_tree_sha256'],digest_trees(row['_tree']))
        literal=np.zeros((T,len(M)))
        for t,values in actual['held_and_expected_deltas'].items():literal[int(t)-W]=values
        near(literal,row['_delta'],'representative_per_issue_all_class_gains',errors)
    c['literal_complete_trajectories']+=T+1;c['literal_scored_issues']+=(T+1)*T
def closure(r0):
    rr=(r0 or {}).get('review')
    if rr is None:return None
    return rr['origin'],rr['edit'],rr['decision_role'],tree(rr['post_tree']),bool(rr['installed']),rr['reason']

def expected_role(rev,which):
    if rev is None:return None
    if rev['edit']!='split':return rev['decision_role']
    return rev['dispositions'][which]

def scope_values(rows,scope):
    return [float(rows[scope+'_'+m+'_gain']) for m in M]

def audit_order(tape,orig,path,switches,horizons,seedrow,terminal,work,errors,c):
    law,seed,d,order=key(path);prefix,after=v.ORDERS[order];sign=1 if order=='G_prefix' else -1
    h=list(orig[after]['h']);sh=list(orig[after]['s']);trees=list(orig[after]['tree']);loss=orig[after]['loss'].copy();cache={}
    changes=np.zeros((T,T,len(M)));claimed=np.zeros(T,bool);prior_releases=[closure(r0) for r0 in path['_other_native']['releases']]
    live=path['native']
    eq(live['issue_hashes'],orig[prefix]['h']);eq(live['search_hashes'],orig[prefix]['s']);eq(list(map(tree,live['trees'])),orig[prefix]['tree'])
    eq(path['baseline_sha256'],v.path_hash(h));eq(live['path_sha256'],v.path_hash(orig[prefix]['h']));eq(path['baseline_search_sha256'],v.path_hash(sh))
    eq(len(terminal),d)
    for row in terminal:
        eq(int(row['future_issues']),0);eq(float(row['held_gain']),0.);eq(int(row['installed']),0)
        e=next((sr for sr in orig[prefix]['terminal'] if sr['block_id']==int(row['release_origin'])),None)
        eq(row['review_origin'],'' if e is None else str(e['origin']))
        if e and e['edit']=='split':eq((row['g_role'],row['u_role']),(expected_role(e,v.G),expected_role(e,v.U)))
    hby=defaultdict(list)
    for row in horizons:hby[int(row['switch_issue'])].append(row)
    keep=(law,seed,d)==('common_subgroup',92200,2)
    for j,(sw,sr) in enumerate(zip(path['switches'],switches,strict=True)):
        t=W+j;eq((sw['issue_id'],sw['k'],int(sr['switch_issue'])),(t,j+1,t));ev=orig[prefix]['reviews'].get(t)
        eq(closure(sw['release']),closure(live['releases'][j]));eq(sr['review_origin'],'' if ev is None else str(ev['origin']))
        gt=tree(sw['g_tree']);ut=tree(sw['u_tree']);actual=gt!=ut
        eq(actual,sw['changed']);eq(actual,sw['g_state_sha256']!=sw['u_state_sha256']);eq(truth(sr['changed']),actual)
        eq(tree(json.loads(sr['guarded_tree'])),gt);eq(tree(json.loads(sr['unguarded_tree'])),ut)
        if ev and ev['edit']=='split':
            dispositions=ev['dispositions'];roles=(dispositions[v.G],dispositions[v.U])
            eq((sr['g_role'],sr['u_role']),roles)
            dtr={'I':ev['incumbent_tree'],'P':ev['parent_tree'],'T':ev['nominee_tree']}
            eq((gt,ut),tuple(tree(dtr[z]) for z in roles))
            for name in ('gain_ti','gain_tp','gain_pi'):near(float(sr[name]),ev[name],'original_split_closure',errors,1e-12)
        else:assert not actual
        before_h=h.copy();before_s=sh.copy();before_tree=trees.copy();before_loss=loss.copy();change_close=[]
        if actual:
            claimed[j]=True
            eq(len(sw['suffix_issue_hashes']),T-j);eq(len(sw['suffix_trees']),T-j);eq(len(sw['suffix_search_hashes']),T-j)
            for i,tr0 in enumerate(sw['suffix_trees'],j):
                tr=tree(tr0);target=W+i
                if (i,tr) not in cache:
                    ap,qq=predict(tape,target,tr);cache[i,tr]=(v.forecast_hash(target,qq,ap),v.evaluate(ap,tape,target))
                h[i],loss[i]=cache[i,tr];trees[i]=tr;sh[i]=sw['suffix_search_hashes'][i-j]
                eq(h[i],sw['suffix_issue_hashes'][i-j]);cl=closure(sw['release'] if i==j else sw['suffix_releases'][i-j])
                change_close.append(cl!=prior_releases[i]);prior_releases[i]=cl
            eq(trees[j],orig[prefix]['tree'][j]);c['reconstructed_suffix_issues']+=T-j
        eq(h[:j+1],orig[prefix]['h'][:j+1]);eq(sh[:j+1],orig[prefix]['s'][:j+1])
        eq(v.path_hash(h),sw['hybrid_sha256']);eq(v.path_hash(sh),sw['hybrid_search_sha256'])
        eq((sr['hybrid_sha256'],sr['hybrid_search_sha256']),(sw['hybrid_sha256'],sw['hybrid_search_sha256']))
        delta=sign*(before_loss-loss);changes[j]=delta;assert not np.any(delta[:j]);eq(len(hby.get(t,())),T-j if actual else 0)
        for i,rec in enumerate(hby.get(t,()),j):
            target=W+i;eq((int(rec['target_issue']),int(rec['horizon'])),(target,i-j+1))
            near([float(rec[m+'_gain']) for m in M],delta[i],'original_tree_case_prices_by_horizon',errors,3e-12)
            actual_flags=(h[i]!=before_h[i],sh[i]!=before_s[i],trees[i]!=before_tree[i],change_close[i-j])
            eq(tuple(truth(rec['changed_'+k]) for k in ('forecast','search','tree','disposition')),actual_flags)
            held=tape.held[target];y=tape.y[target]
            eq((int(rec['held_n']),int(rec['held_zero_n']),int(rec['held_one_n'])),(int(held.sum()),int((held&(y==0)).sum()),int((held&(y==1)).sum())))
        for nam,vec in [('first3',delta[j:j+3].sum(axis=0)),('later',delta[j+3:].sum(axis=0)),('total',delta.sum(axis=0))]:near(scope_values(sr,nam),vec,'switch_'+nam,errors)
        for nm,vals in [('forecasts',[h[i]!=before_h[i] for i in range(j,T)]),('searches',[sh[i]!=before_s[i] for i in range(j,T)]),
                        ('trees',[trees[i]!=before_tree[i] for i in range(j,T)]),('dispositions',change_close)]:
            eq(int(sr['changed_'+nm]),sum(vals))
        if keep:sw['_delta']=delta;sw['_tree']=trees.copy()
    eq(len(switches),T);eq(h,orig[prefix]['h']);eq(sh,orig[prefix]['s']);eq(trees,orig[prefix]['tree'])
    endpoints=orig[v.U]['loss']-orig[v.G]['loss'];near(changes.sum(axis=0),endpoints,'target_telescope',errors,2e-11)
    near(np.asarray([float(seedrow['endpoint_'+m+'_gain']) for m in M]),endpoints.sum(axis=0),'whole_endpoint',errors)
    for mode in NATIVE:near([float(seedrow[mode+'_'+m+'_loss']) for m in M],orig[mode]['loss'].sum(axis=0),'absolute_native_seed_losses',errors)
    for nam,num in [('scored_issues',T),('changed_switches',claimed.sum()),('unchanged_switches',T-claimed.sum())]:eq(int(seedrow[nam]),int(num))
    c['hybrids_checked']+=T+1;c['changed_transitions']+=int(claimed.sum());c['equal_transitions']+=int((~claimed).sum())
    bands=np.arange(T)[None,:]-np.arange(T)[:,None];early=(bands>=0)&(bands<3)
    for wk in work:
        lo,hi=int(wk['lo'])-W,int(wk['hi'])-W;ind=np.arange(T)[None,:];past=np.arange(T)[:,None]<=ind;sl=past[:,lo:hi]
        lit=int(sl.sum());actual=int((sl&claimed[:,None]).sum())
        eq((int(wk['literal_suffix_visits']),int(wk['actual_suffix_visits']),int(wk['saved_suffix_visits'])),(lit,actual,lit-actual))
    axes={};hz=np.zeros((T,len(M)))
    for win,(lo,hi) in WINDOWS.items():
        lo-=W;hi-=W
        for axis in ('target','switch'):
            allowed=(np.arange(T)>=lo)&(np.arange(T)<hi)
            sl=allowed[None,:] if axis=='target' else allowed[:,None]
            ff=changes[early&sl].sum(axis=0);ll=changes[(bands>=3)&sl].sum(axis=0)
            axes[axis,win]=np.stack([ff,ll,ff+ll,ll-ff])
    for i in range(T):hz[i]=changes[bands==i].sum(axis=0)
    for idx,nm in enumerate(('first3','later','total','later_minus_first3')):near(scope_values(seedrow,nm),axes['target','full'][idx],'seed_'+nm,errors)
    if keep:
        begin=perf();representative(tape,d,order,path['switches'],orig,errors,c);lit_time=elapsed(begin)
    else:lit_time=None
    return axes,hz,lit_time
class Feed:
    def __init__(self,name):
        self.it=iter(by_key(name));self.item=next(self.it,None)
    def take(self,k):
        if self.item is None or self.item[0]!=k:return []
        rr=list(self.item[1]);self.item=next(self.it,None);return rr
def paired(values):
    z=np.asarray(values);assert z.shape==(24,);mean=z.mean();band=1.96*z.std(ddof=1)/np.sqrt(len(z))
    return dict(mean=float(mean),lo=float(mean-band),hi=float(mean+band),positive=int((z>1e-8).sum()),tied=int((abs(z)<=1e-8).sum()),negative=int((z< -1e-8).sum()))
def summaries(phases,hz,errors,c):
    segments=('first3','later','total','later_minus_first3')
    for row in rows(OUT/'seed_windows.csv'):
        sk=key(row);mat=phases[sk][row['axis'],row['window']]
        near([[float(row[f'{s}_{m}']) for m in M] for s in segments],mat,'all_seed_class_and_phase_windows',errors)
        c['seed_phase_rows']+=1
    values={}
    for row in rows(OUT/'attribution_intervals.csv'):
        l,d,o=row['law'],int(row['delay']),row['order'];mi=M.index(row['metric']);s=segments.index(row['segment'])
        e=paired([phases[l,n,d,o][row['axis'],row['window']][s,mi] for n in range(92200,92224)])
        for col,w in e.items():near(float(row[col]),float(w),'phase_intervals_'+col,errors)
        if (l,d,row['axis'],row['window'],row['metric'])==('common_subgroup',2,'target','full','held'):
            values.setdefault(o,{})[row['segment']]=e
        c['class_and_phase_intervals']+=1
    for row in rows(OUT/'horizon_intervals.csv'):
        l,d,o=row['law'],int(row['delay']),row['order'];mi=M.index(row['metric']);i=int(row['horizon'])-1
        e=paired([hz[l,n,d,o][i,mi] for n in range(92200,92224)])
        for col,w in e.items():near(float(row[col]),float(w),'horizon_intervals_'+col,errors)
        c['horizon_intervals']+=1
    eq(c['seed_phase_rows'],192*len(WINDOWS)*2);eq(c['class_and_phase_intervals'],len(CASES)*2*len(WINDOWS)*2*len(segments)*len(M));eq(c['horizon_intervals'],len(CASES)*2*T*len(M))
    return values

def main():
    pa=argparse.ArgumentParser();pa.add_argument('--freeze',required=True);arg=pa.parse_args()
    literal_path=HERE/'literal_representative.json'
    if not literal_path.exists():subprocess.run([sys.executable,'-B',str(HERE/'literal_case.py'),'--freeze',arg.freeze],check=True)
    literal=json.loads(literal_path.read_text());eq(literal['freeze_sha256'],arg.freeze)
    for name,h in literal['sources'].items():eq(sha(ROOT/name),h,name)
    start=perf();manifest=json.loads((OUT/'controlled.json').read_text());eq(sha(HERE/'freeze.json'),arg.freeze);eq(manifest['freeze_sha256'],arg.freeze)
    for name,h in json.loads((HERE/'freeze.json').read_text())['sha256'].items():eq(sha(ROOT/name),h,name)
    for name,entry in manifest['files'].items():eq(sha(OUT/name),entry['sha256'],name);eq((OUT/name).stat().st_size,entry['bytes'])
    original_manifest=json.loads((SOURCE/'controlled.json').read_text())
    for law in set(l for l,d in CASES):
        stem=law+'_permanent';mm=original_manifest['conditions'][stem]
        eq(sha(SOURCE/mm['archive']),original_manifest['ledgers'][mm['archive']]);eq(sha(SOURCE/mm['events']),original_manifest['event_ledgers'][mm['events']])
    feeders={s:Feed('controlled_'+s+(('.csv' if s in ('seeds','work') else '.csv.gz'))) for s in ('switches','horizons','seeds','terminal','work')}
    phases={};hh={};timing={};errors=Counter();c=Counter()
    with gzip.open(OUT/'controlled_paths.jsonl.gz','rt') as trace:
        for law,d in CASES:
            stem=law+'_permanent';mm=original_manifest['conditions'][stem]
            with np.load(SOURCE/mm['archive']) as z,gzip.open(SOURCE/mm['events'],'rt') as events:
                for seed,raw in zip(range(92200,92224),events,strict=True):
                    tape,issued=load(z,seed,d);orig=original(tape,issued,json.loads(raw),d,errors)
                    records=[json.loads(next(trace)),json.loads(next(trace))]
                    for p,other in zip(records,records[::-1]):
                        k=key(p);eq(k[:3],(law,seed,d));p['_other_native']=other['native']
                        pick={n:f.take(k) for n,f in feeders.items()};eq(len(pick['seeds']),1)
                        a,h,tm=audit_order(tape,orig,p,pick['switches'],pick['horizons'],pick['seeds'][0],pick['terminal'],pick['work'],errors,c)
                        phases[k]=a;hh[k]=h
                        if tm:timing[k[-1]]=tm
                    if (seed-92200+1)%8==0:print('Original cohort verification',law,d,seed,flush=True)
        eq(next(trace,None),None)
    for f in feeders.values():eq(f.item,None)
    eq(len(phases),192);eq(c['literal_complete_trajectories'],386);eq(c['literal_scored_issues'],386*T)
    while not (OUT/'horizon_intervals.csv').exists() or not (OUT/'seed_windows.csv').exists():time.sleep(2)
    mech=summaries(phases,hh,errors,c)
    files=[Path(__file__),HERE/'literal_case.py',HERE/'literal_replay.py',v.OLD/'gate_head.py',v.OLD/'gate_fixture.py',v.OLD.parent.parent/'round_21/prototype/a_fixture.py',v.OLD.parent.parent/'round_19/prototype/tree_fixture.py',v.OLD.parent.parent/'round_21/prototype/a_head.py',v.OLD.parent.parent/'round_19/prototype/tree_head.py']
    rt=json.loads((OUT/'runtime.json').read_text())
    optimized=next(x for x in rt['streams'] if (x['law'],x['seed'],x['delay'])==('common_subgroup',92200,2))
    rep=dict(status='PASS',freeze_sha256=arg.freeze,controlled_sha256=sha(OUT/'controlled.json'),R22_controlled_sha256=sha(SOURCE/'controlled.json'),
       source_sha256={p.relative_to(ROOT).as_posix():sha(p) for p in files},literal_receipt_sha256=sha(literal_path),
       costs=dict(full_audit=elapsed(start),representative_comparison_by_order=timing,representative_literal=literal['all_costs'],representative_literal_by_order=literal['order_costs'],representative_optimized=optimized,workers=1,
                  scope='Full-audit wall and CPU cover cohort reads, direct hybrid pricing, verification of the separate literal result, phase/interval checks and any wait for summaries. Separate fresh-process literal and published optimized costs are shown directly. Peak RSS values refer to the respective process lifetime.'),
       representative=dict(law='common_subgroup',seed=92200,delay=2,all_scored_issue_forecasts_rerun=386*T,warm_issue_forecasts_rerun=386*W),
       counts=c,maximum_absolute_errors=errors,primary_seed_mechanism=mech)
    (HERE/'ledger_verification.json').write_text(json.dumps(rep,indent=2,allow_nan=False)+'\n')
    print('Independent cohort and literal representative passed',flush=True)
if __name__=='__main__':main()
