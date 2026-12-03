"""Independent probability-space replay of the two-stage warm cut and every scored panel."""
from collections import Counter
from contextlib import ExitStack
import hashlib
import importlib.util
import json
import math
from pathlib import Path

import numpy as np

HERE=Path(__file__).resolve().parent
ROOT=HERE.parents[3]; OUT=HERE/"results"
HELPER=HERE.parents[1]/"round_12/prototype/check_ledgers.py"
spec=importlib.util.spec_from_file_location("independent_prior",HELPER)
pr=importlib.util.module_from_spec(spec); spec.loader.exec_module(pr)
prev=pr.prev; near,same,digest=pr.near,pr.same,pr.digest
J,WARM,B,N,ON=12,24,216,64,56
SEEDS=tuple(range(91300,91324))
LAWS=("add_cd","replace_cd","reverse_ab","remove_ab","stationary")
MODES=("base","warm_anchor","warm_two","immediate","bank","single","protected")
GATED=("single","protected"); DELAYS=(2,1)
ENTRIES=pr.ENTRIES; E=len(ENTRIES)
PERIODS={"all":slice(WARM,None),"pre":slice(WARM,ON),"post":slice(ON,None),"warm":slice(None,WARM)}


def winner(scores,ids):
    return int(ids[np.argmax(np.round(scores[ids],12))])


def input_law(raw,law):
    (anchor,a,b,c,d),x,z,mask,eta,q,u,_=raw
    ab=z[:,:,a]*z[:,:,b]; cd=z[:,:,c]*z[:,:,d]
    target=eta+ab
    if law=="add_cd": target[ON:]-=cd[ON:]
    elif law=="replace_cd": target[ON:]=eta[ON:]-cd[ON:]
    elif law=="reverse_ab": target[ON:]-=2*ab[ON:]
    elif law=="remove_ab": target[ON:]-=ab[ON:]
    p=1/(1+np.exp(-target))
    return (u<p).astype(np.uint8),p


def plan(raw,y,delay):
    ids,x,z,mask,eta,q,u,basepred=raw
    costs=-np.log(np.where(y[:,None,:],basepred,1-basepred)).sum(axis=2)
    rawscore=np.zeros(E)
    arrived=list(range(WARM-delay+1))
    for t in arrived:
        rawscore=pr.RHO*rawscore+costs[t,0]-costs[t]
    anchor=winner(rawscore,np.arange(E))
    # Compose odds multipliers directly, preserving all legal original IDs.
    A=basepred[:,anchor]
    anchored=np.empty_like(basepred)
    anchored[:,0]=A
    for idx,(i,j,d) in enumerate(ENTRIES[1:],1):
        anchored[:,idx]=A/(A+(1-A)*np.exp(-d*z[:,:,i]*z[:,:,j]))
    legal=np.array([k for k,e in enumerate(ENTRIES) if not anchor or e is None or e[:2]!=ENTRIES[anchor][:2]])
    acost=-np.log(np.where(y[:,None,:],anchored,1-anchored)).sum(axis=2)
    prior=np.zeros(E)
    if len(legal)==1:
        prior[0]=1.
    else:
        prior[legal[1:]]=.5/(len(legal)-1); prior[0]=.5
    weights=prior.copy(); residual=np.zeros(E)
    for t in arrived:
        residual=pr.RHO*residual+acost[t,0]-acost[t]
        mass=weights[legal]*np.exp(-acost[t,legal]/N)
        weights[legal]=.95*mass/mass.sum()+.05*prior[legal]
    return dict(anchor=anchor,legal=legal,acost=acost,orig=costs,res=residual,raw=rawscore,
                prior=prior,w=weights,basepred=basepred,anchored=anchored,q=q)


