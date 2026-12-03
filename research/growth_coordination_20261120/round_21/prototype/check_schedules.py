"""Independent reconstruction of the direct-A endpoints, fixed schedules, sharp bounds and original work."""
import csv
import gzip
import hashlib
import resource
from time import perf_counter
import importlib.util
from itertools import combinations,product
import json
from pathlib import Path
from collections import Counter

import numpy as np

HERE=Path(__file__).resolve().parent;OUT=HERE/'results'
PREVIOUS=HERE.parents[1]/'round_19/prototype/check_schedules.py'
spec=importlib.util.spec_from_file_location('original_sha_sorter',PREVIOUS);old=importlib.util.module_from_spec(spec);spec.loader.exec_module(old)
LAWS=('subgroup','uniform','second_only','interaction','stationary');MASKS=('permanent','recovery','available')
MODES=('base','warm_root','warm_tree','topology','immediate','a_support','legacy','root','bank','truth')
ORDER=('a_support','legacy','root','bank','immediate','topology','warm_tree','warm_root','base','truth')
SEEDS=tuple(range(92100,92124));D=(2,1);SCHED=('a_busy','exclusive')
WINDOWS=dict(full=(24,216),stable=(24,56),changed=(56,216),early=(56,72),late=(72,216),before_recovery=(24,120),after_recovery=(120,216))
MET=tuple(phase+'_'+name for phase in ('held','all') for name in ('positive_loss','negative_loss','a_loss','expected_positive_loss',
    'expected_negative_loss','expected_a_loss','joint_loss','expected_joint_loss'))+('held_per_reading','held_expected_per_reading',
        'a_busy_hits','a_busy_expected_hits','exclusive_hits','exclusive_expected_hits')
ATOL=2e-9


class SeedFile:
    """Index original CSV groups with different producer iteration orders."""
    def __init__(self,name):
        self.file=(OUT/name).open('rb');header=self.file.readline();self.header=next(csv.reader([header.decode()]))
        self.prefix={};self.used=set();previous=None
        while True:
            pos=self.file.tell();line=self.file.readline()
            if not line:break
            f=line.split(b',',3);key=(f[0].decode(),f[1].decode(),int(f[2]))
            if key!=previous:
                assert key not in self.prefix;self.prefix[key]=[pos,0];previous=key
            self.prefix[key][1]+=1
    def get(self,group,keys):
        assert group not in self.used;self.used.add(group)
        pos,n=self.prefix[group];self.file.seek(pos);out={}
        for rr in csv.reader(self.file.readline().decode() for _ in range(n)):
            r=dict(zip(self.header,rr,strict=True));k=tuple(r[x] for x in keys);assert k not in out
            out[k]={c:float(v) if v else None for c,v in r.items() if c not in ('law','scenario','seed',*keys)}
        return out
    def finish(self):
        assert self.used==set(self.prefix);self.file.close()


def holdout(seed):
    a=np.zeros((216,64),bool)
    for t in range(24,216):
        a[t]=[hashlib.sha256(f'R21-A|{seed}|{t}|{i}'.encode()).digest()[0]<64 for i in range(64)]
    return a


