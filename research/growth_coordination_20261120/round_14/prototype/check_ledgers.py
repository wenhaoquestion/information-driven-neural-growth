"""Independent replay of every R14 seed, release, local alternative, and issued forecast."""
from collections import Counter
from functools import lru_cache
import hashlib
import importlib.util
import json
import math
from pathlib import Path

import numpy as np

HERE=Path(__file__).resolve().parent
ROOT=HERE.parents[3]; OUT=HERE/"results"
HELPER=HERE.parents[1]/"round_12/prototype/check_ledgers.py"
spec=importlib.util.spec_from_file_location("independent_panel_replay",HELPER)
pr=importlib.util.module_from_spec(spec);spec.loader.exec_module(pr)
prev=pr.prev; near,same,digest=pr.near,pr.same,pr.digest
J,N,B,WARM,MID,FINAL=12,64,216,24,56,120
LAWS=("add_retire_old","add_retire_new","persistent_add","replace","stationary")
SEEDS=tuple(range(91400,91424)); DELAYS=(2,1)
MODES=("base","warm_anchor","warm_two","immediate","mixture","mutable_one","protected_two","mutable_two")
GATED=MODES[-3:]; EDIT=("immediate",*GATED)
CAT=pr.ENTRIES; E=len(CAT)
PER={"all":slice(WARM,None),"stable":slice(WARM,MID),"middle":slice(MID,FINAL),"final":slice(FINAL,None),"warm":slice(None,WARM)}


def law_data(raw,law):
    coords,x,z,mask,h,q,u,_=raw
    a,b,c,d=coords[1:];U=z[:,:,a]*z[:,:,b];V=-z[:,:,c]*z[:,:,d]
    ua=CAT.index((*sorted((a,b)),1.));vb=CAT.index((*sorted((c,d)),-1.))
    truth=np.zeros((B,2),np.int16);truth[:,0]=ua
    eta=h+U
    if law in LAWS[:3]:
        truth[MID:FINAL]=[ua,vb]; eta[MID:FINAL]+=V[MID:FINAL]
        if law=="add_retire_old":truth[FINAL:,0]=vb;eta[FINAL:]=h[FINAL:]+V[FINAL:]
        elif law=="persistent_add":truth[FINAL:]=[ua,vb];eta[FINAL:]+=V[FINAL:]
    if law=="replace":
        truth[MID:,0]=vb;eta[MID:]=h[MID:]+V[MID:]
    theta=1/(1+np.exp(-eta))
    return (u<theta).astype(np.uint8),theta,truth,ua,vb


@lru_cache(maxsize=2048)
def neighbors(inc,capacity,lock):
    old=set(inc); pairs={CAT[x][:2] for x in inc}
    found={inc}
    if len(inc)<capacity:
        for k in range(1,E):
            if CAT[k][:2] not in pairs:
                found.add(tuple(sorted((*inc,k))))
    for out in inc:
        if out==lock: continue
        survivors=old-{out}
        occupied={CAT[i][:2] for i in survivors}
        found.add(tuple(sorted(survivors)))
        for new in range(1,E):
            if CAT[new][:2] not in occupied:
                found.add(tuple(sorted((*survivors,new))))
    states=sorted(found,key=lambda s:(len(s),s))
    groups={}
    for i,s in enumerate(states):
        if len(s)==2:
            keep=next(e for e in s if e in old)
            other=next(e for e in s if e!=keep)
        else:
            keep=0; other=s[0] if s else 0
        pos,ids=groups.setdefault(keep,([],[]))
        pos.append(i);ids.append(other)
    groups={k:(np.asarray(a),np.asarray(b)) for k,(a,b) in groups.items()}
    return states,groups,states.index(inc)


