"""First-meter split-versus-parent experiment. Every stored model panel is an original issue."""
import argparse
from concurrent.futures import ProcessPoolExecutor
from copy import deepcopy
import gzip
import hashlib
import json
import math
import os
from pathlib import Path
import platform
import random
import resource
import struct
import tempfile
import time
import zipfile

import numpy as np

HERE=Path(__file__).resolve().parent;ROOT=HERE.parents[3]
SEEDS=tuple(range(92200,92224));LAWS=('common_subgroup','common','persistent','transient','stationary');SCENARIOS=('permanent',);DELAYS=(2,1)
NATIVE=('base','warm_root','warm_tree','topology','immediate','original','unguarded','guarded','unguarded_no_fallback','guarded_no_fallback','root','bank')
MATCHED=('unguarded','guarded','unguarded_no_fallback','guarded_no_fallback')
GATED=('topology','original',*MATCHED,'root');BANKS=('bank',)
MODES=(*NATIVE,'truth')
GRID=(-1.5,-1.,-.5,-.25,-.125,0.,.125,.25,.5,1.,1.5)
WIDTH,WARM,BLOCKS,ROWS,ONSET=12,24,216,64,56
ZERO=(0,5);BANK_ENTRIES=(ZERO,*((0,k) for k in range(11) if k!=5),*((1,j,(0,k),(0,h)) for j in range(WIDTH) for k in range(11) for h in range(11) if k!=h))


def sha(path):
    with path.open('rb') as f:return hashlib.file_digest(f,'sha256').hexdigest()


def ordinary(x):
    if isinstance(x,np.ndarray):return x.tolist()
    if isinstance(x,np.generic):return x.item()
    raise TypeError(type(x).__name__)


def serialized(v):return json.dumps(v,sort_keys=True,separators=(',',':'),default=ordinary,allow_nan=False).encode()


def lock():
    path=HERE/'freeze.json';pins=json.loads(path.read_text())['sha256']
    assert (HERE.parent.parent/'round_19/prototype/tree_head.py').relative_to(ROOT).as_posix() in pins
    assert (HERE.parent.parent/'round_21/prototype/a_head.py').relative_to(ROOT).as_posix() in pins
    for src in ('gate_head.py','API.md','PROTOCOL.md','STUDY_API.md','study.py'):
        assert (HERE/src).relative_to(ROOT).as_posix() in pins,src
    for name,digest in pins.items():
        if sha(ROOT/name)!=digest:raise RuntimeError(f'Changed frozen source {name}')
    return sha(path)


