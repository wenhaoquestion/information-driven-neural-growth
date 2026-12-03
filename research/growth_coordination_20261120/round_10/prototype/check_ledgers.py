"""Reconstruct the scored experiment without importing a learner, driver or summarizer."""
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

HERE = Path(__file__).resolve().parent
ROOT = HERE.parents[3]
OUT = HERE/"results"
REGISTERED_FREEZE = "1d28c9032288c6d4f1870a41017c10f5851a24f396d32aec41b869ad6efc2f2e"
HELPER = HERE.parents[1]/"round_08/prototype/check_ledgers.py"
spec = importlib.util.spec_from_file_location("independent_round8", HELPER)
r8 = importlib.util.module_from_spec(spec)
spec.loader.exec_module(r8)

J, WARM, T, ONSET = 12, 384, 12288, 2049
SEARCH = ("compressed", "exact", "permutation", "lex64", "early")
ARMS = SEARCH + ("linear", "fixed4", "full", "factor", "base")
LAWS = ("parity18", "parity075", "two_edges", "linear18", "stationary")
SEEDS = tuple(range(91000,91024))
PAIRS = list(combinations(range(J), 2))
I, K = np.array(PAIRS).T
PERIODS = {"all":slice(None), "pre":slice(0,ONSET-1), "post":slice(ONSET-1,None)}
THRESHOLDS = (.2,.5,.8)
DECAY = 2**(-1/256)
WEIGHTS = (1-DECAY)*DECAY**np.arange(63,-1,-1)
g = random.Random(910271)
SIGNS = np.array([[2*g.getrandbits(1)-1 for _ in range(4)] for _ in range(J)])
ORDER = list(range(len(PAIRS)))
random.Random(912271).shuffle(ORDER)


def near(actual, expected, key, errors, tol=1e-9):
    a, b = np.asarray(actual), np.asarray(expected)
    if a.shape != b.shape:
        raise AssertionError((key, a.shape, b.shape))
    assert np.array_equal(np.isnan(a), np.isnan(b)), key
    assert np.array_equal(np.isfinite(a),np.isfinite(b)),key
    valid = np.isfinite(a)
    if np.any(valid):
        delta = float(np.max(np.abs(a[valid]-b[valid])))
        errors[key] = max(delta, errors[key])
        assert delta <= tol,(key,delta,tol)


def same(actual, expected):
    for key,val in expected.items():
        assert actual[key] == val,(key,actual[key],val)


def inputs(seed, law, draws):
    _, bits, masks, baseline, bases, u = draws
    ids = list(range(J))
    random.Random(seed+1_000_000).shuffle(ids)
    anchor,a,b,c,d = ids[:5]
    z = 2*bits.astype(np.int8)-1
    eta = baseline + .65*z[:,anchor]
    post = slice(WARM+ONSET-1,None)
    targets = {}
    if law in ("parity18","parity075","two_edges"):
        amp = {"parity18":1.8,"parity075":.75,"two_edges":1.2}[law]
        eta[post] += amp*z[post,a]*z[post,b]
        targets["AB"] = tuple(sorted((a,b)))
    if law == "two_edges":
        eta[post] -= 1.2*z[post,c]*z[post,d]
        targets["CD"] = tuple(sorted((c,d)))
    if law == "linear18":
        eta[post] += 1.8*z[post,a]
    y = (u < 1/(1+np.exp(-eta))).astype(np.uint8)
    return dict(zip(("anchor","A","B","C","D"),ids[:5],strict=True)), z, y, targets


def cold(p, y, v):
    odds=(1-p)/p
    alts = 1/(1+odds[:,None]*np.exp(-v[:,None]*np.arange(-2,3)))
    ratios = np.where(y[:,None], alts/p[:,None], (1-alts)/(1-p[:,None]))
    masses = np.cumprod(ratios,axis=0)
    before = np.vstack((np.ones(5),masses[:-1]))
    shadow = (before*alts).sum(axis=1)/before.sum(axis=1)
    return shadow, np.log(masses[:,[0,1,3,4]].mean(axis=1)), np.log(masses.mean(axis=1))


