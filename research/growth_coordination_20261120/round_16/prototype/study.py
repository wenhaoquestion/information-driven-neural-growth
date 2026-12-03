"""Executable registered controlled generator and original forecast ledger for Round 16."""
import argparse
from concurrent.futures import ProcessPoolExecutor
from copy import deepcopy
import gzip
import hashlib
from itertools import combinations
import json
import math
import os
from pathlib import Path
import platform
import random
import resource
import sys
import tempfile
import time
import zipfile

import numpy as np

HERE=Path(__file__).resolve().parent
ROOT=HERE.parents[3]
SEEDS=tuple(range(91600,91624))
LAWS=('shared','one_overlap','disjoint','pair','stationary')
MODES=('base','warm_anchor','warm_two','warm_child','warm_flat','immediate','served_parent','flat','shifted_parent','ranked_generator','pair_residual')
GATED=MODES[6:]
DELAYS=(2,1)
WIDTH,WARM,BLOCKS,ROWS,ONSET=12,24,216,64,56
OFFSETS=(-1.,-.5,.5,1.)
PHYSICAL=tuple(combinations(range(WIDTH),2))+tuple(combinations(range(WIDTH),3))
CATALOG=(None,*(s+(d,) for s in PHYSICAL for d in OFFSETS))
GLOBAL_ID={e:i for i,e in enumerate(CATALOG)}
PATH_FIELDS=('probabilities','expected_losses','anchor_ids','ranked_parent_ids','residual_ids','active_ids','neighbor_counts','library_counts','panel_unique_counts','function_match')
GATE_FIELDS=('nominee_ids','pending_review_blocks','shadow_probabilities')
SOURCES=('study.py','STUDY_API.md','generator_head.py')
CLOCKS={str(d):i for i,d in enumerate(DELAYS)}


def ordinary(x):
    if isinstance(x,np.ndarray):return x.tolist()
    if isinstance(x,np.generic):return x.item()
    raise TypeError(type(x).__name__)


def serialized(d):
    return json.dumps(d,sort_keys=True,separators=(',',':'),default=ordinary,allow_nan=False).encode()


def sha(path):
    with path.open('rb') as f:return hashlib.file_digest(f,'sha256').hexdigest()


def lock():
    manifest=HERE/'freeze.json';pins=json.loads(manifest.read_text())['sha256']
    for s in SOURCES:
        assert (HERE/s).relative_to(ROOT).as_posix() in pins,s
    for n,h in pins.items():
        if sha(ROOT/n)!=h:raise RuntimeError(f'Changed frozen source {n}')
    return sha(manifest)