def inputs(seed,law,scenario):
    if law not in LAWS or scenario not in SCENARIOS:raise ValueError((law,scenario))
    order=list(range(WIDTH));random.Random(seed+1_000_000).shuffle(order)
    H,X,Z=order[:3];rng=random.Random(seed)
    feat=np.empty((BLOCKS,ROWS,WIDTH),np.uint8);v=np.empty((BLOCKS,ROWS),np.int8)
    ua=np.empty(v.shape,float);ub=np.empty_like(ua);base=np.empty(v.shape+(4,));theta=np.empty_like(base)
    base_a=np.empty_like(ua);true_a=np.empty_like(ua);offset=np.empty_like(ua);boff=np.empty_like(ua)
    states=np.empty(v.shape,np.uint8)
    def shifted(p,b):
        return p if b==0 else 1/(1+math.exp(-(math.log(p/(1-p))+b)))
    for t in range(BLOCKS):
        changed=t>=ONSET
        for i in range(ROWS):
            bits=tuple(rng.randrange(2) for _ in range(WIDTH));exo=2*rng.randrange(2)-1;u=rng.random();u2=rng.random()
            h,x,z=(2*bits[j]-1 for j in (H,X,Z))
            both=math.exp(.8*exo);discord=math.exp(math.log(2)-.4*exo);direction=1/(1+math.exp(-(.35*h+.10*exo)))
            norm=1+both+discord;qd=discord/norm
            q=(1/norm,qd*direction,qd*(1-direction),both/norm)
            m=q[1]+q[3]
            corrections={'common_subgroup':1. if t<120 else .75+.75*x,'common':1.,'persistent':x,'transient':x if t<72 else 0.,'stationary':0.}
            delta=corrections[law] if changed else 0.;bdelta=0.
            truth=shifted(m,delta);b0=shifted(q[2]/(q[0]+q[2]),bdelta);b1=shifted(q[3]/m,bdelta)
            theta[t,i]=q if delta==bdelta==0 else ((1-truth)*(1-b0),truth*(1-b1),(1-truth)*b0,truth*b1)
            ya=u<truth;yb=u2<(b1 if ya else b0)
            feat[t,i]=bits;v[t,i]=exo;ua[t,i]=u;ub[t,i]=u2;states[t,i]=int(ya)+2*int(yb)
            base[t,i]=q;base_a[t,i]=m;true_a[t,i]=truth;offset[t,i]=delta;boff[t,i]=bdelta
    masks=np.packbits(feat,axis=2,bitorder='little').view('<u2').reshape(v.shape)
    labels=np.stack((states&1,states>>1),axis=-1)
    arr=dict(bases=base,base_a=base_a,true_a=true_a,feature_masks=masks,exogenous_signs=v,a_uniforms=ua,b_uniforms=ub,
        labels=labels,native_valid=np.ones_like(labels,bool),label_states=states,true_offsets=offset,true_b_offsets=boff,true_probabilities=theta)
    HSH=lambda v:hashlib.sha256(v).hexdigest()
    hashes=dict(features_base_sha256=HSH(base.astype('>f8').tobytes()+feat.tobytes()),uniforms_sha256=HSH(ua.astype('>f8').tobytes()+ub.astype('>f8').tobytes()),
        input_sha256=HSH(states.tobytes()+base.astype('>f8').tobytes()+feat.tobytes()),warm_sha256=HSH(states[:WARM].tobytes()),through_pre_sha256=HSH(states[:ONSET].tobytes()))
    mask=np.ones_like(labels,bool)
    for t in range(WARM,BLOCKS):
        for i in range(ROWS):
            mask[t,i,0]=hashlib.sha256(f'R22-A|{seed}|{t}|{i}'.encode()).digest()[0]>=64
            mask[t,i,1]=False
    arr['assessment_mask']=~mask[...,0]
    visible=mask & arr['native_valid']
    supplied=np.where(visible,labels.astype(np.int8),np.int8(-1)).astype(np.int8)
    assert not np.shares_memory(supplied,labels)
    arr.update(experiment_mask=mask,visible_mask=visible,valid=visible,complete=visible.all(axis=-1),released_labels=supplied)
    for k,args in {'input_hash':('input',base,base_a,feat),'native_mask_hash':('native',arr['native_valid']),
                   'experiment_mask_hash':('experiment',mask),'release_hash':('release',supplied),
                   'latent_hash':('latent',states,theta,true_a,ua,ub)}.items():
        tag,*vs=args;arr[k]=np.stack([commit(tag,t,*(v[t] for v in vs)) for t in range(BLOCKS)])
    row=dict(seed=seed,law=law,scenario=scenario,feature_order=order,coordinates=dict(H=H,X=X,Z=Z),**hashes)
    return row,arr,feat


def commit(tag,t,*parts):
    h=hashlib.sha256(tag.encode('ascii')+b'\0'+struct.pack('<i',t))
    for p in parts:
        if isinstance(p,bytes):h.update(p)
        else:
            v=np.asarray(p);h.update(np.ascontiguousarray(v.astype(v.dtype.newbyteorder('<'),copy=False)).view('u1'))
    return np.frombuffer(h.digest(),np.uint8)


def history_commit(t,hist,incoming,released):
    return commit('history',t,*(part for b in hist for part in (struct.pack('<i',b),incoming[b],released[b])))


