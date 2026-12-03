"""Reconstruct routed logistic fits, prelabel warm interaction screening, and exploration."""
from collections import Counter, defaultdict
import argparse
import csv
from dataclasses import dataclass
import gzip
import hashlib
import importlib.util
import itertools
import json
import math
from pathlib import Path
import statistics
import struct
import sys

import numpy as np


HERE=Path(__file__).resolve().parent
COORD=HERE.parents[1]
ROOT=COORD.parents[1]
PREV=COORD/"round_07/evaluation"
sys.dont_write_bytecode=True
spec=importlib.util.spec_from_file_location("source_and_warm_router",COORD/"round_06/evaluation/verify.py")
audit=importlib.util.module_from_spec(spec)
spec.loader.exec_module(audit)
OFFSETS=np.arange(-2,3)
BLOCK=64
CAP=4
THRESHOLD=math.log(10.)


def load(key):
    stamps,bits,logits,labels,cut=audit.inputs(key)
    bases,_,_=audit.direct_ftrl(stamps,bits,labels,cut)
    _,contexts,warm,_=audit.partition(bits,logits,labels,cut,bases)
    routers={}
    def route(row):
        node=0
        while node in routers:
            j,left=routers[node]
            node=left+int(row[j])
        return node
    for e in warm["route_splits"]:
        parent=route(bits[e["sample"]-1])
        routers[parent]=(e["feature"],2*len(routers)+1)
    routed=np.array([route(row) for row in bits])
    for node,(_,indices,*_) in contexts.items():
        assert np.array_equal(np.flatnonzero(routed[cut:]==node)+cut,indices)
    return stamps,bases,2*bits.astype(np.int8)-1,labels,cut,routed,warm,routers


def sigmoid(eta):
    p=math.exp(-abs(eta))
    return 1./(1.+p) if eta>=0 else p/(1.+p)


def train_rows(baseline,design,labels,state=None,history=None,ordered=True):
    """Each issued logit and loss uses only earlier rows' parameter updates."""
    weights,acc=(np.zeros(design.shape[1]),1.) if state is None else state
    eta=np.empty(len(labels))
    pwidth=min(design.shape[1],46)
    for i,(offset,x,y) in enumerate(zip(baseline,design,labels,strict=True)):
        if history is not None:
            history[i,:len(weights)]=weights
        eta[i]=offset+weights[0]+np.dot(weights[1:pwidth],x[1:pwidth])
        if len(weights)>pwidth:
            signed=weights[pwidth:]*x[pwidth:]
            eta[i]+=np.cumsum(signed)[-1] if ordered else np.sum(signed)
        e=float(y)-sigmoid(eta[i])
        acc+=e*e
        weights+=.2*e/math.sqrt(acc)*x
    return eta,(weights,acc)


def screening(prelabel_eta,labels,products):
    """Sum full Bernoulli log likelihood ratios; both signs share the same five offsets."""
    sig=1-2*labels
    left=-np.logaddexp(0,sig[:,None]*(prelabel_eta[:,None]+OFFSETS))
    main=-np.logaddexp(0,sig*prelabel_eta)
    ratio=left-main[:,None]
    # Uniform offsets mean a feature and its exact negation have identical
    # evidence. Use a fixed sum order for a candidate's two sign subsequences.
    out=np.empty(products.shape[1])
    for k,product in enumerate(products.T):
        logs=ratio[product==1].sum(axis=0)+ratio[product==-1].sum(axis=0)[::-1]
        out[k]=np.logaddexp.reduce(logs)-math.log(len(OFFSETS))
    return out


def score_block(parent_eta,labels,signs):
    """Enumerate one fixed coefficient across the entire block, then integrate."""
    sig=1-2*labels
    base_ll=-np.logaddexp(0,sig*parent_eta)
    candidate_ll=-np.logaddexp(0,sig[:,None]*(parent_eta[:,None]+signs[:,None]*OFFSETS))
    joint=np.array([math.fsum(column-base_ll) for column in candidate_ll.T])
    return float(np.logaddexp.reduce(joint)-math.log(len(joint)))


@dataclass
class Growth:
    eta: np.ndarray
    widths: np.ndarray
    shadow: np.ndarray
    reviewed: np.ndarray
    scores: np.ndarray
    additions: list
    selected: list
    coefficients: np.ndarray
    shadow_probability: np.ndarray
    final_coefficients: np.ndarray


