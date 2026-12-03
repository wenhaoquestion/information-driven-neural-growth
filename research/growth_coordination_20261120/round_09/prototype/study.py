"""Paired, frozen controlled study of a four-alternative early-abandon rule."""

from concurrent.futures import ProcessPoolExecutor
import hashlib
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

import numpy as np


HERE = Path(__file__).resolve().parent
PROJECT = HERE.parents[3]
SEEDS = tuple(range(90900, 90924))
PRIMARY = ("parity18", "parity075", "linear18", "stationary")
DIAGNOSTIC = ("parity035_diagnostic",)
AMPLITUDE = {"parity18": 1.8, "parity075": .75, "parity035_diagnostic": .35}
SEARCH = ("fixed64", "early")
FIXED = ("fixed4", "full", "linear")
POLICIES = SEARCH + FIXED + ("base",)
CONTRASTS = (("early", "fixed64"),) + tuple((mode, control) for mode in SEARCH for control in FIXED)
J, WARM, T, ONSET, BLOCK = 12, 384, 12_288, 2049, 64
PAIRS = list(combinations(range(J), 2))
PAIR_ID = {x:i for i,x in enumerate(PAIRS)}
OFFSETS = np.arange(-2., 3.)


def sha(path):
    with path.open("rb") as stream:
        return hashlib.file_digest(stream, "sha256").hexdigest()


def forecast_digest(p):
    return hashlib.sha256(p.astype(">f8", copy=False).tobytes()).hexdigest()


def inputs(seed, condition):
    if condition not in PRIMARY + DIAGNOSTIC:
        raise ValueError("unregistered condition")
    ids = list(range(J))
    random.Random(seed + 1_000_000).shuffle(ids)
    anchor, a, b = ids[:3]
    rng = random.Random(seed)
    n = WARM + T
    bits = np.empty((n,J), dtype=np.uint8)
    bases = np.empty(n)
    labels = np.empty(n, dtype=np.uint8)
    for i in range(n):
        x = tuple(rng.getrandbits(1) for _ in range(J))
        b0 = .4*(2*rng.getrandbits(1)-1)
        u = rng.random()
        eta = b0 + .65*(2*x[anchor]-1)
        if i >= WARM+ONSET-1:
            if condition in AMPLITUDE:
                eta += AMPLITUDE[condition]*(2*x[a]-1)*(2*x[b]-1)
            elif condition == "linear18":
                eta += 1.8*(2*x[a]-1)
        bits[i] = x
        bases[i] = 1/(1+math.exp(-b0))
        labels[i] = u < 1/(1+math.exp(-eta))
    rows = np.empty(n,dtype=[("base",">f8"),("bits","u1",(J,)),("label","u1")])
    rows["base"], rows["bits"], rows["label"] = bases, bits, labels
    hashes = {k:hashlib.sha256(v.tobytes()).hexdigest() for k,v in
              (("input_sha256",rows),("warm_sha256",rows[:WARM]))}
    return (anchor,a,b), bases, bits, labels, hashes


def loss(p, y):
    return np.where(y, -np.log(p), -np.log1p(-p))


def evidence_paths(eta, labels, bits, pair, lo, hi):
    idx = slice(lo-1, hi)
    z = (2*bits[idx,pair[0]].astype(np.int8)-1) * (2*bits[idx,pair[1]].astype(np.int8)-1)
    sign = 1 - 2*labels[idx].astype(np.int8)
    parent = eta[idx]
    alternative = parent[:,None] + OFFSETS[None,:]*z[:,None]
    contributions = (np.logaddexp(0., sign*parent)[:,None]
                     - np.logaddexp(0., sign[:,None]*alternative))
    cum = np.cumsum(contributions, axis=0)
    return (np.logaddexp.reduce(cum[:,(0,1,3,4)],axis=1) - math.log(4),
            np.logaddexp.reduce(cum,axis=1) - math.log(5))


