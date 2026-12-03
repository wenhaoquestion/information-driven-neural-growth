"""Paired-hour sensor-dropout tree experiment. Every stored model panel is an original issue."""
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
SEEDS=tuple(range(92000,92024));LAWS=('hetero','stationary','volume');SCENARIOS=('random','complete','observed_north','hidden_south');DELAYS=(2,1)
NATIVE=('base','warm_root','warm_tree','cc','co','oc','oo','root_cc','root_oo','bank_cc','bank_oo','immediate_oo')
GATED=('cc','co','oc','oo','root_cc','root_oo');BANKS=('bank_cc','bank_oo')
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
    for src in ('meter_head.py','API.md','PROTOCOL.md','STUDY_API.md','study.py'):
        assert (HERE/src).relative_to(ROOT).as_posix() in pins,src
    for name,digest in pins.items():
        if sha(ROOT/name)!=digest:raise RuntimeError(f'Changed frozen source {name}')
    return sha(path)


def inputs(seed,law,scenario):
    if law not in LAWS or scenario not in SCENARIOS:raise ValueError((law,scenario))
    order=list(range(WIDTH));random.Random(seed+1_000_000).shuffle(order)
    H,A,B=order[:3];rng=random.Random(seed)
    feat=np.empty((BLOCKS,ROWS,WIDTH),np.uint8);v=np.empty((BLOCKS,ROWS),np.int8)
    ua=np.empty(v.shape,float);ud=np.empty_like(ua);base=np.empty(v.shape+(4,));theta=np.empty_like(base);offset=np.empty_like(ua);states=np.empty(v.shape,np.uint8)
    for t in range(BLOCKS):
        changed=t>=ONSET
        for i in range(ROWS):
            bits=tuple(rng.randrange(2) for j in range(WIDTH));exo=2*rng.randrange(2)-1;u=rng.random();u2=rng.random()
            h,a,b=(2*bits[j]-1 for j in (H,A,B));delta=a if changed and law=='hetero' else 0
            both=math.exp(.8*exo);discord=math.exp(math.log(2)-.4*exo);s=1/(1+math.exp(-(.35*h+.10*exo)))
            norm=1+both+discord;qd=discord/norm
            base[t,i]=(1/norm,qd*s,qd*(1-s),both/norm)
            if changed and law=='volume':both=math.exp(.8*exo+1)
            total=1+both+discord;d=discord/total;sd=1/(1+math.exp(-(.35*h+.10*exo+delta)))
            theta[t,i]=(1/total,d*sd,d*(1-sd),both/total)
            state=0 if u<1/total else 3 if u<(1+both)/total else 1 if u2<sd else 2
            feat[t,i]=bits;v[t,i]=exo;ua[t,i]=u;ud[t,i]=u2;states[t,i]=state;offset[t,i]=delta
    masks=np.packbits(feat,axis=2,bitorder='little').view('<u2').reshape(v.shape)
    labels=np.stack((states&1,states>>1),axis=-1)
    arr=dict(bases=base,feature_masks=masks,exogenous_signs=v,aggregate_uniforms=ua,direction_uniforms=ud,labels=labels,native_valid=np.ones_like(labels,bool),label_states=states,true_offsets=offset,true_probabilities=theta)
    HSH=lambda v:hashlib.sha256(v).hexdigest()
    hashes=dict(features_base_sha256=HSH(base.astype('>f8').tobytes()+feat.tobytes()),uniforms_sha256=HSH(ua.astype('>f8').tobytes()+ud.astype('>f8').tobytes()),
        input_sha256=HSH(states.tobytes()+base.astype('>f8').tobytes()+feat.tobytes()),warm_sha256=HSH(states[:WARM].tobytes()),through_pre_sha256=HSH(states[:ONSET].tobytes()))
    mask=np.ones_like(labels,bool)
    for t in range(WARM,BLOCKS):
        for i in range(ROWS):
            u,vv=struct.unpack('>QQ',hashlib.sha256(f'R20-mask|{seed}|{t}|{i}'.encode()).digest()[:16])
            if scenario=='random' and u>=2**62:mask[t,i]=(vv<2**63,vv>=2**63)
            if scenario in ('observed_north','hidden_south'):
                conditioning=labels[t,i,int(scenario=='hidden_south')]
                mask[t,i,1]=u<(7 if conditioning else 1)*2**61
    visible=mask & arr['native_valid']
    supplied=np.where(visible,labels.astype(np.int8),np.int8(-1)).astype(np.int8)
    assert not np.shares_memory(supplied,labels)
    arr.update(experiment_mask=mask,visible_mask=visible,valid=visible,complete=visible.all(axis=-1),released_labels=supplied)
    for k,args in {'input_hash':('input',base,feat),'native_mask_hash':('native',arr['native_valid']),
                   'experiment_mask_hash':('experiment',mask),'release_hash':('release',supplied),
                   'latent_hash':('latent',states,theta,ua,ud)}.items():
        tag,*vs=args;arr[k]=np.stack([commit(tag,t,*(v[t] for v in vs)) for t in range(BLOCKS)])
    row=dict(seed=seed,law=law,scenario=scenario,feature_order=order,coordinates=dict(H=H,A=A,B=B),**hashes)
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
    arr=dict(probabilities=np.empty(shape+(4,)),expected_losses=np.empty(shape),tree_ids=np.full(base,-1,np.int32),neighbor_counts=np.zeros(base,np.int32),
        bank_weights=np.empty((2,len(BANKS),BLOCKS-WARM,len(BANK_ENTRIES))),fit_history_hash=np.empty((2,BLOCKS,32),np.uint8),
        forecast_hash=np.empty((2,len(MODES),BLOCKS,32),np.uint8),shadow_hash=np.empty(g+(32,),np.uint8))
    for k in ('nominee_tree_ids','shadow_tree_ids','parent_tree_ids','split_service_parent_tree_ids','review_origins','shadow_indices','pending_review_blocks'):
        arr[k]=np.full(g,-1,np.int32)
    for k in ('shadow_probabilities','parent_probabilities','split_service_parent_probabilities'):
        arr[k]=np.full(g+(ROWS,4),np.nan)
    return arr


