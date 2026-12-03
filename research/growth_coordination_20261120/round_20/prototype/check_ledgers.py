"""Rebuild original latent cases, mask policy, four-state evidence, trees and issued schedules."""
from collections import Counter
from concurrent.futures import ProcessPoolExecutor
import csv
import gzip
import hashlib
import importlib.util
import json
import math
from pathlib import Path
import sys
import numpy as np
import meter_fixture as f
HERE=f.HERE;ROOT=HERE.parents[3];OUT=HERE/'results'
OLD=f.PRIOR.parent/'check_ledgers.py';sys.path.append(str(OLD.parent))
spec=importlib.util.spec_from_file_location('r19_tree_reconstruction',OLD);r=importlib.util.module_from_spec(spec);spec.loader.exec_module(r)
J,B,N,W,CLOCKS=r.J,r.B,r.N,r.W,r.CLOCKS;eq,near,digest=r.eq,r.near,r.digest
LAWS=('hetero','stationary','volume');SCENARIOS=('random','complete','observed_north','hidden_south');SEEDS=range(92000,92024);MODES=(*f.MODES,'truth')

def mask(seed,scenario,y):
    avail=np.ones(y.shape,bool)
    if scenario=='complete':return avail
    for t in range(W,B):
        for h in range(N):
            d=hashlib.sha256(f'R20-mask|{seed}|{t}|{h}'.encode()).digest()
            u,v=int.from_bytes(d[:8],'big'),int.from_bytes(d[8:16],'big')
            if scenario=='random':
                if u>=2**62:avail[t,h,1 if v<2**63 else 0]=False
            else:avail[t,h,1]=u<(7 if y[t,h,int(scenario=='hidden_south')] else 1)*2**61
    return avail

def stamp(tag,t,*parts):
    h=hashlib.sha256(tag.encode('ascii')+b'\x00'+int(t).to_bytes(4,'little',signed=True))
    for val in parts:h.update(np.ascontiguousarray(val).tobytes())
    return np.frombuffer(h.digest(),np.uint8)
def history_hash(t,inds,a):
    entries=[]
    for j in inds:entries.extend((np.array(j,dtype='<i4'),a['input_hash'][j],a['release_hash'][j]))
    return stamp('history',t,*entries)

class Tab(r.BlockTable):
    def __init__(self,ctx,last,warm,obs):
        super().__init__(ctx,last,warm,obs);self.rows=ctx.y[self.rowids].reshape(-1,2)
        self.complete=np.isin(self.rows,(0,1)).all(axis=-1)
        self.w=np.repeat(2**(-np.arange(len(self.rowids)-1,-1,-1)/4) if warm else np.ones(len(self.rowids)),N)

        self.constant=float(self.w@ctx.constant[self.rowids].ravel())

class Hist:
    def __init__(self,q,x,y):
        self.q=q;self.x=x;self.y=y
        rawq=f.raw(q.reshape(-1,4),y.reshape(-1,2)).reshape(B,N)
        self.constant=rawq*(y>=0).all(axis=2)-f.losses(q.reshape(-1,4),y.reshape(-1,2),False).reshape(B,N)
        self.discord=np.isin(y,(0,1)).all(axis=2)&(y[:,:,0]!=y[:,:,1])
        proj=np.ones((B,N,len(r.REGIONS)),float)
        for j,region in enumerate(r.REGIONS):
            for k,b in region:proj[:,:,j]*=x[:,:,k]==b
        self.nd=np.einsum('bnr,bn->br',proj,self.discord).astype(int)
        self.pgrid=np.stack([f.old.forecasts(q.reshape(-1,4),k).reshape(B,N,4) for k in range(11)],axis=2)
        self.raw=[];self.cache={}
        for obs in (False,True):
            costs=np.stack([f.losses(self.pgrid[:,:,k].reshape(-1,4),y.reshape(-1,2),obs).reshape(B,N) for k in range(11)],axis=2)
            self.raw.append(proj.transpose(0,2,1)@costs)
    def table(self,last,warm,obs):
        key=(last,warm,obs)
        if key not in self.cache:self.cache[key]=Tab(self,*key)
        return self.cache[key]
    def bank(self,t,d,obs):
        h=self.table(t-d,False,obs).v
        a=np.stack([h[r.INDEX[((j,0),)]] for j in range(J)]);b=np.stack([h[r.INDEX[((j,1),)]] for j in range(J)])
        keep=~np.eye(11,dtype=bool);scores=np.r_[h[0,5],np.delete(h[0],5),(a[:,:,None]+b[:,None,:])[:,keep].ravel()]
        prior=np.ones(len(scores));prior[1:]/=(len(scores)-1);weights=np.exp(scores.min()-scores)*prior;weights/=sum(weights)
        c=np.zeros((N,11));c[:,5]=weights[0];c[:,np.arange(11)!=5]=weights[1:11]
        for j,w in enumerate(weights[11:].reshape(J,110)):
            mat=np.zeros((11,11));mat[keep]=w;c+=np.where(self.x[t,:,j,None],mat.sum(axis=0),mat.sum(axis=1))
        return np.einsum('nk,nkb->nb',c,self.pgrid[t]),weights