def history_arrays():
    release=np.full((2,BLOCKS),-1,np.int16);history=np.full((2,BLOCKS,4),-1,np.int16)
    for ci,d in enumerate(DELAYS):
        release[ci,:BLOCKS-d]=np.arange(d,BLOCKS)
        for t in range(d,BLOCKS):
            h=list(range(max(0,t-d-3),t-d+1));history[ci,t,-len(h):]=h
    return release,history


def allocate():
    shape=(2,len(MODES),BLOCKS,ROWS);g=(2,len(GATED),BLOCKS);base=(2,len(NATIVE),BLOCKS)
    arr=dict(probabilities=np.empty(shape+(4,)),a_probabilities=np.empty(shape),expected_losses=np.empty(shape),tree_ids=np.full(base,-1,np.int32),neighbor_counts=np.zeros(base,np.int32),
        bank_weights=np.empty((2,BLOCKS-WARM,len(BANK_ENTRIES))),bank_weight_hash=np.empty((2,BLOCKS-WARM,32),np.uint8),fit_history_hash=np.empty((2,BLOCKS,32),np.uint8),
        forecast_hash=np.empty((2,len(MODES),BLOCKS,32),np.uint8),shadow_hash=np.empty(g+(32,),np.uint8))
    for k in ('nominee_tree_ids','shadow_tree_ids','parent_tree_ids','split_service_parent_tree_ids','review_origins','shadow_indices','pending_review_blocks'):
        arr[k]=np.full(g,-1,np.int32)
    for k in ('shadow_probabilities','parent_probabilities','split_service_parent_probabilities'):
        arr[k]=np.full(g+(ROWS,4),np.nan)
        arr[k.replace('probabilities','a_probabilities')]=np.full(g+(ROWS,),np.nan)
    return arr


def fresh_loss(p,labels):
    first=labels[:,0];valid=first>=0
    return float(-np.log(np.where(first[valid]==1,p[valid],1-p[valid])).sum())


def check_gate(arr,ci,mi,gi,mode,delay,progress,reviews,visible):
    issued=arr['a_probabilities'][ci,mi];nom=arr['shadow_a_probabilities'][ci,gi];parent=arr['parent_a_probabilities'][ci,gi]
    ids=arr['nominee_tree_ids'][ci,gi];o=arr['review_origins'][ci,gi];k=arr['shadow_indices'][ci,gi]
    served=arr['tree_ids'][ci,mi]
    stages={int(t):[] for t in np.flatnonzero(ids>=0)}
    assert np.array_equal(np.flatnonzero(o>=0),[s['block_id'] for s in progress])
    assert np.array_equal(np.flatnonzero(ids>=0),[e['origin'] for e in reviews])
    for stage in progress:stages[stage['origin']].append(stage)
    for e in reviews:
        origin=e['origin'];gain=over_parent=0.;dropped=[];used=complete=discord=known=0;reason=decisive=None
        for index,stage in enumerate(stages[origin],1):
            t=stage['block_id'];assert t==origin+index-1 and k[t]==index and index<=4 and o[t]==origin
            assert arr['shadow_tree_ids'][ci,gi,t]==ids[origin] and served[t]==served[origin]
            if reason is not None:
                assert stage['discarded'] and not stage['used'];dropped.append(t);continue
            assert stage['used'] and not stage['discarded'];used+=1
            y=visible[t];known+=int((y[:,0]>=0).sum());ok=(y>=0).all(axis=1);complete+=int(ok.sum());discord+=int((ok & (y[:,0]!=y[:,1])).sum())
            inc=fresh_loss(issued[t],y);trial=fresh_loss(nom[t],y);gain+=inc-trial
            assert max(abs(inc-stage['incumbent_loss']),abs(trial-stage['nominee_loss']),abs(gain-stage['cumulative_gain']))<1e-8
            if e['edit']=='split':
                lp=fresh_loss(parent[t],y);over_parent+=lp-trial;assert abs(lp-stage['parent_loss'])<1e-8
            else:assert np.isnan(parent[t]).all()
            boundary=math.log(20) if e['edit']=='split' and mode in MATCHED else math.log(10)
            if gain>=boundary:reason='upper'
            elif gain<=-boundary:reason='lower'
            elif used==4:reason='horizon'
            if reason:decisive=t
        if reason is None:reason='terminal_censored';decisive=stages[origin][-1]['block_id']
        assert e['block_id']==decisive and e['reason']==reason and e['panels_used']==used
        assert e['cumulative_complete']==complete and e['cumulative_discordant']==discord and e['cumulative_known_a']==known
        assert list(e['discarded_issue_ids'])==dropped and abs(e['cumulative_gain']-gain)<1e-8
        first_future=decisive+delay
        if e['edit']=='split':
            pi=gain-over_parent
            assert max(abs(e['gain_ti']-gain),abs(e['gain_tp']-over_parent),abs(e['gain_pi']-pi))<1e-8
            eligible=(abs(gain)>=math.log(20) or used==4)
            if eligible:
                outcomes={}
                for arm in MATCHED:
                    promote=gain>=math.log(20) and (arm.startswith('unguarded') or over_parent>=math.log(10))
                    outcomes[arm]='T' if promote else 'P' if arm in ('guarded','unguarded') and pi>=math.log(20) else 'I'
                assert e['dispositions']==outcomes
            if mode in MATCHED and reason!='terminal_censored':assert e['decision_role']==e['dispositions'][mode]
            if e['installed']:
                expected=ids[origin] if e['installed_role']=='T' else arr['parent_tree_ids'][ci,gi,origin]
                assert first_future<BLOCKS and e['effective_issue_id']==first_future and served[first_future]==expected
        elif e['installed']:
            assert reason=='upper' and first_future<BLOCKS and served[first_future]==ids[origin]
        if first_future>=BLOCKS:assert not e['installed']



