"""Registered one-route comparison of dense and intermittent search opportunities."""

from concurrent.futures import ProcessPoolExecutor
import hashlib
import io
import json
import math
import os
from pathlib import Path
import platform
import random
import statistics
import sys
import tempfile
import time
import zipfile

import numpy as np


HERE = Path(__file__).resolve().parent
ROOT = HERE.parents[3]
R6 = HERE.parents[1] / "round_06"
SEEDS = tuple(range(90700, 90732))
CONDS = ("lasting", "recurring", "stationary", "recurring_phase")
J, B, WARM, T = 16, 64, 384, 16_384
CHANGES = (2701, 5438, 8175, 10912, 13649)
PAIRS = (("square_share", "dense_share"), ("square_reset", "dense_reset"),
         ("dense_share", "dense_reset"), ("square_share", "square_reset"),
         ("square_append_once", "dense_append_once"), ("square_append_all", "dense_append_all"),
         ("dense_append_once", "dense_share"), ("square_append_once", "square_share"),
         ("dense_append_all", "dense_share"), ("square_append_all", "square_share"),
         ("three_share", "three_bayes"), ("four_share", "four_bayes"), ("full_share", "full_bayes"))


def sha(path):
    return hashlib.sha256(path.read_bytes()).hexdigest()


def make_design(seed, condition):
    order = list(range(J))
    random.Random(seed + 1_000_000).shuffle(order)
    anchor, a, b, c, d = order[:5]
    if condition in ("recurring", "recurring_phase"):
        bounds = (1,) + CHANGES + (T+1,)
        regimes = (("warm_law", None), ("A", a), ("B", b), ("C", c), ("D", d), ("A_return", a))
    elif condition == "lasting":
        bounds, regimes = (1, CHANGES[0], T+1), (("warm_law", None), ("A", a))
    elif condition == "stationary":
        bounds, regimes = (1, T+1), (("warm_law", None),)
    else:
        raise ValueError("unknown study condition")
    episodes = [dict(name=name, feature=feature, start=lo, end=hi-1)
                for (name, feature), lo, hi in zip(regimes, bounds[:-1], bounds[1:], strict=True)]
    if condition == "recurring_phase":
        shift = 512 * (seed - SEEDS[0])
        segments = []
        for ep in episodes:
            for wrap in (0, T):
                first, last = ep["start"] - shift + wrap, ep["end"] - shift + wrap
                if first <= T and last >= 1:
                    segments.append(dict(ep, start=max(1, first), end=min(T, last),
                                         left_censored=first<1, right_censored=last>T))
        episodes = sorted(segments, key=lambda e: e["start"])
        assert episodes[0]["start"] == 1 and episodes[-1]["end"] == T
        assert all(e["end"]+1 == f["start"] for e,f in zip(episodes,episodes[1:]))
    return anchor, [a, b, c, d], episodes


def make_inputs(seed, anchor, episodes):
    """Materialize source draws once; access to true IDs ends with label generation."""
    source = random.Random(seed)
    n = WARM + T
    features = np.empty((n, J), dtype=np.uint8)
    bases = np.empty(n)
    labels = np.empty(n, dtype=np.uint8)
    signal = np.full(n, -1, dtype=np.intp)
    for ep in episodes:
        if ep["feature"] is not None:
            signal[WARM+ep["start"]-1:WARM+ep["end"]] = ep["feature"]
    for i in range(n):
        bits = tuple(source.getrandbits(1) for _ in range(J))
        logit = 0.4 * (2 * source.getrandbits(1) - 1)
        uniform = source.random()
        features[i] = bits
        bases[i] = 1 / (1 + math.exp(-logit))
        logit += 0.65 * (2*bits[anchor] - 1)
        if signal[i] >= 0:
            logit += 1.8 * (2*bits[signal[i]] - 1)
        labels[i] = uniform < 1 / (1 + math.exp(-logit))
    return bases, features, labels


