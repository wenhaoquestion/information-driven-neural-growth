"""Independent chronological verification of issued bank, search, and service trajectories."""
from collections import Counter
from contextlib import ExitStack
import hashlib
import importlib.util
from itertools import combinations
import json
import math
from pathlib import Path
import random

import numpy as np

HERE=Path(__file__).resolve().parent
ROOT=HERE.parents[3]
OUT=HERE/"results"
HELPER=HERE.parents[1]/"round_10/prototype/check_ledgers.py"
spec=importlib.util.spec_from_file_location("previous_independent_audit",HELPER)
prev=importlib.util.module_from_spec(spec); spec.loader.exec_module(prev)
near,same,digest=prev.near,prev.same,prev.r8.digest
J,WARM,B,N,ON=12,24,216,64,56
SEEDS=tuple(range(91200,91224))
LAWS=("replace_cd","reverse_ab","remove_ab","add_cd","stationary")
ARMS=("base","warm_fixed","immediate","bank","permanent","replaceable")
GATED=ARMS[-2:]; DELAYS=(2,1)
PAIRS=list(combinations(range(J),2))
D=(-1.,-.5,.5,1.)
ENTRIES=[None]+[(i,j,d) for i,j in PAIRS for d in D]
E=len(ENTRIES)
RHO=2**(-.25)
PRIOR=np.r_[.5,np.full(E-1,.5/(E-1))]


def raw(seed):
    g=random.Random(seed)
    coords=list(range(J)); random.Random(seed+1_000_000).shuffle(coords)
    x=np.empty((B,N,J),np.uint8); eta=np.empty((B,N)); u=np.empty_like(eta)
    for t in range(B):
        for n in range(N):
            x[t,n]=[g.getrandbits(1) for _ in range(J)]
            eta[t,n]=.4 if g.getrandbits(1) else -.4
            u[t,n]=g.random()
    z=2*x.astype(np.int8)-1
    eta+=.65*z[:,:,coords[0]]
    q=np.array([1/(1+math.exp(-v)) for v in eta.ravel()]).reshape(B,N)
    mask=x.astype(np.uint16)@(1<<np.arange(J)).astype(np.uint16)
    # Candidate probabilities are recomputed independently in odds space for all
    # cases before any labels participate in the replay.
    probs=np.empty((B,E,N))
    probs[:,0,:]=q
    for k,(i,j,d) in enumerate(ENTRIES[1:],1):
        probs[:,k,:]=q/(q+(1-q)*np.exp(-d*z[:,:,i]*z[:,:,j]))
    return coords[:5],x,z,mask,eta,q,u,probs


def labels(data,law):
    (h,a,b,c,d),x,z,mask,eta,q,u,_=data
    ab=z[:,:,a]*z[:,:,b]; cd=z[:,:,c]*z[:,:,d]
    target=eta+ab
    if law=="replace_cd":
        target[ON:]=eta[ON:]-cd[ON:]
    elif law=="reverse_ab":
        target[ON:]=eta[ON:]-ab[ON:]
    elif law=="remove_ab":
        target[ON:]=eta[ON:]
    elif law=="add_cd":
        target[ON:]-=cd[ON:]
    return np.asarray(u<1/(1+np.exp(-target)),dtype=np.uint8)