def score_search_tests(mode, events, probes, shadow, p, eta, labels, bits, final_window):
    log4, log5 = np.full(T,np.nan), np.full(T,np.nan)
    partial = None
    if final_window["kind"] == "probe" and final_window["age"]:
        pair = tuple(final_window["candidate_pair"])
        partial = dict(start=T-final_window["age"]+1, end=T, age=final_window["age"],
                       pair=list(pair), outcome="partial", log_e4=None, log_e5=None)
    active_visits = 0
    for e in events + ([partial] if partial else []):
        pair = tuple(e["pair"])
        start, end, age = e["start"], e["end"], e["age"]
        span = slice(start-1,end)
        assert age == end-start+1 and 1 <= age <= BLOCK
        assert np.isnan(log4[span]).all() and np.all(probes[span] == PAIR_ID[pair])
        e4,e5 = evidence_paths(eta,labels,bits,pair,start,end)
        log4[span], log5[span] = e4,e5
        active_visits += age
        telescoped = np.cumsum(loss(p[span],labels[span]) - loss(shadow[span],labels[span]))
        np.testing.assert_allclose(telescoped,e5,rtol=0,atol=2e-10)
        if e["outcome"] == "partial":
            assert abs(final_window["log_e4"]-e4[-1])<2e-10
            assert abs(final_window["log_e5"]-e5[-1])<2e-10
            e["log_e4"], e["log_e5"] = float(e4[-1]),float(e5[-1])
        else:
            assert abs(e["log_e4"]-e4[-1])<2e-10 and abs(e["log_e5"]-e5[-1])<2e-10
        stops = np.flatnonzero(e4[7:63] <= -math.log(16)) + 8
        if mode == "early":
            assert ((len(stops) == 1 and stops[0] == age) if e["outcome"]=="abandoned" else not len(stops))
        if e["outcome"] in ("admitted","rejected"):
            assert age == BLOCK and (e["outcome"]=="admitted") == (e5[-1] >= math.log(10))
        if e["outcome"] == "abandoned":
            assert mode == "early" and 8 <= age < BLOCK
            hypothetical = start+BLOCK-1
            if hypothetical <= T:
                _, extended = evidence_paths(eta,labels,bits,pair,start,hypothetical)
                e["counterfactual_full_log_e5"] = float(extended[-1])
                e["would_have_admitted_at_64"] = bool(extended[-1] >= math.log(10))
            else:
                e["counterfactual_full_log_e5"] = e["would_have_admitted_at_64"] = None
    assert active_visits == np.sum(probes>=0)
    assert np.array_equal(np.isfinite(log4), probes>=0)
    return partial, log4, log5


def discovery(events, partial, probes, target, post_influence, is_parity):
    target_id = PAIR_ID[target]
    admitted = [e for e in events if e["outcome"]=="admitted"]
    matching = [e for e in admitted if tuple(e["pair"])==target]
    assert len(matching) <= 1
    target_tests = [e for e in events+([partial] if partial else []) if tuple(e["pair"])==target]
    cold = [e for e in target_tests if e["start"] >= ONSET]
    target_closed = [e for e in cold if e["outcome"]!="partial"]
    target_abandons = [e for e in cold if e["outcome"]=="abandoned"]
    target_64 = [e for e in cold if e["age"]==BLOCK]
    probes_post = np.flatnonzero(probes[ONSET-1:] == target_id) + ONSET
    first = matching[0]["end"] if matching else None
    first_service = first+1 if first is not None and first<T else None
    early_fill = admitted[3]["end"] if len(admitted)==4 else None
    abandoned = [e for e in events if e["outcome"]=="abandoned"]
    truth = [e for e in admitted if is_parity and tuple(e["pair"])==target and e["end"]>=ONSET]
    wrong = [e for e in admitted if e not in truth]
    visits = lambda test_list,key: test_list[0][key] if test_list else None
    delay = lambda v: max(0,v-ONSET) if v is not None else None
    return dict(
        target_pair=list(target), generating_pair=is_parity, matching_admitted_visit=first,
        matching_admitted_pre_onset=first is not None and first < ONSET,
        admitted_delay=delay(first), first_served_visit=first_service, first_service_delay=delay(first_service),
        first_actual_post_onset_nonzero_term=post_influence,
        first_actual_post_onset_nonzero_delay=delay(post_influence), missed_trained_influence=post_influence is None,
        first_post_onset_target_probe=int(probes_post[0]) if len(probes_post) else None,
        first_fresh_post_onset_target_start=visits(cold,"start"),
        first_fresh_post_onset_target_close=visits(target_closed,"end"),
        first_full64_post_onset_target_close=visits(target_64,"end"),
        post_onset_target_test_starts=[e["start"] for e in cold], post_onset_target_revisits=max(0,len(cold)-1),
        post_onset_target_early_dismissals=[e["end"] for e in target_abandons],
        post_onset_target_early_dismissals_would_pass64=sum(e["would_have_admitted_at_64"] is True for e in target_abandons),
        post_onset_target_early_dismissals_censored=sum(e["would_have_admitted_at_64"] is None for e in target_abandons),
        post_onset_target_complete64_failures=sum(e["outcome"]=="rejected" for e in target_64),
        closed_tests=len(events), early_abandoned=len(abandoned),
        abandoned_fraction=len(abandoned)/len(events) if events else None,
        local_abandons_would_pass64=sum(e["would_have_admitted_at_64"] is True for e in abandoned),
        local_abandons_censored=sum(e["would_have_admitted_at_64"] is None for e in abandoned),
        distinct_pairs_probed=len(np.unique(probes[probes>=0])), distinct_pairs_closed=len({tuple(e["pair"]) for e in events}),
        admissions=len(admitted), false_fills=len(wrong), false_fill_visits=[e["end"] for e in wrong],
        post_onset_false_fills=sum(e["end"]>=ONSET for e in wrong), unused_slots=4-len(admitted),
        capacity_visit=early_fill, capacity_before_onset=early_fill is not None and early_fill<ONSET,
        capacity_limited_miss=is_parity and not matching and early_fill is not None and early_fill<T)


