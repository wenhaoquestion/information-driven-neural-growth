"""Reconstruct synthetic admissions from per-block sufficient statistics.

This audit never imports the tested learner. A resident's history starts in
warm-up or on its latest cold shadow's first row. Integrating the Bernoulli
likelihood for the two sides gives its log score on any subsequent block.
"""
from collections import Counter
import json
import math
from pathlib import Path
import random
import statistics
import sys

import numpy as np


HERE = Path(__file__).resolve().parent
J, B, W, T = 16, 64, 384, 16384
SEEDS = range(90700,90732)
CHANGES = (2701, 5438, 8175, 10912, 13649)
G = np.arange(-2,3)
THRESHOLD = math.log(10)


def draws(seed, condition, *, raw=False):
    names = list(range(J))
    random.Random(seed+1_000_000).shuffle(names)
    anchor, a, b, c, d = names[:5]
    if condition == "lasting":
        phases = [(CHANGES[0], T, a)]
    elif condition in ("recurring","recurring_phase"):
        phase = np.zeros(T,dtype=int)
        for k,first in enumerate(CHANGES,1):
            phase[first-1:] = k
        if condition == "recurring_phase":
            phase = np.roll(phase,-512*(seed-SEEDS[0]))
        edges = np.r_[0,np.flatnonzero(np.diff(phase))+1,T]
        targets = (None,a,b,c,d,a)
        phases = [(int(lo)+1,int(hi),targets[phase[lo]]) for lo,hi in zip(edges,edges[1:]) if phase[lo]]
    else:
        phases = []
    features = np.empty((W+T,J), dtype=np.int8)
    level = np.empty(W+T, dtype=np.int8)
    y = np.empty(W+T, dtype=np.int8)
    signal = np.full(W+T,-1, dtype=int)
    for first,last,identity in phases:
        signal[W+first-1:W+last] = identity
    rng = random.Random(seed)
    for k, row in enumerate(features):
        row[:] = [rng.getrandbits(1) for _ in range(J)]
        level[k] = rng.getrandbits(1)
        logit = .4*(2*level[k]-1) + .65*(2*row[anchor]-1)
        if signal[k] != -1:
            logit += 1.8*(2*row[signal[k]]-1)
        y[k] = rng.random() < 1/(1+math.exp(-logit))
    if raw:
        return 1/(1+np.exp(-.4*(2*level-1))), features, y
    # All birth/decision boundaries are multiples of B. Compress into exact
    # counts of each base-logit and label combination for each side/feature.
    groups = np.eye(4, dtype=np.int16)[2*level+y].reshape((-1,B,4))
    right = np.einsum("tij,tik->tjk",features.reshape((-1,B,J)),groups)
    counts = np.stack([groups.sum(axis=1)[:,None,:] - right, right], axis=2)
    prefix = np.concatenate([np.zeros_like(counts[:1]), counts.cumsum(axis=0)])
    q = 1/(1+np.exp(-np.array([-.4,-.4,.4,.4])))[:,None]
    log_ratios = np.array([0,1,0,1])[:,None]*G - np.log1p(q*np.expm1(G))
    return phases, prefix, log_ratios, condition


def marginal(counts, ratios):
    return (np.logaddexp.reduce(counts @ ratios, axis=-1)-math.log(5)).sum(axis=-1)