def growing(baseline,x,y,products,initial):
    width=x.shape[1]
    coefficients,acc=initial[0].copy(),initial[1]
    resident=[]
    visit=0
    cursor=0
    n=len(y)
    eta=np.empty(n)
    widths=np.zeros(n,int)
    probe=np.full(n,-1,int)
    closed=np.zeros(n,bool)
    evidence=np.full(n,np.nan)
    shadow_probability=np.full(n,np.nan)
    coefficients_before=np.full((n,width+CAP),np.nan)
    admissions=[]
    while visit<n:
        stop=min(visit+BLOCK,n)
        if len(resident)<CAP and cursor not in resident:
            candidate=cursor
            probe[visit:stop]=candidate
        else:
            candidate=None
        cursor=(cursor+1)%products.shape[1]
        widths[visit:stop]=len(resident)
        xs=x[visit:stop]
        if resident:
            xs=np.column_stack((xs,products[visit:stop,resident]))
        eta[visit:stop],(coefficients,acc)=train_rows(baseline[visit:stop],xs,y[visit:stop],(coefficients,acc),
                                                     coefficients_before[visit:stop])
        if candidate is not None:
            alt=eta[visit:stop,None]+products[visit:stop,candidate,None]*OFFSETS
            labels=y[visit:stop]
            ll=-np.logaddexp(0,(1-2*labels)[:,None]*alt)
            accumulated=np.vstack((np.zeros((1,5)),np.cumsum(ll[:-1],axis=0)))
            prob=np.exp(-np.logaddexp(0,-alt))
            weights=np.exp(accumulated-accumulated.max(axis=1,keepdims=True))
            shadow_probability[visit:stop]=(weights*prob).sum(axis=1)/weights.sum(axis=1)
        if candidate is not None and stop-visit==BLOCK:
            closed[stop-1]=True
            value=score_block(eta[visit:stop],y[visit:stop],products[visit:stop,candidate])
            evidence[stop-1]=value
            if value>=THRESHOLD:
                resident.append(candidate)
                before=coefficients.copy()
                coefficients=np.append(coefficients,0.)
                assert np.array_equal(before,coefficients[:-1])
                admissions.append(dict(visit=stop,pair=candidate,evidence=value,accumulator=acc,
                                       prior_terms=resident[:-1].copy(),terms=resident.copy()))
        visit=stop
    assert len(coefficients)==width+len(resident)
    return Growth(eta,widths,probe,closed,evidence,admissions,resident,coefficients_before[:,width:],
                  shadow_probability,coefficients[width:])


def reconstruct(key):
    stamps,bases,features,y,cut,routes,warm,routers=load(key)
    n=len(y)-cut
    qlog=np.array([math.log(b)-math.log1p(-b) for b in bases])
    pairs=list(itertools.combinations(range(features.shape[1]),2))
    left,right=np.asarray(pairs).T
    eta={a:np.empty(n) for a in ("main","fixed4","full","grow")}
    alternative_full=np.empty(n)
    warm_main=np.empty(cut)
    visits=np.zeros(n,int)
    ctx={}
    for node in sorted(set(routes)):
        all_rows=np.flatnonzero(routes==node)
        w=int((all_rows<cut).sum())
        indices=all_rows[w:]-cut
        visits[indices]=np.arange(1,len(indices)+1)
        z=features[all_rows]
        # Route-local products only; independent audit workspace is outside the model budget.
        pz=z[:,left]*z[:,right]
        main=np.column_stack((np.ones(len(z),np.int8),z))
        offset=qlog[all_rows]
        labels=y[all_rows]
        pre,state=train_rows(offset[:w],main[:w],labels[:w])
        warm_main[all_rows[:w]]=pre
        score=screening(pre,labels[:w],pz[:w])
        ranking=sorted(range(len(pairs)),key=lambda j:(-round(float(score[j]),12),j))
        chosen=sorted(ranking[:CAP])
        train_fixed=np.column_stack((main,pz[:,chosen]))
        train_full=np.column_stack((main,pz))
        eta["main"][indices],_=train_rows(offset[w:],main[w:],labels[w:],(state[0].copy(),state[1]))
        for a,design in (("fixed4",train_fixed),("full",train_full)):
            all_eta,_=train_rows(offset,design,labels)
            eta[a][indices]=all_eta[w:]
        alt,_=train_rows(offset,train_full,labels,ordered=False)
        alternative_full[indices]=alt[w:]
        growth=growing(offset[w:],main[w:],labels[w:],pz[w:],state)
        eta["grow"][indices]=growth.eta
        ctx[int(node)]=dict(indices=indices,training=w,fixed=chosen,rank=ranking,scores=score,growth=growth)
    assert min(visits)==1
    return dict(stamps=stamps,baseline=bases[cut:],features=features[cut:],y=y[cut:],cut=cut,
                routes=routes[cut:],warm=warm,routers=routers,visits=visits,pairs=pairs,eta=eta,contexts=ctx,
                warm_y=y[:cut],warm_routes=routes[:cut],warm_main=warm_main,warm_q=bases[:cut],warm_x=features[:cut],
                alternative_full=alternative_full)


def feasible_grid(routers):
    """Each lag bucket is a monotone seven-bit prefix; missing has a separate flag."""
    grouped=defaultdict(list)
    for h,m,d,b in itertools.product(range(24),range(1,13),range(3),range(9)):
        bits=([h>=j for j in range(1,24)]+[m>=j for j in range(2,13)]+[d==j for j in range(3)]
              +[b!=8 and b>=j for j in range(1,8)]+[b==8])
        node=0
        while node in routers:
            col,left=routers[node]
            node=left+int(bits[col])
        grouped[node].append(bits)
    assert sum(map(len,grouped.values()))==7776
    return {route:2*np.asarray(rows,dtype=np.int8)-1 for route,rows in grouped.items()}


def parity_dimensions(design,pairs,selected):
    """Check representability against the column span over every feasible combination."""
    basis=np.column_stack((np.ones(len(design)),design))
    dimensions=[]
    for pid in selected:
        a,b=pairs[pid]
        product=design[:,a]*design[:,b]
        fit,_,rank,_=np.linalg.lstsq(basis,product,rcond=1e-11)
        residual=np.max(np.abs(basis@fit-product))
        after=np.column_stack((basis,product))
        independent=int(np.linalg.matrix_rank(after,tol=1e-9)-rank)
        assert independent==int(residual>1e-8)
        dimensions.append(dict(pair=pid,before=int(rank),after=int(rank)+independent,
                               independent=bool(independent),max_abs_residual=float(residual)))
        basis=after
    return dimensions