def run(seed, condition):
    from stop_head import commission

    (anchor,a,b), q,x,labels, hashes = inputs(seed,condition)
    target = tuple(sorted((a,b)))
    warm = list(zip([0]*WARM,q[:WARM].tolist(),x[:WARM],labels[:WARM].tolist(),strict=True))
    observed = list(zip(q[WARM:].tolist(),x[WARM:],labels[WARM:].tolist(),strict=True))
    y = labels[WARM:]
    p = np.empty((len(POLICIES),T))
    probes = np.full((len(SEARCH),T),-1,dtype=np.int16)
    shadow = np.full((len(SEARCH),T),np.nan)
    logits = np.empty((len(SEARCH),T))
    log4,log5 = np.full_like(shadow,np.nan),np.full_like(shadow,np.nan)
    traces, policies = {}, {}
    for k,mode in enumerate(POLICIES):
        report = {}
        if mode == "base":
            p[k] = q[WARM:]
        else:
            model = commission(J,[0],warm,mode=mode)
            initial = model.accounting()
            events = []
            target_seat = post_influence = None
            for index,(base,bits,label) in enumerate(observed):
                t = index+1
                prob,ticket = model.forecast(0,base,bits)
                p[k,index] = prob
                if mode in SEARCH:
                    logits[k,index] = ticket.eta
                    if ticket.candidate_pair is not None:
                        probes[k,index] = PAIR_ID[tuple(ticket.candidate_pair)]
                        shadow[k,index] = ticket.shadow_probability
                    if target_seat is not None and t>=ONSET and post_influence is None:
                        if model.states[0].pair_weights[target_seat] != 0:
                            post_influence = t
                model.update(0,base,bits,label,ticket)
                if mode in SEARCH and model.last_test is not None and model.last_test["step"]==t:
                    e = model.last_test
                    event = dict(start=e["start_route_visit"],end=e["route_visit"],age=e["age"],
                                 pair=list(e["pair"]),outcome=e["status"],log_e4=e["log_e4"],log_e5=e["log_e5"])
                    events.append(event)
                    if e["status"]=="admitted" and tuple(e["pair"])==target:
                        target_seat = model.states[0].ids.tolist().index(list(target))
            work = model.accounting()
            assert work["forecast_calls"]==work["update_calls"]==T
            report.update(initial_pairs=initial["selected"]["0"], final_pairs=work["selected"]["0"],
                          work=work, average_served_pairs=work["served_pair_coefficient_updates"]/T,
                          warm_contains_target=list(target) in initial["selected"]["0"])
            if mode in SEARCH:
                last = model.window(0)
                partial,log4[k],log5[k] = score_search_tests(mode,events,probes[k],shadow[k],p[k],logits[k],y,x[WARM:],last)
                assert work["closed_tests"]==len(events)
                assert work["abandoned"]==sum(e["outcome"]=="abandoned" for e in events)
                assert work["admissions"]==sum(e["outcome"]=="admitted" for e in events)
                assert work["shadow_component_forecasts"]==work["shadow_evidence_updates"]==5*int(np.sum(probes[k]>=0))
                traces[mode] = dict(tests=events,partial=partial,final_window=last,
                                    acquisition=discovery(events,partial,probes[k],target,post_influence,condition in AMPLITUDE))
        assert np.all((p[k]>0) & (p[k]<1))
        losses = loss(p[k],y)
        report.update(loss_nats=float(np.sum(losses)),pre_onset_loss_nats=float(np.sum(losses[:ONSET-1])),
                      post_onset_loss_nats=float(np.sum(losses[ONSET-1:])),forecast_sha256=forecast_digest(p[k]))
        policies[mode] = report
    work_diffs = {key:policies["early"]["work"][key]-policies["fixed64"]["work"][key] for key in
                  ("shadow_pair_products","served_pair_products","shadow_component_forecasts",
                   "shadow_evidence_updates","closed_tests","admissions","stop_checks","peak_state_array_bytes")}
    row = dict(seed=seed,condition=condition,anchor=anchor,A=a,B=b,**hashes,policies=policies,search=traces,
               materialized_input_bits=J*(WARM+T),early_minus_fixed64_work=work_diffs,
               contrasts={f"{m}_minus_{c}":{period:policies[m][period]-policies[c][period]
                   for period in ("loss_nats","pre_onset_loss_nats","post_onset_loss_nats")} for m,c in CONTRASTS})
    packed = np.packbits(x,axis=1,bitorder="little").view("<u2").ravel()
    return row, (q,packed,labels,p,probes,shadow,log4,log5)