def forensic_path(mode,p,y,products,trace,ledger,w,errors):
    nrow = len(p)
    probe = np.full(nrow,-1,np.int16)
    shadow = np.full(nrow,np.nan)
    e4, e5 = shadow.copy(), shadow.copy()
    work = Counter()
    hist = Counter()
    free_hist = Counter()
    all_scores = np.zeros(len(PAIRS))
    roster,tests,noms,events = [],[],[],[]
    start = cursor = age = 0
    candidate = 0
    slot = 0
    ranked = mode in ("compressed","exact")
    new = ranked or mode == "permutation"
    hist[len(PAIRS)] = free_hist[len(PAIRS)] = 1
    work["evidence_resets"] = 1
    partial = None
    while start<nrow:
        n = min(64,nrow-start)
        if len(roster) == 4:
            work["stopped_capacity_visits"] += nrow-start
            work["served_pair_products"] += 4*(nrow-start)
            break
        slot = candidate
        closing = None
        if slot in roster:
            work["skipped_resident_visits"] += n
            work["skipped_resident_blocks"] += 1
        else:
            s = slice(start,start+n)
            ps,ys,v = p[s],y[s],products[s,slot]
            sh, four, five = cold(ps,ys,v)
            crossed = np.flatnonzero(four[7:63]<= -math.log(16)) if mode=="early" else []
            if len(crossed):
                n = 8+int(crossed[0])
            s = slice(start,start+n)
            probe[s],shadow[s],e4[s],e5[s] = slot,sh[:n],four[:n],five[:n]
            work["shadow_pair_products"] += n
            work["probe_blocks_started"] += 1
            work["stop_checks"] += int(mode=="early")*max(0,min(n,63)-7)
            if ranked:
                # Closed-form sum of all weighted residual pair products in this prefix.
                # For the compressed arm decode the exact off-diagonal matrix after
                # aggregation. This also tests the streaming sketch's diagonal removal.
                all_scores *= DECAY**n
                all_scores += ((ys[:n]-ps[:n])*WEIGHTS[-n:]) @ products[s]
            outcome = "abandoned" if len(crossed) else "admitted" if n==64 and five[n-1]>=math.log(10) else "rejected" if n==64 else "partial"
            closing = dict(start=start+1,end=start+n,age=n,pair=list(PAIRS[slot]),outcome=outcome,
                           log_e4=four[n-1],log_e5=five[n-1])
            if outcome=="partial":
                partial=closing
            else:
                tests.append(closing)
                work["closed_tests"] += 1
                if outcome=="abandoned":
                    work["abandoned"] += 1
                    work["duration_abandoned_visits"] += n
                    full = len(five)==64
                    closing["would_have_admitted_at_64"] = bool(five[-1]>=math.log(10)) if full else None
                    closing["counterfactual_full_log_e5"] = float(five[-1]) if full else None
                else:
                    work["duration_full_visits"] += 64
                    work["reviews"] += 1
                    work["terminal_rejections"] += int(outcome=="rejected")
        work["served_pair_products"] += n*len(roster)
        start += n
        if closing and closing["outcome"]=="admitted":
            events.append((start,slot))
            work["admission_old_coefficient_copies"] += len(roster)
            roster.append(slot)
        if n!=64 and (closing is None or closing["outcome"]=="partial"):
            age=n
            break
        if len(roster)==4:
            if not new:
                work["slot_advances"] += 1
            break_at_cap = nrow-start
            work["stopped_capacity_visits"] += break_at_cap
            work["served_pair_products"] += 4*break_at_cap
            break
        work["slot_advances"] += 1
        if new:
            pool = [i for i in range(len(PAIRS)) if i not in roster]
            free = len(pool)
            if len(pool)>1 and slot in pool:
                pool.remove(slot)
                work["nomination_excluded_previous"] += 1
            score = None
            if ranked:
                values = np.abs(all_scores)
                if mode == "compressed":
                    C = np.zeros((J,J))
                    C[I,K] = C[K,I] = all_scores
                    L = (C @ SIGNS) @ SIGNS.T
                    values = np.abs((L[I,K]+L[K,I])/8)
                rounded = np.round(values[pool],12)
                win = int(np.argmax(rounded))
                candidate = pool[win]
                score = float(rounded[win])
                work["ranked_pairs"] += len(pool)
            else:
                while True:
                    candidate=ORDER[cursor]
                    cursor=(cursor+1)%len(ORDER)
                    work["permutation_ids_scanned"] += 1
                    if candidate in pool:
                        break
                    work["permutation_ids_skipped"] += 1
            hist[len(pool)] += 1
            free_hist[free] += 1
            noms.append(dict(step=start,route=0,route_visit=start,pair=list(PAIRS[candidate]),
                             unserved_count=free,eligible_count=len(pool),score=score))
        else:
            candidate=(slot+1)%len(PAIRS)
            if candidate not in roster:
                noms.append(dict(step=start,route=0,route_visit=start,pair=list(PAIRS[candidate])))
        work["schedule_membership_comparisons"] += (roster.index(candidate)+1 if candidate in roster else len(roster))
        work["evidence_resets"] += int(candidate not in roster)
    assert np.array_equal(probe,ledger["probe_ids"]),mode
    for name,val in (("shadow_probabilities",shadow),("log_e4",e4),("log_e5",e5)):
        near(ledger[name],val,name,errors,2e-10)
    near(1/(1+np.exp(-ledger["parent_logits"])),p,"parent_logit_vs_probability",errors,1e-14)
    assert len(tests)==len(trace["tests"])
    assert (partial is None)==(trace["partial"] is None)
    pairs_to_check=list(zip(trace["tests"],tests,strict=True))
    if partial is not None:
        pairs_to_check.append((trace["partial"],partial))
    for actual,expected in pairs_to_check:
        for key,val in expected.items():
            if val is not None and key in ("log_e4","log_e5","counterfactual_full_log_e5"):
                near(actual[key],val,"review_log_evidence",errors,2e-10)
            else:
                assert actual[key]==val,(key,actual[key],val)
    assert trace["opening"]==dict(step=0,pair=[0,1],eligible_count=66)
    for a,b in zip(trace["nominations"],noms,strict=True):
        same(a,{key:v for key,v in b.items() if key!="score"})
        if "score" in b:
            if b["score"] is None:
                assert a["score"] is None
            else:
                near(a["score"],b["score"],"winner_score",errors,1.1e-12)
    done = len(roster)==4
    search_on = not done and candidate not in roster
    fwin = trace["final_window"]
    same(fwin,dict(kind="stopped" if done else "probe" if search_on else "resident_skip",age=age,
                   candidate_pair=list(PAIRS[candidate]) if search_on else None,
                   slot=None if done else list(PAIRS[candidate]),route_visit=nrow))
    for key,arr in (("log_e4",e4),("log_e5",e5)):
        if search_on:
            near(fwin[key],arr[-1] if age else 0.,key+"_terminal",errors,2e-10)
        else:
            assert fwin[key] is None
    work.update(dict(admissions=len(roster),shadow_component_forecasts=5*work["shadow_pair_products"],
        shadow_evidence_updates=5*work["shadow_pair_products"],shadow_mixture_terms=5*work["shadow_pair_products"],
        served_pair_coefficient_updates=work["served_pair_products"],diagnostic_e4_terms=4*work["reviews"],
        diagnostic_e5_terms=5*work["abandoned"],review_logsumexp_terms=5*work["reviews"],stop_logsumexp_terms=4*work["stop_checks"],
        evidence_reset_writes=5*work["evidence_resets"],admission_old_index_copies=2*work["admission_old_coefficient_copies"]))
    if new:
        work.update(dict(scored_nominations=len(noms) if ranked else 0, nominations=len(noms)+1,
            statistic_live_labels=work["shadow_pair_products"] if ranked else 0,
            nomination_pool_mask_reads=len(noms)*len(PAIRS) if ranked else 0,
            exact_score_updates=work["shadow_pair_products"]*len(PAIRS) if mode=="exact" else 0,
            exact_sign_products=work["shadow_pair_products"]*len(PAIRS) if mode=="exact" else 0,
            projection_dot_terms=work["shadow_pair_products"]*4*J if mode=="compressed" else 0,
            sketch_outer_products=work["shadow_pair_products"]*4*J if mode=="compressed" else 0,
            sketch_coordinate_updates=work["shadow_pair_products"]*4*J if mode=="compressed" else 0,
            decoded_pairs=work["ranked_pairs"] if mode=="compressed" else 0,
            decode_dot_terms=8*work["ranked_pairs"] if mode=="compressed" else 0))
        for key,expect in (("eligible_pool_histogram",hist),("unserved_pool_histogram",free_hist)):
            assert {int(k):v for k,v in w[key]["0"].items()}==expect
        width_bytes=8*4*J
        itemsize=np.dtype(np.intp).itemsize
        max_candidates=max((n["eligible_count"] for n in noms),default=0)
        same(w,dict(dictionary_id_bytes=2*len(PAIRS)*itemsize,unserved_mask_bytes=len(PAIRS),
             sketch_sign_bytes=width_bytes if mode=="compressed" else 0,
             statistic_bytes=width_bytes if mode=="compressed" else len(PAIRS)*8 if mode=="exact" else 0,
             permutation_bytes=itemsize*len(PAIRS) if mode=="permutation" else 0,
             initial_rng_draws=4*J if mode=="compressed" else 0,
             permutation_shuffle_items=len(PAIRS) if mode=="permutation" else 0,
             peak_nomination_workspace_bound_bytes=max_candidates*((3*itemsize+80) if mode=="compressed" else (itemsize+16) if mode=="exact" else 0),
             statistic_update_workspace_bound_bytes=8*(5*J+4) if mode=="compressed" else 10*len(PAIRS) if mode=="exact" else 0))
    for family in ("shadow_pair_products","skipped_resident_visits","stopped_capacity_visits","abandoned","stop_checks"):
        work[family] += 0
    for key,value in work.items():
        assert w[key]==value,(mode,key,w[key],value)
    assert w["selected"]["0"]==[list(PAIRS[i]) for i in roster]
    fixed_bytes=sum(w.get(k,0) for k in ("dictionary_id_bytes","unserved_mask_bytes","sketch_sign_bytes",
                                          "statistic_bytes","permutation_bytes"))
    main_bytes=8*(J+2)
    pair_bytes=8+2*np.dtype(np.intp).itemsize
    trajectory_roster=np.zeros(nrow+1,np.int16)
    for step,_ in events:
        trajectory_roster[step:]+=1
    probing=np.r_[probe>=0,search_on]
    explicit_bytes=main_bytes+fixed_bytes+pair_bytes*trajectory_roster+40*probing
    same(w,dict(state_array_bytes=int(explicit_bytes[-1]),peak_state_array_bytes=int(explicit_bytes.max())))
    return tests,partial,events,probe,work


