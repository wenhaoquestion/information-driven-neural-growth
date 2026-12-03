"""Three-way evidence for installing, deleting or retaining a correction."""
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
ROOT=HERE.parents[3]

PREVIOUS=HERE.parents[1]/'round_14/prototype/study.py'
spec=importlib.util.spec_from_file_location('round14_reporting',PREVIOUS)
r14=importlib.util.module_from_spec(spec);spec.loader.exec_module(r14)
r13,r12,r10=r14.r13,r14.r12,r14.r10
J,WARM,B,N,MIDDLE,FINAL=r14.J,r14.WARM,r14.B,r14.N,r14.MIDDLE,r14.FINAL
SEEDS=tuple(range(91500,91524));LAWS=r14.LAWS
PHASES,WINDOWS,DELAYS,ENTRIES=r14.PHASES,r14.WINDOWS,r14.DELAYS,r14.ENTRIES
POLICIES=('base','warm_anchor','warm_two','immediate','mixture','mutable_one','protected_two','joint','strict_joint','separate_no_fallback','separate')
SEARCH=('mutable_one','protected_two','joint','strict_joint','separate_no_fallback','separate')
COMPONENTS=r14.COMPONENTS
RANKED=(*SEARCH,'immediate')
CONTRASTS=tuple(combinations(('separate','joint','strict_joint','separate_no_fallback','protected_two','mutable_one','mixture','immediate','warm_two','warm_anchor','base'),2))
FIELDS=(*r14.FIELDS,'cut_ids','cut_probabilities')
inputs,term_ids,canon,pack=r14.inputs,r14.term_ids,r14.canon,r14.pack
snapshot,rec_digest,compare=r14.snapshot,r14.rec_digest,r14.compare
enrich_edits,function_discovery=r14.enrich_edits,r14.function_discovery
aggregate_hits,aggregate_comparison=r14.aggregate_hits,r14.aggregate_comparison
SMALL,BIG=math.log(10),math.log(20)


def frozen():
    path=HERE/'freeze.json';files=json.loads(path.read_text())['sha256']
    for src in (HERE/'study.py',HERE/'API.md',HERE/'PROTOCOL.md',HERE/'gate_head.py',PREVIOUS,r14.PREVIOUS,r13.PREVIOUS,r12.PREVIOUS,r10.INHERITED_CHECK):
        if src.relative_to(ROOT).as_posix() not in files:raise RuntimeError(f'missing frozen source {src}')
    for f,h in files.items():
        if r10.sha(ROOT/f)!=h:raise RuntimeError(f'changed frozen source {f}')
    return r10.sha(path)