def paths(q,direct,features,visible):
    # q/features and the physically distinct visible feedback buffer are the only environmental inputs.
    from gate_head import GateHead
    arr=allocate();arr['release_before_issue'],arr['history_block_ids']=history_arrays()
    clocks={};timing={};trees=[ZERO];registry={ZERO:0}
    def treeid(tree):
        if tree is None:return -1
        if tree not in registry:registry[tree]=len(trees);trees.append(tree)
        return registry[tree]
    for ci,d in enumerate(DELAYS):
        arms={};times={}
        for mi,m in enumerate(NATIVE):
            gi=GATED.index(m) if m in GATED else None;incoming={};released={}
            start=time.perf_counter_ns();head=GateHead(WIDTH,m,d,WARM)
            tm=dict(construct_ns=time.perf_counter_ns()-start,warm_issue_ns=0,warm_release_ns=0,scored_issue_ns=0,scored_release_ns=0,terminal_release_ns=0,first_scored_issue_ns=0,native_commission_ns=0)
            ranks=[];progress=[];reviews=[];edits=[];service=[];service_rows=[];installs={};first_releases=[];next_panels={}
            def release(orig,before):
                tail=before is None;phase='terminal' if tail else 'warm' if before<WARM else 'scored'
                feedback=visible[orig].copy()
                assert not np.shares_memory(feedback,visible);released[orig]=commit('release',orig,feedback)
                tick=time.perf_counter_ns();v=head.release(orig,feedback,terminal=tail);tm[phase+'_release_ns']+=time.perf_counter_ns()-tick
                assert v['feedback_sha256']==hashlib.sha256(feedback.tobytes()).hexdigest()
                first_releases.append({k:x for k,x in v.items() if k not in ('progress','review','split_service')}|{'release_before_issue':before})
                ok=(feedback>=0).all(axis=1)
                assert (v['block_id'],v['complete_count'],v['row_count'],v['terminal'])==(orig,int(ok.sum()),ROWS,tail)
                assert v['discordant_count']==int((ok & (feedback[:,0]!=feedback[:,1])).sum())
                assert v['known_a_count']==int((feedback[:,0]>=0).sum())
                assert abs(v['served_scores']['a_loss']-fresh_loss(arr['a_probabilities'][ci,mi,orig],feedback))<1e-9
                for name,group in [('progress',progress),('review',reviews)]:
                    if v[name] is not None:group.append({**v[name],'release_before_issue':before})
                r=v['review']
                if r is not None and r['installed'] and r['edit']=='split' and r['installed_role']=='T':installs[before]=r['origin']
                for e in (v['split_service'] or []):service.append({**e,'release_before_issue':before})
            for t in range(BLOCKS):
                if t>=d:release(t-d,t)
                if t==WARM:pre=deepcopy(head.accounting())
                qt,mt,xt=q[t].copy(),direct[t].copy(),features[t].copy();incoming[t]=commit('input',t,qt,mt,xt)
                current=list(released)[-4:];fit=history_commit(t,current,incoming,released)
                if mi==0:arr['fit_history_hash'][ci,t]=fit
                else:assert np.array_equal(fit,arr['fit_history_hash'][ci,t])
                tick=time.perf_counter_ns();panel=head.issue(t,qt,xt,m=mt);elapsed=time.perf_counter_ns()-tick
                tm[('warm' if t<WARM else 'scored')+'_issue_ns']+=elapsed
                if t==WARM:
                    tm['first_scored_issue_ns']=elapsed;cut=deepcopy(head.commission_receipt);post=deepcopy(head.accounting())
                    if cut is not None:
                        origins=cut['arrived_warm_block_ids'];assert list(origins)==list(released)
                        cut['history_sha256']=history_commit(t,origins,incoming,released).tobytes().hex()
                assert panel.block_id==t;arr['probabilities'][ci,mi,t]=panel.probabilities
                arr['a_probabilities'][ci,mi,t]=panel.a_probabilities
                arr['forecast_hash'][ci,mi,t]=commit('forecast',t,panel.probabilities,panel.a_probabilities)
                arr['tree_ids'][ci,mi,t]=treeid(panel.tree)
                if panel.ranking is not None:
                    r=dict(panel.ranking,history_sha256=fit.tobytes().hex());ranks.append(r);arr['neighbor_counts'][ci,mi,t]=r['candidate_count']
                    assert list(r['history_block_ids'])==[int(x) for x in arr['history_block_ids'][ci,t] if x>=0]
                if panel.immediate_edit is not None:edits.append(dict(panel.immediate_edit))
                for sc in panel.service_comparisons:
                    assert np.array_equal(sc['a_probabilities'],sc['nominee_a_probabilities']) and np.array_equal(sc['probabilities'],sc['nominee_probabilities'])
                    stored={k:v for k,v in sc.items() if k not in ('a_probabilities','probabilities')}
                    stored['tree_id']=treeid(sc['tree']);stored['served_tree_id']=treeid(sc['served_tree'])
                    for role in ('incumbent','parent','nominee'):
                        stored[role+'_tree_id']=treeid(sc[role+'_tree'])
                    if sc['source'] in ('confirmed','fallback','retained'):
                        assert sc['origin'] not in next_panels
                        next_panels[sc['origin']]=len(service_rows)
                    service_rows.append(stored)
                    if gi is not None and t in installs and sc['origin']==installs[t]:
                        arr['split_service_parent_tree_ids'][ci,gi,t]=stored['parent_tree_id']
                        arr['split_service_parent_probabilities'][ci,gi,t]=sc['parent_probabilities']
                        arr['split_service_parent_a_probabilities'][ci,gi,t]=sc['parent_a_probabilities']
                if m in BANKS and t>=WARM:
                    w=panel.bank_weights;assert w.shape==(len(BANK_ENTRIES),) and abs(w.sum()-1)<1e-12 and np.all(w>=0)
                    arr['bank_weights'][ci,t-WARM]=w
                    arr['bank_weight_hash'][ci,t-WARM]=np.frombuffer(hashlib.sha256(w.astype('<f8',copy=False).tobytes()).digest(),np.uint8)
                if gi is not None:
                    idx=ci,gi,t
                    tag=0 if panel.shadow_tree is None else 1 if panel.parent_tree is None else 2
                    ps=() if tag==0 else (panel.probabilities,panel.a_probabilities,panel.shadow_probabilities,panel.shadow_a_probabilities)
                    if tag==2:ps+=panel.parent_probabilities,panel.parent_a_probabilities
                    arr['shadow_hash'][idx]=commit('shadow',t,bytes([tag]),*ps)
                    if panel.nominee_tree is not None:arr['nominee_tree_ids'][idx]=treeid(panel.nominee_tree)
                    if panel.pending_review_block is not None:arr['pending_review_blocks'][idx]=panel.pending_review_block
                    if panel.shadow_tree is not None:
                        arr['shadow_tree_ids'][idx]=treeid(panel.shadow_tree);arr['review_origins'][idx]=panel.review_origin;arr['shadow_indices'][idx]=panel.shadow_index
                        arr['shadow_probabilities'][idx]=panel.shadow_probabilities;arr['shadow_a_probabilities'][idx]=panel.shadow_a_probabilities
                        if panel.parent_tree is not None:
                            arr['parent_tree_ids'][idx]=treeid(panel.parent_tree);arr['parent_probabilities'][idx]=panel.parent_probabilities;arr['parent_a_probabilities'][idx]=panel.parent_a_probabilities
            preterminal=deepcopy(head.accounting())
            for orig in range(BLOCKS-d,BLOCKS):release(orig,None)
            if gi is not None:
                check_gate(arr,ci,mi,gi,m,d,progress,reviews,visible)
                assert np.flatnonzero(arr['split_service_parent_tree_ids'][ci,gi]>=0).tolist()==list(installs)
            p=arr['probabilities'][ci,mi];assert np.array_equal(p[:WARM],q[:WARM]) and np.max(abs(p.sum(axis=2)-1))<2e-12 and np.all(p>0)
            a=arr['a_probabilities'][ci,mi]
            assert np.array_equal(a[:WARM],direct[:WARM]) and np.allclose(p[...,1]+p[...,3],a,rtol=0,atol=2e-15)
            assert np.max(abs(p[...,0]*q[...,2]-p[...,2]*q[...,0]))<2e-15
            assert np.max(abs(p[...,1]*q[...,3]-p[...,3]*q[...,1]))<2e-15
            if m in BANKS:assert tuple(head.bank_entries)==BANK_ENTRIES
            tm['native_commission_ns']=getattr(head,'commission_elapsed_ns',0)
            matched=[]
            for e in reviews:
                if e['edit']!='split':continue
                index=next_panels.get(e['origin'])
                assert (index is None)==e['terminal']
                actual=service_rows[index] if index is not None else None
                if actual is not None:
                    assert actual['block_id']==e['release_before_issue']
                    name={'T':'nominee','P':'parent','I':'incumbent'}[e['decision_role']]
                    assert np.array_equal(actual[name+'_a_probabilities'],arr['a_probabilities'][ci,mi,actual['block_id']])
                matched.append(dict(origin=e['origin'],decisive_origin=e['block_id'],comparison_issue=actual['block_id'] if actual else None,
                    service_comparisons_index=index,decision_role=e['decision_role'],installed_role=e['installed_role'],terminal=e['terminal'],
                    tree_id=treeid(e['incumbent_tree']),parent_tree_id=treeid(e['parent_tree']),nominee_tree_id=treeid(e['nominee_tree'])))
            arms[m]=dict(next_comparisons=matched,commission=cut,first_releases=first_releases,rankings=ranks,immediate_edits=edits,progress=progress,reviews=reviews,split_service=service,service_comparisons=service_rows,
                cut_before_issue_work=pre,cut_after_issue_work=post,before_terminal_work=preterminal,work=deepcopy(head.accounting()),
                terminal_originals=list(range(BLOCKS-d,BLOCKS)),forecast_sha256=hashlib.sha256(p.astype('>f8').tobytes()).hexdigest())
            times[m]=tm
        clocks[str(d)]=dict(policies=arms);timing[str(d)]=times
    return dict(clocks=clocks,timing=timing,tree_catalog=trees),arr