class PathOracle(f.Oracle):
    def __init__(self,m,ctx,preds):super().__init__(m,preds,J,W);self.ctx=ctx
    def table(self,warm=False,marginal=False):return self.ctx.table(self.history[-1][0],warm,self.policy in f.RANK_O and not warm)
    def edit(self,table,only=None):
        e=super().edit(table,only)
        # Only the full grammar permits collapsing a refitted pair of identical siblings.
        return tied_edit(table,e,self.policy,self.ctx) if only is None else e

def edited_leaf_path(inc,desired,action):
    for path,used,node in f.old.walk(inc):
        if action=='refit' and node[0]:continue
        if action=='merge' and (not node[0] or node[2][0] or node[3][0]):continue
        for k in range(11):
            if f.old.change(inc,path,f.old.leaf(k))==desired:return path,k
    return None


def tied_edit(table,e,policy,ctx):
    if e['action'] is None:return e
    big=e['T'];inc=e['S']
    for path,_,node in f.old.walk(big):
        if not node[0] or node[2]!=node[3] or node[2][0]:continue
        small=f.old.change(big,path,node[2])
        actions=['retain'] if small==inc else [kind for kind in ('refit','merge') if edited_leaf_path(inc,small,kind) is not None]
        if not actions:continue
        xx=table.x;qq=ctx.q[table.rowids].reshape(-1,4)
        cube=np.asarray(list(__import__('itertools').product((0,1),repeat=J)),dtype='u1')
        ao,bo=f.old.choose(big,cube),f.old.choose(small,cube)
        assert np.array_equal(ao,bo)
        def direct(tree):
            prob=f.old.forecasts(qq,f.old.choose(tree,xx))
            return math.fsum(f.losses(prob,table.rows,policy in f.RANK_O)*table.w)
        ls,lb=direct(small),direct(big);assert ls==lb
        changes=dict(e,T=small,lt=ls,action=None if small==inc else actions[0],parent=None)
        changes['_equal_function']=dict(incumbent=inc,alternative=big,chosen=small,baseline_action=e['action'],chosen_action=changes['action'],
                alternative_grouped_rank_loss=e['lt'],alternative_grouped_10dp=float(np.round(e['lt'],10)),
                chosen_grouped_total_loss=float(table.loss(small)),direct_row_fsum=ls,direct_row_rounded_10dp=float(np.round(ls,10)),
                direct_incumbent_fsum=direct(inc),reduced_scores_on_full_cube_equal=True,full_cube_patterns=len(cube),
                different_cube_outputs=0,history_block_ids=table.rowids)
        return changes
    return e


