"""Paired, frozen controlled comparison of permanent and replaceable one-slot correction."""

from collections import Counter
from concurrent.futures import ProcessPoolExecutor
import hashlib
import importlib.util
from itertools import combinations
import json
import math
import os
from pathlib import Path
import platform
import random
import statistics
import sys
import tempfile
from time import perf_counter_ns

import numpy as np


HERE=Path(__file__).resolve().parent
PROJECT=HERE.parents[3]
PREVIOUS=HERE.parents[1]/'round_10/prototype/study.py'
spec=importlib.util.spec_from_file_location('round10_reporting',PREVIOUS)
r10=importlib.util.module_from_spec(spec)
spec.loader.exec_module(r10)
J,WARM,T,N,ONSET=12,24,192,64,56
BLOCKS=WARM+T
LAWS=('replace_cd','reverse_ab','remove_ab','add_cd','stationary')
SEEDS=tuple(range(91200,91224))
DELAYS=(2,1)
POLICIES=('base','warm_fixed','immediate','bank','permanent','replaceable')
SEARCH=('permanent','replaceable')
CONTRASTS=tuple(combinations(('replaceable','permanent','bank','immediate','warm_fixed','base'),2))
OFFSETS=(-1.,-.5,.5,1.)
ENTRIES=(None,)+tuple((i,j,d) for i,j in combinations(range(J),2) for d in OFFSETS)
PERIODS={'all':slice(WARM,None),'pre':slice(WARM,ONSET),'post':slice(ONSET,None)}
FIELDS=('bases','feature_masks','labels','valid','probabilities','incumbent_ids','nominee_ids','pending_review_blocks','shadow_probabilities','bank_weights')


def frozen():
    lock=HERE/'freeze.json'
    sources=json.loads(lock.read_text())['sha256']
    for file in (HERE/'study.py',HERE/'API.md',HERE/'INTERFACE.md',HERE/'panel_head.py',HERE/'PROTOCOL.md',PREVIOUS,r10.INHERITED_CHECK):
        if file.relative_to(PROJECT).as_posix() not in sources:
            raise RuntimeError(f'missing frozen source {file}')
    for file,hashval in sources.items():
        if r10.sha(PROJECT/file)!=hashval:
            raise RuntimeError(f'changed source {file}')
    return r10.sha(lock)