def reconstruct(mode,delay,plan):
    a=plan["anchor"]; legal=plan["legal"]; total=np.arange(E)
    alpha=plan["w"].copy()
    residual=plan["res"].copy(); raw=plan["raw"].copy()
    base=plan["basepred"]; anchored=plan["anchored"]
    real=plan["acost"]; orig=plan["orig"]
    occ=np.full(B,-1,np.int16); pools=np.full(B,-1,np.int16); nominees=pools.copy(); pending=pools.copy()
    issued=plan["q"].copy(); sh=np.full_like(issued,np.nan)
    bank=np.zeros((B,E))
    resident=a if mode=="single" else winner(residual,legal) if mode=="warm_two" else 0
    waiting=None; reviews=[]; decisions=[]; ready=[]
    for t in range(WARM,B+delay):
        terminal=t>=B
        s=t-delay
        if t>WARM:
            if waiting==s:
                old=int(occ[s]); new=int(nominees[s]); scores=real if mode=="protected" else orig
                gain=float(scores[s,old]-scores[s,new]); qualifies=gain>=math.log(10); installed=qualifies and not terminal
                event=dict(block_id=s,incumbent_id=old,nominee_id=new,valid_count=N,incumbent_loss=float(scores[s,old]),
                    nominee_loss=float(scores[s,new]),gain=gain,threshold=math.log(10),qualified=qualifies,installed=installed,
                    effective_issue_id=t if installed else None,action=("fill" if old==0 else "delete" if new==0 else "swap") if installed else None)
                reviews.append(event); waiting=None
                if installed: resident=new
            if mode=="single":
                raw=pr.RHO*raw+orig[s,0]-orig[s]
            elif mode in ("protected","immediate"):
                residual=pr.RHO*residual+real[s,0]-real[s]
            elif mode=="bank":
                mass=alpha[legal]*np.exp(-real[s,legal]/N)
                alpha[legal]=.95*mass/mass.sum()+.05*plan["prior"][legal]
        if terminal: continue
        if mode=="immediate":
            resident=winner(residual,legal)
        if mode in GATED and waiting is None:
            ready.append(t)
            score=raw if mode=="single" else residual
            challenger=winner(score,total if mode=="single" else legal)
            if np.round(score[challenger],12)>np.round(score[resident],12):
                waiting=t
                nominees[t]=challenger
                sh[t]=(base if mode=="single" else anchored)[t,challenger]
                decisions.append(dict(block_id=t,incumbent_id=resident,nominee_id=challenger,
                     incumbent_score=float(np.round(score[resident],12)),nominee_score=float(np.round(score[challenger],12))))
        if waiting is not None: pending[t]=waiting
        occ[t]=resident
        if mode=="bank":
            bank[t]=alpha
            issued[t]=alpha[legal]@anchored[t,legal]
        elif mode=="single": issued[t]=base[t,resident]
        elif mode!="base": issued[t]=anchored[t,resident]
    return dict(p=issued,sh=sh,nom=nominees,pen=pending,occ=occ,bank=bank,events=reviews,decisions=decisions,ready=ready)


def active_slots(mode,anchor,resident):
    if mode=="base": return []
    if mode=="warm_anchor": return [anchor] if anchor else []
    if mode=="single": return [resident] if resident else []
    return [idx for idx in (anchor,resident) if idx]


def expected_geometry(mode,anchor,trial,edges):
    occ=trial["occ"].copy(); occ[:WARM]=0
    acol=np.full(B,-1,dtype=int)
    rcol=acol.copy()
    active=np.zeros((B,2),dtype=int); coeff=np.zeros((B,2))
    if mode!="base": acol[WARM:]=anchor
    if mode in ("protected","warm_two","immediate"): rcol[WARM:]=occ[WARM:]
    if mode=="bank":
        occ[WARM:]=-1;active[WARM:]=-1;coeff[WARM:]=np.nan
    else:
        for t in range(WARM,B):
            ids=active_slots(mode,anchor,int(occ[t]))
            active[t,:len(ids)]=ids
            for sid in ids:
                i,j,d=ENTRIES[sid]
                for k,edge in enumerate(edges):
                    if (i,j)==edge: coeff[t,k]+=d
        if mode=="warm_anchor": occ[WARM:]=anchor
    return acol,occ,rcol,active,coeff