def validate_review(mode,e,p_s,p_t,p_k,theta,y,valid,q,z):
    S,K,T=(canon(e[k]) for k in ('incumbent_state','cut_state','challenger_state'))
    assert K==tuple(sorted(set(S)&set(T)))
    action=r14.edit_kind(S,T)['edit_kind']
    assert action==e['proposed_action']
    if action=='insert':assert np.array_equal(p_k,p_s)
    elif action=='delete':assert np.array_equal(p_k,p_t)
    # Use the original q, features and ordered signed term IDs, independently of the head's evidence.
    for state,p in ((S,p_s),(K,p_k),(T,p_t)):
        eta=np.log(q)-np.log1p(-q)+r13.logit_change(state,z)
        assert np.max(np.abs(p-1/(1+np.exp(-eta))),initial=0)<4e-14
    a,b,c=(float(r10.legacy.loss(p[valid],y[valid]).sum()) for p in (p_s,p_k,p_t))
    for value,native in zip((a,b,c,a-c,a-b,b-c),(e['incumbent_loss'],e['cut_loss'],e['challenger_loss'],e['gain_st'],e['gain_sk'],e['gain_kt']),strict=True):
        assert abs(value-native)<2e-10
    assert abs(e['gain_st']-e['gain_sk']-e['gain_kt'])<2e-10
    st,sk,kt=e['gain_st'],e['gain_sk'],e['gain_kt']
    branch='S';cause='retain'
    if not np.any(valid):cause='no_valid'
    elif action!='replace':
        if st>=SMALL:branch,cause='T','direct'
    elif mode in ('separate','separate_no_fallback'):
        if st>=BIG and kt>=SMALL:branch,cause='T','incremental'
        elif mode=='separate' and sk>=BIG:branch,cause='K','fallback'
    elif st>=(BIG if mode=='strict_joint' else SMALL):branch,cause='T','joint'
    choice={'S':S,'K':K,'T':T}[branch]
    assert e['decision_branch']==branch and e['cause']==cause and canon(e['decision_state'])==choice
    assert e['qualified']==(branch!='S') and e['installed']==(branch!='S' and not e['terminal'])
    assert canon(e['result_state'])==(choice if e['installed'] else S)
    if e['installed']:assert canon(e['installed_state'])==choice and e['effective_issue_id']==e['release_before_issue']
    else:assert e['installed_state'] is None and e['effective_issue_id'] is None
    EA,EB,EC=(float(r13.risk(p[valid],theta[valid]).sum()) for p in (p_s,p_k,p_t))
    e.update(expected_gain_st=EA-EC,expected_gain_sk=EA-EB,expected_gain_kt=EB-EC,
        removal_pass20=bool(np.any(valid) and sk>=BIG),incremental_pass10=bool(np.any(valid) and kt>=SMALL),
        joint_pass20=bool(np.any(valid) and st>=BIG),joint_pass10=bool(np.any(valid) and st>=SMALL),
        gain_identity_error=abs(st-sk-kt),cut_use='alias' if action!='replace' else 'decision' if mode.startswith('separate') else 'audit')


def replacement_summary(events):
    proposals=[e for e in events if e['proposed_action']=='replace']
    def summed(group):
        return dict(reviews=len(group),valid=sum(e['valid_count'] for e in group),
            gain_st=sum(e['gain_st'] for e in group),gain_sk=sum(e['gain_sk'] for e in group),gain_kt=sum(e['gain_kt'] for e in group),
            expected_gain_st=sum(e['expected_gain_st'] for e in group),expected_gain_sk=sum(e['expected_gain_sk'] for e in group),
            expected_gain_kt=sum(e['expected_gain_kt'] for e in group),max_identity_error=max((e['gain_identity_error'] for e in group),default=0.))
    return dict(**summed(proposals),by_decision={b:summed([e for e in proposals if e['decision_branch']==b]) for b in ('S','K','T')},
        by_cause={b:summed([e for e in proposals if e['cause']==b]) for b in ('joint','incremental','fallback','retain','no_valid')},
        given_removal_pass20=summed([e for e in proposals if e['removal_pass20']]),
        given_removal_below20=summed([e for e in proposals if not e['removal_pass20']]),
        joint20_incremental_below10=sum(e['joint_pass20'] and not e['incremental_pass10'] for e in proposals),
        removal20_incremental_below10=sum(e['removal_pass20'] and not e['incremental_pass10'] for e in proposals),
        eligible_fallback=sum(e['decision_branch']=='K' for e in proposals),installed_fallback=sum(e['decision_branch']=='K' and e['installed'] for e in proposals),
        terminal_fallback=sum(e['decision_branch']=='K' and e['terminal'] for e in proposals),direct_deletions=sum(e['action']=='delete' and e['proposed_action']=='delete' for e in events))