def kernel_pair(ctx,hist,model,e,receipt):
    """Instrument only this diagnostic: re-create the frozen kernel's per-edit sum order."""
    from meter_head import MeterTreeHead
    h=MeterTreeHead(J,model,2,W)
    rows=[(t,ctx.q[t],ctx.x[t].astype(bool),ctx.y[t]) for t in hist]
    x,costs,*_=h._training(rows,h.kind,False,Counter())
    leaves={};inc=e['incumbent'];total=0.
    for path,used,node in f.old.walk(inc):
        if node[0]:continue
        mask=np.ones(len(x),bool)
        for j,v in used:mask&=x[:,j]==v
        c0=costs[mask].sum(axis=0);leaves[path]=(node[1],c0);total+=float(c0[node[1]])
    result={}
    for k,action in [('alternative',e['baseline_action']),('chosen',e['chosen_action'])]:
        if action is None:value=total
        elif action=='split':
            found=False
            for path,used,node in f.old.walk(inc):
                if node[0]:continue
                sub=e[k]
                for side in path:sub=sub[side+2]
                if not sub[0] or f.old.change(inc,path,sub)!=e[k]:continue
                old,local=leaves[path];loff,hoff=sub[2][1],sub[3][1];other=total-local[old]
                if loff==hoff:value=(other+local)[loff]
                else:
                    where=np.ones(len(x),bool)
                    for j,b in used:where&=x[:,j]==b
                    high=x[where,sub[1]].astype(float)@costs[where];value=(other+(local-high)[loff])+high[hoff]
                found=True;break
            assert found
        else:
            found=edited_leaf_path(inc,e[k],action);assert found is not None,(action,e)
            path,ind=found
            if action=='refit':
                old,v=leaves[path];value=(total-v[old])+v[ind]
            else:
                i,a=leaves[path+(0,)];j,b=leaves[path+(1,)];value=(((total-a[i])-b[j])+a+b)[ind]
        result[k]={'raw':float(value),'rounded_10dp':float(np.round(value,10))}
    assert result['chosen']['raw']==receipt['winner_loss'],(result,receipt)
    return result

def checked_rank(rec,e,h,err,counts,warm=False):
    eq(f.old.canonical(rec['incumbent_tree']),e['S']);eq(f.old.canonical(rec['winner_tree']),e['T']);eq(f.old.canonical(rec['parent_tree']),e['parent'])
    eq(rec['strict'],e['action'] is not None);eq(rec['edit'],e['action']);eq(rec['history_block_ids'],h.rowids)
    for k,z in [('eligible_splits','eligible'),('ineligible_splits','ineligible'),('distinct_partitions','partitions'),('candidate_count','count')]:eq(rec[k],e[z],k)
    for k,v in [('incumbent_loss',e['ls']),('winner_loss',e['lt'])]:near(rec[k],v,'historical_loss',err,2e-9)
    if e['parent'] is not None:near(rec['parent_history_loss'],h.loss(e['parent']),'parent_history_loss',err,6e-10)
    for key,v in f.census(h.rows).items():eq(rec[key.replace('count','rows')],v,key)
    eq(rec['ineligible_split_candidates'],121*e['ineligible'])
    near(rec['complete_constant_loss'],h.constant,'aggregate_state_offset',err,2e-9)
    if rec['rank_objective']=='observed':
        for k,val in [('incumbent',e['ls']),('winner',e['lt'])]:
            near(rec['raw_observed_'+k+'_loss'],val+h.constant,'raw_observed_history_loss',err,2e-9)
        if e['parent'] is not None:near(rec['raw_observed_parent_loss'],h.loss(e['parent'])+h.constant,'parent_observed_history_loss',err,2e-9)
    counts['warm_rankings' if warm else 'live_rankings']+=1;counts['warm_candidates' if warm else 'live_candidates']+=e['count']


