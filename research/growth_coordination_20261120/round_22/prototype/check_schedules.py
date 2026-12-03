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
LAWS=('common_subgroup','common','persistent','transient','stationary');MASKS=('permanent',)
MODES=('base','warm_root','warm_tree','topology','immediate','original','unguarded','guarded','unguarded_no_fallback','guarded_no_fallback','root','bank','truth')
ORDER=('guarded','unguarded','guarded_no_fallback','unguarded_no_fallback','original','root','bank','immediate','topology','warm_tree','warm_root','base','truth')
SEEDS=tuple(range(92200,92224));D=(2,1);SCHED=('a_busy','exclusive')
MATCHED=('unguarded','guarded','unguarded_no_fallback','guarded_no_fallback')
WINDOWS=dict(full=(24,216),stable=(24,56),changed=(56,216),phase_one=(56,120),phase_two=(120,216),early_phase_one=(56,72),early_phase_two=(120,136),transient_after=(72,216))
BLOCK_FIELDS=('held_a_loss','held_positive_loss','held_negative_loss','held_expected_a_loss','all_a_loss','all_joint_loss')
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
        a[t]=[hashlib.sha256(f'R22-A|{seed}|{t}|{i}'.encode()).digest()[0]<64 for i in range(64)]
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
    for mi in (7,6):
        for si in (0,1):
            ids=directed[mi,si];selected[mi,si]=by_hour(ids,(ids%2).astype(int),-1)
    span={k:[np.full(latent.shape,np.inf),np.full(latent.shape,-np.inf),np.zeros(latent.shape)] for k in kind}
    for st in range(4):
        ya=st%2;yb=st//2;allowed=((visible[...,0]==ya)|(visible[...,0]<0))&((visible[...,1]==yb)|(visible[...,1]<0))
        vals=[((np.log(aa)-np.log(ab)) if ya else (np.log1p(-aa)-np.log1p(-ab)))*target,np.log(pa[...,st])-np.log(pb[...,st])]
        for si in (0,1):
            predicate=lambda sel:(sel>=0)&(bool(ya) if si==0 else (sel+1==st))
            vals.append(predicate(selected[7,si]).astype(int)-predicate(selected[6,si]).astype(int))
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
        shadows=len(arm['progress']),discarded=sum(s['discarded'] for s in arm['progress']),confirmed_splits=sum(r['installed_role']=='T' and r['edit']=='split' for r in arm['reviews']),
        service=len(arm['split_service']),warm_reread_bytes=cut['cut_reread_bytes'],history_reread_bytes=live['history_reread_bytes'],
        fit_rows=total['fit_a_rows'],score_offset_rows=total['score_offset_rows'],candidate_rows=total['candidate_score_rows'],
        bank_expert_rows_scored=total['bank_expert_rows_scored'],bank_expert_rows_issued=total['bank_expert_rows_issued'],
        original_a_scores=total['original_a_score_rows'],lift_rows=total['joint_lift_rows'],**row['timing'][str(d)][m])
    extra={k:total[k] for k in summary[str(d),m] if k not in metrics}
    assert len(extra)==28 and all(k in warm for k in extra)
    expected=check_gate_costs(m,arm,ya)
    old.compare(expected,{k:extra[k] for k in expected},(m,d,'gate costs'))
    old.compare({**metrics,**extra},summary[str(d),m],(m,d,'resources'))

