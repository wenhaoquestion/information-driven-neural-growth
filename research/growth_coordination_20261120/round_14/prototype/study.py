"""Staged study of validated edits to a two-term interaction forecaster."""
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
PREVIOUS=HERE.parents[1]/'round_13/prototype/study.py'
spec=importlib.util.spec_from_file_location('round13_reporting',PREVIOUS)
r13=importlib.util.module_from_spec(spec);spec.loader.exec_module(r13)
r12,r10=r13.r12,r13.r10
J,WARM,B,N=12,24,216,64
MIDDLE,FINAL=56,120
SEEDS=tuple(range(91400,91424))
LAWS=('add_retire_old','add_retire_new','persistent_add','replace','stationary')
PHASES={'stable':(WARM,MIDDLE),'middle':(MIDDLE,FINAL),'final':(FINAL,B)}
WINDOWS={'all':(WARM,B),**PHASES}
POLICIES=('base','warm_anchor','warm_two','immediate','mixture','mutable_one','protected_two','mutable_two')
SEARCH=('mutable_one','protected_two','mutable_two')
COMPONENTS=('protected_two','mutable_one')
RANKED=(*SEARCH,'immediate')
CONTRASTS=tuple(combinations(('mutable_two','protected_two','mutable_one','mixture','immediate','warm_two','warm_anchor','base'),2))
DELAYS=(2,1);ENTRIES=r12.ENTRIES
FIELDS=('bases','feature_masks','labels','valid','true_probabilities','true_entry_ids','probabilities','expected_losses','anchor_ids',
        'active_ids','pair_coefficients','nominee_ids','pending_review_blocks','shadow_probabilities','neighbor_counts','mixture_components','function_match','mixture_component_states')


def frozen():
    path=HERE/'freeze.json'; files=json.loads(path.read_text())['sha256']
    for src in (HERE/'study.py',HERE/'API.md',HERE/'PROTOCOL.md',HERE/'edit_head.py',PREVIOUS,r13.PREVIOUS,r12.PREVIOUS,r10.INHERITED_CHECK):
        if src.relative_to(ROOT).as_posix() not in files:raise RuntimeError(f'missing frozen source {src}')
    for f,h in files.items():
        if r10.sha(ROOT/f)!=h:raise RuntimeError(f'changed frozen file {f}')
    return r10.sha(path)


