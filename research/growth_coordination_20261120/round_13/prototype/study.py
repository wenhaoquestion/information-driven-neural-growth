"""Registered comparison of preserving an arrived-warm term and repairing its slot."""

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
import statistics
import sys
import tempfile
from time import perf_counter_ns

import numpy as np


HERE=Path(__file__).resolve().parent
PROJECT=HERE.parents[3]
PREVIOUS=HERE.parents[1]/'round_12/prototype/study.py'
spec=importlib.util.spec_from_file_location('round12_panel_reporting',PREVIOUS)
r12=importlib.util.module_from_spec(spec)
spec.loader.exec_module(r12)
r10=r12.r10
J,WARM,T,N,ONSET,BLOCKS=r12.J,r12.WARM,r12.T,r12.N,r12.ONSET,r12.BLOCKS
LAWS=('add_cd','replace_cd','reverse_ab','remove_ab','stationary')
SEEDS=tuple(range(91300,91324))
DELAYS=(2,1)
POLICIES=('base','warm_anchor','warm_two','immediate','bank','single','protected')
SEARCH=('single','protected')
CONTRASTS=tuple(combinations(('protected','single','immediate','bank','warm_two','warm_anchor','base'),2))
ENTRIES=r12.ENTRIES
PERIODS=r12.PERIODS
FIELDS=('bases','feature_masks','labels','valid','true_probabilities','true_entry_ids','probabilities','expected_losses',
        'anchor_ids','occupant_ids','residual_ids','active_ids','pair_coefficients','nominee_ids','pending_review_blocks','shadow_probabilities','bank_weights')


def frozen():
    path=HERE/'freeze.json'
    sources=json.loads(path.read_text())['sha256']
    for f in (HERE/'study.py',HERE/'PROTOCOL.md',HERE/'API.md',HERE/'anchor_head.py',PREVIOUS,r12.PREVIOUS,r10.INHERITED_CHECK):
        if f.relative_to(PROJECT).as_posix() not in sources: raise RuntimeError(f'missing pinned source {f}')
    for f,digest in sources.items():
        if r10.sha(PROJECT/f)!=digest: raise RuntimeError(f'changed frozen source {f}')
    return r10.sha(path)


def true_panel(seed,law):
    ids,q,z,masks,y,valid,hashes=r12.inputs(seed,law)
    old,target,alternatives=r12.true_entries(ids,law)
    truth=np.zeros((BLOCKS,2),dtype=np.int16)
    truth[:ONSET,0]=old
    if law=='add_cd': truth[ONSET:]=[old,target]
    else: truth[ONSET:,0]=target
    # Recover the exact four arithmetic values of h used by the generator.
    h=np.full_like(q,np.nan)
    for offset in (-1,1):
        for anchor in (-1,1):
            value=.4*offset+.65*anchor
            h[q==1/(1+math.exp(-value))]=value
    assert np.isfinite(h).all()
    for i in range(BLOCKS):
        for entry in truth[i]: h[i]+=r12.entry_delta(entry,z[i])
    theta=1/(1+np.exp(-h))
    return ids,q,z,masks,y,valid,hashes,old,truth,theta


def risk(p,theta):
    return -theta*np.log(p)-(1-theta)*np.log1p(-p)


def term_set(entries):
    return set(int(a) for a in entries if a>0)


def acquisition(hit,start,stop,valid):
    indices=np.flatnonzero(hit[start:stop])
    return dict(first_global=start+int(indices[0]) if len(indices) else None,delay_blocks=int(indices[0]) if len(indices) else None,
        attained=bool(len(indices)),censored=not len(indices),censor_global=stop-1 if not len(indices) else None,
        correct_at_first_issue=bool(hit[start]),carried_from_preceding=bool(start and hit[start] and hit[start-1]),
        serving_blocks=len(indices),denominator_blocks=stop-start,serving_cases=int(valid[start:stop][hit[start:stop]].sum()),
        denominator_valid=int(valid[start:stop].sum()))