def warm_accumulator(q, z, y):
    b = np.zeros(J+1)
    acc = 1.
    for base,v,lbl in zip(q[:WARM],z[:WARM],y[:WARM],strict=True):
        x = np.r_[1.,v]
        eta = math.log(base/(1-base)) + b @ x
        residual = lbl-1/(1+math.exp(-eta))
        acc += residual**2
        b += .2*residual*x/math.sqrt(acc)
    return acc


def discovery(acq,tests,partial,events,probe,targets,products,p,y,acc):
    admissions = [dict(pair=list(PAIRS[i]),visit=t) for t,i in events]
    false = [e for e in admissions if e["visit"]<ONSET or tuple(e["pair"]) not in targets.values()]
    cap = events[-1][0] if len(events)==4 else None
    same(acq,dict(admissions=admissions,false_fills=false,false_pre=sum(e["visit"]<ONSET for e in false),
        false_post=sum(e["visit"]>=ONSET for e in false),capacity_visit=cap,unused_slots=4-len(events),
        distinct_probed=len(set(probe)-{-1}),probe_visits=int((probe>=0).sum()),closed_tests=len(tests),
        partial_age=partial["age"] if partial else 0,right_censor_visit=T))
    assert set(acq["edges"])==set(targets)
    timetable = {}
    residual = y-p
    scale = .2*residual/np.sqrt(acc+np.cumsum(residual**2))
    for name,pair in targets.items():
        pid = PAIRS.index(pair)
        first_pc = np.flatnonzero(probe==pid)+1
        post_pc = first_pc[first_pc>=ONSET]
        windows = [v for v in tests+([partial] if partial else []) if v["pair"]==list(pair)]
        fresh = [v for v in windows if v["start"]>=ONSET]
        admitted = next((t for t,i in events if i==pid),None)
        first_nonzero = None
        if admitted is not None and admitted+2<=T:
            # Zero at the first serving forecast. Integrate the serving gradient
            # from its first subsequent label, including any pre-onset training.
            seq = np.cumsum(scale[admitted:]*products[admitted:,pid])[:-1]
            times = np.flatnonzero(seq != 0)+admitted+2
            times = times[times>=ONSET]
            if len(times):
                first_nonzero = int(times[0])
        edge = dict(pair=list(pair),attempted=int(first_pc[0]) if len(first_pc) else None,
            attempted_post=int(post_pc[0]) if len(post_pc) else None,
            first_fresh_start=fresh[0]["start"] if fresh else None,fresh_starts=[v["start"] for v in fresh],
            first_fresh_full_close=next((v["end"] for v in fresh if v["age"]==64),None),
            admission_censored=admitted is None,attempt_censored=not len(first_pc),admitted=admitted,
            admitted_pre_onset=admitted is not None and admitted<ONSET,
            admitted_post=admitted if admitted is not None and admitted>=ONSET else None,
            admission_delay=max(admitted-ONSET,0) if admitted is not None else None,
            first_served=admitted+1 if admitted is not None and admitted<T else None,
            first_nonzero_post=first_nonzero,nonzero_delay=first_nonzero-ONSET if first_nonzero else None,
            influence_censored=first_nonzero is None,capacity_limited_miss=cap is not None and cap<T and admitted is None)
        same(acq["edges"][name],edge)
        timetable[name]=edge
    for key,report in acq["order"].items():
        grouped = {}
        for name,edge in timetable.items():
            if edge[key] is not None:
                grouped.setdefault(edge[key],[]).append(name)
        count = sum(len(v) for v in grouped.values())
        all_reached = bool(targets) and count==len(targets)
        same(report,dict(groups=[sorted(grouped[t]) for t in sorted(grouped)],count=count,
                         all_reached=all_reached,all_visit=max(grouped) if all_reached else None))


