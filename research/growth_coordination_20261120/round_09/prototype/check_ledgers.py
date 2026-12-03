"""Independently reconstruct the data, stopping calendars, likelihoods and losses."""
from collections import Counter
from contextlib import ExitStack
import hashlib
import importlib.util
from itertools import combinations
import json
import math
from pathlib import Path
import statistics

import numpy as np


HERE = Path(__file__).resolve().parent
ROOT = HERE.parents[3]
R8 = HERE.parents[1]/"round_08/prototype/check_ledgers.py"
spec = importlib.util.spec_from_file_location("round_eight_independent_verifier", R8)
previous = importlib.util.module_from_spec(spec)
spec.loader.exec_module(previous)
WARM, T, J, ONSET = 384, 12_288, 12, 2049
SEEDS = tuple(range(90900,90924))
AMPLITUDES = {"parity18":1.8,"parity075":.75,"parity035_diagnostic":.35}
ARMS = ("fixed64","early","fixed4","full","linear","base")
CONDITIONS = ("parity18","parity075","linear18","stationary","parity035_diagnostic")
PAIRS = list(combinations(range(J),2))
D = np.array([-2.,-1.,0.,1.,2.])


def digest(path):
    with path.open("rb") as f:
        return hashlib.file_digest(f, "sha256").hexdigest()


def different_labels(condition, ids, bits, base_logits, uniform):
    anchor, i, j = ids
    signs = 2*bits.astype(int)-1
    eta = base_logits+.65*signs[:,anchor]
    active = slice(WARM+ONSET-1,None)
    if condition == "linear18":
        eta[active] += 1.8*signs[active,i]
    elif condition in AMPLITUDES:
        eta[active] += AMPLITUDES[condition]*signs[active,i]*signs[active,j]
    else:
        assert condition=="stationary"
    return (uniform < 1/(1+np.exp(-eta))).astype(np.uint8)


def recompute(p, y, bits, early):
    """Decide when each independent cold prefix ends, using relative probabilities."""
    rosters, closed, events = [],[],[]
    work = Counter()
    shadow = np.full(T,np.nan)
    raw4 = np.full(T,np.nan)
    raw5 = np.full(T,np.nan)
    probe = np.full(T,-1,dtype=np.int16)
    partial = None
    cursor = start = 0
    horizon_state = None
    while start < T:
        pair = PAIRS[cursor]
        if len(rosters)==4:
            work["stopped_capacity_visits"] += T-start
            work["served_pair_products"] += (T-start)*len(rosters)
            horizon_state = "stopped"
            break
        stop = min(start+64,T)
        if pair in rosters:
            duration = stop-start
            work["skipped_resident_visits"] += duration
            work["skipped_resident_blocks"] += 1
            horizon_state = "resident_skip" if duration<64 else None
        else:
            ps, ys = p[start:stop,None], y[start:stop,None]
            i,j = pair
            v = np.where(bits[start:stop,i] == bits[start:stop,j],1.,-1.)[:,None]
            alternative = 1/(1+(1-ps)/ps*np.exp(-D*v))
            with np.errstate(over="raise",divide="raise",invalid="raise"):
                ratios = np.where(ys,alternative/ps,(1-alternative)/(1-ps))
                # Physical prefix likelihood ratios via repeated multiplication,
                # independent of the learner's logaddexp and subtraction.
                weights = np.cumprod(ratios,axis=0)
                values4 = np.mean(weights[:,[0,1,3,4]],axis=1)
                values5 = np.mean(weights,axis=1)
                evidence4, evidence5 = np.log(values4), np.log(values5)
                priors = np.vstack((np.ones(5),weights[:-1]))
                mix = (alternative*priors).sum(axis=1)/priors.sum(axis=1)
            cross = np.flatnonzero(values4[7:63] <= 1/16) if early else []
            duration = int(cross[0])+8 if len(cross) else stop-start
            outcome = ("abandoned" if len(cross) else
                       ("admitted" if values5[-1]>=10 else "rejected") if duration==64 else "partial")
            end = start+duration
            s = slice(start,end)
            probe[s] = cursor
            shadow[s] = mix[:duration]
            raw4[s],raw5[s] = evidence4[:duration], evidence5[:duration]
            record = dict(start=start+1,end=end,pair=pair,age=duration,outcome=outcome,
                          log_e4=float(evidence4[duration-1]),log_e5=float(evidence5[duration-1]))
            work["probe_blocks_started"] += 1
            work["shadow_pair_products"] += duration
            work["shadow_component_forecasts"] += 5*duration
            work["shadow_evidence_updates"] += 5*duration
            work["stop_checks"] += int(early)*max(0,min(63,duration)-7)
            if outcome=="partial":
                partial=record
                horizon_state="probe"
            else:
                closed.append(record)
                horizon_state=None
                work["closed_tests"] += 1
                if outcome=="abandoned":
                    work["abandoned"] += 1
                    work["duration_abandoned_visits"] += duration
                    record["would_have_admitted_at_64"] = bool(values5[-1]>=10) if len(ps)==64 else None
                    record["counterfactual_full_log_e5"] = float(evidence5[-1]) if len(ps)==64 else None
                else:
                    work["reviews"] += 1
                    work["duration_full_visits"] += 64
                    work["terminal_rejections"] += int(outcome=="rejected")
        work["served_pair_products"] += duration*len(rosters)
        if partial is None and closed and closed[-1]["end"]==start+duration and closed[-1]["outcome"]=="admitted":
            events.append((start+duration,pair))
            rosters.append(pair)
            work["admissions"] += 1
        cursor=(cursor+1)%len(PAIRS)
        start+=duration
    work["served_pair_coefficient_updates"] = work["served_pair_products"]
    work["stop_logsumexp_terms"] = 4*work["stop_checks"]
    work["review_logsumexp_terms"] = 5*work["reviews"]
    work["diagnostic_e4_terms"] = 4*work["reviews"]
    work["diagnostic_e5_terms"] = 5*work["abandoned"]
    return probe,shadow,raw4,raw5,closed,partial,events,work,horizon_state


