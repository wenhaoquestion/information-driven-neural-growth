"""Independent replay of all original R22 model issues, tree fits, three-way gates and next-panel alternatives."""
from collections import Counter
from concurrent.futures import ProcessPoolExecutor
import argparse
import gzip
import hashlib
import importlib.util
import json
from pathlib import Path
import resource
import sys
import time
import numpy as np
import gate_fixture as f
HERE=f.HERE;OUT=HERE/'results';ROOT=HERE.parents[3];PREV=f.PRIOR.parent/'check_ledgers.py'
sys.path.insert(0,str(PREV.parent))
spec=importlib.util.spec_from_file_location('numerical_ledger_r21',PREV);base=importlib.util.module_from_spec(spec);spec.loader.exec_module(base)
old=f.old;r=base.r;eq=base.eq;near=base.near;digest=base.digest;W,B,N,J=r.W,r.B,r.N,r.J
CLOCKS=(2,1);SEEDS=range(92200,92224);LAWS=('common_subgroup','common','persistent','transient','stationary')
SCENARIOS=('permanent',);MODES=(*f.MODES,'truth');stamp,origins,history_hash=base.stamp,base.origins,base.history_hash
check_rank=base.check_rank;Hist=base.Hist
class PathOracle(f.Oracle,base.PathOracle):
    def __init__(self,mode,ctx):
        f.Oracle.__init__(self,mode,range(J),J,W);self.ctx=ctx
    def edit(self,table,only=None):return base.PathOracle.edit(self,table,only)
    def table(self,warm=False,marginal=False):return self.ctx.table(self.history[-1][0],warm,False)

def check_raw(seed,law,scenario,a,row,errors):
    order,x,exo,ua,ub,q,*_=r.generator(seed,'stationary');eq(row['feature_order'],order)
    x=x.astype(np.uint8);m=q[...,1]+q[...,3];kx=2*x[:,:,order[1]].astype(int)-1;kz=2*x[:,:,order[2]].astype(int)-1
    da=np.zeros_like(m);db=np.zeros_like(m)
    if law=='common_subgroup':da[56:120]=1.;da[120:]=.75+.75*kx[120:]
    if law=='common':da[56:]=1
    if law=='persistent':da[56:]=kx[56:]
    if law=='transient':da[56:72]=kx[56:72]
    def shifted(p,b):return np.where(b==0,p,p/(p+(1-p)*np.exp(-b)))
    ta=shifted(m,da);b0=shifted(q[...,2]/(q[...,0]+q[...,2]),db);b1=shifted(q[...,3]/m,db)
    theta=np.stack(((1-ta)*(1-b0),ta*(1-b1),(1-ta)*b0,ta*b1),axis=-1)
    ya=ua<ta;yb=ub<np.where(ya,b1,b0);labels=np.stack((ya,yb),axis=-1).astype(np.uint8);st=ya.astype(np.uint8)+2*yb.astype(np.uint8)
    held=np.zeros((B,N),bool);held[W:]=[[hashlib.sha256(f'R22-A|{seed}|{t}|{i}'.encode()).digest()[0]<64 for i in range(N)] for t in range(W,B)]
    mask=np.ones(labels.shape,bool);mask[...,0]=~held
    if scenario!='available':mask[W:(W+96 if scenario=='recovery' else B),:,1]=False
    y=np.where(mask,labels.astype(np.int8),-1).astype(np.int8)
    for k,v in dict(labels=labels,label_states=st,a_uniforms=ua,b_uniforms=ub,exogenous_signs=exo,feature_masks=(x.astype(int)@(2**np.arange(J))),true_offsets=da,true_b_offsets=db,
                    assessment_mask=held,native_valid=np.ones_like(mask),visible_mask=mask,valid=mask,experiment_mask=mask,complete=mask.all(axis=-1),released_labels=y).items():
        assert np.array_equal(a[k],v),k
    for k,v in [('bases',q),('base_a',m),('true_a',ta),('true_probabilities',theta)]:near(a[k],v,k,errors,5e-16)
    for t in range(B):
        for field,tag,parts in [('input_hash','input',[a['bases'][t],a['base_a'][t],x[t]]),('latent_hash','latent',[st[t],a['true_probabilities'][t],a['true_a'][t],ua[t],ub[t]]),
            ('release_hash','release',[y[t]]),('native_mask_hash','native',[a['native_valid'][t]]),('experiment_mask_hash','experiment',[mask[t]])]:
            assert np.array_equal(a[field][t],stamp(tag,t,*parts)),field
        for ci,d in enumerate(CLOCKS):
            ids=origins(t,d);rh=a['history_block_ids'][ci,t]
            eq(rh.tolist(),[-1]*(4-len(ids))+ids);eq(int(a['release_before_issue'][ci,t]),t+d if t+d<B else -1)
            assert np.array_equal(a['fit_history_hash'][ci,t],history_hash(t,ids,a))
            for mi in range(len(MODES)):
                assert np.array_equal(a['forecast_hash'][ci,mi,t],stamp('forecast',t,a['probabilities'][ci,mi,t],a['a_probabilities'][ci,mi,t]))
            for gi,mode in enumerate(f.GATED):
                has=a['shadow_tree_ids'][ci,gi,t]>=0;par=a['parent_tree_ids'][ci,gi,t]>=0;idx=ci,gi,t;mi=MODES.index(mode)
                src=[a['probabilities'][ci,mi,t],a['a_probabilities'][ci,mi,t],a['shadow_probabilities'][idx],a['shadow_a_probabilities'][idx]] if has else []
                if par:src.extend([a['parent_probabilities'][idx],a['parent_a_probabilities'][idx]])
                assert np.array_equal(a['shadow_hash'][idx],stamp('shadow',t,bytes([int(has)+int(par)]),*src))
    return x,y