def discovery(rec,mode,anchor,active,truth,valid):
    required=set(truth[ON])-{0}; old=int(truth[0,0])
    same(rec,dict(discrete_state_applicable=mode!="bank",post_truth_ids=sorted(required)))
    if mode=="bank": return
    sets=[set(v)-{0} for v in active]
    possible=(sets[WARM]==required if mode in ("base","warm_two","warm_anchor") else
              len(required)<=1 if mode=="single" or anchor==0 else anchor in required and len(required-{anchor})<=1)
    same(rec,dict(commissioned_architecture_can_match_full=possible,
        post_foreign_term_blocks=sum(bool(s-required) for s in sets[ON:]),
        post_missing_true_term_blocks=sum(bool(required-s) for s in sets[ON:])))
    def check(record,hit,lo,hi):
        seen=[t for t in range(lo,hi) if hit[t]]
        first=seen[0] if seen else None
        same(record,dict(first_global=first,delay_blocks=first-lo if seen else None,attained=bool(seen),censored=not seen,
            censor_global=None if seen else hi-1,correct_at_first_issue=hit[lo],
            carried_from_preceding=bool(hit[lo] and hit[lo-1]),serving_blocks=len(seen),
            denominator_blocks=hi-lo,serving_cases=len(seen)*N,denominator_valid=(hi-lo)*N))
    for idx in required:
        check(rec["post_components"][str(idx)],[idx in s for s in sets],ON,B)
    check(rec["post_full"],[s==required for s in sets],ON,B)
    check(rec["pre_full"],[s=={old} for s in sets],WARM,ON)
    check(rec["post_warm_positive_ab"],[old in s for s in sets],ON,B)
    for name,span in (("pre_active_histogram",slice(WARM,ON)),("post_active_histogram",slice(ON,None))):
        assert {int(k):v for k,v in rec[name].items()}==Counter(map(len,sets[span]))


def reviews(mode,rep,trial,scheme,delay,truth,err):
    A=scheme["anchor"]; p=scheme["basepred" if mode=="single" else "anchored"]
    actual=[e for e in trial["events"] if e["installed"]]; summary=Counter()
    for observed,r in zip(rep["decisions"],trial["decisions"],strict=True):
        pr.numbers(observed,dict(**r,anchor_id=A,pending_review_block=r["block_id"],
                   served_ids=active_slots(mode,A,r["incumbent_id"])),err)
    for e,me,n in zip(trial["events"],rep["reviews"],trial["decisions"],strict=True):
        t=e["block_id"]; old=e["incumbent_id"]; new=e["nominee_id"]
        x=set(active_slots(mode,A,old)); y=set(active_slots(mode,A,new))
        terminal=t+delay>=B
        pr.numbers(me,dict(**e,anchor_id=A,incumbent_score=n["incumbent_score"],nominee_score=n["nominee_score"],
            incumbent_served_ids=active_slots(mode,A,old),nominee_served_ids=active_slots(mode,A,new),
            terminal=terminal,release_before_issue=None if terminal else t+delay),err)
        # Both alternatives share the same prefix. Distinct polynomial entries on this
        # full cube determine distinct functions; check aliasing separately on the panel.
        same(me,dict(same_cube_function=x==y,
            same_test_panel_function=np.allclose(p[t,old],p[t,new],rtol=0,atol=1e-14),
            numerically_equal_test_forecasts=np.allclose(p[t,old],p[t,new],rtol=0,atol=1e-12),
            numerically_tied_gain=abs(e["gain"])<=1e-12))
        summary["qualified"]+=e["qualified"]
        summary["terminal_reviews"]+=terminal
        summary["terminal_qualified"]+=terminal and e["qualified"]
        for k,src in (("same_function_reviews","same_cube_function"),("same_panel_reviews","same_test_panel_function"),
                      ("numeric_tie_reviews","numerically_tied_gain")):
            summary[k]+=me[src]
        if not e["installed"]: continue
        ix=actual.index(e); b=e["effective_issue_id"]
        end=actual[ix+1]["effective_issue_id"] if ix+1<len(actual) else B
        truth_now=set(truth[b])-{0}
        nx,ny=len(x^truth_now),len(y^truth_now)
        same(me,dict(pre_onset=b<ON,through_global=end-1,served_exposure_blocks=end-b,
            served_valid_cases=(end-b)*N,remaining_valid_cases=(B-b)*N,old_full_match=x==truth_now,new_full_match=y==truth_now,
            wrong_install=y!=truth_now,spurious_entries=sorted(y-truth_now),missing_true_entries=sorted(truth_now-y),
            old_symmetric_difference=nx,new_symmetric_difference=ny,improves_structure=ny<nx,worsens_structure=ny>nx,
            same_effective_panel_function=np.allclose(p[b,old],p[b,new],rtol=0,atol=1e-14),
            numerically_equal_effective_forecasts=np.allclose(p[b,old],p[b,new],rtol=0,atol=1e-12)))
        summary[{"fill":"fills","swap":"swaps","delete":"deletions"}[e["action"]]]+=1
        for key,src in (("wrong_installs","wrong_install"),("improving_edits","improves_structure"),
             ("worsening_edits","worsens_structure"),("same_function_edits","same_cube_function"),
             ("same_panel_edits","same_effective_panel_function"),("numerically_tied_edits","numerically_equal_effective_forecasts")):
            summary[key]+=me[src]
    summary.update(dict(opened=len(trial["events"]),installed=len(actual),no_edit=not actual))
    for k,v in rep["summary"].items(): assert v==summary[k],(k,v,summary[k])
    return summary