def rebuild(mode,delay,probs,loss,valid):
    scores=np.zeros(E); weights=PRIOR.copy()
    i=0; awaiting=None; stop=False
    chosen=np.full(B,-1,dtype=int); nominee=chosen.copy(); pending=chosen.copy()
    p=np.empty((B,N)); shadow=np.full_like(p,np.nan); mix=np.empty((B,E)) if mode=="bank" else None
    reviews=[]; score_rows=[]; releases=[]; scans=[]; buffer={}; counters=Counter()
    for issue_time in range(B+delay):
        terminal=issue_time>=B
        block=issue_time-delay
        if block>=0:
            n=int(valid[block].sum())
            old,other=buffer.pop(block)
            review=None
            if awaiting==block:
                gain=loss[block,old]-loss[block,other]
                qualifies=bool(n and gain>=math.log(10))
                install=qualifies and not terminal
                action=("fill" if old==0 else "delete" if other==0 else "swap") if install else None
                review=dict(block_id=block,incumbent_id=old,nominee_id=other,valid_count=n,
                    incumbent_loss=float(loss[block,old]),nominee_loss=float(loss[block,other]),gain=float(gain),
                    threshold=math.log(10),qualified=qualifies,installed=install,action=action,
                    effective_issue_id=issue_time if install else None)
                reviews.append(review)
                if install:
                    i=other
                    stop=(mode=="permanent")
                awaiting=None
            releases.append(dict(block_id=block,row_count=N,valid_count=n,terminal=terminal,review=review))
            update=(mode in GATED and not stop or mode=="immediate" or mode=="warm_fixed" and issue_time<=WARM)
            if update:
                scores*=RHO
                scores+=loss[block,0]-loss[block]
                counters["score_blocks"]+=1
            if mode=="bank" and n:
                posterior=weights*np.exp(-loss[block]/n)
                weights=.95*posterior/posterior.sum()+.05*PRIOR
                counters["bank_blocks"]+=1
        if terminal:
            continue
        t=issue_time
        rank=np.round(scores,12)
        winner=int(np.argmax(rank))
        if mode=="immediate" or mode=="warm_fixed" and t==WARM:
            i=winner
        if mode in GATED and t>=WARM and not stop and awaiting is None:
            scans.append(t)
            if rank[winner]>rank[i]:
                nominee[t]=winner
                shadow[t]=probs[t,winner]
                awaiting=t
                score_rows.append(dict(block_id=t,incumbent_id=i,nominee_id=winner,incumbent_score=float(rank[i]),
                                       nominee_score=float(rank[winner])))
        if awaiting is not None: pending[t]=awaiting
        if mode=="bank":
            mix[t]=weights
            p[t]=weights@probs[t]
        else:
            chosen[t]=i
            p[t]=probs[t,i]
        buffer[t]=(i,int(nominee[t]))
    assert not buffer and awaiting is None
    return dict(p=p,shadow=shadow,chosen=chosen,nominee=nominee,pending=pending,mix=mix,
                reviews=reviews,releases=releases,nominations=score_rows,counts=counters,scans=scans)


def numbers(actual,expected,err):
    for k,v in expected.items():
        if k=="review":
            if v is None: assert actual[k] is None
            else: numbers(actual[k],v,err)
        elif isinstance(v,float):
            near(actual[k],v,k,err,2e-9)
        else:
            assert actual[k]==v,(k,actual[k],v)


def discovery(record,chosen,old,target,truth,law,valid):
    if (chosen==-1).all():
        assert not record["single_entry_applicable"]
        return
    same(record,dict(single_entry_applicable=True,full_truth_one_slot_representable=law!="add_cd"))
    for name,ids,start,end in (("pre_old",{old},WARM,ON),("post_target",{target},ON,B),
                               ("post_either",truth,ON,B),("post_full",truth,ON,B)):
        if name=="post_full" and law=="add_cd":
            assert record[name] is None
            continue
        times=np.array([t for t in range(start,end) if chosen[t] in ids],dtype=int)
        first=int(times[0]) if len(times) else None
        same(record[name],dict(first_global=first,delay_blocks=None if first is None else first-start,
            attained=first is not None,censored=first is None,censor_global=end-1 if first is None else None,
            correct_at_first_issue=first==start,carried_from_preceding=bool(first==start and chosen[start-1] in ids),
            serving_blocks=len(times),denominator_blocks=end-start,serving_cases=int(valid[times].sum()),
            denominator_valid=int(valid[start:end].sum())))
    for key,sub in (("pre_occupation",chosen[WARM:ON]),("post_occupation",chosen[ON:])):
        assert {int(i):v for i,v in record[key].items()}==Counter(sub.tolist())