def actions(p,y,t):
    # Rows are true label 0/1, columns are issued negative/positive.
    tn,fp,fn,tp = map(int,np.bincount(2*y+(p>=t).astype(int),minlength=4))
    return dict(visits=tn+fp+fn+tp,events=fn+tp,nonevents=tn+fp,alarms=fp+tp,hits=tp,false_alarms=fp,
                misses=fn,correct_rejections=tn)


def contrast(report,a,b,y,errors):
    for period,span in PERIODS.items():
        pa,pb,yy=a[span],b[span],y[span]
        diff = pa-pb
        lhs,rhs=np.where(yy,pa,1-pa),np.where(yy,pb,1-pb)
        near(report["loss"][period],np.log(rhs/lhs).sum(),"seed_contrast_loss",errors)
        observed=report["changes"][period]
        same(observed,dict(visits=len(yy),changed=int(np.count_nonzero(pa!=pb))))
        for key,expected in (("signed_sum",diff.sum()),("absolute_sum",np.linalg.norm(diff,ord=1)),
                             ("maximum_absolute",max(np.abs(diff))),("mean_signed",np.mean(diff)),
                             ("mean_absolute",np.mean(abs(diff)))):
            near(observed[key],expected,"probability_change",errors)
        for t in THRESHOLDS:
            direction=(pa>=t).astype(int) - (pb>=t).astype(int)
            down,_,up = np.bincount(direction+1,minlength=3)
            d0,_,u0 = np.bincount(direction[yy==0]+1,minlength=3)
            same(observed["actions"][f"{t:.2f}"],dict(up=up,down=down,up_event=up-u0,down_event=down-d0,
                                                        up_nonevent=u0,down_nonevent=d0))