def work(mode,row,scheme,trial,delay,err):
    A,legal=scheme["anchor"],scheme["legal"]
    reread=mode in ("warm_two","immediate","bank","protected")
    arrived=WARM-delay+1
    w=row["work"]; cut=w["cut_work"]; nlegal=len(legal)
    same(w,dict(next_issue_id=B,next_release_id=B,pending_blocks=[],pending_rows=0,
         peak_pending_blocks=delay,peak_pending_rows=N*delay,terminal=True))
    c=row["commission"]
    if mode=="base":
        assert c is None
    else:
        same(c,dict(anchor_id=A,eligible_residual_ids=legal.tolist(),arrived_warm_block_ids=list(range(arrived)),
                    pending_warm_block_ids=list(range(arrived,WARM)),arrived_warm_valid_rows=N*arrived,
                    selected_residual_id=winner(scheme["res"],legal) if mode=="warm_two" else None))
        near(c["original_scores_at_cut"],scheme["raw"],"commission_original_scores",err,3e-10)
        if mode in ("warm_two","immediate","protected"):
            near(c["residual_scores_at_cut"],scheme["res"][legal],"commission_residual_scores",err,3e-10)
        else: assert c["residual_scores_at_cut"] is None
        if mode=="bank":
            near(c["bank_weights_at_cut"],scheme["w"][legal],"commission_bank_weights",err,4e-14)
        else: assert c["bank_weights_at_cut"] is None
    same(cut,dict(archive_reread_blocks=arrived*int(reread),archive_reread_rows=N*arrived*int(reread),
        archive_reread_valid=N*arrived*int(reread),original_ranking_entries=E*int(mode!="base"),
        excluded_original_ids=(E-nlegal)*int(mode!="base")))
    same(w["warm"],dict(issue_blocks=WARM,issued_rows=WARM*N,release_blocks=WARM,released_rows=WARM*N,valid_rows=WARM*N,
        warm_archive_blocks_added=arrived*int(reread),late_warm_assimilations=(delay-1)*int(mode in ("single","protected","immediate","bank"))))
    rr=trial["events"]; installed=[e for e in rr if e["installed"]]
    same(w["scored"],dict(issue_blocks=B-WARM,issued_rows=(B-WARM)*N,release_blocks=B-WARM,released_rows=(B-WARM)*N,
        valid_rows=(B-WARM)*N,terminal_releases=delay,reviews=len(rr),nominations=len(rr),installations=len(installed),
        qualified_reviews=sum(e["qualified"] for e in rr)))
    for t,receipt in enumerate(row["releases"]):
        same(receipt,dict(block_id=t,terminal=t+delay>=B,release_before_issue=t+delay if t+delay<B else None,row_count=N,
                          valid_count=N,reviewed=trial["nom"][t]>=0))
    for key,ids in (("initial_work",[]),("cut_before_issue_work",list(range(arrived,WARM))),
                    ("cut_after_issue_work",list(range(arrived,WARM+1))),("before_terminal_work",list(range(B-delay,B)))):
        same(row[key],dict(pending_blocks=ids,pending_rows=N*len(ids)))
    same(row["terminal"],dict(block_ids=list(range(B-delay,B)),valid=delay*N,installs=0,
         reviews=sum(e["block_id"]+delay>=B for e in rr),qualified=sum(e["qualified"] and e["block_id"]+delay>=B for e in rr)))