def events(rec,trial,delay,old,truth,valid,probs,err):
    nom={n["block_id"]:n for n in trial["nominations"]}
    for issue,expected in zip(rec["decisions"],trial["nominations"],strict=True):
        numbers(issue,{**expected,"pending_review_block":expected["block_id"]},err)
    real_installs=[r for r in trial["reviews"] if r["installed"]]
    first=real_installs[0]["effective_issue_id"] if real_installs else B
    kinds=Counter()
    for actual,e in zip(rec["reviews"],trial["reviews"],strict=True):
        t=e["block_id"]
        terminal=t+delay>=B
        expected={**e,"terminal":terminal,"release_before_issue":None if terminal else t+delay,
                  "incumbent_score":nom[t]["incumbent_score"],"nominee_score":nom[t]["nominee_score"]}
        numbers(actual,expected,err)
        if not e["installed"]:
            continue
        idx=real_installs.index(e)
        when=e["effective_issue_id"]
        stop=real_installs[idx+1]["effective_issue_id"] if idx+1<len(real_installs) else B
        a,b=e["incumbent_id"],e["nominee_id"]
        current={old} if when<ON else truth
        pre,post=a in current,b in current
        common=bool(a and b and ENTRIES[a][:2]==ENTRIES[b][:2])
        redundant=np.array_equal(probs[when,a,valid[when]],probs[when,b,valid[when]])
        flags=dict(pre_onset=when<ON,old_matches_truth=pre,new_matches_truth=post,wrong_install=not post,
            wrong_to_wrong=not pre and not post,correct_to_wrong=pre and not post,correct_to_correct=pre and post,
            same_coordinate_pair=common,prediction_redundant_on_effective_issue=redundant,
            refill=e["action"]=="fill" and idx>0)
        same(actual,dict(**flags,through_global=stop-1,served_exposure_blocks=stop-when,
                         served_valid_cases=int(valid[when:stop].sum()),remaining_valid_cases=int(valid[when:].sum())))
        kinds.update({k:int(v) for k,v in flags.items()})
        kinds[e["action"]]+=1
        kinds["false_swap"]+=int(e["action"]=="swap" and not post)
    rr=trial["reviews"]
    terminal=[e for e in rr if e["block_id"]+delay>=B]
    same(rec["summary"],dict(opened=len(rr),qualified=sum(e["qualified"] for e in rr),installed=len(real_installs),
        terminal_reviews=len(terminal),terminal_qualified=sum(e["qualified"] for e in terminal),
        terminal_valid_cases=sum(e["valid_count"] for e in terminal),fills=kinds["fill"],swaps=kinds["swap"],
        deletions=kinds["delete"],refills=kinds["refill"],no_install=not real_installs,
        no_subsequent_repair=len(real_installs)<2,false_installations=kinds["wrong_install"],false_swaps=kinds["false_swap"],
        redundant_installations=kinds["prediction_redundant_on_effective_issue"],wrong_to_wrong=kinds["wrong_to_wrong"],
        correct_to_wrong=kinds["correct_to_wrong"],correct_to_correct=kinds["correct_to_correct"],
        same_coordinate_pair=kinds["same_coordinate_pair"],first_post_deletion_global=next((e["effective_issue_id"] for e in real_installs
        if e["effective_issue_id"]>=ON and e["action"]=="delete"),None)))
    scans=set(trial["scans"])
    pend={t for t in range(WARM,B) if 0<=trial["pending"][t]<t}
    stopped=set(range(WARM,B))-scans-pend
    assert rec["eligibility"]==dict(ready=sorted(scans),pending=sorted(pend),permanently_stopped=sorted(stopped))
    return first


