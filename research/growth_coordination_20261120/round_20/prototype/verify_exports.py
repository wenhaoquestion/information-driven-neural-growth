"""Independent reconciliation of the structural exports to original events and forecast panels."""
import csv
import gzip
import hashlib
import itertools
import json
from collections import Counter
from contextlib import ExitStack
from pathlib import Path

import numpy as np

HERE=Path(__file__).resolve().parent
OUT=HERE/'results'
WINDOWS={'full':(24,216),'stable':(24,56),'changed':(56,216),'early':(56,72),'late':(72,216)}
GRID=(-1.5,-1.,-.5,-.25,-.125,0.,.125,.25,.5,1.,1.5)
METRICS=('latent_joint','latent_conditional','expected_joint','expected_conditional','complete_joint','complete_direction',
         'observed','north_single_observed','south_single_observed','north_single_latent_joint','south_single_latent_joint','neither_latent_joint')
N=Counter()
MAX=Counter()


def sha(p):
    with p.open('rb') as f:return hashlib.file_digest(f,'sha256').hexdigest()


def verify(row,k,v):
    obtained=row[k]
    if v is None:assert obtained=='',(k,obtained)
    elif isinstance(v,(float,np.floating)):
        err=abs(float(obtained)-v);MAX[k]=max(MAX[k],err)
        assert err<1e-8,(k,obtained,v,err)
    elif isinstance(v,str):assert obtained==v,(k,obtained,v)
    else:assert int(obtained)==v,(k,obtained,v)


def fields(row,values):
    for k,v in values.items():verify(row,k,v)


def local_truth(tree,law,changed,roles):
    coords=[]
    def capture(node):
        if node[0]==0:return 1
        coords.append(node[1]);return capture(node[2])+capture(node[3])
    leaves=capture(tree);p=set(coords);typ=law if changed else 'stationary'
    target={'hetero':{roles['A']},'interaction':{roles['A'],roles['B']}}.get(typ,set())
    axes=sorted(target|p)
    values={};sse=0.
    for x in itertools.product((0,1),repeat=len(axes)):
        atoms=dict(zip(axes,x));node=tree
        while node[0]==1:node=node[2+atoms[node[1]]]
        value=GRID[node[1]]
        truth=(np.prod([2*atoms[k]-1 for k in target]) if target else int(typ=='uniform'))
        sse+=(value-truth)**2;values[x]=value
    effective={j for i,j in enumerate(axes) if any(val!=values[x[:i]+(1-x[i],)+x[i+1:]] for x,val in values.items())}
    return (leaves,bool(p&target),bool(p-target),bool(effective&target),bool(effective-target),sse/len(values),sse==0)


def sums(p,labels,theta,read):
    states=np.array([[0,0],[1,0],[0,1],[1,1]],dtype=np.int8)
    agree=((read[...,None,:]<0)|(read[...,None,:]==states)).all(-1)
    joint=-np.log(p);cond=np.zeros_like(joint);cond[...,1:3]=-np.log(p[...,1:3])+np.log(p[...,1:3].sum(-1))[...,None]
    obs=-np.log(np.where(agree,p,0.).sum(-1));cj=np.take_along_axis(joint,labels[...,None],-1)[...,0]
    cd=np.take_along_axis(cond,labels[...,None],-1)[...,0]
    count=(read>=0).sum(-1);north=(count==1)&(read[...,0]>=0);south=(count==1)&(read[...,1]>=0)
    masked=lambda a,b:np.where(b,a,0).sum(-1)
    return np.stack([cj.sum(-1),cd.sum(-1),(theta*joint).sum((-1,-2)),(theta*cond).sum((-1,-2)),masked(cj,count==2),
        masked(cd,count==2),obs.sum(-1),masked(obs,north),masked(obs,south),masked(cj,north),masked(cj,south),masked(cj,count==0)],axis=-1)


def hasdelay(b):
    where=np.where(b)[0];return int(where.min()) if where.size else None


