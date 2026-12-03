"""Pre-registered, single-route study of learned pairwise logistic corrections."""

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
SEEDS = tuple(range(90800, 90824))
CONDITIONS = ("parity", "linear", "stationary")
MODES = ("growing", "fixed4", "full", "linear")
POLICIES = MODES + ("base",)
J, WARM, T, ONSET, B = 12, 384, 12_288, 2049, 64
PAIRS = list(combinations(range(J), 2))
PAIR_ID = {pair: idx for idx, pair in enumerate(PAIRS)}
CONTRASTS = (("growing", "fixed4"), ("growing", "linear"), ("growing", "full"),
             ("fixed4", "linear"), ("full", "linear"), ("fixed4", "full"))


def sha(path):
    with path.open("rb") as file:
        return hashlib.file_digest(file, "sha256").hexdigest()


def source(seed, condition):
    order = list(range(J))
    random.Random(seed + 1_000_000).shuffle(order)
    anchor, a, b = order[:3]
    rng = random.Random(seed)
    n = WARM + T
    bits, bases, labels = np.empty((n, J), np.uint8), np.empty(n), np.empty(n, np.uint8)
    for i in range(n):
        row = tuple(rng.getrandbits(1) for _ in range(J))
        base_logit = .4 * (2*rng.getrandbits(1)-1)
        u = rng.random()
        bases[i] = 1 / (1 + math.exp(-base_logit))
        eta = base_logit + .65 * (2*row[anchor]-1)
        if i >= WARM + ONSET - 1:
            if condition == "parity":
                eta += 1.8*(2*row[a]-1)*(2*row[b]-1)
            elif condition == "linear":
                eta += 1.8*(2*row[a]-1)
        labels[i] = u < 1 / (1 + math.exp(-eta))
        bits[i] = row
    canonical = np.empty(n, dtype=[("base", ">f8"), ("bits", "u1", (J,)), ("label", "u1")])
    canonical["base"], canonical["bits"], canonical["label"] = bases, bits, labels
    hashes = {k:hashlib.sha256(rows.tobytes()).hexdigest() for k,rows in
              (("warm_sha256", canonical[:WARM]), ("input_sha256", canonical))}
    return anchor, a, b, bases, bits, labels, hashes


def bernoulli_loss(probabilities, labels):
    return np.where(labels, -np.log(probabilities), -np.log1p(-probabilities))


def acquisition(target, record, candidate_ids, reviews, admitted, parity):
    chosen = PAIR_ID[target]
    visits = np.arange(1, T+1)
    probed = visits[candidate_ids == chosen]
    first_post = next((int(t) for t in probed if t >= ONSET), None)
    cold = [r for r in reviews if tuple(r["pair"]) == target and r["start"] >= ONSET]
    first_post_window = cold[0]["start"] if cold else None
    first_matching = next((e["route_visit"] for e in admitted if tuple(e["pair"]) == target), None)
    if first_matching is None:
        first_service = first_change = first_gradient = None
    else:
        first_service = first_matching+1 if first_matching+1 <= T else None
        first_gradient = first_service
        first_change = first_matching+2 if first_matching+2 <= T else None
    full_at = admitted[3]["route_visit"] if len(admitted) == 4 else None
    true_opportunities = [r for r in reviews if tuple(r["pair"]) == target]
    oracle = []
    for t in range(1+chosen*B, T+1, B*len(PAIRS)):
        if t >= ONSET and t+B-1 <= T:
            oracle.append(t)
    genuine = [e for e in admitted if parity and tuple(e["pair"]) == target and e["route_visit"] >= ONSET]
    def delay_from_onset(visit):
        return max(0, visit-ONSET) if visit is not None else None
    return dict(hidden_pair=list(target), is_generating_pair=parity,
                first_probe_visit=int(probed[0]) if len(probed) else None,
                first_post_onset_probe=first_post,
                full_cold_post_onset_reviews=len(cold),
                first_complete_post_onset_cold_window_start=first_post_window,
                first_complete_post_onset_cold_window_close=cold[0]["step"] if cold else None,
                first_post_onset_cold_window_delay=delay_from_onset(first_post_window),
                nominal_complete_post_onset_window_starts=oracle,
                actual_hidden_pair_reviews=[r["step"] for r in true_opportunities],
                admitted_visit=first_matching, admitted_pre_onset=first_matching is not None and first_matching < ONSET,
                first_service_visit=first_service, first_new_gradient_update=first_gradient,
                first_possible_nonzero_contribution=first_change,
                post_onset_first_service_delay=delay_from_onset(first_service),
                post_onset_first_contribution_delay=delay_from_onset(first_change),
                cold_post_onset_admission_delay=first_matching-ONSET
                if first_matching is not None and first_matching >= ONSET else None,
                post_onset_labels_consumed_at_matching_admission=first_matching-ONSET+1
                if first_matching is not None and first_matching >= ONSET else None,
                missed=first_service is None,
                capacity_limited_miss=first_service is None and full_at is not None and any(t>full_at for t in oracle),
                capacity_filled_visit=full_at, unused_capacity=4-len(admitted),
                visits_after_capacity_fill=T-full_at if full_at is not None else 0,
                distinct_tested_pairs=len(set(candidate_ids[candidate_ids>=0].tolist())),
                distinct_reviewed_pairs=len({tuple(r["pair"]) for r in reviews}),
                pre_onset_admissions=sum(e["route_visit"]<ONSET for e in admitted),
                false_admissions=len(admitted)-len(genuine),
                false_admissions_post_onset=sum(e["route_visit"]>=ONSET for e in admitted)-len(genuine),
                generating_pair_admissions_post_onset=len(genuine),
                visits_serving_hidden_pair_after_onset=T-max(first_service, ONSET)+1
                if first_service is not None else 0,
                final_served_pairs=record["selected"]["0"])