def work(mode,delay,item,trial):
    w=item["work"]
    bank=mode=="bank"
    score_mode=mode in ("warm_fixed","immediate",*GATED)
    dec=trial["nominee"]; occ=trial["chosen"]; reviews=trial["reviews"]
    valid_updates=[e for e in reviews if e["installed"]]
    first=valid_updates[0]["effective_issue_id"] if valid_updates else B+delay+1
    nominates=trial["nominations"]
    same(w,dict(entries=E,pairs=len(PAIRS),weight_table_entries=E*int(bank),score_table_entries=E*int(score_mode),
         peak_pending_blocks=delay,peak_pending_rows=N*delay,pending_blocks=[],pending_rows=0,pending_review_block=None,
         next_release_id=B,next_issue_id=B,terminal=True))
    for phase,lo,hi in (("warm",0,WARM),("scored",WARM,B)):
        span=np.arange(lo,hi)
        n=len(span); rows=N*n
        rr=[e for e in reviews if lo<=e["block_id"]<hi]
        ii=[e for e in rr if e["installed"]]
        rank_count=(n if mode=="immediate" else int(lo<=WARM<hi) if mode=="warm_fixed" else
                    sum(lo<=t<hi for t in trial["scans"]))
        score_n=sum((mode in ("immediate","replaceable") or mode=="permanent" and t+delay<first or
                     mode=="warm_fixed" and t+delay<=WARM) for t in span)
        nom_count=sum(lo<=e["block_id"]<hi for e in nominates)
        score_rows=N*score_n
        counts=dict(issue_blocks=n,issued_rows=rows,base_probability_reads=rows,validated_input_signs=rows*J,
            pending_rows_enqueued=rows,pending_rows_released=rows,release_blocks=n,released_rows=rows,
            valid_rows=rows,missing_rows=0,terminal_releases=sum(span>=B-delay),reviews=len(rr),qualified_reviews=sum(e["qualified"] for e in rr),
            installations=len(ii),fills=sum(e["action"]=="fill" for e in ii),swaps=sum(e["action"]=="swap" for e in ii),
            deletions=sum(e["action"]=="delete" for e in ii),nominations=nom_count,terminal_qualified_uninstalled=sum(e["qualified"] and
            e["block_id"]+delay>=B for e in rr),shadow_rows=N*nom_count,review_loss_rows=2*N*len(rr),
            rank_calls=rank_count,rank_entries=rank_count*E,served_empty_rows=N*int((occ[span]==0).sum()),
            served_pair_products=N*int((occ[span]>0).sum()),served_nonempty_term_rows=rows*(E-1) if bank else N*int((occ[span]>0).sum()),
            shadow_pair_products=N*int((dec[span]>0).sum()),score_release_blocks=score_n,score_decay_entries=E*score_n,
            score_pair_products=score_rows*len(PAIRS),score_valid_expert_rows=score_rows*E,score_projection_terms=2*score_rows*len(PAIRS),
            score_offset_log_losses=4*score_rows,score_base_log_losses=score_rows,score_entry_additions=score_n*E,
            bank_issued_expert_rows=rows*E*bank,bank_valid_expert_rows=rows*E*bank,bank_weight_updates=n*E*bank,
            bank_fixed_share_entries=n*E*bank,bank_issue_pair_products=rows*len(PAIRS)*bank,
            bank_offset_log_losses=4*rows*bank,bank_base_log_losses=rows*bank,bank_loss_projection_terms=2*rows*len(PAIRS)*bank)
        same(w[phase],counts)
    for k,v in item["lifetime"].items():
        assert v==w["warm"][k]+w["scored"][k]
    for key,pending in (("initial_work",[]),("cut_before_issue_work",list(range(WARM-delay+1,WARM))),
                        ("cut_after_issue_work",list(range(WARM-delay+1,WARM+1))),
                        ("before_terminal_work",list(range(B-delay,B)))):
        same(item[key],dict(pending_blocks=pending,pending_rows=len(pending)*N))
    same(item["cut"],dict(first_scored_global=WARM,last_released_global=WARM-delay,warm_blocks_released=WARM-delay+1,
        warm_valid_released=(WARM-delay+1)*N,scored_valid_released=0,pending_warm_blocks=list(range(WARM-delay+1,WARM)),
        first_scored_incumbent=int(occ[WARM]) if not bank else None,
        first_scored_nominee=int(dec[WARM]) if dec[WARM]>=0 else None,dictionary_entries=E))
    term=[r for r in reviews if r["block_id"]+delay>=B]
    same(item["terminal"],dict(released_blocks=delay,valid=delay*N,reviews=len(term),
         qualified=sum(r["qualified"] for r in term),installed=0,pending_issue_ids=list(range(B-delay,B))))
    for t,actual in enumerate(item["releases"]):
        same(actual,dict(block_id=t,row_count=N,valid_count=N,reviewed=dec[t]>=0,terminal=t+delay>=B,
                         release_before_issue=None if t+delay>=B else t+delay))


