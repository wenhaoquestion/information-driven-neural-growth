"""Independently rebuild all 120 streams, four search histories and ten predictor paths."""
from collections import Counter
from contextlib import ExitStack
import ctypes
import hashlib
import importlib.util
import json
import math
from pathlib import Path
import random
import subprocess
import tempfile

import numpy as np

HERE=Path(__file__).resolve().parent
ROOT=HERE.parents[3]
OUT=HERE/"results"
PRIOR=HERE.parents[1]/"round_10/prototype/check_ledgers.py"
spec=importlib.util.spec_from_file_location("independent_r10",PRIOR)
prev=importlib.util.module_from_spec(spec)
spec.loader.exec_module(prev)
J,WARM,T,ONSET=12,384,12288,2049
PAIRS=prev.PAIRS
M=len(PAIRS)
GATED=("selected","blind","explicit")
SEARCH=GATED+("exact",)
ARMS=GATED+("rank1","rank2","cut","exact","linear","full_scaled","base")
LAWS=("strong_disjoint","weak_disjoint","linear_c","reverse_ab","stationary")
SEEDS=tuple(range(91100,91124))
FOLLOW=(("selected","blind"),("selected","explicit"),("blind","explicit"),("selected","rank1"),("selected","rank2"),("blind","rank1"),("explicit","rank1"))
HORIZONS=(1,2,8,64,256,1024,"remaining")
same,near,digest=prev.same,prev.near,prev.r8.digest
INITIAL=np.empty((2,J))
for k,seed in enumerate((913271,914271)):
    g=random.Random(seed)
    INITIAL[k]=[g.uniform(-.05,.05) or .025 for _ in range(J)]
BLIND=random.Random(915271).choice(list(range(J)))
ep=random.Random(916271)
ENDPOINT=[pair[ep.getrandbits(1)] for pair in PAIRS]


def library(tmp):
    source=HERE/"polynomial_refit.c"
    dll=Path(tmp)/"refit.so"
    subprocess.run(["cc","-O2","-ffp-contract=off","-std=c99","-shared","-fPIC",str(source),"-lm","-o",str(dll)],check=True)
    fun=ctypes.CDLL(str(dll)).refit
    fun.argtypes=[np.ctypeslib.ndpointer(dtype=dtype,flags="C_CONTIGUOUS") for dtype in
            (np.int8,np.float64,np.uint8,np.float64,np.int32,np.int32,np.int32,np.int32,np.float64,np.float64)]
    fun.restype=None
    return fun


def inputs(seed,law,raw):
    _,bits,masks,base,q,u=raw
    perm=list(range(J))
    random.Random(seed+1_000_000).shuffle(perm)
    anchor,a,b,c,d=perm[:5]
    z=2*bits.astype(np.int8)-1
    ab=z[:,a]*z[:,b]
    cd=z[:,c]*z[:,d]
    signal=base+.65*z[:,anchor]+1.2*ab
    on=slice(WARM+ONSET-1,None)
    if law in ("strong_disjoint","weak_disjoint"):
        signal[on]-=(1.2 if law=="strong_disjoint" else .6)*cd[on]
    elif law=="linear_c":
        signal[on]+=1.2*z[on,c]
    elif law=="reverse_ab":
        signal[on]-=2.4*ab[on]
    y=(u<1/(1+np.exp(-signal))).astype(np.uint8)
    return dict(zip(("anchor","A","B","C","D"),perm)),z,y


def alignment(pair,coordinate,ids):
    h=ids["anchor"]
    ab,cd={ids["A"],ids["B"]},{ids["C"],ids["D"]}
    s=set(pair or ())
    return dict(pair_is_ab=s==ab,pair_is_cd=s==cd,pair_overlap_ab=len(ab&s),pair_overlap_cd=len(cd&s),
        pair_contains_c=ids["C"] in s,pair_contains_warm_anchor=h in s,
        coordinate_on_ab=None if coordinate is None else coordinate in ab,
        coordinate_on_cd=None if coordinate is None else coordinate in cd,
        coordinate_on_c=None if coordinate is None else coordinate==ids["C"],
        coordinate_is_warm_anchor=None if coordinate is None else coordinate==h,
        coordinate_on_confirmed=None if coordinate is None or pair is None else coordinate in s)