def structure(mode,active,truth,anchor,valid):
    required=term_set(truth[ONSET])
    old=int(truth[0,0])
    if mode=='bank': return dict(discrete_state_applicable=False,post_truth_ids=sorted(required))
    groups=[term_set(a) for a in active]
    contains={str(e):acquisition(np.array([e in group for group in groups]),ONSET,BLOCKS,valid) for e in sorted(required)}
    full=np.array([group==required for group in groups])
    pre=np.array([group=={old} for group in groups])
    if mode in ('base','warm_anchor','warm_two'):
        possible=groups[WARM]==required
    elif mode=='single': possible=len(required)<=1
    else: possible=(len(required)<=1 if not anchor else anchor in required and len(required-{anchor})<=1)
    return dict(discrete_state_applicable=True,post_truth_ids=sorted(required),commissioned_architecture_can_match_full=possible,
        pre_full=acquisition(pre,WARM,ONSET,valid),post_full=acquisition(full,ONSET,BLOCKS,valid),
        post_components=contains,post_warm_positive_ab=acquisition(np.array([old in group for group in groups]),ONSET,BLOCKS,valid),
        post_foreign_term_blocks=sum(bool(group-required) for group in groups[ONSET:]),
        post_missing_true_term_blocks=sum(bool(required-group) for group in groups[ONSET:]),
        pre_active_histogram=dict(Counter(len(a) for a in groups[WARM:ONSET])),post_active_histogram=dict(Counter(len(a) for a in groups[ONSET:])))


def logit_change(entries,z):
    total=np.zeros(len(z))
    for entry in entries:
        if entry: total+=r12.entry_delta(entry,z)
    return total


def entry_weights(entries):
    weights=Counter()
    for entry in entries:
        if entry:
            i,j,d=ENTRIES[entry]
            weights[(i,j)]+=d
    return {k:v for k,v in weights.items() if v!=0}


def validate_reviews(records,nomination,pending,p,shadow,active,z,q,y,valid,truth):
    installs=[e for e in records if e['installed']]
    for e in records:
        t=e['block_id']
        assert nomination[t]==e['nominee_id'] and pending[t]==t
        assert term_set(e['incumbent_served_ids'])==term_set(active[t])
        keep=valid[t]
        li=float(r10.legacy.loss(p[t,keep],y[t,keep]).sum())
        lc=float(r10.legacy.loss(shadow[t,keep],y[t,keep]).sum())
        assert abs(li-e['incumbent_loss'])<2e-10 and abs(lc-e['nominee_loss'])<2e-10
        assert abs((li-lc)-e['gain'])<2e-10
        assert (bool(keep.any()) and e['gain']>=math.log(10))==e['qualified']
        assert e['installed']==(e['qualified'] and not e['terminal'])
        before=e['incumbent_served_ids']; after=e['nominee_served_ids']
        e['same_cube_function']=entry_weights(before)==entry_weights(after)
        e['same_test_panel_function']=bool(np.array_equal(logit_change(before,z[t]),logit_change(after,z[t])))
        e['numerically_equal_test_forecasts']=bool(np.allclose(p[t],shadow[t],rtol=0,atol=1e-12))
        e['numerically_tied_gain']=abs(e['gain'])<=1e-12
        if not e['installed']: assert e['effective_issue_id'] is None
    for index,e in enumerate(installs):
        t=e['effective_issue_id']
        stop=installs[index+1]['effective_issue_id'] if index+1<len(installs) else BLOCKS
        assert t==e['release_before_issue']
        before,after=term_set(e['incumbent_served_ids']),term_set(e['nominee_served_ids'])
        assert all(term_set(a)==after for a in active[t:stop])
        needed=term_set(truth[t]); previous=len(needed^before); current=len(needed^after)
        od,nd=logit_change(before,z[t]),logit_change(after,z[t]); h=np.log(q[t])-np.log1p(-q[t])
        pold=1/(1+np.exp(-(h+od))); pnew=1/(1+np.exp(-(h+nd)))
        e.update(pre_onset=t<ONSET,old_full_match=before==needed,new_full_match=after==needed,wrong_install=after!=needed,
            old_symmetric_difference=previous,new_symmetric_difference=current,improves_structure=current<previous,
            worsens_structure=current>previous,spurious_entries=sorted(after-needed),missing_true_entries=sorted(needed-after),
            same_effective_panel_function=bool(np.array_equal(od,nd)),numerically_equal_effective_forecasts=bool(np.allclose(pold,pnew,atol=1e-12,rtol=0)),
            through_global=stop-1,served_exposure_blocks=stop-t,served_valid_cases=int(valid[t:stop].sum()),remaining_valid_cases=int(valid[t:].sum()))
    return dict(opened=len(records),qualified=sum(e['qualified'] for e in records),installed=len(installs),
        fills=sum(e['action']=='fill' for e in installs),swaps=sum(e['action']=='swap' for e in installs),deletions=sum(e['action']=='delete' for e in installs),
        terminal_reviews=sum(e['terminal'] for e in records),terminal_qualified=sum(e['terminal'] and e['qualified'] for e in records),
        no_edit=not bool(installs),wrong_installs=sum(e['wrong_install'] for e in installs),improving_edits=sum(e['improves_structure'] for e in installs),
        worsening_edits=sum(e['worsens_structure'] for e in installs),same_function_reviews=sum(e['same_cube_function'] for e in records),
        same_panel_reviews=sum(e['same_test_panel_function'] for e in records),numeric_tie_reviews=sum(e['numerically_tied_gain'] for e in records),
        same_function_edits=sum(e['same_cube_function'] for e in installs),same_panel_edits=sum(e['same_effective_panel_function'] for e in installs),
        numerically_tied_edits=sum(e['numerically_equal_effective_forecasts'] for e in installs))


