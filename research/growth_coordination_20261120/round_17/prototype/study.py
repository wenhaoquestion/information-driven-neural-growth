"""Registered paired streams with full original coefficient, bank and sequential review paths."""
import argparse
from concurrent.futures import ProcessPoolExecutor
from copy import deepcopy
import gzip
import hashlib
import importlib.util
import json
import math
import os
from pathlib import Path
import platform
import tempfile
import time
import zipfile

import numpy as np

HERE=Path(__file__).resolve().parent;ROOT=HERE.parents[3]
PREVIOUS=HERE.parents[1]/'round_16/prototype/study.py'
spec=importlib.util.spec_from_file_location('r16_generator',PREVIOUS)
r16=importlib.util.module_from_spec(spec);spec.loader.exec_module(r16)
SEEDS=tuple(range(91700,91724));LAWS=('weak','medium','strong','pulse','stationary')
MODES=('base','warm_anchor','warm_fitted','immediate_fitted','bank','coarse_h1','coarse_h8','fitted_h1','fitted_h8','fine_h8','pair_fitted_h8','named_h1','named_h8')
GATED=MODES[5:];DELAYS=(2,1)
WIDTH,WARM,BLOCKS,ROWS,ONSET=12,24,216,64,56
PHYSICAL=(None,*r16.PHYSICAL);OFFSETS=(-1.,-.5,-.25,-.125,.125,.25,.5,1.);BANK=1+220*8
serialized,sha,digest_array,field_metadata,cpu_times=r16.serialized,r16.sha,r16.digest_array,r16.field_metadata,r16.cpu_times


def lock():
    manifest=HERE/'freeze.json';pins=json.loads(manifest.read_text())['sha256']
    for f in (HERE/'STUDY_API.md',HERE/'study.py',HERE/'amplitude_head.py',PREVIOUS):
        assert f.relative_to(ROOT).as_posix() in pins,f
    for n,h in pins.items():
        if sha(ROOT/n)!=h:raise RuntimeError(f'Changed frozen source {n}')
    return sha(manifest)