def additive(warm, warm_rows, base, bits, labels):
    sys.path.insert(0, str(R6 / "checks"))
    from fixed_additive import FixedFour
    model = FixedFour(warm, warm_rows)
    leaf = model.heads[0]
    selected = list(leaf.indices)
    probabilities = np.empty(len(labels))
    for i, (p0, row, label) in enumerate(zip(base, bits, labels, strict=True)):
        p, ticket = model.forecast(float(p0), row)
        probabilities[i] = p
        model.update(float(p0), row, int(label), ticket)
    n = len(labels)
    storage = leaf.indices.itemsize * len(leaf.indices) + leaf.state.itemsize * len(leaf.state)
    return dict(probabilities=probabilities, events=[], initial_served=selected, final_served=selected,
                accounting=dict(forecast_calls=n, update_calls=n, candidate_forecasts=0, candidate_updates=0,
                                proposal_forecasts=0, proposal_updates=0, promotions=0, proposal_reviews=0,
                                forecast_feature_reads=4*n, update_feature_reads=4*n,
                                slope_updates=4*n, bias_updates=n, gradient_accumulator_updates=n,
                                state_array_bytes=storage, peak_state_array_bytes=storage,
                                warm_selector_rounds=4, warm_selector_rows=len(warm_rows),
                                warm_replay_visits=len(warm_rows), dense_warm_signed_bytes=8*len(warm_rows)*warm.j))


def base_result(probabilities):
    return dict(probabilities=probabilities, events=[], initial_served=[], final_served=[],
                accounting=dict(candidate_forecasts=0, candidate_updates=0, proposal_forecasts=0,
                                proposal_updates=0, proposal_reviews=0, promotions=0,
                                state_array_bytes=0, peak_state_array_bytes=0))


def trace_roster(initial, events):
    """A seat occupied after an update can first serve the subsequent numbered visit."""
    spans = {}
    open_at = {j: (1, WARM) for j in initial}
    for event in events:
        t, incoming, outgoing = event["step"], event["incoming"], event["outgoing"]
        if outgoing is not None:
            start, age = open_at.pop(outgoing)
            spans.setdefault(outgoing, []).append((start, t, age))
        assert incoming not in open_at
        open_at[incoming] = (t+1, B)
    for j, (start, age) in open_at.items():
        spans.setdefault(j, []).append((start, T+1, age))
    return spans, set(open_at)


def occupancy(spans):
    # The final resident set after the Tth label may first serve on T+1.
    return sum(max(0, min(T, last)-first+1)
               for lifetimes in spans.values() for first, last, _ in lifetimes)


def episode_metrics(episodes, spans, losses):
    rows = []
    for ep in episodes:
        start, end, feature = ep["start"], ep["end"], ep["feature"]
        r = dict(ep, loss_nats=float(np.sum(losses[start-1:end], dtype=np.float64)))
        if feature is not None:
            intervals = spans.get(feature, [])
            use = next(((max(start, first), first, age) for first, last, age in intervals
                        if first <= end and start <= last), None)
            r["missed"] = use is None
            r["served_at_onset"] = use is not None and use[0] == start
            r["first_served_visit"] = None if use is None else use[0]
            r["delay_labels"] = None if use is None else use[0]-start
            r["model_observations_at_first_service"] = None if use is None else use[2]+use[0]-use[1]
            if ep["name"] == "A_return" and "left_censored" not in ep:
                prior_end = next(e["end"] for e in episodes if e["name"] == "A")
                r["served_at_first_A_last_forecast"] = any(f <= prior_end <= l for f, l, _ in intervals)
                r["continuous_from_first_A_last_forecast"] = any(f <= prior_end and start <= l for f, l, _ in intervals)
                r["age_at_return_if_already_served"] = use[2]+start-use[1] if r["served_at_onset"] else None
        rows.append(r)
    return rows