def replay_search(arm,idx,trace,w,arr,p,y,phi,ids,err):
    """Evaluate cold products in probability space and rank by a closed-form block sum."""
    starts=[]; events=[]; nominations=[]
    scores=np.zeros(M)
    probe=np.full(T,-1)
    sh,e4,e5=(np.full(T,np.nan) for _ in range(3))
    candidate=0
    ranked=0
    filtered=0
    for lo in range(0,T,64):
        if candidate is None:
            break
        end=lo+64
        span=slice(lo,end)
        probe[span]=candidate
        shadow,four,five=prev.cold(p[span],y[span],phi[span,candidate])
        sh[span],e4[span],e5[span]=shadow,four,five
        scores=(prev.DECAY**64)*scores+((y[span]-p[span])*prev.WEIGHTS)@phi[span]
        outcome="admitted" if five[-1]>=math.log(10) else "rejected"
        starts.append((lo+1,end,candidate,outcome,float(four[-1]),float(five[-1])))
        if outcome=="admitted":
            events.append((end,candidate))
            if arm!="exact" or len(events)==4:
                candidate=None
                break
        pool=sorted(set(range(M))-{i for _,i in events})
        free=len(pool)
        if free>1 and candidate in pool:
            pool.remove(candidate)
            filtered+=1
        values=np.round(abs(scores[pool]),12)
        j=int(np.argmax(values))
        candidate=pool[j]
        ranked+=len(pool)
        nominations.append(dict(step=end,route=0,route_visit=end,pair=list(PAIRS[candidate]),
                                unserved_count=free,eligible_count=len(pool),score=float(values[j])))
    assert np.array_equal(probe,arr["probe_ids"][idx])
    for key,expected in (("shadow_probabilities",sh),("log_e4",e4),("log_e5",e5)):
        near(arr[key][idx],expected,key,err,2e-10)
    near(1/(1+np.exp(-arr["parent_logits"][idx])),p,"parent_logit",err,2e-14)
    for rec,(t,end,ci,out,four,five) in zip(trace["tests"],starts,strict=True):
        same(rec,dict(start=t,end=end,age=64,pair=list(PAIRS[ci]),outcome=out))
        near(rec["log_e4"],four,"review_evidence",err,2e-10)
        near(rec["log_e5"],five,"review_evidence",err,2e-10)
    same(trace["opening"],dict(step=0,route=0,route_visit=0,pair=[0,1],eligible_count=M,unserved_count=M,score=None))
    for reported,rec in zip(trace["nominations"],nominations,strict=True):
        near(reported["score"],rec["score"],"rounded_winner_score",err,1.1e-12)
        same(reported,{k:v for k,v in rec.items() if k!="score"})
    assert trace["partial"] is None
    same(trace,dict(attempts=len(starts),observation_end=T))
    same(trace["final_window"],dict(kind="stopped" if candidate is None else "probe",age=0,
                                    candidate_pair=None if candidate is None else list(PAIRS[candidate]),route_visit=T))
    for rec,(t,i) in zip(trace["admissions"],events,strict=True):
        same(rec,dict(pair=list(PAIRS[i]),visit=t,**alignment(PAIRS[i],None,ids)))
    for name in ("AB","CD"):
        edge=tuple(sorted((ids[name[0]],ids[name[1]])))
        i=PAIRS.index(edge)
        att=np.flatnonzero(probe[ONSET-1:]==i)+ONSET
        win=[s for s in starts if s[2]==i]
        fresh=[s for s in win if s[0]>=ONSET]
        same(trace["edge_attempts"][name],dict(pair=list(edge),starts=[s[0] for s in win],
            first_post_attempt=int(att[0]) if len(att) else None,first_fresh_post_start=fresh[0][0] if fresh else None,
            first_fresh_full_close=fresh[0][1] if fresh else None,admitted=next((t for t,n in events if n==i),None)))
    live=64*len(starts)
    same(w,dict(closed_tests=len(starts),admissions=len(events),reviews=len(starts),terminal_rejections=len(starts)-len(events),
        probe_blocks_started=len(starts),nominations=len(nominations)+1,shadow_pair_products=live,
        shadow_component_forecasts=5*live,shadow_evidence_updates=5*live,statistic_live_labels=live,
        ranked_pairs=ranked,nomination_excluded_previous=filtered,nomination_pool_mask_reads=M*len(nominations),
        exact_score_updates=live*M,exact_sign_products=live*M,review_logsumexp_terms=5*len(starts)))
    hist=Counter([M]+[n["eligible_count"] for n in nominations])
    assert {int(k):v for k,v in w["eligible_pool_histogram"]["0"].items()}==hist
    return events


