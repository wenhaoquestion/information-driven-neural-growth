"""Reconstruct all controlled R19 decisions, endpoints, seed contrasts, intervals and displayed numbers."""
from collections import Counter, defaultdict
import csv
import gzip
import hashlib
from itertools import combinations
import json
from pathlib import Path
import re

import numpy as np

HERE=Path(__file__).resolve().parent;OUT=HERE/'results'
LAWS=('hetero','uniform','interaction','volume','stationary')
TITLES=('Heterogeneous direction','Uniform direction','Hidden interaction','Shared volume','Stationary')
MODES=('base','warm_root','warm_tree','topology','immediate','conditional','root','marginal','marginal_root','bank','named','product','truth')
LABELS=('Joint base','Fixed warm root','Fixed warm tree','Refit warm topology','Immediate tree','Conditional tree','Conditional root',
        'Marginal-score tree','Marginal-score root','Fixed stump bank','Named predicates','Independent marginals','Generating law')
SCHED=('exclusive','base_hours','busy');D=(2,1);SEEDS=tuple(range(91900,91924))
WIN={'full':(0,192),'stable':(0,32),'changed':(32,192),'early':(32,48),'late':(48,192)}
LOSS=('joint','conditional','marginal','expected_joint','expected_conditional','expected_marginal')
MET=(*LOSS,*(s+'_'+c for s in SCHED for c in ('hits','expected_hits')))
ORDER=('conditional','root','marginal','marginal_root','topology','immediate','bank','warm_tree','warm_root','base','named','product','truth')
def SHA(path):
    with Path(path).open('rb') as stream:
        return hashlib.file_digest(stream,'sha256').hexdigest()
TOL=2.e-9


def tie_order():
    rows=[]
    for t in range(24,216):
        keys=[]
        for h in range(64):
            for side in ('N','S'):
                keys.append(hashlib.sha256(('|'.join(['R19-synthetic',str(t),str(h),side])).encode('utf8')).digest())
        rows.append(sorted(range(128),key=lambda i:(keys[i],i)))
    return np.asarray(rows)


def choices(prices,ordered):
    # Globally sort all 128 directed assignments. The first rank in each N/S pair
    # chooses its side. Sorting these first ranks yields the first six distinct hours.
    flat=prices.reshape(192,128)
    ordered_ids=np.take_along_axis(ordered,np.argsort(-np.take_along_axis(flat,ordered,axis=1),axis=1,kind='stable'),axis=1)
    pos=np.empty_like(ordered_ids);np.put_along_axis(pos,ordered_ids,np.arange(128)[None,:],axis=1)
    north=pos[:,::2]<pos[:,1::2]
    minima=np.minimum(pos[:,::2],pos[:,1::2])
    hours=minima.argsort(axis=1)[:,:6]
    winner=2*np.arange(64)+(~north)
    ids=np.take_along_axis(winner,hours,axis=1)
    best=np.take_along_axis(flat,winner,axis=1);threshold=np.take_along_axis(flat,ids[:,-1:],axis=1)
    tied=(best>=threshold).sum(axis=1)>6
    return ids,winner,tied,(flat[:,::2]==flat[:,1::2]).sum(axis=1)


def total(x,sec):
    return float(x[sec].sum())


def rounded_close(x,y,tol=TOL):
    return bool(abs(float(x)-float(y))<=tol)


def read_rows(file,keys):
    ans={}
    with (OUT/file).open() as stream:
        for r in csv.DictReader(stream):
            key=tuple(r.pop(k) for k in keys);assert key not in ans
            ans[key]={k:(float(v) if v else None) for k,v in r.items()}
    return ans


def compare(actual,stored,label):
    assert set(actual)==set(stored),(label,set(actual)^set(stored))
    for name,value in actual.items():
        if value is None:assert stored[name] is None
        else:assert rounded_close(value,stored[name]),(label,name,value,stored[name])