def verify(data,law,row,arr,err):
    ids,x,z,mask,eta,q,u,probs=data
    yy=labels(data,law); valid=arr["valid"]
    p=arr["probabilities"]
    assert np.array_equal(arr["labels"],yy) and np.array_equal(q,arr["bases"]) and np.array_equal(mask,arr["feature_masks"])
    assert valid.all() and valid.shape==(B,N) and p.shape==(2,6,B,N) and np.all((p>0)&(p<1))
    raw_data=np.column_stack((q.astype(">f8").view(np.uint8).reshape(-1,8),x.reshape(-1,J),yy.ravel())).astype(np.uint8)
    for key,records in (("input_sha256",raw_data),("warm_sha256",raw_data[:WARM*N]),("through_pre_sha256",raw_data[:ON*N])):
        assert row[key]==hashlib.sha256(records.tobytes()).hexdigest()
    assert row["features_base_sha256"]==hashlib.sha256(x.tobytes()+q.astype(">f8").tobytes()).hexdigest()
    old=ENTRIES.index((*sorted(ids[1:3]),1.))
    cd=ENTRIES.index((*sorted(ids[3:5]),-1.))
    neg=ENTRIES.index((*sorted(ids[1:3]),-1.))
    target={"replace_cd":cd,"reverse_ab":neg,"remove_ab":0,"add_cd":cd,"stationary":old}[law]
    truth={old,cd} if law=="add_cd" else {target}
    same(row,dict(coordinates=dict(zip(("anchor","A","B","C","D"),ids)),old_entry=old,target_entry=target,post_true_entries=sorted(truth),
                  full_truth_one_slot_representable=law!="add_cd"))
    costs=(-np.log(np.where(yy[:,None,:],probs,1-probs))).sum(axis=2)
    periods={"all":slice(WARM,None),"pre":slice(WARM,ON),"post":slice(ON,None),"warm":slice(None,WARM)}
    sums=np.zeros((2,6,3))
    totals=Counter()
    for ci,delay in enumerate(DELAYS):
        clock=row["clocks"][str(delay)]
        for k,mode in enumerate(ARMS):
            rr=clock["policies"][mode]
            r=rebuild(mode,delay,probs,costs,valid)
            vals=p[ci,k]
            near(vals,r["p"],"issued_"+mode,err,4e-13)
            assert rr["forecast_sha256"]==hashlib.sha256(vals.astype(">f8").tobytes()).hexdigest()
            assert np.array_equal(arr["incumbent_ids"][ci,k],r["chosen"])
            if mode=="bank":
                near(arr["bank_weights"][ci],r["mix"],"bank_weights",err,5e-13)
            if mode in GATED:
                gi=GATED.index(mode)
                assert np.array_equal(arr["nominee_ids"][ci,gi],r["nominee"])
                assert np.array_equal(arr["pending_review_blocks"][ci,gi],r["pending"])
                near(arr["shadow_probabilities"][ci,gi],r["shadow"],"issued_shadow",err,2e-14)
                first=events(clock["search"][mode],r,delay,old,truth,valid,probs,err)
                if mode=="permanent":
                    assert clock["shared_prefix_through_global"]==min(B-1,first)
                    assert np.array_equal(p[ci,4,:first+1],p[ci,5,:first+1])
                totals["reviews"]+=len(r["reviews"])
                totals["installs"]+=sum(e["installed"] for e in r["reviews"])
                totals["terminal_qualified"]+=sum(e["qualified"] and not e["installed"] for e in r["reviews"])
            work(mode,delay,rr,r)
            discovery(rr["discovery"],r["chosen"],old,target,truth,law,valid)
            for i,(per,span) in enumerate(periods.items()):
                y=yy[span].ravel(); prob=vals[span].ravel()
                L=math.fsum(-np.log(np.where(y,prob,1-prob)))
                near(rr["loss"][per],L,"cumulative_loss",err,1e-8)
                near(rr["per_case"][per],L/len(y),"case_loss",err)
                if i<3: sums[ci,k,i]=L
                for th in prev.THRESHOLDS:
                    assert rr["alarms"][per][f"{th:.2f}"]==prev.actions(prob,y,th)
        for key,rep in clock["contrasts"].items():
            a,b=key.split("_minus_")
            prev.contrast(rep,p[ci,ARMS.index(a),WARM:].ravel(),p[ci,ARMS.index(b),WARM:].ravel(),yy[WARM:].ravel(),err)
    for k,m in enumerate(ARMS):
        prev.contrast(row["delay_two_minus_one"][m],p[0,k,WARM:].ravel(),p[1,k,WARM:].ravel(),yy[WARM:].ravel(),err)
    estimated=(sums[0,5]-sums[0,4])-(sums[1,5]-sums[1,4])
    for j,key in enumerate(("all","pre","post")):
        near(row["delay_by_primary_policy"][key],estimated[j],"interaction",err)
    return sums,totals