def one(group,z,saved,row,held_expected,order,readers,blocks):
    law,sc,seed=group;get=lambda k:z[f'seed_{seed}_{k}'];p=get('probabilities');a=get('a_probabilities')
    theta=get('true_probabilities');m=get('true_a');state=get('label_states').astype(int);labels=get('labels');feedback=get('released_labels')
    held=get('assessment_mask').astype(bool);allow=get('visible_mask');assert get('native_valid').all();np.testing.assert_array_equal(held,held_expected)
    assert sc=='permanent'
    b_known=np.ones((216,64),bool);b_known[24:]=False
    np.testing.assert_array_equal(allow,np.stack((~held,b_known),axis=-1));np.testing.assert_array_equal(feedback,np.where(allow,labels.astype(np.int8),-1))
    np.testing.assert_array_equal(state,labels[...,0].astype(int)+2*labels[...,1])
    assert np.max(abs(a-p[...,1]-p[...,3]))<3e-15
    v={k:saved[f'{law}_{sc}_{seed}_{k}'] for k in ('assignments','hits','expected_hits','issued_probability','withheld_a')}
    ss,dd,bb,ww,ff=[r.get(group,k) for r,k in zip(readers,[('delay','window','policy'),('delay','window','policy','schedule'),
                    ('delay','window','metric'),('delay','policy'),('delay','policy','phase')])]
    n=len(D)*len(WINDOWS);assert len(ss)==len(MODES)*n and len(dd)==2*len(ss) and len(bb)==4*n and len(ww)==24 and len(ff)==96
    metrics=np.empty((2,len(WINDOWS),len(MODES),len(MET)));primary={}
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
            blocks.compare(group,d,name,held[24:],state[24:],fields,acts)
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
                if w=='full':
                    primary[d,name]=score
        support=bounds(p[ci,7,24:],p[ci,6,24:],a[ci,7,24:],a[ci,6,24:],v['assignments'][ci],feedback[24:],state[24:],held[24:])
        for (w,(start,stop)),(name,x) in product(WINDOWS.items(),support.items()):
            seg=slice(start-24,stop-24);actual={k:float(z[seg].sum()) for k,z in zip(('low','high','latent'),x)}
            old.compare(actual,bb[str(d),w,name],(group,d,w,name))
    def display(d):
        return [dd[str(d),'full','guarded','a_busy']['different_hours'],dd[str(d),'full','guarded','exclusive']['different_hours'],
                dd[str(d),'full','guarded','exclusive']['flipped_directions'],bb[str(d),'full','exclusive_hit_gain']['low'],bb[str(d),'full','exclusive_hit_gain']['high']]
    return metrics,primary,np.array([display(d) for d in D])



def intervals(values):
    a=np.mean(values);delta=1.96*np.sqrt(np.sum((values-a)**2)/(len(values)*(len(values)-1)))
    return dict(n=len(values),mean=float(a),lo=float(a-delta),hi=float(a+delta),positive=int((values>1e-8).sum()),
                tied=int((abs(values)<=1e-8).sum()),negative=int((values< -1e-8).sum()))