def mechanism(mode,states,exact,truth,valid):
    out={}
    for phase,(lo,hi) in PHASES.items():
        mark=valid[lo:hi];denominator=int(mark.sum());count=int(mark[exact[lo:hi]].sum())
        value=dict(exact_cases=count,valid=denominator,fraction=count/denominator,never_exact=count==0)
        if mode!='mixture':
            foreign_cases=foreign_terms=wrong_weight=wrong_weight_terms=any_false=any_false_terms=hit_physical=0
            for t in range(lo,hi):
                tr=set(term_ids(truth[t]));physical={ENTRIES[e][:2] for e in tr};n=int(valid[t].sum())
                false=set(states[t])-tr
                foreign=sum(ENTRIES[e][:2] not in physical for e in false);wrong=len(false)-foreign
                foreign_cases+=n*bool(foreign);foreign_terms+=n*foreign;wrong_weight+=n*bool(wrong);wrong_weight_terms+=n*wrong
                any_false+=n*bool(false);any_false_terms+=n*len(false)
                hit_physical+=n*bool(physical&{ENTRIES[e][:2] for e in states[t]})
            value.update(unrelated_pair_cases=foreign_cases,unrelated_pair_term_cases=foreign_terms,wrong_coefficient_cases=wrong_weight,
                wrong_coefficient_term_cases=wrong_weight_terms,any_false_signed_entry_cases=any_false,
                any_false_signed_entry_term_cases=any_false_terms,physical_true_pair_present_cases=hit_physical)
        out[phase]=value
    return dict(phases=out,final_exact_fraction=out['final']['fraction'],discrete=mode!='mixture')


def aggregate_mechanism(records):
    ans=dict(final_exact_fraction=r10.interval([r['final_exact_fraction'] for r in records]),phase_totals={},
        never_final=sum(r['phases']['final']['never_exact'] for r in records),seeds=len(records))
    for phase in PHASES:
        rows=[r['phases'][phase] for r in records]
        ans['phase_totals'][phase]={k:sum(r[k] for r in rows) for k in rows[0] if k!='fraction'}
        ans['phase_totals'][phase]['mean_fraction']=statistics.mean(v['fraction'] for v in rows)
    if records[0]['discrete']:
        failed=[r['phases']['final'] for r in records if r['phases']['final']['never_exact']]
        ans['never_recovered_final_unrelated_pair_cases']=sum(v['unrelated_pair_cases'] for v in failed)
        ans['never_recovered_final_valid_cases']=sum(v['valid'] for v in failed)
    return ans


def fraction_paired(values):
    return dict(**r10.interval(values),seed_ordered=values,more_equal_less_exact=[sum(x>1e-12 for x in values),
        sum(abs(x)<=1e-12 for x in values),sum(x< -1e-12 for x in values)])