def resources(arm,w,events,coords):
    if arm=="base":
        same(w,dict(supplied_probability_reads=T,parameter_count=0,optimizer_scalar_count=0))
        return
    same(w,dict(forecast_calls=T,update_calls=T,issued_predictions=T,forecast_bit_reads=J*T,
                main_slope_updates=J*T,accumulator_updates=T,validation_bit_reads=J*T))
    same(w["warm"],dict(fit_visits=WARM,fit_predictions=WARM,fit_accumulator_updates=WARM,fit_main_slope_updates=J*WARM))
    gap= T-events[0][0] if events else 0
    if arm in GATED:
        same(w,dict(stopped_gate_visits=gap,factor_births=int(bool(events) and arm!="explicit"),
            explicit_births=int(bool(events) and arm=="explicit"),endpoint_bit_draws=M if arm=="selected" else 0,
            blind_coordinate_draws=int(arm=="blind"),birth_endpoint_lookups=int(bool(events) and arm!="explicit")))
    if arm in (*GATED,"cut","rank2"):
        n2=T if arm in ("cut","rank2") else gap if arm!="explicit" else 0
        one=int((arm=="cut" or (arm in ("selected","blind") and gap>0)))
        edge=gap if arm=="explicit" else 0
        dim=(J if arm in ("cut","rank2") or arm in ("selected","blind") and events else 1 if arm=="explicit" and events else 0)
        same(w,dict(second_factor_updates=n2,second_factor_forecasts=n2,singleton_forecasts=one,
            explicit_pair_updates=edge,explicit_pair_forecasts=edge,parameter_count=2*J+1+dim,
            optimizer_scalar_count=J+1+dim,optimizer_bytes=8*(J+1+dim),
            factor_gradient_coordinates=J*(T+n2),factor_parameter_updates=J*(T+n2),
            factor_projection_terms=J*(T+n2-one),cut_installations=int(arm=="cut")))
        if arm in ("cut","rank2"):
            assert w["warm"]["fit_factor_gradient_coordinates"] == WARM*J*(2 if arm=="rank2" else 1)
    elif arm in ("exact","full_scaled","linear"):
        served=T*M if arm=="full_scaled" else sum(T-t for t,_ in events)
        same(w,dict(served_pair_products=served,served_pair_coefficient_updates=served))
    else:
        same(w,dict(factor_gradient_coordinates=J*T,factor_parameter_updates=J*T,
                    parameter_count=2*J+1,optimizer_scalar_count=J+1))


def aftermath(row,born,p,coef,loss,q,y,err):
    follow=row["followup"]
    t=born if born is not None else T
    prefix=min(t+1,T)
    for arm in GATED:
        a=ARMS.index(arm)
        assert np.array_equal(p[a,:prefix],p[3,:prefix])
        assert np.array_equal(coef[a,:,:prefix],coef[3,:,:prefix])
    assert row["matched_rank1_prefix_visits"]==prefix
    same(follow,dict(observed=born is not None,birth_visit=born,remaining=T-t,no_birth_censor_visit=T if born is None else None))
    for a,b in FOLLOW:
        i,j=ARMS.index(a),ARMS.index(b)
        x=np.flatnonzero(p[i,t:]!=p[j,t:])
        assert follow["first_difference"][a+"_minus_"+b]==(t+1+int(x[0]) if len(x) else None)
    for age in (1,2):
        obs=follow["subsequent"][str(age)]
        i=t+age-1
        if i>=T:
            assert obs is None
            continue
        same(obs,dict(visit=i+1,label=int(y[i]),base=float(q[i])))
        for k,m in enumerate(ARMS):
            assert obs["probabilities"][m]==p[k,i] and obs["effective_pairs"][m]==coef[k,:,i].tolist()
        for a,b in FOLLOW:
            aa,bb=ARMS.index(a),ARMS.index(b)
            rec=obs["differences"][a+"_minus_"+b]
            near(rec["loss"],loss[aa,i]-loss[bb,i],"first_two_loss",err)
            assert rec["probability"]==p[aa,i]-p[bb,i]
    for h in HORIZONS:
        rr=follow["windows"][str(h)]
        length=T-t if h=="remaining" else min(h,T-t)
        same(rr,dict(n=length,complete=born is not None and (h=="remaining" or length==h)))
        L=loss[:,t:t+length].sum(axis=1)
        for k,m in enumerate(ARMS):
            near(rr["loss"][m],L[k],"window_loss",err)
        for a,b in FOLLOW:
            near(rr["contrasts"][a+"_minus_"+b],L[ARMS.index(a)]-L[ARMS.index(b)],"window_contrast",err)