def fresh_losses(p,supplied):
    n,s=supplied.T
    complete=(n>=0)&(s>=0);disc=complete&(n!=s)
    which=np.where(n[disc]==1,1,2);f=p[disc]
    cond=float(-np.log(f[np.arange(len(f)),which]/f[:,1:3].sum(axis=1)).sum())
    partial=0.
    for bit,only,side in ((n,(n>=0)&(s<0),1),(s,(s>=0)&(n<0),2)):
        pp=p[only,side]+p[only,3];partial-=np.log(np.where(bit[only]==1,pp,1-pp)).sum()
    return cond,cond+partial


def check_gate(arr,ci,mi,gi,mode,delay,progress,reviews,visible):
    issued=arr['probabilities'][ci,mi];nom=arr['shadow_probabilities'][ci,gi];parent=arr['parent_probabilities'][ci,gi]
    ids=arr['nominee_tree_ids'][ci,gi];o=arr['review_origins'][ci,gi];k=arr['shadow_indices'][ci,gi]
    served=arr['tree_ids'][ci,mi]
    ix=int(mode.endswith('o'));stages={int(t):[] for t in np.flatnonzero(ids>=0)}
    assert np.array_equal(np.flatnonzero(o>=0),[s['block_id'] for s in progress])
    assert np.array_equal(np.flatnonzero(ids>=0),[e['origin'] for e in reviews])
    for stage in progress:stages[stage['origin']].append(stage)
    for e in reviews:
        origin=e['origin'];gain=over_parent=0.;dropped=[];used=complete=discord=0;reason=decisive=None
        for index,stage in enumerate(stages[origin],1):
            t=stage['block_id'];assert t==origin+index-1 and k[t]==index and index<=4 and o[t]==origin
            assert arr['shadow_tree_ids'][ci,gi,t]==ids[origin] and served[t]==served[origin]
            if reason is not None:
                assert stage['discarded'] and not stage['used'];dropped.append(t);continue
            assert stage['used'] and not stage['discarded'];used+=1
            y=visible[t];ok=(y>=0).all(axis=1);complete+=int(ok.sum());discord+=int((ok & (y[:,0]!=y[:,1])).sum())
            inc=fresh_losses(issued[t],y)[ix];trial=fresh_losses(nom[t],y)[ix];gain+=inc-trial
            assert max(abs(inc-stage['incumbent_loss']),abs(trial-stage['nominee_loss']),abs(gain-stage['cumulative_gain']))<1e-8
            if e['edit']=='split':
                lp=fresh_losses(parent[t],y)[ix];over_parent+=lp-trial;assert abs(lp-stage['parent_loss'])<1e-8
            else:assert np.isnan(parent[t]).all()
            if gain>=math.log(10):reason='upper'
            elif gain<=-math.log(10):reason='lower'
            elif used==4:reason='horizon'
            if reason:decisive=t
        if reason is None:reason='terminal_censored';decisive=stages[origin][-1]['block_id']
        assert e['block_id']==decisive and e['reason']==reason and e['panels_used']==used
        assert e['cumulative_complete']==complete and e['cumulative_discordant']==discord
        assert list(e['discarded_issue_ids'])==dropped and abs(e['cumulative_gain']-gain)<1e-8
        if e['edit']=='split':assert abs(e['split_gain_over_parent']-over_parent)<1e-8
        assert e['qualified']==(reason=='upper') and e['installed']==(e['qualified'] and decisive+delay<BLOCKS)
        if e['installed']:assert e['effective_issue_id']==decisive+delay and served[decisive+delay]==ids[origin]
        else:assert e['effective_issue_id'] is None