def check_path(mode,ctx,a,ci,cat,rec,errors,c):
    d=CLOCKS[ci];mi=MODES.index(mode);gi=f.GATED.index(mode) if mode in f.GATED else None
    o=PathOracle(mode,ctx);o.delay=d;ri=pi=ei=ii=si=0;service=[];cumulative={}
    y=ctx.y;known=ctx.known;complete=ctx.complete;valid=y>=0
    all_a=a['a_probabilities'][ci,mi];all_p=a['probabilities'][ci,mi]
    def tree_at(k,index,t):
        n=int(a[k][ci,index,t]);return None if n<0 else cat[n]
    def optional_forecast(key,expected,t):
        got=a[key][ci,gi,t]
        if expected is None:assert np.isnan(got).all(),key
        else:near(got,expected,key,errors,3e-15)
    def project(tr,t):return None if tr is None else f.a.rate(ctx.m[t],old.choose(tr,ctx.x[t]))
    def service_check(t,org,source,inc,pt,tr,served,role):
        nonlocal si
        z=rec['service_comparisons'][si];si+=1
        eq((z['block_id'],z['origin'],z['source'],z['decision_role']),(t,org,source,role))
        prices={};directs={}
        for name,tree in [('incumbent',inc),('parent',pt),('nominee',tr)]:
            eq(old.canonical(z[name+'_tree']),tree);alpha=project(tree,t)
            near(z[name+'_a_probabilities'],alpha,'next_'+name+'_a',errors,3e-15)
            near(z[name+'_probabilities'],f.a.lift(ctx.q[t],alpha),'next_'+name+'_joint',errors,3e-15)
            prices[name]=float(f.a.loss(alpha,y[t]).sum());directs[name]=alpha
        eq(old.canonical(z['served_tree']),served)
        if mode in ('guarded','unguarded') and source in ('confirmed','fallback','retained'):
            # This assessment is separate from the model's release buffer.
            held=a['assessment_mask'][t];labels=a['labels'][t];group=f'{mode}/delay_{d}/{source}'
            bucket=ctx.first_held.setdefault(group,Counter());bucket['panels']+=1;bucket['held_rows']+=int(held.sum())
            ll={k:f.a.loss(av,labels) for k,av in directs.items()}
            gains={'ti':ll['incumbent']-ll['nominee'],'tp':ll['parent']-ll['nominee'],'pi':ll['incumbent']-ll['parent']}
            for key,value in gains.items():
                bucket[key+'_held_positive']+=float(value[held&(labels[:,0]==1)].sum())
                bucket[key+'_held_negative']+=float(value[held&(labels[:,0]==0)].sum())
        service.append((t,org,source,prices));c['first_service_'+source]+=1
    for op,t,tail in old.clock(B,d):
        q,m,x,yt=ctx.q[t],ctx.m[t],ctx.x[t],ctx.y[t]
        if op=='issue':
            rank=None
            if mode=='bank':
                ap,w=ctx.bank(t,d) if t>=W else (m,None);p=f.a.lift(q,ap)
                eq(tree_at('tree_ids',mi,t),None)
                if w is not None:
                    near(a['_full_weights'][ci,t-W],w,'bank_posterior',errors,2e-12)
                    verify_hash=hashlib.sha256(a['_full_weights'][ci,t-W].astype('<f8',copy=False).tobytes()).digest()
                    eq(a['bank_weight_hash'][ci,t-W].tobytes(),verify_hash)
            else:
                v=o.issue(t,q,m,x);p,ap,rank=v['p'],v['a'],v['rank'];eq(tree_at('tree_ids',mi,t),v['tree'],(mode,d,t))
                if t==W and mode!='base':
                    cut=rec['commission'];eq(old.canonical(cut['root_tree']),o.root);eq(old.canonical(cut['tree']),o.start)
                    eq(cut['arrived_warm_block_ids'],list(range(W-d+1)));eq(cut['pending_warm_block_ids'],list(range(W-d+1,W)));tab=o.table(True)
                    check_rank(cut['root_ranking'],o.root_rank,tab,errors,c)
                    for rr,e in zip(cut['warm_rankings'],o.warm_ranks,strict=True):check_rank(rr,e,tab,errors,c)
                    for e in o.initial_splits:service_check(t,t,'warm',e['S'],e['parent'],e['T'],v['tree'],'T')
                if rank:
                    rr=rec['rankings'][ri];ri+=1;eq(rr['block_id'],t);check_rank(rr,rank,o.table(),errors,c)
                    eq(rr['history_sha256'],a['fit_history_hash'][ci,t].tobytes().hex())
                if mode=='immediate' and rank and rank['action']:
                    im=rec['immediate_edits'][ii];ii+=1;eq((im['block_id'],im['edit']),(t,rank['action']))
                    if rank['action']=='split':service_check(t,t,'immediate',rank['S'],rank['parent'],rank['T'],v['tree'],'T')
                if v['compare']:
                    e=v['compare'];source={'T':'confirmed','P':'fallback','I':'retained'}[e['role']]
                    service_check(t,e['origin'],source,e['I'],e['P'],e['T'],v['tree'],e['role'])
                if gi is not None:
                    parent=o.pending['parent'] if v['T'] is not None else None;first=v['service']['parent'] if v['service'] else None
                    for k,val in [('nominee_tree_ids',v['new']),('shadow_tree_ids',v['T']),('parent_tree_ids',parent),('split_service_parent_tree_ids',first)]:eq(tree_at(k,gi,t),val,(k,t))
                    for k,val in [('shadow_indices',v['idx']),('review_origins',v['pending'] if v['idx'] else None),('pending_review_blocks',v['pending'])]:eq(int(a[k][ci,gi,t]),-1 if val is None else val,k)
                    for name,val in [('shadow',v['sh']),('parent',v['parent_a']),('split_service_parent',project(first,t))]:
                        optional_forecast(name+'_a_probabilities',val,t);optional_forecast(name+'_probabilities',None if val is None else f.a.lift(q,val),t)
            tol=2e-13 if mode=='bank' else 3e-15
            near(all_a[t],ap,'issued_a_'+mode,errors,tol);near(all_p[t],p,'issued_joint_'+mode,errors,tol)
            eq(a['neighbor_counts'][ci,mi,t],rank['count'] if rank else 0)
        elif mode!='bank':
            orig=o.queue[t];st,ev=o.release(t,yt,tail)
            if st:
                z=rec['progress'][pi];pi+=1
                eq((z['origin'],z['block_id'],z['shadow_index'],z['used'],z['discarded'],z['release_before_issue']),
                   (st['origin'],t,st['idx'],st['used'],not st['used'],None if tail else t+d))
                if st['used']:
                    ledger=cumulative.setdefault(st['origin'],Counter());ledger['stages']+=1
                    ledger['complete']+=int(ctx.complete[t].sum());ledger['discordant']+=int(ctx.discord[t].sum())
                    for k,j in [('incumbent_loss','inc'),('nominee_loss','trial'),('parent_loss','parent')]:
                        if st[j] is not None:ledger[k]+=st[j]
                    for key in ('complete','discordant'):eq(z['cumulative_'+key],ledger[key])
                    eq(z['panels_used'],ledger['stages'])
                    for k,j in [('incumbent_loss',3),('nominee_loss',4),('parent_loss',5)]:
                        if orig[j] is None:eq(z[k],None)
                        else:near(z[k],f.a.loss(orig[j],yt).sum(),'stage_'+k,errors,5e-12)
                    eq(z['cumulative_known_a'],st['info']);near(z['gain'],st['gain'],'stage_gain',errors,2e-12);near(z['cumulative_gain'],st['cg'],'stage_cumulative',errors,1e-11)
                    for k,j in [('gain_ti','gain'),('gain_tp','tp'),('gain_pi','pi'),('cumulative_gain_ti','cg'),('cumulative_gain_pi','pc'),('cumulative_gain_tp','cp')]:
                        if st[j] is None:eq(z[k],None)
                        else:near(z[k],st[j],'matched_stage_'+k,errors,1e-11)
                    if st['tp'] is not None:near(z['gain_ti'],z['gain_tp']+z['gain_pi'],'three_gain_identity',errors,1e-11)
                    c['used_stages']+=1
                else:eq(z['gain'],None);c['discarded_stages']+=1
            if ev:
                z=rec['reviews'][ei];ei+=1
                for k,j in [('origin','origin'),('block_id','t'),('edit','edit'),('reason','reason'),('installed','installed'),('cumulative_known_a','info'),
                            ('terminal','tail'),('issued_issue_ids','sent'),('discarded_issue_ids','discard'),('effective_issue_id','effective'),('decision_role','role'),('dispositions','choices')]:eq(z[k],ev[j],k)
                used=cumulative.pop(ev['origin']);eq(z['panels_used'],used['stages'])
                for key in ('incumbent_loss','nominee_loss','parent_loss'):
                    if key in used:near(z[key],used[key],'review_'+key,errors,1e-11)
                matched=None
                if ev['edit']=='split':
                    matched=('upper' if ev['ti']>=f.L20 else 'lower' if ev['ti']<=-f.L20 else 'horizon' if used['stages']==4 else
                             'terminal_censored' if tail and len(ev['sent'])==used['stages'] else None)
                eq(z['matched_close_reason'],matched);eq(z['whole_threshold'],f.L20 if ev['edit']=='split' and mode in f.MATCHED else f.L10)
                eq(z['incremental_threshold'],f.L10 if ev['edit']=='split' else None)
                role=ev['role'];tree={'I':ev['I'],'P':ev['P'],'T':ev['T'],'censored':None}[role]
                for k,val in [('parent_tree',ev['P']),('nominee_tree',ev['T']),('incumbent_tree',ev['I']),('decision_tree',tree),
                              ('installed_tree',tree if ev['installed'] else None),('post_tree',o.tree)]:eq(old.canonical(z[k]),val,k)
                eq(z['installed_role'],role if ev['installed'] else None);eq(z['qualified'],role in ('P','T'))
                for k,j in [('gain_ti','ti'),('gain_tp','tp'),('gain_pi','pi')]:
                    if ev[j] is None:eq(z[k],None)
                    else:near(z[k],ev[j],'closed_'+k,errors,1e-11)
                c['reviews']+=1;c['installed_'+str(role)+'_'+ev['edit']]+=int(ev['installed']);c['terminal_qualified']+=int(tail and role in ('T','P'))
                if ev['edit']=='split':
                    c['split_closures']+=1
                    if role in ('T','P','I'):c['split_decision_'+role]+=1
                    c['different_same_evidence_roles']+=int(ev['choices']['guarded']!=ev['choices']['unguarded'])
                    if ev['P']==ev['I']:eq(ev['choices']['guarded'],ev['choices']['unguarded']);c['identical_parent_incumbent']+=1
    assert not cumulative
    eq((ri,pi,ei,ii,si),tuple(len(rec[k]) for k in ('rankings','progress','reviews','immediate_edits','service_comparisons')))
    index={v['origin']:j for j,v in enumerate(rec['service_comparisons']) if v['source'] in ('retained','fallback','confirmed')}
    for z,e in zip(rec['next_comparisons'],[v for v in o.events if v['edit']=='split'],strict=True):
        pidx=index.get(e['origin']);eq(pidx is None,e['tail']);eq(z['service_comparisons_index'],pidx)
        eq((z['origin'],z['decisive_origin'],z['comparison_issue'],z['decision_role']),(e['origin'],e['t'],None if e['tail'] else e['t']+d,e['role']))
        for k,j in [('tree_id','I'),('nominee_tree_id','T'),('parent_tree_id','P')]:eq(cat[z[k]],e[j])
    for (t,org,src,prices),z in zip(service,rec['split_service'],strict=True):
        eq((z['block_id'],z['origin'],z['source'],z['release_before_issue']),(t,org,src,t+d if t+d<B else None))
        for k,v in prices.items():near(z[k+'_loss'],v,'next_release_'+k,errors,1e-11)
        for k,n1,n2 in [('gain_ti','incumbent','nominee'),('gain_tp','parent','nominee'),('gain_pi','incumbent','parent')]:
            near(z[k],prices[n1]-prices[n2],'next_release_'+k,errors,1e-11)
    rel=rec['first_releases'];eq(len(rel),B)
    cells=np.where(y[...,0]==1,all_a,1-all_a);ll=np.where(known,-np.log(cells),0.)
    classes=np.where(complete,y[...,0]+2*y[...,1],0)
    jl=np.where(complete,-np.log(np.take_along_axis(all_p,classes[...,None],axis=2)[...,0]),0.)
    scores=dict(a_loss=ll,a_zero_loss=ll*(y[...,0]==0),a_one_loss=ll*(y[...,0]==1),complete_a_loss=ll*complete,complete_joint_loss=jl)
    census=dict(complete_count=complete,known_a_count=known,a_only_count=known&~valid[:,:,1],b_only_count=~known&valid[:,:,1],neither_count=~valid.any(axis=-1),
                a_zero_count=y[...,0]==0,a_one_count=y[...,0]==1,discordant_count=ctx.discord)
    for k,vals in scores.items():near([v['served_scores'][k] for v in rel],vals.sum(axis=1),'first_release_'+k,errors,3e-12)
    for k,vals in census.items():assert np.array_equal([v[k] for v in rel],vals.sum(axis=1)),k
    for t,z in enumerate(rel):
        eq((z['block_id'],z['release_before_issue'],z['terminal']),(t,t+d if t+d<B else None,t+d>=B));eq(z['feedback_sha256'],hashlib.sha256(y[t].tobytes()).hexdigest())
    c['first_release_feedback_and_losses']+=B
    sw=rec['work']['scored'];rankings=rec['rankings'];reviews=rec['reviews']
    expected=dict(ranked_candidates=sum(z['candidate_count'] for z in rankings),eligible_splits=sum(z['eligible_splits'] for z in rankings),
                  confirmations=len(reviews),installs=sum(z['installed'] for z in reviews),shadow_panels=pi,used_shadow_panels=sum(z['used'] for z in rec['progress']))
    for k in ('eligible_a_splits','eligible_legacy_splits','legal_split_locations','blocked_by_legacy_locations'):
        expected[k]=sum(z[k] for z in rankings)
    split=[e for e in reviews if e['edit']=='split'];matched=[e for e in split if e['matched_close_reason'] in ('upper','lower','horizon')]
    expected.update(split_installs=sum(e['installed_role']=='T' for e in split),parent_installs=sum(e['installed_role']=='P' for e in split),
        matched_split_closures=len(matched),operating_dispositions=len(matched)*int(mode in f.MATCHED),
        assessor_dispositions=len(matched)*(4-int(mode in f.MATCHED)),retained_split_reviews=sum(e['decision_role']=='I' and not e['terminal'] for e in split),
        terminal_split_choices=sum(e['decision_role']=='T' and e['terminal'] for e in split),terminal_parent_choices=sum(e['decision_role']=='P' and e['terminal'] for e in split))
    if mode=='bank':expected.update(bank_expert_rows_issued=(B-W)*N*1331,bank_expert_rows_scored=int(known[W:].sum())*1331)
    for k,v in expected.items():eq(sw[k],v,(mode,k))
    cut=rec['commission']
    if cut is not None:eq(cut['history_sha256'],history_hash(W,cut['arrived_warm_block_ids'],a).tobytes().hex())
