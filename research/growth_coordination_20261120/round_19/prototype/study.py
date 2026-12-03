"""Paired-hour controlled tree experiment. Every stored model panel is an original issue."""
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
import tempfile
import time
import zipfile

import numpy as np

HERE=Path(__file__).resolve().parent;ROOT=HERE.parents[3]
SEEDS=tuple(range(91900,91924));LAWS=('hetero','uniform','interaction','volume','stationary');DELAYS=(2,1)
NATIVE=('base','warm_root','warm_tree','topology','immediate','conditional','root','marginal','marginal_root','bank','named')
GATED=('topology','conditional','root','marginal','marginal_root','named')
MODES=(*NATIVE,'product','truth')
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
    for src in ('tree_head.py','API.md','PROTOCOL.md','STUDY_API.md','study.py'):
        assert (HERE/src).relative_to(ROOT).as_posix() in pins,src
    for name,digest in pins.items():
        if sha(ROOT/name)!=digest:raise RuntimeError(f'Changed frozen source {name}')
    return sha(path)


def inputs(seed,law):
    if law not in LAWS:raise ValueError(law)
    order=list(range(WIDTH));random.Random(seed+1_000_000).shuffle(order)
    H,A,B=order[:3];rng=random.Random(seed)
    feat=np.empty((BLOCKS,ROWS,WIDTH),np.uint8);v=np.empty((BLOCKS,ROWS),np.int8)
    ua=np.empty(v.shape,float);ud=np.empty_like(ua);base=np.empty(v.shape+(4,));theta=np.empty_like(base);offset=np.empty_like(ua);states=np.empty(v.shape,np.uint8)
    for t in range(BLOCKS):
        changed=t>=ONSET
        for i in range(ROWS):
            bits=tuple(rng.randrange(2) for j in range(WIDTH));exo=2*rng.randrange(2)-1;u=rng.random();u2=rng.random()
            h,a,b=(2*bits[j]-1 for j in (H,A,B));delta={'hetero':a,'uniform':1,'interaction':a*b,'volume':0,'stationary':0}[law] if changed else 0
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
    arr=dict(bases=base,feature_masks=masks,exogenous_signs=v,aggregate_uniforms=ua,direction_uniforms=ud,labels=labels,valid=np.ones_like(labels,bool),
        complete=np.ones_like(states,bool),label_states=states,true_offsets=offset,true_probabilities=theta)
    HSH=lambda v:hashlib.sha256(v).hexdigest()
    hashes=dict(features_base_sha256=HSH(base.astype('>f8').tobytes()+feat.tobytes()),uniforms_sha256=HSH(ua.astype('>f8').tobytes()+ud.astype('>f8').tobytes()),
        input_sha256=HSH(states.tobytes()+base.astype('>f8').tobytes()+feat.tobytes()),warm_sha256=HSH(states[:WARM].tobytes()),through_pre_sha256=HSH(states[:ONSET].tobytes()))
    row=dict(seed=seed,law=law,feature_order=order,coordinates=dict(H=H,A=A,B=B),named_predicates={'hetero':[A],'interaction':sorted((A,B))}.get(law,[]),**hashes)
    return row,arr,feat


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
        bank_weights=np.empty((2,BLOCKS-WARM,len(BANK_ENTRIES))))
    for k in ('nominee_tree_ids','shadow_tree_ids','parent_tree_ids','split_service_parent_tree_ids','review_origins','shadow_indices','pending_review_blocks'):
        arr[k]=np.full(g,-1,np.int32)
    for k in ('shadow_probabilities','shadow_incumbent_probabilities','parent_probabilities','split_service_parent_probabilities'):
        arr[k]=np.full(g+(ROWS,4),np.nan)
    return arr


def objective(p,states,marginal=False):
    north=(states&1).astype(bool);south=(states>>1).astype(bool)
    if marginal:
        n=p[:,1]+p[:,3];s=p[:,2]+p[:,3]
        return float((-.5*np.log(np.where(north,n,1-n))-.5*np.log(np.where(south,s,1-s))).sum())
    keep=north^south;which=np.where(north[keep],1,2)
    d=p[keep];return float(-np.log(d[np.arange(len(d)),which]/(d[:,1]+d[:,2])).sum())