def run(seed, condition):
    from pair_head import commission
    anchor, a, b, bases, bits, labels, hashes = source(seed, condition)
    target = tuple(sorted((a, b)))
    warm = list(zip([0]*WARM, bases[:WARM].tolist(), bits[:WARM], labels[:WARM].tolist(), strict=True))
    observed = list(zip(bases[WARM:].tolist(), bits[WARM:], labels[WARM:].tolist(), strict=True))
    y = labels[WARM:]
    probs = np.empty((len(POLICIES), T))
    probes = np.full(T, -1, np.int16)
    shadow = np.full(T, np.nan, np.float64)
    reviews, admitted = [], []
    reports = {}
    for k, mode in enumerate(POLICIES):
        if mode == "base":
            probs[k] = bases[WARM:]
            report = {}
        else:
            arm = commission(J, [0], warm, mode=mode, block=B)
            before = arm.accounting()
            for t, (q,z,label) in enumerate(observed, 1):
                p, ticket = arm.forecast(0, q, z)
                probs[k,t-1] = p
                if mode == "growing" and ticket.candidate_pair is not None:
                    probes[t-1] = PAIR_ID[tuple(ticket.candidate_pair)]
                    shadow[t-1] = ticket.shadow_probability
                arm.update(0, q, z, label, ticket)
                if mode == "growing" and t%B == 0:
                    review = arm.last_review
                    if review is not None and review["step"] == t:
                        assert np.all(probes[t-B:t] == PAIR_ID[tuple(review["pair"])])
                        r = {**review,"pair":list(review["pair"]), "start":t-B+1}
                        score = np.sum(bernoulli_loss(probs[k,t-B:t], y[t-B:t])
                                       - bernoulli_loss(shadow[t-B:t], y[t-B:t]))
                        assert abs(float(score)-r["log_lr"]) < 1e-9
                        reviews.append(r)
                        if r["admitted"]:
                            event = dict(arm.last_event)
                            assert event["step"] == t and tuple(event["pair"]) == tuple(r["pair"])
                            event["pair"] = list(event["pair"])
                            admitted.append(event)
            work = arm.accounting()
            assert work["forecast_calls"] == work["update_calls"] == T
            selected = before["selected"]["0"]
            report = dict(initial_pairs=selected, final_pairs=work["selected"]["0"],
                          final_work=work, initial_work=before,
                          initial_contains_hidden_pair=list(target) in selected,
                          initial_contains_anchor_endpoint=any(anchor in ij for ij in selected),
                          initial_contains_A_endpoint=any(a in ij for ij in selected),
                          mean_served_pairs=work["served_pair_coefficient_updates"]/T)
            if mode == "growing":
                n = int(np.sum(probes>=0))
                assert work["reviews"] == len(reviews) and work["admissions"] == len(admitted)
                assert work["shadow_pair_products"] == n and work["shadow_component_forecasts"] == 5*n
                assert work["shadow_evidence_updates"] == 5*n
        assert np.all((probs[k]>0) & (probs[k]<1))
        losses = bernoulli_loss(probs[k], y)
        report.update(loss_nats=float(np.sum(losses)), pre_onset_loss_nats=float(np.sum(losses[:ONSET-1])),
                      post_onset_loss_nats=float(np.sum(losses[ONSET-1:])),
                      forecast_sha256=hashlib.sha256(probs[k].astype(">f8").tobytes()).hexdigest())
        reports[mode] = report
    discovered = acquisition(target, reports["growing"]["final_work"], probes, reviews, admitted, condition=="parity")
    metrics = dict(seed=seed, condition=condition, anchor=anchor, A=a, B=b, **hashes, policies=reports,
                   admissions=admitted, reviews=reviews, discovery=discovered,
                   materialized_input_bits=J*(WARM+T),
                   contrasts={f"{left}_minus_{right}": {
                       period:reports[left][period]-reports[right][period] for period in
                       ("loss_nats","pre_onset_loss_nats","post_onset_loss_nats")}
                       for left,right in CONTRASTS})
    packed = np.packbits(bits, axis=1, bitorder="little").view("<u2").ravel()
    return metrics, (bases, packed, labels, probs, probes, shadow)