def inputs(seed,law):
    if law not in LAWS:
        raise ValueError(law)
    coords=list(range(J))
    random.Random(seed+1_000_000).shuffle(coords)
    ids=dict(zip(('anchor','A','B','C','D'),coords[:5],strict=True))
    anchor,a,b,c,d=coords[:5]
    rng=random.Random(seed)
    x=np.empty((BLOCKS,N,J),np.int8)
    q=np.empty((BLOCKS,N))
    y=np.empty(q.shape,np.uint8)
    for t in range(BLOCKS):
        for k in range(N):
            z=tuple(2*rng.getrandbits(1)-1 for _ in range(J))
            h=.4*(2*rng.getrandbits(1)-1)+.65*z[anchor]
            u=rng.random()
            ab,cd=z[a]*z[b],z[c]*z[d]
            correction=ab
            if t>=ONSET:
                if law=='replace_cd': correction=-cd
                elif law=='reverse_ab': correction=-ab
                elif law=='remove_ab': correction=0
                elif law=='add_cd': correction=ab-cd
            q[t,k]=1/(1+math.exp(-h))
            y[t,k]=u<1/(1+math.exp(-(h+correction)))
            x[t,k]=z
    bits=((x+1)//2).astype(np.uint8)
    raw=np.empty(q.shape,dtype=[('base','>f8'),('bits','u1',(J,)),('label','u1')])
    raw['base'],raw['bits'],raw['label']=q,bits,y
    hasharray=lambda arr:hashlib.sha256(arr.tobytes()).hexdigest()
    hashes=dict(input_sha256=hasharray(raw),warm_sha256=hasharray(raw[:WARM]),through_pre_sha256=hasharray(raw[:ONSET]),
        features_base_sha256=hashlib.sha256(bits.tobytes()+q.astype('>f8').tobytes()).hexdigest())
    masks=np.packbits(bits,axis=2,bitorder='little').view('<u2').reshape(BLOCKS,N)
    return ids,q,x,masks,y,np.ones(q.shape,dtype=bool),hashes


def true_entries(ids,law):
    ab=tuple(sorted((ids['A'],ids['B'])))
    cd=tuple(sorted((ids['C'],ids['D'])))
    old=ENTRIES.index(ab+(1.,))
    added=ENTRIES.index(cd+(-1.,))
    switched=ENTRIES.index(ab+(-1.,))
    target={'replace_cd':added,'reverse_ab':switched,'remove_ab':0,'add_cd':added,'stationary':old}[law]
    return old,target,({old,added} if law=='add_cd' else {target})


def entry_delta(entry,z):
    if not entry:
        return np.zeros(len(z))
    i,j,d=ENTRIES[entry]
    return d*z[:,i]*z[:,j]


def attainment(occupied,accepted,start,end,valid):
    hit=np.isin(occupied[start:end],list(accepted))
    matches=np.flatnonzero(hit)
    return dict(first_global=start+int(matches[0]) if len(matches) else None,
        delay_blocks=int(matches[0]) if len(matches) else None,attained=bool(len(matches)),censored=not len(matches),
        censor_global=end-1 if not len(matches) else None,correct_at_first_issue=bool(hit[0]),
        carried_from_preceding=bool(hit[0] and start and occupied[start-1] in accepted),
        serving_blocks=int(hit.sum()),denominator_blocks=len(hit),serving_cases=int(valid[start:end][hit].sum()),
        denominator_valid=int(valid[start:end].sum()))


def states(mode,occupied,old,target,correct,law,valid):
    if mode=='bank':
        return dict(single_entry_applicable=False,full_truth_one_slot_representable=law!='add_cd')
    return dict(single_entry_applicable=True,full_truth_one_slot_representable=law!='add_cd',
        pre_old=attainment(occupied,{old},WARM,ONSET,valid),post_target=attainment(occupied,{target},ONSET,BLOCKS,valid),
        post_either=attainment(occupied,correct,ONSET,BLOCKS,valid),
        post_full=attainment(occupied,correct,ONSET,BLOCKS,valid) if law!='add_cd' else None,
        pre_occupation=dict(Counter(map(int,occupied[WARM:ONSET]))),post_occupation=dict(Counter(map(int,occupied[ONSET:]))))


def check_reviews(trace,occupied,nominee,probe,issued,shadow,z,y,valid,old,correct):
    installed=[e for e in trace if e['installed']]
    for e in trace:
        t=e['block_id']
        keep=valid[t]
        assert nominee[t]==e['nominee_id'] and occupied[t]==e['incumbent_id'] and probe[t]==t
        assert int(keep.sum())==e['valid_count']
        incumbent=float(r10.legacy.loss(issued[t,keep],y[t,keep]).sum())
        challenger=float(r10.legacy.loss(shadow[t,keep],y[t,keep]).sum())
        assert abs(incumbent-e['incumbent_loss'])<2e-10 and abs(challenger-e['nominee_loss'])<2e-10
        assert abs(incumbent-challenger-e['gain'])<2e-10 and (e['gain']>=math.log(10) and bool(keep.any()))==e['qualified']
        assert e['installed']==(e['qualified'] and not e['terminal'])
        if not e['installed']:
            assert e['effective_issue_id'] is None
    for idx,e in enumerate(installed):
        t=e['effective_issue_id']
        prior,new=e['incumbent_id'],e['nominee_id']
        targets=correct if t>=ONSET else {old}
        stop=installed[idx+1]['effective_issue_id'] if idx+1<len(installed) else BLOCKS
        earlier=prior in targets
        actual=new in targets
        same_term=bool(prior and new and ENTRIES[prior][:2]==ENTRIES[new][:2])
        assert t==e['release_before_issue'] and np.all(occupied[t:stop]==new)
        e.update(pre_onset=t<ONSET,old_matches_truth=earlier,new_matches_truth=actual,
            wrong_install=not actual,wrong_to_wrong=not earlier and not actual,correct_to_wrong=earlier and not actual,
            correct_to_correct=earlier and actual,same_coordinate_pair=same_term,
            prediction_redundant_on_effective_issue=bool(np.array_equal(entry_delta(prior,z[t])[valid[t]],entry_delta(new,z[t])[valid[t]])),
            refill=e['action']=='fill' and idx>0,through_global=stop-1,served_exposure_blocks=stop-t,
            served_valid_cases=int(valid[t:stop].sum()),remaining_valid_cases=int(valid[t:].sum()))
    return dict(opened=len(trace),qualified=sum(e['qualified'] for e in trace),installed=len(installed),
        terminal_reviews=sum(e['terminal'] for e in trace),terminal_qualified=sum(e['terminal'] and e['qualified'] for e in trace),
        terminal_valid_cases=sum(e['valid_count'] for e in trace if e['terminal']),
        fills=sum(e['action']=='fill' for e in installed),swaps=sum(e['action']=='swap' for e in installed),
        deletions=sum(e['action']=='delete' for e in installed),refills=sum(e['refill'] for e in installed),
        first_post_deletion_global=next((e['effective_issue_id'] for e in installed if e['action']=='delete' and e['effective_issue_id']>=ONSET),None),
        no_install=not bool(installed),no_subsequent_repair=len(installed)<2,
        false_installations=sum(e['wrong_install'] for e in installed),false_swaps=sum(e['wrong_install'] and e['action']=='swap' for e in installed),
        redundant_installations=sum(e['prediction_redundant_on_effective_issue'] for e in installed),
        wrong_to_wrong=sum(e['wrong_to_wrong'] for e in installed),correct_to_wrong=sum(e['correct_to_wrong'] for e in installed),
        correct_to_correct=sum(e['correct_to_correct'] for e in installed),same_coordinate_pair=sum(e['same_coordinate_pair'] for e in installed))


def contrast(p1,p2,y,valid):
    result={'loss':{},'per_case':{},'changes':{}}
    for part,span in PERIODS.items():
        v=valid[span]
        yy=y[span][v]
        a,b=p1[span][v],p2[span][v]
        value=float(r10.legacy.loss(a,yy).sum()-r10.legacy.loss(b,yy).sum())
        result['loss'][part],result['per_case'][part]=value,value/len(yy)
        result['changes'][part]=r10.changes(a,b,yy)
    return result


def run(seed,law):
    from panel_head import PanelHead
    if seed in SEEDS: frozen()
    ids,q,z,masks,y,valid,hashes=inputs(seed,law)
    old,target,correct=true_entries(ids,law)
    probabilities=np.empty((2,len(POLICIES),BLOCKS,N))
    occupants=np.full(probabilities.shape[:3],-1,dtype=np.int16)
    nominees=np.full((2,len(SEARCH),BLOCKS),-1,dtype=np.int16)
    pending=np.full_like(nominees,-1)
    shadow=np.full(nominees.shape+(N,),np.nan)
    weights=np.empty((2,BLOCKS,len(ENTRIES)))
    clocks,timings={},{}
    for ci,delay in enumerate(DELAYS):
        arms,search,elapsed={},{},{}
        for pi,mode in enumerate(POLICIES):
            start=perf_counter_ns()
            head=PanelHead(J,mode,delay,WARM)
            time=dict(commission_ns=perf_counter_ns()-start,warm_issue_ns=0,warm_release_ns=0,scored_issue_ns=0,scored_release_ns=0,terminal_release_ns=0)
            assert tuple(head.entries)==ENTRIES
            initial=head.accounting()
            issued=probabilities[ci,pi]
            occupied=occupants[ci,pi]
            reviews,decisions,releases=[],[],[]
            eligibility={"ready":[],"pending":[],"permanently_stopped":[]}
            si=SEARCH.index(mode) if mode in SEARCH else None

            def release(original,before,terminal):
                phase='terminal' if terminal else 'warm' if before<WARM else 'scored'
                started=perf_counter_ns()
                receipt=head.release(original,y[original],terminal=terminal)
                time[phase+'_release_ns']+=perf_counter_ns()-started
                assert receipt['block_id']==original and receipt['valid_count']==receipt['row_count']==N
                assert receipt['terminal']==terminal
                event=receipt.get('review')
                releases.append(dict(block_id=original,release_before_issue=before,terminal=terminal,row_count=N,valid_count=N,reviewed=event is not None))
                if event is not None:
                    reviews.append({**event,'terminal':terminal,'release_before_issue':before})

            for t in range(BLOCKS):
                if t>=delay: release(t-delay,t,False)
                if t==WARM:
                    cut_pre=head.accounting()
                if si is not None and t>=WARM:
                    status=('pending' if head.pending_review_block is not None else 'permanently_stopped'
                            if mode=='permanent' and any(e['installed'] for e in reviews) else 'ready')
                    eligibility[status].append(t)
                if mode=='bank': weights[ci,t]=head.weights
                start=perf_counter_ns()
                panel=head.issue(t,q[t],z[t])
                time[('warm' if t<WARM else 'scored')+'_issue_ns']+=perf_counter_ns()-start
                assert panel.block_id==t
                issued[t]=panel.probabilities
                if panel.incumbent_id is not None: occupied[t]=panel.incumbent_id
                if t==WARM: cut_post=head.accounting()
                if si is not None:
                    if panel.pending_review_block is not None: pending[ci,si,t]=panel.pending_review_block
                    if panel.nominee_id is not None:
                        nominees[ci,si,t]=panel.nominee_id
                        shadow[ci,si,t]=panel.shadow_probabilities
                        decisions.append(dict(block_id=t,incumbent_id=panel.incumbent_id,nominee_id=panel.nominee_id,
                            incumbent_score=panel.incumbent_score,nominee_score=panel.nominee_score,
                            pending_review_block=panel.pending_review_block))
            before_terminal=head.accounting()
            for original in range(BLOCKS-delay,BLOCKS): release(original,None,True)
            works=head.accounting()
            assert np.all((issued>0)&(issued<1))
            assert cut_pre['pending_blocks']==list(range(WARM-delay+1,WARM))
            assert before_terminal['pending_blocks']==list(range(BLOCKS-delay,BLOCKS))
            assert works['pending_blocks']==[] and works['pending_review_block'] is None
            assert len(releases)==BLOCKS and [r['block_id'] for r in releases]==list(range(BLOCKS))
            item=dict(initial_work=initial,cut_before_issue_work=cut_pre,cut_after_issue_work=cut_post,
                before_terminal_work=before_terminal,work=works,releases=releases,
                lifetime={k:works['warm'][k]+works['scored'][k] for k in works['warm']},
                cut=dict(first_scored_global=WARM,last_released_global=WARM-delay,warm_blocks_released=WARM-delay+1,
                    warm_valid_released=(WARM-delay+1)*N,scored_valid_released=0,pending_warm_blocks=list(range(WARM-delay+1,WARM)),
                    first_scored_incumbent=int(occupied[WARM]) if mode!='bank' else None,
                    first_scored_nominee=int(nominees[ci,si,WARM]) if si is not None and nominees[ci,si,WARM]>=0 else None,
                    dictionary_entries=len(ENTRIES),score_table_entries=cut_pre['score_table_entries'],
                    weight_table_entries=cut_pre['weight_table_entries'],eligible_nonincumbents=len(ENTRIES)-1 if si is not None else None,
                    could_open_fresh_review=(WARM in eligibility['ready']) if si is not None else None),
                terminal=dict(pending_issue_ids=list(range(BLOCKS-delay,BLOCKS)),released_blocks=delay,valid=delay*N,
                    reviews=sum(e['terminal'] for e in reviews),qualified=sum(e['terminal'] and e['qualified'] for e in reviews),
                    installed=sum(e['terminal'] and e['installed'] for e in reviews)),
                discovery=states(mode,occupied,old,target,correct,law,valid),
                forecast_sha256=r10.legacy.forecast_digest(issued))
            item['loss'],item['per_case'],item['alarms']={},{},{}
            for part,span in {**PERIODS,'warm':slice(None,WARM)}.items():
                v=valid[span]
                yp=y[span][v]
                pp=issued[span][v]
                L=float(r10.legacy.loss(pp,yp).sum())
                item['loss'][part],item['per_case'][part]=L,L/len(yp)
                item['alarms'][part]=r10.alarm_counts(pp,yp)
            if si is not None:
                statistics_=check_reviews(reviews,occupied,nominees[ci,si],pending[ci,si],issued,shadow[ci,si],z,y,valid,old,correct)
                assert len(decisions)==len(reviews) and np.array_equal(np.isfinite(shadow[ci,si]).all(axis=1),nominees[ci,si]>=0)
                assert all(review['block_id']==decision['block_id'] for review,decision in zip(reviews,decisions,strict=True))
                assert all(d['block_id'] in eligibility['ready'] for d in decisions)
                assert sum(map(len,eligibility.values()))==T
                assert works['scored']['reviews']==len(reviews) and works['scored']['installations']==statistics_['installed']
                search[mode]=dict(decisions=decisions,reviews=reviews,summary=statistics_,eligibility=eligibility,
                    candidates_per_ready_issue=len(ENTRIES)-1)
            elapsed[mode]=time
            arms[mode]=item
        first=next((e for e in search['permanent']['reviews'] if e['installed']),None)
        comparison_first=next((e for e in search['replaceable']['reviews'] if e['installed']),None)
        assert (first is None)==(comparison_first is None)
        through=BLOCKS-1 if first is None else first['effective_issue_id']
        if first: assert (first['effective_issue_id'],first['nominee_id'])==(comparison_first['effective_issue_id'],comparison_first['nominee_id'])
        assert np.array_equal(probabilities[ci,4,:through+1],probabilities[ci,5,:through+1])
        assert np.allclose(weights[ci].sum(axis=1),1.,rtol=0,atol=2e-13)
        clocks[str(delay)]=dict(policies=arms,search=search,shared_prefix_through_global=through,
            contrasts={f'{a}_minus_{b}':contrast(probabilities[ci,POLICIES.index(a)],probabilities[ci,POLICIES.index(b)],y,valid) for a,b in CONTRASTS})
        timings[str(delay)]=elapsed
    cross={m:contrast(probabilities[0,idx],probabilities[1,idx],y,valid) for idx,m in enumerate(POLICIES)}
    primary='replaceable_minus_permanent'
    interaction={part:clocks['2']['contrasts'][primary]['loss'][part]-clocks['1']['contrasts'][primary]['loss'][part] for part in PERIODS}
    row=dict(seed=seed,law=law,coordinates=ids,old_entry=old,target_entry=target,post_true_entries=sorted(correct),
        full_truth_one_slot_representable=law!='add_cd',**hashes,clocks=clocks,delay_two_minus_one=cross,
        delay_by_primary_policy=interaction,timing=timings)
    return row,(q,masks,y,valid,probabilities,occupants,nominees,pending,shadow,weights)


def aggregate_contrast(records):
    answer={}
    for part,span in PERIODS.items():
        n=len(range(BLOCKS)[span])*N
        ch=[r['changes'][part] for r in records]
        answer[part]=dict(loss=r10.paired([r['loss'][part] for r in records],n),
            per_case=r10.interval([r['per_case'][part] for r in records]),
            probability=dict(visits=n*len(records),changed=sum(c['changed'] for c in ch),mean_signed=statistics.mean(c['mean_signed'] for c in ch),
                mean_absolute=statistics.mean(c['mean_absolute'] for c in ch),maximum_absolute=max(c['maximum_absolute'] for c in ch)),
            alarm_crossings={f'{t:.2f}':r10.totals([c['actions'][f'{t:.2f}'] for c in ch]) for t in r10.THRESHOLDS})
    return answer


def summary(rows):
    clocks={}
    for delay in DELAYS:
        key=str(delay)
        groups=[r['clocks'][key] for r in rows]
        policies,search={},{}
        for m in POLICIES:
            rr=[g['policies'][m] for g in groups]
            ws=[r['work'] for r in rr]
            item=dict(loss={k:r10.interval([r['loss'][k] for r in rr]) for k in (*PERIODS,'warm')},
                per_case={k:r10.interval([r['per_case'][k] for r in rr]) for k in (*PERIODS,'warm')},
                alarms={part:{f'{t:.2f}':r10.totals([r['alarms'][part][f'{t:.2f}'] for r in rr]) for t in r10.THRESHOLDS} for part in (*PERIODS,'warm')},
                mean_work=r10.mean_numbers(ws),mean_warm_work=r10.mean_numbers([w['warm'] for w in ws]),
                mean_scored_work=r10.mean_numbers([w['scored'] for w in ws]),mean_lifetime_work=r10.mean_numbers([r['lifetime'] for r in rr]),
                mean_elapsed_ns=r10.mean_numbers([r['timing'][key][m] for r in rows]))
            if m!='bank':
                item['discovery']={}
                for target_kind in ('pre_old','post_target','post_either','post_full'):
                    if rr[0]['discovery'][target_kind] is None:
                        item['discovery'][target_kind]=None
                        continue
                    ds=[r['discovery'][target_kind] for r in rr]
                    item['discovery'][target_kind]=dict(delay_blocks=r10.censored([a['delay_blocks'] for a in ds]),
                        first_global=r10.censored([a['first_global'] for a in ds]),correct_at_first_issue=sum(a['correct_at_first_issue'] for a in ds),
                        carried_from_preceding=sum(a['carried_from_preceding'] for a in ds),
                        serving_cases=sum(a['serving_cases'] for a in ds),denominator_valid=sum(a['denominator_valid'] for a in ds),
                        serving_blocks=sum(a['serving_blocks'] for a in ds),denominator_blocks=sum(a['denominator_blocks'] for a in ds))
            policies[m]=item
            if m in SEARCH:
                ss=[g['search'][m]['summary'] for g in groups]
                search[m]={k:sum(s[k] for s in ss) for k in ss[0] if k!='first_post_deletion_global'}
                search[m]['first_post_deletion_global']=r10.censored([s['first_post_deletion_global'] for s in ss])
        clocks[key]=dict(policies=policies,search=search,contrasts={f'{a}_minus_{b}':aggregate_contrast([g['contrasts'][f'{a}_minus_{b}'] for g in groups]) for a,b in CONTRASTS})
    return dict(clocks=clocks,delay_two_minus_one={m:aggregate_contrast([r['delay_two_minus_one'][m] for r in rows]) for m in POLICIES},
        delay_by_primary_policy={part:r10.paired([r['delay_by_primary_policy'][part] for r in rows],len(range(BLOCKS)[span])*N) for part,span in PERIODS.items()})


def job(args):
    row,trace=run(*args)
    if args[0]==SEEDS[0]:
        other,arrays=run(*args)
        assert {k:v for k,v in row.items() if k!='timing'}=={k:v for k,v in other.items() if k!='timing'}
        assert all(np.array_equal(a,b,equal_nan=True) for a,b in zip(trace,arrays,strict=True))
    return row,trace


def main():
    lock=frozen()
    workers=int(sys.argv[1]) if len(sys.argv)==2 else 6
    if not 1<=workers<=6: raise ValueError('one to six workers required')
    out=HERE/'results'
    out.mkdir(exist_ok=True)
    result=dict(freeze_sha256=lock,python=platform.python_version(),numpy=np.__version__,workers=workers,seeds=SEEDS,laws=LAWS,
        policies=POLICIES,search_policies=SEARCH,delays=DELAYS,fields=FIELDS,entries=ENTRIES,width=J,warm_blocks=WARM,
        scored_blocks=T,block_rows=N,first_change_global=ONSET,release_order='release t-delay before issuing t, terminal settles pending original blocks',
        thresholds=r10.THRESHOLDS,repeat_seed=SEEDS[0],primary='replace_cd/delay 2/replaceable_minus_permanent',
        ledger_layout='All arrays include 24 warm and 192 scored global blocks. Inputs [block,case]; probabilities [delay,policy,block,case], incumbent_ids [delay,policy,block]; nominee_ids and pending_review_blocks [delay,search_policy,block]; shadow_probabilities [delay,search_policy,block,case]; bank_weights [delay,block,entry]. Signed features encoded in little-endian bit masks, one positive sign per set bit. All ID sentinels −1. Valid empty entry has ID 0.',
        conditions={},ledgers={})
    shared={}
    with tempfile.TemporaryDirectory(dir=out) as location,ProcessPoolExecutor(max_workers=workers) as pool:
        tmp=Path(location)
        for law in LAWS:
            arrays,rows={},[]
            for row,trace in pool.map(job,[(s,law) for s in SEEDS]):
                seed=row['seed']
                pre=hashlib.sha256(trace[4][:,:,:ONSET].astype('>f8').tobytes()).hexdigest()
                common=row['coordinates'],row['warm_sha256'],row['through_pre_sha256'],row['features_base_sha256'],pre
                assert shared.setdefault(seed,common)==common
                rows.append(row)
                for field,array in zip(FIELDS,trace,strict=True): arrays[f'seed_{seed}_{field}']=array
            assert [r['seed'] for r in rows]==list(SEEDS)
            result['conditions'][law]=dict(seeds=rows,summary=summary(rows))
            name=f'{law}.npz'
            np.savez_compressed(tmp/name,**arrays)
            result['ledgers'][name]=r10.sha(tmp/name)
            with np.load(tmp/name,allow_pickle=False) as ledger:
                assert set(arrays)==set(ledger.files)
                assert all(np.array_equal(a,ledger[k],equal_nan=True) for k,a in arrays.items())
            print(f'{law}: 24 seed ledgers on both clocks verified',flush=True)
        assert frozen()==lock
        (tmp/'controlled.json').write_text(json.dumps(result,default=r10.ordinary,allow_nan=False,separators=(',',':'))+'\n')
        for name in (*result['ledgers'],'controlled.json'): os.replace(tmp/name,out/name)


if __name__=='__main__':
    main()
