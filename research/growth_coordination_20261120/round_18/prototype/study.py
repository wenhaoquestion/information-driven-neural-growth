"""Issue, settle and preserve the original paired capital-constrained forecasts."""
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
PREVIOUS=HERE.parents[1]/'round_17/prototype/study.py'
spec=importlib.util.spec_from_file_location('r17_reporting',PREVIOUS)
r17=importlib.util.module_from_spec(spec);spec.loader.exec_module(r17)
r16=r17.r16
SEEDS=tuple(range(91800,91824));LAWS=('replace','persist','reverse','pulse','weak')
MODES=('base','warm_anchor','bank','empty_h8','reference','proposal','half','protected_small','protected','protected_large','no_reinvest','bayes')
NATIVE=MODES[:6];GATED=('empty_h8','proposal');WRAPPERS=MODES[6:];PROTECTED=WRAPPERS[1:5]
ALLOWANCES=dict(protected_small=.64,protected=3.2,protected_large=12.8,no_reinvest=3.2)
WIDTH,WARM,BLOCKS,ROWS,ONSET=12,24,216,64,56
PHYSICAL=r17.PHYSICAL;BANK=r17.BANK;DELAYS=(2,1)
serialized,sha,digest_array,field_metadata,cpu_times=r16.serialized,r16.sha,r16.digest_array,r16.field_metadata,r16.cpu_times


def lock():
    manifest=HERE/'freeze.json';pins=json.loads(manifest.read_text())['sha256']
    for f in (HERE/'STUDY_API.md',HERE/'study.py',HERE/'protection_head.py',PREVIOUS,r17.PREVIOUS):
        assert f.relative_to(ROOT).as_posix() in pins,f
    for n,h in pins.items():
        if sha(ROOT/n)!=h:raise RuntimeError(f'Changed frozen source {n}')
    return sha(manifest)