CURRENT=("main","fixed4","full","grow")
ARCHIVED={**{"prior_"+m:"p_"+m for m in ("ftrl","fixed3","fixed4","full","fixed3_share","fixed4_share","full_share")},
          "prior_additive4":"p_additive","prior_dense_share":"dense_share_p","prior_square_share":"square_share_p"}
COMMON="prior_dense_common_clock"
BEST={"i94":"prior_additive4","beijing":COMMON,"jc":"prior_full_share","air":"prior_full_share"}


def numeric(text,kind=float):
    return [kind(x) for x in text.split(",")] if text else []


def close(a,b,tolerance=1e-8):
    assert math.isfinite(a) and abs(a-b)<=tolerance,(a,b,tolerance)


def read_ledger(key,ledger,r):
    old=PREV/"ledgers"/(key+".csv.gz")
    prev=json.loads((PREV/"verification.json").read_text())
    assert audit.digest(old)==prev["streams"][key]["ledger_sha256"]
    n=len(r["y"])
    probabilities={a:np.empty(n) for a in (*CURRENT,*ARCHIVED,COMMON)}
    etas={a:np.empty(n) for a in CURRENT}
    max_p=dict.fromkeys(CURRENT,0.)
    max_eta=dict.fromkeys(CURRENT,0.)
    common_by_route=defaultdict(bytearray)
    evidence_error=0.
    marginal_observed=defaultdict(lambda:np.zeros(n))
    pack=struct.Struct(">8d")
    fingerprints=hashlib.sha256()
    with gzip.open(ledger,"rt",newline="") as source,gzip.open(old,"rt",newline="") as oldfile:
        for i,row,reference in zip(range(n),csv.DictReader(source),csv.DictReader(oldfile),strict=True):
            node=int(r["routes"][i])
            j=r["visits"][i]-1
            y=r["y"][i]
            assert (int(row["sample"]),row["timestamp"],int(row["y"]),int(row["route"]),int(row["local_visit"]))==(
                    i+r["cut"]+1,r["stamps"][i+r["cut"]].isoformat(),y,node,j+1)
            assert all(row[k]==reference[k] for k in ("sample","timestamp","y","route","local_visit"))
            for arm,col in ARCHIVED.items():
                probabilities[arm][i]=float(row["p_"+arm])
                assert probabilities[arm][i]==float(reference[col]),(key,arm,i+1)
            q=float(row["p_"+COMMON])
            assert 0<q<1
            probabilities[COMMON][i]=q
            common_by_route[node].extend(struct.pack(">d",q))
            for a in CURRENT:
                p=float(row["p_"+a]); eta=float(row["eta_"+a])
                expected=r["eta"][a][i]
                max_p[a]=max(max_p[a],abs(p-sigmoid(expected)))
                max_eta[a]=max(max_eta[a],abs(eta-expected))
                close(p,sigmoid(eta),2e-15)
                close(eta,expected,1e-7)
                probabilities[a][i]=p
                etas[a][i]=eta
            fingerprints.update(pack.pack(*(probabilities[a][i] for a in CURRENT),*(etas[a][i] for a in CURRENT)))
            g=r["contexts"][node]["growth"]
            roster=g.selected[:g.widths[j]]
            coefs=g.coefficients[j,:len(roster)]
            signs=[int(r["features"][i,r["pairs"][pid][0]]*r["features"][i,r["pairs"][pid][1]]) for pid in roster]
            assert numeric(row["served"],int)==roster and numeric(row["products"],int)==signs
            observed=np.asarray(numeric(row["coefficients"]))
            assert np.allclose(coefs,observed,rtol=0,atol=1e-10)
            terms=observed*signs
            assert np.array_equal(terms,numeric(row["terms"]))
            p=probabilities["grow"][i]
            em=etas["grow"][i]
            backbone=float(row["growing_main_backbone_eta"])
            summed=float(np.add.accumulate(terms)[-1]) if len(terms) else 0.
            assert backbone+summed==em
            expected_effects=[p-sigmoid(backbone+np.add.accumulate(np.where(np.arange(len(terms))==k,0,terms))[-1])
                              for k in range(len(terms))]
            actual_effects=numeric(row["ablation_probability_effects"])
            assert expected_effects==actual_effects
            for pid,value in zip(roster,actual_effects,strict=True):
                marginal_observed[pid][i]=value
            assert float(row["same_state_all_pairs_ablated_eta"])==backbone
            assert float(row["same_state_all_pairs_ablated_p"])==sigmoid(backbone)
            close(float(row["grow_minus_main_probability"]),p-probabilities["main"][i],1e-15)
            probe=int(g.shadow[j])
            reviewed=bool(g.reviewed[j])
            assert int(row["scheduled"])==(j//BLOCK)%len(r["pairs"])
            assert row["probe"]==(str(probe) if probe>=0 else "")
            assert int(row["review"])==reviewed
            if reviewed:
                bf=float(row["log_bf"])
                evidence_error=max(evidence_error,abs(bf-g.scores[j]))
                close(bf,g.scores[j],2e-8)
                won=bool(g.scores[j]>=THRESHOLD)
            else:
                assert not row["log_bf"]
                won=False
            assert row["admit"]==(str(probe) if won else "")
            count=len(roster)+int(won)
            assert numeric(row["after_served"],int)==g.selected[:count]
            after=g.coefficients[j+1,:count] if j+1<len(g.eta) else g.final_coefficients
            assert np.allclose(numeric(row["after_coefficients"]),after,atol=1e-10,rtol=0)
            if row.get("p_shadow"):
                close(float(row["p_shadow"]),g.shadow_probability[j],1e-9)
    digest=hashlib.sha256()
    for node in sorted(common_by_route):
        digest.update(common_by_route[node])
    source=json.loads((PREV.parent/"checks/common_clock.json").read_text())["streams"][key]["arms"]["dense"]
    assert digest.hexdigest()==source["probability_digest_in_route_order"]
    scores={}
    y=r["y"]
    for a,ps in probabilities.items():
        scores[a]=np.logaddexp(0,(1-2*y)*etas[a]) if a in CURRENT else np.where(y,-np.log(ps),-np.log1p(-ps))
    for a in CURRENT:
        independently=np.logaddexp(0,(1-2*y)*r["eta"][a])
        close(math.fsum(independently),math.fsum(scores[a]),2e-6)
    old_main=json.loads((PREV.parent/"checks/all_bits_real.json").read_text())["streams"][key]
    close(math.fsum(scores["main"]),old_main["total_nats"],2e-8)
    return probabilities,etas,scores,max_p,max_eta,evidence_error,fingerprints.hexdigest(),marginal_observed


def expected_work(r):
    n=len(r["y"])
    widths=np.zeros(n,int)
    probe=np.full(n,-1,int)
    admit=np.zeros(n,int)
    closes=np.zeros(n,int)
    after=np.empty(n,int)
    comparisons=np.zeros(n,int)
    next_reset=np.zeros(n,int)
    memory=peak=(45+2+5)*8*len(r["contexts"])
    memchanges=Counter()
    for node,ctx in r["contexts"].items():
        g=ctx["growth"];ix=ctx["indices"]
        widths[ix],probe[ix],closes[ix]=g.widths,g.shadow,g.reviewed.astype(int)
        for e in g.additions:
            admit[ix[e["visit"]-1]]=1
        after[ix]=widths[ix]+admit[ix]
        for j in range(BLOCK-1,len(ix),BLOCK):
            k=ix[j]
            if widths[k]>=CAP:
                continue
            new=after[k]
            slot=(1+j//BLOCK)%len(r["pairs"])
            roster=g.selected[:new]
            if new<CAP:
                comparisons[k]=roster.index(slot)+1 if slot in roster else new
            next_reset[k]=int(new<CAP and slot not in roster)
            memchanges[k]+=8*(3*admit[k]+5*(next_reset[k]-int(probe[k]>=0)))
    for _,delta in sorted(memchanges.items()):
        memory+=delta
        peak=max(peak,memory)
    tested=(probe>=0).astype(int)
    one=np.ones(n,int)
    eligible=widths<CAP
    starts=r["visits"]%BLOCK==1
    skip=eligible & (probe<0)
    work=dict(forecast_calls=one,update_calls=one,served_pair_products=widths,served_pair_coefficient_updates=widths,
              shadow_pair_products=tested,shadow_component_forecasts=5*tested,shadow_evidence_updates=5*tested,
              shadow_pair_operand_reads=2*tested,served_pair_operand_reads=2*widths,main_coefficient_updates=45*one,
              intercept_updates=one,accumulator_updates=one,reviews=closes,admissions=admit,
              eligible_probe_windows_started=tested*starts,resident_pair_skip_visits=skip,stopped_full_visits=~eligible,
              idle_capacity_slots=CAP-widths,eligible_windows_completed=closes,eligible_visits=eligible,
              resident_windows_skipped=skip&starts,joint_trained_parameter_updates=46+widths,visits_after_first_admission=widths>0,
              evidence_resets_after_closings=next_reset,evidence_reset_writes_after_closings=5*next_reset,
              schedule_membership_comparisons=comparisons,shadow_mixture_terms=5*tested,review_logsumexp_terms=5*closes,
              admission_old_coefficient_copies=widths*admit,admission_old_index_copies=2*widths*admit,
              validation_bit_reads=45*one,forecast_bit_reads=45*one)
    return work,probe,int(memory),int(peak)


def period(obs,idx,r,ps,scores,work,probe,ablated,marginals):
    y=r["y"]
    audit.check_fields(obs,dict(n=len(idx),positive=int(y[idx].sum())))
    expected={k:int(vec[idx].sum()) for k,vec in work.items()}
    assert obs["work"]==expected,(obs["work"],expected)
    occ=work["served_pair_products"][idx]
    assert obs["occupancy"]=={str(k):v for k,v in Counter(occ).items()}
    assert obs["unique_pairs_probed"]==len(set(probe[idx])-{-1})
    closed=idx[work["reviews"][idx]>0]
    assert obs["unique_pairs_reviewed"]==len(set(probe[closed]))
    for a,total in obs["loss_nats"].items():
        close(total,math.fsum(scores[a][idx]))
        assert obs["rounded_to_zero"][a]==int((ps[a][idx]==0).sum())
        assert obs["rounded_to_one"][a]==int((ps[a][idx]==1).sum())
    for a,comp in obs["contrasts"].items():
        diff=math.fsum(scores["grow"][idx]-scores[a][idx])
        close(diff,comp["growing_minus_comparator_nats"])
        close(1000*diff/len(idx),comp["nats_per_1000"])
    close(obs["growing_minus_same_state_all_pairs_ablated_nats"],math.fsum(ablated[idx]))
    for pid,delta in obs["growing_minus_same_state_one_pair_ablated_nats"].items():
        close(delta,math.fsum(marginals[int(pid)][idx]))


def first_divergence(obs,r,etas,ps,indices):
    specs={"first_logit_divergence":(etas["grow"]-etas["main"],0),
           "first_exact_probability_divergence":(ps["grow"]-ps["main"],0),
           "first_probability_divergence_over_1e_12":(ps["grow"]-ps["main"],1e-12)}
    for k,(d,threshold) in specs.items():
        where=indices[np.abs(d[indices])>threshold]
        if not len(where):
            assert k not in obs
            continue
        i=where[0]
        audit.check_fields(obs[k],dict(timestamp=r["stamps"][r["cut"]+i].isoformat(),case=int(i+1),
                               route=int(r["routes"][i]),local_visit=int(r["visits"][i])))
        close(obs[k]["difference"],d[i])


def events_and_ablation(report,r,ps,etas,measured):
    n=len(r["y"])
    records={(e["route"],e["local_visit"]):e for e in report["admissions"]}
    reviews={(e["route"],e["local_visit"]):e for e in report["reviews"]}
    assert len(records)==len(report["admissions"]) and len(reviews)==len(report["reviews"])
    joint=np.zeros(n)
    marginal=defaultdict(lambda:np.zeros(n))
    for node,ctx in r["contexts"].items():
        idx=ctx["indices"]
        g=ctx["growth"]
        def stamp(local):
            i=idx[local-1]
            return dict(timestamp=r["stamps"][r["cut"]+i].isoformat(),case=int(i+1),local_visit=local)
        prefix=g.additions[0]["visit"]+1 if g.additions else len(idx)
        assert np.array_equal(ps["grow"][idx[:prefix]],ps["main"][idx[:prefix]])
        assert np.array_equal(etas["grow"][idx[:prefix]],etas["main"][idx[:prefix]])
        totals=np.zeros(len(idx))
        for j in np.flatnonzero(g.reviewed):
            event=reviews.pop((node,int(j)+1))
            pid=int(g.shadow[j])
            audit.check_fields(event,dict(**stamp(j+1),opening=stamp(j+2-BLOCK),pair_id=pid,pair=list(r["pairs"][pid]),
                                   admitted=bool(g.scores[j]>=THRESHOLD)))
            close(event["log_bf"],g.scores[j])
            close(event["independent_log_bf"],g.scores[j])
        for col,e in enumerate(g.additions):
            pid,opened=e["pair"],e["visit"]
            event=records.pop((node,opened))
            audit.check_fields(event,dict(**stamp(opened),pair_id=pid,pair=list(r["pairs"][pid]),
                                          inserted_coefficient=0.,served_forecasts_after_admission=len(idx)-opened))
            close(event["log_bf"],e["evidence"])
            if len(idx)==opened:
                assert event["first_served_forecast"] is None
                continue
            i,j=r["pairs"][pid]
            active=idx[opened:]
            signed=r["features"][active,i]*r["features"][active,j]
            coefs=g.coefficients[opened:,col]
            terms=coefs*signed
            totals[opened:]+=terms
            eta=etas["grow"][active]
            effects=measured[pid][active]
            independent_effects=ps["grow"][active]-np.array([sigmoid(v) for v in (eta-terms)])
            assert np.allclose(effects,independent_effects,rtol=0,atol=1e-10)
            assert int((effects!=0).sum())==event["observed_ablation_effect_rows"]
            assert int((np.abs(effects)>1e-12).sum())==event["observed_ablation_effect_rows_over_1e_12"]
            y=r["y"][active]
            deltas=np.logaddexp(0,(1-2*y)*eta)-np.logaddexp(0,(1-2*y)*(eta-terms))
            marginal[pid][active]=deltas
            close(math.fsum(deltas),event["sum_growing_minus_same_state_ablated_loss_nats"])
            assert coefs[0]==0. and effects[0]==0.
            if len(active)>1 and col==0:
                residual=y[0]-ps["grow"][active[0]]
                step=.2*residual/math.sqrt(e["accumulator"]+residual**2)
                close(etas["grow"][active[1]]-etas["main"][active[1]],step*signed[0]*signed[1],1e-10)
            audit.check_fields(event["first_served_forecast"],dict(**stamp(opened+1),coefficient=0.,probability_effect=0.))
            changed=np.append(np.diff(coefs),g.final_coefficients[col]-coefs[-1])!=0
            for fld,wh in (("first_label_update_opportunity",np.ones(len(active),bool)),("first_training_update",changed),
                           ("first_exact_ablation_effect",effects!=0),("first_ablation_effect_over_1e_12",np.abs(effects)>1e-12),
                           ("first_ablation_effect_at_least_1e_12",np.abs(effects)>=1e-12),("first_nonzero_logit_term",terms!=0)):
                result=np.flatnonzero(wh)
                if len(result):
                    k=result[0]
                    obs=event[fld]
                    audit.check_fields(obs,stamp(int(opened+1+k)))
                    if "coefficient" in obs:
                        close(obs["coefficient"],coefs[k])
                    if "probability_effect" in obs:
                        close(obs["probability_effect"],effects[k])
                    if "residual" in obs:
                        close(obs["before"],coefs[k])
                        close(obs["after"],coefs[k+1] if k+1<len(coefs) else g.final_coefficients[col])
                        close(obs["residual"],y[k]-ps["grow"][active[k]])
                else:
                    assert event[fld] is None
        sig=1-2*r["y"][idx]
        eta=etas["grow"][idx]
        joint[idx]=np.logaddexp(0,sig*eta)-np.logaddexp(0,sig*(eta-totals))
    assert not records and not reviews
    return joint,marginal


def check_warm(result,path,r):
    assert audit.digest(path)==result["warm_ledger_sha256"]
    cut=r["cut"]; pair_count=len(r["pairs"])
    work=result["warm_screening"]
    audit.check_fields(work,dict(n=cut,pair_count=pair_count,logical_pair_cases=cut*pair_count,
                                 logical_offset_evidence_updates=cut*pair_count*5))
    residual=np.empty(cut)
    hasher=hashlib.sha256()
    left,right=np.asarray(r["pairs"]).T
    replay={node:np.zeros((pair_count,5)) for node in r["contexts"]}
    epsilon=0.
    with gzip.open(path,"rt",newline="") as warm_ledger:
        for i,row in zip(range(cut),csv.DictReader(warm_ledger),strict=True):
            t=r["stamps"][i].isoformat()
            node=int(r["warm_routes"][i]);y=int(r["warm_y"][i])
            assert (row["timestamp"],int(row["route"]),int(row["y"]))==(t,node,y)
            close(float(row["prelabel_base"]),r["warm_q"][i],1e-14)
            p,eta,res=map(float,(row["prelabel_main_p"],row["prelabel_main_eta"],row["residual_after_label"]))
            assert p==sigmoid(eta) and res==y-p
            epsilon=max(epsilon,abs(eta-r["warm_main"][i]))
            close(eta,r["warm_main"][i],1e-10)
            residual[i]=res
            frame=[t,node,y,p.hex(),res.hex(),eta.hex()]
            hasher.update((json.dumps(frame,separators=(",",":"))+"\n").encode())
            z=r["warm_x"][i]
            # The independent subsequence reduction already gave each score.
            # Replay row-order additions as a second check of the lexicographic
            # ordering among inactive candidates with numerically equal evidence.
            ll=np.logaddexp(0,(1-2*y)*eta)-np.logaddexp(0,(1-2*y)*(eta+OFFSETS))
            replay[node]+=np.where((z[left]==z[right])[:,None],ll,ll[::-1])
    assert hasher.hexdigest()==work["residual_ledger_sha256"]
    for node,ctx in r["contexts"].items():
        obs=work["per_route"][str(node)]
        mask=r["warm_routes"]==node
        assert obs["n"]==int(mask.sum())==ctx["training"]
        assert obs["logical_pair_cases"]==int(mask.sum())*pair_count
        assert obs["logical_offset_evidence_updates"]==5*obs["logical_pair_cases"]
        close(math.fsum(residual[mask]),obs["residual_sum"])
        close(math.fsum(np.square(residual[mask])),obs["residual_square_sum"])
        rank=result["warm_score_tables"][str(node)]
        scores=np.logaddexp.reduce(replay[node],axis=1)-math.log(5)
        assert np.allclose(rank["log_bf_by_pair_id"],ctx["scores"],atol=1e-8,rtol=0)
        assert np.allclose(rank["log_bf_by_pair_id"],scores,atol=1e-11,rtol=0)
        assert rank["pair_ids_by_rank"]==sorted(range(pair_count),key=lambda j:(-np.round(scores[j],12),j))
        assert sorted(rank["pair_ids_by_rank"][:4])==ctx["fixed"],(node,ctx["fixed"],rank["pair_ids_by_rank"][:4])
    return epsilon


def verify_counts(result,r,work,bytes_final,peak):
    n,w=len(r["y"]),r["cut"]
    P=len(r["pairs"]);L=len(r["contexts"])
    for arm in CURRENT:
        now=result["final"][arm]
        before=result["initial"][arm]
        k={"grow":0,"main":0,"fixed4":4,"full":P}[arm]
        selection={str(node):([list(r["pairs"][j]) for j in ctx["fixed"]] if arm=="fixed4"
                             else list(map(list,r["pairs"])) if arm=="full" else []) for node,ctx in r["contexts"].items()}
        assert before["selected"]==selection
        assert now["selected"]==(selection if arm!="grow" else
            {str(node):[list(r["pairs"][j]) for j in ctx["growth"].selected] for node,ctx in r["contexts"].items()})
        assert now["route_visits"]=={k:int(v) for k,v in Counter(map(str,r["routes"])).items()}
        warm=dict(fit_visits=w,fit_main_bit_reads=45*w,fit_pair_products=k*w,fit_predictions=w,fit_main_slope_updates=45*w,
                  fit_bias_updates=w,fit_accumulator_updates=w,fit_pair_coefficient_updates=k*w)
        if arm=="fixed4":
            warm.update(selection_visits=w,selection_main_bit_reads=45*w,selection_parent_predictions=w,
                        selection_main_slope_updates=45*w,selection_bias_updates=w,selection_accumulator_updates=w,
                        selection_pair_products=P*w,selection_product_operand_reads=2*P*w,
                        selection_offset_likelihoods_evaluated=5*w,selection_pair_offset_evidence_additions=5*P*w,
                        selection_ranked_pairs=P*L,selection_evidence_and_id_bytes=8*(2*P+5*P*L),
                        selection_backbone_bytes=8*(45+2)*L,buffered_warm_rows=w)
        audit.check_fields(now["warm"],warm)
        assert before["warm"]==now["warm"]
        selected=sum(map(len,now["selected"].values()))
        assert before["parameter_count"]==L*(46+k) and now["parameter_count"]==46*L+selected
        base_storage=8*L*(47+3*k+(5 if arm=="grow" else 0))
        assert before["state_array_bytes"]==base_storage
        if arm=="grow":
            assert now["state_array_bytes"]==bytes_final and now["peak_state_array_bytes"]==peak
            expected={name:int(xs.sum()) for name,xs in work.items() if name in now}
            expected.update(evidence_resets=L+int(work["evidence_resets_after_closings"].sum()),
                            evidence_reset_writes=5*L+int(work["evidence_reset_writes_after_closings"].sum()),
                            probe_blocks_started=int(work["eligible_probe_windows_started"].sum()),
                            skipped_resident_blocks=int(work["resident_windows_skipped"].sum()),
                            skipped_resident_visits=int(work["resident_pair_skip_visits"].sum()),
                            stopped_capacity_visits=int(work["stopped_full_visits"].sum()))
        else:
            assert now["state_array_bytes"]==now["peak_state_array_bytes"]==base_storage
            expected=dict(forecast_calls=n,update_calls=n,served_pair_products=k*n,served_pair_coefficient_updates=k*n,
                          shadow_pair_products=0,shadow_component_forecasts=0,shadow_evidence_updates=0,reviews=0,admissions=0)
        expected.update(issued_predictions=n,forecast_bit_reads=45*n,validation_bit_reads=45*n,main_slope_updates=45*n,
                        accumulator_updates=n,intercept_updates=n,served_product_operand_reads=2*int(expected["served_pair_products"]),
                        shadow_product_operand_reads=2*int(expected["shadow_pair_products"]))
        audit.check_fields(now,expected)


def check_geometry(report,r):
    grid=feasible_grid(r["routers"])
    total={}
    for a in ("fixed4","grow"):
        geometry=report[a]
        assert geometry["grid_states"]==7776
        added,count=0,0
        for node,ctx in r["contexts"].items():
            selected=ctx["fixed"] if a=="fixed4" else ctx["growth"].selected
            computed=parity_dimensions(grid[node],r["pairs"],selected)
            record=geometry["routes"][str(node)]
            assert len(grid[node])==record["feasible_inputs"]
            start_rank=int(np.linalg.matrix_rank(np.column_stack((np.ones(len(grid[node])),grid[node])),tol=1e-9))
            assert start_rank==record["main_rank"]
            for row,verified in zip(record["terms"],computed,strict=True):
                assert row["pair"]==list(r["pairs"][verified["pair"]])
                assert row["rank_increase"]==int(verified["independent"])
                close(row["max_abs_projection_residual"],verified["max_abs_residual"])
            rank_increase=sum(x["independent"] for x in computed)
            assert record["final_rank"]==start_rank+rank_increase
            added+=rank_increase;count+=len(selected)
        assert geometry["independent_directions_added"]==added and geometry["roster_terms"]==count
        total[a]=dict(trained_pairs=count,independent_directions_added=added)
    return total


def timing_check(timing,n):
    records=timing["passes"]
    assert len(records)>=3 and timing["shared_preparation_ns"]>0
    for i,entry in enumerate(records):
        assert entry["order"]==list(CURRENT[i:]+CURRENT[:i])
    for a in CURRENT:
        for name,fields,scale in (("commission_s",("commission_ns",),1e9),("forecast_us",("forecast_ns",),n*1000),
                                  ("update_us",("update_ns",),n*1000),("total_us",("forecast_ns","update_ns"),n*1000)):
            durations=[sum(row["operation_ns"][a][k] for k in fields)/scale for row in records]
            assert min(durations)>0
            assert timing["summary"][a][name]==dict(median=statistics.median(durations),range=[min(durations),max(durations)])


def audit_stream(key,result,timing):
    ledger=HERE/"ledgers"/(key+".csv.gz")
    assert audit.digest(ledger)==result["ledger_sha256"]
    r=reconstruct(key)
    cut=r["cut"]
    n=len(r["y"])
    assert (result["n"],result["warm_n"])==(n,cut)
    report=result["growth"]
    assert report["reported_work"]==result["final"]["grow"]
    warm_error=check_warm(result,HERE/"ledgers"/(key+"_warm.csv.gz"),r)
    ps,etas,scores,errs_p,errs_eta,bf_error,h,measured=read_ledger(key,ledger,r)
    assert h==result["forecast_logit_sha256"]
    work,probe,memory,peak=expected_work(r)
    verify_counts(result,r,work,memory,peak)
    geometry=check_geometry(result["route_grid_rank"],r)
    al,marginals=events_and_ablation(report,r,ps,etas,measured)
    indices=np.arange(n)
    objs={a:math.fsum(v) for a,v in scores.items()}
    for a,actual in result["loss_nats"].items():
        close(actual,objs[a])
        p=ps[a]
        audit.check_fields(result["actions_at_half"][a],dict(positive_alerts=int((p>=.5).sum()),
                    false_alarms=int(((p>=.5)&(r["y"]==0)).sum()),misses=int(((p<.5)&(r["y"]==1)).sum())))
    old=result["previous_controls"]
    assert old["best_arm"]==BEST[key] and old["n"]==n
    for a,actual in old["loss_nats"].items():
        close(objs[a],actual)
    for a in CURRENT:
        for b in scores:
            delta=math.fsum(scores[a]-scores[b])
            close(delta,result["paired_nats"][a][b])
            close(1000*delta/n,result["paired_nats_per_1000"][a][b])
    period(report["deployment"],indices,r,ps,scores,work,probe,al,marginals)
    first_divergence(report["first_growth_vs_main_divergence"],r,etas,ps,indices)
    months=defaultdict(list)
    for i,t in enumerate(r["stamps"][cut:]):
        months[t.strftime("%Y-%m")].append(i)
    assert months.keys()==report["monthly"].keys()==result["months"].keys()
    for m,ii in months.items():
        idx=np.array(ii)
        period(report["monthly"][m],idx,r,ps,scores,work,probe,al,marginals)
        old_month=result["months"][m]
        assert old_month["n"]==len(ii)
        for a,actual in old_month["loss_nats"].items():
            close(math.fsum(scores[a][idx]),actual)
    assert set(map(int,report["routes"]))==set(r["contexts"])
    for node,ctx in r["contexts"].items():
        idx=ctx["indices"];g=ctx["growth"]
        observed=report["routes"][str(node)]
        period(observed,idx,r,ps,scores,work,probe,al,marginals)
        first_divergence(observed["path_divergence"],r,etas,ps,idx)
        remains=len(idx)%BLOCK if g.shadow[-1]>=0 else 0
        audit.check_fields(observed,dict(final_roster=g.selected,unused_slots=CAP-len(g.selected),
                          incomplete_probe=int(g.shadow[-1]) if remains else None,incomplete_probe_visits=remains))
    audit.check_fields(result["shared_work"],dict(warm_candidate_updates=45*cut,warm_ftrl_tag_updates=8*cut,
                       deployment_ftrl_tag_updates=8*n,main_predicate_bits_materialized=45*(n+cut),
                       bank_route_visits={str(k):int(v) for k,v in Counter(r["routes"]).items()}))
    old_main=json.loads((PREV.parent/"checks/all_bits_real.json").read_text())["streams"][key]
    assert result["main_parity"]["prior_probability_sha256"]==old_main["forecast_sha256"]
    close(result["main_parity"]["prior_loss_nats"],old_main["total_nats"])
    timing_check(timing,n)
    assert len(timing["passes"])==result["passes_with_identical_predictions_and_work"]
    return dict(n=n,warm_n=cut,warm_routes=len(r["contexts"]),sha256=hashlib.sha256(ledger.read_bytes()).hexdigest(),
                probability_vectors_checked=len(ps),core_logits_compared=4*n,max_probability_error=errs_p,max_logit_error=errs_eta,
                max_warm_logit_error=warm_error,warm_pair_scores_checked=len(r["pairs"])*len(r["contexts"]),
                dense_alternative_pairwise_reduction=dict(
                   max_abs_logit_difference=float(np.max(abs(r["alternative_full"]-etas["full"]))),
                   cumulative_loss_minus_registered_nats=math.fsum(np.logaddexp(0,(1-2*r["y"])*r["alternative_full"])-scores["full"])),
                review_evidence_max_abs_error=bf_error,reviews=len(report["reviews"]),admissions=len(report["admissions"]),
                rank=geometry,paired_grow_minus_fixed4_nats=result["paired_nats"]["grow"]["fixed4"],
                full_probability_endpoints=dict(zero=report["deployment"]["rounded_to_zero"]["full"],
                                                one=report["deployment"]["rounded_to_one"]["full"]))


def main():
    parser=argparse.ArgumentParser(description=__doc__,epilog="Reads the four registered source editions and the archived round-seven controls locally. The cached original Italian CO ZIP is optional when its verified complete-hour bundle exists.")
    parser.add_argument("--output",type=Path,help="write the completed verification JSON; default stdout")
    args=parser.parse_args()
    if not __debug__:
        raise RuntimeError("Run without -O to enable the checks")
    result=json.loads((HERE/"results.json").read_bytes())
    timing=json.loads((HERE/"timing.json").read_bytes())
    for filename,field in (("protocol_lock.json","protocol_sha256"),("implementation_lock.json","implementation_sha256")):
        path=HERE/filename
        assert audit.digest(path)==result[field]
        for rel,h in json.loads(path.read_text())["sha256"].items():
            assert audit.digest(ROOT/rel)==h,rel
    names=("i94","beijing","jc","air")
    assert set(names)==set(result["streams"])==set(timing["streams"])
    audits={k:audit_stream(k,result["streams"][k],timing["streams"][k]) for k in names}
    report=dict(status="passed",results_sha256=audit.digest(HERE/"results.json"),timing_sha256=audit.digest(HERE/"timing.json"),
                verifier_sha256=audit.digest(Path(__file__)),checks="Source reconstruction, chronological whole-route AdaGrad, prelabel warm selection and complete candidate-block likelihoods; previous bank probabilities checked against pinned records.",
                streams=audits)
    rendered=json.dumps(report,indent=2,allow_nan=False)+"\n"
    if args.output:
        args.output.write_text(rendered)
    else:
        print(rendered,end="")


if __name__=="__main__":
    main()