def inputs(seed,law):
    """Random calls, feature shuffle, and scalar probability conversions follow Round 14."""
    order=list(range(WIDTH));random.Random(seed+1_000_000).shuffle(order)
    main,a,b,c,d,e=order[:6]
    coords=dict(zip(('main','A','B','C','D','E'),order[:6],strict=True))
    named={'shared':(a,b,c),'one_overlap':(a,c,d),'disjoint':(c,d,e),'pair':(c,d),'stationary':()}[law]
    named=tuple(sorted(named))
    parent=tuple(sorted((a,b)))
    U=GLOBAL_ID[parent+(1.,)];V=GLOBAL_ID[named+(-1.,)] if named else 0
    rng=random.Random(seed);z=np.empty((BLOCKS,ROWS,WIDTH),np.int8)
    q=np.empty((BLOCKS,ROWS));u=np.empty_like(q);p=np.empty_like(q);exo=np.empty(q.shape,np.int8)
    truth=np.zeros((BLOCKS,2),np.int16);truth[:,0]=U;truth[ONSET:,1]=V
    for t in range(BLOCKS):
        for i in range(ROWS):
            zz=tuple(2*rng.getrandbits(1)-1 for _ in range(WIDTH))
            x=2*rng.getrandbits(1)-1;draw=rng.random();h=.4*x+.65*zz[main]
            eta=h+zz[a]*zz[b]
            if t>=ONSET and named:eta-=math.prod(zz[j] for j in named)
            z[t,i]=zz;exo[t,i]=x;u[t,i]=draw
            q[t,i]=1/(1+math.exp(-h));p[t,i]=1/(1+math.exp(-eta))
    bits=((z+1)//2).astype(np.uint8);masks=np.packbits(bits,axis=2,bitorder='little').view('<u2').reshape(q.shape)
    yy=(u<p).astype('u1');raw=np.empty(q.shape,dtype=[('base','>f8'),('bits','u1',(WIDTH,)),('label','u1')])
    raw['base'],raw['bits'],raw['label']=q,bits,yy
    H=lambda v:hashlib.sha256(v).hexdigest()
    hashes=dict(warm_sha256=H(raw[:WARM].tobytes()),through_pre_sha256=H(raw[:ONSET].tobytes()),input_sha256=H(raw.tobytes()),
        features_base_sha256=H(bits.tobytes()+q.astype('>f8').tobytes()),uniforms_sha256=H(u.astype('>f8').tobytes()))
    arrays=dict(bases=q,feature_masks=masks,exogenous_signs=exo,label_uniforms=u,labels=yy,valid=np.ones(q.shape,bool),
        true_probabilities=p,true_entry_ids=truth)
    return arrays,z,dict(seed=seed,law=law,coordinates=coords,feature_order=order,U=U,V=V,named_residual=named,**hashes)


def signature_matrix(z):
    # Each uint64 stores a physical monomial's value on all 64 original rows.
    src=np.ascontiguousarray((z>0).transpose(0,2,1))
    cols=np.packbits(src,axis=2,bitorder='little').view('<u8')[:,:,0]
    signs=np.empty((BLOCKS,len(PHYSICAL)),np.uint64)
    for i,term in enumerate(PHYSICAL):
        sig=cols[:,term[0]]^cols[:,term[1]]
        signs[:,i]=(~sig) if len(term)==2 else (sig^cols[:,term[2]])
    return signs


def panel_counts(library,signs):
    ids=np.asarray([j for j in library if j],int)
    counts=np.ones(BLOCKS,dtype=np.int16)
    if ids.size:
        coeffs=np.take(OFFSETS,(ids-1)%4)
        for magnitude in (.5,1.):
            keep=np.abs(coeffs)==magnitude;g=ids[keep]
            if not g.size:continue
            sig=signs[:,(g-1)//4];sig[:,coeffs[keep]<0]=~sig[:,coeffs[keep]<0]
            sig.sort(axis=1)
            counts+=1+(sig[:,1:]!=sig[:,:-1]).sum(axis=1).astype(np.int16)
    return counts


def history_arrays():
    before=np.full((2,BLOCKS),-1,np.int16);history=np.full((2,BLOCKS,4),-1,np.int16)
    for c,d in enumerate(DELAYS):
        before[c,:BLOCKS-d]=np.arange(d,BLOCKS)
        for t in range(d,BLOCKS):
            h=list(range(max(0,t-d-3),t-d+1));history[c,t,-len(h):]=h
    return before,history


def allocate(n):
    shape=(2,n,BLOCKS)
    return dict(probabilities=np.empty(shape+(ROWS,)),expected_losses=np.empty(shape+(ROWS,)),
        anchor_ids=np.full(shape,-1,np.int16),ranked_parent_ids=np.full(shape,-1,np.int16),residual_ids=np.zeros(shape,np.int16),
        active_ids=np.zeros(shape+(2,),np.int16),neighbor_counts=np.zeros(shape,np.int16),
        library_counts=np.full(shape,-1,np.int16),panel_unique_counts=np.full(shape,-1,np.int16),function_match=np.zeros(shape,bool))


def allocate_gates(n):
    shape=(2,n,BLOCKS)
    return dict(nominee_ids=np.full(shape,-1,np.int16),pending_review_blocks=np.full(shape,-1,np.int16),
        shadow_probabilities=np.full(shape+(ROWS,),np.nan))


def canon(x):
    return tuple(int(i) for i in x if i>0)


def work(head):
    # The numerical model's commission receipt is stored once; work is the accounting object as returned.
    return deepcopy(head.accounting())


def run(seed,law):
    from generator_head import GeneratorHead
    if seed in SEEDS:lock()
    arr,z,row=inputs(seed,law);q,yy,truth,theta=(arr[k] for k in ('bases','labels','true_entry_ids','true_probabilities'))
    before,history=history_arrays();arr.update(release_before_issue=before,history_block_ids=history)
    paths,search,oracle,oracle_gate=allocate(len(MODES)),allocate_gates(len(GATED)),allocate(1),allocate_gates(1)
    sig=signature_matrix(z);unique={};row['clocks']={};row['timing']={}
    for ci,delay in enumerate(DELAYS):
        records={};timing={}
        for mode in (*MODES,'named'):
            is_oracle=mode=='named';gated=is_oracle or mode in GATED
            ledger=oracle if is_oracle else paths;gates=oracle_gate if is_oracle else search
            mi=0 if is_oracle else MODES.index(mode);gi=0 if is_oracle else GATED.index(mode) if gated else None
            kwargs={'named_residual':row['named_residual'] or None} if is_oracle else {}
            start=time.perf_counter_ns();head=GeneratorHead(WIDTH,mode,delay,WARM,**kwargs)
            times=dict(construct_ns=time.perf_counter_ns()-start,warm_issue_ns=0,warm_release_ns=0,scored_issue_ns=0,scored_release_ns=0,terminal_release_ns=0,first_scored_issue_ns=0)
            assert tuple(head.entries)==CATALOG
            F={k:v[ci,mi] for k,v in ledger.items()};G={k:v[ci,gi] for k,v in gates.items()} if gated else {}
            rankings=[];reviews=[];immediate=[];eligible=None
            def release(orig,t):
                terminal=t is None
                phase='terminal' if terminal else 'warm' if t<WARM else 'scored'
                begin=time.perf_counter_ns();r=head.release(orig,yy[orig],terminal=terminal);times[phase+'_release_ns']+=time.perf_counter_ns()-begin
                assert r['block_id']==orig and r['row_count']==r['valid_count']==ROWS and bool(r['terminal'])==terminal
                if r['review'] is None:return
                e=dict(**r['review'],release_before_issue=t);reviews.append(e)
                assert gated and e['block_id']==orig and e['nominee_id']==G['nominee_ids'][orig]
                p_s,p_t=F['probabilities'][orig],G['shadow_probabilities'][orig]
                loss=lambda p:float(-np.where(yy[orig]==1,np.log(p),np.log1p(-p)).sum())
                ls,lt=loss(p_s),loss(p_t);gain=ls-lt
                assert abs(ls-e['incumbent_loss'])<5e-10 and abs(lt-e['challenger_loss'])<5e-10 and abs(gain-e['gain'])<5e-10
                assert e['qualified']==(gain>=math.log(10)) and e['installed']==(e['qualified'] and not terminal)
                assert e['effective_issue_id']==(t if e['installed'] else None)
            for t in range(BLOCKS):
                if t>=delay:release(t-delay,t)
                if t==WARM:precut=work(head)
                start=time.perf_counter_ns();panel=head.issue(t,q[t],z[t]);elapsed=time.perf_counter_ns()-start
                times[('warm' if t<WARM else 'scored')+'_issue_ns']+=elapsed
                if t==WARM:
                    times['first_scored_issue_ns']=elapsed;cut=deepcopy(head.commission_receipt);postcut=work(head)
                    eligible=tuple(head.residual_ids) if mode!='base' else (0,)
                    assert 0 in eligible and len(set(eligible))==len(eligible)
                    if eligible not in unique:unique[eligible]=panel_counts(eligible,sig)
                    F['library_counts'][WARM:]=len(eligible);F['panel_unique_counts'][WARM:]=unique[eligible][WARM:]
                assert panel.block_id==t;F['probabilities'][t]=panel.probabilities
                if panel.anchor_id is not None:F['anchor_ids'][t]=panel.anchor_id
                if panel.ranked_parent_id is not None:F['ranked_parent_ids'][t]=panel.ranked_parent_id
                F['residual_ids'][t]=panel.incumbent_id;state=canon(panel.served_state)
                F['active_ids'][t,:len(state)]=state;F['function_match'][t]=set(state)==set(canon(truth[t]))
                if panel.ranking is not None:
                    rank=dict(panel.ranking);rankings.append(rank);F['neighbor_counts'][t]=rank['neighborhood_size']
                    assert rank['history_valid_rows']==ROWS*len(rank['history_block_ids'])
                    assert tuple(rank['history_block_ids'])==tuple(int(v) for v in history[ci,t] if v>=0)
                if panel.immediate_edit is not None:immediate.append(dict(panel.immediate_edit))
                if gated:
                    if panel.pending_review_block is not None:G['pending_review_blocks'][t]=panel.pending_review_block
                    if panel.nominee_id is not None:
                        G['nominee_ids'][t]=panel.nominee_id;G['shadow_probabilities'][t]=panel.shadow_probabilities
            preterminal=work(head)
            for orig in range(BLOCKS-delay,BLOCKS):release(orig,None)
            p=F['probabilities'];assert np.array_equal(p[:WARM],q[:WARM]) and np.all((p>0)&(p<1))
            F['expected_losses'][:]=-theta*np.log(p)-(1-theta)*np.log1p(-p)
            if gated:
                opened=G['nominee_ids']>=0
                assert np.array_equal(np.flatnonzero(opened),[e['block_id'] for e in reviews]) and np.array_equal(opened,np.isfinite(G['shadow_probabilities']).all(axis=1))
                for e in reviews:
                    if e['installed']:assert F['residual_ids'][e['effective_issue_id']]==e['nominee_id']
                transitions=np.flatnonzero(F['residual_ids'][WARM+1:]!=F['residual_ids'][WARM:-1])+WARM+1
                assert transitions.tolist()==[e['effective_issue_id'] for e in reviews if e['installed']]
            rec=dict(commission=cut,eligible_residual_ids=eligible,rankings=rankings,reviews=reviews,immediate_edits=immediate,
                cut_before_issue_work=precut,cut_after_issue_work=postcut,before_terminal_work=preterminal,work=work(head),
                terminal_originals=list(range(BLOCKS-delay,BLOCKS)),forecast_sha256=hashlib.sha256(p.astype('>f8').tobytes()).hexdigest())
            if hasattr(head,'commission_elapsed_ns'):times['native_commission_ns']=head.commission_elapsed_ns
            records[mode]=rec;timing[mode]=times
        anchor=paths['anchor_ids'][ci,1,WARM]
        assert np.all(paths['anchor_ids'][ci,1:,WARM:]==anchor) and np.all(oracle['anchor_ids'][ci,0,WARM:]==anchor)
        if anchor>0:
            a,b=MODES.index('served_parent'),MODES.index('ranked_generator')
            for vv in paths.values():assert np.array_equal(vv[ci,a],vv[ci,b])
            a,b=GATED.index('served_parent'),GATED.index('ranked_generator')
            for vv in search.values():assert np.array_equal(vv[ci,a],vv[ci,b],equal_nan=True)
        rec=records.pop('named');row['clocks'][str(delay)]=dict(policies=records,oracle=rec);row['timing'][str(delay)]=timing
    arr.update(paths,**search)
    arr.update({'oracle_'+k:v[:,0] for k,v in {**oracle,**oracle_gate}.items()})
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
        oracle='named',width=WIDTH,warm_blocks=WARM,scored_blocks=BLOCKS-WARM,block_rows=ROWS,
        phase_ranges=dict(warm=[0,WARM],stable=[WARM,ONSET],changed=[ONSET,BLOCKS],all=[WARM,BLOCKS]),
        entries=CATALOG,repeat_seed=SEEDS[0],fields={},conditions={},ledgers={},event_ledgers={},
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
                            common_values.append(digest_array(arr['probabilities'][:,:,:ONSET]))
                            assert common.setdefault(seed,common_values)==common_values
                            for k,v in arr.items():
                                with f.open(f'seed_{seed}_{k}.npy','w',force_zip64=True) as member:
                                    np.lib.format.write_array(member,v,allow_pickle=False)
                            ev.write(serialized(row)+b'\n')
                            rows.append({k:row[k] for k in ('seed','law','U','V','named_residual','coordinates','input_sha256','warm_sha256','through_pre_sha256','features_base_sha256','uniforms_sha256','array_sha256')})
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
                print(f'{law} verified: {len(rows)} seeds, both clocks, operational and named paths',flush=True)
        assert lock()==digest
        (tmp/'controlled.json').write_bytes(serialized(manifest)+b'\n')
        user1,sys1=cpu_times()
        runtime=dict(command='OPENBLAS_NUM_THREADS=1 VECLIB_MAXIMUM_THREADS=1 OMP_NUM_THREADS=1 .venv/bin/python -B research/growth_coordination_20261120/round_16/prototype/study.py '+str(workers),
            timer='process perf_counter, combined self and joined children getrusage',
            wall_seconds=time.perf_counter()-start,user_cpu_seconds=user1-user0,system_cpu_seconds=sys1-sys0,workers=workers,
            streams=120,clocks=DELAYS,exit_code=0,freeze_sha256=digest,controlled_sha256=sha(tmp/'controlled.json'),
            python=platform.python_version(),numpy=np.__version__,platform=platform.platform(),machine=platform.machine(),logical_cpus=os.cpu_count(),
            thread_environment={k:os.environ.get(k) for k in ('OPENBLAS_NUM_THREADS','VECLIB_MAXIMUM_THREADS','OMP_NUM_THREADS')})
        (tmp/'runtime.json').write_text(json.dumps(runtime,indent=2)+'\n')
        for name in (*names,'controlled.json','runtime.json'):os.replace(tmp/name,out/name)
    print(f'Published 120 paired streams in {runtime["wall_seconds"]:.2f} seconds',flush=True)


if __name__=='__main__':main()