def check_path(mode,ctx,arr,ci,preds,catalog,rec,errors,counts):
    d=CLOCKS[ci];mi=f.MODES.index(mode);si=f.GATED.index(mode) if mode in f.GATED else None
    o=PathOracle(mode,ctx,preds);ranked=0;progs=0;closed=0;service_idx=0;immediate_idx=0;service_records=[]
    obs=mode in f.GATE_O
    def tree_at(field,t,index):
        v=arr[field][ci,index,t];return None if v<0 else catalog[v]
    for op,t,terminal in f.old.clock(B,d):
        q,x,y=ctx.q[t],ctx.x[t],ctx.y[t]
        if op=='issue':
            if mode in f.BANK:
                p,w=ctx.bank(t,d,mode in f.RANK_O) if t>=W else (q,None)
                if w is not None:near(arr['bank_weights'][ci,f.BANK.index(mode),t-W],w,'bank_weight',errors,1.5e-12)
                # Bank warm and scored identifiers follow the published panel field.
                eq(tree_at('tree_ids',t,mi),None)
                rank=None
            else:
                v=o.issue(t,q,x);p=v['p'];rank=v['rank'];eq(tree_at('tree_ids',t,mi),v['tree'])
                if t==W and mode!='base':
                    cut=rec['commission'];eq(f.old.canonical(cut['root_tree']),o.root);eq(f.old.canonical(cut['tree']),o.start)
                    eq(cut['arrived_warm_block_ids'],list(range(W-d+1)));eq(cut['pending_warm_block_ids'],list(range(W-d+1,W)))
                    tab=o.table(True);checked_rank(cut['root_ranking'],o.root_rank,tab,errors,counts,True)
                    for rr,e in zip(cut['warm_rankings'],o.warm_ranks,strict=True):checked_rank(rr,e,tab,errors,counts,True)
                service=[(W,'warm',e['T'],e['parent']) for e in o.initial_splits] if t==W else []
                if v['service']:service.append((v['service']['origin'],'confirmed',v['tree'],v['service']['parent']))
                if mode=='immediate_oo' and rank and rank['action']:
                    e0=rec['immediate_edits'][immediate_idx];immediate_idx+=1
                    eq(e0['block_id'],t);eq(e0['edit'],rank['action'])
                    if rank['action']=='split':service.append((t,'immediate',rank['T'],rank['parent']))
                for origin,src,actual,alt in service:
                    item=rec['service_comparisons'][service_idx];service_idx+=1
                    eq((item['origin'],item['source'],item['block_id'],f.old.canonical(item['tree']),f.old.canonical(item['parent_tree'])),(origin,src,t,actual,alt))
                    child=f.old.forecasts(q,f.old.choose(actual,x));parentp=f.old.forecasts(q,f.old.choose(alt,x))
                    near(item['probabilities'],child,'first_service_child',errors,2e-14);near(item['parent_probabilities'],parentp,'first_service_parent',errors,2e-14)
                    service_records.append((t,origin,src,f.losses(child,y,obs).sum(),f.losses(parentp,y,obs).sum()))
                    counts['first_service_'+src]+=1
                if rank:
                    rr=rec['rankings'][ranked];ranked+=1;eq(rr['block_id'],t)
                    checked_rank(rr,rank,o.table(),errors,counts)
                    if '_equal_function' in rank:
                        z=dict(rank['_equal_function'],seed=ctx.seed,law=ctx.law,scenario=ctx.scenario,delay=d,mode=mode,global_issue=t,
                               native_action=rr['edit'],native_winner_loss=rr['winner_loss'],native_incumbent_loss=rr['incumbent_loss'],candidate_count=rr['candidate_count'])
                        z['frozen_kernel']=kernel_pair(ctx,z['history_block_ids'],mode,z,rr)
                        closure=next((ev for ev in rec['reviews'] if ev['origin']==t),None)
                        if closure:z['actual_review']={k:closure[k] for k in ('block_id','reason','qualified','installed','effective_issue_id','cumulative_gain','issued_issue_ids')}
                        ctx.ties.append(z);counts['equal_function_direct_rerankings']+=1
                if si is not None:
                    gt=lambda k:tree_at(k,t,si)
                    eq(gt('nominee_tree_ids'),v['new']);eq(gt('shadow_tree_ids'),v['T'])
                    eq(arr['shadow_indices'][ci,si,t],v['idx'] or -1);eq(arr['pending_review_blocks'][ci,si,t],-1 if v['pending'] is None else v['pending'])
                    eq(arr['review_origins'][ci,si,t],v['pending'] if v['idx'] else -1)
                    for key,pp in [('shadow_probabilities',v['sh'])]:
                        actual=arr[key][ci,si,t]
                        if pp is None:assert np.isnan(actual).all()
                        else:near(actual,pp,key,errors,2e-14)
                    parent=o.pending['parent'] if v['T'] is not None else None
                    service=v['service']['parent'] if v['service'] else None
                    for key,prob,tr in [('parent_tree_ids','parent_probabilities',parent),('split_service_parent_tree_ids','split_service_parent_probabilities',service)]:
                        eq(gt(key),tr)
                        got=arr[prob][ci,si,t]
                        if tr is None:assert np.isnan(got).all()
                        else:near(got,f.old.forecasts(q,f.old.choose(tr,x)),prob,errors,2e-14)
            eq(arr['neighbor_counts'][ci,mi,t],rank['count'] if rank else 0)
            near(arr['probabilities'][ci,mi,t],p,'issued_'+mode,errors,3e-14)
        elif mode not in f.BANK:
            original=o.queue[t]
            stage,event=o.release(t,y,terminal)
            if stage:
                r=rec['progress'][progs];progs+=1
                for ky,vv in f.census(y).items():eq(r[ky],vv)
                eq((r['origin'],r['block_id'],r['shadow_index'],r['used'],r['discarded'],r['release_before_issue']),
                   (stage['origin'],t,stage['idx'],stage['used'],not stage['used'],None if terminal else t+d))
                if stage['used']:
                    for k,j in [('incumbent_loss',2),('nominee_loss',3),('parent_loss',4)]:
                        if original[j] is None:assert r[k] is None
                        else:near(r[k],f.losses(original[j],y,obs).sum(),'fresh_'+k,errors,2e-11)
                    near(r['incumbent_observed_loss'],stage['observed_incumbent'],'raw_incumbent',errors,4e-11)
                    near(r['nominee_observed_loss'],stage['observed_nominee'],'raw_nominee',errors,4e-11)
                    near(r['gain'],stage['gain'],'stage',errors,2e-11);near(r['cumulative_gain'],stage['cg'],'cumulative_stage',errors,8e-11)
                    counts['authoritative_stages']+=1
                    if obs:
                        ns=stage['north_only_count']+stage['south_only_count']
                        counts['singleton_case_rows_in_observed_gate_stages']+=ns
                        if ns:
                            singles=(y>=0).sum(axis=1)==1
                            one_gain=float((f.raw(original[2],y)-f.raw(original[3],y))[singles].sum())
                            counts['observed_gate_stages_with_nonzero_singleton_gain']+=int(abs(one_gain)>1e-10)
                            if stage['discordant_count']==0:counts['singleton_only_nonzero_stages']+=int(abs(one_gain)>1e-10)
                else:assert r['gain'] is None;counts['discarded_stages']+=1
            if event:
                r=rec['reviews'][closed];closed+=1
                for kk,oc in [('block_id','t'),('origin','origin'),('edit','action'),('reason','reason'),('effective_issue_id','effective'),('terminal','tail'),
                              ('installed','installed'),('qualified','qualified'),('cumulative_discordant','discord'),('cumulative_complete','complete'),
                              ('issued_issue_ids','sent'),('discarded_issue_ids','discard')]:eq(r[kk],event[oc],kk)
                eq(f.old.canonical(r['parent_tree']),event['parent']);eq(f.old.canonical(r['nominee_tree']),event['T']);eq(f.old.canonical(r['incumbent_tree']),event['S'])
                near(r['cumulative_gain'],event['gain'],'closed_gain',errors,8e-11)
                if event['parent'] is not None:near(r['split_gain_over_parent'],event['pg'],'parent_gain',errors,8e-11);counts['split_reviews']+=1
                counts['installed_'+event['action']]+=int(event['installed']);counts['terminal_upper']+=int(terminal and event['qualified'])
    eq((ranked,progs,closed),(len(rec['rankings']),len(rec['progress']),len(rec['reviews'])))
    eq(immediate_idx,len(rec['immediate_edits']));eq(service_idx,len(rec['service_comparisons']))
    for (t,origin,src,ct,pt),r in zip(service_records,rec['split_service'],strict=True):
        eq((r['block_id'],r['origin'],r['source'],r['release_before_issue']),(t,origin,src,t+d if t+d<B else None))
        for k,val in [('tree_loss',ct),('parent_loss',pt),('gain_over_parent',pt-ct)]:near(r[k],val,'first_service_'+k,errors)
    return o