def run(seed,law):
    from gate_head import GateHead
    if seed in SEEDS:frozen()
    ids,U,V,q,z,masks,y,valid,theta,truth,hashes=inputs(seed,law);truths=[term_ids(row) for row in truth];truth_weights=[r13.entry_weights(s) for s in truths]
    truth_edges=[ENTRIES[e][:2] for e in (U,V)];entropy=r13.risk(theta,theta)
    p=np.empty((2,len(POLICIES),B,N));er=np.empty_like(p);anchors=np.full(p.shape[:3],-1,np.int16)
    active=np.zeros(anchors.shape+(2,),np.int16);coef=np.zeros(active.shape);scan=np.zeros(anchors.shape,np.int32);exact=np.zeros(anchors.shape,np.bool_)
    pending=np.full((2,len(SEARCH),B),-1,np.int16);nominee=np.full(pending.shape+(2,),-1,np.int16);shadow=np.full(pending.shape+(N,),np.nan)
    cut_ids=np.full_like(nominee,-1);cut_prob=np.full_like(shadow,np.nan)
    mixp=np.empty((2,2,B,N));mixstates=np.zeros((2,2,B,2),np.int16)
    clocks,timings={},{}
    for ci,delay in enumerate(DELAYS):
        arms,search,times,mixture_records={},{},{},{}
        for pi,mode in enumerate(POLICIES):
            tick=perf_counter_ns();head=GateHead(J,mode,delay,WARM)
            time=dict(construct_ns=perf_counter_ns()-tick,warm_issue_ns=0,warm_release_ns=0,scored_issue_ns=0,scored_release_ns=0,
                      first_scored_issue_ns=0,terminal_release_ns=0)
            initial=snapshot(head);assert tuple(head.entries)==ENTRIES
            reviews,rankings,decisions,edits,states,releases=[],[],[],[],[],[]
            components={m:dict(rankings=[],reviews=[]) for m in COMPONENTS}
            si=SEARCH.index(mode) if mode in SEARCH else None
            def release(orig,before,terminal):
                phase='terminal' if terminal else 'warm' if before<WARM else 'scored'
                a=perf_counter_ns();r=head.release(orig,y[orig],terminal=terminal);time[phase+'_release_ns']+=perf_counter_ns()-a
                assert r['block_id']==orig and r['row_count']==r['valid_count']==N and bool(r['terminal'])==terminal
                releases.append((orig,before,int(terminal),r['valid_count']))
                if mode=='mixture':
                    for branch,br in r['components'].items():
                        if br['review'] is not None:components[branch]['reviews'].append(dict(**br['review'],release_before_issue=before))
                if r['review'] is not None:
                    e={**r['review'],'release_before_issue':before};reviews.append(e)
                    if e['installed']:
                        assert not terminal and e['effective_issue_id']==before
                        edits.append(dict(before=canon(e['incumbent_state']),after=canon(e['installed_state']),reason=e['cause'],proposed=canon(e['challenger_state']),cut_state=canon(e['cut_state']),
                            origin=orig,effective_issue_id=before,gain=e['gain_sk'] if e['decision_branch']=='K' else e['gain_st'],
                            gain_st=e['gain_st'],gain_sk=e['gain_sk'],gain_kt=e['gain_kt'],decision_branch=e['decision_branch'],action=e['action']))
            for t in range(B):
                if t>=delay:release(t-delay,t,False)
                if t==WARM:cut_before=snapshot(head)
                tick=perf_counter_ns();panel=head.issue(t,q[t],z[t]);cost=perf_counter_ns()-tick
                time[('warm' if t<WARM else 'scored')+'_issue_ns']+=cost
                if t==WARM:
                    time['first_scored_issue_ns']=cost;cut_after=snapshot(head);cut=head.commission_receipt
                assert panel.block_id==t;p[ci,pi,t]=panel.probabilities
                if panel.anchor_id is not None:anchors[ci,pi,t]=panel.anchor_id
                if mode=='mixture':
                    if t>=WARM:active[ci,pi,t]=(-1,-1);coef[ci,pi,t]=np.nan
                    for j,m in enumerate(COMPONENTS):
                        part=panel.components[m];mixp[ci,j,t]=part.probabilities;mixstates[ci,j,t]=pack(canon(part.served_state))
                        if part.ranking is not None:components[m]['rankings'].append(part.ranking.copy());scan[ci,pi,t]+=part.ranking['neighborhood_size']
                    assert np.array_equal(p[ci,pi,t],.5*(mixp[ci,0,t]+mixp[ci,1,t]))
                else:
                    state=canon(panel.served_state);assert state==tuple(sorted(state)) and len(set(ENTRIES[a][:2] for a in state))==len(state)
                    states.append(state);active[ci,pi,t]=pack(state);ew=r13.entry_weights(state)
                    coef[ci,pi,t]=[ew.get(pair,0.) for pair in truth_edges];exact[ci,pi,t]=ew==truth_weights[t]
                if panel.ranking is not None:
                    rank=panel.ranking.copy();rankings.append(rank);scan[ci,pi,t]=rank['neighborhood_size']
                    history=list(range(max(0,t-delay-3),t-delay+1));assert list(rank['history_block_ids'])==history
                    assert rank['history_valid_rows']==len(history)*N
                if panel.immediate_edit is not None:
                    a=panel.immediate_edit;assert mode=='immediate'
                    edits.append(dict(before=canon(a['old_state']),after=canon(a['new_state']),reason='historical_rank',origin=t,effective_issue_id=t,action=a['action']))
                if si is not None:
                    if panel.pending_review_block is not None:pending[ci,si,t]=panel.pending_review_block
                    if panel.challenger_state is not None:
                        candidate=canon(panel.challenger_state);nominee[ci,si,t]=pack(candidate);shadow[ci,si,t]=panel.shadow_probabilities
                        K=canon(panel.cut_state);assert K==tuple(sorted(set(candidate)&set(panel.served_state)))
                        cut_ids[ci,si,t]=pack(K);cut_prob[ci,si,t]=panel.cut_probabilities
                        decisions.append(dict(block_id=t,incumbent_state=canon(panel.served_state),challenger_state=candidate,cut_state=K,ranking=panel.ranking))
            preterminal=snapshot(head)
            for orig in range(B-delay,B):release(orig,None,True)
            work=snapshot(head);time['native_commission_ns']=head.commission_elapsed_ns;times[mode]=time
            assert np.array_equal(p[ci,pi,:WARM],q[:WARM]) and np.all((p[ci,pi]>0)&(p[ci,pi]<1))
            assert [r[0] for r in releases]==list(range(B))
            er[ci,pi]=r13.risk(p[ci,pi],theta);assert np.min(er[ci,pi]-entropy)>-2e-15
            anchor=int(anchors[ci,pi,WARM]) if anchors[ci,pi,WARM]>=0 else None
            if mode!='mixture':
                enrich_edits(edits,states,z,truth);discovery=function_discovery(mode,states,exact[ci,pi],truth,U,V,anchor)
            else:
                ms={m:[term_ids(row) for row in mixstates[ci,j]] for j,m in enumerate(COMPONENTS)}
                exact[ci,pi]=[all(r13.entry_weights(ss[t])==truth_weights[t] for ss in ms.values()) for t in range(B)]
                discovery=function_discovery(mode,None,exact[ci,pi],truth,U,V,anchor,ms)
                mixture_records={m:{'rank_sha256':rec_digest(zs['rankings']),'review_sha256':rec_digest(zs['reviews'])} for m,zs in components.items()}
            arm=dict(commission=cut,anchor_id=anchor,initial_work=initial,cut_before_issue_work=cut_before,cut_after_issue_work=cut_after,
                before_terminal_work=preterminal,work=work,discovery=discovery,release_columns=['original_global','before_issue_global','terminal','valid'],
                releases=releases,forecast_sha256=r10.legacy.forecast_digest(p[ci,pi]),edits=edits,rankings=rankings,
                ranking_sha256=rec_digest(rankings),review_sha256=rec_digest(reviews),terminal_originals=list(range(B-delay,B)))
            if mode=='mixture':arm['component_receipt_hashes']=mixture_records
            if si is not None:
                for d,e in zip(decisions,reviews,strict=True):
                    t=e['block_id'];assert d['block_id']==t and d['challenger_state']==canon(e['challenger_state']) and d['incumbent_state']==canon(e['incumbent_state'])
                    validate_review(mode,e,p[ci,pi,t],shadow[ci,si,t],cut_prob[ci,si,t],theta[t],y[t],valid[t],q[t],z[t])
                    e['same_cube_function']=r13.entry_weights(e['incumbent_state'])==r13.entry_weights(e['challenger_state'])
                    e['numerically_equal_test_forecasts']=bool(np.allclose(p[ci,pi,t],shadow[ci,si,t],atol=1e-12,rtol=0));e['numerically_tied_gain']=abs(e['gain'])<=1e-12
                assert np.array_equal(np.isfinite(shadow[ci,si]).all(axis=1),nominee[ci,si,:,0]>=0)
                assert np.array_equal(np.isfinite(cut_prob[ci,si]).all(axis=1),nominee[ci,si,:,0]>=0)
                search[mode]=dict(replacement_gains=replacement_summary(reviews),decisions=decisions,reviews=reviews,edits=edits,
                    terminal_qualified=sum(e['terminal'] and e['qualified'] for e in reviews),no_install=not bool(edits))
            for metric in ('loss','per_case','risk','risk_per_case','excess_risk','alarms'):arm[metric]={}
            for key,(lo,hi) in {**WINDOWS,'warm':(0,WARM)}.items():
                mask=valid[lo:hi];yy=y[lo:hi][mask];f=p[ci,pi,lo:hi][mask]
                L=float(r10.legacy.loss(f,yy).sum());E=float(er[ci,pi,lo:hi][mask].sum())
                arm['loss'][key],arm['per_case'][key],arm['risk'][key],arm['risk_per_case'][key]=L,L/len(f),E,E/len(f)
                arm['excess_risk'][key]=E-float(entropy[lo:hi][mask].sum());arm['alarms'][key]=r10.alarm_counts(f,yy)
            arm['mechanism']=mechanism(mode,states,exact[ci,pi],truth,valid)
            arms[mode]=arm
        for j,m in enumerate(COMPONENTS):
            k=POLICIES.index(m);assert np.array_equal(p[ci,k],mixp[ci,j]) and np.array_equal(active[ci,k],mixstates[ci,j]);
            assert arms[m]['ranking_sha256']==mixture_records[m]['rank_sha256'] and arms[m]['review_sha256']==mixture_records[m]['review_sha256']
        assert len({arms[m]['anchor_id'] for m in POLICIES if m not in ('base','mixture')})==1
        clocks[str(delay)]=dict(anchor_id=arms['separate']['anchor_id'],policies=arms,search=search,
            contrasts={f'{a}_minus_{b}':compare(p[ci,POLICIES.index(a)],p[ci,POLICIES.index(b)],er[ci,POLICIES.index(a)],er[ci,POLICIES.index(b)],y,valid) for a,b in CONTRASTS})
        for a,b in CONTRASTS:
            comparison=clocks[str(delay)]['contrasts'][f'{a}_minus_{b}']
            comparison['final_exact_fraction_delta']=arms[a]['mechanism']['final_exact_fraction']-arms[b]['mechanism']['final_exact_fraction']
        timings[str(delay)]=times
    cross={m:compare(p[0,k],p[1,k],er[0,k],er[1,k],y,valid) for k,m in enumerate(POLICIES)}
    c='separate_minus_joint';interaction={metric:{phase:clocks['2']['contrasts'][c][metric][phase]-clocks['1']['contrasts'][c][metric][phase] for phase in WINDOWS} for metric in ('loss','risk')}
    row=dict(seed=seed,law=law,coordinates=ids,U=U,V=V,middle_truth=truths[MIDDLE],final_truth=truths[FINAL],**hashes,
        bayes_entropy={phase:float(entropy[lo:hi].sum()) for phase,(lo,hi) in WINDOWS.items()},clocks=clocks,delay_two_minus_one=cross,
        delay_by_primary_policy=interaction,timing=timings)
    return row,(q,masks,y,valid,theta,truth,p,er,anchors,active,coef,nominee,pending,shadow,scan,mixp,exact,mixstates,cut_ids,cut_prob)