def verify(seed,law,scenario,a,row,errors):
    x,y=check_raw(seed,law,scenario,a,row,errors);ctx=Hist(a['bases'],a['base_a'],x,y)
    ctx.ties=[];ctx.first_held={};cat=list(map(old.canonical,row['tree_catalog']));eq(len(cat),len(set(cat)));eq(cat[0],old.ZERO);c=Counter()
    for ci,d in enumerate(CLOCKS):
        for mode in f.MODES:
            try:
                prior_n=len(ctx.ties);check_path(mode,ctx,a,ci,cat,row['clocks'][str(d)]['policies'][mode],errors,c)
                for witness in ctx.ties[prior_n:]:witness['mode']=mode
            except Exception as ex:ex.add_note(f'{seed} {law} {scenario} delay={d} mode={mode}');raise
        eq(a['a_probabilities'][ci,-1].tobytes(),a['true_a'].tobytes());eq(a['probabilities'][ci,-1].tobytes(),a['true_probabilities'].tobytes())
        oth=a['probabilities'][ci,:-1];qq=a['bases']
        near(oth[...,1]+oth[...,3],a['a_probabilities'][ci,:-1],'joint_first_margin',errors,1e-15)
        for i,j in [(0,2),(1,3)]:near(oth[...,i]*qq[...,j],oth[...,j]*qq[...,i],'conserved_b_given_a',errors,4e-16)
        ex=-np.sum(a['true_probabilities']*np.log(a['probabilities'][ci]),axis=-1)
        near(a['expected_losses'][ci],ex,'casewise_cross_entropy',errors,2e-15)
    for z in ctx.ties:
        z.update(law=law,scenario=scenario,seed=seed)
        rec=row['clocks'][str(z['delay'])]['policies'][z['mode']]
        z['review']=next(({k:e[k] for k in ('block_id','reason','qualified','installed','effective_issue_id','cumulative_gain','issued_issue_ids')} for e in rec['reviews'] if e['origin']==z['issue']),None)
    return c,ctx.ties,ctx.first_held