def audit_seed(rec,data,manifest,readers):
    modes=manifest['policies'];gated=manifest['search_policies'];native=manifest['native_policies']
    seed=rec['seed'];law=rec['law'];scenario=rec['scenario'];roles=rec['coordinates'];cat=rec['tree_catalog']
    p=data('probabilities');given=data('released_labels');labels=data('label_states').astype(int);theta=data('true_probabilities');ids=data('tree_ids')
    shadows=data('shadow_probabilities');parents=data('parent_probabilities')
    def read(k,identity):
        r=next(readers[k]);fields(r,identity);N[k]+=1;return r
    unique={}
    for ci,d in enumerate(manifest['delays']):
        for mi,mode in enumerate(modes):
            nk=dict(law=law,scenario=scenario,seed=seed,delay=d,policy=mode);arm=rec['clocks'][str(d)]['policies'].get(mode,{})
            gate=mode in gated;discrete=mode in native and mode not in ('bank_cc','bank_oo')
            if gate:
                gi=gated.index(mode);a=sums(p[ci,mi],labels,theta,given);b=sums(shadows[ci,gi],labels,theta,given);c=sums(parents[ci,gi],labels,theta,given)
            role=6 if mode in ('co','oo','root_oo','immediate_oo') else 5
            rank={e['block_id']:e for e in arm.get('rankings',())}
            cstart=arm.get('commission') or {};wranks=cstart.get('warm_rankings',[])
            reviews=arm.get('reviews',[]);stages=arm.get('progress',[]);immediate=arm.get('immediate_edits',[])
            first_origins={}
            for sc,e in zip(arm.get('service_comparisons',[]),arm.get('split_service',[]),strict=True):
                o,t=sc['origin'],sc['block_id'];r=read('first',dict(**nk,origin=o,service_issue=t,source=sc['source']))
                base=sums(np.array(sc['parent_probabilities']),labels[t],theta[t],given[t]);trial=sums(np.array(sc['probabilities']),labels[t],theta[t],given[t]);v=base-trial
                for name,value in zip(METRICS,v):verify(r,'gain_'+name,value)
                fields(r,dict(complete=np.all(given[t]>=0,axis=1).sum(),discordant=(np.all(given[t]>=0,axis=1)&np.isin(labels[t],[1,2])).sum(),native_gain=e['gain_over_parent'],
                    tree_id=cat.index(sc['tree']),parent_tree_id=cat.index(sc['parent_tree']),terminal_release=e['terminal']))
                assert abs(v[role]-e['gain_over_parent'])<1e-8
                if sc['source']=='confirmed':first_origins[o]=(t,v)
            by_origin={}
            for stage in stages:
                t=stage['block_id'];o=stage['origin'];rk=rank[o];by_origin.setdefault(o,[]).append(stage)
                r=read('stage',dict(**nk,origin=o,stage_issue=t,stage_index=stage['shadow_index'],edit=rk['edit']))
                inc=a[t]-b[t];par=c[t]-b[t] if rk['edit']=='split' else None
                mask=given[t]>=0
                fields(r,dict(used=stage['used'],discarded=stage['discarded'],terminal=stage['terminal'],
                    complete=mask.all(-1).sum(),discordant=(mask.all(-1)&np.isin(labels[t],[1,2])).sum(),
                    north_only=(mask[:,0]&~mask[:,1]).sum(),south_only=(mask[:,1]&~mask[:,0]).sum(),neither=(~mask.any(-1)).sum()))
                for name,i in zip(METRICS,range(len(METRICS))):
                    verify(r,'gain_'+name,inc[i]);verify(r,'gain_over_parent_'+name,par[i] if par is not None else None)
                if stage['used']:assert abs(inc[role]-stage['gain'])<1e-8

            for e in reviews:
                o=e['origin'];hist=rank[o]
                r=read('edits',dict(**nk,origin=o,decisive_origin=e['block_id'],effective_issue=e['effective_issue_id'],edit=e['edit'],reason=e['reason']))
                keep=[s['block_id'] for s in by_origin[o] if s['used']];retire=[s['block_id'] for s in by_origin[o] if s['discarded']]
                assert keep+retire==e['issued_issue_ids']
                parent=e['edit']=='split'
                fields(r,dict(issued=len(by_origin[o]),used=len(keep),discarded=len(retire),complete=int((given[keep]>=0).all(-1).sum()),
                    discordant=int(((given[keep]>=0).all(-1)&np.isin(labels[keep],[1,2])).sum()),
                    north_only=int(((given[keep,:,0]>=0)&(given[keep,:,1]<0)).sum()),south_only=int(((given[keep,:,1]>=0)&(given[keep,:,0]<0)).sum()),
                    neither=int((given[keep]<0).all(-1).sum()),terminal=e['terminal'],installed=e['installed'],qualified=e['qualified'],
                    release_before_issue=e['release_before_issue'],incumbent_id=cat.index(e['incumbent_tree']),nominee_id=cat.index(e['nominee_tree']),
                    parent_id=cat.index(e['parent_tree']) if e['parent_tree'] is not None else None,history_gain=hist['incumbent_loss']-hist['winner_loss'],
                    history_gain_over_parent=hist['parent_history_loss']-hist['winner_loss'] if parent else None))
                inc=(a[keep]-b[keep]).sum(0);pg=(c[keep]-b[keep]).sum(0) if parent else None
                original=e['issued_issue_ids']
                cumulative=np.cumsum(a[original]-b[original],axis=0)
                for name,ix in [('complete',5),('observed',6),('latent',0)]:
                    cross=np.flatnonzero(abs(cumulative[:,ix])>=np.log(10))
                    if len(cross):
                        when=int(cross[0])+1;why='upper' if cumulative[when-1,ix]>0 else 'lower'
                    else:
                        when=len(original);why='horizon' if when==4 else 'terminal_censored' if original[-1]==215 else 'unissued_censored'
                    verify(r,'same_shadow_'+name+'_reason',why);verify(r,'same_shadow_'+name+'_stages',when)
                st,fg=first_origins.get(o,(None,None));verify(r,'first_service',st)
                for i,m in enumerate(METRICS):
                    verify(r,'confirmation_gain_'+m,inc[i]);verify(r,'confirmation_gain_over_parent_'+m,pg[i] if parent else None)
                    verify(r,'first_service_gain_over_parent_'+m,None if fg is None else fg[i])
            if discrete:
                info=[]
                for t,ti in enumerate(ids[ci,mi]):
                    loc=(t>=56,int(ti))
                    if loc not in unique:unique[loc]=local_truth(cat[ti],law,t>=56,roles)
                    info.append(unique[loc])
                info=np.array(info);correct=info[:,6].astype(bool)
            elif mode=='truth':correct=np.ones(216,bool)
            else:
                prob=p[ci,mi];corr=prob[...,1]*(theta[...,1]+theta[...,2])-theta[...,1]*(prob[...,1]+prob[...,2])
                correct=(np.abs(corr).max(-1)<1e-13)
                assert not correct[24:].any()
            for w,(lo,hi) in WINDOWS.items():
                identify=dict(**nk,window=w,issues=hi-lo)
                r=read('service',identify);s=read('search',identify)
                active=info[lo:hi] if discrete else None
                fun=correct[lo:hi];whole=fun.copy()
                if law=='volume' and mode!='truth':whole[np.arange(lo,hi)>=56]=False
                fields(r,dict(tree_issues=(hi-lo)*int(discrete),correct_conditional_issues=fun.sum(),conditional_censored=not fun.any(),
                    first_correct_conditional_delay=hasdelay(fun),correct_full_joint_issues=whole.sum(),full_joint_censored=not whole.any(),first_correct_full_joint_delay=hasdelay(whole)))
                names=['leaf_sum','signal_predicate_issues','nuisance_predicate_issues','effective_signal_predicate_issues','effective_nuisance_predicate_issues']
                for i,m in enumerate(names):verify(r,m,int(active[:,i].sum()) if discrete else None)
                grown=active[:,0]>1 if discrete else None
                fields(r,dict(multileaf_issues=grown.sum() if discrete else None,never_served_split=not grown.any() if discrete else None,
                    first_multileaf_delay=hasdelay(grown) if discrete else None,full_cube_offset_mse=float(active[:,5].mean()) if discrete else None))
                within=lambda t:lo<=t<hi
                rr=[e for e in reviews if within(e['origin'])];done=[e for e in reviews if within(e['block_id'])]
                allrank=[v for t,v in rank.items() if within(t)];sh=[v for v in stages if within(v['block_id'])]
                installed=[e for e in reviews if e['installed'] and within(e['effective_issue_id'])]
                allimm=[e for e in immediate if within(e['block_id'])]
                ww=[v for v in wranks if v['strict'] and within(v['block_id'])]
                all_edits=[(v['effective_issue_id'],v['edit'],v['predicate']) for v in installed+allimm]+[(24,'split',v['predicate']) for v in ww]
                def is_signal(t,j):
                    if t<56:return False
                    return (law=='hetero' and j==roles['A']) or (law=='interaction' and j in (roles['A'],roles['B']))
                sig=sum(is_signal(t,j) for t,k,j in all_edits if k=='split')
                ns=sum(k=='split' for _,k,_ in all_edits)
                nw=cstart.get('tree')
                fields(s,dict(commission_leaves=(local_truth(nw,law,False,roles)[0] if nw is not None and discrete else None),
                    warm_search_steps=len(wranks),warm_splits=len(ww),warm_supported_split_options=sum(x['eligible_splits'] for x in wranks),
                    warm_unsupported_split_options=sum(x['ineligible_splits'] for x in wranks),rankings=len(allrank),strict_rankings=sum(x['strict'] for x in allrank),
                    candidates=sum(x['candidate_count'] for x in allrank),supported_split_options=sum(x['eligible_splits'] for x in allrank),
                    unsupported_split_options=sum(x['ineligible_splits'] for x in allrank),ineligible_child_fits=sum(x['ineligible_split_candidates'] for x in allrank),distinct_discordant_partitions=sum(x['distinct_partitions'] for x in allrank),
                    distinct_objective_partitions=sum(x['distinct_score_partitions'] for x in allrank),nominations=len(rr),installed=len(installed),
                    terminal_reviews=sum(x['terminal'] for x in done),terminal_qualified=sum(x['terminal'] and x['qualified'] for x in done),
                    issued_shadows=len(sh),used_shadows=sum(x['used'] for x in sh),discarded_shadows=sum(x['discarded'] for x in sh),
                    immediate_edits=len(allimm),confirmed_splits=sum(x['edit']=='split' for x in installed),signal_split_edits=sig,nuisance_split_edits=ns-sig))
                for code in ('upper','lower','horizon','terminal_censored'):verify(s,code,sum(x['reason']==code for x in done))
                for ed in ('split','refit','merge'):
                    verify(s,ed+'_nominations',sum(x['edit']==ed for x in rr));verify(s,ed+'_edits',sum(k==ed for _,k,_ in all_edits))
                fields(r,dict(no_confirmed_splits=not any(x['edit']=='split' for x in installed),no_split_edits=(ns==0)))


