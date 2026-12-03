"""Independent route-clock, forecast, admission and accounting replay."""
from collections import Counter, defaultdict
import argparse
import csv
from dataclasses import dataclass
import gzip
import hashlib
import importlib.util
import json
import math
from pathlib import Path
import statistics
import struct
import sys

import numpy as np


HERE = Path(__file__).resolve().parent
COORD = HERE.parents[1]
ROOT = COORD.parents[1]
R6 = COORD / "round_06/evaluation"
sys.dont_write_bytecode = True
spec = importlib.util.spec_from_file_location("warm_bank_audit",R6/"verify.py")
prior = importlib.util.module_from_spec(spec)
spec.loader.exec_module(prior)
BLOCK, FEATURES, MARGIN = 64,45,math.log(10)


def calendar(visits, schedule):
    """Lay out entire sweeps first, leaving unscheduled blocks explicitly idle."""
    blocks = np.full((visits+BLOCK-1)//BLOCK,-1,dtype=int)
    r = 0
    while True:
        first = FEATURES*(r if schedule=="dense" else r*r)
        if first>=len(blocks):
            return blocks
        count = min(FEATURES,len(blocks)-first)
        blocks[first:first+count] = np.arange(count)
        r += 1


def apply_share(log_weights, width):
    transferred = np.exp(log_weights-np.logaddexp.reduce(log_weights))
    if len(transferred)==width:
        transferred=np.r_[transferred,0.]
    assert len(transferred)==width+1
    return np.log(.95*transferred+.05*np.exp(prior.choice_prior(width)))


@dataclass
class Trace:
    losses: np.ndarray
    served: np.ndarray
    scheduled: np.ndarray
    shadow: np.ndarray
    completed_review: np.ndarray
    after_append_stop: np.ndarray
    share: np.ndarray
    admissions: list
    final_ids: dict

    @classmethod
    def empty(cls,n):
        return cls(np.full(n,np.nan),np.zeros(n,int),np.full(n,-1,int),np.full(n,-1,int),
                   np.zeros(n,bool),np.zeros(n,bool),np.zeros(n,bool),[],{})


def fixed(mode, trace, cut, node, context, bits, coarse):
    prefix, transition = mode.split("_")
    _,rows,center,seeds,rank,_ = context
    ids=rank[:3] if prefix=="three" else rank[:4] if prefix=="four" else list(range(FEATURES))
    incumbent=prior.maths.loss_path(coarse[rows],center)
    exp_losses = [prior.candidate_path(j,rows,bits,coarse,seeds[j])[0] for j in ids]
    losses=np.column_stack((incumbent,*exp_losses))
    mix=prior.choice_prior(len(ids))
    for start in range(0,len(rows),BLOCK):
        local=rows[start:start+BLOCK]-cut
        trace.losses[local],mix=prior.mixture(losses[start:start+BLOCK],mix)
        trace.served[local]=len(ids)
        if len(local)==BLOCK and transition=="share":
            mix=apply_share(mix,len(ids))
            trace.share[local[-1]]=True
    trace.final_ids[str(node)]=ids


def resolve_weakest(ids, rows, start, origins, bits, relative, bases, labels):
    """Use the registered addition order within the arithmetic tie neighborhood."""
    width=len(ids)
    states=np.empty((width,2,5))
    for position,j in enumerate(ids):
        seed,origin=origins[j]
        acquired=rows[origin:start]
        for s in (0,1):
            observed=relative[acquired[bits[acquired,j]==s]]
            states[position,s]=np.cumsum(np.vstack((seed[s],observed)),axis=0)[-1]
    block=rows[start:start+BLOCK]
    score=np.zeros(width)
    for i in block:
        sides=bits[i,ids].astype(int)
        restored=np.vstack((np.zeros(5),states[np.arange(width),sides]))
        weights=np.exp(restored-restored.max(axis=1,keepdims=True))
        b=float(bases[i])
        shifted=1/(1+((1-b)/b)*np.exp(-prior.maths.OFFSETS))
        probs=((weights@shifted)/weights.sum(axis=1))[1:]
        score+=np.log(probs) if labels[i] else np.log1p(-probs)
        states[np.arange(width),sides]+=relative[i]
    return int(np.flatnonzero(score<=score.min()+1e-12)[0])


def sparse(mode, trace, cut, node, context, bits, coarse, numeric):
    schedule,policy=mode.split("_",1)
    _,rows,center,seeds,rank,relative_seeds=context
    ids=rank[:3]
    side_states={j:seeds[j].copy() for j in ids}
    origins={j:(relative_seeds[j],0) for j in ids}
    incumbent=prior.maths.loss_path(coarse[rows],center)
    mix=prior.choice_prior(len(ids))
    for b,scheduled in enumerate(calendar(len(rows),schedule)):
        start=b*BLOCK
        segment=rows[start:start+BLOCK]
        local=segment-cut
        stopped=(policy in ("append","append_once") and len(ids)==4) or len(ids)==FEATURES
        probe=int(scheduled) if not stopped and scheduled>=0 and scheduled not in ids else None
        trace.scheduled[local],trace.served[local]=scheduled,len(ids)
        trace.after_append_stop[local]=stopped
        components=[]
        for j in ids:
            observed,side_states[j]=prior.candidate_path(j,segment,bits,coarse,side_states[j])
            components.append(observed)
        trace.losses[local],mix=prior.mixture(np.column_stack((incumbent[start:start+BLOCK],*components)),mix)
        if probe is None:
            continue
        trace.shadow[local]=probe
        challenge,acquired=prior.candidate_path(probe,segment,bits,coarse,np.zeros((2,5)))
        if len(segment)<BLOCK:
            continue
        last=local[-1]
        trace.completed_review[last]=True
        resident=[math.fsum(path) for path in components]
        worst=int(np.flatnonzero(np.asarray(resident)>=max(resident)-1e-12)[0])
        shadow_loss=math.fsum(challenge)
        if max(resident)-shadow_loss>=MARGIN and sum(max(resident)-ll<1e-8 for ll in resident)>1:
            worst=resolve_weakest(ids,rows,start,origins,bits,*numeric)
        gain=resident[worst]-shadow_loss
        if gain>=MARGIN:
            before=ids.copy()
            if policy.startswith("append"):
                outgoing=None
                ids.append(probe)
            else:
                outgoing=ids[worst]
                ids[worst]=probe
                del side_states[outgoing]
            side_states[probe]=acquired
            origins[probe]=(np.zeros((2,5)),start)
            trace.admissions.append(dict(case=int(last)+1,route=node,route_visit=start+BLOCK,
                                         incoming=probe,outgoing=outgoing,before=before,after=ids.copy(),
                                         gain_nats=gain))
            if policy=="reset":
                mix=prior.choice_prior(len(ids))
        if policy!="reset":
            mix=apply_share(mix,len(ids))
            trace.share[last]=True
    trace.final_ids[str(node)]=ids


def additive_select(z,base,y):
    """Fit the null at each step. Score each extension via its Schur complement."""
    logit=np.log(base)-np.log1p(-base)
    x=np.ones((len(base),1))
    selected=[]
    for _ in range(4):
        w=np.zeros(x.shape[1])
        for attempt in range(60):
            eta=logit+x@w
            p=np.exp(-np.logaddexp(0,-eta))
            weight=p*(1-p)
            residual=y-p
            gradient=x.T@residual-w
            hess=x.T@(weight[:,None]*x)+np.eye(len(w))
            if np.max(np.abs(gradient))<1e-7:
                break
            step=np.linalg.solve(hess,gradient)
            base_loss=np.logaddexp(0,eta).sum()-y@eta+w@w/2
            for backoff in range(32):
                candidate=w+step*(.5**backoff)
                eta1=logit+x@candidate
                objective=np.logaddexp(0,eta1).sum()-y@eta1+candidate@candidate/2
                if objective<=base_loss+1e-11:
                    w=candidate
                    break
            else:
                raise AssertionError("Unsuccessful additive Newton step")
        else:
            raise AssertionError("Additive commissioning did not converge")
        cross=x.T@(weight[:,None]*z)
        score=(z.T@residual)**2/(1+weight.sum()-np.sum(cross*np.linalg.solve(hess,cross),axis=0))
        score=np.round(score,12)
        score[selected]=-np.inf
        chosen=int(np.argmax(score))
        selected.append(chosen)
        x=np.column_stack((x,z[:,chosen]))
    return selected


def additive(bits,bases,labels,cut,warm):
    routers={}
    for event in warm["route_splits"]:
        row=bits[event["sample"]-1]
        node=0
        while node in routers:
            col,left=routers[node]
            node=left+int(row[col])
        routers[node]=(event["feature"],2*len(routers)+1)
    terminal=[]
    for row in bits:
        node=0
        while node in routers:
            col,left=routers[node]
            node=left+int(row[col])
        terminal.append(node)
    terminal=np.asarray(terminal)
    path=np.empty(len(bits))
    selection={}
    for node in np.unique(terminal):
        ix=np.flatnonzero(terminal==node)
        wrows=ix[ix<cut]
        ids=additive_select(2.*bits[wrows]-1,bases[wrows],labels[wrows])
        selection[str(node)]=ids
        z=np.column_stack((np.ones(len(ix)),2.*bits[ix][:,ids]-1))
        slopes=np.zeros(5)
        grad_acc=1.
        for row,signed in zip(ix,z):
            b=bases[row]
            eta=math.log(b)-math.log1p(-b)+float(slopes@signed)
            p=1./(1.+math.exp(-eta))
            y=labels[row]
            path[row]=-math.log(p) if y else -math.log1p(-p)
            g=y-p
            grad_acc+=g*g
            slopes+=.2*g/math.sqrt(grad_acc)*signed
    return path[cut:],selection,terminal[cut:]


def reconstruct(key,names):
    stamps,bits,logits,labels,cut=prior.inputs(key)
    bases,_,_=prior.direct_ftrl(stamps,bits,labels,cut)
    coarse,contexts,warm,relative=prior.partition(bits,logits,labels,cut,bases)
    n=len(labels)-cut
    fixed_modes={"fixed3":"three_bayes","fixed4":"four_bayes","full":"full_bayes",
                 "fixed3_share":"three_share","fixed4_share":"four_share","full_share":"full_share"}
    traces={a:Trace.empty(n) for a in names if a in fixed_modes or a.startswith(("dense_","square_"))}
    routes=np.full(n,-1,int)
    visits=np.zeros(n,int)
    ranks={}
    depths=np.zeros(n,int)
    for node,context in contexts.items():
        _,indices,_,_,rank,_=context
        local=indices-cut
        routes[local]=node
        depths[local]=len(context[0])
        visits[local]=np.arange(1,len(indices)+1)
        ranks[str(node)]=rank
        for name,trace in traces.items():
            if name.startswith(("dense_","square_")):
                sparse(name,trace,cut,node,context,bits,coarse,(relative,bases,labels))
            else:
                fixed(fixed_modes[name],trace,cut,node,context,bits,coarse)
    assert min(routes)>=0 and min(visits)==1
    for t in traces.values():
        assert np.isfinite(t.losses).all()
        t.admissions.sort(key=lambda e:e["case"])
    add,chosen,routed=additive(bits,bases,labels,cut,warm)
    assert np.array_equal(routed,routes)
    return dict(t=stamps,cut=cut,y=labels,warm=warm,ranks=ranks,routes=routes,visits=visits,traces=traces,depths=depths,
                additive_losses=add,additive_selected=chosen,ftrl=-coarse[cut:,2])


PAIRS=("share","reset","append")
SEARCHES=tuple(s+"_"+p for p in PAIRS for s in ("dense","square"))
FIXED=("fixed3","fixed4","full","fixed3_share","fixed4_share","full_share")
METERED=tuple("metered_"+a for a in FIXED)
ARMS=("ftrl",*SEARCHES,*FIXED,"additive",*METERED,"legacy")
TRACE_FIELDS=("served","slot","scheduled","probe","review","admit","evict")


def trace_work(name,trace,r):
    n=len(trace.served)
    v=r["visits"]
    routes=r["routes"]
    stamps=r["t"][r["cut"]:]
    present=trace.shadow>=0
    active=~trace.after_append_stop
    slot=trace.scheduled
    sweep_starts=(v%BLOCK==1)&(slot==0)
    sweep_ends=(v%BLOCK==0)&(slot==FEATURES-1)
    promoted=np.zeros(n,bool)
    repeated=np.zeros(n,bool)
    warm_return=np.zeros(n,bool)
    reacquired=np.zeros(n,bool)
    prior_events=defaultdict(list)
    metadata=[]
    for e in trace.admissions:
        ix=e["case"]-1
        j,node=e["incoming"],e["route"]
        promoted[ix]=True
        earlier=prior_events[node]
        repeated[ix]=any(previous["incoming"]==j for previous in earlier)
        warm_return[ix]=j in r["ranks"][str(node)][:3]
        removals=[previous for previous in earlier if previous["outgoing"]==j]
        reacquired[ix]=bool(removals)
        last=removals[-1]["route_visit"] if removals else 0
        last_stamp=stamps[removals[-1]["case"]-1].isoformat() if removals else None
        opportunities=np.flatnonzero((routes==node)&(v>last)&(v<=e["route_visit"])&(trace.shadow==j))
        assert len(opportunities)>0
        first=opportunities[0]
        metadata.append(dict(arm=name,case=ix+1,timestamp=stamps[ix].isoformat(),route=node,
                       local_visit=e["route_visit"],incoming=j,outgoing=e["outgoing"],before=e["before"],after=e["after"],
                       first_explicit_admission=not repeated[ix],returning_warm_feature=bool(warm_return[ix]),
                       readmission_after_eviction=bool(reacquired[ix]),last_eviction_timestamp=last_stamp,
                       earliest_eligible_local_visit=last+1,local_visits_since_eviction_or_deployment=e["route_visit"]-last,
                       first_probe_visit_since_absence=int(v[first]),first_probe_timestamp_since_absence=stamps[first].isoformat(),
                       probe_visits_since_absence=len(opportunities),complete_reviews_since_absence=int(trace.completed_review[opportunities].sum()),
                       first_possible_served_local_visit=e["route_visit"]+1,
                       subsequent_served_forecast_observed=bool(max(v[routes==node])>e["route_visit"])))
        earlier.append(e)
    ones=np.ones(n,dtype=bool)
    work=dict(forecast_calls=ones,update_calls=ones,served_candidate_forecasts=trace.served,served_candidate_updates=trace.served,
              proposal_forecasts=present,proposal_updates=present,candidate_forecasts=trace.served+present,
              candidate_updates=trace.served+present,proposal_reviews=trace.completed_review,promotions=promoted,
              share_transitions=trace.share,prior_resets=promoted&name.endswith("_reset"),
              resident_opportunity_skips=active&(slot>=0)&~present,idle_between_sweeps=active&(slot<0),
              stopped_search_visits=~active,nominal_sweep_starts=sweep_starts,nominal_sweep_completions=sweep_ends,
              seeking_sweep_starts=active&sweep_starts,seeking_sweep_completions=active&sweep_ends,
              probe_windows_started=present&(v%BLOCK==1),first_explicit_admissions=promoted&~repeated,
              repeat_explicit_admissions=repeated,warm_feature_readmissions=warm_return,readmissions_after_eviction=reacquired,
              cold_first_service=promoted&~reacquired,visits_with_four_residents=trace.served==4)
    skipped=active&(slot>=0)&~present
    evaluated=trace.served+present
    work.update(suppressed_resident_windows_started=skipped&(v%BLOCK==1),
                suppressed_resident_windows_completed=skipped&(v%BLOCK==0),
                incumbent_forecasts=ones,incumbent_updates=ones,
                forecast_candidate_bit_reads=evaluated,update_candidate_bit_reads=evaluated,
                offset_weight_updates=5*(evaluated+1),mixture_forecast_terms=1+trace.served,
                mixture_score_updates=1+trace.served,proposal_score_additions=present*(1+trace.served),
                review_score_reads=(2*trace.served+2)*trace.completed_review,
                mixture_transition_entries=trace.share*(1+trace.served+(promoted&name.endswith("append"))))
    return work,metadata


def check_groups(name,obs,idx,losses,work,r):
    y=r["y"][r["cut"]:]
    prior.check_fields(obs,dict(n=len(idx),positive=int(y[idx].sum())))
    for arm,score in obs["loss_nats"].items():
        prior.close(score,math.fsum(losses[arm][idx]))
    for arm,reported in obs["work"].items():
        expected={k:int(v[idx].sum()) for k,v in work[arm].items()}
        assert reported==expected,(name,arm,reported,expected)
    for p,reported in obs["contrasts"].items():
        dense,square="dense_"+p,"square_"+p
        dx=math.fsum(losses[square][idx]-losses[dense][idx])
        prior.close(dx,reported["square_minus_dense_loss_nats"])
        prior.close(1000*dx/len(idx),reported["square_minus_dense_nats_per_1000"])
        for label,k in (("probe","proposal_forecasts"),("candidate","candidate_forecasts")):
            difference=int(work[dense][k][idx].sum()-work[square][k][idx].sum())
            assert reported["dense_minus_square_"+label+"_pairs"]==difference
            ratio=reported["nats_per_avoided_"+label+"_pair"]
            if difference>0:
                prior.close(dx/difference,ratio)
            else:
                assert ratio is None
        saving=reported["dense_minus_square_candidate_pairs"]
        relation=("tie" if saving==0 and dx==0 else "square_dominates" if saving>=0 and dx<=0
                  else "dense_dominates" if saving<=0 and dx>=0 else "tradeoff")
        assert reported["loss_total_work_comparison"]==relation


def read_ledgers(key,r,path):
    prev=R6/"ledgers"/(key+".csv.gz")
    n=len(r["routes"])
    cut=r["cut"]
    exp={a:t.losses for a,t in r["traces"].items()}
    exp.update(additive=r["additive_losses"],ftrl=r["ftrl"])
    exp.update({a:exp[a.removeprefix("metered_")] for a in METERED})
    losses={a:np.empty(n) for a in ARMS}
    errs=dict.fromkeys(ARMS,0.)
    pointer={a:iter(t.admissions) for a,t in r["traces"].items() if a in SEARCHES}
    next_event={a:next(k,None) for a,k in pointer.items()}
    current={a:{k:tuple(ids[:3]) for k,ids in r["ranks"].items()} for a in SEARCHES}
    h=hashlib.sha256()
    pack=struct.Struct(">"+"d"*len(ARMS))
    metered=dict.fromkeys(FIXED,0.)
    first_unequal={p:{} for p in PAIRS}
    matched_until=Counter()
    with gzip.open(path,"rt",newline="") as f,gzip.open(prev,"rt",newline="") as previous:
        reader=csv.DictReader(f)
        # Support either ledger probability prefix from the registered interface.
        cols={a:"p_"+a if "p_"+a in reader.fieldnames else a+"_p" for a in ARMS}
        for i,row,base in zip(range(n),reader,csv.DictReader(previous),strict=True):
            y=int(r["y"][cut+i])
            route=str(r["routes"][i])
            visit=r["visits"][i]
            assert (int(row["y"]),row["timestamp"],row["route"],int(row["local_visit"]))==(
                   y,r["t"][cut+i].isoformat(),route,visit)
            assert (base["timestamp"],base["y"],base["route"],int(base["sample"]))==(row["timestamp"],row["y"],route,cut+i+1)
            if "sample" in row:
                assert int(row["sample"])==cut+i+1
            ps={a:float(row[cols[a]]) for a in ARMS}
            h.update(pack.pack(*ps.values()))
            for a in FIXED:
                metered[a]=max(metered[a],abs(ps[a]-ps["metered_"+a]))
            for a,p in ps.items():
                assert 0<p<1
                if a=="legacy":
                    expected=float(base["p_adaptive"])
                else:
                    value=exp[a][i]
                    expected=math.exp(-value) if y else -math.expm1(-value)
                err=abs(expected-p)
                assert err<1e-9,(key,a,i+1,visit,p,expected)
                errs[a]=max(errs[a],err)
                losses[a][i]=-math.log(p) if y else -math.log1p(-p)
            for a in SEARCHES:
                tr=r["traces"][a]
                e=next_event[a]
                won=e is not None and e["case"]==i+1
                roster=current[a][route]
                assert tuple(map(int,row[a+"_served"].split(",")))==roster
                assert len(roster)==tr.served[i]
                def optional(j):
                    return "" if j is None or j<0 else str(j)
                check=dict(slot=tr.scheduled[i],scheduled=-1 if tr.after_append_stop[i] else tr.scheduled[i],
                           probe=tr.shadow[i],review=int(tr.completed_review[i]),
                           admit=e["incoming"] if won else None,evict=e["outgoing"] if won else None)
                for k,j in check.items():
                    assert row[a+"_"+k]==optional(j),(key,a,i+1,k,j,row[a+"_"+k])
                if won:
                    assert tuple(e["before"])==roster
                    current[a][route]=tuple(e["after"])
                    next_event[a]=next(pointer[a],None)
            if visit<=2*BLOCK*FEATURES:
                for suffix in PAIRS:
                    a,b="dense_"+suffix,"square_"+suffix
                    assert row[cols[a]]==row[cols[b]]
                    assert all(row[a+"_"+field]==row[b+"_"+field] for field in TRACE_FIELDS)
            for suffix in PAIRS:
                if route in first_unequal[suffix]:
                    continue
                a,b="dense_"+suffix,"square_"+suffix
                assert row[cols[a]]==row[cols[b]] and row[a+"_served"]==row[b+"_served"]
                if row[a+"_probe"]!=row[b+"_probe"]:
                    first_unequal[suffix][route]=dict(case=i+1,local_visit=int(visit),timestamp=row["timestamp"])
                else:
                    assert all(row[a+"_"+f]==row[b+"_"+f] for f in ("review","admit","evict"))
                    matched_until[suffix]+=1
    all_routes=set(map(str,r["routes"]))
    matched_work={k:dict(equal_rows_before_first_different_probe=matched_until[k],
                         entirely_equal_routes=sorted(all_routes-first_unequal[k].keys()),
                         first_different_executed_probe_by_route=v) for k,v in first_unequal.items()}
    return losses,errs,h.hexdigest(),metered,matched_work


def check_route_states(obs,idx,r,node,work):
    v=r["visits"]
    stamps=r["t"][r["cut"]:]
    final=idx[-1]
    for a,state in obs["policy_states"].items():
        t=r["traces"][a]
        probe_wip=t.shadow[final]>=0 and not t.completed_review[final]
        prior.check_fields(state,dict(initial_roster=r["ranks"][str(node)][:3],final_roster=t.final_ids[str(node)],
                                final_probe_feature_if_incomplete=int(t.shadow[final]) if probe_wip else None,
                                final_partial_probe_visits=int(v[final])%BLOCK if probe_wip else 0))
        milestones={}
        for label,mask in [("first_actual_probe",t.shadow>=0),("first_actual_review",t.completed_review),
                           ("first_admission",work[a]["promotions"]),("first_readmission_after_eviction",work[a]["readmissions_after_eviction"])]:
            first=idx[mask[idx]][:1]
            if len(first):
                k=first[0]
                milestones[label]=dict(local_visit=int(v[k]),timestamp=stamps[k].isoformat(),feature=int(t.shadow[k]))
        assert state["milestones"]==milestones


def audit_schedules(obs,r,losses,work,details):
    times=r["t"][r["cut"]:]
    y=r["y"][r["cut"]:]
    n=len(times)
    months=defaultdict(list)
    for i,t in enumerate(times):
        months[t.strftime("%Y-%m")].append(i)
    routes=r["routes"]
    lengths=Counter(map(str,routes))
    prefix=r["visits"]<=2*FEATURES*BLOCK
    dep=obs["deployment"]
    prior.check_fields(dep,dict(n=n,positive=int(y.sum()),first=times[0].isoformat(),last=times[-1].isoformat(),
                                visits_by_route=dict(lengths),local_shared_prefix=2*FEATURES*BLOCK,
                                exact_dense_square_shared_prefix_rows={p:int(prefix.sum()) for p in PAIRS}))
    assert set(dep["routes_wholly_in_common_prefix"])=={k for k,v in lengths.items() if v<=2*FEATURES*BLOCK}
    stream=dict(n=n,positive=int(y.sum()),work=obs["work"],loss_nats=dep["loss_nats"],contrasts=obs["contrasts"])
    check_groups("full deployment",stream,np.arange(n),losses,work,r)
    assert set(obs["monthly"])==set(months)
    for key,rows in months.items():
        check_groups(key,obs["monthly"][key],np.array(rows),losses,work,r)
    assert set(obs["routes"])==set(lengths)
    for node in np.unique(routes):
        record=obs["routes"][str(node)]
        rows=np.flatnonzero(routes==node)
        check_groups(node,record,rows,losses,work,r)
        check_route_states(record,rows,r,node,work)
        if len(rows)<=2*FEATURES*BLOCK:
            for p in PAIRS:
                d,s="dense_"+p,"square_"+p
                assert record["work"][d]==record["work"][s]
                assert record["policy_states"][d]==record["policy_states"][s]
                assert np.array_equal(losses[d][rows],losses[s][rows])
    wanted={(e["arm"],e["case"]):e for lst in details.values() for e in lst}
    assert len(wanted)==len(obs["admissions"])
    for event in obs["admissions"]:
        assert event==wanted.pop((event["arm"],event["case"])),event
    assert not wanted


def search_work(a,r,counters):
    trace=r["traces"][a]
    n=len(trace.served)
    extra={k:np.zeros(n,int) for k in ("schedule_checks","membership_comparisons","review_score_reads",
                                        "mixture_transition_entries")}
    extra["forecast_route_decisions"]=extra["update_route_decisions"]=r["depths"]
    extra["review_score_reads"]=(2*trace.served+2)*trace.completed_review
    extra["mixture_transition_entries"]=trace.share*(trace.served+1+(counters["promotions"]&a.endswith("append")))
    changes=Counter()
    route_memory={}
    initial=Counter()
    final_challengers={}
    by_case={e["case"]-1:e for e in trace.admissions}
    def prepare(ids,slot,stopped):
        size=(len(ids)*12+6)*8
        if stopped:
            return 0,0,None,size
        if slot==-1:
            return 1,0,None,size
        if slot in ids:
            return 1,ids.index(slot)+1,None,size
        return 1,len(ids),int(slot),size+(len(ids)+11)*8
    for node,rank in r["ranks"].items():
        ix=np.flatnonzero(r["routes"]==int(node))
        boundary=calendar(len(ix)+BLOCK,a.split("_")[0])
        ids=rank[:3]
        check,look,probe,size=prepare(ids,boundary[0],False)
        initial["schedule_checks"]+=check
        initial["membership_comparisons"]+=look
        route_memory[node]=size
        for v in range(BLOCK,len(ix)+1,BLOCK):
            k=int(ix[v-1])
            if k in by_case:
                ids=by_case[k]["after"]
            stopped=a.endswith("append") and len(ids)==4
            check,look,probe,after=prepare(ids,boundary[v//BLOCK],stopped)
            extra["schedule_checks"][k]=check
            extra["membership_comparisons"][k]=look
            changes[k]+=after-size
            size=after
        final_challengers[node]=probe
    initial_bytes=sum(route_memory.values())
    after_bytes=peak=initial_bytes
    for k,delta in sorted(changes.items()):
        after_bytes+=delta
        peak=max(peak,after_bytes)
    return extra,initial,initial_bytes,after_bytes,peak,final_challengers


def control_work(a,r):
    n=len(r["routes"])
    ones=np.ones(n,int)
    k=4 if a=="additive" or "4" in a else 3 if "3" in a else 45
    bank=ones*(a!="additive")
    adds=ones*(a=="additive")
    depth=r["depths"]
    share=ones*(a.endswith("share"))*(r["visits"]%BLOCK==0)
    extra=dict(forecast_calls=ones,update_calls=ones,candidate_forecasts=k*bank,candidate_updates=k*bank,
               served_candidate_forecasts=k*bank,served_candidate_updates=k*bank,
               incumbent_forecasts=bank,incumbent_updates=bank,offset_weight_updates=5*(k+1)*bank,
               mixture_score_updates=(k+1)*bank)
    if a.startswith("metered_"):
        extra.update(mixture_forecast_terms=(k+1)*bank,forecast_candidate_bit_reads=k*bank,
                     update_candidate_bit_reads=k*bank,forecast_route_decisions=depth,update_route_decisions=depth,
                     share_transitions=share,mixture_transition_entries=(k+1)*share)
    else:
        extra.update(candidate_pairs=k*bank,resident_pairs=k*bank,candidate_offset_forecast_terms=5*k*bank,
                     candidate_offset_weight_updates=5*k*bank,incumbent_offset_forecast_terms=5*bank,
                     incumbent_offset_weight_updates=5*bank,forecast_selected_bit_reads=k*ones,
                     update_selected_bit_reads=k*adds,forecast_route_bit_reads=depth,
                     update_route_bit_reads=depth*adds,raw_input_feature_reads=k*(ones+adds)+depth*(1+adds),
                     cached_candidate_side_reads_at_update=k*bank,additive_slope_updates=4*adds,
                     additive_bias_updates=adds,additive_common_accumulator_updates=adds,
                     additive_dot_product_terms=4*adds,share_boundaries=share)
    return extra


def legacy_work(key,result,r):
    """The prior audit sealed the legacy admission history and all probabilities."""
    archived=json.loads((R6/"results.json").read_text())["streams"][key]
    verified=json.loads((R6/"verification.json").read_text())
    assert prior.digest(R6/"results.json")==verified["results_sha256"]
    assert prior.digest(R6/"ledgers"/(key+".csv.gz"))==archived["ledger_sha256"]==verified["streams"][key]["ledger_sha256"]
    for now,prev in (("initial","accounting_initial"),("final","accounting_final")):
        original=archived[prev]["adaptive"].copy()
        original["mode"]="legacy"
        prior.check_fields(result[now]["legacy"],original)
    n=len(r["routes"])
    ones=np.ones(n,int)
    reviews=(r["visits"]%BLOCK==0).astype(int)
    promoted=np.zeros(n,int)
    comparisons=np.zeros(n,int)
    events={e["case"]-1:e for e in archived["events"] if e["arm"]=="adaptive"}
    for node,rank in r["ranks"].items():
        ids=rank[:3]
        challenger=rank[3]
        for k in np.flatnonzero((r["routes"]==int(node))&reviews):
            if k in events:
                assert ids==events[k]["before"]
                ids=events[k]["after"]
                promoted[k]=1
            while True:
                challenger=(challenger+1)%FEATURES
                comparisons[k]+=ids.index(challenger)+1 if challenger in ids else len(ids)
                if challenger not in ids:
                    break
    visits=sum(map(int,promoted))
    assert result["final"]["legacy"]["prior_resets"]==visits
    return dict(forecast_calls=ones,update_calls=ones,candidate_forecasts=4*ones,candidate_updates=4*ones,
                incumbent_forecasts=ones,incumbent_updates=ones,served_candidate_forecasts=3*ones,
                served_candidate_updates=3*ones,proposal_forecasts=ones,proposal_updates=ones,
                proposal_reviews=reviews,proposal_score_additions=4*ones,review_score_reads=5*reviews,
                proposal_membership_comparisons=comparisons,proposal_score_reset_writes=4*reviews,
                proposal_side_reset_writes=10*reviews,mixture_forecast_terms=4*ones,mixture_score_updates=4*ones,
                forecast_route_decisions=r["depths"],update_route_decisions=r["depths"],forecast_candidate_bit_reads=4*ones,
                update_candidate_bit_reads=4*ones,offset_weight_updates=25*ones,promotions=promoted,prior_resets=promoted,
                promotion_side_copy_writes=10*promoted,mixture_reset_writes=5*promoted)


def check_models(result,r,work):
    extra={}
    leaves=len(r["ranks"])
    for a in SEARCHES:
        final=result["final"][a]
        first=result["initial"][a]
        trace=r["traces"][a]
        additional,initial,initial_bytes,final_bytes,peak,challengers=search_work(a,r,work[a])
        for k,value in initial.items():
            assert first[k]==value,(a,k,value,first[k])
        for k,x in additional.items():
            assert final[k]-first[k]==int(x.sum()),(a,k,final[k]-first[k],int(x.sum()))
        assert first["state_array_bytes"]==initial_bytes and final["state_array_bytes"]==final_bytes
        assert final["peak_state_array_bytes"]==peak
        assert final["challengers"]==challengers
        assert first["selected"]=={k:v[:3] for k,v in r["ranks"].items()}
        assert first["commission"]==final["commission"]==dict(ranked_candidates=leaves*45,ranking_offset_entries=leaves*450,
                                                               selection_scan_entries=3*leaves*45)
        assert final["selected"]==trace.final_ids and final["route_visits"]==dict(Counter(map(str,r["routes"])))
        assert result["schedule"]["reported_work"][a]==final
        shared={k:x for k,x in work[a].items() if k in final and isinstance(final[k],int)}
        prior.check_fields(final,{k:int(x.sum()) for k,x in shared.items()})
        extra[a]={**shared,**additional}
    for a in (*FIXED,*METERED,"additive"):
        final=result["final"][a]
        actual_ids=r["additive_selected"] if a=="additive" else r["traces"][a.removeprefix("metered_")].final_ids
        assert result["initial"][a]["selected"]==final["selected"]==actual_ids
        width=len(next(iter(actual_ids.values())))
        is_add=a=="additive"
        compact=width!=FEATURES and not is_add
        rank=45*leaves*int(compact)
        if a.startswith("metered_"):
            storage=8*leaves*(12*width+6)
            assert final["commission"]==dict(ranked_candidates=rank,ranking_offset_entries=10*rank,
                                             selection_scan_entries=width*rank)
        else:
            clock=8*(2*leaves-1) if a.endswith("_share") else 0
            storage=(64*leaves if is_add else 8*(5+width+leaves*(6+11*width+width*int(compact))))+clock
            warm=r["cut"] if is_add else 0
            prior.check_fields(final["commission"],dict(ranked_candidates=rank,candidate_warm_offset_entries_ranked=10*rank,
                              warm_candidate_selection_scan_entries=width*rank,warm_incumbent_offset_values_retained=5*leaves*int(not is_add),
                              warm_candidate_side_values_retained=10*leaves*width*int(not is_add),
                              additive_selection_rows=warm,additive_warm_dictionary_input_values=45*warm,additive_ridge_selection_rounds=4*leaves*int(is_add),
                              additive_warm_score_vector_entries=4*leaves*45*int(is_add),additive_warm_label_updates_after_selection=warm,
                              additive_warm_slope_updates_after_selection=4*warm,warm_dense_signed_design_bytes_across_routes=8*45*warm))
        assert result["initial"][a]["state_array_bytes"]==final["state_array_bytes"]==final["peak_state_array_bytes"]==storage
        extra[a]=control_work(a,r)
        for k,values in extra[a].items():
            if k in final:
                assert final[k]==int(values.sum()),(a,k,final[k],int(values.sum()))
    return extra


def check_timings(report,n):
    passes=report["raw_passes"]
    assert len(passes)>=3
    heads=ARMS[1:]
    for i,p in enumerate(passes):
        pivot=(i*7)%len(heads)
        assert p["order"]==list(heads[pivot:]+heads[:pivot])
    assert all(v>0 for v in report["shared_ftrl_and_warm_ns"].values())
    for a in heads:
        for op,fields,divisor in (("forecast_us_per_case",("forecast_ns",),n*1000),("update_us_per_case",("update_ns",),n*1000),
                                  ("total_us_per_case",("forecast_ns","update_ns"),n*1000),("commission_us",("commission_ns",),1000)):
            values=[sum(p["heads"][a][k] for k in fields)/divisor for p in passes]
            assert min(values)>0
            assert report["calls"][a][op]==dict(median=statistics.median(values),range=[min(values),max(values)])


def audit_stream(key,result,timing):
    ledger=HERE/"ledgers"/(key+".csv.gz")
    assert prior.digest(ledger)==result["ledger_sha256"]
    r=reconstruct(key,ARMS)
    n=len(r["routes"])
    assert (result["warm_n"],result["n"],result["start"],result["end"])==(
            r["cut"],n,r["t"][r["cut"]].isoformat(),r["t"][-1].isoformat())
    assert result["passes_with_identical_numerics"]==len(timing["raw_passes"])
    w=r["cut"]
    shared=result["shared_work"]
    prior.check_fields(shared,dict(warm_cases=w,deployment_cases=n,warm_router_leaves=len(r["ranks"]),
                      warm_candidate_side_updates=w*45,warm_candidate_offset_updates=w*45*5,
                      warm_null_grid_updates=w*33,warm_ftrl_tag_reads=w*8,warm_ftrl_tag_updates=w*8,
                      deployment_ftrl_tag_reads=n*8,deployment_ftrl_tag_updates=n*8,
                      dictionary_bits_materialized=45*(n+w)))
    for event,expected in zip(shared["warm_tree_events"],r["warm"]["route_splits"],strict=True):
        prior.check_fields(event,{k:v for k,v in expected.items() if k not in ("threshold","log_evidence")})
        prior.close(event["threshold"],expected["threshold"])
        prior.close(event["log_evidence"],expected["log_evidence"])
    scores,errors,sha,matched,matched_work=read_ledgers(key,r,ledger)
    assert sha==result["all_forecasts_sha256"] and matched==result["native_metered_max_abs_probability_difference"]
    work,details={},{}
    for a in SEARCHES:
        work[a],details[a]=trace_work(a,r["traces"][a],r)
    audit_schedules(result["schedule"],r,scores,work,details)
    counters=check_models(result,r,work)
    counters["legacy"]=legacy_work(key,result,r)
    months=defaultdict(list)
    for i,t in enumerate(r["t"][r["cut"]:]):
        months[t.strftime("%Y-%m")].append(i)
    assert months.keys()==result["months"].keys()
    for a in ARMS:
        prior.close(math.fsum(scores[a]),result["loss_nats"][a])
    for month,observed in result["months"].items():
        ix=np.asarray(months[month])
        assert observed["n"]==len(ix)
        for a in ARMS:
            prior.close(math.fsum(scores[a][ix]),observed["loss_nats"][a])
        for a,operations in observed["model_operations"].items():
            for k,values in counters.get(a,{}).items():
                if "resident" in k or "width" in k or k not in result["final"][a]:
                    continue
                assert operations.get(k,0)==int(values[ix].sum()),(month,a,k)
    check_timings(timing,n)
    return dict(warm_n=r["cut"],n=n,ledger_sha256=prior.digest(ledger),all_forecasts_sha256=sha,
                forecasts_compared=n*len(scores),max_probability_error=errors,
                rows_on_matched_route_prefix=int((r["visits"]<=2*BLOCK*FEATURES).sum()),
                causal_pair_prefix=matched_work,
                admissions={a:len(e) for a,e in details.items()},partial_probe_visits={
                    a:int(work[a]["proposal_forecasts"].sum()-BLOCK*work[a]["proposal_reviews"].sum()) for a in SEARCHES},
                primary=result["schedule"]["contrasts"]["share"])


def main():
    parser=argparse.ArgumentParser(
        description="Verify round-seven official local ledgers, hashes, losses, route windows and work. Reads the cached original Italian ZIP when present, otherwise checks the locked full hourly bundle.",
        epilog="Default output is JSON on stdout. No downloads or network access are used.")
    parser.add_argument("--output",type=Path,help="write the completed verification JSON to this path")
    args=parser.parse_args()
    if not __debug__:
        raise RuntimeError("Run without -O to enable all numerical and chronological checks")
    result=json.loads((HERE/"results.json").read_text())
    timing=json.loads((HERE/"timing.json").read_text())
    for name,field in (("protocol_lock.json","registration_sha256"),("implementation_lock.json","implementation_sha256")):
        p=HERE/name
        assert prior.digest(p)==result[field]
        for rel,h in json.loads(p.read_text())["sha256"].items():
            assert prior.digest(ROOT/rel)==h,rel
    stream_names=("i94","beijing","jc","air")
    assert set(result["streams"])==set(timing["streams"])==set(stream_names)
    output={k:audit_stream(k,result["streams"][k],timing["streams"][k]) for k in stream_names}
    receipt=json.dumps(dict(status="passed",results_sha256=prior.digest(HERE/"results.json"),
                          timing_sha256=prior.digest(HERE/"timing.json"),verifier_sha256=prior.digest(Path(__file__)),
                          original_italian_zip_present=Path("/tmp/growth-r06-air-quality/air-quality.zip").is_file(),
                          prior_verifier_sha256=prior.digest(R6/"verify.py"),
                          source_and_probability_method="Independent cut, warm routing, absolute evidence by window and ordered local clocks. Legacy probabilities checked against independently verified round-six ledger.",
                          streams=output),indent=2,allow_nan=False)
    if args.output:
        args.output.write_text(receipt+"\n")
    else:
        print(receipt)


if __name__=="__main__":
    main()