def by_stem(task):
    law,sc,manifest=task;name=law+'_'+sc;fn=manifest['conditions'][name];total=Counter();errors=Counter();shared={};primary={};ties=[];assessed={}
    archive=fn['archive'];events=fn['events'];eq(digest(OUT/archive),manifest['ledgers'][archive]);eq(digest(OUT/events),manifest['event_ledgers'][events])
    h=lambda v:hashlib.sha256(np.ascontiguousarray(v).view('u1')).hexdigest()
    with np.load(OUT/archive) as z,gzip.open(OUT/events,'rt') as ev:
        for seed,meta,line in zip(SEEDS,fn['seeds'],ev,strict=True):
            row=json.loads(line);eq(row['seed'],seed);eq(row['law'],law);eq(row['scenario'],sc)
            for k,v in meta.items():eq(row[k],v,k)
            a={k:z[f'seed_{seed}_{k}'] for k in fn['fields']}
            for k,val in a.items():eq(h(val),meta['array_sha256'][k],k);eq(manifest['fields'][k],dict(dtype=val.dtype.str,shape=list(val.shape),bytes=val.nbytes),k)
            a['_full_weights']=a['bank_weights']
            cc,tt,hh=verify(seed,law,sc,a,row,errors);total.update(cc);ties.extend(tt)
            for k,v in hh.items():assessed.setdefault(k,Counter()).update(v)
            shared[seed]=(h(a['input_hash']),h(a['assessment_mask']),h(a['bank_weight_hash'][:,:56-W]),h(a['release_hash'][:56]),h(a['forecast_hash'][:,:,:56]))
            if law=='common_subgroup':
                held=a['assessment_mask'][W:];y=a['labels'][W:,:,0].astype(bool);rates=a['a_probabilities'][0,:,W:]
                primary[seed]=dict(held=int(held.sum()),positive=int(np.sum(held&y)),negative=int(np.sum(held&~y)))
                gu,un=rates[[MODES.index('guarded'),MODES.index('unguarded')]]
                pos=np.where(held&y,np.log(gu/un),0.).sum(axis=1)
                neg=np.where(held&~y,np.log((1-gu)/(1-un)),0.).sum(axis=1)
                primary[seed]['phase_gain']=[float((pos+neg)[lo:hi].sum()) for lo,hi in [(0,32),(32,96),(96,192)]]
                primary[seed]['block_contributions']=[pos.tolist(),neg.tolist(),held.sum(axis=1).tolist()]
                for mode in ('guarded','unguarded','original','root','bank'):
                    p=rates[MODES.index(mode)]
                    lp=float(-np.log(p[held&y]).sum());ln=float(-np.log1p(-p[held&~y]).sum())
                    primary[seed][mode]=dict(loss=lp+ln,positive_loss=lp,negative_loss=ln)
            if (seed-SEEDS.start+1)%8==0:print('Independent A-marginal replay',name,seed-SEEDS.start+1,flush=True)
    return total,errors,shared,primary,ties,assessed