def check_gate_costs(mode,arm,ya):
    """Replay the operand identities, pricing slots and four choices from the archived events."""
    from collections import defaultdict
    from math import log
    whole,increment=log(20),log(10);paid=mode in ('guarded','unguarded','guarded_no_fallback')
    prefix='operating_parent_' if paid else 'audit_parent_'
    extra_names=[prefix+unit for prefix in ('operating_parent_','audit_parent_') for unit in ('issue_rows','new_forecast_rows','forecast_bytes','loss_rows','new_loss_rows')]
    extra_names+=('split_stages_priced incremental_gain_subtractions parent_gain_subtractions matched_split_closures assessor_dispositions '
                  'operating_dispositions unmatched_original_closures split_installs parent_installs retained_split_reviews terminal_split_choices '
                  'terminal_parent_choices matched_service_rows matched_service_extra_forecast_rows matched_service_extra_forecast_bytes '
                  'matched_service_loss_slots matched_service_extra_loss_rows retained_service_panels').split()
    C=Counter(dict.fromkeys(extra_names,0));stage={s['block_id']:s for s in arm['progress']};noms={r['origin']:r for r in arm['reviews']}
    for s in arm['progress']:
        r=noms[s['origin']]
        if r['edit']!='split':continue
        t=s['block_id'];n=len(ya[t]);valid=int((ya[t]>=0).sum());distinct=r['parent_tree']!=r['incumbent_tree']
        C[prefix+'issue_rows']+=n;C[prefix+'new_forecast_rows']+=n*distinct;C[prefix+'forecast_bytes']+=n*distinct*40
        if s['used']:
            C[prefix+'loss_rows']+=valid;C[prefix+'new_loss_rows']+=valid*distinct
            for k in ('split_stages_priced','incremental_gain_subtractions','parent_gain_subtractions'):C[k]+=1
    for r in arm['reviews']:
        if r['edit']!='split':continue
        ll=(r['incumbent_loss'],r['parent_loss'],r['nominee_loss'])
        ti,tp,pi=ll[0]-ll[2],ll[1]-ll[2],ll[0]-ll[1]
        np.testing.assert_allclose((ti,tp,pi),[r['gain_ti'],r['gain_tp'],r['gain_pi']],rtol=1e-10,atol=1e-10)
        if r['cumulative_known_a'] and ti>=whole:matched='upper'
        elif r['cumulative_known_a'] and ti<=-whole:matched='lower'
        elif r['panels_used']==4:matched='horizon'
        elif r['terminal'] and len(r['issued_issue_ids'])==r['panels_used']:matched='terminal_censored'
        else:matched=None
        assert r['matched_close_reason']==matched
        if matched in ('upper','lower','horizon'):
            C['matched_split_closures']+=1
            C['operating_dispositions']+=int(mode in MATCHED);C['assessor_dispositions']+=4-int(mode in MATCHED)
            roles={m:'T' if ti>=whole and (not m.startswith('guarded') or tp>=increment) else
                      'P' if 'no_fallback' not in m and pi>=whole else 'I' for m in MATCHED}
        else:
            roles=dict.fromkeys(MATCHED,'censored' if matched else 'pending')
            C['unmatched_original_closures']+=int(mode not in MATCHED)
        assert r['dispositions']==roles
        role=r['decision_role'];installed=r['installed_role']
        C['split_installs']+=int(installed=='T');C['parent_installs']+=int(installed=='P')
        C['retained_split_reviews']+=int(role=='I' and not r['terminal'])
        C['terminal_split_choices']+=int(role=='T' and r['terminal'])
        C['terminal_parent_choices']+=int(role=='P' and r['terminal'])
    groups=defaultdict(list)
    for e in arm['service_comparisons']:groups[e['block_id']].append(e)
    nll=lambda v,y:-np.where(y==1,np.log(v),np.where(y==0,np.log1p(-v),0)).sum()
    service_losses=iter(arm['split_service'])
    for t,recs in groups.items():
        n=len(ya[t]);valid=(ya[t]>=0).sum();cache={repr(recs[0]['served_tree']):'served'};priced={'served'}
        if t in stage:
            s=stage[t];r=noms[s['origin']]
            tokens=[]
            for name in ('nominee','parent'):
                tree=r[name+'_tree']
                if tree is not None:
                    key=repr(tree);token='served' if tree==recs[0]['served_tree'] else 'shadow_'+name
                    cache.setdefault(key,token);tokens.append(token)
            if s['used']:priced.update(tokens)
        prior={}
        for j,e in enumerate(recs):
            if e['source'] not in ('warm','immediate'):continue
            for name in ('nominee','parent'):
                key=repr(e[name+'_tree'])
                token='served' if e[name+'_tree']==e['served_tree'] else ('prior',j,name)
                prior[j,name]=token;cache.setdefault(key,token)
        for j,e in enumerate(recs):
            C['matched_service_rows']+=n;C['retained_service_panels']+=int(e['source']=='retained')
            C['matched_service_loss_slots']+=3*valid
            released=next(service_losses);assert released['origin']==e['origin'] and released['block_id']==t
            for name in ('incumbent','parent','nominee'):
                key=repr(e[name+'_tree'])
                if key not in cache:
                    cache[key]=('next',key)
                    C['matched_service_extra_forecast_rows']+=n;C['matched_service_extra_forecast_bytes']+=n*40
                token=prior.get((j,name),cache[key])
                if token not in priced:
                    priced.add(token);C['matched_service_extra_loss_rows']+=valid
                p=np.asarray(e[name+'_a_probabilities']);q=np.asarray(e[name+'_probabilities'])
                assert np.max(abs(p-q[:,1]-q[:,3]))<3e-15
                assert abs(nll(p,ya[t])-released[name+'_loss'])<1e-10
    assert next(service_losses,None) is None
    return dict(C)


class BlockReader:
    def __init__(self):
        self.f=gzip.open(OUT/'block_scores.csv.gz','rt');self.rows=csv.reader(self.f)
        assert next(self.rows)==['law','scenario','seed','delay','policy','issue','held_n','held_positive','held_negative',*BLOCK_FIELDS,'a_busy_hits','exclusive_hits']
        self.n=0
    def compare(self,group,d,policy,mask,y,losses,actions):
        prefix=[group[0],group[1],str(group[2]),str(d),policy];got=[]
        for b in range(192):
            r=next(self.rows);assert r[:5]==prefix and int(r[5])==b+24;got.append(r[6:])
        actual=np.asarray(got,float)
        positive=((y%2==1)&mask).sum(axis=1)
        expected=[mask.sum(axis=1),positive,mask.sum(axis=1)-positive,*[losses[k][24:] for k in BLOCK_FIELDS],
                  *[actions[k]['hits'] for k in SCHED]]
        np.testing.assert_allclose(actual,np.stack(expected,axis=1),rtol=0,atol=4e-12)
        self.n+=len(got)
    def close(self):
        assert next(self.rows,None) is None;self.f.close()