def summary(rep,values,err):
    avg=float(np.mean(values)); sd=float(np.std(values,ddof=1))
    delta=1.96*sd/math.sqrt(len(values))
    near(rep["mean"],avg,"pooled_mean",err)
    near(rep["approx_95"],[avg-delta,avg+delta],"pooled_interval",err)
    if "seed_ordered" in rep:
        near(rep["seed_ordered"],values,"pooled_seed_losses",err)
        assert rep["wins_ties_losses"]==[int((values < -1e-8).sum()),int((abs(values)<=1e-8).sum()),int((values>1e-8).sum())]


def aggregate(group,loss,err):
    rep=group["summary"]
    for ci,delay in enumerate(DELAYS):
        clock=rep["clocks"][str(delay)]
        rows=[entry["clocks"][str(delay)] for entry in group["seeds"]]
        for k,m in enumerate(ARMS):
            arm=clock["policies"][m]
            for j,key in enumerate(("all","pre","post")):
                summary(arm["loss"][key],loss[:,ci,k,j],err)
            for key in ("all","pre","post","warm"):
                for t in prev.THRESHOLDS:
                    th=f"{t:.2f}"
                    sums=sum((Counter(r["policies"][m]["alarms"][key][th]) for r in rows),Counter())
                    assert Counter(arm["alarms"][key][th])==sums
            if m in GATED:
                stats=clock["search"][m]
                for field in stats:
                    values=[r["search"][m]["summary"][field] for r in rows]
                    if field=="first_post_deletion_global":
                        observed=[v for v in values if v is not None]
                        same(stats[field],dict(observed=len(observed),censored=len(values)-len(observed),
                            median_observed=float(np.median(observed)) if observed else None,minimum=min(observed,default=None),maximum=max(observed,default=None)))
                    else:
                        assert stats[field]==sum(values)
            if m!="bank":
                for kind,r in arm["discovery"].items():
                    vv=[rr["policies"][m]["discovery"][kind] for rr in rows]
                    if r is None:
                        assert vv==[None]*len(rows)
                    else:
                        for field,val in r.items():
                            v=[vvv[field] for vvv in vv]
                            if isinstance(val,dict):
                                obs=[x for x in v if x is not None]
                                same(val,dict(observed=len(obs),censored=len(v)-len(obs),median_observed=float(np.median(obs)) if obs else None,
                                              minimum=min(obs,default=None),maximum=max(obs,default=None)))
                            else:
                                assert val==sum(v)
        for name,rr in clock["contrasts"].items():
            a,b=map(ARMS.index,name.split("_minus_"))
            for j,key in enumerate(("all","pre","post")):
                summary(rr[key]["loss"],loss[:,ci,a,j]-loss[:,ci,b,j],err)
    cross=loss[:,0]-loss[:,1]
    for j,key in enumerate(("all","pre","post")):
        summary(rep["delay_by_primary_policy"][key],cross[:,5,j]-cross[:,4,j],err)
        for k,m in enumerate(ARMS):
            summary(rep["delay_two_minus_one"][m][key]["loss"],cross[:,k,j],err)