def inputs(seed,law):
    if law not in LAWS:raise ValueError(law)
    # Round 16 produces the original scalar uniforms, bit order, exogenous sign and warm pair ID.
    old,z,meta=r16.inputs(seed,'shared');coords=meta['coordinates']
    named=tuple(sorted(coords[k] for k in ('A','B','C')))
    xid=PHYSICAL.index(named);b=np.zeros(BLOCKS)
    b[ONSET:]=dict(weak=-.25,medium=-.625,strong=-1.,pulse=-.625,stationary=0.)[law]
    if law=='pulse':b[ONSET+16:]=0.
    h=.4*old['exogenous_signs']+.65*z[:,:,coords['main']];h+=z[:,:,coords['A']]*z[:,:,coords['B']]
    eta=h+b[:,None]*(z[:,:,named[0]]*z[:,:,named[1]]*z[:,:,named[2]])
    theta=np.fromiter((1/(1+math.exp(-x)) for x in eta.flat),float,count=eta.size).reshape(eta.shape)
    if law=='strong':assert np.array_equal(theta,old['true_probabilities'])
    yy=(old['label_uniforms']<theta).astype(np.uint8)
    bits=((z+1)//2).astype(np.uint8)
    raw=np.empty(yy.shape,dtype=[('base','>f8'),('bits','u1',(WIDTH,)),('label','u1')]);raw['base'],raw['bits'],raw['label']=old['bases'],bits,yy
    H=lambda data:hashlib.sha256(data.tobytes()).hexdigest()
    r=dict(seed=seed,law=law,coordinates=coords,feature_order=meta['feature_order'],U=meta['U'],named_tuple_id=xid,named_tuple=named,
        warm_sha256=H(raw[:WARM]),through_pre_sha256=H(raw[:ONSET]),input_sha256=H(raw),features_base_sha256=meta['features_base_sha256'],uniforms_sha256=meta['uniforms_sha256'])
    assert r['warm_sha256']==meta['warm_sha256'] and r['through_pre_sha256']==meta['through_pre_sha256']
    arr={k:old[k] for k in ('bases','feature_masks','exogenous_signs','label_uniforms','valid')}
    arr.update(labels=yy,true_probabilities=theta,true_anchor_ids=np.full(BLOCKS,meta['U'],np.int16),
        true_residual_tuple_ids=np.where(b!=0,xid,0).astype(np.int16),true_residual_coefficients=b)
    return r,arr,z


def allocate():
    p=(2,len(MODES),BLOCKS);g=(2,len(GATED),BLOCKS)
    arr={k:np.full(p,-1,np.int16) for k in ('anchor_ids','residual_tuple_ids')}
    arr.update(residual_coefficients=np.full(p,np.nan),neighbor_counts=np.zeros(p,np.int32),
        probabilities=np.empty(p+(ROWS,)),expected_losses=np.empty(p+(ROWS,)),bank_weights=np.empty((2,BLOCKS-WARM,BANK)))
    for key in ('nominee_tuple_ids','shadow_tuple_ids','review_origins','shadow_indices','pending_review_blocks'):arr[key]=np.full(g,-1,np.int16)
    for key in ('nominee_coefficients','shadow_coefficients'):arr[key]=np.full(g,np.nan)
    for key in ('shadow_probabilities','shadow_incumbent_probabilities'):arr[key]=np.full(g+(ROWS,),np.nan)
    return arr


def loss(p,y):
    return float(-np.where(y==1,np.log(p),np.log1p(-p)).sum())


def verify_stages(arr,ci,mi,gi,mode,delay,stages,decisions):
    probs=arr['shadow_probabilities'][ci,gi];inc=arr['shadow_incumbent_probabilities'][ci,gi]
    state=arr['residual_tuple_ids'][ci,mi];coef=arr['residual_coefficients'][ci,mi];y=arr['labels']
    origins=arr['review_origins'][ci,gi];index=arr['shadow_indices'][ci,gi]
    sd=arr['shadow_tuple_ids'][ci,gi];sw=arr['shadow_coefficients'][ci,gi];o=arr['nominee_tuple_ids'][ci,gi]
    assert np.array_equal(np.isfinite(probs).all(axis=1),origins>=0) and np.array_equal(np.isfinite(inc).all(axis=1),origins>=0)
    assert np.array_equal(np.flatnonzero(origins>=0),[s['block_id'] for s in stages])
    ends={e['origin']:e for e in decisions};assert list(ends)==np.flatnonzero(o>=0).tolist()
    groups={t:[] for t in ends}
    for s in stages:groups[s['origin']].append(s)
    threshold=math.log(10);horizon=1 if mode.endswith('h1') else 8;new=[]
    for t,ss in groups.items():
        e=ends[t];evidence=0.;used=0;discarded=[];reason=None;decisive=None
        first=(int(state[t]),float(coef[t]),int(o[t]),float(arr['nominee_coefficients'][ci,gi,t]))
        for j,s in enumerate(ss,1):
            k=s['block_id'];assert k==t+j-1 and index[k]==j and s['shadow_index']==j and origins[k]==t
            assert (s['incumbent_id'],s['incumbent_coef'],s['nominee_id'],s['nominee_coef'])==first
            assert (sd[k],sw[k])==first[2:] and (state[k],coef[k])==first[:2]
            if reason is not None:
                assert s['discarded'] and not s['used'];discarded.append(k);continue
            assert s['used'] and not s['discarded']
            a,b=loss(inc[k],y[k]),loss(probs[k],y[k]);gain=a-b;evidence+=gain;used+=1
            assert max(abs(a-s['incumbent_loss']),abs(b-s['challenger_loss']),abs(gain-s['gain']),abs(evidence-s['cumulative_gain']))<2e-9
            assert s['panels_used']==used and s['cumulative_valid']==used*ROWS
            if evidence>=threshold:reason='upper'
            elif evidence<=-threshold:reason='lower'
            elif used==horizon:reason='horizon'
            if reason is not None:decisive=k
        if reason is None:reason='terminal_censored';decisive=ss[-1]['block_id']
        assert e['reason']==reason and e['block_id']==decisive and e['panels_used']==used and e['cumulative_valid']==used*ROWS
        assert abs(e['cumulative_gain']-evidence)<2e-9 and e['qualified']==(reason=='upper')
        assert e['terminal']==(decisive+delay>=BLOCKS) and e['installed']==(e['qualified'] and not e['terminal'])
        assert e['shadow_issues']==len(ss) and list(e['discarded_issue_ids'])==discarded
        if e['installed']:
            later=e['effective_issue_id'];assert later==decisive+delay and (state[later],coef[later])==first[2:];new.append(later)
        else:assert e['effective_issue_id'] is None
    changes=(state[WARM+1:]!=state[WARM:-1])|(coef[WARM+1:]!=coef[WARM:-1])
    assert (np.flatnonzero(changes)+WARM+1).tolist()==new


def run(seed,law):
    from amplitude_head import AmplitudeHead
    if seed in SEEDS:lock()
    row,arr,z=inputs(seed,law);arr.update(allocate());q=arr['bases'];yy=arr['labels'];theta=arr['true_probabilities']
    arr['release_before_issue'],arr['history_block_ids']=r16.history_arrays()
    row['clocks']={};row['timing']={}
    for ci,d in enumerate(DELAYS):
        paths={};timings={}
        for mi,m in enumerate(MODES):
            gated=m in GATED;gi=GATED.index(m) if gated else None
            kw={'named_residual':row['named_tuple']} if m.startswith('named') else {}
            tik=time.perf_counter_ns();head=AmplitudeHead(WIDTH,m,d,WARM,**kw)
            tm=dict(construct_ns=time.perf_counter_ns()-tik,warm_issue_ns=0,warm_release_ns=0,scored_issue_ns=0,scored_release_ns=0,
                terminal_release_ns=0,first_scored_issue_ns=0)
            assert tuple(head.physical_terms)==PHYSICAL
            ranks=[];stages=[];reviews=[];edits=[]
            def release(orig,before):
                tail=before is None;phase='terminal' if tail else 'warm' if before<WARM else 'scored'
                start=time.perf_counter_ns();r=head.release(orig,yy[orig],terminal=tail);tm[phase+'_release_ns']+=time.perf_counter_ns()-start
                assert (orig,ROWS,ROWS,tail)==(r['block_id'],r['row_count'],r['valid_count'],r['terminal'])
                for key,store in [('progress',stages),('review',reviews)]:
                    if r[key] is not None:store.append({**r[key],'release_before_issue':before})
            for t in range(BLOCKS):
                if t>=d:release(t-d,t)
                if t==WARM:pre=deepcopy(head.accounting())
                tik=time.perf_counter_ns();panel=head.issue(t,q[t],z[t]);ns=time.perf_counter_ns()-tik
                tm[('warm' if t<WARM else 'scored')+'_issue_ns']+=ns
                if t==WARM:
                    tm['first_scored_issue_ns']=ns;post=deepcopy(head.accounting());cut=deepcopy(head.commission_receipt)
                p=panel.probabilities;arr['probabilities'][ci,mi,t]=p
                if panel.anchor_id is not None:arr['anchor_ids'][ci,mi,t]=panel.anchor_id
                if panel.incumbent_id is not None:
                    arr['residual_tuple_ids'][ci,mi,t]=panel.incumbent_id;arr['residual_coefficients'][ci,mi,t]=panel.incumbent_coef
                if panel.ranking is not None:
                    r=dict(panel.ranking);ranks.append(r);arr['neighbor_counts'][ci,mi,t]=r['neighborhood_size']
                    assert r['history_valid_rows']==ROWS*len(r['history_block_ids'])
                    assert tuple(r['history_block_ids'])==tuple(int(x) for x in arr['history_block_ids'][ci,t] if x>=0)
                if panel.immediate_edit is not None:edits.append(dict(panel.immediate_edit))
                if m=='bank' and t>=WARM:
                    w=panel.bank_weights;assert w.shape==(BANK,) and abs(w.sum()-1)<1e-12 and np.all(w>=0)
                    arr['bank_weights'][ci,t-WARM]=w
                if gated:
                    idx=ci,gi,t
                    if panel.pending_review_block is not None:arr['pending_review_blocks'][idx]=panel.pending_review_block
                    if panel.nominee_id is not None:
                        arr['nominee_tuple_ids'][idx]=panel.nominee_id;arr['nominee_coefficients'][idx]=panel.nominee_coef
                    if panel.shadow_id is not None:
                        assert panel.shadow_probabilities is not None and panel.review_origin is not None
                        arr['shadow_tuple_ids'][idx]=panel.shadow_id;arr['shadow_coefficients'][idx]=panel.shadow_coef
                        arr['review_origins'][idx]=panel.review_origin;arr['shadow_indices'][idx]=panel.shadow_index
                        arr['shadow_probabilities'][idx]=panel.shadow_probabilities;arr['shadow_incumbent_probabilities'][idx]=p
            finalwork=deepcopy(head.accounting())
            for t in range(BLOCKS-d,BLOCKS):release(t,None)
            pp=arr['probabilities'][ci,mi];assert np.array_equal(pp[:WARM],q[:WARM]) and np.all((pp>0)&(pp<1))
            arr['expected_losses'][ci,mi]=-theta*np.log(pp)-(1-theta)*np.log1p(-pp)
            if gated:verify_stages(arr,ci,mi,gi,m,d,stages,reviews)
            paths[m]=dict(commission=cut,rankings=ranks,immediate_edits=edits,progress=stages,reviews=reviews,
                cut_before_issue_work=pre,cut_after_issue_work=post,before_terminal_work=finalwork,work=deepcopy(head.accounting()),
                terminal_originals=list(range(BLOCKS-d,BLOCKS)),forecast_sha256=hashlib.sha256(pp.astype('>f8').tobytes()).hexdigest())
            tm['native_commission_ns']=head.commission_elapsed_ns;timings[m]=tm
        anchor=arr['anchor_ids'][ci,1,WARM]
        assert np.all(arr['anchor_ids'][ci,1:,WARM:]==anchor)
        row['clocks'][str(d)]=dict(policies=paths);row['timing'][str(d)]=timings
    return row,arr


def job(args):
    row,arr=run(*args)
    checks={k:digest_array(v) for k,v in arr.items()}
    row['array_sha256']=checks
    if args[0]==SEEDS[0]:
        again,other=run(*args)
        assert serialized({k:v for k,v in row.items() if k not in ('timing','array_sha256')})==serialized({k:v for k,v in again.items() if k!='timing'})
        assert checks=={k:digest_array(v) for k,v in other.items()}
    return row,arr


def main():
    parser=argparse.ArgumentParser();parser.add_argument('workers',type=int,nargs='?',default=6)
    args=parser.parse_args();workers=args.workers
    if not 1<=workers<=6:parser.error('Use one to six workers')
    start=time.perf_counter();user0,sys0=cpu_times();digest=lock()
    out=HERE/'results';out.mkdir(exist_ok=True)
    manifest=dict(freeze_sha256=digest,seeds=SEEDS,laws=LAWS,policies=MODES,search_policies=GATED,delays=DELAYS,
        diagnostics=['named_h1','named_h8','bayes'],width=WIDTH,warm_blocks=WARM,scored_blocks=BLOCKS-WARM,block_rows=ROWS,
        phase_ranges=dict(warm=[0,WARM],stable=[WARM,ONSET],changed=[ONSET,BLOCKS],pulse=[ONSET,ONSET+16],late=[ONSET+16,BLOCKS],all=[WARM,BLOCKS]),
        physical_terms=PHYSICAL,pair_entries=r16.CATALOG[:265],bank_coefficients=OFFSETS,repeat_seed=SEEDS[0],fields={},conditions={},ledgers={},event_ledgers={},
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
                            rows.append({k:row[k] for k in ('seed','law','U','named_tuple_id','named_tuple','coordinates','input_sha256','warm_sha256','through_pre_sha256','features_base_sha256','uniforms_sha256','array_sha256')})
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
                print(f'{law} verified: {len(rows)} seeds, both clocks, all 13 paths and bank weights',flush=True)
        assert lock()==digest
        (tmp/'controlled.json').write_bytes(serialized(manifest)+b'\n')
        user1,sys1=cpu_times()
        runtime=dict(command='OPENBLAS_NUM_THREADS=1 VECLIB_MAXIMUM_THREADS=1 OMP_NUM_THREADS=1 .venv/bin/python -B research/growth_coordination_20261120/round_17/prototype/study.py '+str(workers),
            timer='process perf_counter, combined self and joined children getrusage',
            wall_seconds=time.perf_counter()-start,user_cpu_seconds=user1-user0,system_cpu_seconds=sys1-sys0,workers=workers,
            streams=120,clocks=DELAYS,exit_code=0,freeze_sha256=digest,controlled_sha256=sha(tmp/'controlled.json'),
            python=platform.python_version(),numpy=np.__version__,platform=platform.platform(),machine=platform.machine(),logical_cpus=os.cpu_count(),
            thread_environment={k:os.environ.get(k) for k in ('OPENBLAS_NUM_THREADS','VECLIB_MAXIMUM_THREADS','OMP_NUM_THREADS')})
        (tmp/'runtime.json').write_text(json.dumps(runtime,indent=2)+'\n')
        for name in (*names,'controlled.json','runtime.json'):os.replace(tmp/name,out/name)
    print(f'Published 120 paired streams in {runtime["wall_seconds"]:.2f} seconds',flush=True)


if __name__=='__main__':main()