FACTORS=('guard_with_fallback','guard_without_fallback','fallback_with_guard','fallback_without_guard','interaction')

def series(values,law,d,w,mode,metric):
    return values[law][:,D.index(d),tuple(WINDOWS).index(w),MODES.index(mode),MET.index(metric)]


def delta(values,law,d,w,m,n,k):
    v=series(values,law,d,w,m,k)-series(values,law,d,w,n,k)
    return v if k.endswith('hits') else -v


def factorial(values,law,d,w,contrast,k):
    g,u,gn,un=ORDER[:4]
    pair=dict(guard_with_fallback=(g,u),guard_without_fallback=(gn,un),fallback_with_guard=(g,gn),fallback_without_guard=(u,un))
    if contrast=='interaction':return delta(values,law,d,w,g,u,k)-delta(values,law,d,w,gn,un,k)
    return delta(values,law,d,w,*pair[contrast],k)


def check_intervals(values,fx):
    filename='factorial_intervals.csv' if fx else 'paired_intervals.csv'
    seen=set();peak=0.
    with (OUT/filename).open() as f:
        for r in csv.DictReader(f):
            l,s,d,w,k=r['law'],r['scenario'],int(r['delay']),r['window'],r['metric'];assert s=='permanent'
            pair=(r['contrast'],) if fx else (r['policy'],r['reference'])
            z=(factorial if fx else delta)(values,l,d,w,*pair,k);stats=intervals(z);key=(l,d,w,pair,k)
            assert key not in seen;seen.add(key)
            other={name:float(r[name]) for name in stats};old.compare(stats,other,key)
            peak=max(peak,abs(stats['mean']-other['mean']))
    combos=[(k,) for k in FACTORS] if fx else list(combinations(ORDER,2))
    assert seen==set(product(LAWS,D,WINDOWS,combos,MET))
    return len(seen),peak


CLASSES=dict(All=('held_a_loss','held_n'),Busy=('held_positive_loss','held_positive'),Quiet=('held_negative_loss','held_negative'))


def check_primary(primary):
    orig=json.loads((OUT/'primary_scores.json').read_text());records={}
    for d,ref in product(D,ORDER[1:]):
        for metric,count in CLASSES.values():
            got=orig[str(d)][ref][metric]
            guarded=np.array([v[d,'guarded'][metric] for v in primary]);reference=np.array([v[d,ref][metric] for v in primary]);n=sum(v[d,ref][count] for v in primary)
            actual=dict(readings=n,candidate_loss=guarded.sum(),reference_loss=reference.sum(),gain=(reference-guarded).sum(),gain_per_reading=(reference-guarded).sum()/n)
            old.compare(actual,{k:got[k] for k in actual},(d,ref,metric));target=intervals(reference-guarded)
            old.compare(target,{k:float(got['estimate'][k]) for k in target},(d,ref,metric))
            if ref=='unguarded':
                records.setdefault(str(d),{})[metric]={**{k:float(x) for k,x in actual.items()},**target}
    count=0;seen=set()
    with (OUT/'primary_seeds.csv').open() as f:
        for r in csv.DictReader(f):
            d,ref,seed=int(r['delay']),r['reference'],int(r['seed']);key=d,ref,seed
            assert key not in seen;seen.add(key)
            data=primary[SEEDS.index(seed)];left=data[d,'guarded'];right=data[d,ref]
            a={k:left[k] for k in ('held_n','held_positive','held_negative')}
            for k in ('held_a_loss','held_positive_loss','held_negative_loss','held_expected_a_loss'):
                a[k+'_candidate']=left[k];a[k+'_reference']=right[k];a[k+'_gain']=right[k]-left[k]
            a['gain_per_held_reading']=a['held_a_loss_gain']/a['held_n']
            old.compare(a,{k:float(x) for k,x in r.items() if k not in ('delay','reference','seed')},key)
            count+=1
    assert seen==set(product(D,ORDER[1:],SEEDS))
    return records,orig,count