def verify(row,arr,raw,refit,errors):
    seed,law=row["seed"],row["law"]
    _,bits,masks,_,q,_=raw
    ids,z,labels=inputs(seed,law,raw)
    assert row["coordinates"]==ids
    assert np.array_equal(arr["bases"],q) and np.array_equal(arr["labels"],labels) and np.array_equal(arr["feature_masks"],masks)
    assert (row["input_sha256"],row["warm_sha256"])==prev.r8.trace_hashes(q,bits,labels)
    cutoff=WARM+ONSET-1
    assert row["through_pre_sha256"]==prev.r8.trace_hashes(q[:cutoff],bits[:cutoff],labels[:cutoff])[0]
    assert row["features_base_sha256"]==hashlib.sha256(bits.tobytes()+q.astype(">f8").tobytes()).hexdigest()
    y=labels[WARM:]
    p=arr["probabilities"]; coef=arr["effective_pairs"]
    assert p.shape==(len(ARMS),T) and coef.shape==(len(ARMS),2,T)
    assert np.isfinite(coef).all() and np.all((p>0)&(p<1))
    phi=z[WARM:,prev.I]*z[WARM:,prev.K]
    visits=np.full((len(ARMS),4),-1,dtype=np.int32)
    pairs=visits.copy()
    coords=np.full(len(ARMS),-1,dtype=np.int32)
    born=None
    edges=[PAIRS.index(tuple(sorted((ids[n[0]],ids[n[1]])))) for n in ("AB","CD")]
    lmat=-np.log(np.where(y,p,1-p))
    by_period=np.zeros((len(ARMS),3))
    for k,m in enumerate(ARMS):
        a=row["policies"][m]
        assert hashlib.sha256(p[k].astype(">f8").tobytes()).hexdigest()==a["forecast_sha256"]
        for edge,name in enumerate(("AB","CD")):
            assert hashlib.sha256(coef[k,edge].astype(">f8").tobytes()).hexdigest()==a["coefficient_sha256"][name]
        for v,c in a["coefficients_at_visit"].items():
            assert c==coef[k,:,int(v)-1].tolist()
        for n,(per,span) in enumerate(prev.PERIODS.items()):
            L=math.fsum(lmat[k,span])
            by_period[k,n]=L
            near(a["loss"][per],L,"absolute_loss",errors)
            near(a["loss_per_visit"][per],L/len(y[span]),"mean_loss",errors)
            for threshold in prev.THRESHOLDS:
                assert a["alarms"][per][f"{threshold:.2f}"]==prev.actions(p[k,span],y[span],threshold)
        events=[]
        if m in SEARCH:
            trace=row["search"][m]
            events=replay_search(m,SEARCH.index(m),trace,a["work"],arr,p[k],y,phi,ids,errors)
            for j,(t,idx) in enumerate(events):
                visits[k,j],pairs[k,j]=t,idx
            if m in GATED:
                when=events[0][0] if events else None
                if m=="selected": born=when
                assert when==born and trace["censored_at"]==(None if events else T)
                if not events:
                    assert trace["birth"] is None
                else:
                    t,idx=events[0]
                    co=ENDPOINT[idx] if m=="selected" else BLIND if m=="blind" else None
                    if co is not None: coords[k]=co
                    pair=PAIRS[idx]
                    new=law in ("strong_disjoint","weak_disjoint") and t>=ONSET and idx==edges[1]
                    reversed_pair=law=="reverse_ab" and t>=ONSET and idx==edges[0]
                    same(trace["birth"],dict(step=t,route=0,route_visit=t,coordinate=co,pair=list(pair),
                        pre_onset=t<ONSET,new_edge_confirmed=new,changed_pair_confirmed=new or reversed_pair,
                        currently_true_pair_confirmed=idx==edges[0] or new,false_new_pair_birth=not new,**alignment(pair,co,ids)))
                assert trace["tests"]==row["search"]["selected"]["tests"] and trace["nominations"]==row["search"]["selected"]["nominations"]
        if m=="cut":
            coords[k]=BLIND
            same(a["cut_installation"],dict(coordinate=BLIND,route_visit=0,**alignment(None,BLIND,ids)))
        resources(m,a["work"],events,coords)
    for name,rep in row["contrasts"].items():
        a,b=name.split("_minus_")
        prev.contrast(rep,p[ARMS.index(a)],p[ARMS.index(b)],y,errors)
    aftermath(row,born,p,coef,lmat,q[WARM:],y,errors)
    # Derive all training trajectories independently from the generator and the
    # freshly reconstructed admissions, including pre/post-birth coefficients.
    pf=np.empty_like(p); cf=np.empty_like(coef)
    refit(z,q,labels,INITIAL,visits,pairs,coords,np.asarray(edges,dtype=np.int32),pf,cf)
    for k,m in enumerate(ARMS):
        near(p[k],pf[k],"refit_probability_"+m,errors,2e-11)
        near(coef[k],cf[k],"refit_effective_coefficient_"+m,errors,2e-11)
    return born,by_period