def check_releases(rec,d,mode,ctx,arr,ci,errors,counts):
    mi=f.MODES.index(mode);p=arr['probabilities'][ci,mi]
    y=ctx.y;valid=y>=0;complete=valid.all(axis=2);singles=valid.sum(axis=2)==1
    full=f.raw(p.reshape(-1,4),y.reshape(-1,2)).reshape(B,N)
    cc=f.losses(p.reshape(-1,4),y.reshape(-1,2),False).reshape(B,N)
    total=dict(complete_loss=cc.sum(axis=1),observed_loss=full.sum(axis=1),
               single_loss=(full*singles).sum(axis=1),complete_joint_loss=(full*complete).sum(axis=1))
    for t,row in enumerate(rec['first_releases']):
        eq((row['block_id'],row['release_before_issue'],row['terminal']),(t,t+d if t+d<B else None,t+d>=B))
        eq(row['feedback_sha256'],hashlib.sha256(y[t].tobytes()).hexdigest())
    ns=valid[:,:,0]&~valid[:,:,1];ss=~valid[:,:,0]&valid[:,:,1]
    expected_counts=dict(complete_count=complete.sum(axis=1),discordant_count=ctx.discord.sum(axis=1),neither_count=(~valid.any(axis=2)).sum(axis=1),
        north_only_count=ns.sum(axis=1),south_only_count=ss.sum(axis=1),reading_zero_count=(y==0).sum(axis=(1,2)),reading_one_count=(y==1).sum(axis=(1,2)))
    for kk,vv in expected_counts.items():assert np.array_equal([a[kk] for a in rec['first_releases']],vv),kk
    for key,val in total.items():near([z['served_scores'][key] for z in rec['first_releases']],val,'original_release_'+key,errors,3e-12)
    local=rec['work']['scored'];rank=rec['rankings'];observe=mode in f.RANK_O
    nr=lambda rr:rr['discordant_rows']+int(observe)*(rr['north_only_rows']+rr['south_only_rows'])
    for name,num in dict(ranked_candidates=sum(rr['candidate_count'] for rr in rank),eligible_splits=sum(rr['eligible_splits'] for rr in rank),
        ineligible_splits=sum(rr['ineligible_splits'] for rr in rank),candidate_score_rows=sum(nr(rr)*rr['candidate_count'] for rr in rank),
        confirmations=len(rec['reviews']),shadow_panels=len(rec['progress']),used_shadow_panels=sum(rr['used'] for rr in rec['progress']),
        discarded_shadow_panels=sum(rr['discarded'] for rr in rec['progress']),installs=sum(rr['installed'] for rr in rec['reviews'])).items():
        eq(local[name],num,name)
    if mode in f.BANK:
        scored=(y[W:,:,0]!=y[W:,:,1])&complete[W:];rows=int(scored.sum())+(int(singles[W:].sum()) if observe else 0)
        eq(local['bank_expert_rows_issued'],(B-W)*N*1331);eq(local['bank_expert_rows_scored'],rows*1331)
    counts['releases_with_original_reading_hashes']+=B;counts['modes_work_checked']+=1
    for rr in rank:eq(rr['history_sha256'],arr['fit_history_hash'][ci,rr['block_id']].tobytes().hex())
    cut=rec['commission']
    if cut and cut.get('arrived_warm_block_ids') is not None:
        eq(cut['history_sha256'],history_hash(W,cut['arrived_warm_block_ids'],arr).tobytes().hex())