def native_work(mode, row, selected):
    w=row["work"]
    same(w,dict(issued_predictions=T))
    if mode=="base":
        same(w,dict(parameter_count=0,supplied_probability_reads=T,state_array_bytes=0,optimizer_bytes=0))
        assert w["warm"]=={}
        return
    same(w,dict(forecast_calls=T,update_calls=T,forecast_bit_reads=J*T,validation_bit_reads=J*T,
                main_slope_updates=J*T,intercept_updates=T,accumulator_updates=T,
                served_product_operand_reads=2*w["served_pair_products"],shadow_product_operand_reads=2*w["shadow_pair_products"]))
    same(w["warm"],dict(fit_visits=WARM,fit_main_bit_reads=J*WARM,fit_predictions=WARM,
        fit_main_slope_updates=J*WARM,fit_bias_updates=WARM,fit_accumulator_updates=WARM,
        fit_pair_products=WARM*len(selected),fit_pair_coefficient_updates=WARM*len(selected)))
    same(row["initial_work"],dict(route_visits={"0":0},forecast_calls=0,update_calls=0,selected={"0":[list(v) for v in selected]}))
    if mode=="fixed4":
        ww=w["warm"]
        same(ww,dict(selection_visits=WARM,selection_parent_predictions=WARM,buffered_warm_rows=WARM,
            buffered_warm_feature_bytes=WARM*J,selection_pair_products=WARM*len(PAIRS),
            selection_offset_likelihoods_evaluated=WARM*5,selection_pair_offset_evidence_additions=WARM*5*len(PAIRS),
            selection_ranked_pairs=len(PAIRS)))
    if mode not in SEARCH:
        same(w,dict(served_pair_products=T*len(selected),served_pair_coefficient_updates=T*len(selected),
                    shadow_pair_products=0,shadow_evidence_updates=0,admissions=0,reviews=0))
    if mode=="factor":
        same(w,dict(parameter_count=2*J+1,optimizer_scalar_count=J+1,state_array_bytes=8*(3*J+2)))
        for key in ("factor_projection_terms","factor_norm_terms","factor_gradient_coordinates","factor_clip_coordinates",
                    "factor_parameter_updates","factor_accumulator_updates","factor_ridge_coordinates"):
            assert w[key]==J*T and w["warm"]["fit_"+key]==J*WARM,key
    else:
        assert w["parameter_count"]==J+1+len(w["selected"]["0"])