def paths(q,features,visible):
    # q/features and the physically distinct visible feedback buffer are the only environmental inputs.
    from meter_head import MeterTreeHead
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
            start=time.perf_counter_ns();head=MeterTreeHead(WIDTH,m,d,WARM)
            tm=dict(construct_ns=time.perf_counter_ns()-start,warm_issue_ns=0,warm_release_ns=0,scored_issue_ns=0,scored_release_ns=0,terminal_release_ns=0,first_scored_issue_ns=0,native_commission_ns=0)
            ranks=[];progress=[];reviews=[];edits=[];service=[];service_rows=[];installs={};first_releases=[]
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
                for name,group in [('progress',progress),('review',reviews)]:
                    if v[name] is not None:group.append({**v[name],'release_before_issue':before})
                r=v['review']
                if r is not None and r['installed'] and r['edit']=='split':installs[before]=r['origin']
                for e in (v['split_service'] or []):service.append({**e,'release_before_issue':before})
            for t in range(BLOCKS):
                if t>=d:release(t-d,t)
                if t==WARM:pre=deepcopy(head.accounting())
                qt,xt=q[t].copy(),features[t].copy();incoming[t]=commit('input',t,qt,xt)
                current=list(released)[-4:];fit=history_commit(t,current,incoming,released)
                if mi==0:arr['fit_history_hash'][ci,t]=fit
                else:assert np.array_equal(fit,arr['fit_history_hash'][ci,t])
                tick=time.perf_counter_ns();panel=head.issue(t,qt,xt);elapsed=time.perf_counter_ns()-tick
                tm[('warm' if t<WARM else 'scored')+'_issue_ns']+=elapsed
                if t==WARM:
                    tm['first_scored_issue_ns']=elapsed;cut=deepcopy(head.commission_receipt);post=deepcopy(head.accounting())
                    if cut is not None:
                        origins=cut['arrived_warm_block_ids'];assert list(origins)==list(released)
                        cut['history_sha256']=history_commit(t,origins,incoming,released).tobytes().hex()
                assert panel.block_id==t;arr['probabilities'][ci,mi,t]=panel.probabilities
                arr['forecast_hash'][ci,mi,t]=commit('forecast',t,panel.probabilities)
                arr['tree_ids'][ci,mi,t]=treeid(panel.tree)
                if panel.ranking is not None:
                    r=dict(panel.ranking,history_sha256=fit.tobytes().hex());ranks.append(r);arr['neighbor_counts'][ci,mi,t]=r['candidate_count']
                    assert list(r['history_block_ids'])==[int(x) for x in arr['history_block_ids'][ci,t] if x>=0]
                if panel.immediate_edit is not None:edits.append(dict(panel.immediate_edit))
                for sc in panel.service_comparisons:
                    stored=dict(sc,tree_id=treeid(sc['tree']),parent_tree_id=treeid(sc['parent_tree']))
                    service_rows.append(stored)
                    if gi is not None and t in installs and sc['origin']==installs[t]:
                        arr['split_service_parent_tree_ids'][ci,gi,t]=stored['parent_tree_id']
                        arr['split_service_parent_probabilities'][ci,gi,t]=sc['parent_probabilities']
                if m in BANKS and t>=WARM:
                    w=panel.bank_weights;assert w.shape==(len(BANK_ENTRIES),) and abs(w.sum()-1)<1e-12 and np.all(w>=0)
                    arr['bank_weights'][ci,BANKS.index(m),t-WARM]=w
                if gi is not None:
                    idx=ci,gi,t
                    tag=0 if panel.shadow_tree is None else 1 if panel.parent_tree is None else 2
                    ps=() if tag==0 else (panel.probabilities,panel.shadow_probabilities) if tag==1 else (panel.probabilities,panel.shadow_probabilities,panel.parent_probabilities)
                    arr['shadow_hash'][idx]=commit('shadow',t,bytes([tag]),*ps)
                    if panel.nominee_tree is not None:arr['nominee_tree_ids'][idx]=treeid(panel.nominee_tree)
                    if panel.pending_review_block is not None:arr['pending_review_blocks'][idx]=panel.pending_review_block
                    if panel.shadow_tree is not None:
                        arr['shadow_tree_ids'][idx]=treeid(panel.shadow_tree);arr['review_origins'][idx]=panel.review_origin;arr['shadow_indices'][idx]=panel.shadow_index
                        arr['shadow_probabilities'][idx]=panel.shadow_probabilities
                        if panel.parent_tree is not None:
                            arr['parent_tree_ids'][idx]=treeid(panel.parent_tree);arr['parent_probabilities'][idx]=panel.parent_probabilities
            preterminal=deepcopy(head.accounting())
            for orig in range(BLOCKS-d,BLOCKS):release(orig,None)
            if gi is not None:
                check_gate(arr,ci,mi,gi,m,d,progress,reviews,visible)
                assert np.flatnonzero(arr['split_service_parent_tree_ids'][ci,gi]>=0).tolist()==list(installs)
            p=arr['probabilities'][ci,mi];assert np.array_equal(p[:WARM],q[:WARM]) and np.max(abs(p.sum(axis=2)-1))<2e-12 and np.all(p>0)
            assert np.allclose(p[:,:,[0,3]],q[:,:,[0,3]],rtol=0,atol=1e-15)
            if m in BANKS:assert tuple(head.bank_entries)==BANK_ENTRIES
            tm['native_commission_ns']=getattr(head,'commission_elapsed_ns',0)
            arms[m]=dict(commission=cut,first_releases=first_releases,rankings=ranks,immediate_edits=edits,progress=progress,reviews=reviews,split_service=service,service_comparisons=service_rows,
                cut_before_issue_work=pre,cut_after_issue_work=post,before_terminal_work=preterminal,work=deepcopy(head.accounting()),
                terminal_originals=list(range(BLOCKS-d,BLOCKS)),forecast_sha256=hashlib.sha256(p.astype('>f8').tobytes()).hexdigest())
            times[m]=tm
        clocks[str(d)]=dict(policies=arms);timing[str(d)]=times
    return dict(clocks=clocks,timing=timing,tree_catalog=trees),arr