def loss_panels(p,theta,y):
    # Score the four possible outcomes explicitly. Each truth probability is
    # the weight of that outcome in the expected score, including concordance.
    joint=-np.log(p);discord=p[...,1]+p[...,2]
    cond=np.zeros_like(joint)
    cond[...,1]=np.log(discord)-np.log(p[...,1]);cond[...,2]=np.log(discord)-np.log(p[...,2])
    north=p[...,1]+p[...,3];south=p[...,2]+p[...,3]
    marginal=np.stack([-.5*(np.log(north if a else 1-north)+np.log(south if b else 1-south))
                       for a,b in ((0,0),(1,0),(0,1),(1,1))],axis=-1)
    each=[joint,cond,marginal]
    obs=[np.take_along_axis(v,y[...,None],axis=-1)[...,0].sum(axis=1) for v in each]
    exp=[(v*theta).sum(axis=(1,2)) for v in each]
    return dict(zip(LOSS,obs+exp,strict=True))


def as_pairs(joint,obj):
    if obj=='busy':return np.stack((joint[...,1]+joint[...,3],joint[...,2]+joint[...,3]),axis=-1)
    return joint[...,1:3]


def selected(values,ids):
    return np.take_along_axis(values.reshape(192,128),ids,axis=1)


def action_fields(v,root,y,theta,p,ids,rootids,schedule,dir_ties,cut_ties):
    hours=ids//2;side=ids%2;sy=np.take_along_axis(y,hours,axis=1)
    t=np.arange(192)[:,None]
    wins=((sy==1+side)|((sy==3)&(schedule=='busy')))
    tp=as_pairs(theta,schedule);pr=selected(tp,ids)
    assert np.array_equal(wins,v['hits']) and np.array_equal(pr,v['expected_hits']) and np.array_equal(selected(as_pairs(p,schedule),ids),v['selected_probability'])
    # Store each arm's selected side at its physical hour; a value of -1 marks absence.
    left=np.full((192,64),-1,dtype=np.int8);other=left.copy()
    left[t,hours]=side;other[t,rootids//2]=rootids%2
    shared=(left>=0)&(other>=0);flip=shared&(left!=other);added=(left>=0)&(other<0);dropped=(left<0)&(other>=0)
    both=sy==3;quiet=sy==0;own=sy==1+side;opp=sy==2-side
    res=dict(slots=np.full(192,6),north=(side==0).sum(axis=1),exclusive_ok=own.sum(axis=1),opposite_only=opp.sum(axis=1),
        both_busy=both.sum(axis=1),both_quiet=quiet.sum(axis=1),common_hour=shared.sum(axis=1),common_assignment=(shared&~flip).sum(axis=1),
        flipped_direction=flip.sum(axis=1),different_selected_hours=added.sum(axis=1),hits=wins.sum(axis=1),expected_hits=pr.sum(axis=1),
        direction_ties=dir_ties,cutoff_tied_panels=cut_ties.astype(int))
    for key in ('hits','expected_hits'):
        lval=np.zeros((192,64));rval=lval.copy()
        lval[t,hours]=v[key];rval[t,rootids//2]=root[key]
        res[key+'_shared_switch']=((lval-rval)*flip).sum(axis=1)
        res[key+'_added_hour']=(lval*added).sum(axis=1);res[key+'_removed_hour']=(rval*dropped).sum(axis=1)
        assert np.allclose(res[key+'_shared_switch']+res[key+'_added_hour']-res[key+'_removed_hour'],(lval-rval).sum(axis=1),rtol=0,atol=2e-15)
    if schedule=='base_hours':res['hindsight_hits']=((sy==1)|(sy==2)).sum(axis=1)
    else:
        possible=(y!=0) if schedule=='busy' else (y==1)|(y==2)
        res['hindsight_hits']=np.minimum(6,possible.sum(axis=1))
    return res


def check_path(law,seed,pack,saved,orders,sc,ac,metrics):
    def get(k):return pack[f'seed_{seed}_{k}']
    p=get('probabilities')[:,:,24:];theta=get('true_probabilities')[24:];labels=get('labels')[24:]
    y=labels[...,0].astype(int)+2*labels[...,1]
    assert np.array_equal(y,get('label_states')[24:]) and np.all(get('valid')[24:]) and np.all(get('complete')[24:])
    v={k:saved[f'{law}_{seed}_{k}'] for k in ('assignments','hits','expected_hits','selected_probability')}
    assert v['assignments'].shape==(2,13,3,192,6)
    freq=np.stack([(y==k).sum(axis=1) for k in range(4)],axis=1);weight=theta[...,1:3].sum(axis=(1,2))
    for ci,d in enumerate(D):
        fixed=None
        for mi,m in enumerate(MODES):
            prob=p[ci,mi];ll=loss_panels(prob,theta,y)
            ex,dirs,tie,dt=choices(as_pairs(prob,'exclusive'),orders)
            bu,_,bt,db=choices(as_pairs(prob,'busy'),orders)
            if mi==0:fixed=ex//2;basetie=tie
            actual=np.stack((ex,np.take_along_axis(dirs,fixed,axis=1),bu))
            np.testing.assert_array_equal(actual,v['assignments'][ci,mi])
            ds={}
            for si,schedule in enumerate(SCHED):
                data={k:arr[ci,mi,si] for k,arr in v.items()}
                root={k:arr[ci,MODES.index('root'),si] for k,arr in v.items()}
                ds[schedule]=action_fields(data,root,y,theta,prob,actual[si],root['assignments'],schedule,db if si==2 else dt,(tie,basetie,bt)[si])
            for w,(lo,hi) in WIN.items():
                sec=slice(lo,hi);cnt=freq[sec].sum(axis=0).tolist();n=sum(cnt);den=cnt[1]+cnt[2];ed=total(weight,sec)
                point={k:total(z,sec) for k,z in ll.items()}
                key=law,str(seed),str(d),w,m
                vals=dict(hours=n,complete=n,quiet=cnt[0],north_only=cnt[1],south_only=cnt[2],both=cnt[3],discordant=den,expected_discordant=ed,
                    **point,**{k+'_per_hour':z/n for k,z in point.items()},conditional_per_discordant=point['conditional']/den if den else None,
                    expected_conditional_per_discordant=point['expected_conditional']/ed if ed else None)
                compare(vals,sc[key],key)
                for schedule in SCHED:
                    part={k:total(z,sec) for k,z in ds[schedule].items()}
                    compare(part,ac[key+(schedule,)],key+(schedule,))
                    for k in ('hits','expected_hits'):point[schedule+'_'+k]=part[k]
                metrics[law,seed,d,w,m]=np.array([point[k] for k in MET])


def verify_pairs(metrics):
    masks=defaultdict(int);ids={v:i for i,v in enumerate(MET)};lines=0;maxerr=0
    def diff(law,seed,d,w,left,right):
        d1,d2=(2,1) if d=='2-minus-1' else (int(d),int(d))
        return metrics[law,seed,d1,w,left]-metrics[law,seed,d2,w,right]
    with gzip.open(OUT/'seed_contrasts.csv.gz','rt') as stream:
        reader=csv.reader(stream)
        assert next(reader)==['law','seed','delay','window','left','right','metric','difference','completion_low','completion_high']
        previous=None
        for law,ss,d,w,l,r,k,value,low,high in reader:
            seed=int(ss);key=(law,seed,d,w,l,r)
            if key!=previous:dv=diff(*key);previous=key
            err=abs(float(value)-dv[ids[k]]);maxerr=max(maxerr,err);assert err<TOL,(key,k,err)
            if 'expected' in k:assert not low and not high
            else:assert rounded_close(low,dv[ids[k]]) and rounded_close(high,dv[ids[k]])
            bit=1<<(seed-SEEDS[0]);g=(law,d,w,l,r,k);assert not masks[g]&bit;masks[g]|=bit;lines+=1
    def target_keys():
        for law in LAWS:
            for w in WIN:
                for d in ('2','1'):
                    for l,r in combinations(ORDER,2):
                        for k in MET:yield (law,d,w,l,r,k)
                for m in MODES:
                    for k in MET:yield (law,'2-minus-1',w,m,m,k)
    assert set(masks)==set(target_keys()) and set(masks.values())=={(1<<24)-1}
    intervals={}
    with (OUT/'paired_intervals.csv').open() as stream:
        for r in csv.DictReader(stream):
            key=tuple(r[k] for k in ('law','delay','window','left','right','metric'))
            law,d,w,l,rr,k=key
            obs=np.array([diff(law,seed,d,w,l,rr)[ids[k]] for seed in SEEDS]);avg=obs.mean()
            spread=1.96*np.sqrt(np.sum((obs-avg)**2)/(len(obs)*(len(obs)-1)))
            # Tie bands are defined on independently computed per-seed totals.
            fields=dict(n=24,mean=avg,lo=avg-spread,hi=avg+spread,lower=int((obs< -1e-8).sum()),higher=int((obs>1e-8).sum()),
                        tied=int((abs(obs)<=1e-8).sum()))
            assert key not in intervals;intervals[key]=fields
            for k2,val in fields.items():assert rounded_close(r[k2],val),(key,k2,r[k2],val)
    assert intervals.keys()==masks.keys()
    return intervals,lines,maxerr

def verify_display(intervals,sc,ac):
    idx={v:k for k,v in zip(LAWS,TITLES)};labels=dict(zip(LABELS,MODES));seen=set();cells=0
    def num(raw,val,precision):
        nonlocal cells
        assert abs(float(raw.strip().replace(',',''))-val)<=.5*10.**(-precision)+TOL,(raw,val)
        cells+=1
    def ci(raw,law,d,w,metric):
        group=intervals[law,d,w,'conditional','root',metric]
        numbers=re.fullmatch(r'([+-]?[0-9.]+) \[([+-]?[0-9.]+), ([+-]?[0-9.]+)\]',raw)
        assert numbers is not None,(raw,law,d,w,metric)
        for v,k in zip(numbers.groups(),('mean','lo','hi'),strict=True):num(v,group[k],2)
        return group
    def avg(law,d,w,m,c,s=None):
        src=ac if s else sc
        keys=[(law,str(seed),d,w,m)+((s,) if s else ()) for seed in SEEDS]
        return np.mean([src[k][c] for k in keys])
    kinds={
        'Realized exclusive hits':('exclusive','hits'),'Expected exclusive hits':('exclusive','expected_hits'),
        'Realized hits on fixed base hours':('base_hours','hits'),'Old busy-direction hits':('busy','hits'),
        'Joint loss, nats per intended hour':(None,'joint_per_hour'),'Marginal loss, nats per intended hour':(None,'marginal_per_hour'),
        'Conditional loss, nats per discordant pair':(None,'conditional_per_discordant')}
    section=sub='';headers=0
    for line in (OUT/'tables.md').read_text().splitlines():
        if line.startswith('## '):section=line[3:];sub='';continue
        if line.startswith('### '):sub=line[4:];continue
        if not line.startswith('|'):continue
        row=[v.strip() for v in line.strip(' |').split('|')]
        if row[0]=='---':continue
        if row[0] in ('Policy','Window','Law'):headers+=1;continue
        key=(section,sub,row[0],row[1] if section.startswith('Growing conditional') else '')
        assert key not in seen;seen.add(key)
        if section.startswith('Growing conditional'):
            law=idx[row[0]];d=row[1]
            group=ci(row[2],law,d,'full','exclusive_hits')
            assert tuple(map(int,row[3].split('/')))==tuple(group[k] for k in ('higher','tied','lower'))
            for c,metric in zip(row[4:],('exclusive_expected_hits','base_hours_hits','busy_hits','joint'),strict=True):ci(c,law,d,'full',metric)
        elif section=='Primary change by phase':
            d=sub[0];w=row[0]
            ci(row[1],'hetero',d,w,'exclusive_hits');ci(row[2],'hetero',d,w,'exclusive_expected_hits')
            cols=('common_assignment','flipped_direction','different_selected_hours','hits_shared_switch','hits_added_hour','hits_removed_hour')
            for raw,k in zip(row[3:],cols,strict=True):num(raw,avg('hetero',d,w,'conditional',k,'exclusive'),2)
        elif section.startswith('All policy scores with'):
            d=re.search(r'([12])-block',section).group(1);schedule,col=kinds[sub];m=labels[row[0]]
            for c,law in zip(row[1:],LAWS,strict=True):num(c,avg(law,d,'full',m,col,schedule),2 if schedule else 5)
        elif section=='Outcome frequencies, coverage and feasible ceiling':
            law=idx[row[0]];cols=('quiet','north_only','south_only','both','hits','hindsight_hits','opposite_only','both_busy','both_quiet','north')
            for j,(c,col) in enumerate(zip(row[1:],cols,strict=True)):num(c,avg(law,'2','full','conditional',col,'exclusive' if j>=4 else None),1)
        else:raise AssertionError(section)
    assert len(seen)==10+10+2*7*13+5 and headers==18,(len(seen),headers)
    return dict(table_rows=len(seen),numeric_cells_checked=cells,section_tables=headers)


def main():
    manifest=json.loads((OUT/'controlled.json').read_text())
    sc=read_rows('seed_scores.csv',('law','seed','delay','window','policy'))
    ac=read_rows('seed_decisions.csv',('law','seed','delay','window','policy','schedule'))
    assert len(sc)==120*2*13*5 and len(ac)==3*len(sc)
    orders=tie_order();metrics={};case_paths=[]
    with np.load(OUT/'issued_schedules.npz',allow_pickle=False) as saved:
        assert len(saved.files)==120*4
        for law in LAWS:
            path=OUT/f'{law}.npz';assert SHA(path)==manifest['ledgers'][path.name];case_paths.append(path)
            with np.load(path,allow_pickle=False) as pack:
                for seed in SEEDS:check_path(law,seed,pack,saved,orders,sc,ac,metrics)
            print(f'{law}: reconciled 24 seeds, two clocks, thirteen policies and three schedules',flush=True)
    intervals,n,err=verify_pairs(metrics);displays=verify_display(intervals,sc,ac)
    paths=case_paths+[OUT/f for f in ('controlled.json','issued_schedules.npz','seed_contrasts.csv.gz','paired_intervals.csv','seed_decisions.csv','seed_scores.csv','tables.md')]
    doc=dict(status='PASS',scope='Reconstruct all original directed assignments by globally sorting 128 physical-hour/direction entries, then retaining first rank per hour. Reprice joint, marginal and conditional outcomes and their true-law expectations. Reconstruct root-relative attribution by maps of assigned hours. Verify all seed contrasts, complete-data bounds, intervals and printed results.',
        sha256={p.name:SHA(p) for p in paths},checker_sha256=SHA(Path(__file__)),seed_law_paths=120,clocks=2,policies=13,
        scored_panels_per_path=192,intended_hours_per_panel=64,budget_per_panel=6,one_assignment_per_hour=True,
        complete_data_bound_scope='Every synthetic pair is complete. Every observed seed contrast has sharp lower and upper completion bounds equal to its independently computed difference. Expected outcomes are separately identified and carry no completion interval. Partial-pair enumeration is covered by the standalone independent fixture.',
        policy_score_rows=len(sc),policy_schedule_rows=len(ac),original_policy_panels=120*2*13*192,
        original_schedule_panels=120*2*13*192*3,directed_assignments=120*2*13*192*3*6,seed_contrasts=n,
        paired_intervals=len(intervals),maximum_abs_difference_seed_contrast=float(err),tie_hash_order_sha256=hashlib.sha256(orders.astype('u1').tobytes()).hexdigest(),
        **displays)
    (HERE/'schedule_verification.json').write_text(json.dumps(doc,indent=2)+'\n')
    print(json.dumps({k:doc[k] for k in ('status','directed_assignments','seed_contrasts','paired_intervals','table_rows')}))


if __name__=='__main__':main()