def verify(raw,law,row,arr,err):
    coords,x,z,mask,eta,q,u,pp=raw
    y,theta=input_law(raw,law)
    p=arr["probabilities"]; valid=arr["valid"]
    assert p.shape==(2,len(MODES),B,N) and valid.all() and np.all((p>0)&(p<1))
    assert np.array_equal(q,arr["bases"]) and np.array_equal(mask,arr["feature_masks"]) and np.array_equal(y,arr["labels"])
    near(theta,arr["true_probabilities"],"true_probability",err,1e-14)
    record=np.column_stack((q.astype(">f8").view(np.uint8).reshape(-1,8),x.reshape(-1,J),y.ravel())).astype(np.uint8)
    for key,bytes_ in (("input_sha256",record.tobytes()),("warm_sha256",record[:WARM*N].tobytes()),
                       ("through_pre_sha256",record[:ON*N].tobytes()),("features_base_sha256",x.tobytes()+q.astype(">f8").tobytes())):
        assert row[key]==hashlib.sha256(bytes_).hexdigest()
    edges=[tuple(sorted(coords[1:3])),tuple(sorted(coords[3:5]))]
    old=ENTRIES.index((*edges[0],1.)); cd=ENTRIES.index((*edges[1],-1.)); neg=ENTRIES.index((*edges[0],-1.))
    truth=np.zeros((B,2),dtype=int);truth[:ON,0]=old
    truth[ON:]={"add_cd":[old,cd],"replace_cd":[cd,0],"reverse_ab":[neg,0],"remove_ab":[0,0],"stationary":[old,0]}[law]
    assert np.array_equal(truth,arr["true_entry_ids"])
    required=set(truth[ON])-{0}
    same(row,dict(coordinates=dict(zip(("anchor","A","B","C","D"),coords)),old_entry=old,post_true_entries=sorted(required)))
    entropy=-(theta*np.log(theta)+(1-theta)*np.log1p(-theta))
    losses=np.zeros((2,len(MODES),4,2)); counts=Counter()
    for i,(per,span) in enumerate(PERIODS.items()):
        near(row["bayes_entropy"][per],entropy[span].sum(),"entropy",err)
    for ci,delay in enumerate(DELAYS):
        g=row["clocks"][str(delay)]
        s=plan(raw,y,delay); A=s["anchor"]; assert g["anchor_id"]==A
        for k,m in enumerate(MODES):
            r=reconstruct(m,delay,s)
            arm=g["policies"][m]; served=p[ci,k]
            near(served,r["p"],"issued_"+m,err,5e-13)
            assert arm["forecast_sha256"]==hashlib.sha256(served.astype(">f8").tobytes()).hexdigest()
            risk=-(theta*np.log(served)+(1-theta)*np.log1p(-served))
            near(arr["expected_losses"][ci,k],risk,"expected_loss",err,3e-14)
            cols=expected_geometry(m,A,r,edges)
            for key,val in zip(("anchor_ids","occupant_ids","residual_ids","active_ids"),cols[:4],strict=True):
                assert np.array_equal(arr[key][ci,k],val),(m,key)
            near(arr["pair_coefficients"][ci,k],cols[-1],"effective_coefficients",err,0.)
            if m=="bank":
                assert np.isnan(arr["bank_weights"][ci,:WARM]).all()
                near(arr["bank_weights"][ci,WARM:],r["bank"][WARM:],"bank_weight",err,6e-13)
            if m in GATED:
                j=GATED.index(m)
                assert np.array_equal(arr["nominee_ids"][ci,j],r["nom"])
                assert np.array_equal(arr["pending_review_blocks"][ci,j],r["pen"])
                near(arr["shadow_probabilities"][ci,j],r["sh"],"shadow",err,2e-14)
                counts.update(reviews(m,g["search"][m],r,s,delay,truth,err))
            work(m,arm,s,r,delay,err)
            discovery(arm["discovery"],m,A,cols[3],truth,valid)
            native=-np.log(np.where(y,served,1-served))
            for ix,(per,span) in enumerate(PERIODS.items()):
                L=math.fsum(native[span].ravel()); R=math.fsum(risk[span].ravel())
                nc=valid[span].size
                losses[ci,k,ix]=[L,R]
                for metric,value in (("loss",L),("risk",R),("per_case",L/nc),("risk_per_case",R/nc),("excess_risk",R-entropy[span].sum())):
                    near(arm[metric][per],value,"absolute_"+metric,err)
                for th in prev.THRESHOLDS:
                    assert arm["alarms"][per][f"{th:.2f}"]==prev.actions(served[span].ravel(),y[span].ravel(),th)
        for name,c in g["contrasts"].items():
            a,b=map(MODES.index,name.split("_minus_"))
            prev.contrast(c,p[ci,a,WARM:].ravel(),p[ci,b,WARM:].ravel(),y[WARM:].ravel(),err)
            for ix,per in enumerate(("all","pre","post")):
                near(c["risk"][per],losses[ci,a,ix,1]-losses[ci,b,ix,1],"paired_risk",err)
    diff=losses[0]-losses[1]
    for k,m in enumerate(MODES):
        c=row["delay_two_minus_one"][m]
        prev.contrast(c,p[0,k,WARM:].ravel(),p[1,k,WARM:].ravel(),y[WARM:].ravel(),err)
        for ix,per in enumerate(("all","pre","post")): near(c["risk"][per],diff[k,ix,1],"delay_risk",err)
    for j,metric in enumerate(("loss","risk")):
        for ix,per in enumerate(("all","pre","post")):
            near(row["delay_by_primary_policy"][metric][per],diff[-1,ix,j]-diff[-2,ix,j],"clock_interaction",err)
    return losses,counts