class Losses:
    def __init__(self,raw,y):
        coords,x,z,mask,h,q,u,_=raw
        self.h=h;self.q=q;self.y=y;self.z=z
        self.product=z[:,:,prev.I]*z[:,:,prev.K]
        self.tables={}

    def table(self,retained):
        if retained in self.tables:return self.tables[retained]
        h=self.h
        if retained: h=h+CAT[retained][2]*self.product[:,:,(retained-1)//4]
        gain=np.empty((B,E))
        # For a surviving term, the loss for any additional signed pair can be
        # integrated from its two possible signs. The independent calculation
        # works in probability space, grouping rows by their actual sign.
        def ll(v):
            p=1/(1+np.exp(-v))
            return -np.log(np.where(self.y,p,1-p))
        gain[:,0]=ll(h).sum(axis=1)
        for j,offset in enumerate(pr.D):
            a,b=ll(h+offset),ll(h-offset)
            center=(a+b)*.5;diff=(a-b)*.5
            gain[:,1+j::4]=center.sum(axis=1)[:,None]+np.einsum("bni,bn->bi",self.product,diff)
        rolling=gain.copy()
        for n in range(1,4): rolling[n:]+=gain[:-n]
        self.tables[retained]=(gain,rolling)
        return gain,rolling

    def probability(self,block,state):
        change=np.zeros(N)
        for k in state: change+=CAT[k][2]*self.product[block,:,(k-1)//4]
        q=self.q[block]
        return q/(q+(1-q)*np.exp(-change))

    def commissioning(self,delay):
        n=WARM-delay+1
        score=np.zeros(E); single=self.table(0)[0]
        for t in range(n): score=pr.RHO*score+(single[t,0]-single[t])
        a=int(np.argmax(np.round(score,12)))
        eligible=np.array([i for i,e in enumerate(CAT) if not a or not i or e[:2]!=CAT[a][:2]])
        btable=self.table(a)[0]; res=np.zeros(E)
        for t in range(n): res=pr.RHO*res+(btable[t,0]-btable[t])
        b=int(eligible[np.argmax(np.round(res[eligible],12))])
        return a,b,score,res,eligible

    def rank(self,inc,mode,a,t,delay):
        maxlen=1 if mode=="mutable_one" or mode=="protected_two" and not a else 2
        states,groups,old=neighbors(inc,maxlen,a if mode=="protected_two" else 0)
        row=np.empty(len(states))
        last=t-delay
        for keep,(pos,others) in groups.items():row[pos]=self.table(keep)[1][last,others]
        cost=np.round(row,10)
        k=int(np.argmin(cost))
        return states[k],float(row[old]),float(row[k]),float(cost[old]),float(cost[k]),len(states)


def replay(cost,y,mode,delay,commission):
    a,b,*_=commission; state=(a,) if a else ()
    if mode=="base": state=()
    if mode=="warm_two":state=tuple(sorted(i for i in (a,b) if i))
    pending=None
    p=cost.q.copy(); shadow=np.full_like(p,np.nan)
    states=[() for _ in range(B)]; challenge=[None]*B; clocks=np.full(B,-1);sizes=np.zeros(B,dtype=int)
    ranks=[];reviews=[];edits=[]
    for t in range(WARM,B+delay):
        old=t-delay
        if old==pending:
            inc=states[old]; cand=challenge[old]; yf=y[old]
            ll=lambda prob: float(-np.log(np.where(yf,prob,1-prob)).sum())
            li,lc=ll(p[old]),ll(shadow[old]);gain=li-lc;ok=gain>=math.log(10);apply=ok and t<B
            e=dict(block_id=old,inc=inc,nom=cand,inc_loss=li,nom_loss=lc,gain=gain,qualified=ok,installed=apply,effective=t if apply else None)
            reviews.append(e);pending=None
            if apply:
                state=cand;edits.append((t,inc,cand))
        if t>=B:continue
        if mode in EDIT and pending is None:
            best,raw1,raw2,l1,l2,size=cost.rank(state,mode,a,t,delay)
            wins=l2<l1
            sizes[t]=size
            ranks.append(dict(t=t,history=list(range(max(0,t-delay-3),t-delay+1)),inc=state,best=best,
                              incumbent_loss=raw1,winner_loss=raw2,incumbent_rounded_loss=l1,winner_rounded_loss=l2,strict=wins,count=size))
            if wins:
                if mode=="immediate":
                    edits.append((t,state,best));state=best
                else:
                    pending=t;challenge[t]=best
                    shadow[t]=cost.probability(t,best)
        p[t]=cost.probability(t,state)
        states[t]=state
        if pending is not None:clocks[t]=pending
    return dict(p=p,shadow=shadow,states=states,nom=challenge,pending=clocks,sizes=sizes,ranks=ranks,reviews=reviews,edits=edits)


def summarize_hits(actual,hits,lo,hi):
    v=np.asarray(hits,dtype=bool)[lo:hi]
    hit=np.flatnonzero(v); missed=np.flatnonzero(~v)
    first=int(hit[0]) if len(hit) else None
    tail=int(missed[-1])+1 if len(missed) else 0
    same(actual,dict(first_global=lo+first if first is not None else None,delay_blocks=first,censored=not len(hit),
        censor_global=None if len(hit) else hi-1,first_issue=bool(v[0]),last_issue=bool(v[-1]),
        first_sustained_global=lo+tail if tail<len(v) else None,remained_correct_from_first=bool(len(hit) and all(v[first:])),
        all_phase=bool(v.all()),serving_blocks=len(hit),denominator_blocks=hi-lo,serving_cases=len(hit)*N,denominator_valid=(hi-lo)*N))


def structure(mode,rec,states,exact,truth,U,V,a,branches):
    for key,(lo,hi) in (("stable",(WARM,MID)),("middle",(MID,FINAL)),("final",(FINAL,B))):
        r=rec["phases"][key]
        wanted=tuple(sorted(set(truth[lo])-{0}))
        same(r,dict(truth_ids=list(wanted),discrete_state_applicable=mode!="mixture"))
        summarize_hits(r["full_function"],exact,lo,hi)
        if mode=="mixture":
            for k,vs in branches.items():
                summarize_hits(r["constituent_full_function"][k],[s==wanted for s in vs],lo,hi)
        else:
            feasible=(states[WARM]==wanted if mode in ("base","warm_anchor","warm_two") else
                len(wanted)<=1 if mode=="mutable_one" or (mode=="protected_two" and not a) else a in wanted if mode=="protected_two" else True)
            assert r["whole_function_feasible"]==feasible
            summarize_hits(r["full_ids"],[s==wanted for s in states],lo,hi)
            summarize_hits(r["at_least_one"],[bool(set(s)&set(wanted)) for s in states],lo,hi)
            for name,entry in (("U",U),("V",V)):
                term=r["terms"][name]
                assert term["true_in_phase"]==(entry in wanted)
                summarize_hits(term["present"],[entry in s for s in states],lo,hi)
                summarize_hits(term["absent"],[entry not in s for s in states],lo,hi)
            assert {int(i):v for i,v in r["serving_entry_histogram"].items()}==Counter(map(len,states[lo:hi]))
    mid=rec["phases"]["middle"]["full_function"]; fin=rec["phases"]["final"]["full_function"]
    same(rec["sequential"],dict(middle_reached=not mid["censored"],final_reached=not fin["censored"],
        both_phases=not mid["censored"] and not fin["censored"],censored=mid["censored"] or fin["censored"],
        reached_middle_last_issue=mid["last_issue"],first_final_after_middle=None if mid["censored"] else fin["first_global"],
        first_sustained_final_after_middle=None if mid["censored"] else fin["first_sustained_global"],
        final_full_at_end=fin["last_issue"],correct_entire_final=fin["all_phase"]))
    if set(truth[MID])=={U,V} and truth[FINAL,1]==0:
        keep=int(truth[FINAL,0]);before=tuple(sorted((U,V)));after=(keep,)
        ns=[t for t in range(FINAL,B) if all(ss[t-1]==before and ss[t]==after for ss in
                (branches.values() if mode=="mixture" else [states]))]
        assert rec["sequential"]["first_direct_retirement_global"]==(ns[0] if ns else None)
        if mode!="mixture":
            same(rec["sequential"],dict(retained_true_id=keep,retired_true_id=V if keep==U else U,
                 retained_every_final_issue=all(keep in s for s in states[FINAL:]),
                 retained_throughout_between_milestones=None if mid["censored"] or fin["censored"] else
                 all(keep in s for s in states[mid["first_global"]:fin["first_global"]+1])))


def measurable_changes(record,a,b,y,err):
    for per,span in PER.items():
        if per=="warm":continue
        x,z,yy=a[span].ravel(),b[span].ravel(),y[span].ravel(); delta=x-z
        d=record["changes"][per]
        same(d,dict(visits=len(yy),changed=int(np.count_nonzero(delta))))
        for k,val in (("signed_sum",delta.sum()),("absolute_sum",abs(delta).sum()),("maximum_absolute",max(abs(delta))),
                      ("mean_absolute",np.mean(abs(delta))),("mean_signed",delta.mean())):
            near(d[k],val,"probability_change",err)
        for t in prev.THRESHOLDS:
            direction=(x>=t).astype(int)-(z>=t).astype(int)
            down,_,up=np.bincount(direction+1,minlength=3)
            downp,_,upp=np.bincount(direction[yy==1]+1,minlength=3)
            same(d['actions'][f"{t:.2f}"],dict(up=up,down=down,up_event=upp,down_event=downp,
                    up_nonevent=up-upp,down_nonevent=down-downp))


def audit_edits(known,records,native_states,truth,cost):
    past=set(); vacancies=0
    for j,((t,before,after),record) in enumerate(zip(known,records,strict=True)):
        removed=set(before)-set(after); added=set(after)-set(before); wanted=set(truth[t])-{0}
        kind="replace" if removed and added else "insert" if added else "delete"
        r=next(iter(removed),None);add=next(iter(added),None)
        samepair=bool(r and add and CAT[r][:2]==CAT[add][:2])
        last=known[j+1][0] if j+1<len(known) else B
        refill=bool(kind=="insert" and vacancies)
        vacancies+=int(kind=="delete")-int(refill)
        same(record,dict(effective_issue_id=t,before=list(before),after=list(after),removed=sorted(removed),added=sorted(added),
            edit_kind=kind,same_pair_revision=samepair,same_pair_sign_reversal=samepair and np.sign(CAT[r][2])!=np.sign(CAT[add][2]),
            first_edit=j==0,refill=refill,reinstates_prior_entry=bool(added & past),old_full_correct=set(before)==wanted,new_full_correct=set(after)==wanted,
            same_cube_function=before==after,same_effective_panel_function=bool(np.allclose(cost.probability(t,before),cost.probability(t,after),atol=1e-14,rtol=0)),
            through_global=last-1,exposure_cases=(last-t)*N,remaining_valid=(B-t)*N))
        assert all(s==after for s in native_states[t:last])
        past.update(removed)


def padded(s):
    return tuple(s)+(0,)*(2-len(s))


def history_and_evidence(mode,arm,gate,tr,delay,arr,truth,cost,err):
    total=Counter()
    audit_edits(tr['edits'],arm['edits'],tr['states'],truth,cost)
    for f,g in zip(tr['ranks'],arm['rankings'],strict=True):
        same(g,dict(block_id=f['t'],history_block_ids=f['history'],history_valid_rows=len(f['history'])*N,
                    incumbent_state=list(f['inc']),winner_state=list(f['best']),strict=f['strict'],neighborhood_size=f['count']))
        for key in ('incumbent','winner'):
            for field in ('loss','rounded_loss'):
                near(g[key+'_'+field],f[key+'_'+field],'historical_'+field,err,1.1e-10 if field=='rounded_loss' else 2e-12)
        total['ranked_issues']+=1;total['ranked_candidate_states']+=f['count']
    total['installed_edits' if mode in GATED else 'immediate_edits']+=len(tr['edits'])
    if mode not in GATED:return total
    si=GATED.index(mode);ci=DELAYS.index(delay)
    assert np.array_equal(arr['pending_review_blocks'][ci,si],tr['pending'])
    assert np.array_equal(arr['nominee_ids'][ci,si],[(-1,-1) if s is None else padded(s) for s in tr['nom']])
    near(arr['shadow_probabilities'][ci,si],tr['shadow'],'challenger_probability',err,5e-14)
    same(gate,dict(no_install=not bool(tr['edits']),edits=arm['edits']))
    rankby={r['block_id']:r for r in arm['rankings']}
    terminal_qualified=0
    for f,g,d in zip(tr['reviews'],gate['reviews'],gate['decisions'],strict=True):
        t=f['block_id'];tail=t+delay>=B
        same(d,dict(block_id=t,incumbent_state=list(f['inc']),challenger_state=list(f['nom']),ranking=rankby[t]))
        same(g,dict(block_id=t,incumbent_state=list(f['inc']),challenger_state=list(f['nom']),qualified=f['qualified'],
            installed=f['installed'],effective_issue_id=f['effective'],valid_count=N,terminal=tail,
            release_before_issue=None if tail else t+delay,same_cube_function=f['inc']==f['nom'],
            numerically_equal_test_forecasts=bool(np.allclose(tr['p'][t],tr['shadow'][t],atol=1e-12,rtol=0)),numerically_tied_gain=abs(f['gain'])<=1e-12))
        for key,w in (('gain',f['gain']),('incumbent_loss',f['inc_loss']),('challenger_loss',f['nom_loss']),('threshold',math.log(10))):
            near(g[key],w,'prospective_'+key,err,2e-12)
        terminal_qualified+=int(tail and f['qualified']);total['fresh_reviews']+=1;total['terminal_reviews']+=int(tail)
    assert gate['terminal_qualified']==terminal_qualified
    total['qualified_terminal_reviews']=terminal_qualified
    return total


def compare(record,ps,pt,y,delta,err):
    measurable_changes(record,ps,pt,y,err)
    for i,(phase,span) in enumerate(PER.items()):
        if phase=='warm':continue
        n=y[span].size
        for j,(metric,normal) in enumerate((('loss','per_case'),('risk','risk_per_case'))):
            near(record[metric][phase],delta[i,j],'paired_'+metric,err,3e-8)
            near(record[normal][phase],delta[i,j]/n,'paired_'+normal,err)


def audit_commission(mode,arm,scheme,delay,err):
    a,b,original,residual,eligible=scheme
    rec=arm['commission']
    if mode=='base':
        assert rec is None
        return
    same(arm,dict(anchor_id=a))
    same(rec,dict(anchor_id=a,arrived_warm_block_ids=list(range(WARM-delay+1)),
                  pending_warm_block_ids=list(range(WARM-delay+1,WARM))))
    if 'original_scores_at_cut' in rec:near(rec['original_scores_at_cut'],original,'warm_scores',err,4e-10)
    if mode=='warm_two':
        same(rec,dict(selected_residual_id=b,eligible_residual_ids=eligible.tolist()))
        near(rec['residual_scores_at_cut'],residual[eligible],'warm_residual_scores',err,4e-10)


def verify(raw,law,row,arr,err):
    coords,x,z,mask,h,q,u,_=raw
    y,theta,truth,U,V=law_data(raw,law); cost=Losses(raw,y)
    targets=[tuple(sorted(int(i) for i in s if i)) for s in truth]
    p=arr['probabilities']; assert p.shape==(2,len(MODES),B,N) and np.all((p>0)&(p<1)) and arr['valid'].all()
    for key,g in (('labels',y),('bases',q),('feature_masks',mask),('true_entry_ids',truth)):
        assert np.array_equal(arr[key],g),key
    near(arr['true_probabilities'],theta,'true_probability',err,6e-15)
    same(row,dict(law=law,U=U,V=V,middle_truth=list(targets[MID]),final_truth=list(targets[FINAL]),
                  coordinates=dict(zip(('anchor','A','B','C','D'),coords))))
    rawbytes=np.column_stack((q.astype('>f8').view(np.uint8).reshape(-1,8),x.reshape(-1,J),y.ravel())).astype(np.uint8)
    for k,bb in (('input_sha256',rawbytes.tobytes()),('through_pre_sha256',rawbytes[:MID*N].tobytes()),
                 ('through_middle_sha256',rawbytes[:FINAL*N].tobytes()),('warm_sha256',rawbytes[:WARM*N].tobytes()),
                 ('features_base_sha256',x.tobytes()+q.astype('>f8').tobytes())):
        assert row[k]==hashlib.sha256(bb).hexdigest()
    entropy=-(theta*np.log(theta)+(1-theta)*np.log1p(-theta))
    losses=np.zeros((len(DELAYS),len(MODES),len(PER),2));counts=Counter()
    for per,span in PER.items():
        if per!='warm':near(row['bayes_entropy'][per],entropy[span].sum(),'entropy',err)
    for ci,delay in enumerate(DELAYS):
        group=row['clocks'][str(delay)];commission=cost.commissioning(delay);A=commission[0]
        same(group,dict(anchor_id=A))
        native={m:replay(cost,y,m,delay,commission) for m in MODES if m!='mixture'}
        branches=('protected_two','mutable_one')
        bstates={m:native[m]['states'] for m in branches}
        mx,=np.flatnonzero(np.asarray(MODES)=='mixture')
        native['mixture']=dict(p=.5*(native[branches[0]]['p']+native[branches[1]]['p']),states=None,
            sizes=native[branches[0]]['sizes']+native[branches[1]]['sizes'])
        for j,m in enumerate(branches):
            k=MODES.index(m)
            assert np.array_equal(p[ci,k],arr['mixture_components'][ci,j])
            assert np.array_equal(arr['active_ids'][ci,k],arr['mixture_component_states'][ci,j])
        assert np.array_equal(p[ci,mx],np.mean(arr['mixture_components'][ci],axis=0))
        for k,m in enumerate(MODES):
            tr=native[m];arm=group['policies'][m];served=p[ci,k];ss=tr['states']
            near(served,tr['p'],'served_'+m,err,6e-14)
            assert arm['forecast_sha256']==hashlib.sha256(served.astype('>f8').tobytes()).hexdigest()
            assert np.array_equal(arr['neighbor_counts'][ci,k],tr['sizes'])
            anchor_col=np.full(B,-1)
            if m!='base':anchor_col[WARM:]=A
            assert np.array_equal(arr['anchor_ids'][ci,k],anchor_col),(m,'anchor_ids')
            audit_commission(m,arm,commission,delay,err)
            work_tables(arm,m,tr,delay,A,group['policies'])
            expected_calendar=[[t,t+delay if t+delay<B else None,int(t+delay>=B),N] for t in range(B)]
            same(arm,dict(releases=expected_calendar,terminal_originals=list(range(B-delay,B))))
            if m=='mixture':
                active=np.zeros((B,2),int);active[WARM:]=-1
                coefs=np.zeros((B,2));coefs[WARM:]=np.nan
                full=[all(bstates[m0][t]==target for m0 in branches) for t,target in enumerate(targets)]
                for branch in branches:
                    bb=group['policies'][branch]
                    same(arm['component_receipt_hashes'][branch],dict(rank_sha256=bb['ranking_sha256'],review_sha256=bb['review_sha256']))
            else:
                active=[padded(s) for s in ss]
                coefs=[[sum(CAT[e][2] for e in s if CAT[e][:2]==CAT[v][:2]) for v in (U,V)] for s in ss]
                full=[s==target for s,target in zip(ss,targets,strict=True)]
                counts.update(history_and_evidence(m,arm,group['search'].get(m),tr,delay,arr,truth,cost,err))
            assert np.array_equal(arr['active_ids'][ci,k],active)
            near(arr['pair_coefficients'][ci,k],coefs,'signed_coefficients',err,0.)
            assert np.array_equal(arr['function_match'][ci,k],full)
            structure(m,arm['discovery'],ss,full,truth,U,V,A,bstates)
            observed=-np.log(np.where(y,served,1-served))
            er=-(theta*np.log(served)+(1-theta)*np.log1p(-served))
            near(arr['expected_losses'][ci,k],er,'casewise_expected_loss',err,9e-15)
            for j,(per,span) in enumerate(PER.items()):
                n=y[span].size;L,R=math.fsum(observed[span].ravel()),math.fsum(er[span].ravel())
                losses[ci,k,j]=[L,R]
                for metric,value in (('loss',L),('per_case',L/n),('risk',R),('risk_per_case',R/n),('excess_risk',R-entropy[span].sum())):
                    near(arm[metric][per],value,'absolute_'+metric,err,3e-8)
                for th in prev.THRESHOLDS:
                    assert arm['alarms'][per][f'{th:.2f}']==prev.actions(served[span].ravel(),y[span].ravel(),th)
        assert len(group['contrasts'])==len(MODES)*(len(MODES)-1)//2
        for name,record in group['contrasts'].items():
            a,b=map(MODES.index,name.split('_minus_'))
            compare(record,p[ci,a],p[ci,b],y,losses[ci,a]-losses[ci,b],err)
    diff=losses[0]-losses[1]
    for k,m in enumerate(MODES):
        compare(row['delay_two_minus_one'][m],p[0,k],p[1,k],y,diff[k],err)
    interaction=diff[MODES.index('mutable_two')]-diff[MODES.index('protected_two')]
    for pi,per in enumerate(PER):
        if per=='warm':continue
        for j,metric in enumerate(('loss','risk')):
            near(row['delay_by_primary_policy'][metric][per],interaction[pi,j],'interaction',err,3e-8)
    return losses,counts


def work_tables(arm,mode,tr,delay,A,branches):
    ww=arm['work']
    if mode=='mixture':
        for phase,count in (('warm',WARM),('scored',B-WARM)):
            same(ww['mixture_'+phase],dict(issue_blocks=count,issued_rows=count*N,mixture_additions=count*N,mixture_multiplications=count*N))
            for field in ww[phase]:
                assert ww[phase][field]==sum(branches[b]['work'][phase][field] for b in ('protected_two','mutable_one'))
        return
    same(ww,dict(next_issue_id=B,next_release_id=B,pending_blocks=[],pending_rows=0,pending_review_block=None,terminal=True))
    for phase,count in (('warm',WARM),('scored',B-WARM)):
        same(ww[phase],dict(issue_blocks=count,release_blocks=count,issued_rows=count*N,released_rows=count*N,
                             valid_rows=count*N,terminal_releases=delay if phase=='scored' else 0,missing_rows=0))
    if mode not in EDIT:return
    size=4*N*(8+J+1)
    same(ww,dict(history_block_ids=list(range(B-4,B)),history_numeric_bytes=size,peak_history_numeric_bytes=size))
    nw=ww['scored'];rank=tr['ranks'];rs=tr['reviews']
    nr=len(rank); states=sum(int(r['count']) for r in rank); row_reads=nr*4*N
    same(nw,dict(neighborhood_searches=nr,neighborhood_states=states,neighborhood_state_valid_rows=4*N*states,
        historical_pair_products=J*(J-1)//2*row_reads,window_reread_rows=row_reads,window_reread_blocks=4*nr,
        window_reread_valid_rows=row_reads,window_reread_bytes=nr*size,nominations=len(rs),reviews=len(rs),
        zero_valid_reviews=0,review_loss_rows=2*len(rs)*N,qualified_reviews=sum(r['qualified'] for r in rs),
        terminal_qualified_uninstalled=sum(r['qualified'] and not r['installed'] for r in rs),installations=sum(r['installed'] for r in rs),
        immediate_edits=len(tr['edits']) if mode=='immediate' else 0,shadow_rows=N*len(rs),
        trial_model_products=N*sum(len(r['nom']) for r in rs),served_model_products=N*sum(map(len,tr['states'][WARM:]))))
    groups=0
    for r in rank:
        before=r['inc'];lock=A if mode=='protected_two' else 0
        capacity=1 if mode=='mutable_one' or mode=='protected_two' and not lock else 2
        groups+=int(len(before)<capacity)+sum(int(i!=lock) for i in before)
    same(nw,dict(historical_remainder_groups=groups,historical_base_losses=4*N*groups,
            historical_offset_losses=16*N*groups,historical_contraction_terms=2*4*N*(J*(J-1)//2)*groups,group_candidates_computed=E*groups))
    for phase,added,evicted in (('warm',WARM,WARM-4),('scored',B-WARM,B-WARM)):
        w=ww[phase];same(w,dict(window_appended_blocks=added,window_appended_rows=added*N,window_appended_bytes=added*size//4,
                 window_evicted_blocks=evicted,window_evicted_rows=evicted*N,window_evicted_bytes=evicted*size//4))


def censored(record,values):
    observed=[v for v in values if v is not None]
    same(record,dict(observed=len(observed),censored=len(values)-len(observed),minimum=min(observed,default=None),
                maximum=max(observed,default=None),median_observed=float(np.median(observed)) if observed else None))


def aggregation_hits(record,rows):
    for field,val in record.items():
        values=[r[field] for r in rows]
        if isinstance(val,dict):censored(val,values)
        else:assert val==sum(values)


def aggregate(group,loss,err):
    sr=group['summary']; rows=group['seeds']
    def intervals(rec,x):
        for i,(phase,span) in enumerate(PER.items()):
            if phase=='warm':continue
            for j,metric in enumerate(('loss','risk')):
                pr.summary(rec[phase][metric],x[:,i,j],err)
                pr.summary(rec[phase][('per_case','risk_per_case')[j]],x[:,i,j]/((span.indices(B)[1]-span.indices(B)[0])*N),err)
    for ci,delay in enumerate(DELAYS):
        c=sr['clocks'][str(delay)];hh=[r['clocks'][str(delay)] for r in rows]
        for k,m in enumerate(MODES):
            ar=c['policies'][m];aa=[r['policies'][m] for r in hh]
            for i,phase in enumerate(PER):
                for j,metric in enumerate(('loss','risk')):
                    pr.summary(ar[metric][phase],loss[:,ci,k,i,j],err)
                for t in prev.THRESHOLDS:
                    th=f'{t:.2f}'
                    assert Counter(ar['alarms'][phase][th])==sum((Counter(z['alarms'][phase][th]) for z in aa),Counter())
            if m not in ('base','mixture'):assert ar['matching_warm_anchor']==sum(z['anchor_id']==r['U'] for z,r in zip(aa,rows,strict=True))
            for phase,p in ar['phases'].items():
                ds=[a['discovery']['phases'][phase] for a in aa]
                aggregation_hits(p['full_function'],[d['full_function'] for d in ds])
                if m!='mixture':
                    for key in ('at_least_one','full_ids'):aggregation_hits(p[key],[d[key] for d in ds])
                    assert p['whole_function_feasible']==sum(d['whole_function_feasible'] for d in ds)
                    for role in ('U','V'):
                        for state in ('present','absent'):aggregation_hits(p['terms'][role][state],[d['terms'][role][state] for d in ds])
                else:
                    for b,v in p['components'].items():aggregation_hits(v,[d['constituent_full_function'][b] for d in ds])
            ds=[a['discovery']['sequential'] for a in aa]
            for key,z in ar['sequential'].items():
                native='first_direct_retirement_global' if key=='direct_retirement' else key
                if isinstance(z,dict):censored(z,[r[native] for r in ds])
                else:assert z==sum(r[native] for r in ds)
            if m in EDIT:
                audits=c['search'][m];ev=[e for a in aa for e in a['edits']];rs=[e for a in aa for e in a['rankings']]
                same(audits,dict(edits=len(ev),no_edits=sum(not a['edits'] for a in aa),rank_scans=len(rs),
                                 sum_neighbor_states=sum(r['neighborhood_size'] for r in rs),sum_reread_history_valid=sum(r['history_valid_rows'] for r in rs),
                                 actions=dict(Counter(e['edit_kind'] for e in ev)),refills=sum(e['refill'] for e in ev),
                                 same_pair_revision=sum(e['same_pair_revision'] for e in ev),same_pair_sign_reversal=sum(e['same_pair_sign_reversal'] for e in ev)))
                if m in GATED:
                    events=[e for r in hh for e in r['search'][m]['reviews']]
                    same(audits,dict(openings=len(events),terminal_reviews=sum(e['terminal'] for e in events),
                              terminal_qualified=sum(e['qualified'] and e['terminal'] for e in events),
                              **{kk:sum(e[kk] for e in events) for kk in ('same_cube_function','numerically_equal_test_forecasts','numerically_tied_gain')}))
        for name,rec in c['contrasts'].items():
            a,b=map(MODES.index,name.split('_minus_'));intervals(rec,loss[:,ci,a]-loss[:,ci,b])
    diff=loss[:,0]-loss[:,1]
    for k,m in enumerate(MODES):intervals(sr['delay_two_minus_one'][m],diff[:,k])
    for j,metric in enumerate(('loss','risk')):
        for i,phase in enumerate(PER):
            if phase!='warm':pr.summary(sr['delay_by_primary_policy'][metric][phase],diff[:,-1,i,j]-diff[:,-2,i,j],err)


class GroupFile:
    """Read one law at a time from the producer's compact JSON, keeping allocation bounded."""
    def __init__(self,path):
        import mmap
        self.file=path.open('rb');self.data=mmap.mmap(self.file.fileno(),0,access=mmap.ACCESS_READ)
        marker=b'"conditions":{';first=self.data.find(marker);assert first>0
        tail=self.data.rfind(b'},"ledgers":');assert tail>first
        self.head=json.loads(self.data[:first]+b'"conditions":{}'+self.data[tail+1:])
        self.bounds={}
        end=tail
        for name in reversed(LAWS):
            token=json.dumps(name).encode()+b':{"seeds":'
            off=self.data.rfind(token,first,end);assert off>first,name
            self.bounds[name]=(off+len(json.dumps(name))+1,end)
            end=off-1
    def get(self,name):
        a,b=self.bounds[name];return json.loads(self.data[a:b])
    def close(self):
        self.data.close(); self.file.close()


def main():
    lock=json.loads((HERE/'freeze.json').read_text())
    freeze='9678cfa64c5c2dc043f1ff95cb8f070a2f23ccd0fdbf6f7fe7e21d2cb04e6388'
    assert digest(HERE/'freeze.json')==freeze
    for source,value in lock['sha256'].items():assert digest(ROOT/source)==value,source
    packed=GroupFile(OUT/'controlled.json')
    totals=Counter();errors=Counter()
    try:
        data=packed.head
        same(data,dict(freeze_sha256=freeze,policies=list(MODES),search_policies=list(GATED),delays=list(DELAYS),laws=list(LAWS),seeds=list(SEEDS),
               entries=[list(x) if x else None for x in CAT],width=J,warm_blocks=WARM,scored_blocks=B-WARM,block_rows=N,
               primary='add_retire_old/delay 2/mutable_two_minus_protected_two'))
        assert set(data['ledgers'])=={l+'.npz' for l in LAWS}
        for law in LAWS:
            name=law+'.npz';archive=OUT/name
            assert digest(archive)==data['ledgers'][name]
            group=packed.get(law);values=[]
            with np.load(archive,allow_pickle=False) as f:
                assert set(f.files)=={f'seed_{s}_{field}' for s in SEEDS for field in data['fields']}
                for i,seed in enumerate(SEEDS):
                    row=group['seeds'][i];assert (row['seed'],row['law'])==(seed,law)
                    aa={field:f[f'seed_{seed}_{field}'] for field in data['fields']}
                    ss,cc=verify(pr.raw(seed),law,row,aa,errors);values.append(ss);totals.update(cc)
                    if (i+1)%6==0:print(f'{law} {i+1}/{len(SEEDS)} independently checked',flush=True)
            aggregate(group,np.asarray(values),errors)
            del group
    finally:
        packed.close()
    n=len(SEEDS)*len(LAWS); clocks=n*len(DELAYS); paths=clocks*len(MODES)
    sources=(HERE/'check_ledgers.py',HELPER,pr.HELPER,prev.HELPER)
    receipt=dict(status='PASS',freeze_sha256=freeze,controlled_sha256=digest(OUT/'controlled.json'),ledger_sha256=data['ledgers'],
                 verifier_sources={str(path.relative_to(ROOT)):digest(path) for path in sources},streams=n,clock_streams=clocks,
                 policy_paths=paths,issued_probabilities=paths*B*N,scored_probabilities=paths*(B-WARM)*N,
                 recomputed_casewise_expected_losses=paths*B*N,mixture_constituent_probabilities=2*clocks*B*N,
                 reconstructed_policy_release_receipts=paths*B,search_schedules=clocks*len(GATED),operations=totals,
                 threshold_phase_tables=paths*len(PER)*len(prev.THRESHOLDS),maximum_absolute_errors=errors)
    (HERE/'ledger_verification.json').write_text(json.dumps(receipt,indent=2,allow_nan=False)+'\n')
    print('PASS',totals)


if __name__=='__main__':main()