def select(a,p,ordering):
    # Restrict the global SHA order to A directed entries. Stable descending
    # A-score sorting then selects the top six physical hours.
    akey=ordering[ordering%2==0].reshape(192,64)//2
    ix=np.argsort(-np.take_along_axis(a,akey,axis=1),kind='stable',axis=1)
    a_ids=2*np.take_along_axis(akey,ix[:,:6],axis=1)
    sixth=np.take_along_axis(a,a_ids[:,-1:]//2,axis=1)
    ex,_,tie,_=old.choices(p[...,1:3],ordering)
    return (a_ids,ex),((a>=sixth).sum(axis=1)>6,tie)


def by_hour(ids,values,fill=0):
    dst=np.full((192,64),fill,dtype=values.dtype)
    np.put_along_axis(dst,ids//2,values,axis=1)
    return dst


def decisions(idx,other,v,rv,tie,sc,y,true_a,theta,a,p,held):
    hour=idx//2;side=idx%2;state=np.take_along_axis(y,hour,axis=1)
    if sc=='a_busy':
        assert np.all(side==0)
        wins=state%2;rp=np.take_along_axis(true_a,hour,axis=1);quote=np.take_along_axis(a,hour,axis=1)
    else:
        wins=state==1+side;rp=old.selected(theta[...,1:3],idx);quote=old.selected(p[...,1:3],idx)
    hh=np.take_along_axis(held,hour,axis=1)
    for k,b in dict(assignments=idx,hits=wins,expected_hits=rp,issued_probability=quote,withheld_a=hh).items():
        np.testing.assert_array_equal(b,v[k])
    li=by_hour(idx,side.astype(int),-1);ri=by_hour(other,(other%2).astype(int),-1)
    same=(li>=0)&(ri>=0);add=(li>=0)&(ri<0);drop=(ri>=0)&(li<0)
    fields=dict(slots=np.full(192,6),cutoff_tied_panels=tie,hits=wins.sum(axis=1),expected_hits=rp.sum(axis=1),withheld_slots=hh.sum(axis=1),
        withheld_hits=(wins&hh).sum(axis=1),same_assignments=(same&(li==ri)).sum(axis=1),flipped_directions=(same&(li!=ri)).sum(axis=1),
        different_hours=add.sum(axis=1),selected_b=side.sum(axis=1))
    for k in ('hits','expected_hits'):
        left=by_hour(idx,v[k].astype(float));right=by_hour(other,rv[k].astype(float))
        fields[k+'_shared_switch']=((left-right)*same).sum(axis=1);fields[k+'_new_hours']=(left*add).sum(axis=1);fields[k+'_lost_hours']=(right*drop).sum(axis=1)
        np.testing.assert_allclose((left-right).sum(axis=1),fields[k+'_shared_switch']+fields[k+'_new_hours']-fields[k+'_lost_hours'],rtol=0,atol=4e-15)
    return fields


def prices(a,p,y,theta,true_a,held):
    ya=(y&1).astype(bool);pos=-np.log(a);neg=-np.log1p(-a);logp=-np.log(p);idx=np.arange(64)[None,:];t=np.arange(len(y))[:,None]
    losses={}
    for pre,mask in (('held',held),('all',np.ones_like(held))):
        a1=pos*(mask&ya);a0=neg*(mask&~ya);r1=(pos*true_a)*mask;r0=(neg*(1.-true_a))*mask
        for k,v in [('positive_loss',a1),('negative_loss',a0),('a_loss',a1+a0),('expected_positive_loss',r1),('expected_negative_loss',r0),
                    ('expected_a_loss',r1+r0),('joint_loss',logp[t,idx,y]*mask),('expected_joint_loss',(logp*theta).sum(axis=-1)*mask)]:
            losses[pre+'_'+k]=v.sum(axis=1)
    return losses


def bounds(pa,pb,aa,ab,directed,visible,latent,target):
    kind=('held_a_gain','joint_gain','a_busy_hit_gain','exclusive_hit_gain')
    # A scheduled success is an indicator on the physical four-state outcome;
    # opposing choices use the same possible state for both policies.
    selected={}
    for mi in (5,6):
        for si in (0,1):
            ids=directed[mi,si];selected[mi,si]=by_hour(ids,(ids%2).astype(int),-1)
    span={k:[np.full(latent.shape,np.inf),np.full(latent.shape,-np.inf),np.zeros(latent.shape)] for k in kind}
    for st in range(4):
        ya=st%2;yb=st//2;allowed=((visible[...,0]==ya)|(visible[...,0]<0))&((visible[...,1]==yb)|(visible[...,1]<0))
        vals=[((np.log(aa)-np.log(ab)) if ya else (np.log1p(-aa)-np.log1p(-ab)))*target,np.log(pa[...,st])-np.log(pb[...,st])]
        for si in (0,1):
            predicate=lambda sel:(sel>=0)&(bool(ya) if si==0 else (sel+1==st))
            vals.append(predicate(selected[5,si]).astype(int)-predicate(selected[6,si]).astype(int))
        for k,z in zip(kind,vals):
            low,hi,real=span[k];np.minimum(low,np.where(allowed,z,np.inf),out=low);np.maximum(hi,np.where(allowed,z,-np.inf),out=hi)
            real[st==latent]=z[st==latent]
    for x in span.values():assert ((x[0]<=x[2]+1e-14)&(x[2]<=x[1]+1e-14)).all()
    return span


def leaves(tree):
    if tree[0]==0:return 1,0
    l,r=leaves(tree[2]);m,s=leaves(tree[3]);return l+m,r+s+int(tree[2][0]==tree[3][0]==0)


def resources(row,d,m,arm,summary,phases,ya,all_y):
    w=arm['work'];pre=arm['before_terminal_work']['scored']
    stage=dict(warm_origin=w['warm'],commission=w['cut_work'],scored_ordinary=pre,terminal={k:v-pre[k] for k,v in w['scored'].items()})
    for phase,c in stage.items():
        old.compare(c,phases[str(d),m,phase],(m,d,phase))
    warm=w['warm'];cut=w['cut_work'];live=w['scored'];total=Counter(warm)+Counter(cut)+Counter(live);rs=arm['rankings']
    ranks_at_cut=arm['commission']['warm_rankings'];root=arm['commission']['root_ranking'];initial=([root] if root else [])+ranks_at_cut
    for ranks,wrk,iswarm in ((rs,live,False),(initial,cut,True)):
        for key in ('eligible_splits','ineligible_splits','eligible_a_splits','eligible_legacy_splits','blocked_by_legacy_locations','ineligible_split_candidates'):
            assert sum(r[key] for r in ranks)==wrk[key]
        expected_rows=0;candidate_rows=0
        for ix,r in enumerate(ranks):
            n,merges=leaves(r['incumbent_tree']);fitonly=(iswarm and ix==0) or (not iswarm and m in ('root','topology'))
            cands=1+(0 if iswarm and ix else 10*n)
            if not fitonly:
                cands+=121*r['eligible_splits']
                if not iswarm:cands+=11*merges
            assert cands==r['candidate_count'] and r['eligible_a_splits']>=r['eligible_legacy_splits']
            ids=r['history_block_ids'];num=int((ya[ids]>=0).sum());assert num==r['known_a_rows']
            candidate_rows+=num*cands
            if not iswarm or ix==0:expected_rows+=num
        assert candidate_rows==wrk['candidate_score_rows'] and expected_rows==wrk['fit_a_rows'] and expected_rows*11==wrk['score_offset_rows']
    for start,end,section in ((0,24,warm),(24,216,live),(216-d,216,stage['terminal'])):
        c=all_y[start:end];a=c[...,0]>=0;b=c[...,1]>=0
        assert section['known_a_rows']==a.sum() and section['complete_rows']==(a&b).sum()
        assert section['discordant_rows']==((c[...,0]!=c[...,1])&a&b).sum()
        assert section['a_only_rows']==(a&~b).sum() and section['b_only_rows']==(b&~a).sum()
    assert live['shadow_panels']==len(arm['progress']) and live['used_shadow_panels']==sum(s['used'] for s in arm['progress'])
    assert live['discarded_shadow_panels']==sum(s['discarded'] for s in arm['progress'])
    assert live['comparison_loss_rows']==2*sum(s['known_a_count'] for s in arm['progress'] if s['used'])
    assert not stage['terminal']['installs'] and not w['pending_rows']
    if m=='bank':
        assert total['bank_expert_rows_scored']==1331*int((ya>=0).sum()) and total['bank_expert_rows_issued']==1331*192*64
        assert w['peak_bank_score_vector_bytes']==4*8*1331
    metrics=dict(rankings=len(rs),online_candidates=sum(r['candidate_count'] for r in rs),warm_candidates=sum(r['candidate_count'] for r in initial),
        peak_array_bytes=w['peak_state_array_bytes'],peak_history_bytes=w['peak_history_bytes'],peak_pending_bytes=w['peak_pending_payload_bytes'],peak_workspace_bytes=w['peak_group_workspace_bytes'],
        eligible_a=sum(r['eligible_a_splits'] for r in rs),eligible_legacy=sum(r['eligible_legacy_splits'] for r in rs),rejected=sum(r['ineligible_splits'] for r in rs),
        shadows=len(arm['progress']),discarded=sum(s['discarded'] for s in arm['progress']),confirmed_splits=sum(r['installed'] and r['edit']=='split' for r in arm['reviews']),
        service=len(arm['split_service']),warm_reread_bytes=cut['cut_reread_bytes'],history_reread_bytes=live['history_reread_bytes'],
        fit_rows=total['fit_a_rows'],score_offset_rows=total['score_offset_rows'],candidate_rows=total['candidate_score_rows'],
        bank_expert_rows_scored=total['bank_expert_rows_scored'],bank_expert_rows_issued=total['bank_expert_rows_issued'],
        original_a_scores=total['original_a_score_rows'],lift_rows=total['joint_lift_rows'],**row['timing'][str(d)][m])
    old.compare(metrics,summary[str(d),m],(m,d,'resources'))

def one(group,z,saved,row,held_expected,order,readers,invariants):
    law,sc,seed=group;get=lambda k:z[f'seed_{seed}_{k}'];p=get('probabilities');a=get('a_probabilities')
    theta=get('true_probabilities');m=get('true_a');state=get('label_states').astype(int);labels=get('labels');feedback=get('released_labels')
    held=get('assessment_mask').astype(bool);allow=get('visible_mask');assert get('native_valid').all();np.testing.assert_array_equal(held,held_expected)
    b_known=np.ones((216,64),bool)
    if sc=='permanent':b_known[24:]=False
    if sc=='recovery':b_known[24:120]=False
    np.testing.assert_array_equal(allow,np.stack((~held,b_known),axis=-1));np.testing.assert_array_equal(feedback,np.where(allow,labels.astype(np.int8),-1))
    np.testing.assert_array_equal(state,labels[...,0].astype(int)+2*labels[...,1])
    assert np.max(abs(a-p[...,1]-p[...,3]))<3e-15
    # Auxiliary B, or its availability, cannot change the direct output of the other eight deployed policies.
    for mi,mname in enumerate(MODES):
        if mname=='legacy':continue
        lh='stationary-or-second' if law in ('stationary','second_only') else law
        key=(lh,seed,mname);digest=hashlib.sha256(np.ascontiguousarray(a[:,mi])).digest()
        assert invariants.setdefault(key,digest)==digest,(group,mname)
    v={k:saved[f'{law}_{sc}_{seed}_{k}'] for k in ('assignments','hits','expected_hits','issued_probability','withheld_a')}
    ss,dd,bb,ww,ff=[r.get(group,k) for r,k in zip(readers,[('delay','window','policy'),('delay','window','policy','schedule'),
                    ('delay','window','metric'),('delay','policy'),('delay','policy','phase')])]
    n=len(D)*len(WINDOWS);assert len(ss)==10*n and len(dd)==2*len(ss) and len(bb)==4*n and len(ww)==18 and len(ff)==72
    metrics=np.empty((2,len(WINDOWS),10,len(MET)));primary={}
    for ci,d in enumerate(D):
        for mi,name in enumerate(MODES):
            a1=a[ci,mi];joint=p[ci,mi];fields=prices(a1,joint,state,theta,m,held)
            if name!='truth':
                rec=row['clocks'][str(d)]['policies'][name];receipts=rec['first_releases'];assert len(receipts)==216
                ya=feedback[...,0];act=(ya>=0);both=act&(feedback[...,1]>=0);indices=np.arange(64)[None,:];ti=np.arange(216)[:,None]
                pos=np.where(ya==1,-np.log(a1),0.);neg=np.where(ya==0,-np.log1p(-a1),0.)
                subject={'a_one_loss':pos,'a_zero_loss':neg,'a_loss':pos+neg,'complete_a_loss':np.where(both,pos+neg,0.),
                         'complete_joint_loss':np.where(both,-np.log(joint[ti,indices,state]),0.)}
                for k,cost in subject.items():np.testing.assert_allclose(cost.sum(axis=1),[r['served_scores'][k] for r in receipts],atol=2e-12,rtol=1e-13)
                resources(row,d,name,rec,ww,ff,ya,feedback)
            ids,ties=select(a1[24:],joint[24:],order);other=v['assignments'][ci,6];acts={}
            for si,sched in enumerate(SCHED):
                src={k:z[ci,mi,si] for k,z in v.items()};reference={k:z[ci,6,si] for k,z in v.items()}
                acts[sched]=decisions(ids[si],other[si],src,reference,ties[si],sched,state[24:],m[24:],theta[24:],a1[24:],joint[24:],held[24:])
            for wi,(w,(start,stop)) in enumerate(WINDOWS.items()):
                sl=slice(start,stop);rel=slice(start-24,stop-24);fixed=held[sl];num=int(fixed.sum());ya=labels[sl,:,0]
                point={k:float(vv[sl].sum()) for k,vv in fields.items()};point['held_per_reading']=point['held_a_loss']/num;point['held_expected_per_reading']=point['held_expected_a_loss']/num
                key=str(d),w,name
                score=dict(hours=ya.size,held_n=num,held_positive=int(ya[fixed].sum()),held_negative=num-int(ya[fixed].sum()),held_expected_positive=float(m[sl][fixed].sum()),
                    known_a=int(allow[sl,:,0].sum()),known_b=int(allow[sl,:,1].sum()),known_pairs=int(allow[sl].all(axis=-1).sum()),all_positive=int(ya.sum()),**point)
                old.compare(score,ss[key],(group,key))
                for sched in SCHED:
                    out={k:float(vv[rel].sum()) for k,vv in acts[sched].items()};old.compare(out,dd[key+(sched,)],(group,key,sched))
                    for k in ('hits','expected_hits'):point[sched+'_'+k]=out[k]
                metrics[ci,wi,mi]=[point[k] for k in MET]
                if d==2 and w=='full':
                    primary[name]=score
        support=bounds(p[ci,5,24:],p[ci,6,24:],a[ci,5,24:],a[ci,6,24:],v['assignments'][ci],feedback[24:],state[24:],held[24:])
        for (w,(start,stop)),(name,x) in product(WINDOWS.items(),support.items()):
            seg=slice(start-24,stop-24);actual={k:float(z[seg].sum()) for k,z in zip(('low','high','latent'),x)}
            old.compare(actual,bb[str(d),w,name],(group,d,w,name))
    return metrics,primary,dict(new_a=dd['2','full','a_support','a_busy']['different_hours'],new_ex=dd['2','full','a_support','exclusive']['different_hours'],flip_ex=dd['2','full','a_support','exclusive']['flipped_directions'],ex_low=bb['2','full','exclusive_hit_gain']['low'],ex_high=bb['2','full','exclusive_hit_gain']['high'])


def intervals(values):
    a=np.mean(values);delta=1.96*np.sqrt(np.sum((values-a)**2)/(len(values)*(len(values)-1)))
    return dict(n=len(values),mean=float(a),lo=float(a-delta),hi=float(a+delta),positive=int((values>1e-8).sum()),
                tied=int((abs(values)<=1e-8).sum()),negative=int((values< -1e-8).sum()))


def check_intervals(allmetrics,file,availability):
    seen=set();maxerr=0.
    with (OUT/file).open() as f:
        for r in csv.DictReader(f):
            law,sc,d,w,name,k=(r[c] for c in ('law','scenario','delay','window','policy','metric'));ref=name if availability else r['reference']
            rsc=r['reference_scenario'] if availability else sc;assert not availability or (sc!='available' and rsc=='available')
            key=(law,sc,d,w,name,ref,k);assert key not in seen;seen.add(key)
            ci=D.index(int(d));wi=list(WINDOWS).index(w);ki=MET.index(k)
            def price(mask,model):return allmetrics[law,mask][:,ci,wi,MODES.index(model),ki]
            dif=price(sc,name)-price(rsc,ref);target=intervals(dif if k.endswith('hits') else -dif)
            vals={k:float(r[k]) for k in target};old.compare(target,vals,key);maxerr=max(maxerr,abs(vals['mean']-target['mean']))
    pairs=[(m,m) for m in MODES] if availability else list(combinations(ORDER,2));masks=MASKS[:2] if availability else MASKS
    assert seen=={(law,sc,str(d),w,m,n,k) for law,sc,d,w,(m,n),k in product(LAWS,masks,D,WINDOWS,pairs,MET)}
    return len(seen),maxerr


def check_tables(allmetrics,display,exported,holdouts):
    import re
    names=dict(zip(('Subgroup drift','Uniform drift','Second-meter drift','Interaction','Stationary'),LAWS));scenarios=dict(zip(('Permanent B outage','B returns at midpoint','B available'),MASKS))
    policies=dict(zip(('Base','Fixed warm root','Fixed warm tree','Warm topology, refitted','Immediate A-support','Gated A-support','Gated legacy support','Refitted A root','Fixed A bank','Generating law'),MODES))
    section=sub='';cells=rows=0;numheld=sum(int(v.sum()) for v in holdouts.values())
    def val(raw,v,n):
        nonlocal cells
        assert abs(float(raw.replace(',',''))-v)<=.5*10**(-n)+ATOL,(section,sub,raw,v,n)
        cells+=1
    def iv(raw,values):
        mm=re.fullmatch(r'([+0-9.-]+) \[([+0-9.-]+), ([+0-9.-]+)\]',raw);assert mm
        stats=intervals(values)
        for k,v in zip(('mean','lo','hi'),mm.groups()):val(v,stats[k],2)
        return stats
    def series(l,s,d,m,k):
        return allmetrics[l,s][:,D.index(d),0,MODES.index(m),MET.index(k)]
    for line in (OUT/'tables.md').read_text().splitlines():
        if line.startswith('## '):section=line[3:];continue
        if line.startswith('### '):sub=line[4:];continue
        if not line.startswith('|'):continue
        r=[v.strip() for v in line.strip(' |').split('|')]
        if r[0] in ('---','Law','Policy','Class'):continue
        if section=='Gated A-support against legacy support':
            l,s,d=names[r[0]],scenarios[r[1]],int(sub[0])
            x=lambda k:series(l,s,d,'a_support',k)-series(l,s,d,'legacy',k)
            stat=iv(r[2],-x('held_a_loss'));assert list(map(int,r[3].split('/')))==[stat[k] for k in ('positive','tied','negative')]
            val(r[4],-sum(x('held_a_loss'))/numheld,5)
            for raw,k in zip(r[5:],('held_expected_a_loss','a_busy_hits','a_busy_expected_hits')):iv(raw,-x(k) if k.endswith('loss') else x(k))
        elif section=='Primary class contributions':
            ref=policies[sub.removeprefix('A-support against ')];metric={'A busy':'held_positive_loss','A quiet':'held_negative_loss','All held A':'held_a_loss'}[r[0]]
            source=exported[ref][metric]
            for raw,k,n in zip(r[1:6],('count','a_support_loss','reference_loss','total_gain','pooled_gain_per_reading'),(0,2,2,2,6)):val(raw,source[k],n)
            iv(r[6],series('subgroup','permanent',2,ref,metric)-series('subgroup','permanent',2,'a_support',metric))
        elif section=='All issued policies':
            l,s=sub.split(', ',1);l=names[l];s={k.lower():v for k,v in scenarios.items()}[s];m=policies[r[0]]
            for it,d in enumerate(D):
                for i,k in enumerate(('held_a_loss','held_expected_a_loss','a_busy_hits','a_busy_expected_hits')):val(r[1+4*it+i],np.mean(series(l,s,d,m,k)),2)
        elif section=='Changed hours and identifiable exclusive hits':
            l,s=names[r[0]],scenarios[r[1]];avg=lambda k:np.mean([v[k] for v in display[l,s]])
            for raw,k in zip(r[2:5],('new_a','new_ex','flip_ex')):val(raw,avg(k),2)
            iv(r[5],series(l,s,2,'a_support','exclusive_hits')-series(l,s,2,'legacy','exclusive_hits'))
            lo,hi=r[6].strip('[]').split(', ');val(lo,avg('ex_low'),2);val(hi,avg('ex_high'),2)
        elif section=='B availability and the support rule':
            l,s=names[r[0]],scenarios[r[1]]
            for raw,m in zip(r[2:],('legacy','a_support','root','bank')):iv(raw,series(l,'available',2,m,'held_a_loss')-series(l,s,2,m,'held_a_loss'))
        else:raise AssertionError(section)
        rows+=1
    assert rows==30+27+150+15+10,rows
    return dict(rows=rows,numeric=cells)

def main():
    start=perf_counter();cpu=resource.getrusage(resource.RUSAGE_SELF);cost_times={};
    man=json.loads((OUT/'controlled.json').read_text());frozen=json.loads((OUT/'resource_verification.json').read_text())
    for n,v in frozen['files'].items():assert old.SHA(OUT/n)==v
    names=('seed_scores.csv','seed_decisions.csv','feedback_bounds.csv','seed_resources.csv','phase_resources.csv')
    readers=[SeedFile(k) for k in names];order=old.tie_order();allmetrics={};invariants={};file_hashes={};primary_seeds=[];display={};mask={s:holdout(s) for s in SEEDS}
    with np.load(OUT/'issued_schedules.npz',allow_pickle=False) as saved:
        assert len(saved.files)==len(LAWS)*len(MASKS)*len(SEEDS)*5
        for law,sc in product(LAWS,MASKS):
            tick=perf_counter();stem=law+'_'+sc;metrics=[];case=OUT/(stem+'.npz');events=OUT/(stem+'.jsonl.gz')
            for p,group in ((case,'ledgers'),(events,'event_ledgers')):
                val=old.SHA(p);assert man[group][p.name]==val;file_hashes[p.name]=val
            with np.load(case,allow_pickle=False) as pack,gzip.open(events,'rb') as lines:
                for seed,line in zip(SEEDS,lines,strict=True):
                    row=json.loads(line);assert (row['law'],row['scenario'],row['seed'])==(law,sc,seed)
                    grid,score,ds=one((law,sc,seed),pack,saved,row,mask[seed],order,readers,invariants);metrics.append(grid);display.setdefault((law,sc),[]).append(ds)
                    if (law,sc)==('subgroup','permanent'):primary_seeds.append(score)
            allmetrics[law,sc]=np.stack(metrics);cost_times[stem]=perf_counter()-tick;print(stem,'verified',flush=True)
    for r in readers:r.finish()
    same,e1=check_intervals(allmetrics,'paired_intervals.csv',False);cross,e2=check_intervals(allmetrics,'availability_intervals.csv',True)
    pp={k:sum(v['legacy'][k] for v in primary_seeds) for k in ('held_n','held_positive','held_negative')}
    exported=json.loads((OUT/'primary_scores.json').read_text());assert set(exported)==set(MODES)-{'a_support'}
    for ref in exported:
        vals={k:np.array([v[ref][k]-v['a_support'][k] for v in primary_seeds]) for k in ('held_a_loss','held_positive_loss','held_negative_loss','held_expected_a_loss')}
        np.testing.assert_allclose(vals['held_a_loss'],vals['held_positive_loss']+vals['held_negative_loss'],atol=2e-12,rtol=1e-13)
        for metric,count in [('held_a_loss','held_n'),('held_positive_loss','held_positive'),('held_negative_loss','held_negative')]:
            got=exported[ref][metric];su=sum(v['a_support'][metric] for v in primary_seeds);ru=sum(v[ref][metric] for v in primary_seeds)
            for k,x in dict(count=pp[count],a_support_loss=su,reference_loss=ru,total_gain=ru-su,pooled_gain_per_reading=(ru-su)/pp[count]).items():
                assert abs(got[k]-x)<ATOL,(ref,metric,k,got[k],x)
            for k,x in intervals(vals[metric]).items():assert abs(float(got['interval'][k])-x)<ATOL
        pp[ref]=dict(gain=intervals(vals['held_a_loss']),positive_class_gain=intervals(vals['held_positive_loss']),negative_class_gain=intervals(vals['held_negative_loss']),
                     mean_support_loss=float(np.mean([v['a_support']['held_a_loss'] for v in primary_seeds])),mean_reference_loss=float(np.mean([v[ref]['held_a_loss'] for v in primary_seeds])),
                     expected_gain=intervals(vals['held_expected_a_loss']),pooled_gain_per_reading=float(vals['held_a_loss'].sum()/pp['held_n']))
    cnt=len(SEEDS)*len(LAWS)*len(MASKS);paths=cnt*len(D)*len(MODES);oper=cnt*len(D)*(len(MODES)-1)
    source=('controlled.json','issued_schedules.npz',*names,'paired_intervals.csv','availability_intervals.csv','resource_verification.json','primary_scores.json','tables.md')
    file_hashes.update({f:old.SHA(OUT/f) for f in source})
    out=dict(status='PASS',source_sha256=file_hashes,checker_sha256=old.SHA(Path(__file__)),independent_sorter_sha256=old.SHA(PREVIOUS),scope='All original controlled issued A and four-state probabilities, actual SHA A holdout, six unique hours for each A-only or two-direction exclusive schedule, first-release A and released-pair likelihoods, complete-assessment scores, min/max consistent same-hour completions given feedback, A-support versus legacy/root/bank, all prespecified law and availability control intervals, and all source work by phase.',
        law_availability_seed_paths=cnt,score_rows=paths*len(WINDOWS),schedule_rows=paths*len(WINDOWS)*2,first_releases=oper*216,
        directed_assignments=paths*192*2*6,feedback_bound_rows=cnt*len(D)*len(WINDOWS)*4,same_scenario_intervals=same,availability_intervals=cross,
        peak_abs_mean_interval_discrepancy=max(e1,e2),native_seed_cost_rows=oper,phase_cost_rows=4*oper,display_cells=check_tables(allmetrics,display,exported,mask),delayed_subgroup_permanent=pp)
    usage=resource.getrusage(resource.RUSAGE_SELF)
    out['verification_cost']=dict(wall_seconds=perf_counter()-start,user_cpu_seconds=usage.ru_utime-cpu.ru_utime,system_cpu_seconds=usage.ru_stime-cpu.ru_stime,
        condition_wall_seconds=cost_times,scope='One serial read-only audit from main entry through all checks and hashing, before receipt serialization. Per-condition includes compressed case and event hashes, I/O, scoring, bounds and resource reconciliation. CPU times are process user and system time.',
        rank_tie_hashes=192*128,holdout_hashes=len(SEEDS)*192*64,A_candidates_sorted=paths*192*64,exclusive_directional_candidates_sorted=paths*192*128,
        joint_states_considered_for_bounds=cnt*len(D)*192*64*4,scalar_first_release_A_or_joint_loss_cells_compared=oper*216*5)
    out['verification_cost']['phase_counter_cells_compared']=oper*4*(len(readers[-1].header)-6)
    (HERE/'schedule_verification.json').write_text(json.dumps(out,indent=2)+'\n')
    print({k:out[k] for k in ('status','directed_assignments','first_releases','same_scenario_intervals','phase_cost_rows')})


if __name__=='__main__':main()