def check_tables(values,hours,primary,held_count):
    import re
    laws=dict(zip(('Common shift then subgroup','Common shift','Persistent subgroup','Short-lived subgroup','Stationary'),LAWS))
    policies=dict(zip(('Base','Fixed warm root','Fixed warm tree','Warm topology, refitted','Immediate growth','Original log(10) gate','Unguarded with fallback','Parent-tested with fallback','Unguarded without fallback','Parent-tested without fallback','Refitted A root','Fixed A bank','Generating law'),MODES))
    section=sub='';cells=rows=0
    def val(raw,expected,dec=2):
        nonlocal cells
        assert abs(float(raw.replace(',',''))-expected)<=0.5*10**(-dec)+ATOL,(section,sub,raw,expected)
        cells+=1
    def iv(raw,v):
        m=re.fullmatch(r'([+0-9.-]+) \[([+0-9.-]+), ([+0-9.-]+)\]',raw);assert m,raw
        z=intervals(v)
        for k,f in zip(('mean','lo','hi'),m.groups()):val(f,z[k])
        return z
    for line in (OUT/'tables.md').read_text().splitlines():
        if line.startswith('## '):section=line[3:];continue
        if line.startswith('### '):sub=line[4:];continue
        if not line.startswith('|'):continue
        r=[x.strip() for x in line.strip(' |').split('|')]
        if r[0] in ('---','Law','Reference','Policy'):continue
        if section.startswith('Parent-tested minus'):
            d=int(sub[0]);l=laws[r[0]];z=lambda k:delta(values,l,d,'full','guarded','unguarded',k)
            est=iv(r[1],z('held_a_loss'));assert list(map(int,r[2].split('/')))==[est[k] for k in ('positive','tied','negative')]
            val(r[3],sum(z('held_a_loss'))/held_count,6)
            for cell,k in zip(r[4:],('held_expected_a_loss','a_busy_hits','a_busy_expected_hits')):iv(cell,z(k))
        elif section=='Common shift followed by a subgroup':
            d=int(sub[0]);ref=policies[r[0]];k=CLASSES[r[1]][0];got=primary[str(d)][ref][k]
            for cell,fn,dec in zip(r[2:7],('readings','candidate_loss','reference_loss','gain','gain_per_reading'),(0,2,2,2,6)):val(cell,got[fn],dec)
            iv(r[7],delta(values,LAWS[0],d,'full','guarded',ref,k))
        elif section=='When the loss difference appeared':
            for cell,k in zip(r[2:],('held_a_loss','held_expected_a_loss','a_busy_hits','exclusive_hits')):
                iv(cell,delta(values,laws[r[0]],int(sub[0]),r[1],'guarded','unguarded',k))
        elif section=='Matched factorial comparisons':
            for cell,k in zip(r[2:],('held_a_loss','held_expected_a_loss','a_busy_hits')):
                iv(cell,factorial(values,laws[r[0]],int(sub[0]),'full',r[1],k))
        elif section=='Policy totals':
            for ix,d in enumerate(D):
                for j,k in enumerate(('held_a_loss','held_expected_a_loss','all_joint_loss','a_busy_hits','a_busy_expected_hits')):
                    val(r[1+5*ix+j],series(values,laws[sub],d,'full',policies[r[0]],k).mean())
        elif section=='Which hours changed under the guard':
            l,d=laws[r[0]],int(r[1]);mean=hours[l][:,D.index(d)].mean(axis=0)
            for cell,v in zip(r[2:5],mean[:3]):val(cell,v)
            iv(r[5],delta(values,l,d,'full','guarded','unguarded','exclusive_hits'))
            for c,v in zip(r[6].strip('[]').split(', '),mean[3:]):val(c,v)
        else:raise AssertionError(section)
        rows+=1
    assert rows==10+72+40+50+65+10,rows
    return dict(rows=rows,numeric=cells)