def interval(report,values,err,metric):
    if not len(values):
        assert report=={"mean":None,"approx_95":None}
        return
    avg=np.mean(values)
    near(report["mean"],avg,metric,err)
    if len(values)==1:
        assert report["approx_95"] is None
        return
    d=1.96*np.std(values,ddof=1)/math.sqrt(len(values))
    near(report["approx_95"],[avg-d,avg+d],metric,err)


def pooled(group,clocks,losses,err):
    summary=group["summary"]
    rows=group["seeds"]
    for k,m in enumerate(ARMS):
        rep=summary["policies"][m]
        for j,(per,span) in enumerate(prev.PERIODS.items()):
            V=losses[:,k,j]
            interval(rep["loss"][per],V,err,"absolute_interval")
            interval(rep["loss_per_visit"][per],V/len(range(T)[span]),err,"per_visit_interval")
            for th in prev.THRESHOLDS:
                key=f"{th:.2f}"
                totals=sum((Counter(r["policies"][m]["alarms"][per][key]) for r in rows),Counter())
                assert Counter(rep["alarms"][per][key])==totals
    for name,rep in summary["contrasts"].items():
        a,b=name.split("_minus_")
        for j,per in enumerate(prev.PERIODS):
            v=losses[:,ARMS.index(a),j]-losses[:,ARMS.index(b),j]
            yy=rep[per]["loss"]
            interval(yy,v,err,"paired_interval")
            near(yy["seed_ordered"],v,"paired_losses",err)
            assert yy["wins_ties_losses"]==[int((v < -1e-8).sum()),int((abs(v)<=1e-8).sum()),int((v>1e-8).sum())]
            for threshold in prev.THRESHOLDS:
                key=f"{threshold:.2f}"
                totals=sum((Counter(r["contrasts"][name]["changes"][per]["actions"][key]) for r in rows),Counter())
                assert Counter(rep[per]["alarm_crossings"][key])==totals
    dates=[x for x in clocks if x is not None]
    for arm in SEARCH:
        path=summary["search"][arm]
        data=[r["search"][arm] for r in rows]
        same(path,dict(closed_tests=sum(len(r["tests"]) for r in data),total_admissions=sum(len(r["admissions"]) for r in data),
                       partial_windows=sum(r["partial"] is not None for r in data)))
        for edge in ("AB","CD"):
            for metric,rec in path["edge_attempts"][edge].items():
                v=[r["edge_attempts"][edge][metric] for r in data if r["edge_attempts"][edge][metric] is not None]
                same(rec,dict(observed=len(v),censored=len(rows)-len(v),minimum=min(v,default=None),maximum=max(v,default=None),
                              median_observed=float(np.median(v)) if v else None))
        if arm in GATED:
            g=path["gates"]
            same(g,dict(seeds=len(rows),births=len(dates),censored=len(rows)-len(dates),pre_onset=sum(t<ONSET for t in dates),
                        post_onset=sum(t>=ONSET for t in dates),without_subsequent_issue=sum(t==T for t in dates)))
            for key,actual in g["birth_counts"].items():
                assert actual==sum(r["birth"][key] is True for r in data if r["birth"])
    for h in HORIZONS:
        rep=summary["followup"][str(h)]
        ww=[r["followup"]["windows"][str(h)] for r in rows]
        same(rep,dict(seeds=len(rows),born=len(dates),unborn=len(rows)-len(dates),
                      with_exposure=sum(w["n"]>0 for w in ww),complete=sum(w["complete"] for w in ww),
                      exposure_visits=sum(w["n"] for w in ww)))
        for key,r in rep["contrasts"].items():
            val=[w["contrasts"][key] for w in ww]
            interval(r["unconditional_total_nats"],val,err,"followup_interval")
            interval(r["conditional_complete_nats"],[v for v,w in zip(val,ww) if w["complete"]],err,"followup_interval")
            interval(r["conditional_exposed_nats"],[v for v,w in zip(val,ww) if w["n"]],err,"followup_interval")
            if rep["exposure_visits"]:
                near(r["pooled_nats_per_exposed_visit"],sum(val)/rep["exposure_visits"],"followup_pooled",err)
            else:
                assert r["pooled_nats_per_exposed_visit"] is None