def verify_gate(arr,ci,mi,gi,mode,delay,progress,reviews):
    inc=arr['shadow_incumbent_probabilities'][ci,gi];nom=arr['shadow_probabilities'][ci,gi];parent=arr['parent_probabilities'][ci,gi]
    ids=arr['nominee_tree_ids'][ci,gi];o=arr['review_origins'][ci,gi];k=arr['shadow_indices'][ci,gi];served=arr['tree_ids'][ci,mi]
    labels=arr['label_states'];marginal=mode.startswith('marginal');stages={int(t):[] for t in np.flatnonzero(ids>=0)}
    assert np.array_equal(np.flatnonzero(o>=0),[s['block_id'] for s in progress])
    assert np.array_equal(np.flatnonzero(ids>=0),[e['origin'] for e in reviews])
    for s in progress:stages[s['origin']].append(s)
    threshold=math.log(10)
    for e in reviews:
        t=e['origin'];evidence=0.;parent_gain=0.;valid=discord=used=0;dropped=[];reason=None;decisive=None
        for j,s in enumerate(stages[t],1):
            b=s['block_id'];assert j<=4 and o[b]==t and k[b]==j and b==t+j-1
            assert s['shadow_index']==j and arr['shadow_tree_ids'][ci,gi,b]==ids[t]
            assert served[b]==served[t] and np.array_equal(inc[b],arr['probabilities'][ci,mi,b])
            if reason is not None:
                assert s['discarded'] and not s['used'];dropped.append(b);continue
            assert s['used'] and not s['discarded'];yy=labels[b];used+=1;valid+=ROWS;discord+=int(((yy==1)|(yy==2)).sum())
            l0=objective(inc[b],yy,marginal);l1=objective(nom[b],yy,marginal);gain=l0-l1;evidence+=gain
            assert max(abs(l0-s['incumbent_loss']),abs(l1-s['nominee_loss']),abs(gain-s['gain']),abs(evidence-s['cumulative_gain']))<5e-9
            if not marginal:
                idx=np.arange(ROWS);joint=float(np.log(nom[b,idx,yy]/inc[b,idx,yy]).sum());assert abs(joint-gain)<2e-10
            if e['edit']=='split':
                lp=objective(parent[b],yy,marginal);parent_gain+=lp-l1;assert abs(lp-s['parent_loss'])<1e-9
            else:assert np.isnan(parent[b]).all()
            support=valid if marginal else discord
            if support and evidence>=threshold:reason='upper'
            elif support and evidence<=-threshold:reason='lower'
            elif used==4:reason='horizon'
            if reason:decisive=b
        if reason is None:reason='terminal_censored';decisive=stages[t][-1]['block_id']
        assert e['block_id']==decisive and e['reason']==reason and e['panels_used']==used and e['cumulative_discordant']==discord and e['cumulative_complete']==valid
        assert list(e['discarded_issue_ids'])==dropped and abs(e['cumulative_gain']-evidence)<5e-9
        if e['edit']=='split':assert abs(e['split_gain_over_parent']-parent_gain)<5e-9
        assert e['qualified']==(reason=='upper') and e['installed']==(e['qualified'] and decisive+delay<BLOCKS)
        if e['installed']:assert e['effective_issue_id']==decisive+delay and served[decisive+delay]==ids[t]
        else:assert e['effective_issue_id'] is None