def main():
    start=perf_counter();cpu=resource.getrusage(resource.RUSAGE_SELF)
    man=json.loads((OUT/'controlled.json').read_text());resource_receipt=json.loads((OUT/'resource_verification.json').read_text())
    for name,sha in resource_receipt['files'].items():assert old.SHA(OUT/name)==sha
    names=('seed_scores.csv','seed_decisions.csv','feedback_bounds.csv','seed_resources.csv','phase_resources.csv')
    readers=[SeedFile(k) for k in names];block=BlockReader();order=old.tie_order();values={};hashes={};primary=None;hours={};times={}
    masks={s:holdout(s) for s in SEEDS}
    with np.load(OUT/'issued_schedules.npz',allow_pickle=False) as saved:
        assert len(saved.files)==len(LAWS)*len(SEEDS)*5
        for law in LAWS:
            t0=perf_counter();stem=law+'_permanent';grids=[];scores=[];service=[]
            case=OUT/(stem+'.npz');events=OUT/(stem+'.jsonl.gz')
            for f,k in ((case,'ledgers'),(events,'event_ledgers')):
                hashes[f.name]=old.SHA(f);assert hashes[f.name]==man[k][f.name]
            with np.load(case,allow_pickle=False) as orig,gzip.open(events,'rb') as lines:
                for seed,line in zip(SEEDS,lines,strict=True):
                    row=json.loads(line);group=(law,'permanent',seed)
                    assert tuple(row[k] for k in ('law','scenario','seed'))==group
                    grid,point,action=one(group,orig,saved,row,masks[seed],order,readers,block)
                    grids.append(grid);scores.append(point);service.append(action)
            if law==LAWS[0]:primary=scores
            values[law]=np.stack(grids);hours[law]=np.stack(service);times[law]=perf_counter()-t0
            print(law,'originals and native costs verified',flush=True)
    for r in readers:r.finish()
    block.close()
    paired,e1=check_intervals(values,False);fx,e2=check_intervals(values,True)
    pp,exported,seed_rows=check_primary(primary);held=sum(x.sum() for x in masks.values())
    tables=check_tables(values,hours,exported,held)
    counts=json.loads((OUT/'score_counts.json').read_text());cnt=len(SEEDS)*len(LAWS);paths=cnt*len(D)*len(MODES);oper=cnt*len(D)*(len(MODES)-1)
    expected=dict(seed_score_rows=paths*len(WINDOWS),decision_rows=paths*len(WINDOWS)*2,bound_rows=cnt*len(D)*len(WINDOWS)*4)
    assert counts==expected
    source=('controlled.json','issued_schedules.npz',*names,'paired_intervals.csv','factorial_intervals.csv','block_scores.csv.gz',
            'resource_verification.json','score_counts.json','primary_scores.json','primary_seeds.csv','tables.md')
    hashes.update({f:old.SHA(OUT/f) for f in source})
    controls={}
    for law in LAWS:
        controls[law]={str(d):{w:intervals(delta(values,law,d,w,'guarded','unguarded','held_a_loss')) for w in WINDOWS} for d in D}
    out=dict(status='PASS',source_sha256=hashes,checker_sha256=old.SHA(Path(__file__)),independent_sorter_sha256=old.SHA(PREVIOUS),
             scope='Original direct A and joint issues, released A and joint loss, held-out case/class and block loss, expected loss, all selected six-hour actions and their common-hour attribution, sharp completion bounds, all pairwise and matched factorial contrasts, displayed figures and all original-per-phase work including parent/shadow/three-function comparisons.',
             law_seed_paths=cnt,score_rows=expected['seed_score_rows'],schedule_rows=expected['decision_rows'],first_releases=oper*216,
             directed_assignments=paths*192*2*6,feedback_bound_rows=expected['bound_rows'],paired_intervals=paired,factorial_intervals=fx,
             primary_seed_reference_rows=seed_rows,block_score_rows=block.n,peak_abs_mean_interval_discrepancy=max(e1,e2),
             native_seed_cost_rows=oper,phase_cost_rows=4*oper,display_cells=tables,primary=pp,phase_and_negative_controls=controls)
    usage=resource.getrusage(resource.RUSAGE_SELF)
    out['verification_cost']=dict(wall_seconds=perf_counter()-start,user_cpu_seconds=usage.ru_utime-cpu.ru_utime,system_cpu_seconds=usage.ru_stime-cpu.ru_stime,
            condition_wall_seconds=times,scope='Single serial audit through checks and hashing, before serializing this receipt. Times include opening original compressed outcomes and forecasts. CPU time is local process user and system time.',
            rank_tie_hashes=192*128,holdout_hashes=len(SEEDS)*192*64,A_candidates_sorted=paths*192*64,exclusive_directional_candidates_sorted=paths*192*128,
            joint_states_considered_for_bounds=cnt*len(D)*192*64*4,scalar_first_release_loss_cells_compared=oper*216*5,
            phase_counter_cells_compared=oper*4*(len(readers[-1].header)-6),matched_gate_counters_per_path=28)
    (HERE/'schedule_verification.json').write_text(json.dumps(out,indent=2)+'\n')
    print({k:out[k] for k in ('status','directed_assignments','first_releases','paired_intervals','factorial_intervals','phase_cost_rows')})

if __name__=='__main__':main()