def refit(bases,z,y,fixed,events,p,policies,targets,errors):
    """Joint dense-design refit. The factor forecast explicitly sums 66 pair terms."""
    cols = np.column_stack((np.ones(len(z)),z,z[:,I]*z[:,K]))
    a = len(ARMS)-1
    mask = np.zeros((a,cols.shape[1]))
    mask[:,:1+J]=1.
    mask[ARMS.index("fixed4"),1+J+np.array([PAIRS.index(pair) for pair in fixed])] = 1.
    mask[ARMS.index("full"),1+J:]=1.
    w=np.zeros_like(mask)
    acc=np.ones((a,1))
    rng=random.Random(913271)
    v=np.array([rng.uniform(-.05,.05) or .025 for _ in range(J)])
    vg=np.ones(J)
    gram_idx=ARMS.index("factor")
    by_t={}
    for arm,events_here in events.items():
        for t,i in events_here:
            by_t.setdefault(WARM+t-1,[]).append((ARMS.index(arm),i))
    max_err=np.zeros(a)
    for k,(base,x,label) in enumerate(zip(bases,cols,y,strict=True)):
        eta = math.log(base/(1-base)) + w @ x
        eta[gram_idx] += (v[I]*v[K]) @ x[J+1:]
        pred = 1/(1+np.exp(-eta))
        if k >= WARM:
            max_err = np.maximum(max_err,np.abs(p[:-1,k-WARM]-pred))
        if k==WARM+ONSET-1:
            for name,pair in targets.items():
                for arm in ARMS[len(SEARCH):]:
                    value=(v[pair[0]]*v[pair[1]] if arm=="factor" else 0. if arm=="base"
                           else w[ARMS.index(arm),1+J+PAIRS.index(pair)])
                    near(policies[arm]["target_coefficients_at_onset"][name],value,"target_coef_refit",errors,1e-12)
        r=(label-pred)[:,None]
        # Off-diagonal explicit Gram derivative, independent of s*z-v used in production.
        dmat=np.outer(z[k],z[k])
        np.fill_diagonal(dmat,0)
        gradient=np.clip(r[gram_idx,0]*(dmat@v)-1e-4*v,-2,2)
        vg+=gradient**2
        v+=.1*gradient/np.sqrt(vg)
        acc+=r*r
        w+=.2*(r/np.sqrt(acc))*x*mask
        for arm,i in by_t.get(k,()):
            mask[arm,1+J+i]=1.
    for arm,e in zip(ARMS[:-1],max_err,strict=True):
        near(e,0.,"independent_refit_"+arm,errors,2e-12)