def run(seed,law,scenario):
    if seed in SEEDS:lock()
    row,raw,features=inputs(seed,law,scenario)
    outcomes,arr=paths(raw['bases'].copy(),raw['base_a'].copy(),features.copy(),raw['released_labels'].copy())
    row.update(outcomes);arr.update(raw);theta=arr['true_probabilities']
    arr['probabilities'][:,-1]=theta;arr['a_probabilities'][:,-1]=arr['true_a']
    for ci in range(2):
        for t in range(BLOCKS):
            arr['forecast_hash'][ci,-1,t]=commit('forecast',t,theta[t],arr['true_a'][t])
            hist=[int(k) for k in arr['history_block_ids'][ci,t] if k>=0]
            assert np.array_equal(arr['fit_history_hash'][ci,t],history_commit(t,hist,arr['input_hash'],arr['release_hash']))
        arr['expected_losses'][ci]=-np.sum(theta*np.log(arr['probabilities'][ci]),axis=-1)
    return row,arr


def digest_array(a):
    return hashlib.sha256(np.ascontiguousarray(a).view('u1')).hexdigest()


def job(args):
    row,arr=run(*args)
    checks={k:digest_array(v) for k,v in arr.items()}
    row['array_sha256']=checks
    if args[0]==SEEDS[0]:
        again,other=run(*args)
        assert serialized({k:v for k,v in row.items() if k not in ('timing','array_sha256')})==serialized({k:v for k,v in again.items() if k!='timing'})
        assert checks=={k:digest_array(v) for k,v in other.items()}
    return row,arr