def check_hashes(a,x):
    fields=(('input_hash','input',(a['bases'],x)),('native_mask_hash','native',(a['native_valid'],)),
            ('experiment_mask_hash','experiment',(a['experiment_mask'],)),('release_hash','release',(a['released_labels'],)),
            ('latent_hash','latent',(a['label_states'],a['true_probabilities'],a['aggregate_uniforms'],a['direction_uniforms'])))
    for k,tag,parts in fields:
        assert np.array_equal(a[k],np.stack([stamp(tag,t,*(item[t] for item in parts)) for t in range(B)])),k
    for ci,d in enumerate(CLOCKS):
        due=np.arange(B)+d;due[due>=B]=-1;assert np.array_equal(a['release_before_issue'][ci],due)
        for t in range(B):
            history=list(range(max(0,t-d-3),t-d+1))
            eq(a['history_block_ids'][ci,t].tolist(),[-1]*(4-len(history))+history)
            assert np.array_equal(a['fit_history_hash'][ci,t],history_hash(t,history,a))
        for mi in range(len(MODES)):
            assert np.array_equal(a['forecast_hash'][ci,mi],np.stack([stamp('forecast',t,a['probabilities'][ci,mi,t]) for t in range(B)]))
        for si,m in enumerate(f.GATED):
            for t in range(B):
                flag=0 if a['shadow_tree_ids'][ci,si,t]<0 else 1 if a['parent_tree_ids'][ci,si,t]<0 else 2
                parts=[a['probabilities'][ci,MODES.index(m),t],a['shadow_probabilities'][ci,si,t],a['parent_probabilities'][ci,si,t]]
                expected=stamp('shadow',t,np.array([flag],dtype='u1'),*(parts[:1+flag] if flag else []))
                assert np.array_equal(expected,a['shadow_hash'][ci,si,t])