def inputs(seed,law):
    if law not in LAWS:raise ValueError(law)
    raw,z,meta=r16.inputs(seed,'shared');order=meta['feature_order'];coords=dict(zip(('main','A','B','C','D','E','F'),order[:7],strict=True))
    main,a,b,c,d,e,f=order[:7];old=tuple(sorted((a,b,c)));other=tuple(sorted((d,e,f)))
    first,second=PHYSICAL.index(old),PHYSICAL.index(other)
    ids=np.full(BLOCKS,first,np.int16);coeff=np.full(BLOCKS,-.625)
    if law=='replace':ids[ONSET:]=second
    elif law=='pulse':ids[ONSET:ONSET+16]=second
    elif law=='reverse':coeff[ONSET:]=.625
    elif law=='weak':ids[:ONSET]=0;coeff[:ONSET]=0.;coeff[ONSET:]=-.25
    base=.4*raw['exogenous_signs']+.65*z[:,:,main]+z[:,:,a]*z[:,:,b]
    x=z[:,:,a]*z[:,:,b]*z[:,:,c];other_x=z[:,:,d]*z[:,:,e]*z[:,:,f]
    eta=base+coeff[:,None]*np.where(ids[:,None]==second,other_x,x)
    theta=np.fromiter((1/(1+math.exp(-v)) for v in eta.flat),float,count=eta.size).reshape(eta.shape)
    labels=(raw['label_uniforms']<theta).astype(np.uint8);bits=((z+1)//2).astype(np.uint8)
    packed=np.empty(labels.shape,dtype=[('base','>f8'),('bits','u1',(WIDTH,)),('label','u1')]);packed['base'],packed['bits'],packed['label']=raw['bases'],bits,labels
    H=lambda data:hashlib.sha256(data.tobytes()).hexdigest()
    r=dict(seed=seed,law=law,coordinates=coords,feature_order=order,U=meta['U'],ABC=first,DEF=second,abc_tuple_id=first,def_tuple_id=second,
        warm_sha256=H(packed[:WARM]),through_pre_sha256=H(packed[:ONSET]),input_sha256=H(packed),features_base_sha256=meta['features_base_sha256'],uniforms_sha256=meta['uniforms_sha256'])
    arr={k:raw[k] for k in ('bases','feature_masks','exogenous_signs','label_uniforms','valid')}
    arr.update(labels=labels,true_probabilities=theta,true_anchor_ids=np.full(BLOCKS,meta['U'],np.int16),true_residual_tuple_ids=ids,true_residual_coefficients=coeff)
    return r,arr,z


def allocate():
    n=(2,len(NATIVE),BLOCKS);p=(2,len(MODES),BLOCKS,ROWS);g=(2,len(GATED),BLOCKS);s=(2,len(PROTECTED),BLOCKS)
    arr={k:np.full(n,-1,np.int16) for k in ('anchor_ids','residual_tuple_ids')}
    arr.update(residual_coefficients=np.full(n,np.nan),neighbor_counts=np.zeros(n,np.int32),probabilities=np.empty(p),expected_losses=np.empty(p),
        bank_weights=np.empty((2,BLOCKS-WARM,BANK)),exposures=np.empty((2,len(WRAPPERS),BLOCKS)),row_d=np.empty((2,BLOCKS,ROWS)),
        protected_row_charges=np.empty(s+(ROWS,)),issue_reservations=np.empty(s))
    for k in ('nominee_tuple_ids','shadow_tuple_ids','review_origins','shadow_indices','pending_review_blocks'):arr[k]=np.full(g,-1,np.int16)
    for k in ('nominee_coefficients','shadow_coefficients'):arr[k]=np.full(g,np.nan)
    for k in ('shadow_probabilities','shadow_incumbent_probabilities'):arr[k]=np.full(g+(ROWS,),np.nan)
    return arr


def times():
    return dict(construct_ns=0,warm_issue_ns=0,warm_release_ns=0,scored_issue_ns=0,scored_release_ns=0,terminal_release_ns=0,first_scored_issue_ns=0,native_commission_ns=0)


def run_native(head,mode,ci,delay,arr,z,tm):
    t0=time.perf_counter_ns;mi=NATIVE.index(mode);gi=GATED.index(mode) if mode in GATED else None
    q,y=arr['bases'],arr['labels'];ranks=[];stages=[];reviews=[];edits=[]
    issue_bytes=np.empty(BLOCKS,np.int64);release_bytes=np.empty_like(issue_bytes)
    def release(orig,before):
        terminal=before is None;phase='terminal' if terminal else 'warm' if before<WARM else 'scored'
        start=t0();v=head.release(orig,y[orig],terminal=terminal);tm[phase+'_release_ns']+=t0()-start
        assert (orig,ROWS,ROWS,terminal)==(v['block_id'],v['row_count'],v['valid_count'],v['terminal'])
        for name,group in (('progress',stages),('review',reviews)):
            if v[name] is not None:group.append({**v[name],'release_before_issue':before})
        release_bytes[orig]=head._state_bytes()
    for t in range(BLOCKS):
        if t>=delay:release(t-delay,t)
        if t==WARM:pre=deepcopy(head.accounting())
        start=t0();p=head.issue(t,q[t],z[t]);dur=t0()-start;tm[('warm' if t<WARM else 'scored')+'_issue_ns']+=dur
        if t==WARM:
            tm['first_scored_issue_ns']=dur;post=deepcopy(head.accounting());cut=deepcopy(head.commission_receipt)
        assert p.block_id==t;arr['probabilities'][ci,mi,t]=p.probabilities
        if p.anchor_id is not None:arr['anchor_ids'][ci,mi,t]=p.anchor_id
        if p.incumbent_id is not None:
            arr['residual_tuple_ids'][ci,mi,t]=p.incumbent_id;arr['residual_coefficients'][ci,mi,t]=p.incumbent_coef
        if p.ranking is not None:
            r=dict(p.ranking);ranks.append(r);arr['neighbor_counts'][ci,mi,t]=r['neighborhood_size']
            assert tuple(r['history_block_ids'])==tuple(int(v) for v in arr['history_block_ids'][ci,t] if v>=0)
        if p.immediate_edit is not None:edits.append(dict(p.immediate_edit))
        if mode=='bank' and t>=WARM:
            w=p.bank_weights;assert w.shape==(BANK,) and abs(w.sum()-1)<1e-12;arr['bank_weights'][ci,t-WARM]=w
        if gi is not None:
            idx=ci,gi,t
            if p.pending_review_block is not None:arr['pending_review_blocks'][idx]=p.pending_review_block
            if p.nominee_id is not None:
                arr['nominee_tuple_ids'][idx]=p.nominee_id;arr['nominee_coefficients'][idx]=p.nominee_coef
            if p.shadow_id is not None:
                arr['shadow_tuple_ids'][idx]=p.shadow_id;arr['shadow_coefficients'][idx]=p.shadow_coef
                arr['review_origins'][idx]=p.review_origin;arr['shadow_indices'][idx]=p.shadow_index
                arr['shadow_probabilities'][idx]=p.shadow_probabilities;arr['shadow_incumbent_probabilities'][idx]=p.probabilities
        issue_bytes[t]=head._state_bytes()
    preterminal=deepcopy(head.accounting())
    for orig in range(BLOCKS-delay,BLOCKS):release(orig,None)
    if gi is not None:r17.verify_stages(arr,ci,mi,gi,mode,delay,stages,reviews)
    tm['native_commission_ns']=head.commission_elapsed_ns
    probs=arr['probabilities'][ci,mi]
    return dict(commission=cut,rankings=ranks,immediate_edits=edits,progress=stages,reviews=reviews,cut_before_issue_work=pre,cut_after_issue_work=post,
        before_terminal_work=preterminal,work=deepcopy(head.accounting()),terminal_originals=list(range(BLOCKS-delay,BLOCKS)),forecast_sha256=hashlib.sha256(probs.astype('>f8').tobytes()).hexdigest()),issue_bytes,release_bytes


def close(a,b,tol=5e-9):
    assert abs(a-b)<=tol,(a,b)


def run_wrapper(head,mode,ci,delay,arr,tm,pair_bytes):
    t0=time.perf_counter_ns;mi=MODES.index(mode);wi=WRAPPERS.index(mode);pi=PROTECTED.index(mode) if mode in PROTECTED else None
    y=arr['labels'];r,p=arr['probabilities'][ci,4:6]
    issues=[];releases=[];outstanding={};capital=ALLOWANCES.get(mode);min_free=capital;gain_total=0.
    peaks=[];lanes=np.zeros(delay)
    def release(orig,before):
        nonlocal capital,min_free,gain_total
        tail=before is None;phase='terminal' if tail else 'warm' if before<WARM else 'scored'
        start=t0();v=head.release(orig,y[orig],terminal=tail);tm[phase+'_release_ns']+=t0()-start
        releases.append({**v,'release_before_issue':before});assert v['block_id']==orig and v['valid_count']==ROWS and v['terminal']==tail
        if pi is not None:
            outstanding_before=sum(outstanding.values());charge=outstanding.pop(orig)
            close(v['capital_before'],capital);close(v['outstanding_before'],outstanding_before);close(v['reservation'],charge)
            mix=arr['probabilities'][ci,mi,orig];valid=arr['valid'][orig];ym=y[orig].astype(bool)
            gains=np.log(np.where(ym,mix/r[orig],(1-mix)/(1-r[orig])))
            realized=float(gains[valid].sum());missing=float(arr['protected_row_charges'][ci,pi,orig][~valid].sum());pess=realized-missing
            delta=min(0.,pess) if mode=='no_reinvest' else pess
            gain_total+=realized;capital+=delta
            close(v['realized_gain'],realized);close(v['missing_charge'],missing);close(v['pessimistic_gain'],pess);close(v['capital_after'],capital)
            close(v['capital_delta'],delta);close(v['outstanding_after'],sum(outstanding.values()));close(v['free_after'],capital-sum(outstanding.values()))
            min_free=min(min_free,capital-sum(outstanding.values()));assert capital>=sum(outstanding.values())-5e-10
        if mode=='bayes':
            k=orig%delay;close(v['log_odds_before'],lanes[k])
            gain=float(np.log(np.where(y[orig],p[orig]/r[orig],(1-p[orig])/(1-r[orig]))).sum())
            lanes[k]+=gain/ROWS;close(v['log_odds_after'],lanes[k])
        peaks.append(int(pair_bytes[1][orig])+head.accounting()['state_array_bytes'])
    for t in range(BLOCKS):
        if t>=delay:release(t-delay,t)
        if t==WARM:pre=deepcopy(head.accounting())
        start=t0();panel=head.issue(t,r[t],p[t]);elapsed=t0()-start;tm[('warm' if t<WARM else 'scored')+'_issue_ns']+=elapsed
        if t==WARM:tm['first_scored_issue_ns']=elapsed;post=deepcopy(head.accounting())
        prob=panel.probabilities;x=panel.exposure;v=panel.receipt
        assert panel.block_id==t and 0<=x<=1 and np.max(abs(prob-((1-x)*r[t]+x*p[t])))<3e-15
        arr['exposures'][ci,wi,t]=x;arr['probabilities'][ci,mi,t]=prob;issues.append(dict(v))
        if pi is not None:
            free=capital-sum(outstanding.values());dd=arr['row_d'][ci,t];close(v['free_before'],free)
            close(v['capital_before'],capital);close(v['outstanding_before'],sum(outstanding.values()))
            assert np.max(abs(panel.d-dd),initial=0)<1e-13
            row_charges=panel.row_reserves;cost=float(row_charges.sum());capacity=max(0.,free/2)
            assert np.max(abs(row_charges+np.log1p(-x*dd)),initial=0)<2e-14
            assert cost<=capacity+1e-10
            full=float((-np.log1p(-dd)).sum())
            if full<=capacity-1e-10:assert x==1.
            elif x<1.:assert abs(cost-capacity)<5e-9
            close(v['reservation'],cost);close(v['worst_full_charge'],full);close(v['capacity'],capacity)
            arr['protected_row_charges'][ci,pi,t]=row_charges;arr['issue_reservations'][ci,pi,t]=v['reservation']
            outstanding[t]=cost;close(v['outstanding_after'],sum(outstanding.values()));close(v['free_after'],capital-sum(outstanding.values()))
            min_free=min(min_free,capital-sum(outstanding.values()));assert min_free>=-5e-10
            assert ALLOWANCES[mode]+gain_total-sum(outstanding.values())>=-5e-10
        elif mode=='bayes':
            k=t%delay;close(x,1/(1+math.exp(-lanes[k])));close(v['log_odds_before'],lanes[k])
        elif mode=='half':assert x==.5
        peaks.append(int(pair_bytes[0][t])+head.accounting()['state_array_bytes'])
    preterminal=deepcopy(head.accounting())
    for orig in range(BLOCKS-delay,BLOCKS):release(orig,None)
    assert not outstanding
    return dict(issues=issues,releases=releases,work=deepcopy(head.accounting()),cut_before_issue_work=pre,cut_after_issue_work=post,before_terminal_work=preterminal,
        terminal_originals=list(range(BLOCKS-delay,BLOCKS)),shared_ingredients=['reference','proposal'],standalone_peak_numeric_bytes_at_call_boundaries=max(peaks),
        forecast_sha256=hashlib.sha256(arr['probabilities'][ci,mi].astype('>f8').tobytes()).hexdigest())


def run(seed,law):
    import sys
    if str(PREVIOUS.parent) not in sys.path:sys.path.append(str(PREVIOUS.parent))
    from protection_head import WarmStartHead,WrapperHead
    from amplitude_head import AmplitudeHead
    if seed in SEEDS:lock()
    row,arr,z=inputs(seed,law);arr.update(allocate());q=arr['bases'];theta=arr['true_probabilities']
    arr['release_before_issue'],arr['history_block_ids']=r16.history_arrays()
    row.update(clocks={},timing={},warm_selection={})
    native_modes=dict(base='base',warm_anchor='warm_anchor',bank='bank',empty_h8='fitted_h8',reference='warm_fitted')
    for ci,d in enumerate(DELAYS):
        paths={};timing={};pair_bytes=[np.zeros(BLOCKS,np.int64),np.zeros(BLOCKS,np.int64)]
        for m in NATIVE:
            tm=times();tick=time.perf_counter_ns()
            head=WarmStartHead(WIDTH,d,WARM) if m=='proposal' else AmplitudeHead(WIDTH,native_modes[m],d,WARM)
            tm['construct_ns']=time.perf_counter_ns()-tick
            paths[m],ib,rb=run_native(head,m,ci,d,arr,z,tm);timing[m]=tm
            if m in ('reference','proposal'):pair_bytes[0]+=ib;pair_bytes[1]+=rb
        ref,prop=arr['probabilities'][ci,4:6]
        arr['row_d'][ci]=np.where(prop>=ref,(prop-ref)/(1-ref),(ref-prop)/ref)
        assert np.all(arr['anchor_ids'][ci,1:,WARM:]==arr['anchor_ids'][ci,1,WARM])
        assert (arr['residual_tuple_ids'][ci,4,WARM],arr['residual_coefficients'][ci,4,WARM])==(arr['residual_tuple_ids'][ci,5,WARM],arr['residual_coefficients'][ci,5,WARM])
        assert np.array_equal(ref[:WARM+1],prop[:WARM+1])
        row['warm_selection'][str(d)]=dict(anchor_id=int(arr['anchor_ids'][ci,4,WARM]),residual_tuple_id=int(arr['residual_tuple_ids'][ci,4,WARM]),residual_coefficient=float(arr['residual_coefficients'][ci,4,WARM]))
        for m in WRAPPERS:
            tm=times();tick=time.perf_counter_ns();head=WrapperHead(m,d,WARM,ROWS);tm['construct_ns']=time.perf_counter_ns()-tick
            paths[m]=run_wrapper(head,m,ci,d,arr,tm,pair_bytes);timing[m]=tm
        for mi,m in enumerate(MODES):
            p=arr['probabilities'][ci,mi];assert np.array_equal(p[:WARM],q[:WARM]) and np.all((p>0)&(p<1))
            arr['expected_losses'][ci,mi]=-theta*np.log(p)-(1-theta)*np.log1p(-p)
        row['clocks'][str(d)]=dict(policies=paths,shared_component_forecast_sha256={m:paths[m]['forecast_sha256'] for m in ('reference','proposal')})
        row['timing'][str(d)]=timing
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
        diagnostics=['truth'],native_policies=NATIVE,wrapper_policies=WRAPPERS,protected_policies=PROTECTED,allowances=ALLOWANCES,width=WIDTH,warm_blocks=WARM,scored_blocks=BLOCKS-WARM,block_rows=ROWS,
        phase_ranges=dict(warm=[0,WARM],stable=[WARM,ONSET],changed=[ONSET,BLOCKS],pulse=[ONSET,ONSET+16],late=[ONSET+16,BLOCKS],all=[WARM,BLOCKS]),
        physical_terms=PHYSICAL,pair_entries=r16.CATALOG[:265],bank_coefficients=r17.OFFSETS,repeat_seed=SEEDS[0],fields={},conditions={},ledgers={},event_ledgers={},
        array_digest='SHA-256 of contiguous uncompressed native little-endian bytes; dtype and shape recorded in fields.')
    common={};prefix={};names=[]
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
                            common_values=[row[k] for k in ('feature_order','features_base_sha256','uniforms_sha256')]
                            assert common.setdefault(seed,common_values)==common_values
                            prefix_values=[row['through_pre_sha256'],row['warm_sha256'],digest_array(arr['probabilities'][:,:,:ONSET])]
                            assert prefix.setdefault((seed,law=='weak'),prefix_values)==prefix_values
                            for k,v in arr.items():
                                with f.open(f'seed_{seed}_{k}.npy','w',force_zip64=True) as member:
                                    np.lib.format.write_array(member,v,allow_pickle=False)
                            ev.write(serialized(row)+b'\n')
                            rows.append({k:row[k] for k in ('seed','law','U','ABC','DEF','abc_tuple_id','def_tuple_id','warm_selection','coordinates','input_sha256','warm_sha256','through_pre_sha256','features_base_sha256','uniforms_sha256','array_sha256')})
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
                print(f'{law} verified: {len(rows)} seeds, both clocks, all 12 paths, bank weights and original reservations',flush=True)
        assert lock()==digest
        (tmp/'controlled.json').write_bytes(serialized(manifest)+b'\n')
        user1,sys1=cpu_times()
        runtime=dict(command='OPENBLAS_NUM_THREADS=1 VECLIB_MAXIMUM_THREADS=1 OMP_NUM_THREADS=1 .venv/bin/python -B research/growth_coordination_20261120/round_18/prototype/study.py '+str(workers),
            timer='process perf_counter, combined self and joined children getrusage',
            wall_seconds=time.perf_counter()-start,user_cpu_seconds=user1-user0,system_cpu_seconds=sys1-sys0,workers=workers,
            streams=120,clocks=DELAYS,exit_code=0,freeze_sha256=digest,controlled_sha256=sha(tmp/'controlled.json'),
            python=platform.python_version(),numpy=np.__version__,platform=platform.platform(),machine=platform.machine(),logical_cpus=os.cpu_count(),
            thread_environment={k:os.environ.get(k) for k in ('OPENBLAS_NUM_THREADS','VECLIB_MAXIMUM_THREADS','OMP_NUM_THREADS')})
        (tmp/'runtime.json').write_text(json.dumps(runtime,indent=2)+'\n')
        for name in (*names,'controlled.json','runtime.json'):os.replace(tmp/name,out/name)
    print(f'Published 120 paired streams in {runtime["wall_seconds"]:.2f} seconds',flush=True)


if __name__=='__main__':main()