def pooled(group,losses,err):
    summary=group["summary"]
    for ci,delay in enumerate(DELAYS):
        d=summary["clocks"][str(delay)]
        rows=[r["clocks"][str(delay)] for r in group["seeds"]]
        for k,m in enumerate(MODES):
            arm=d["policies"][m]
            for ix,per in enumerate(PERIODS):
                for j,metric in enumerate(("loss","risk")):
                    pr.summary(arm[metric][per],losses[:,ci,k,ix,j],err)
                for th in prev.THRESHOLDS:
                    key=f"{th:.2f}"
                    total=sum((Counter(r["policies"][m]["alarms"][per][key]) for r in rows),Counter())
                    assert total==Counter(arm["alarms"][per][key])
            if m in GATED:
                for key,v in d["search"][m].items():
                    assert v==sum(r["search"][m]["summary"][key] for r in rows)
            if m!="bank":
                reports=[r["policies"][m]["discovery"] for r in rows]
                disc=arm["discovery"]
                assert disc["feasible_full"]==sum(r["commissioned_architecture_can_match_full"] for r in reports)
                for key in ("pre_full","post_full"):
                    for field,report in disc[key].items():
                        vals=[r[key][field] for r in reports]
                        if isinstance(report,dict):
                            found=[v for v in vals if v is not None]
                            same(report,dict(observed=len(found),censored=len(vals)-len(found),minimum=min(found,default=None),
                                     maximum=max(found,default=None),median_observed=float(np.median(found)) if found else None))
                        else:
                            assert report==sum(vals)
        for name,c in d["contrasts"].items():
            a,b=map(MODES.index,name.split("_minus_"))
            for ix,per in enumerate(("all","pre","post")):
                for j,metric in enumerate(("loss","risk")):
                    pr.summary(c[per][metric],losses[:,ci,a,ix,j]-losses[:,ci,b,ix,j],err)
    diff=losses[:,0]-losses[:,1]
    for ix,per in enumerate(("all","pre","post")):
        for j,metric in enumerate(("loss","risk")):
            for k,m in enumerate(MODES):
                pr.summary(summary["delay_two_minus_one"][m][per][metric],diff[:,k,ix,j],err)
            pr.summary(summary["delay_by_primary_policy"][metric][per],diff[:,-1,ix,j]-diff[:,-2,ix,j],err)