def verify_row(row, arrays, draws, fixed, errors, do_refit=False):
    seed,law=row["seed"],row["law"]
    _,bits,masks,_,base,_=draws
    ids,z,y,targets=inputs(seed,law,draws)
    assert row["coordinates"]==ids
    assert np.array_equal(arrays["feature_masks"],masks)
    assert np.array_equal(arrays["bases"],base)
    assert np.array_equal(arrays["labels"],y)
    assert (row["input_sha256"],row["warm_sha256"])==r8.trace_hashes(base,bits,y)
    end=WARM+ONSET-1
    assert row["through_pre_sha256"]==r8.trace_hashes(base[:end],bits[:end],y[:end])[0]
    assert row["features_base_sha256"]==hashlib.sha256(bits.tobytes()+base.astype(">f8").tobytes()).hexdigest()
    if fixed is None:
        fixed=r8.warm_ranking(base[:WARM],bits[:WARM],y[:WARM])
    acc=warm_accumulator(base,z,y)
    yy=y[WARM:]
    p=arrays["probabilities"]
    assert p.shape==(len(ARMS),T) and np.all((p>0)&(p<1))
    assert np.array_equal(p[-1],base[WARM:])
    phi=z[WARM:,I]*z[WARM:,K]
    history,counts={},Counter()
    losses=np.zeros((len(ARMS),3))
    for index,arm in enumerate(ARMS):
        item=row["policies"][arm]
        assert item["forecast_sha256"]==hashlib.sha256(p[index].astype(">f8").tobytes()).hexdigest()
        selected = fixed if arm=="fixed4" else PAIRS if arm=="full" else []
        native_work(arm,item,selected)
        assert set(row["timing"][arm])=={"warm_ns","forecast_ns","update_ns"}
        for key,t in row["timing"][arm].items():
            assert t>0 if arm!="base" or key=="forecast_ns" else t==0
        loss=-np.log(np.where(yy,p[index],1-p[index]))
        for n,(period,span) in enumerate(PERIODS.items()):
            losses[index,n]=math.fsum(loss[span])
            near(item["loss"][period],losses[index,n],"arm_loss",errors,1e-8)
            for t in THRESHOLDS:
                assert item["alarms"][period][f"{t:.2f}"]==actions(p[index,span],yy[span],t)
        if arm in SEARCH:
            subset={k:arrays[k][index] for k in ("probe_ids","shadow_probabilities","parent_logits","log_e4","log_e5")}
            trace=row["search"][arm]
            tested,partial,events,probe,work=forensic_path(arm,p[index],yy,phi,trace,subset,item["work"],errors)
            discovery(trace["acquisition"],tested,partial,events,probe,targets,phi,p[index],yy,acc)
            history[arm]=events
            counts.update({arm+"_"+k:work[k] for k in ("closed_tests","reviews","abandoned","admissions","shadow_pair_products",
                    "skipped_resident_visits","statistic_live_labels","exact_sign_products","decoded_pairs","permutation_ids_scanned")})
            counts[arm+"_partial_probes"] += int(partial is not None)
    for name,report in row["contrasts"].items():
        a,b=name.split("_minus_")
        contrast(report,p[ARMS.index(a)],p[ARMS.index(b)],yy,errors)
    if do_refit:
        refit(base,z,y,fixed,history,p,row["policies"],targets,errors)
    return fixed,losses,counts