def summary(rows):
    clocks={}
    for delay in DELAYS:
        key=str(delay);groups=[r['clocks'][key] for r in rows];arms,search={},{}
        for m in POLICIES:
            aa=[g['policies'][m] for g in groups];ww=[a['work'] for a in aa]
            item={metric:{phase:r10.interval([a[metric][phase] for a in aa]) for phase in (*WINDOWS,'warm')} for metric in ('loss','risk','per_case','risk_per_case','excess_risk')}
            item.update(alarms={phase:{f'{t:.2f}':r10.totals([a['alarms'][phase][f'{t:.2f}'] for a in aa]) for t in r10.THRESHOLDS} for phase in (*WINDOWS,'warm')},
                mean_work=r10.mean_numbers(ww),mean_work_by_phase={k:r10.mean_numbers([w[k] for w in ww]) for k in ww[0] if isinstance(ww[0][k],dict)
                    and all(type(v) in (int,float) for v in ww[0][k].values())},mean_elapsed_ns=r10.mean_numbers([r['timing'][key][m] for r in rows]),
                matching_warm_anchor=sum(a['anchor_id']==row['U'] for a,row in zip(aa,rows,strict=True)) if m not in ('base','mixture') else None,
                phases={})
            for phase in PHASES:
                ds=[a['discovery']['phases'][phase] for a in aa]
                pr=dict(full_function=aggregate_hits([h['full_function'] for h in ds]))
                if m!='mixture':
                    pr.update(full_ids=aggregate_hits([h['full_ids'] for h in ds]),at_least_one=aggregate_hits([h['at_least_one'] for h in ds]),
                        whole_function_feasible=sum(h['whole_function_feasible'] for h in ds),
                        terms={role:{state:aggregate_hits([h['terms'][role][state] for h in ds]) for state in ('present','absent')} for role in ('U','V')})
                else:pr['components']={b:aggregate_hits([h['constituent_full_function'][b] for h in ds]) for b in COMPONENTS}
                item['phases'][phase]=pr
            sq=[a['discovery']['sequential'] for a in aa]
            item['sequential']={k:sum(h[k] for h in sq) for k in ('middle_reached','final_reached','both_phases','reached_middle_last_issue','censored','final_full_at_end','correct_entire_final')}
            item['sequential']['first_final_after_middle']=r10.censored([h['first_final_after_middle'] for h in sq])
            if 'first_direct_retirement_global' in sq[0]:item['sequential']['direct_retirement']=r10.censored([h['first_direct_retirement_global'] for h in sq])
            item['mechanism']=aggregate_mechanism([a['mechanism'] for a in aa])
            arms[m]=item
            if m in RANKED:
                es=[e for a in aa for e in a['edits']];rank=[e for a in aa for e in a['rankings']]
                search[m]=dict(edits=len(es),no_edits=sum(not a['edits'] for a in aa),rank_scans=len(rank),sum_neighbor_states=sum(r['neighborhood_size'] for r in rank),
                    sum_reread_history_valid=sum(r['history_valid_rows'] for r in rank),actions=dict(Counter(e['edit_kind'] for e in es)),
                    same_pair_sign_reversal=sum(e['same_pair_sign_reversal'] for e in es),same_pair_revision=sum(e['same_pair_revision'] for e in es),refills=sum(e['refill'] for e in es))
                if m in SEARCH:
                    rec=[e for g in groups for e in g['search'][m]['reviews']]
                    search[m]['replacement_gains']=replacement_summary(rec)
                    search[m].update(openings=len(rec),terminal_reviews=sum(e['terminal'] for e in rec),
                        terminal_qualified=sum(e['qualified'] and e['terminal'] for e in rec),same_cube_function=sum(e['same_cube_function'] for e in rec),
                        numerically_equal_test_forecasts=sum(e['numerically_equal_test_forecasts'] for e in rec),numerically_tied_gain=sum(e['numerically_tied_gain'] for e in rec))
        clocks[key]=dict(policies=arms,search=search,contrasts={f'{a}_minus_{b}':aggregate_comparison([g['contrasts'][f'{a}_minus_{b}'] for g in groups]) for a,b in CONTRASTS})
        for a,b in CONTRASTS:
            cname=f'{a}_minus_{b}';ds=[g['contrasts'][cname]['final_exact_fraction_delta'] for g in groups]
            clocks[key]['contrasts'][cname]['final_exact_fraction_delta']=fraction_paired(ds)
    return dict(clocks=clocks,delay_two_minus_one={m:aggregate_comparison([r['delay_two_minus_one'][m] for r in rows]) for m in POLICIES},
        delay_by_primary_policy={metric:{name:r10.paired([r['delay_by_primary_policy'][metric][name] for r in rows],(hi-lo)*N) for name,(lo,hi) in WINDOWS.items()} for metric in ('loss','risk')})