def main():
    data=json.loads((OUT/"controlled.json").read_text())
    freeze="4d0d3f2e13f51ddab263926939bec0d50dfa9645d3c2ffc354827bf6fbe20ec0"
    assert digest(HERE/"freeze.json")==data["freeze_sha256"]==freeze
    pins=json.loads((HERE/"freeze.json").read_text())["sha256"]
    assert all(digest(ROOT/path)==value for path,value in pins.items())
    assert all(digest(OUT/path)==value for path,value in data["ledgers"].items())
    same(data,dict(policies=list(ARMS),search_policies=list(SEARCH),laws=list(LAWS),seeds=list(SEEDS),edge_order=["AB","CD"],
                   visits=T,warm=WARM,onset=ONSET,width=J,primary="strong_disjoint/selected_minus_rank2"))
    err=Counter()
    dates={law:[] for law in LAWS}; losses={law:[] for law in LAWS}
    with tempfile.TemporaryDirectory() as tmp, ExitStack() as stack:
        refit=library(tmp)
        files={l:stack.enter_context(np.load(OUT/(l+".npz"),allow_pickle=False)) for l in LAWS}
        for i,seed in enumerate(SEEDS):
            raw=prev.r8.raw_draws(seed)
            for law in LAWS:
                rec=data["conditions"][law]["seeds"][i]
                assert (rec["law"],rec["seed"])==(law,seed)
                ledger={k:files[law][f"seed_{seed}_{k}"] for k in data["fields"]}
                t,L=verify(rec,ledger,raw,refit,err)
                dates[law].append(t)
                losses[law].append(L)
            print(f"Verified and independently refitted seed {seed} under five laws",flush=True)
    for law in LAWS:
        pooled(data["conditions"][law],dates[law],np.array(losses[law]),err)
    count=len(SEEDS)*len(LAWS)
    output=dict(status="PASS",freeze_sha256=freeze,controlled_sha256=digest(OUT/"controlled.json"),ledger_sha256=data["ledgers"],
        verifier_sources={str(p.relative_to(ROOT)):digest(p) for p in (Path(__file__),HERE/"polynomial_refit.c",PRIOR,prev.HELPER)},
        stream_count=count,chronological_predictor_series=count*len(ARMS),trainable_trajectories_refit=count*(len(ARMS)-1),
        supplied_base_series=count,forecasts_recomputed=count*len(ARMS)*T,coefficient_values_recomputed=count*len(ARMS)*T*2,
        independent_cold_search_paths=count*len(SEARCH),alarm_tables=count*len(ARMS)*len(prev.PERIODS)*len(prev.THRESHOLDS),
        matched_prefixes=count*len(GATED),birth_dates=dates,maximum_absolute_errors=err)
    (HERE/"ledger_verification.json").write_text(json.dumps(output,indent=2,allow_nan=False)+"\n")
    print(f'PASS {output["forecasts_recomputed"]:,} forecasts, {output["coefficient_values_recomputed"]:,} coefficients')


if __name__=="__main__":
    main()