def inputs(seed,law):
    if law not in LAWS:raise ValueError(law)
    coords=list(range(J));random.Random(seed+1_000_000).shuffle(coords)
    anchor,a,b,c,d=coords[:5];ids=dict(zip(('anchor','A','B','C','D'),coords[:5],strict=True))
    U=ENTRIES.index((*sorted((a,b)),1.));V=ENTRIES.index((*sorted((c,d)),-1.))
    transitions={'add_retire_old':((U,V),(V,)),'add_retire_new':((U,V),(U,)),'persistent_add':((U,V),(U,V)),
                 'replace':((V,),(V,)),'stationary':((U,),(U,))}
    mid,fin=transitions[law]; truth=np.zeros((B,2),np.int16)
    rng=random.Random(seed);z=np.empty((B,N,J),np.int8);q=np.empty((B,N));theta=np.empty_like(q);y=np.empty(q.shape,np.uint8)
    for block in range(B):
        state=(U,) if block<MIDDLE else mid if block<FINAL else fin
        truth[block,:len(state)]=state
        for row in range(N):
            signed=tuple(2*rng.getrandbits(1)-1 for _ in range(J));h=.4*(2*rng.getrandbits(1)-1)+.65*signed[anchor];u=rng.random()
            eta=h+(signed[a]*signed[b] if U in state else 0)-(signed[c]*signed[d] if V in state else 0)
            z[block,row]=signed;q[block,row]=1/(1+math.exp(-h));theta[block,row]=1/(1+math.exp(-eta));y[block,row]=u<theta[block,row]
    bits=((z+1)//2).astype('u1');masks=np.packbits(bits,axis=2,bitorder='little').view('<u2').reshape(B,N)
    raw=np.empty((B,N),dtype=[('base','>f8'),('bits','u1',(J,)),('label','u1')]);raw['base'],raw['bits'],raw['label']=q,bits,y
    sha=lambda v:hashlib.sha256(v).hexdigest()
    hashes=dict(input_sha256=sha(raw.tobytes()),warm_sha256=sha(raw[:WARM].tobytes()),through_pre_sha256=sha(raw[:MIDDLE].tobytes()),
        through_middle_sha256=sha(raw[:FINAL].tobytes()),features_base_sha256=sha(bits.tobytes()+q.astype('>f8').tobytes()))
    return ids,U,V,q,z,masks,y,np.ones_like(y,dtype=bool),theta,truth,hashes


def term_ids(row):return tuple(sorted(int(v) for v in row if v>0))


def hit_stats(hits,start,stop):
    inside=hits[start:stop];where=np.flatnonzero(inside);missed=np.flatnonzero(~inside);first=int(where[0]) if len(where) else None
    suffix=0 if not len(missed) else int(missed[-1])+1
    return dict(first_global=start+first if first is not None else None,delay_blocks=first,censored=first is None,
        censor_global=stop-1 if first is None else None,first_issue=bool(inside[0]),last_issue=bool(inside[-1]),
        first_sustained_global=start+suffix if suffix<len(inside) else None,remained_correct_from_first=bool(first is not None and inside[first:].all()),
        all_phase=bool(inside.all()),serving_blocks=len(where),denominator_blocks=stop-start,serving_cases=len(where)*N,denominator_valid=(stop-start)*N)


def function_discovery(mode,states,exact,truth,U,V,anchor,component_states=None):
    discrete=mode!='mixture';periods={}
    for name,(lo,hi) in PHASES.items():
        true=term_ids(truth[lo]);req=set(true)
        phase=dict(truth_ids=true,full_function=hit_stats(exact,lo,hi),discrete_state_applicable=discrete)
        if discrete:
            stateset=[set(s) for s in states]
            match=np.asarray([s==req for s in stateset]);assert np.array_equal(exact[lo:hi],match[lo:hi])
            if mode in ('base','warm_two','warm_anchor'): feasible=set(states[WARM])==req
            elif mode=='mutable_one':feasible=len(req)<=1
            elif mode=='protected_two':feasible=(len(req)<=1 if not anchor else anchor in req)
            else:feasible=True
            phase.update(full_ids=hit_stats(match,lo,hi),whole_function_feasible=feasible,
                at_least_one=hit_stats(np.asarray([bool(s&req) for s in stateset]),lo,hi),
                terms={role:dict(true_in_phase=e in req,present=hit_stats(np.asarray([e in s for s in stateset]),lo,hi),
                    absent=hit_stats(np.asarray([e not in s for s in stateset]),lo,hi)) for role,e in (('U',U),('V',V))},
                serving_entry_histogram=dict(Counter(len(s) for s in states[lo:hi])))
        else:
            phase['constituent_full_function']={branch:hit_stats(np.asarray([set(s)==req for s in ss]),lo,hi) for branch,ss in component_states.items()}
        periods[name]=phase
    mid=periods['middle']['full_function'];end=periods['final']['full_function']
    sequential=dict(middle_reached=not mid['censored'],final_reached=not end['censored'],both_phases=not mid['censored'] and not end['censored'],
        reached_middle_last_issue=mid['last_issue'],first_final_after_middle=end['first_global'] if not mid['censored'] else None,
        first_sustained_final_after_middle=end['first_sustained_global'] if not mid['censored'] else None,
        censored=mid['censored'] or end['censored'],final_full_at_end=end['last_issue'],correct_entire_final=end['all_phase'])
    old=term_ids(truth[MIDDLE]);new=term_ids(truth[FINAL])
    if len(old)==2 and len(new)==1:
        kept,=new;retired,=set(old)-set(new)
        if discrete:
            direct=[t for t in range(FINAL,B) if states[t-1]==old and states[t]==new]
            kept_between=None if mid['censored'] or end['censored'] else all(kept in s for s in states[mid['first_global']:end['first_global']+1])
            sequential.update(retired_true_id=retired,retained_true_id=kept,first_direct_retirement_global=direct[0] if direct else None,
                retained_throughout_between_milestones=kept_between,retained_every_final_issue=all(kept in s for s in states[FINAL:]))
        else:
            direct=[t for t in range(FINAL,B) if all(ss[t-1]==old and ss[t]==new for ss in component_states.values())]
            sequential['first_direct_retirement_global']=direct[0] if direct else None
    return dict(phases=periods,sequential=sequential)


def edit_kind(before,after):
    removed=sorted(set(before)-set(after));added=sorted(set(after)-set(before));assert len(removed)<=1 and len(added)<=1
    kind='replace' if removed and added else 'delete' if removed else 'insert' if added else 'unchanged'
    same=bool(removed and added and ENTRIES[removed[0]][:2]==ENTRIES[added[0]][:2])
    flipped=bool(same and np.sign(ENTRIES[removed[0]][2])!=np.sign(ENTRIES[added[0]][2]))
    return dict(edit_kind=kind,removed=removed,added=added,same_pair_revision=same,same_pair_sign_reversal=flipped)


def enrich_edits(edits,states,z,truth):
    deleted=set(); vacated_slots=0
    for n,e in enumerate(edits):
        t=e['effective_issue_id'];old,new=tuple(e['before']),tuple(e['after']);assert new==states[t]
        stop=edits[n+1]['effective_issue_id'] if n+1<len(edits) else B;assert all(s==new for s in states[t:stop]);aim=set(term_ids(truth[t]))
        kind=edit_kind(old,new)
        refill=kind['edit_kind']=='insert' and vacated_slots>0
        vacated_slots+=int(kind['edit_kind']=='delete')-int(refill)
        e.update(**kind,first_edit=n==0,refill=refill,reinstates_prior_entry=bool(kind['added'] and kind['added'][0] in deleted),
            old_full_correct=set(old)==aim,new_full_correct=set(new)==aim,same_cube_function=r13.entry_weights(old)==r13.entry_weights(new),
            same_effective_panel_function=np.array_equal(r13.logit_change(old,z[t]),r13.logit_change(new,z[t])),
            through_global=stop-1,exposure_cases=(stop-t)*N,remaining_valid=(B-t)*N)
        deleted.update(kind['removed'])


def compare(f,g,ef,eg,y,valid):
    out={k:{} for k in ('loss','per_case','risk','risk_per_case','changes')}
    for phase,(lo,hi) in WINDOWS.items():
        mask=valid[lo:hi];yy=y[lo:hi][mask];a,b=f[lo:hi][mask],g[lo:hi][mask]
        dl=float(r10.legacy.loss(a,yy).sum()-r10.legacy.loss(b,yy).sum());dr=float(ef[lo:hi][mask].sum()-eg[lo:hi][mask].sum())
        out['loss'][phase],out['per_case'][phase],out['risk'][phase],out['risk_per_case'][phase]=dl,dl/len(a),dr,dr/len(a)
        out['changes'][phase]=r10.changes(a,b,yy)
    return out


def canon(a):return tuple(int(i) for i in a)


def pack(state):return tuple(state)+(0,)*(2-len(state))


def snapshot(head):
    w=head.accounting()
    # Only the numerical work tables at these checkpoints are needed. The full
    # immutable commission receipt is published once per policy and seed.
    w.pop('commission_receipt',None)
    return w


def rec_digest(values):
    return hashlib.sha256(json.dumps(values,sort_keys=True,default=r10.ordinary,allow_nan=False,separators=(',',':')).encode()).hexdigest()


def run(seed,law):
    from edit_head import EditHead
    if seed in SEEDS:frozen()
    ids,U,V,q,z,masks,y,valid,theta,truth,hashes=inputs(seed,law);truths=[term_ids(row) for row in truth];truth_weights=[r13.entry_weights(s) for s in truths]
    truth_edges=[ENTRIES[e][:2] for e in (U,V)];entropy=r13.risk(theta,theta)
    p=np.empty((2,len(POLICIES),B,N));er=np.empty_like(p);anchors=np.full(p.shape[:3],-1,np.int16)
    active=np.zeros(anchors.shape+(2,),np.int16);coef=np.zeros(active.shape);scan=np.zeros(anchors.shape,np.int32);exact=np.zeros(anchors.shape,np.bool_)
    pending=np.full((2,len(SEARCH),B),-1,np.int16);nominee=np.full(pending.shape+(2,),-1,np.int16);shadow=np.full(pending.shape+(N,),np.nan)
    mixp=np.empty((2,2,B,N));mixstates=np.zeros((2,2,B,2),np.int16)
    clocks,timings={},{}
    for ci,delay in enumerate(DELAYS):
        arms,search,times,mixture_records={},{},{},{}
        for pi,mode in enumerate(POLICIES):
            tick=perf_counter_ns();head=EditHead(J,mode,delay,WARM)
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
                        edits.append(dict(before=canon(e['incumbent_state']),after=canon(e['challenger_state']),reason='confirmed',
                            origin=orig,effective_issue_id=before,gain=e['gain'],action=e['action']))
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
                        decisions.append(dict(block_id=t,incumbent_state=canon(panel.served_state),challenger_state=candidate,ranking=panel.ranking))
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
                    mask=valid[t];a=float(r10.legacy.loss(p[ci,pi,t,mask],y[t,mask]).sum());b=float(r10.legacy.loss(shadow[ci,si,t,mask],y[t,mask]).sum())
                    assert abs(a-e['incumbent_loss'])<2e-10 and abs(b-e['challenger_loss'])<2e-10 and abs(a-b-e['gain'])<2e-10
                    assert (e['gain']>=math.log(10) and bool(mask.any()))==e['qualified'];assert e['installed']==(e['qualified'] and not e['terminal'])
                    assert e['installed'] or e['effective_issue_id'] is None
                    e['same_cube_function']=r13.entry_weights(e['incumbent_state'])==r13.entry_weights(e['challenger_state'])
                    e['numerically_equal_test_forecasts']=bool(np.allclose(p[ci,pi,t],shadow[ci,si,t],atol=1e-12,rtol=0));e['numerically_tied_gain']=abs(e['gain'])<=1e-12
                assert np.array_equal(np.isfinite(shadow[ci,si]).all(axis=1),nominee[ci,si,:,0]>=0)
                search[mode]=dict(decisions=decisions,reviews=reviews,edits=edits,
                    terminal_qualified=sum(e['terminal'] and e['qualified'] for e in reviews),no_install=not bool(edits))
            for metric in ('loss','per_case','risk','risk_per_case','excess_risk','alarms'):arm[metric]={}
            for key,(lo,hi) in {**WINDOWS,'warm':(0,WARM)}.items():
                mask=valid[lo:hi];yy=y[lo:hi][mask];f=p[ci,pi,lo:hi][mask]
                L=float(r10.legacy.loss(f,yy).sum());E=float(er[ci,pi,lo:hi][mask].sum())
                arm['loss'][key],arm['per_case'][key],arm['risk'][key],arm['risk_per_case'][key]=L,L/len(f),E,E/len(f)
                arm['excess_risk'][key]=E-float(entropy[lo:hi][mask].sum());arm['alarms'][key]=r10.alarm_counts(f,yy)
            arms[mode]=arm
        for j,m in enumerate(COMPONENTS):
            k=POLICIES.index(m);assert np.array_equal(p[ci,k],mixp[ci,j]) and np.array_equal(active[ci,k],mixstates[ci,j]);
            assert arms[m]['ranking_sha256']==mixture_records[m]['rank_sha256'] and arms[m]['review_sha256']==mixture_records[m]['review_sha256']
        assert len({arms[m]['anchor_id'] for m in POLICIES if m not in ('base','mixture')})==1
        clocks[str(delay)]=dict(anchor_id=arms['mutable_two']['anchor_id'],policies=arms,search=search,
            contrasts={f'{a}_minus_{b}':compare(p[ci,POLICIES.index(a)],p[ci,POLICIES.index(b)],er[ci,POLICIES.index(a)],er[ci,POLICIES.index(b)],y,valid) for a,b in CONTRASTS})
        timings[str(delay)]=times
    cross={m:compare(p[0,k],p[1,k],er[0,k],er[1,k],y,valid) for k,m in enumerate(POLICIES)}
    c='mutable_two_minus_protected_two';interaction={metric:{phase:clocks['2']['contrasts'][c][metric][phase]-clocks['1']['contrasts'][c][metric][phase] for phase in WINDOWS} for metric in ('loss','risk')}
    row=dict(seed=seed,law=law,coordinates=ids,U=U,V=V,middle_truth=truths[MIDDLE],final_truth=truths[FINAL],**hashes,
        bayes_entropy={phase:float(entropy[lo:hi].sum()) for phase,(lo,hi) in WINDOWS.items()},clocks=clocks,delay_two_minus_one=cross,
        delay_by_primary_policy=interaction,timing=timings)
    return row,(q,masks,y,valid,theta,truth,p,er,anchors,active,coef,nominee,pending,shadow,scan,mixp,exact,mixstates)


def aggregate_comparison(records):
    result={}
    for name,(lo,hi) in WINDOWS.items():
        n=(hi-lo)*N;h=[r['changes'][name] for r in records]
        result[name]={metric:r10.paired([r[metric][name] for r in records],n) for metric in ('loss','risk')}
        result[name].update(per_case=r10.interval([r['per_case'][name] for r in records]),risk_per_case=r10.interval([r['risk_per_case'][name] for r in records]),
            probability=dict(visits=n*len(records),changed=sum(v['changed'] for v in h),maximum_absolute=max(v['maximum_absolute'] for v in h),
                mean_absolute=statistics.mean(v['mean_absolute'] for v in h),mean_signed=statistics.mean(v['mean_signed'] for v in h)),
            alarm_crossings={f'{t:.2f}':r10.totals([v['actions'][f'{t:.2f}'] for v in h]) for t in r10.THRESHOLDS})
    return result


def aggregate_hits(records):
    return dict(delay_blocks=r10.censored([h['delay_blocks'] for h in records]),first_global=r10.censored([h['first_global'] for h in records]),
        first_sustained_global=r10.censored([h['first_sustained_global'] for h in records]),
        **{k:sum(h[k] for h in records) for k in ('first_issue','last_issue','remained_correct_from_first','all_phase','serving_blocks','denominator_blocks','serving_cases','denominator_valid')})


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
            arms[m]=item
            if m in RANKED:
                es=[e for a in aa for e in a['edits']];rank=[e for a in aa for e in a['rankings']]
                search[m]=dict(edits=len(es),no_edits=sum(not a['edits'] for a in aa),rank_scans=len(rank),sum_neighbor_states=sum(r['neighborhood_size'] for r in rank),
                    sum_reread_history_valid=sum(r['history_valid_rows'] for r in rank),actions=dict(Counter(e['edit_kind'] for e in es)),
                    same_pair_sign_reversal=sum(e['same_pair_sign_reversal'] for e in es),same_pair_revision=sum(e['same_pair_revision'] for e in es),refills=sum(e['refill'] for e in es))
                if m in SEARCH:
                    rec=[e for g in groups for e in g['search'][m]['reviews']];search[m].update(openings=len(rec),terminal_reviews=sum(e['terminal'] for e in rec),
                        terminal_qualified=sum(e['qualified'] and e['terminal'] for e in rec),same_cube_function=sum(e['same_cube_function'] for e in rec),
                        numerically_equal_test_forecasts=sum(e['numerically_equal_test_forecasts'] for e in rec),numerically_tied_gain=sum(e['numerically_tied_gain'] for e in rec))
        clocks[key]=dict(policies=arms,search=search,contrasts={f'{a}_minus_{b}':aggregate_comparison([g['contrasts'][f'{a}_minus_{b}'] for g in groups]) for a,b in CONTRASTS})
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
        primary='add_retire_old/delay 2/mutable_two_minus_protected_two',repeat_seed=SEEDS[0],thresholds=r10.THRESHOLDS,
        ledger_layout='All tensors include 216 global issues. Case arrays = [block,case], forecasts and natural-log expected losses = [delay,policy,block,case], true_entry_ids = [block,2] in U,V order where both occur. active_ids = [delay,policy,block,2], zero padded, scored mixture both -1. pair_coefficients last axis U-pair,V-pair; scored mixture NaN. nominee_ids = [delay,search,block,2]; absent -1,-1, empty 0,0. pending_review_blocks -1 idle. mixture_components = [delay,branch,block,case]; branch order protected_two,mutable_one. neighbor_counts and function_match = [delay,policy,block]. First-scored native commissioning timer is a subset of scored issue time. Release timing follows the calendar phase of execution.',conditions={},ledgers={},audit_storage={})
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