def verify(seed,law,scenario,a,row,errors):
    axes,x,v,ua,ud,q,theta,g,y,offs=r.generator(seed,law)
    eq(axes,row['feature_order']);eq(row['coordinates'],dict(zip(('H','A','B'),axes[:3],strict=True)))
    avail=mask(seed,scenario,y);visible=np.where(avail,y,-1).astype('i1')
    for k,val in dict(exogenous_signs=v,feature_masks=(x*(2**np.arange(J))).sum(axis=2),labels=y,label_states=g,
        aggregate_uniforms=ua,direction_uniforms=ud,true_offsets=offs,visible_mask=avail,valid=avail,complete=avail.all(axis=2),
        experiment_mask=avail,released_labels=visible).items():assert np.array_equal(a[k],val),k
    assert a['native_valid'].all();near(a['bases'],q,'base',errors,3e-16);near(a['true_probabilities'],theta,'truth',errors,3e-16)
    cat=list(map(f.old.canonical,row['tree_catalog']));eq(len(cat),len(set(cat)));eq(cat[0],f.old.ZERO)
    # Only original issue inputs and visibly released observations enter subsequent fits.
    ctx=Hist(a['bases'],x,visible);ctx.seed,ctx.law,ctx.scenario=seed,law,scenario;ctx.ties=[];counts=Counter();check_hashes(a,x)
    for ci,d in enumerate(CLOCKS):
        for m in f.MODES:
            rec=row['clocks'][str(d)]['policies'][m];check_path(m,ctx,a,ci,range(J),cat,rec,errors,counts)
            check_releases(rec,d,m,ctx,a,ci,errors,counts)
        near(a['probabilities'][ci,-1],theta,'original_truth',errors,3e-16)
        near(a['expected_losses'][ci],-(theta*np.log(a['probabilities'][ci])).sum(axis=-1),'casewise_risk',errors,2e-15)
        if scenario=='complete':
            for arms in [('cc','co','oc','oo'),('root_cc','root_oo'),('bank_cc','bank_oo')]:
                ii=[MODES.index(m) for m in arms]
                for mi in ii[1:]:
                    assert np.array_equal(a['probabilities'][ci,ii[0]],a['probabilities'][ci,mi])
                    assert np.array_equal(a['tree_ids'][ci,ii[0]],a['tree_ids'][ci,mi])
                    counts['complete_parity_paths']+=1
    return counts,ctx.ties