def compare_arrays(actual, rec):
    assert actual.shape==rec.shape
    assert np.array_equal(np.isnan(actual),np.isnan(rec))
    valid = np.isfinite(actual)
    assert np.array_equal(valid,np.isfinite(rec))
    return float(np.max(np.abs(actual[valid]-rec[valid]))) if np.any(valid) else 0.


def main():
    result=json.loads((HERE/"results.json").read_text())
    freeze=json.loads((HERE/"freeze.json").read_text())
    assert result["freeze_sha256"]==digest(HERE/"freeze.json")
    assert all(digest(ROOT/k)==v for k,v in freeze["sha256"].items())
    assert all(digest(HERE/k)==v for k,v in result["ledgers"].items())
    assert result["policies"]==list(ARMS) and result["primary_conditions"]==list(CONDITIONS[:4])
    assert result["diagnostic_conditions"]==[CONDITIONS[4]]
    errors=Counter()
    totals=Counter()
    deltas={name:[] for name in CONDITIONS}
    with ExitStack() as stack:
        files={c:stack.enter_context(np.load(HERE/f"{c}_ledger.npz",allow_pickle=False)) for c in CONDITIONS}
        for idx,seed in enumerate(SEEDS):
            hidden,bits,masks,base_logits,q,uniform=previous.raw_draws(seed)
            target=tuple(sorted(hidden[1:]))
            warm_fixed=None
            for c,ledger in files.items():
                row=result["conditions"][c]["seeds"][idx]
                assert (row["seed"],row["anchor"],row["A"],row["B"])==(seed,*hidden)
                y=different_labels(c,hidden,bits,base_logits,uniform)
                prefix=f"seed_{seed}_"
                assert np.array_equal(masks,ledger[prefix+"feature_masks"])
                assert np.array_equal(q,ledger[prefix+"bases"])
                assert np.array_equal(y,ledger[prefix+"labels"])
                assert previous.trace_hashes(q,bits,y)==(row["input_sha256"],row["warm_sha256"])
                if warm_fixed is None:
                    warm_fixed=previous.warm_ranking(q[:WARM],bits[:WARM],y[:WARM])
                assert warm_fixed==list(map(tuple,row["policies"]["fixed4"]["initial_pairs"]))
                p=ledger[prefix+"probabilities"]
                assert p.shape==(len(ARMS),T) and np.all((p>0)&(p<1)) and np.array_equal(p[-1],q[WARM:])
                for k,m in enumerate(ARMS):
                    mr=row["policies"][m]
                    assert hashlib.sha256(p[k].astype(">f8").tobytes()).hexdigest()==mr["forecast_sha256"]
                    losses=-np.log(np.where(y[WARM:],p[k],1-p[k]))
                    for key,part in (("loss_nats",losses),("pre_onset_loss_nats",losses[:ONSET-1]),
                                     ("post_onset_loss_nats",losses[ONSET-1:])):
                        errors["max_total_or_period_loss_nats"]=max(errors["max_total_or_period_loss_nats"],
                                                                     abs(math.fsum(part)-mr[key]))
                arrays=[ledger[prefix+x] for x in ("probe_ids","shadow_probabilities","log_e4","log_e5")]
                model_events={}
                for k,m in enumerate(ARMS[:2]):
                    ids,s,e4,e5,all_tests,partial,events,work,h_kind=recompute(p[k],y[WARM:],bits[WARM:],k==1)
                    assert np.array_equal(ids,arrays[0][k])
                    for name,actual,est in zip(("max_shadow_probability","max_log_E4","max_log_E5"),arrays[1:],(s,e4,e5),strict=True):
                        errors[name]=max(errors[name],compare_arrays(actual[k],est))
                    trace=row["search"][m]
                    assert len(trace["tests"])==len(all_tests)
                    assert (trace["partial"] is None)==(partial is None)
                    if partial is not None:
                        all_tests=all_tests+[partial]
                    if h_kind is not None:
                        assert trace["final_window"]["kind"]==h_kind
                    observed=trace["tests"]+([trace["partial"]] if partial is not None else [])
                    for model,indep in zip(observed,all_tests,strict=True):
                        assert tuple(model["pair"])==indep["pair"]
                        for key in ("start","end","age","outcome"):
                            assert model[key]==indep[key],key
                        if indep["outcome"]=="abandoned":
                            assert model["would_have_admitted_at_64"] is indep["would_have_admitted_at_64"]
                            a,b=model["counterfactual_full_log_e5"],indep["counterfactual_full_log_e5"]
                            assert (a is None)==(b is None)
                            if a is not None:
                                errors["max_extended_log_E5"]=max(errors["max_extended_log_E5"],abs(a-b))
                        for name in ("log_e4","log_e5"):
                            errors["max_event_log_evidence"]=max(errors["max_event_log_evidence"],abs(model[name]-indep[name]))
                    w=row["policies"][m]["work"]
                    for key in ("closed_tests","admissions","reviews","terminal_rejections","abandoned","stop_checks",
                                "shadow_pair_products","shadow_component_forecasts","shadow_evidence_updates",
                                "probe_blocks_started","duration_full_visits","duration_abandoned_visits","diagnostic_e4_terms",
                                "diagnostic_e5_terms","review_logsumexp_terms","stop_logsumexp_terms","served_pair_products",
                                "served_pair_coefficient_updates","skipped_resident_visits","skipped_resident_blocks",
                                "stopped_capacity_visits"):
                        assert work[key]==w[key],(key,work[key],w[key],c,seed,m)
                    assert list(map(tuple,row["policies"][m]["final_pairs"]))==[j for _,j in events]
                    d=trace["acquisition"]
                    matching=next((t for t,j in events if j==target),None)
                    assert matching==d["matching_admitted_visit"]
                    # On these recorded interior probabilities the first gradient
                    # after opening is nonzero. If it happened earlier, verify
                    # the independently replayed trajectory below on the first seed.
                    influence=max(ONSET,matching+2) if matching is not None and matching+2<=T else None
                    assert d["first_actual_post_onset_nonzero_term"]==influence
                    wrong=[t for t,j in events if not(c in AMPLITUDES and j==target and t>=ONSET)]
                    assert d["false_fill_visits"]==wrong and d["unused_slots"]==4-len(events)
                    model_events[m]=events
                    totals.update({f"{m}_{key}":work[key] for key in
                        ("admissions","closed_tests","abandoned","terminal_rejections","reviews","shadow_pair_products","stop_checks")})
                    totals[f"{m}_partial_probes"]+=int(partial is not None)
                if idx==0:
                    for k,m in enumerate(ARMS[:2]):
                        roster={a:list(map(tuple,row["policies"][a]["initial_pairs"])) for a in ("fixed4","full","linear")}
                        roster["growing"]=[]
                        refit=previous.replay_forecasts(q,bits,y,roster,model_events[m])
                        for output,arm in zip(refit,(m,"fixed4","full","linear"),strict=True):
                            errors["max_independent_refit_probability"]=max(errors["max_independent_refit_probability"],
                                float(np.max(np.abs(output-p[ARMS.index(arm)]))))
                deltas[c].append(row["policies"]["early"]["loss_nats"]-row["policies"]["fixed64"]["loss_nats"])
    assert max(errors.values())<1e-8 and errors["max_independent_refit_probability"]<1e-12,errors
    for c, ds in deltas.items():
        assert abs(statistics.mean(ds)-result["conditions"][c]["summary"]["contrasts"]["early_minus_fixed64"]["mean_nats"])<1e-10
    doc=dict(status="PASS",inputs_reconstructed=120,independently_ranked_warm_rosters=24,
             served_forecast_vectors=120*len(ARMS),served_probabilities=120*len(ARMS)*T,
             distinct_model_trajectories_refit=5*5,refit_seed=SEEDS[0],
             checked_schedule_reconstructions=240,counts=totals,errors=errors,
             primary_or_diagnostic_early_minus_fixed64={c:statistics.mean(d) for c,d in deltas.items()},
             freeze_sha256=result["freeze_sha256"],results_sha256=digest(HERE/"results.json"),
             ledger_sha256=result["ledgers"],verification_sources={p.name:digest(p) for p in (Path(__file__),)},
             round_eight_independent_helpers_sha256=digest(R8))
    (HERE/"ledger_verification.json").write_text(json.dumps(doc,indent=2,allow_nan=False)+"\n")
    print(f"Verified {doc['served_probabilities']:,} served probabilities and {doc['checked_schedule_reconstructions']} schedules.")


if __name__=="__main__":
    main()