def field_metadata(arr):
    return {k:dict(shape=list(v.shape),dtype=v.dtype.str,bytes=v.nbytes) for k,v in arr.items()}


def cpu_times():
    own=resource.getrusage(resource.RUSAGE_SELF);children=resource.getrusage(resource.RUSAGE_CHILDREN)
    return own.ru_utime+children.ru_utime,own.ru_stime+children.ru_stime


def main():
    parser=argparse.ArgumentParser();parser.add_argument('workers',type=int,nargs='?',default=6)
    pairs=[(l,sc) for l in LAWS for sc in SCENARIOS]
    parser.add_argument('--stem',choices=[l+'_'+sc for l,sc in pairs])
    parser.add_argument('--output-dir',type=Path,default=HERE/'results')
    args=parser.parse_args();workers=args.workers
    selected=[(l,sc) for l,sc in pairs if args.stem is None or args.stem==l+'_'+sc]
    if not 1<=workers<=6:parser.error('Use one to six workers')
    start=time.perf_counter();user0,sys0=cpu_times();digest=lock()
    out=args.output_dir;out.mkdir(exist_ok=True,parents=True)
    manifest=dict(freeze_sha256=digest,seeds=SEEDS,laws=LAWS,policies=MODES,search_policies=GATED,delays=DELAYS,
        scenarios=SCENARIOS,bank_policies=BANKS,diagnostics=['truth'],native_policies=NATIVE,width=WIDTH,warm_blocks=WARM,scored_blocks=BLOCKS-WARM,block_rows=ROWS,
        phase_ranges=dict(warm=[0,WARM],stable=[WARM,ONSET],changed=[ONSET,BLOCKS],full=[WARM,BLOCKS],phase_one=[56,120],phase_two=[120,216],early_phase_one=[56,72],early_phase_two=[120,136],transient_after=[72,216]),
        state_labels=['00','10','01','11'],leaf_offsets=GRID,bank_entries=BANK_ENTRIES,repeat_seed=SEEDS[0],fields={},conditions={},ledgers={},event_ledgers={},
        array_digest='SHA-256 of contiguous uncompressed native little-endian bytes; dtype and shape recorded in fields.')
    common={};within_mask={};held={};names=[]
    with tempfile.TemporaryDirectory(dir=out) as temp:
        tmp=Path(temp)
        with ProcessPoolExecutor(max_workers=workers) as pool:
            for law,scenario in selected:
                stem=law+'_'+scenario;archive=stem+'.npz';events=stem+'.jsonl.gz';names.extend((archive,events));rows=[]
                with zipfile.ZipFile(tmp/archive,'w',compression=zipfile.ZIP_DEFLATED,compresslevel=4) as f, (tmp/events).open('wb') as raw:
                    with gzip.GzipFile(filename='',mode='wb',fileobj=raw,compresslevel=4,mtime=0) as ev:
                        for row,arr in pool.map(job,[(s,law,scenario) for s in SEEDS]):
                            seed=row['seed'];meta=field_metadata(arr)
                            for name,shape in meta.items():assert manifest['fields'].setdefault(name,shape)==shape
                            common_values=[row[k] for k in ('feature_order','features_base_sha256','uniforms_sha256','through_pre_sha256','warm_sha256')]
                            assert common.setdefault(seed,common_values)==common_values
                            h=digest_array(arr['probabilities'][:,:,:ONSET])
                            assert within_mask.setdefault((seed,scenario),h)==h
                            assert held.setdefault(seed,digest_array(arr['assessment_mask']))==digest_array(arr['assessment_mask'])
                            for k,v in arr.items():
                                with f.open(f'seed_{seed}_{k}.npy','w',force_zip64=True) as member:
                                    np.lib.format.write_array(member,v,allow_pickle=False)
                            ev.write(serialized(row)+b'\n')
                            rows.append({k:row[k] for k in ('seed','law','scenario','coordinates','input_sha256','warm_sha256','through_pre_sha256','features_base_sha256','uniforms_sha256','array_sha256')})
                assert [r['seed'] for r in rows]==list(SEEDS)
                with np.load(tmp/archive,allow_pickle=False) as saved:
                    assert len(saved.files)==len(SEEDS)*len(meta)
                    for row in rows:
                        for name,h in row['array_sha256'].items():assert digest_array(saved[f"seed_{row['seed']}_{name}"])==h
                with gzip.open(tmp/events,'rt') as opened:
                    for expected,observed in zip(rows,opened,strict=True):
                        record=json.loads(observed);assert record['seed']==expected['seed'] and record['array_sha256']==expected['array_sha256']
                manifest['ledgers'][archive]=sha(tmp/archive);manifest['event_ledgers'][events]=sha(tmp/events)
                manifest['conditions'][stem]=dict(law=law,scenario=scenario,archive=archive,events=events,fields=list(meta),bank_weights_stem=law+'_permanent',seeds=rows)
                print(f'{stem} verified: {len(rows)} seeds, both clocks, all 13 A and joint paths and original tree evidence',flush=True)
        assert lock()==digest
        (tmp/'controlled.json').write_bytes(serialized(manifest)+b'\n')
        user1,sys1=cpu_times()
        runtime=dict(command='OPENBLAS_NUM_THREADS=1 VECLIB_MAXIMUM_THREADS=1 OMP_NUM_THREADS=1 .venv/bin/python -B research/growth_coordination_20261120/round_22/prototype/study.py '+str(workers)+((' --stem '+args.stem) if args.stem else ''),
            timer='process perf_counter, combined self and joined children getrusage',
            wall_seconds=time.perf_counter()-start,user_cpu_seconds=user1-user0,system_cpu_seconds=sys1-sys0,workers=workers,
            streams=len(selected)*len(SEEDS),clocks=DELAYS,exit_code=0,freeze_sha256=digest,controlled_sha256=sha(tmp/'controlled.json'),
            python=platform.python_version(),numpy=np.__version__,platform=platform.platform(),machine=platform.machine(),logical_cpus=os.cpu_count(),
            thread_environment={k:os.environ.get(k) for k in ('OPENBLAS_NUM_THREADS','VECLIB_MAXIMUM_THREADS','OMP_NUM_THREADS')})
        (tmp/'runtime.json').write_text(json.dumps(runtime,indent=2)+'\n')
        for name in (*names,'controlled.json','runtime.json'):os.replace(tmp/name,out/name)
    print(f"Published {runtime['streams']} paired law/mask streams in {runtime['wall_seconds']:.2f} seconds",flush=True)


if __name__=='__main__':main()