def main():
    freeze="f48458ccfeba75f4cc229d8f34cd7bdad8f2117a58ea8c808c20209aecb01eac"
    data=json.loads((OUT/"controlled.json").read_text())
    assert digest(HERE/"freeze.json")==data["freeze_sha256"]==freeze
    assert all(digest(ROOT/path)==value for path,value in json.loads((HERE/"freeze.json").read_text())["sha256"].items())
    assert all(digest(OUT/path)==value for path,value in data["ledgers"].items())
    same(data,dict(policies=list(ARMS),search_policies=list(GATED),delays=list(DELAYS),laws=list(LAWS),seeds=list(SEEDS),
        entries=[list(x) if x else None for x in ENTRIES],width=J,warm_blocks=WARM,scored_blocks=B-WARM,block_rows=N,
        first_change_global=ON,primary="replace_cd/delay 2/replaceable_minus_permanent"))
    err=Counter(); totals=Counter(); bylaw={l:[] for l in LAWS}
    with ExitStack() as stack:
        files={l:stack.enter_context(np.load(OUT/(l+".npz"),allow_pickle=False)) for l in LAWS}
        for i,seed in enumerate(SEEDS):
            generator=raw(seed)
            for law in LAWS:
                row=data["conditions"][law]["seeds"][i]
                assert (row["seed"],row["law"])==(seed,law)
                arr={key:files[law][f"seed_{seed}_{key}"] for key in data["fields"]}
                ss,cc=verify(generator,law,row,arr,err)
                bylaw[law].append(ss); totals.update(cc)
            print(f"Verified seed {seed}, five laws, both clocks",flush=True)
    for l in LAWS:
        aggregate(data["conditions"][l],np.array(bylaw[l]),err)
    n=len(SEEDS)*len(LAWS); clocks=n*len(DELAYS)
    receipt=dict(status="PASS",freeze_sha256=freeze,controlled_sha256=digest(OUT/"controlled.json"),ledger_sha256=data["ledgers"],
        verifier_sources={str(p.relative_to(ROOT)):digest(p) for p in (Path(__file__),HELPER,prev.HELPER)},
        independent_streams=n,clock_streams=clocks,policy_paths=clocks*len(ARMS),
        warm_and_scored_issued_forecasts=clocks*len(ARMS)*N*B,scored_forecasts=clocks*len(ARMS)*N*(B-WARM),
        weight_values_recomputed=clocks*B*E,search_schedules=clocks*len(GATED),review_and_install_counts=totals,
        phase_alarm_tables=clocks*len(ARMS)*4*len(prev.THRESHOLDS),maximum_absolute_errors=err)
    (HERE/"ledger_verification.json").write_text(json.dumps(receipt,indent=2,allow_nan=False)+"\n")
    print("PASS",totals)


if __name__=="__main__":
    main()