def paired(rows, left, right):
    deltas = [r["policies"][left]["loss_nats"] - r["policies"][right]["loss_nats"] for r in rows]
    mean = statistics.mean(deltas)
    se = statistics.stdev(deltas) / math.sqrt(len(deltas))
    return dict(mean_nats=mean, mean_nats_per_visit=mean/T, approx_95_nats=[mean-1.96*se, mean+1.96*se],
                wins_ties_losses=[sum(v < -1e-8 for v in deltas), sum(abs(v)<=1e-8 for v in deltas), sum(v>1e-8 for v in deltas)],
                seed_ordered_deltas_nats=deltas)


def summary(rows):
    policies = {}
    for mode in POLICIES:
        runs = [r["policies"][mode] for r in rows]
        values = {k:statistics.mean(r[k] for r in runs) for k in
                  ("loss_nats", "pre_onset_loss_nats", "post_onset_loss_nats")}
        if mode != "base":
            work = runs[0]["final_work"]
            values.update(mean_numeric_work={k:statistics.mean(r["final_work"][k] for r in runs)
                                             for k,v in work.items() if type(v) in (int,float)},
                          mean_served_pairs=statistics.mean(r["mean_served_pairs"] for r in runs),
                          started_with_hidden_pair=sum(r["initial_contains_hidden_pair"] for r in runs))
        policies[mode] = values
    discoveries = [r["discovery"] for r in rows]
    def observed(key):
        delays = [d[key] for d in discoveries if d[key] is not None]
        return dict(n=len(delays), misses=len(rows)-len(delays), median=statistics.median(delays) if delays else None,
                    minimum=min(delays, default=None), maximum=max(delays,default=None))
    agg = {f"mean_{key}":statistics.mean(d[key] for d in discoveries) for key in
           ("false_admissions","false_admissions_post_onset","unused_capacity","distinct_tested_pairs",
            "distinct_reviewed_pairs","full_cold_post_onset_reviews","visits_serving_hidden_pair_after_onset")}
    agg.update(missed_hidden_pair=sum(d["missed"] for d in discoveries),
               capacity_limited_misses=sum(d["capacity_limited_miss"] for d in discoveries),
               matching_pair_admitted_pre_onset=sum(d["admitted_pre_onset"] for d in discoveries),
               filled_capacity=sum(d["capacity_filled_visit"] is not None for d in discoveries),
               filled_before_onset=sum((d["capacity_filled_visit"] or T+1)<ONSET for d in discoveries),
               post_onset_first_service_delay=observed("post_onset_first_service_delay"),
               post_onset_first_contribution_delay=observed("post_onset_first_contribution_delay"),
               cold_post_onset_admission_delay=observed("cold_post_onset_admission_delay"),
               first_post_onset_cold_window_delay=observed("first_post_onset_cold_window_delay"))
    result = dict(policies=policies, acquisition=agg,
                  contrasts={f"{left}_minus_{right}":paired(rows,left,right) for left,right in CONTRASTS})
    if rows[0]["condition"] == "parity":
        result["fixed4_warm_membership"] = {}
        for contains in (False, True):
            subset = [r for r in rows if r["policies"]["fixed4"]["initial_contains_hidden_pair"] == contains]
            key = "warm_selected_hidden_pair" if contains else "warm_omitted_hidden_pair"
            result["fixed4_warm_membership"][key] = dict(
                seeds=[r["seed"] for r in subset], mean_growing_minus_fixed4_nats=statistics.mean(
                    r["contrasts"]["growing_minus_fixed4"]["loss_nats"] for r in subset) if subset else None)
    return result