def comparison(a,b,ea,eb,y,valid):
    summary=r12.contrast(a,b,y,valid)
    summary['risk']={key:float(ea[span][valid[span]].sum()-eb[span][valid[span]].sum()) for key,span in PERIODS.items()}
    summary['risk_per_case']={key:summary['risk'][key]/int(valid[span].sum()) for key,span in PERIODS.items()}
    return summary


def work_snapshot(head):
    # Record the immutable full receipt once per arm. The native counters and
    # state/diagnostic byte charges remain in every accounting snapshot.
    work=head.accounting()
    work.pop('commission_receipt',None)
    return work


def run(seed,law):
    from anchor_head import AnchorHead
    if seed in SEEDS: frozen()
    ids,q,z,masks,y,valid,hashes,old,truth,theta=true_panel(seed,law)
    required=term_set(truth[ONSET]); entropy=risk(theta,theta)
    p=np.empty((len(DELAYS),len(POLICIES),BLOCKS,N)); expected=np.empty_like(p)
    a_ids=np.full(p.shape[:3],-1,np.int16); occupant=np.full_like(a_ids,-1); residual=np.full_like(a_ids,-1)
    active=np.zeros(a_ids.shape+(2,),dtype=np.int16); coeff=np.zeros(active.shape)
    nominee=np.full((2,len(SEARCH),BLOCKS),-1,np.int16); pending=np.full_like(nominee,-1)
    shadow=np.full(nominee.shape+(N,),np.nan); weights=np.full((2,BLOCKS,len(ENTRIES)),np.nan)
    edges=[tuple(sorted((ids[u],ids[v]))) for u,v in (('A','B'),('C','D'))]
    clocks,timing={},{}
    for ci,delay in enumerate(DELAYS):
        arms,search,times={},{},{}
        for pi,mode in enumerate(POLICIES):
            start=perf_counter_ns(); head=AnchorHead(J,mode,delay,WARM)
            elapsed=dict(construct_ns=perf_counter_ns()-start,warm_issue_ns=0,warm_release_ns=0,scored_issue_ns=0,
                scored_release_ns=0,first_scored_issue_ns=0,terminal_release_ns=0)
            initial=work_snapshot(head); assert tuple(head.entries)==ENTRIES
            reviews,decisions,releases=[],[],[]
            si=SEARCH.index(mode) if mode in SEARCH else None
            def release(original,before,terminal):
                phase='terminal' if terminal else 'warm' if before<WARM else 'scored'
                tick=perf_counter_ns(); receipt=head.release(original,y[original],terminal=terminal)
                elapsed[phase+'_release_ns']+=perf_counter_ns()-tick
                assert receipt['block_id']==original and receipt['row_count']==receipt['valid_count']==N and receipt['terminal']==terminal
                e=receipt['review']
                releases.append(dict(block_id=original,release_before_issue=before,terminal=terminal,valid_count=N,row_count=N,reviewed=e is not None))
                if e is not None: reviews.append({**e,'release_before_issue':before,'terminal':terminal})
            for t in range(BLOCKS):
                if t>=delay: release(t-delay,t,False)
                if t==WARM: cut_before=work_snapshot(head)
                tick=perf_counter_ns(); panel=head.issue(t,q[t],z[t]); took=perf_counter_ns()-tick
                elapsed[('warm' if t<WARM else 'scored')+'_issue_ns']+=took
                if t==WARM:
                    elapsed['first_scored_issue_ns']=took; cut_after=work_snapshot(head)
                    commission=head.commission_receipt
                assert panel.block_id==t
                p[ci,pi,t]=panel.probabilities
                if panel.anchor_id is not None: a_ids[ci,pi,t]=panel.anchor_id
                if panel.incumbent_id is not None: occupant[ci,pi,t]=panel.incumbent_id
                if panel.residual_id is not None: residual[ci,pi,t]=panel.residual_id
                if panel.served_ids is None:
                    assert mode=='bank' and t>=WARM
                    active[ci,pi,t,:]=-1;coeff[ci,pi,t,:]=np.nan
                else:
                    assert len(panel.served_ids)<=2
                    active[ci,pi,t,:len(panel.served_ids)]=panel.served_ids
                    effective=entry_weights(panel.served_ids)
                    coeff[ci,pi,t]=[effective.get(pair,0.) for pair in edges]
                if mode=='bank' and t>=WARM:
                    weights[ci,t]=head.weights
                    assert abs(weights[ci,t].sum()-1)<2e-13
                if si is not None:
                    if panel.pending_review_block is not None: pending[ci,si,t]=panel.pending_review_block
                    if panel.nominee_id is not None:
                        nominee[ci,si,t]=panel.nominee_id; shadow[ci,si,t]=panel.shadow_probabilities
                        decisions.append(dict(block_id=t,anchor_id=panel.anchor_id,incumbent_id=panel.incumbent_id,nominee_id=panel.nominee_id,
                            served_ids=panel.served_ids,incumbent_score=panel.incumbent_score,nominee_score=panel.nominee_score,pending_review_block=panel.pending_review_block))
            preterminal=work_snapshot(head)
            for t in range(BLOCKS-delay,BLOCKS): release(t,None,True)
            work=work_snapshot(head); elapsed['native_cut_commission_ns']=head.commission_elapsed_ns; times[mode]=elapsed
            assert [r['block_id'] for r in releases]==list(range(BLOCKS))
            assert np.array_equal(p[ci,pi,:WARM],q[:WARM]); assert np.all((p[ci,pi]>0)&(p[ci,pi]<1))
            anchor=None if mode=='base' else commission['anchor_id']
            if anchor is not None:
                assert commission['arrived_warm_block_ids']==list(range(WARM-delay+1))
                assert commission['pending_warm_block_ids']==list(range(WARM-delay+1,WARM))
                assert commission['arrived_warm_valid_rows']==N*(WARM-delay+1)
                assert np.all(a_ids[ci,pi,WARM:]==anchor)
            item=dict(initial_work=initial,cut_before_issue_work=cut_before,cut_after_issue_work=cut_after,before_terminal_work=preterminal,work=work,
                releases=releases,commission=commission,anchor_id=anchor,
                anchor_matches_old=anchor==old if anchor is not None else None,
                anchor_matches_old_pair=bool(anchor and ENTRIES[anchor][:2]==ENTRIES[old][:2]) if anchor is not None else None,
                anchor_empty=anchor==0 if anchor is not None else None,
                anchor_is_post_true_term=(anchor in required) if anchor else None,
                anchor_obsolete=bool(anchor and anchor not in required) if mode!='base' else None,
                discovery=structure(mode,active[ci,pi],truth,anchor,valid),
                forecast_sha256=r10.legacy.forecast_digest(p[ci,pi]),terminal=dict(block_ids=list(range(BLOCKS-delay,BLOCKS)),valid=delay*N,
                    reviews=sum(e['terminal'] for e in reviews),qualified=sum(e['terminal'] and e['qualified'] for e in reviews),
                    installs=sum(e['terminal'] and e['installed'] for e in reviews)))
            assert item['terminal']['installs']==0
            expected[ci,pi]=risk(p[ci,pi],theta)
            assert np.min(expected[ci,pi]-entropy)>-2e-15
            item['loss'],item['per_case'],item['risk'],item['risk_per_case'],item['excess_risk'],item['alarms']={},{},{},{},{},{}
            for part,span in {**PERIODS,'warm':slice(None,WARM)}.items():
                keep=valid[span]; yy=y[span][keep]; pp=p[ci,pi,span][keep]
                L=float(r10.legacy.loss(pp,yy).sum()); E=float(expected[ci,pi,span][keep].sum())
                item['loss'][part],item['per_case'][part]=L,L/len(yy)
                item['risk'][part],item['risk_per_case'][part],item['excess_risk'][part]=E,E/len(yy),E-float(entropy[span][keep].sum())
                item['alarms'][part]=r10.alarm_counts(pp,yy)
            if si is not None:
                stats=validate_reviews(reviews,nominee[ci,si],pending[ci,si],p[ci,pi],shadow[ci,si],active[ci,pi],z,q,y,valid,truth)
                assert len(decisions)==len(reviews) and np.array_equal(np.isfinite(shadow[ci,si]).all(axis=1),nominee[ci,si]>=0)
                search[mode]=dict(decisions=decisions,reviews=reviews,summary=stats)
            arms[mode]=item
        choices={arm['anchor_id'] for m,arm in arms.items() if m!='base'}
        assert len(choices)==1
        clocks[str(delay)]=dict(anchor_id=choices.pop(),policies=arms,search=search,
            contrasts={f'{a}_minus_{b}':comparison(p[ci,POLICIES.index(a)],p[ci,POLICIES.index(b)],expected[ci,POLICIES.index(a)],
                expected[ci,POLICIES.index(b)],y,valid) for a,b in CONTRASTS})
        timing[str(delay)]=times
    cross={m:comparison(p[0,i],p[1,i],expected[0,i],expected[1,i],y,valid) for i,m in enumerate(POLICIES)}
    pair='protected_minus_single'
    diff={metric:{part:clocks['2']['contrasts'][pair][metric][part]-clocks['1']['contrasts'][pair][metric][part] for part in PERIODS}
        for metric in ('loss','risk')}
    row=dict(seed=seed,law=law,coordinates=ids,old_entry=old,post_true_entries=sorted(required),**hashes,
        bayes_entropy={part:float(entropy[span][valid[span]].sum()) for part,span in {**PERIODS,'warm':slice(None,WARM)}.items()},
        clocks=clocks,delay_two_minus_one=cross,delay_by_primary_policy=diff,timing=timing)
    return row,(q,masks,y,valid,theta,truth,p,expected,a_ids,occupant,residual,active,coeff,nominee,pending,shadow,weights)