def main():
    manifest=json.loads((OUT/'controlled.json').read_text())
    paths={'search':'structure_search.csv','service':'structure_service.csv','edits':'structure_reviews.csv.gz','first':'structure_first_service.csv.gz','stage':'structure_stage_evidence.csv.gz'}
    with ExitStack() as stack:
        readers={k:csv.DictReader(stack.enter_context((gzip.open if n.endswith('.gz') else open)(OUT/n,'rt'))) for k,n in paths.items()}
        for law,scenario in itertools.product(manifest['laws'],manifest['scenarios']):
            stem=law+'_'+scenario
            with np.load(OUT/(stem+'.npz')) as pack,gzip.open(OUT/(stem+'.jsonl.gz'),'rt') as stream:
                for line in stream:
                    rec=json.loads(line)
                    def get(k):return pack[f"seed_{rec['seed']}_{k}"]
                    audit_seed(rec,get,manifest,readers);N['streams']+=1
            print('independent structural reconciliation',stem,flush=True)
        for it in readers.values():assert next(it,None) is None
    assert N['streams']==288 and N['search']==N['service']==37440
    receipt=dict(status='PASS',counts=dict(N),controlled_sha256=sha(OUT/'controlled.json'),audit_source_sha256=sha(Path(__file__)),
        structural_source_sha256=sha(HERE/'structure.py'),files={n:sha(OUT/n) for n in (*paths.values(),'structural_report.md')},
        max_absolute_discrepancy=max(MAX.values()),
        method='Independent enumeration over each tree’s active and true coordinates, direct per-state joint/conditional/marginal loss cubes, first-release gains and event-by-event control flow and denominators. Compatible-state likelihood from different source code for all original forecasts and all 288 streams. Native gain uses only the originally released partial labels. The assessor alone uses the withheld joint outcome.')
    (OUT/'structure_verification.json').write_text(json.dumps(receipt,indent=2)+'\n');print(N)


if __name__=='__main__':main()