def main():
    wall0=time.perf_counter();self0=resource.getrusage(resource.RUSAGE_SELF);child0=resource.getrusage(resource.RUSAGE_CHILDREN)
    pa=argparse.ArgumentParser();pa.add_argument('--freeze',required=True);pa.add_argument('--workers',default=4,type=int);arg=pa.parse_args()
    eq(digest(HERE/'freeze.json'),arg.freeze);lock=json.loads((HERE/'freeze.json').read_text())
    for src,val in lock['sha256'].items():eq(digest(ROOT/src),val,src)
    manifest=json.loads((OUT/'controlled.json').read_text())
    for k,v in dict(freeze_sha256=arg.freeze,seeds=list(SEEDS),laws=list(LAWS),scenarios=list(SCENARIOS),delays=list(CLOCKS),policies=list(MODES),native_policies=list(f.MODES),search_policies=list(f.GATED)).items():eq(manifest[k],v,k)
    eq(list(map(old.canonical,manifest['bank_entries'])),old.bank_entries(range(J)))
    tasks=[(law,sc,manifest) for law in LAWS for sc in SCENARIOS];c=Counter();errors=Counter();shared={};prim={};ties=[];assessed={}
    with ProcessPoolExecutor(max_workers=arg.workers) as pool:
        for (cc,ee,ss,pp,tt,hh),(law,sc,_) in zip(pool.map(by_stem,tasks),tasks,strict=True):
            c.update(cc);prim.update(pp);ties.extend(tt);assessed[law]=hh
            for k,val in ee.items():errors[k]=max(errors[k],val)
            for seed,v in ss.items():
                eq(shared.setdefault(seed,v),v,'same inputs, assignment mask, bank and all forecast paths through stable prefix')
    primary={}
    for mode in ('unguarded','original','root','bank'):
        gain=lambda s,k:prim[s][mode][k]-prim[s]['guarded'][k]
        vals=np.array([gain(s,'loss') for s in SEEDS]);se=vals.std(ddof=1)/np.sqrt(len(vals));mean=vals.mean();half=1.96*se
        primary[mode]=dict(mean=mean,sum=vals.sum(),paired_95=[mean-half,mean+half],pooled_per_held=vals.sum()/sum(x['held'] for x in prim.values()),
            positive_sum=sum(gain(s,'positive_loss') for s in SEEDS),negative_sum=sum(gain(s,'negative_loss') for s in SEEDS),
            wins=int((vals>1e-8).sum()),ties=int((abs(vals)<=1e-8).sum()),losses=int((vals < -1e-8).sum()))
    blocks=np.sum([prim[s].pop('block_contributions') for s in SEEDS],axis=0)
    assert abs(blocks[:2].sum()-primary['unguarded']['sum'])<1e-8
    by_block=dict(first_absolute_issue=W,positive_gains=blocks[0].tolist(),negative_gains=blocks[1].tolist(),held=blocks[2].astype(int).tolist())
    src=[Path(__file__),HERE/'gate_fixture.py',HERE/'gate_head.py',PREV,f.PRIOR,f.PRIOR.parent/'a_head.py',f.a.PRIOR,base.R19,f.a.PRIOR.parent/'tree_head.py']
    self1=resource.getrusage(resource.RUSAGE_SELF);child1=resource.getrusage(resource.RUSAGE_CHILDREN)
    timed=dict(scope='One complete independent replay of all 120 original controlled streams, including archive reads and commitments. An initial reporting-path attempt stopped before completing its first set of seed summaries. That attempt and technical fixture development are excluded and unmeasured.',workers=arg.workers,wall_seconds=time.perf_counter()-wall0,user_cpu_seconds=self1.ru_utime+child1.ru_utime-self0.ru_utime-child0.ru_utime,
               system_cpu_seconds=self1.ru_stime+child1.ru_stime-self0.ru_stime-child0.ru_stime)
    c['bank_vectors_reconstructed']=len(SEEDS)*len(tasks)*2*(B-W);c['bank_weight_values_reconstructed']=c['bank_vectors_reconstructed']*1331
    c['raw_latent_physical_hours']=len(SEEDS)*len(tasks)*B*N;c['shadow_issued_and_settled']=c['used_stages']+c['discarded_stages']
    c['original_joint_cells']=len(SEEDS)*len(tasks)*2*len(MODES)*B*N*4
    receipt=dict(status='PASS',verification_execution=timed,equivalent_representation_numerical_diagnostics=ties,freeze_sha256=arg.freeze,controlled_sha256=digest(OUT/'controlled.json'),sources={p.relative_to(ROOT).as_posix():digest(p) for p in src},
        archives=manifest['ledgers'],events=manifest['event_ledgers'],masked_streams=len(SEEDS)*len(tasks),clock_streams=len(SEEDS)*len(tasks)*2,
        all_issued_direct_and_joint_forecasts=len(SEEDS)*len(tasks)*2*len(MODES)*B*N,clock_counts=c,maximum_absolute_errors=errors,
        assessor_only_first_issued_panel_on_held_A=assessed,common_subgroup_delay_two_all_scored={'reference_minus_guarded':primary,'whole_sample_by_block':by_block,'seeds':prim})
    (HERE/'ledger_verification.json').write_text(json.dumps(receipt,indent=2,allow_nan=False)+'\n');print('All direct-A and joint original-ledger checks passed',flush=True)
if __name__=='__main__':main()