def main():
    freeze="e0a04311ccb097cf0e9b975284099f67bf04b4ed931cec9c4c8f5cc36e4a01b6"
    data=json.loads((OUT/"controlled.json").read_text())
    assert digest(HERE/"freeze.json")==freeze==data["freeze_sha256"]
    assert all(digest(ROOT/f)==value for f,value in json.loads((HERE/"freeze.json").read_text())["sha256"].items())
    assert all(digest(OUT/p)==value for p,value in data["ledgers"].items())
    same(data,dict(policies=list(MODES),delays=list(DELAYS),laws=list(LAWS),seeds=list(SEEDS),search_policies=list(GATED),
        entries=[list(x) if x else None for x in ENTRIES],width=J,warm_blocks=WARM,scored_blocks=B-WARM,block_rows=N))
    err=Counter(); counts=Counter(); losses={l:[] for l in LAWS}
    with ExitStack() as stack:
        fs={l:stack.enter_context(np.load(OUT/(l+".npz"),allow_pickle=False)) for l in LAWS}
        for i,seed in enumerate(SEEDS):
            raw=pr.raw(seed)
            for law in LAWS:
                row=data["conditions"][law]["seeds"][i]
                assert (row["seed"],row["law"])==(seed,law)
                arr={f:fs[law][f"seed_{seed}_{f}"] for f in data["fields"]}
                ls,cs=verify(raw,law,row,arr,err)
                counts.update(cs); losses[law].append(ls)
            print(f"Verified {seed} on five laws and both clocks",flush=True)
    for l in LAWS:
        pooled(data["conditions"][l],np.array(losses[l]),err)
    streams=len(SEEDS)*len(LAWS); clocks=streams*len(DELAYS)
    report=dict(status="PASS",freeze_sha256=freeze,controlled_sha256=digest(OUT/"controlled.json"),ledger_sha256=data["ledgers"],
        verifier_sources={str(p.relative_to(ROOT)):digest(p) for p in (Path(__file__),HELPER,pr.HELPER,prev.HELPER)},
        generator_streams=streams,clock_streams=clocks,native_policy_series=clocks*len(MODES),
        independent_common_anchors=clocks,masked_eligible_weight_values=clocks*(B-WARM)*E,
        warm_and_scored_probability_values=clocks*len(MODES)*B*N,scored_probability_values=clocks*len(MODES)*(B-WARM)*N,
        expected_losses_checked=clocks*len(MODES)*B*N,gate_schedules=clocks*len(GATED),event_totals=counts,
        maximum_absolute_errors=err)
    (HERE/"ledger_verification.json").write_text(json.dumps(report,indent=2,allow_nan=False)+"\n")
    print("PASS",counts)


if __name__=="__main__":
    main()