def delay_summary(values):
    kept = [v for v in values if v is not None]
    return dict(observed=len(kept),missed=len(values)-len(kept),median=statistics.median(kept) if kept else None,
                minimum=min(kept,default=None),maximum=max(kept,default=None))


def paired(deltas):
    avg = statistics.mean(deltas)
    rad = 1.96 * statistics.stdev(deltas)/math.sqrt(len(deltas))
    return dict(mean_nats=avg,mean_nats_per_visit=avg/T,approx_95_nats=[avg-rad,avg+rad],
                wins_ties_losses=[sum(d< -1e-8 for d in deltas),sum(abs(d)<=1e-8 for d in deltas),
                                  sum(d>1e-8 for d in deltas)],seed_ordered_deltas_nats=deltas)


def summary(rows):
    arms,search = {},{}
    for m in POLICIES:
        rr = [r["policies"][m] for r in rows]
        item = {"mean_"+key:statistics.mean(z[key] for z in rr) for key in
                ("loss_nats","pre_onset_loss_nats","post_onset_loss_nats")}
        if m != "base":
            numeric = [k for k,v in rr[0]["work"].items() if type(v) in (float,int)]
            item["mean_work"] = {k:statistics.mean(z["work"][k] for z in rr) for k in numeric}
            item["mean_served_pairs"] = statistics.mean(z["average_served_pairs"] for z in rr)
        arms[m] = item
    for mode in SEARCH:
        acq = [r["search"][mode]["acquisition"] for r in rows]
        n_closed = sum(a["closed_tests"] for a in acq)
        totals = {k:sum(a[k] for a in acq) for k in ("closed_tests","early_abandoned","false_fills","admissions",
                     "unused_slots","post_onset_false_fills","post_onset_target_early_dismissals_would_pass64",
                     "post_onset_target_early_dismissals_censored","local_abandons_would_pass64","local_abandons_censored",
                     "post_onset_target_complete64_failures","capacity_limited_miss")}
        search[mode] = dict(totals=totals,pooled_abandon_fraction=totals["early_abandoned"]/n_closed if n_closed else None,
                 mean_per_seed_abandon_fraction=statistics.mean(a["abandoned_fraction"] for a in acq),
                 target_abandoned_windows=sum(len(a["post_onset_target_early_dismissals"]) for a in acq),
                 target_abandoned_seeds=sum(bool(a["post_onset_target_early_dismissals"]) for a in acq),
                 missed_trained_influence=sum(a["missed_trained_influence"] for a in acq),
                 filled_capacity=sum(a["capacity_visit"] is not None for a in acq),
                 filled_before_onset=sum(a["capacity_before_onset"] for a in acq),
                 partial_windows=sum(r["search"][mode]["partial"] is not None for r in rows),
                 delay_to_admission=delay_summary([a["admitted_delay"] for a in acq]),
                 delay_to_trained_influence=delay_summary([a["first_actual_post_onset_nonzero_delay"] for a in acq]),
                 delay_to_first_post_onset_probe=delay_summary([a["first_post_onset_target_probe"]-ONSET
                     if a["first_post_onset_target_probe"] is not None else None for a in acq]))
    differences = {k:statistics.mean(r["early_minus_fixed64_work"][k] for r in rows)
                   for k in rows[0]["early_minus_fixed64_work"]}
    return dict(policies=arms,search=search,mean_early_minus_fixed64_work=differences,
                contrasts={f"{m}_minus_{c}":paired([r["contrasts"][f"{m}_minus_{c}"]["loss_nats"]
                           for r in rows]) for m,c in CONTRASTS})