def run(seed,law,scenario):
    if seed in SEEDS:lock()
    row,raw,features=inputs(seed,law,scenario)
    outcomes,arr=paths(raw['bases'].copy(),features.copy(),raw['released_labels'].copy())
    row.update(outcomes);arr.update(raw);theta=arr['true_probabilities']
    arr['probabilities'][:,-1]=theta
    for ci in range(2):
        for t in range(BLOCKS):
            arr['forecast_hash'][ci,-1,t]=commit('forecast',t,theta[t])
            hist=[int(k) for k in arr['history_block_ids'][ci,t] if k>=0]
            assert np.array_equal(arr['fit_history_hash'][ci,t],history_commit(t,hist,arr['input_hash'],arr['release_hash']))
        if scenario=='complete':
            a=arr['probabilities'][ci];ids=arr['tree_ids'][ci]
            for left,right in [('cc','oo'),('cc','co'),('cc','oc'),('root_cc','root_oo'),('bank_cc','bank_oo')]:
                i,j=MODES.index(left),MODES.index(right);assert np.max(np.abs(a[i]-a[j]))<1e-12
                assert np.array_equal(ids[i],ids[j])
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
    args=parser.parse_args();workers=args.workers
    if not 1<=workers<=6:parser.error('Use one to six workers')
    start=time.perf_counter();user0,sys0=cpu_times();digest=lock()
    out=HERE/'results';out.mkdir(exist_ok=True)
    manifest=dict(freeze_sha256=digest,seeds=SEEDS,laws=LAWS,policies=MODES,search_policies=GATED,delays=DELAYS,
        scenarios=SCENARIOS,bank_policies=BANKS,diagnostics=['truth'],native_policies=NATIVE,width=WIDTH,warm_blocks=WARM,scored_blocks=BLOCKS-WARM,block_rows=ROWS,
        phase_ranges=dict(warm=[0,WARM],stable=[WARM,ONSET],changed=[ONSET,BLOCKS],all=[WARM,BLOCKS]),
        state_labels=['00','10','01','11'],leaf_offsets=GRID,bank_entries=BANK_ENTRIES,repeat_seed=SEEDS[0],fields={},conditions={},ledgers={},event_ledgers={},
        array_digest='SHA-256 of contiguous uncompressed native little-endian bytes; dtype and shape recorded in fields.')
    common={};within_mask={};latent={};names=[]
    with tempfile.TemporaryDirectory(dir=out) as temp:
        tmp=Path(temp)
        with ProcessPoolExecutor(max_workers=workers) as pool:
            for law,scenario in ((l,s) for l in LAWS for s in SCENARIOS):
                stem=law+'_'+scenario;archive=stem+'.npz';events=stem+'.jsonl.gz';names.extend((archive,events));rows=[]
                with zipfile.ZipFile(tmp/archive,'w',compression=zipfile.ZIP_DEFLATED,compresslevel=4) as f, (tmp/events).open('wb') as raw:
                    with gzip.GzipFile(filename='',mode='wb',fileobj=raw,compresslevel=4,mtime=0) as ev:
                        for row,arr in pool.map(job,[(s,law,scenario) for s in SEEDS]):
                            seed=row['seed'];meta=field_metadata(arr)
                            if manifest['fields']:assert meta==manifest['fields']
                            else:manifest['fields']=meta
                            common_values=[row[k] for k in ('feature_order','features_base_sha256','uniforms_sha256','through_pre_sha256','warm_sha256')]
                            assert common.setdefault(seed,common_values)==common_values
                            h=digest_array(arr['probabilities'][:,:,:ONSET])
                            assert within_mask.setdefault((seed,scenario),h)==h
                            lh=digest_array(arr['latent_hash']);assert latent.setdefault((seed,law),lh)==lh
                            for k,v in arr.items():
                                with f.open(f'seed_{seed}_{k}.npy','w',force_zip64=True) as member:
                                    np.lib.format.write_array(member,v,allow_pickle=False)
                            ev.write(serialized(row)+b'\n')
                            rows.append({k:row[k] for k in ('seed','law','scenario','coordinates','input_sha256','warm_sha256','through_pre_sha256','features_base_sha256','uniforms_sha256','array_sha256')})
                assert [r['seed'] for r in rows]==list(SEEDS)
                with np.load(tmp/archive,allow_pickle=False) as saved:
                    assert len(saved.files)==len(SEEDS)*len(manifest['fields'])
                    for row in rows:
                        for name,h in row['array_sha256'].items():assert digest_array(saved[f"seed_{row['seed']}_{name}"])==h
                with gzip.open(tmp/events,'rt') as opened:
                    for expected,observed in zip(rows,opened,strict=True):
                        record=json.loads(observed);assert record['seed']==expected['seed'] and record['array_sha256']==expected['array_sha256']
                manifest['ledgers'][archive]=sha(tmp/archive);manifest['event_ledgers'][events]=sha(tmp/events)
                manifest['conditions'][stem]=dict(law=law,scenario=scenario,archive=archive,events=events,seeds=rows)
                print(f'{stem} verified: {len(rows)} seeds, both clocks, all 13 joint paths and original tree evidence',flush=True)
        assert lock()==digest
        (tmp/'controlled.json').write_bytes(serialized(manifest)+b'\n')
        user1,sys1=cpu_times()
        runtime=dict(command='OPENBLAS_NUM_THREADS=1 VECLIB_MAXIMUM_THREADS=1 OMP_NUM_THREADS=1 .venv/bin/python -B research/growth_coordination_20261120/round_20/prototype/study.py '+str(workers),
            timer='process perf_counter, combined self and joined children getrusage',
            wall_seconds=time.perf_counter()-start,user_cpu_seconds=user1-user0,system_cpu_seconds=sys1-sys0,workers=workers,
            streams=288,clocks=DELAYS,exit_code=0,freeze_sha256=digest,controlled_sha256=sha(tmp/'controlled.json'),
            python=platform.python_version(),numpy=np.__version__,platform=platform.platform(),machine=platform.machine(),logical_cpus=os.cpu_count(),
            thread_environment={k:os.environ.get(k) for k in ('OPENBLAS_NUM_THREADS','VECLIB_MAXIMUM_THREADS','OMP_NUM_THREADS')})
        (tmp/'runtime.json').write_text(json.dumps(runtime,indent=2)+'\n')
        for name in (*names,'controlled.json','runtime.json'):os.replace(tmp/name,out/name)
    print(f'Published 288 paired law/mask streams in {runtime["wall_seconds"]:.2f} seconds',flush=True)


if __name__=='__main__':main()