def aggregate(group,loss,errors):
    rows=group["seeds"]
    for i,arm in enumerate(ARMS):
        rep=group["summary"]["policies"][arm]
        for num,period in enumerate(PERIODS):
            values=loss[:,i,num]
            near(rep["loss"][period]["mean"],values.mean(),"mean_loss",errors)
            margin=1.96*np.std(values,ddof=1)/math.sqrt(len(values))
            near(rep["loss"][period]["approx_95"],[values.mean()-margin,values.mean()+margin],"loss_interval",errors)
            for t in THRESHOLDS:
                key=f"{t:.2f}"
                observed = rep["alarms"][period][key]
                assert Counter(observed)==sum((Counter(r["policies"][arm]["alarms"][period][key]) for r in rows),Counter())
    for name,rep in group["summary"]["contrasts"].items():
        a,b=name.split("_minus_")
        for n,period in enumerate(PERIODS):
            vals=loss[:,ARMS.index(a),n]-loss[:,ARMS.index(b),n]
            expected=rep[period]["loss"]
            near(expected["seed_ordered"],vals,"ordered_contrasts",errors)
            mean=vals.mean()
            sd=vals.std(ddof=1)
            margin=1.96*sd/math.sqrt(len(rows))
            near(expected["mean"],mean,"contrast_mean",errors)
            near(expected["approx_95"],[mean-margin,mean+margin],"contrast_interval",errors)
            assert expected["wins_ties_losses"]==[int(sum(vals < -1e-8)),int(sum(abs(vals)<=1e-8)),int(sum(vals>1e-8))]
            for t in THRESHOLDS:
                key=f"{t:.2f}"
                totals=sum((Counter(r["contrasts"][name]["changes"][period]["actions"][key]) for r in rows),Counter())
                assert Counter(rep[period]["alarm_crossings"][key])==totals
    for arm in SEARCH:
        observed=group["summary"]["search"][arm]
        recs=[r["search"][arm]["acquisition"] for r in rows]
        same(observed,dict(total_admissions=sum(len(r["admissions"]) for r in recs),
            total_false_fills=sum(len(r["false_fills"]) for r in recs),total_false_pre=sum(r["false_pre"] for r in recs),
            total_false_post=sum(r["false_post"] for r in recs),total_unused_slots=sum(r["unused_slots"] for r in recs),
            partial_windows=sum(r["partial_age"]>0 for r in recs),total_partial_labels=sum(r["partial_age"] for r in recs)))
        for name,fields in observed["edges"].items():
            for metric,record in fields.items():
                vals=[r["edges"][name][metric] for r in recs if r["edges"][name][metric] is not None]
                same(record,dict(observed=len(vals),censored=len(rows)-len(vals),
                    median_observed=float(np.median(vals)) if vals else None,minimum=min(vals,default=None),maximum=max(vals,default=None)))


def main():
    result=json.loads((OUT/"controlled.json").read_text())
    freeze=json.loads((HERE/"freeze.json").read_text())
    assert r8.digest(HERE/"freeze.json")==result["freeze_sha256"]==REGISTERED_FREEZE
    assert all(r8.digest(ROOT/k)==v for k,v in freeze["sha256"].items())
    assert all(r8.digest(OUT/k)==v for k,v in result["ledgers"].items())
    same(result,dict(policies=list(ARMS),search_policies=list(SEARCH),laws=list(LAWS),seeds=list(SEEDS),warm=WARM,
                     onset=ONSET,width=J,visits=T,issued_thresholds=list(THRESHOLDS)))
    errors,totals=Counter(),Counter()
    by_law={law:[] for law in LAWS}
    with ExitStack() as stack:
        files={law:stack.enter_context(np.load(OUT/(law+".npz"),allow_pickle=False)) for law in LAWS}
        for num,seed in enumerate(SEEDS):
            draws=r8.raw_draws(seed)
            fixed=None
            for law in LAWS:
                arrays={f:files[law][f"seed_{seed}_{f}"] for f in result["fields"]}
                row=result["conditions"][law]["seeds"][num]
                assert (row["seed"],row["law"])==(seed,law)
                fixed,loss,counts=verify_row(row,arrays,draws,fixed,errors,do_refit=num==0)
                by_law[law].append(loss)
                totals.update(counts)
            print(f"Independent replay completed seed {seed}",flush=True)
    for law,arr in by_law.items():
        aggregate(result["conditions"][law],np.array(arr),errors)
    doc=dict(status="PASS",source_sha256={Path(__file__).name:r8.digest(Path(__file__)),
             "round_08_check_ledgers.py":r8.digest(HELPER)},freeze_sha256=result["freeze_sha256"],
             controlled_sha256=r8.digest(OUT/"controlled.json"),ledger_sha256=result["ledgers"],
             generator_streams=len(SEEDS)*len(LAWS),warm_selections=len(SEEDS),
             served_probabilities=len(LAWS)*len(SEEDS)*len(ARMS)*T,search_paths=len(LAWS)*len(SEEDS)*len(SEARCH),
             refit_trajectories=len(LAWS)*(len(ARMS)-1),refit_seed=SEEDS[0],
             checked_alarm_tables=len(LAWS)*len(SEEDS)*len(ARMS)*len(THRESHOLDS)*len(PERIODS),
             maxima=errors,counts=totals)
    (HERE/"ledger_verification.json").write_text(json.dumps(doc,indent=2,allow_nan=False)+"\n")
    print(f'Verified {doc["served_probabilities"]:,} forecasts and {doc["search_paths"]} search paths.')


if __name__=="__main__":
    main()