def run(seed,law):
    from tree_head import JointTreeHead
    if seed in SEEDS:lock()
    row,arr,features=inputs(seed,law);arr.update(allocate());q=arr['bases'];y=arr['labels'];theta=arr['true_probabilities']
    arr['release_before_issue'],arr['history_block_ids']=history_arrays()
    trees=[ZERO];registry={ZERO:0}
    def treeid(tree):
        if tree is None:return -1
        if tree not in registry:registry[tree]=len(trees);trees.append(tree)
        return registry[tree]
    row.update(clocks={},timing={})
    n=q[:,:,1]+q[:,:,3];s=q[:,:,2]+q[:,:,3]
    product=np.stack(((1-n)*(1-s),n*(1-s),(1-n)*s,n*s),axis=-1)
    for ci,d in enumerate(DELAYS):
        arms={};times={}
        for mi,m in enumerate(NATIVE):
            gi=GATED.index(m) if m in GATED else None;kw={'allowed_predicates':row['named_predicates']} if m=='named' else {}
            start=time.perf_counter_ns();head=JointTreeHead(WIDTH,m,d,WARM,**kw)
            tm=dict(construct_ns=time.perf_counter_ns()-start,warm_issue_ns=0,warm_release_ns=0,scored_issue_ns=0,scored_release_ns=0,terminal_release_ns=0,first_scored_issue_ns=0,native_commission_ns=0)
            ranks=[];progress=[];reviews=[];edits=[];service=[];service_rows=[];installs={}
            def release(orig,before):
                tail=before is None;phase='terminal' if tail else 'warm' if before<WARM else 'scored'
                tick=time.perf_counter_ns();v=head.release(orig,y[orig],terminal=tail);tm[phase+'_release_ns']+=time.perf_counter_ns()-tick
                assert (v['block_id'],v['complete_count'],v['row_count'],v['terminal'])==(orig,ROWS,ROWS,tail)
                assert v['discordant_count']==int((y[orig,:,0]!=y[orig,:,1]).sum())
                for name,group in [('progress',progress),('review',reviews)]:
                    if v[name] is not None:group.append({**v[name],'release_before_issue':before})
                r=v['review']
                if r is not None and r['installed'] and r['edit']=='split':installs[before]=r['origin']
                for e in (v['split_service'] or []):service.append({**e,'release_before_issue':before})
            for t in range(BLOCKS):
                if t>=d:release(t-d,t)
                if t==WARM:pre=deepcopy(head.accounting())
                tick=time.perf_counter_ns();panel=head.issue(t,q[t],features[t]);elapsed=time.perf_counter_ns()-tick
                tm[('warm' if t<WARM else 'scored')+'_issue_ns']+=elapsed
                if t==WARM:
                    tm['first_scored_issue_ns']=elapsed;cut=deepcopy(head.commission_receipt);post=deepcopy(head.accounting())
                assert panel.block_id==t;arr['probabilities'][ci,mi,t]=panel.probabilities
                arr['tree_ids'][ci,mi,t]=treeid(panel.tree)
                if panel.ranking is not None:
                    r=dict(panel.ranking);ranks.append(r);arr['neighbor_counts'][ci,mi,t]=r['candidate_count']
                    assert list(r['history_block_ids'])==[int(x) for x in arr['history_block_ids'][ci,t] if x>=0]
                if panel.immediate_edit is not None:edits.append(dict(panel.immediate_edit))
                for sc in panel.service_comparisons:
                    stored=dict(sc,tree_id=treeid(sc['tree']),parent_tree_id=treeid(sc['parent_tree']))
                    service_rows.append(stored)
                    if gi is not None and t in installs and sc['origin']==installs[t]:
                        arr['split_service_parent_tree_ids'][ci,gi,t]=stored['parent_tree_id']
                        arr['split_service_parent_probabilities'][ci,gi,t]=sc['parent_probabilities']
                if m=='bank' and t>=WARM:
                    w=panel.bank_weights;assert w.shape==(len(BANK_ENTRIES),) and abs(w.sum()-1)<1e-12 and np.all(w>=0)
                    arr['bank_weights'][ci,t-WARM]=w
                if gi is not None:
                    idx=ci,gi,t
                    if panel.nominee_tree is not None:arr['nominee_tree_ids'][idx]=treeid(panel.nominee_tree)
                    if panel.pending_review_block is not None:arr['pending_review_blocks'][idx]=panel.pending_review_block
                    if panel.shadow_tree is not None:
                        arr['shadow_tree_ids'][idx]=treeid(panel.shadow_tree);arr['review_origins'][idx]=panel.review_origin;arr['shadow_indices'][idx]=panel.shadow_index
                        arr['shadow_probabilities'][idx]=panel.shadow_probabilities;arr['shadow_incumbent_probabilities'][idx]=panel.probabilities
                        if panel.parent_tree is not None:
                            arr['parent_tree_ids'][idx]=treeid(panel.parent_tree);arr['parent_probabilities'][idx]=panel.parent_probabilities
            preterminal=deepcopy(head.accounting())
            for orig in range(BLOCKS-d,BLOCKS):release(orig,None)
            if gi is not None:
                verify_gate(arr,ci,mi,gi,m,d,progress,reviews)
                assert np.flatnonzero(arr['split_service_parent_tree_ids'][ci,gi]>=0).tolist()==list(installs)
            p=arr['probabilities'][ci,mi];assert np.array_equal(p[:WARM],q[:WARM]) and np.max(abs(p.sum(axis=2)-1))<2e-12 and np.all(p>0)
            assert np.allclose(p[:,:,[0,3]],q[:,:,[0,3]],rtol=0,atol=1e-15)
            if m=='bank':assert tuple(head.bank_entries)==BANK_ENTRIES
            tm['native_commission_ns']=getattr(head,'commission_elapsed_ns',0)
            arms[m]=dict(commission=cut,rankings=ranks,immediate_edits=edits,progress=progress,reviews=reviews,split_service=service,service_comparisons=service_rows,
                cut_before_issue_work=pre,cut_after_issue_work=post,before_terminal_work=preterminal,work=deepcopy(head.accounting()),
                terminal_originals=list(range(BLOCKS-d,BLOCKS)),forecast_sha256=hashlib.sha256(p.astype('>f8').tobytes()).hexdigest())
            times[m]=tm
        arr['probabilities'][ci,-2:]=np.stack((product,theta))
        arr['expected_losses'][ci]=-np.sum(theta*np.log(arr['probabilities'][ci]),axis=-1)
        row['clocks'][str(d)]=dict(policies=arms);row['timing'][str(d)]=times
    row['tree_catalog']=trees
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
        diagnostics=['named','product','truth'],native_policies=NATIVE,width=WIDTH,warm_blocks=WARM,scored_blocks=BLOCKS-WARM,block_rows=ROWS,
        phase_ranges=dict(warm=[0,WARM],stable=[WARM,ONSET],changed=[ONSET,BLOCKS],all=[WARM,BLOCKS]),
        state_labels=['00','10','01','11'],leaf_offsets=GRID,bank_entries=BANK_ENTRIES,repeat_seed=SEEDS[0],fields={},conditions={},ledgers={},event_ledgers={},
        array_digest='SHA-256 of contiguous uncompressed native little-endian bytes; dtype and shape recorded in fields.')
    common={};names=[]
    with tempfile.TemporaryDirectory(dir=out) as temp:
        tmp=Path(temp)
        with ProcessPoolExecutor(max_workers=workers) as pool:
            for law in LAWS:
                archive=law+'.npz';events=law+'.jsonl.gz';names.extend((archive,events));rows=[]
                with zipfile.ZipFile(tmp/archive,'w',compression=zipfile.ZIP_DEFLATED,compresslevel=4) as f, (tmp/events).open('wb') as raw:
                    with gzip.GzipFile(filename='',mode='wb',fileobj=raw,compresslevel=4,mtime=0) as ev:
                        for row,arr in pool.map(job,[(s,law) for s in SEEDS]):
                            seed=row['seed'];meta=field_metadata(arr)
                            if manifest['fields']:assert meta==manifest['fields']
                            else:manifest['fields']=meta
                            common_values=[row[k] for k in ('feature_order','features_base_sha256','uniforms_sha256','through_pre_sha256','warm_sha256')]
                            # The named arm is given a different restricted library on different laws.
                            same_axes=[j for j,m in enumerate(MODES) if m!='named']
                            common_values.append(digest_array(arr['probabilities'][:,same_axes,:ONSET]))
                            assert common.setdefault(seed,common_values)==common_values
                            for k,v in arr.items():
                                with f.open(f'seed_{seed}_{k}.npy','w',force_zip64=True) as member:
                                    np.lib.format.write_array(member,v,allow_pickle=False)
                            ev.write(serialized(row)+b'\n')
                            rows.append({k:row[k] for k in ('seed','law','named_predicates','coordinates','input_sha256','warm_sha256','through_pre_sha256','features_base_sha256','uniforms_sha256','array_sha256')})
                assert [r['seed'] for r in rows]==list(SEEDS)
                with np.load(tmp/archive,allow_pickle=False) as saved:
                    assert len(saved.files)==len(SEEDS)*len(manifest['fields'])
                    for row in rows:
                        for name,h in row['array_sha256'].items():assert digest_array(saved[f"seed_{row['seed']}_{name}"])==h
                with gzip.open(tmp/events,'rt') as opened:
                    for expected,observed in zip(rows,opened,strict=True):
                        record=json.loads(observed);assert record['seed']==expected['seed'] and record['array_sha256']==expected['array_sha256']
                manifest['ledgers'][archive]=sha(tmp/archive);manifest['event_ledgers'][events]=sha(tmp/events)
                manifest['conditions'][law]=dict(archive=archive,events=events,seeds=rows)
                print(f'{law} verified: {len(rows)} seeds, both clocks, all 13 joint paths and original tree evidence',flush=True)
        assert lock()==digest
        (tmp/'controlled.json').write_bytes(serialized(manifest)+b'\n')
        user1,sys1=cpu_times()
        runtime=dict(command='OPENBLAS_NUM_THREADS=1 VECLIB_MAXIMUM_THREADS=1 OMP_NUM_THREADS=1 .venv/bin/python -B research/growth_coordination_20261120/round_19/prototype/study.py '+str(workers),
            timer='process perf_counter, combined self and joined children getrusage',
            wall_seconds=time.perf_counter()-start,user_cpu_seconds=user1-user0,system_cpu_seconds=sys1-sys0,workers=workers,
            streams=120,clocks=DELAYS,exit_code=0,freeze_sha256=digest,controlled_sha256=sha(tmp/'controlled.json'),
            python=platform.python_version(),numpy=np.__version__,platform=platform.platform(),machine=platform.machine(),logical_cpus=os.cpu_count(),
            thread_environment={k:os.environ.get(k) for k in ('OPENBLAS_NUM_THREADS','VECLIB_MAXIMUM_THREADS','OMP_NUM_THREADS')})
        (tmp/'runtime.json').write_text(json.dumps(runtime,indent=2)+'\n')
        for name in (*names,'controlled.json','runtime.json'):os.replace(tmp/name,out/name)
    print(f'Published 120 paired streams in {runtime["wall_seconds"]:.2f} seconds',flush=True)


if __name__=='__main__':main()