def oracle(setup, schedule, allow_events=None):
    phases, prefix, ratios, condition = setup
    warm = W//B
    residents = list(np.argsort(-marginal(prefix[warm],ratios),kind="stable")[:3])
    residents = [int(i) for i in residents]
    initial = residents.copy()
    start = dict.fromkeys(residents,0)
    history, origins, probes, events, alternatives = [], [], [], [], []
    recorded = {} if allow_events is None else {e["visit"]:e for e in allow_events}
    for block in range(T//B):
        k = warm+block
        sweep, candidate = divmod(block,J)
        history.append(residents.copy())
        origins.append(start.copy())
        if (schedule=="square" and math.isqrt(sweep)**2 != sweep) or candidate in residents:
            probes.append(None)
            continue
        probes.append(candidate)
        cold = marginal(prefix[k+1,candidate]-prefix[k,candidate],ratios)
        scores = []
        for expert in residents:
            # Normalize starting weights before multiplying the block joint.
            prior = (prefix[k,expert]-prefix[start[expert],expert]) @ ratios
            prior -= np.logaddexp.reduce(prior,axis=1,keepdims=True)
            block_log = (prefix[k+1,expert]-prefix[k,expert]) @ ratios
            scores.append(float(np.logaddexp.reduce(prior + block_log,axis=1).sum()))
        weakest = int(np.argmin(scores))
        promote = cold-scores[weakest] >= THRESHOLD
        t = (block+1)*B
        if allow_events is not None:
            assert promote == (t in recorded) or abs(cold-scores[weakest]-THRESHOLD)<1e-10
            promote = t in recorded
            if promote:
                e = recorded[t]
                assert e["incoming"] == candidate
                chosen = residents.index(e["outgoing"])
                if chosen != weakest:
                    gap = scores[chosen]-scores[weakest]
                    assert 0 <= gap < 1e-10, (t, gap, scores)
                    alternatives.append(dict(visit=t,gap=gap))
                    weakest = chosen
        if promote:
            out = residents[weakest]
            events.append(dict(visit=(block+1)*B, outgoing=out, incoming=candidate))
            del start[out]
            residents[weakest] = candidate
            start[candidate] = k
    phase_stats = []
    for onset,end,target in phases:
        idx = range((onset-1)//B,(end-1)//B+1)
        first_served = next((max(onset,1+i*B) for i in idx if target in history[i]),None)
        first_probe = next((max(onset,1+i*B) for i in idx if target == probes[i]),None)
        phase_stats.append(dict(target=target, onset=onset, end=end,
                                resident_at_onset=target in history[(onset-1)//B],
                                first_served=first_served, first_probe=first_probe,
                                first_served_delay=(first_served-onset if first_served is not None else None),
                                true_probe_visits=sum(min(end,(i+1)*B)-max(onset,i*B+1)+1 for i in idx
                                                      if probes[i] == target),
                                resident_exposure=sum(min(end,(i+1)*B)-max(onset,i*B+1)+1 for i in idx
                                                      if target in history[i])))
    returned = None
    if condition == "recurring":
        target = phases[0][2]
        first_end, return_start = phases[0][1], phases[-1][0]
        path = [target in history[i] for i in range((first_end-1)//B,(return_start-1)//B+1)]
        start_block = origins[(return_start-1)//B].get(target)
        age = None if start_block is None else W + return_start - 1 - start_block*B
        returned = dict(resident_at_exit=path[0], resident_at_return=path[-1],
                        continuously_retained=all(path), reacquired_during_gap=path[0] and path[-1] and not all(path),
                        acquired_during_gap=not path[0] and path[-1], state_age_at_return=age)
    return dict(initial=initial, final=residents, reviews=sum(s is not None for s in probes),
                events=events, alternatives=alternatives, phases=phase_stats, returned=returned)


def run():
    all_runs = {}
    for condition in ("lasting","recurring","stationary","recurring_phase"):
        pairs = []
        for seed in SEEDS:
            setup = draws(seed,condition)
            pairs.append(dict(seed=seed, **{s:oracle(setup,s) for s in ("dense","square")}))
        for schedule in ("dense","square"):
            results = [r[schedule] for r in pairs]
            print(condition,schedule,"mean reviews",statistics.mean(r["reviews"] for r in results),
                  "mean admissions",statistics.mean(len(r["events"]) for r in results))
            if condition == "recurring":
                for p in range(5):
                    ps = [r["phases"][p] for r in results]
                    found = [v["first_served_delay"] for v in ps if v["first_served_delay"] is not None]
                    print(" phase",p+1,"resident at onset",sum(v["resident_at_onset"] for v in ps),
                          "ever served",len(found),"median time to first served among hits",
                          statistics.median(found) if found else None)
                print(" return",dict(Counter(k for r in results for k,v in r["returned"].items()
                                             if isinstance(v,bool) and v)))
        all_runs[condition] = pairs
    return all_runs


def compare_api(seed, condition):
    """Compare the reconstructed path with the specialist's public model replay."""
    sys.path.insert(0,str(HERE.parent / "prototype"))
    from search_bank import warm_root
    from batched import run_arm
    p,x,y = draws(seed,condition,raw=True)
    warm = warm_root(J, zip(p[:W],x[:W],y[:W]))
    counts = draws(seed,condition)
    for schedule in ("square", "dense"):
        measured = run_arm(warm,p[W:],x[W:],y[W:],schedule+"_share")
        events = [dict(visit=e["step"],incoming=e["incoming"],outgoing=e["outgoing"])
                  for e in measured["events"]]
        predicted = oracle(counts,schedule,allow_events=events)
        assert predicted["initial"] == measured["initial_served"]
        assert predicted["events"] == events, (seed,condition,schedule,predicted["events"],events)
        assert predicted["final"] == measured["final_served"]
        assert predicted["reviews"] == measured["accounting"]["proposal_reviews"]
        print("API match",seed,condition,schedule,len(events),"admissions;",
              "roundoff-equivalent outgoing choices",predicted["alternatives"])


def verify_saved(paths):
    data = json.loads((HERE.parent/"prototype"/"results.json").read_text())
    audited = 0
    near_ties = []
    not_exact = 0
    changed_misses = Counter()
    registered = {}
    for condition,pairs in paths.items():
        for row,pair in zip(data["conditions"][condition]["seeds"],pairs,strict=True):
            assert row["seed"] == pair["seed"]
            for schedule in ("dense","square"):
                free = pair[schedule]
                for transition in (("share",) if condition=="recurring_phase" else ("share","reset")):
                    measured = row["policies"][schedule+"_"+transition]
                    events = [dict(visit=e["step"],incoming=e["incoming"],outgoing=e["outgoing"])
                              for e in measured["admissions"]]
                    expected = free
                    if expected["events"] != events:
                        expected = oracle(draws(row["seed"],condition),schedule,allow_events=events)
                        not_exact += 1
                        for choice in expected["alternatives"]:
                            near_ties.append((row["seed"],condition,schedule,transition,choice))
                    assert expected["initial"] == measured["initial_served"]
                    assert expected["events"] == events, (row["seed"],condition,schedule,"admissions")
                    assert expected["final"] == measured["final_served"]
                    assert expected["reviews"] == measured["work"]["proposal_reviews"]
                    phases = [ep for ep in measured["episodes"] if ep["feature"] is not None]
                    for a,b in zip(expected["phases"],phases,strict=True):
                        assert (a["onset"],a["end"],a["target"]) == (b["start"],b["end"],b["feature"])
                        assert a["first_served"] == b["first_served_visit"]
                        assert a["first_served_delay"] == b["delay_labels"]
                        assert a["resident_at_onset"] == b["served_at_onset"]
                        if "true_feature_window_overlaps" in b:
                            assert a["true_probe_visits"] == sum(w["charged_probe_visits"] for w in b["true_feature_window_overlaps"])
                    if expected["returned"]:
                        back = expected["returned"]
                        assert back["resident_at_exit"] == phases[-1]["served_at_first_A_last_forecast"]
                        assert back["continuously_retained"] == phases[-1]["continuous_from_first_A_last_forecast"]
                        assert back["state_age_at_return"] == phases[-1]["age_at_return_if_already_served"]
                    if transition == "share":
                        key = condition+"_"+schedule
                        if condition=="recurring":
                            summary = registered.setdefault(key,
                                dict(served_at_onset=[0]*5, hits=[0]*5, continuous_A_returns=0))
                            for i,episode in enumerate(expected["phases"]):
                                summary["served_at_onset"][i] += int(episode["resident_at_onset"])
                                summary["hits"][i] += int(episode["first_served"] is not None)
                            summary["continuous_A_returns"] += int(expected["returned"]["continuously_retained"])
                        changed_misses[key] += sum((a["first_served"] is None) != (b["first_served"] is None)
                                                   for a,b in zip(free["phases"],expected["phases"],strict=True))
                    audited += 1
    unique_choices = {(seed,case,schedule,action["visit"]) for seed,case,schedule,_,action in near_ties}
    receipt = dict(policy_paths=audited, exact_free_running_paths=audited-not_exact,
                   conditional_paths=not_exact, roundoff_choices_counted_once_across_transitions=len(unique_choices),
                   largest_chosen_minus_minimum_resident_score_gap_nats=max(
                       (a["gap"] for _,_,_,_,a in near_ties), default=0.),
                   interpretation="The recorded evictee is within 1e-10 nats of the independently computed weakest candidate. "
                                  "In a conditional replay we then use that evictee for subsequent reviews.",
                   comparable_free_vs_recorded_spells_with_changed_hit_or_miss=dict(changed_misses),
                   verified_recurring=registered)
    (HERE/"discovery.json").write_text(json.dumps(receipt,indent=2)+"\n")
    print(json.dumps(receipt,indent=2))


if __name__=="__main__":
    if len(sys.argv)==2:
        for case in ("lasting","recurring","stationary"):
            compare_api(int(sys.argv[1]),case)
    else:
        verify_saved(run())