def paired_results(records):
    report=r12.aggregate_contrast(records)
    for part,span in PERIODS.items():
        n=len(range(BLOCKS)[span])*N
        report[part]['risk']=r10.paired([r['risk'][part] for r in records],n)
        report[part]['risk_per_case']=r10.interval([r['risk_per_case'][part] for r in records])
    return report


def pooled_discovery(records):
    return dict(first_global=r10.censored([r['first_global'] for r in records]),delay_blocks=r10.censored([r['delay_blocks'] for r in records]),
        correct_at_first_issue=sum(r['correct_at_first_issue'] for r in records),carried_from_preceding=sum(r['carried_from_preceding'] for r in records),
        serving_blocks=sum(r['serving_blocks'] for r in records),denominator_blocks=sum(r['denominator_blocks'] for r in records),
        serving_cases=sum(r['serving_cases'] for r in records),denominator_valid=sum(r['denominator_valid'] for r in records))


def summary(rows):
    clocks={}
    for delay in DELAYS:
        key=str(delay); groups=[r['clocks'][key] for r in rows]
        policies,search={},{}
        for m in POLICIES:
            rr=[g['policies'][m] for g in groups]; ws=[a['work'] for a in rr]
            arm={metric:{part:r10.interval([r[metric][part] for r in rr]) for part in (*PERIODS,'warm')} for metric in ('loss','per_case','risk','risk_per_case','excess_risk')}
            arm['alarms']={part:{f'{t:.2f}':r10.totals([r['alarms'][part][f'{t:.2f}'] for r in rr]) for t in r10.THRESHOLDS} for part in (*PERIODS,'warm')}
            arm['mean_work']=r10.mean_numbers(ws)
            arm['mean_work_by_phase']={phase:r10.mean_numbers([w[phase] for w in ws]) for phase in ws[0]
                if isinstance(ws[0][phase],dict) and all(isinstance(v,(float,int)) for v in ws[0][phase].values())}
            arm['mean_elapsed_ns']=r10.mean_numbers([r['timing'][key][m] for r in rows])
            if m!='base':
                arm['commission']=dict(warm_exact=sum(r['anchor_matches_old'] for r in rr),warm_wrong=sum(not r['anchor_matches_old'] for r in rr),
                    warm_wrong_nonempty=sum(not r['anchor_matches_old'] and not r['anchor_empty'] for r in rr),warm_empty=sum(r['anchor_empty'] for r in rr),
                    post_obsolete=sum(r['anchor_obsolete'] for r in rr),seeds=len(rr))
            if m!='bank':
                ds=[r['discovery'] for r in rr]
                components={}
                # Hidden coordinate IDs vary across seeds. Use the meaningful names AB/CD.
                for role,(u,v) in {'AB':('A','B'),'CD':('C','D')}.items():
                    vc=[]
                    for row,disc in zip(rows,ds,strict=True):
                        pair=tuple(sorted((row['coordinates'][u],row['coordinates'][v])))
                        entry=next((e for e in disc['post_truth_ids'] if ENTRIES[e][:2]==pair),None)
                        if entry is not None: vc.append(disc['post_components'][str(entry)])
                    if vc: components[role]=pooled_discovery(vc)
                arm['discovery']=dict(pre_full=pooled_discovery([d['pre_full'] for d in ds]),post_full=pooled_discovery([d['post_full'] for d in ds]),
                    post_components=components,feasible_full=sum(d['commissioned_architecture_can_match_full'] for d in ds),
                    post_foreign_term_blocks=sum(d['post_foreign_term_blocks'] for d in ds),post_missing_true_term_blocks=sum(d['post_missing_true_term_blocks'] for d in ds))
            policies[m]=arm
            if m in SEARCH: search[m]=r10.totals([g['search'][m]['summary'] for g in groups])
        contrasts={f'{a}_minus_{b}':paired_results([g['contrasts'][f'{a}_minus_{b}'] for g in groups]) for a,b in CONTRASTS}
        diagnostics={}
        for label,predicate in (('accurate_warm',lambda x:x['anchor_matches_old']),('inaccurate_warm',lambda x:not x['anchor_matches_old']),
                                ('obsolete_nonempty',lambda x:x['anchor_obsolete']),('retained_true',lambda x:x['anchor_is_post_true_term'])):
            subgroup=[g['contrasts']['protected_minus_single'] for g in groups if predicate(g['policies']['protected'])]
            diagnostics[label]=dict(seeds=len(subgroup),mean_loss=statistics.mean(r['loss']['all'] for r in subgroup) if subgroup else None,
                                    mean_risk=statistics.mean(r['risk']['all'] for r in subgroup) if subgroup else None)
        clocks[key]=dict(policies=policies,search=search,contrasts=contrasts,commission_subgroups=diagnostics)
    return dict(clocks=clocks,delay_two_minus_one={m:paired_results([r['delay_two_minus_one'][m] for r in rows]) for m in POLICIES},
        delay_by_primary_policy={metric:{part:r10.paired([r['delay_by_primary_policy'][metric][part] for r in rows],len(range(BLOCKS)[span])*N)
            for part,span in PERIODS.items()} for metric in ('loss','risk')})