def lock_hash():
    path = HERE/"freeze.json"
    sources = json.loads(path.read_text())["sha256"]
    for file in (HERE/"study.py", HERE/"pair_head.py", HERE/"PROTOCOL.md", HERE/"API.md"):
        assert file.relative_to(PROJECT).as_posix() in sources
    for name, signature in sources.items():
        if sha(PROJECT/name) != signature:
            raise RuntimeError(f"Source differs from registration: {name}")
    return sha(path)


def replay_job(job):
    row, arrays = run(*job)
    if job[0] == SEEDS[0]:
        row2, arrays2 = run(*job)
        assert row == row2 and all(np.array_equal(a,b,equal_nan=True) for a,b in zip(arrays,arrays2,strict=True))
    return row, arrays


def publish(src, dst):
    if dst.exists():
        if sha(src) != sha(dst):
            raise RuntimeError(f"Repeated experiment differs from preserved {dst.name}")
    else:
        os.replace(src,dst)


def main():
    frozen = lock_hash()
    workers = int(sys.argv[1]) if len(sys.argv)>1 else 4
    result = dict(freeze_sha256=frozen, python=platform.python_version(), numpy=np.__version__,
                  seeds=list(SEEDS), policies=list(POLICIES), width=J, warm_rows=WARM, scored_visits=T,
                  onset=ONSET, repeated_seed=SEEDS[0], conditions={}, ledgers={},
                  ledger_layout="seed_N_{bases,feature_masks,labels} includes warm and scored rows. "
                  "probabilities[policy,visit-1], probe_ids and shadow_probabilities are deployment-only. "
                  "Masks are least-significant-bit first. Probe ID indexes the lexicographically sorted "
                  "pairs; -1 and NaN denote no shadow forecast.")
    with tempfile.TemporaryDirectory(dir=HERE) as tmp, ProcessPoolExecutor(max_workers=workers) as pool:
        directory = Path(tmp)
        for condition in CONDITIONS:
            arrays, rows = {}, []
            for row, trace in pool.map(replay_job, [(s, condition) for s in SEEDS]):
                rows.append(row)
                for name, field in zip(("bases","feature_masks","labels","probabilities","probe_ids","shadow_probabilities"),
                                       trace,strict=True):
                    arrays[f"seed_{row['seed']}_{name}"] = field
            assert [r["seed"] for r in rows] == list(SEEDS)
            result["conditions"][condition] = dict(seeds=rows, summary=summary(rows))
            name = f"{condition}_ledger.npz"
            np.savez_compressed(directory/name, **arrays)
            result["ledgers"][name] = sha(directory/name)
            print(f"{condition}: all {len(rows)} seed ledgers ready.", flush=True)
        assert lock_hash() == frozen
        (directory/"results.json").write_text(json.dumps(result,separators=(",",":"),allow_nan=False)+"\n")
        for name in (*result["ledgers"],"results.json"):
            publish(directory/name, HERE/name)


if __name__ == "__main__":
    main()