def law_audit(task):
    law,scenario,manifest=task;name=law+'_'+scenario;totals=Counter();errors=Counter();shared={};ties=[]
    files=manifest['conditions'][name];base=files['archive'];ev=files['events']
    eq(digest(OUT/base),manifest['ledgers'][base]);eq(digest(OUT/ev),manifest['event_ledgers'][ev])
    with np.load(OUT/base) as z,gzip.open(OUT/ev,'rt') as events:
        for i,info,line in zip(SEEDS,files['seeds'],events,strict=True):
            row=json.loads(line)
            for k,v in info.items():eq(row[k],v,k)
            a={k:z[f'seed_{i}_{k}'] for k in manifest['fields']}
            for k,v in a.items():
                eq(row['array_sha256'][k],hashlib.sha256(np.ascontiguousarray(v).view('u1')).hexdigest())
                eq(manifest['fields'][k],dict(shape=list(v.shape),dtype=v.dtype.str,bytes=v.nbytes))
            cc,tt=verify(i,law,scenario,a,row,errors);totals.update(cc);ties.extend(tt)
            shared[i]=(hashlib.sha256(a['latent_hash'].tobytes()).hexdigest(),hashlib.sha256(a['input_hash'].tobytes()).hexdigest(),
                       hashlib.sha256(a['release_hash'][:W].tobytes()).hexdigest(),hashlib.sha256(a['probabilities'][:,:,:W+1].tobytes()).hexdigest())
            if (i-SEEDS.start+1)%8==0:print('Independent meter replay',name,i-SEEDS.start+1,flush=True)
    return totals,errors,shared,ties
def main():
    import argparse
    a=argparse.ArgumentParser();a.add_argument('--freeze',required=True);a.add_argument('--workers',default=4,type=int);a.add_argument('--tables-only',action='store_true')
    args=a.parse_args();eq(digest(HERE/'freeze.json'),args.freeze)
    lock=json.loads((HERE/'freeze.json').read_text())
    for p,h in lock['sha256'].items():eq(digest(ROOT/p),h,p)
    manifest=json.loads((OUT/'controlled.json').read_text())
    for k,v in dict(freeze_sha256=args.freeze,policies=list(MODES),native_policies=list(f.MODES),search_policies=list(f.GATED),seeds=list(SEEDS),delays=list(CLOCKS)).items():eq(manifest[k],v,k)
    eq(set(manifest['laws']),set(LAWS));eq(set(manifest['scenarios']),set(SCENARIOS));eq([f.old.canonical(z) for z in manifest['bank_entries']],f.old.bank_entries(range(J)))
    path=HERE/'ledger_verification.json'
    if args.tables_only:
        import check_exports
        check_exports.run(manifest,args.workers);return
    shared={};total=Counter();errors=Counter();ties=[];tasks=[(l,s,manifest) for l in LAWS for s in SCENARIOS]
    with ProcessPoolExecutor(max_workers=args.workers) as pool:
        for (cc,ee,sh,tt),(law,scenario,_) in zip(pool.map(law_audit,tasks),tasks,strict=True):
            total.update(cc);ties.extend(tt)
            for k,v in ee.items():errors[k]=max(errors[k],v)
            for seed,v in sh.items():
                eq(shared.setdefault((law,seed),v),v,'matched latent/scenario warm prefix')
                eq(shared.setdefault(('all',seed),v[1:]),v[1:],'matched generator/warm')
    files=(Path(__file__),HERE/'meter_fixture.py',OLD,f.PRIOR,HERE/'meter_head.py',f.PRIOR.parent/'tree_head.py')
    report=dict(status='PASS',freeze_sha256=args.freeze,controlled_sha256=digest(OUT/'controlled.json'),
                sources={p.relative_to(ROOT).as_posix():digest(p) for p in files},archives=manifest['ledgers'],events=manifest['event_ledgers'],
                seed_law_inputs=3*24,masked_streams=288,clock_streams=576,model_trajectories=576*len(MODES),original_joint_probability_vectors=576*len(MODES)*B*N,
                bank_weights=576*2*(B-W)*1331,clock_counts=total,equal_function_rerankings=ties,maximum_absolute_errors=dict(errors))
    path.write_text(json.dumps(report,indent=2,allow_nan=False)+'\n');print('Original meter ledgers PASS',flush=True)
if __name__=='__main__':main()