def job(args):
    row,trace=run(*args)
    if args[0]==SEEDS[0]:
        other,arrays=run(*args)
        assert {k:v for k,v in row.items() if k!='timing'}=={k:v for k,v in other.items() if k!='timing'}
        assert all(np.array_equal(a,b,equal_nan=True) for a,b in zip(trace,arrays,strict=True))
    return row,trace


def main():
    lock=frozen(); workers=int(sys.argv[1]) if len(sys.argv)==2 else 6
    if not 1<=workers<=6: raise ValueError('one to six workers required')
    out=HERE/'results'; out.mkdir(exist_ok=True)
    result=dict(freeze_sha256=lock,python=platform.python_version(),numpy=np.__version__,workers=workers,seeds=SEEDS,laws=LAWS,policies=POLICIES,
        search_policies=SEARCH,delays=DELAYS,fields=FIELDS,entries=ENTRIES,width=J,warm_blocks=WARM,scored_blocks=T,block_rows=N,
        first_change_global=ONSET,thresholds=r10.THRESHOLDS,repeat_seed=SEEDS[0],primary='add_cd/delay 2/protected_minus_single',
        timing_convention='Native commission time is included in first scored issue, itself included in scored issue time. Release timing is grouped by execution phase of the upcoming issue, or terminal. Native counters follow their reported source-block/cut categories.',
        ledger_layout='Global 0..215 incl 24 warm. Inputs and conditional truth [block,case]; true_entry_ids [block,2] zero-padded; probabilities/expected_losses [delay,policy,block,case]; anchor_ids,occupant_ids,residual_ids [delay,policy,block]; active_ids and pair_coefficients [delay,policy,block,2], latter AB then CD; active IDs use zero padding and scored bank has -1,-1. A,B or incumbent absent is -1. nominee_ids/pending_review_blocks [delay,search,block]; shadow_probabilities [delay,search,block,case]; bank_weights [delay,block,full_entry] incl zero for ineligible IDs and NaN warm. Feature masks are little-endian.',
        conditions={},ledgers={},audit_storage={})
    shared={}
    with tempfile.TemporaryDirectory(dir=out) as location,ProcessPoolExecutor(max_workers=workers) as pool:
        tmp=Path(location)
        for law in LAWS:
            arrays,rows={},[]
            for row,trace in pool.map(job,[(s,law) for s in SEEDS]):
                seed=row['seed']; pre=hashlib.sha256(trace[6][:,:,:ONSET].astype('>f8').tobytes()).hexdigest()
                pairing=row['coordinates'],row['warm_sha256'],row['through_pre_sha256'],row['features_base_sha256'],pre
                assert shared.setdefault(seed,pairing)==pairing
                rows.append(row)
                for field,array in zip(FIELDS,trace,strict=True): arrays[f'seed_{seed}_{field}']=array
            assert [r['seed'] for r in rows]==list(SEEDS)
            result['conditions'][law]=dict(seeds=rows,summary=summary(rows))
            name=f'{law}.npz'; np.savez_compressed(tmp/name,**arrays); result['ledgers'][name]=r10.sha(tmp/name)
            result['audit_storage'][law]=dict(compressed_archive_bytes=(tmp/name).stat().st_size,
                uncompressed_array_bytes={field:sum(arrays[f'seed_{s}_{field}'].nbytes for s in SEEDS) for field in FIELDS})
            with np.load(tmp/name,allow_pickle=False) as ledger:
                assert set(arrays)==set(ledger.files) and all(np.array_equal(a,ledger[k],equal_nan=True) for k,a in arrays.items())
            print(f'{law}: all 24 seed ledgers passed at both delays',flush=True)
        assert frozen()==lock
        (tmp/'controlled.json').write_text(json.dumps(result,default=r10.ordinary,allow_nan=False,separators=(',',':'))+'\n')
        for name in (*result['ledgers'],'controlled.json'): os.replace(tmp/name,out/name)


if __name__=='__main__':
    main()