def exposure(episode, spans, mode):
    """Compute target-specific probe-window overlap with a labeled spell from the calendar."""
    on, end, feature = episode["start"], episode["end"], episode["feature"]
    slots = [B*J*r + B*feature + 1 for r in range((T-1)//(B*J)+1)
             if mode=="dense_share" or math.isqrt(r)**2 == r]
    overlaps = []
    for start in slots:
        last = min(start+B-1,T)
        if last < on or start > end:
            continue
        matched = min(last,end)-max(start,on)+1
        resident = any(f <= start <= l for f,l,_ in spans.get(feature,[]))
        overlaps.append(dict(slot_start=start,slot_end=last,overlap_visits=matched,
                             charged_probe_visits=0 if resident else matched,skipped_resident=resident))
    return overlaps


def count_admissions(anchor, episodes, events):
    counts = dict(active_added_signal=0, persistent_warm_anchor=0, other_feature=0)
    for event in events:
        phase = next(e for e in episodes if e["start"] <= event["step"] <= e["end"])
        if event["incoming"] == phase["feature"]:
            counts["active_added_signal"] += 1
        elif event["incoming"] == anchor:
            counts["persistent_warm_anchor"] += 1
        else:
            counts["other_feature"] += 1
    return counts


def np_bytes(array):
    out = io.BytesIO()
    np.save(out, array, allow_pickle=False)
    return out.getvalue()


def store_member(archive, name, array):
    # Fixed timestamp and permissions give repeatable archive bytes.
    member = zipfile.ZipInfo(name + ".npy", (1980, 1, 1, 0, 0, 0))
    member.compress_type = zipfile.ZIP_DEFLATED
    member.external_attr = 0o600 << 16
    archive.writestr(member, np_bytes(array), compresslevel=3)


def run(seed, condition):
    from search_bank import ARMS, warm_root
    from batched import run_arm
    anchor, hidden, episodes = make_design(seed, condition)
    bases, bits, labels = make_inputs(seed, anchor, episodes)
    warm_rows = [(float(b), x, int(y)) for b,x,y in zip(bases[:WARM], bits[:WARM], labels[:WARM], strict=True)]
    warm = warm_root(J, warm_rows)
    x, y, base = bits[WARM:], labels[WARM:], bases[WARM:]
    policies = policy_names(condition, ARMS)
    output = np.empty((len(policies), T), dtype="<f8")
    metrics, elapsed = {}, {}
    for idx, mode in enumerate(policies):
        before = time.perf_counter()
        if mode == "base":
            arm = base_result(base)
        elif mode == "additive":
            arm = additive(warm, warm_rows, base, x, y)
        else:
            arm = run_arm(warm, base, x, y, mode)
        elapsed[mode] = time.perf_counter() - before
        p = np.asarray(arm["probabilities"])
        assert p.shape == (T,) and np.all((p>0) & (p<1))
        output[idx] = p
        loss = np.where(y, -np.log(p), -np.log1p(-p))
        w = arm["accounting"]
        assert w["candidate_forecasts"] == w["candidate_updates"]
        assert w["proposal_forecasts"] == w["proposal_updates"]
        events = arm["events"]
        assert len(events) == w["promotions"]
        spans, final = trace_roster(arm["initial_served"], events)
        assert final == set(arm["final_served"])
        if mode == "legacy" and events:
            # The first round-six shadow carries WARM historical observations in addition to B.
            first = events[0]
            if first["step"] == B:
                j = first["incoming"]
                f, l, age = spans[j][0]
                spans[j][0] = (f, l, age+WARM)
        resident_visits = occupancy(spans)
        if mode not in ("additive", "base"):
            assert resident_visits == w["candidate_forecasts"] - w["proposal_forecasts"]
            assert w["forecast_calls"] == w["update_calls"] == T
        episode_rows = episode_metrics(episodes, spans, loss)
        if condition in ("recurring", "recurring_phase") and mode in ("dense_share","square_share"):
            for e in episode_rows:
                if e["name"] in ("B","D","A_return"):
                    e["true_feature_window_overlaps"] = exposure(e, spans, mode)
        metrics[mode] = dict(
            loss_nats=float(np.sum(loss, dtype=np.float64)),
            forecast_sha256=hashlib.sha256(p.astype(">f8", copy=False).tobytes()).hexdigest(),
            initial_served=arm["initial_served"], final_served=arm["final_served"],
            resident_feature_visits=resident_visits, average_resident_features=resident_visits/T,
            admissions=events, admissions_by_signal=count_admissions(anchor, episodes, events),
            batch_source_feature_gathers=arm.get("batch_source_feature_gathers"),
            episodes=episode_rows, work=w)
    packed = np.packbits(bits, axis=1, bitorder="little").view("<u2").reshape(-1)
    trace = np.empty((len(labels), 8+J+1), dtype=np.uint8)
    trace[:,:8] = bases.astype(">f8").view(np.uint8).reshape(-1, 8)
    trace[:,8:-1], trace[:,-1] = bits, labels
    row = dict(seed=seed, condition=condition, anchor=anchor, A_B_C_D=hidden,
               input_sha256=hashlib.sha256(trace.tobytes()).hexdigest(),
               warm_sha256=hashlib.sha256(trace[:WARM].tobytes()).hexdigest(),
               phase_offset=512*(seed-SEEDS[0]) if condition=="recurring_phase" else 0,
               policies=metrics, warm_bank=warm.warm_accounting,
               input_dictionary_bits_materialized=J*(WARM+T))
    return row, (bases.astype("<f8"), packed, labels, output), elapsed


def paired(seed_rows, a, b):
    out = []
    for r in seed_rows:
        aa, bb = (r["policies"][k] for k in (a, b))
        diff = aa["loss_nats"] - bb["loss_nats"]
        saved = bb["work"]["candidate_forecasts"] - aa["work"]["candidate_forecasts"]
        out.append(dict(seed=r["seed"], delta_nats=diff, avoided_pairs=saved,
                        extra_nats_per_saved_pair=diff/saved if saved>0 else None))
    delta = [t["delta_nats"] for t in out]
    n = len(delta)
    avg = statistics.mean(delta)
    radius = 1.96 * statistics.stdev(delta) / math.sqrt(n)
    work = statistics.mean(t["avoided_pairs"] for t in out)
    return dict(seeds=out, mean_nats=avg, mean_nats_per_case=avg/T,
                approx_95_nats=[avg-radius, avg+radius],
                wins_ties_losses=[sum(d < -1e-8 for d in delta),sum(abs(d) <= 1e-8 for d in delta),
                                  sum(d > 1e-8 for d in delta)],
                mean_avoided_pairs=work, nats_per_saved_pair_pooled=avg/work if work>0 else None,
                pareto_weakly_better_seeds=sum(t["delta_nats"]<=0 and t["avoided_pairs"]>=0
                                               and (t["delta_nats"]<0 or t["avoided_pairs"]>0) for t in out))


def policy_names(condition, arms):
    return ("dense_share","square_share","base") if condition=="recurring_phase" else (*arms,"additive","base")


def summary(seed_rows, policies, phase=False):
    arms = {}
    for mode in policies:
        runs = [r["policies"][mode] for r in seed_rows]
        episodes = {}
        names = sorted({e["name"] for r in runs for e in r["episodes"]})
        for name in names:
            traces = [e for r in runs for e in r["episodes"] if e["name"]==name]
            metrics = {"spells": len(traces), "mean_loss_nats_per_seed": sum(e["loss_nats"] for e in traces)/len(runs)}
            if traces[0]["feature"] is not None:
                delays = [e["delay_labels"] for e in traces if not e["missed"]]
                metrics.update(served_at_onset=sum(e["served_at_onset"] for e in traces),
                               never_served=sum(e["missed"] for e in traces),
                               median_delay_among_served=statistics.median(delays) if delays else None)
                if phase:
                    metrics["left_censored_spells"] = sum(e["left_censored"] for e in traces)
                    metrics["right_censored_spells"] = sum(e["right_censored"] for e in traces)
                if "true_feature_window_overlaps" in traces[0]:
                    metrics["spells_with_any_charged_probe"] = sum(
                        any(w["charged_probe_visits"] for w in e["true_feature_window_overlaps"]) for e in traces)
                    metrics["spells_with_any_calendar_overlap"] = sum(bool(e["true_feature_window_overlaps"]) for e in traces)
            if name == "A_return" and not phase:
                metrics["continuously_retained_from_end_of_first_A"] = sum(
                    e["continuous_from_first_A_last_forecast"] for e in traces)
            episodes[name] = metrics
        keys = [k for k,v in runs[0]["work"].items() if type(v) in (float,int)]
        arms[mode] = dict(mean_loss_nats=statistics.mean(r["loss_nats"] for r in runs),
                          mean_resident_features=statistics.mean(r["average_resident_features"] for r in runs),
                          mean_work={k:statistics.mean(r["work"][k] for r in runs) for k in keys},
                          average_admissions_by_signal={k:statistics.mean(r["admissions_by_signal"][k] for r in runs)
                                                        for k in runs[0]["admissions_by_signal"]},
                          episodes=episodes)
    return dict(policies=arms, contrasts={f"{a}_minus_{b}":paired(seed_rows,a,b) for a,b in PAIRS
                                        if a in policies and b in policies})


def lock_hash():
    file = HERE / "freeze.json"
    sources = json.loads(file.read_text())["sha256"]
    required = [HERE/k for k in ("study.py","batched.py","search_bank.py","API.md","PROTOCOL.md")]
    required += [R6/"prototype/cost_bank.py",R6/"checks/fixed_additive.py"]
    for f in required:
        assert f.relative_to(ROOT).as_posix() in sources, f
    for k, expected in sources.items():
        if sha(ROOT/k) != expected:
            raise RuntimeError(f"Source differs from registration: {k}")
    return sha(file)


def task(job):
    seed, condition = job
    row, arrays, elapsed = run(seed, condition)
    if seed == SEEDS[0]:
        repeat, copied, _ = run(seed, condition)
        assert row == repeat and all(np.array_equal(a,b) for a,b in zip(arrays,copied,strict=True))
    return row, arrays, elapsed


def write_deterministic(new, target):
    if target.exists():
        if sha(new) != sha(target):
            raise RuntimeError(f"Replayed output differs from preserved artifact: {target.name}")
    else:
        os.replace(new, target)


def main():
    from search_bank import ARMS
    frozen = lock_hash()
    workers = int(sys.argv[1]) if len(sys.argv)>1 else 4
    results = dict(freeze_sha256=frozen, python=platform.python_version(), numpy=np.__version__,
                   seeds=list(SEEDS), policies=list(policy_names("lasting", ARMS)),
                   phase_policies=list(policy_names("recurring_phase", ARMS)),features=J, warm_rows=WARM, scored_rows=T,
                   repeated_seed=SEEDS[0], ledgers={}, conditions={},
                   ledger_layout="seed_N_bases, seed_N_feature_masks, seed_N_labels cover warm then deployment; "
                                 "seed_N_probabilities[policy_index, deployed_visit_minus_one] is float64.")
    timing = {}
    with tempfile.TemporaryDirectory(dir=HERE) as temp, ProcessPoolExecutor(max_workers=workers) as pool:
        dest = Path(temp)
        for condition in CONDS:
            policies = policy_names(condition, ARMS)
            ledger = dest/f"{condition}_ledger.npz"
            rows, durations = [], []
            with zipfile.ZipFile(ledger,"w") as archive:
                for row, arrays, elapsed in pool.map(task, [(s, condition) for s in SEEDS]):
                    for name, data in zip(("bases","feature_masks","labels","probabilities"),arrays,strict=True):
                        store_member(archive,f"seed_{row['seed']}_{name}",data)
                    rows.append(row)
                    durations.append(elapsed)
            assert [r["seed"] for r in rows] == list(SEEDS)
            results["conditions"][condition] = dict(policies=list(policies),seeds=rows,
                                                     summary=summary(rows,policies,condition=="recurring_phase"))
            results["ledgers"][ledger.name] = sha(ledger)
            timing[condition] = {k:statistics.mean(t[k] for t in durations) for k in policies}
            print(f"{condition}: recorded {len(rows)} seeds and all issued probabilities",flush=True)
        assert frozen == lock_hash()
        (dest/"results.json").write_text(json.dumps(results,allow_nan=False,separators=(",",":"))+"\n")
        for name in (*results["ledgers"],"results.json"):
            write_deterministic(dest/name,HERE/name)
    (HERE/"timing.json").write_text(json.dumps(dict(
        freeze_sha256=frozen,platform=platform.platform(),workers=workers, unit="seconds per 16,384-visit arm",
        scope="Mean per-seed single-arm in-process wall time during concurrent batched simulation; includes "
              "arm construction and boundaries, excludes input generation, scoring ledger, separate parity runs, "
              "and result aggregation. Base is a no-training view. Additive uses the original sequential API "
              "including warm feature selection and training.", by_condition=timing),indent=2)+"\n")


if __name__ == "__main__":
    main()