def frozen():
    manifest = HERE/"freeze.json"
    pinned = json.loads(manifest.read_text())["sha256"]
    required = [HERE/f for f in ("PROTOCOL.md","API.md","study.py","stop_head.py")]
    for path in required:
        if path.relative_to(PROJECT).as_posix() not in pinned:
            raise ValueError(f"missing frozen file {path.name}")
    for path,d in pinned.items():
        if sha(PROJECT/path) != d:
            raise ValueError(f"changed frozen source {path}")
    return sha(manifest)


def job(args):
    row,trace = run(*args)
    if args[0]==SEEDS[0]:
        copy,repeated = run(*args)
        assert row==copy and all(np.array_equal(a,b,equal_nan=True) for a,b in zip(trace,repeated,strict=True))
    return row,trace


def publish(src, target):
    if target.exists():
        if sha(src)!=sha(target):
            raise RuntimeError(f"replayed result differs from the recorded {target.name}")
    else:
        os.replace(src,target)


def main():
    lock = frozen()
    workers = int(sys.argv[1]) if len(sys.argv)==2 else 4
    result = dict(freeze_sha256=lock,python=platform.python_version(),numpy=np.__version__,seeds=list(SEEDS),
                  policies=list(POLICIES),search_policies=list(SEARCH),primary_conditions=list(PRIMARY),
                  diagnostic_conditions=list(DIAGNOSTIC),width=J,warm_rows=WARM,scored_visits=T,onset=ONSET,
                  repeated_seed=SEEDS[0],ledgers={},conditions={},
                  ledger_layout="One file per condition. Within seed_N_, bases,feature_masks,labels include warm then "
                  "deployment. Each mask is a little-endian 12-bit field. probabilities[policy,t] is issued pre-label. "
                  "probe_ids,shadow_probabilities,log_e4,log_e5[search_policy,t] have -1 / NaN at idle visits; "
                  "evidence uses the current label, with t zero-based. Windows and admissions in results are one-based.")
    fields = ("bases","feature_masks","labels","probabilities","probe_ids","shadow_probabilities","log_e4","log_e5")
    with tempfile.TemporaryDirectory(dir=HERE) as temp, ProcessPoolExecutor(max_workers=workers) as pool:
        tmp = Path(temp)
        for condition in PRIMARY+DIAGNOSTIC:
            arrays,rows = {},[]
            for row,trace in pool.map(job,[(s,condition) for s in SEEDS]):
                rows.append(row)
                for field,array in zip(fields,trace,strict=True):
                    arrays[f"seed_{row['seed']}_{field}"] = array
            assert [r["seed"] for r in rows]==list(SEEDS)
            result["conditions"][condition] = dict(seeds=rows,summary=summary(rows))
            name = f"{condition}_ledger.npz"
            np.savez_compressed(tmp/name,**arrays)
            result["ledgers"][name] = sha(tmp/name)
            print(f"{condition}: completed {len(rows)} seeds",flush=True)
        assert frozen()==lock
        (tmp/"results.json").write_text(json.dumps(result,separators=(",",":"),allow_nan=False)+"\n")
        for name in (*result["ledgers"],"results.json"):
            publish(tmp/name,HERE/name)


if __name__ == "__main__":
    main()