def job(args):
    row,trace=run(*args)
    if args[0]==SEEDS[0]:
        again,other=run(*args)
        assert {k:v for k,v in row.items() if k!='timing'}=={k:v for k,v in again.items() if k!='timing'}
        assert all(np.array_equal(a,b,equal_nan=True) for a,b in zip(trace,other,strict=True))
    return row,trace


def main():
    lock=frozen();workers=int(sys.argv[1]) if len(sys.argv)==2 else 6
    if not 1<=workers<=6:raise ValueError('one to six workers required')
    out=HERE/'results';out.mkdir(exist_ok=True)
    report=dict(freeze_sha256=lock,python=platform.python_version(),numpy=np.__version__,workers=workers,seeds=SEEDS,laws=LAWS,policies=POLICIES,components=COMPONENTS,
        search_policies=SEARCH,delays=DELAYS,width=J,warm_blocks=WARM,scored_blocks=B-WARM,block_rows=N,phase_ranges=WINDOWS,fields=FIELDS,entries=ENTRIES,
        primary='add_retire_old/delay 2/separate_minus_joint',secondary_mechanism='mean fraction of 6144 final cases served on the exact whole function, all seeds',repeat_seed=SEEDS[0],thresholds=r10.THRESHOLDS,
        ledger_layout='All tensors include 216 global issues. Case arrays = [block,case], forecasts and natural-log expected losses = [delay,policy,block,case], true_entry_ids = [block,2] in U,V order where both occur. active_ids = [delay,policy,block,2], zero padded, scored mixture both -1. pair_coefficients last axis U-pair,V-pair; scored mixture NaN. nominee_ids = [delay,search,block,2]; absent -1,-1, empty 0,0. pending_review_blocks -1 idle. mixture_components = [delay,branch,block,case]; branch order protected_two,mutable_one. neighbor_counts and function_match = [delay,policy,block]. cut_ids and cut_probabilities align with nominee_ids and shadow_probabilities for every opened gate including aliases, otherwise -1 and NaN. First-scored native commissioning timer is a subset of scored issue time. Release timing follows the calendar phase of execution.',conditions={},ledgers={},audit_storage={})
    coupling={};middle_prefix={}
    with tempfile.TemporaryDirectory(dir=out) as workdir,ProcessPoolExecutor(max_workers=workers) as pool:
        tmp=Path(workdir)
        for law in LAWS:
            arrays,rows={},[]
            for row,trace in pool.map(job,[(s,law) for s in SEEDS]):
                seed=row['seed'];p=trace[6];baseprefix=hashlib.sha256(p[:,:,:MIDDLE].astype('>f8').tobytes()).hexdigest()
                coupled=(row['coordinates'],row['features_base_sha256'],row['through_pre_sha256'],row['warm_sha256'],baseprefix)
                assert coupling.setdefault(seed,coupled)==coupled
                if law in ('add_retire_old','add_retire_new','persistent_add'):
                    mids=(row['through_middle_sha256'],hashlib.sha256(p[:,:,:FINAL].astype('>f8').tobytes()).hexdigest());assert middle_prefix.setdefault(seed,mids)==mids
                rows.append(row)
                for field,array in zip(FIELDS,trace,strict=True):arrays[f'seed_{seed}_{field}']=array
            assert [r['seed'] for r in rows]==list(SEEDS)
            report['conditions'][law]=dict(seeds=rows,summary=summary(rows));name=f'{law}.npz'
            np.savez_compressed(tmp/name,**arrays);report['ledgers'][name]=r10.sha(tmp/name)
            report['audit_storage'][law]=dict(compressed_archive_bytes=(tmp/name).stat().st_size,
                uncompressed_array_bytes={k:sum(arrays[f'seed_{s}_{k}'].nbytes for s in SEEDS) for k in FIELDS})
            with np.load(tmp/name,allow_pickle=False) as saved:
                assert set(saved.files)==set(arrays) and all(np.array_equal(a,saved[k],equal_nan=True) for k,a in arrays.items())
            print(f'{law}: both clocks and all 24 seed ledgers verified',flush=True)
        assert frozen()==lock
        with (tmp/'controlled.json').open('w') as f:
            json.dump(report,f,default=r10.ordinary,separators=(',',':'),allow_nan=False);f.write('\n')
        for name in (*report['ledgers'],'controlled.json'):os.replace(tmp/name,out/name)


if __name__=='__main__':main()
