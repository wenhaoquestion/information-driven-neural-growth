"""Reconstruct sealed monthly forecasts independently from pre-issue observations."""
import argparse
from collections import Counter
import csv
from datetime import datetime, timedelta
import fcntl
import gzip
import hashlib
import importlib.util
import json
import math
from pathlib import Path
import sys
from tempfile import TemporaryDirectory
from zoneinfo import ZoneInfo

import numpy as np

HERE = Path(__file__).resolve().parent
COORD = HERE.parents[1]
ROOT = COORD.parents[1]
sys.dont_write_bytecode = True
spec = importlib.util.spec_from_file_location("continuation_audit", COORD/"round_04/evaluation/verify.py")
old = importlib.util.module_from_spec(spec)
sys.modules[spec.name] = old
spec.loader.exec_module(old)
jc, maths = old.jc, old.maths
NY, LA, UTC = jc.NY, ZoneInfo("America/Los_Angeles"), jc.UTC
TARGETS = ("202612", "202701", "202702")
ARMS = ("ftrl", "frozen", "fixed", "hard", "global", "local")


def month_start(name):
    return datetime.strptime(name, "%Y%m").replace(tzinfo=NY)


def month_shift(name, n):
    dt = month_start(name)
    year, m = divmod(dt.year*12 + dt.month-1 + n, 12)
    return f"{year:04d}{m+1:02d}"


def calendar(month):
    cur = month_start(month).astimezone(UTC)
    end = month_start(month_shift(month, 1)).astimezone(UTC)
    while cur < end:
        wall = cur.astimezone(NY)
        if wall.replace(fold=0).utcoffset() == wall.replace(fold=1).utcoffset():
            yield wall
        cur += timedelta(hours=1)


def inputs(stamp):
    hour, month, wd = stamp.hour, stamp.month, stamp.weekday()
    work = wd < 5
    kind = 0 if work else wd-4
    bits = [hour >= h for h in range(1,24)] + [month >= m for m in range(2,13)]
    bits += [work, wd == 5, wd == 6] + [False]*7 + [True]
    tags = list(enumerate([(), (hour,), (month,), (kind,), (8,), (hour, work), (hour, 8), (month, 8)]))
    return np.array(bits, dtype=bool), tags


def sigmoid(logit):
    small = math.exp(-abs(logit))
    return 1 / (1 + small) if logit >= 0 else small / (1 + small)


def fit_ftrl(rows):
    learned, logits, bits, labels = {}, [], [], []
    for stamp, count in rows:
        b, tags = inputs(stamp)
        bits.append(b)
        logit = sum(learned.get(k, (0., 0., 0.))[2] for k in tags)
        logits.append(logit)
        y = int(count >= 40)
        labels.append(y)
        gradient = sigmoid(logit) - y
        for k in tags:
            n, z, w = learned.get(k, (0., 0., 0.))
            now = n + gradient**2
            z += gradient - (math.sqrt(now)-math.sqrt(n))*w/.2
            learned[k] = (now, z, -z / (1+(1+math.sqrt(now))/.2))
    return learned, np.asarray(logits), np.asarray(bits), np.asarray(labels)


def weights(log_values, axis=-1):
    return np.exp(log_values-np.logaddexp.reduce(log_values, axis=axis, keepdims=True))


def fit_bank(bits, coarse, rows, incumbent_prior, candidate_history):
    """Recover every posterior from sums of full five-offset log likelihoods."""
    features = bits.shape[1]
    priors = np.empty((features, 2, 5))
    states = priors.copy()
    expert_weights = np.full(features+1, -math.log(2*features))
    incumbent = incumbent_prior + coarse[rows].sum(axis=0)
    expert_weights[0] = (-math.log(2) + np.logaddexp.reduce(incumbent)
                         - np.logaddexp.reduce(incumbent_prior))
    for j in range(features):
        for s in (0,1):
            prior_rows = candidate_history[bits[candidate_history, j] == s]
            sample = rows[bits[rows, j] == s]
            priors[j,s] = coarse[prior_rows].sum(axis=0)
            states[j,s] = priors[j,s] + coarse[sample].sum(axis=0)
        expert_weights[j+1] += np.sum(np.logaddexp.reduce(states[j],axis=1)
                                      -np.logaddexp.reduce(priors[j],axis=1))
    return weights(incumbent), weights(states), weights(expert_weights)


def build(rows):
    learned, logits, bits, labels = fit_ftrl(rows)
    cut = next((i for i, (d, _) in enumerate(rows) if d >= month_start("202511")),len(rows))
    coarse = maths.likelihoods(logits, labels, maths.OFFSETS)
    fine = maths.likelihoods(logits, labels, maths.FINE)
    decisions = jc.schedule("lifetime", cut, bits, coarse, fine)
    paths, gates = old.bank_paths(cut, bits, coarse, decisions)
    compact = {a:(p.stop,p.feature) for a,p in decisions.items()}
    warm = {a:p for a,p in compact.items() if p[0] < cut}
    ids = maths.tree_addresses(compact)
    active_warm = {a for a in maths.tree_addresses(warm) if a not in warm}
    warm_visit = np.array([maths.tree_path(b, warm, i)[0] for i,b in enumerate(bits)])
    ix = np.arange(len(bits))
    banks = {}
    for addr in sorted(set(ids) - set(warm)):
        incumbent = np.zeros(5)
        if addr:
            p = decisions[addr[:-1]]
            incumbent = coarse[p.search_rows[bits[p.search_rows,p.feature] == int(addr[-1])]].sum(axis=0)
        if addr in active_warm:
            prior_rows = ix[(warm_visit == addr) & (ix < cut)]
            incumbent += coarse[prior_rows].sum(axis=0)
            visited = ix[(warm_visit == addr) & (ix >= cut)]
        else:
            prior_rows = ix[:0]
            # All later visits passing through this post-cut child also update
            # its bank after any descendant has opened.
            p = decisions[addr[:-1]]
            visited = ix[ix > p.stop]
            for depth, side in enumerate(addr):
                visited = visited[bits[visited, decisions[addr[:depth]].feature] == int(side)]
        banks[addr] = fit_bank(bits, coarse, visited, incumbent, prior_rows)
    gate_weights = {a: sigmoid(math.fsum(p)-math.fsum(c)) for a,(_,p,c,_) in gates.items()}
    global_weight = sigmoid(math.fsum(paths["fixed"]) - math.fsum(paths["hard"]))
    return learned, compact, warm, banks, gate_weights, global_weight


def predict(state, stamp):
    learned, compact, warm, banks, gate_weights, hard_weight = state
    bits,tags = inputs(stamp)
    logit = sum(learned.get(k, (0.,0.,0.))[2] for k in tags)
    base = sigmoid(logit)
    shifted = np.array([sigmoid(logit+k) for k in (-2,-1,0,1,2)])
    leaf, path = maths.tree_path(bits, compact, math.inf)
    bank_path = [a for a in path if a not in warm] + [leaf]
    served = []
    prior_leaf = None
    for a in bank_path:
        incumbent, candidates, model_w = banks[a]
        inc = float(incumbent @ shifted)
        if prior_leaf is None:
            prior_leaf = inc
        candidate = candidates[np.arange(len(bits)),bits.astype(int)] @ shifted
        served.append(float(model_w @ np.r_[inc,candidate]))
    fixed, hard = served[0], served[-1]
    local = hard
    for a, parent in reversed(list(zip(bank_path[:-1],served[:-1]))):
        weight = gate_weights[a]
        local = weight*local + (1-weight)*parent
    return dict(zip(ARMS, (base, prior_leaf, fixed, hard, (1-hard_weight)*fixed+hard_weight*hard, local)))


def digest(path):
    with path.open("rb") as data:
        return hashlib.file_digest(data,"sha256").hexdigest()


def read_time(value):
    result = datetime.fromisoformat(value)
    if result.tzinfo is None:
        raise ValueError("Expected an offset-aware time")
    return result


def aggregate_rows(path, month, expected_digest):
    assert digest(path) == expected_digest
    rows = []
    with gzip.open(path, "rt", encoding="utf-8", newline="") as fp:
        for stamp, row in zip(calendar(month), csv.DictReader(fp), strict=True):
            assert row["timestamp"] == stamp.isoformat()
            count = int(row["count"])
            assert count >= 0
            rows.append((stamp,count))
    return rows


def read_only_predictions(rows, issue_stamps):
    with (COORD.parent/"pivot_20261024/TRAINING.lock").open("rb") as lock:
        fcntl.flock(lock, fcntl.LOCK_EX)
        state = build(rows)
    first = [predict(state, stamp) for stamp in issue_stamps]
    reverse = [predict(state, stamp) for stamp in reversed(issue_stamps)]
    assert first == reverse[::-1]
    return first


def check_issue_clock(month, issued):
    prev = month_start(month_shift(month,-1))
    early = datetime(prev.year,prev.month,20,tzinfo=LA)
    assert early <= issued < month_start(month)
    stamps = list(calendar(month))
    assert issued < min(stamps)
    return stamps


def validate_panel(month, history, rows):
    """Validate the in-memory panel before seal; needs only settled aggregates."""
    target = month.replace("-","")
    if target not in TARGETS:
        raise ValueError("month is outside the registered trial")
    clean = []
    for stamp,count in history:
        stamp = read_time(stamp) if isinstance(stamp,str) else stamp
        if stamp.utcoffset() is None or type(count) is not int or count < 0:
            raise ValueError("invalid settled hour or count")
        clean.append((stamp.astimezone(NY),count))
    if not clean:
        raise ValueError("empty training history")
    last_month = clean[-1][0].strftime("%Y%m")
    if not "202510" <= last_month <= month_shift(target,-2):
        raise ValueError("uncommissioned history or source month after the issue cutoff")
    cursor, expected = "202411", []
    while cursor <= last_month:
        expected.extend(calendar(cursor))
        cursor = month_shift(cursor,1)
    if [s.isoformat() for s,_ in clean] != [s.isoformat() for s in expected]:
        raise ValueError("training hours must span complete contiguous source months")
    issue_times = list(calendar(target))
    forecasts = read_only_predictions(clean,issue_times)
    maximum = 0.
    for stamp, actual, ref in zip(issue_times, rows, forecasts, strict=True):
        if actual["timestamp"] != stamp.isoformat():
            raise ValueError("incorrect issue calendar or timestamp offset")
        for arm in ARMS:
            probability = actual["p_"+arm] if "p_"+arm in actual else actual[arm]
            if not math.isfinite(probability) or not 0 < probability < 1:
                raise ValueError("non-interior issue probability")
            maximum = max(maximum, abs(probability-ref[arm]))
    if maximum > 1e-9:
        raise ValueError(f"independent forecast reconstruction differs by {maximum}")
    return {"checked_hours":len(issue_times), "checked_arms":len(ARMS), "training_hours":len(clean),
            "training_end":clean[-1][0].isoformat(), "maximum_probability_error":maximum,
            "reverse_query_order_identical":True}


validate_before_seal = validate_panel


def expect_rejection(fn):
    try:
        fn()
    except ValueError:
        return
    raise AssertionError("operation should have been rejected")


def store_fixtures():
    from store import TrialStore
    from scoring import settlement_result, combine
    with TemporaryDirectory(prefix="jc-store-verification-") as folder:
        clock = [datetime(2026,11,19,12,tzinfo=LA)]
        s = TrialStore.for_test(Path(folder)/"ledger", now=lambda: clock[0])
        month = "2026-12"
        def panel(m):
            return {"rows": [{"timestamp": t.isoformat(), **{"p_"+a:p for a,p in zip(ARMS,(.2,.3,.5,.1,.8,.7))}}
                             for t in calendar(m.replace("-",""))]}
        data = panel(month)
        expect_rejection(lambda: s.issue(month,data))  # one day too early
        clock[0] = datetime(2026,11,20,12,tzinfo=LA)
        malformed = panel(month)
        malformed["rows"][0]["timestamp"] = "2026-12-01T00:00:00"
        expect_rejection(lambda: s.issue(month,malformed))
        first = s.issue(month,data)
        first_sha = digest(s.issue_path(month))
        clock[0] += timedelta(days=5)
        assert s.issue(month,data) == first and digest(s.issue_path(month)) == first_sha
        replacement = panel(month)
        replacement["rows"][0]["p_ftrl"] = .9
        expect_rejection(lambda: s.issue(month,replacement))
        expect_rejection(lambda: s.miss(month,{}))
        expect_rejection(lambda: s.observe(month,"a"*64,{"synthetic":True}))
        assert digest(s.issue_path(month)) == first_sha
        # Independent clock crosses the publication deadline. The guard must
        # re-read the clock after preparing bytes and before exposing the file.
        edge = [datetime(2026,12,31,23,59,59,tzinfo=NY),datetime(2027,1,1,tzinfo=NY)]
        edge_store = TrialStore.for_test(Path(folder)/"edge", now=lambda:edge.pop(0))
        expect_rejection(lambda: edge_store.issue("2027-01", panel("2027-01")))
        assert edge_store.read_issue("2027-01") is None
        clock[0] = datetime(2027,1,1,tzinfo=NY)
        v1, v2 = "a"*64, "b"*64
        labels = [(t, 40 if i%3 == 0 else 39) for i,t in enumerate(calendar("202612"))]
        scored = settlement_result(month,first,labels)
        expect_rejection(lambda:settlement_result(month,first,labels[:-1]))
        expect_rejection(lambda:settlement_result(month,first,labels[::-1]))
        n = len(labels)
        positive = sum(v >= 40 for _,v in labels)
        for a,p in zip(ARMS,(.2,.3,.5,.1,.8,.7)):
            total = -positive*math.log(p) - (n-positive)*math.log(1-p)
            maths.close(scored["loss_nats"][a],total,1e-9)
            for t in (.2,.5,.8):
                c = scored["threshold_actions"][a][str(t)]
                fp,fn = (n-positive,0) if p >= t else (0,positive)
                assert c["alarms"] == n*(p >= t) and c["false_alarms"] == fp and c["misses"] == fn
                assert c["disagreements_with_fixed"] == n*((p >= t) != (.5 >= t))
                maths.close(c["weighted_cost_per_hour"],(fp*t+fn*(1-t))/n,1e-12)
        maths.close(scored["local_minus_fixed_nats"],scored["loss_nats"]["local"]-scored["loss_nats"]["fixed"])
        assert combine([scored])["loss_nats"] == scored["loss_nats"]
        item = s.observe(month,v1,{"synthetic":True})
        clock[0] += timedelta(days=3)
        assert s.observe(month,v1,{"synthetic":True}) == item
        newer = s.observe(month,v2,{"synthetic":True})
        assert s.read_first_observation(month) == item
        expect_rejection(lambda:s.settle(month,v2,{"n":744}))
        primary = s.settle(month,v1,scored)
        revised = s.settle(month,v2,settlement_result(month,first,[(t,100) for t,_ in labels]))
        assert primary["is_primary"] and not revised["is_primary"]
        assert primary["source_sha256"] == revised["primary_source_sha256"] == v1
        assert primary["first_seen_utc"] == item["first_seen_utc"]
        assert revised["first_seen_utc"] == newer["first_seen_utc"]
        assert primary["issue_sha256"] == revised["issue_sha256"] == first_sha
        assert s.read_primary(month) == primary == s.settle(month,v1,scored)
        expect_rejection(lambda:s.settle(month,v1,{"n":743}))
        # A closed target with no issue retains a permanent missed label.
        clock[0] = datetime(2027,2,1,tzinfo=NY)
        missed = s.miss("2027-01", {"synthetic":True})
        expect_rejection(lambda:s.issue("2027-01",panel("2027-01")))
        s.observe("2027-01",v1,{"synthetic":True})
        missed_score = s.settle("2027-01",v1,{"n":0})
        assert missed_score["issue_sha256"] is None
        assert missed_score["miss_content_sha256"] == missed["content_sha256"]
        assert s.read_issue("2027-01") is None
    return {"repeat_immutability_and_deadline":True, "first_valid_revision_and_missed_issue":True,
            "future_synthetic_month_scored_from_seal":True, "threshold_actions_and_paired_losses":True}


def canonical_sha(doc):
    data = json.dumps(doc,sort_keys=True,ensure_ascii=False,separators=(",",":"),allow_nan=False)
    return hashlib.sha256(data.encode("utf-8")).hexdigest()


def sealed_record(root, path):
    record = json.loads(path.read_text())
    detached = {k:v for k,v in record.items() if k != "content_sha256"}
    assert canonical_sha(detached) == record["content_sha256"]
    receipt = json.loads(path.with_name(path.name+".receipt.json").read_text())
    assert receipt == {"artifact":path.relative_to(root).as_posix(), "bytes":path.stat().st_size, "sha256":digest(path)}
    return record


def verify_raw(raw, month, rows, meta):
    if digest(raw) != raw.stem or raw.stat().st_size != meta["raw_bytes"]:
        raise ValueError("cached archive hash or byte count differs from source receipt")
    hours, seen = Counter(), {}
    dupes, outside = 0, 0
    for header,fields,time_text,rid in old.raw_rows(raw):
        dt = datetime.fromisoformat(time_text)
        assert dt.utcoffset() is None
        if (dt.year,dt.month) != (int(month[:4]),int(month[4:])):
            outside += 1
            continue
        assert rid
        key = tuple(sorted(zip(header,fields)))
        if rid in seen:
            assert seen[rid] == key
            dupes += 1
        else:
            seen[rid] = key
            hours[dt.replace(minute=0,second=0,microsecond=0)] += 1
    assert sum(meta["out_of_month_rows_by_event_month"].values()) == outside
    assert len(seen) == meta["unique_native_ids"] and dupes == meta["identical_native_id_copies"]
    assert all(hours[s.replace(tzinfo=None)] == n for s,n in rows)


def verify_seal(state, month, raw_cache):
    lock = json.loads((HERE/"protocol_lock.json").read_text())
    for name, expected in lock["sha256"].items():
        assert digest(COORD/name) == expected, name
    path = state/"issues"/(month+".json")
    issue = sealed_record(state,path)
    assert issue["kind"] == "issue" and issue["month"] == month
    issued = read_time(issue["issued_at_utc"])
    checked = check_issue_clock(month.replace("-",""),issued)
    assert read_time(lock["locked_at_utc"]) <= issued
    p = issue["panel"]
    assert p["forecast_rows_sha256"] == canonical_sha(p["rows"])
    rows = p["rows"]
    assert [r["timestamp"] for r in rows] == [s.isoformat() for s in checked]
    for code, fingerprint in p["code_sha256"].items():
        assert digest(ROOT/code) == fingerprint, code
    cursor = "202411"
    intended = month_shift(month.replace("-",""),-2)
    assert p["intended_cutoff"].replace("-","") == intended
    assert "202510" <= p["actual_cutoff"].replace("-","") <= intended
    historical = []
    for source in p["sources"]:
        ym = source["month"]
        assert ym.replace("-","") == cursor
        assert cursor <= p["actual_cutoff"].replace("-","")
        source_path = state/source["receipt_relative"]
        first = sealed_record(state,state/"observations"/ym/"first.json")
        valid = sealed_record(state,source_path)
        assert first == valid and first["source_sha256"] == source["raw_sha256"]
        assert first["month"] == ym and digest(source_path) == source["receipt_sha256"]
        meta = first["metadata"]
        observed = read_time(first["first_seen_utc"])
        assert observed == read_time(source["first_seen_utc"]) <= issued
        assert read_time(meta["publisher_modified_utc"]) <= read_time(meta["raw_received_utc"]) <= observed
        assert meta["aggregate_sha256"] == source["aggregate_sha256"]
        assert meta["aggregate_relative"] == source["aggregate_relative"]
        rows_here = aggregate_rows(state/source["aggregate_relative"],cursor,meta["aggregate_sha256"])
        assert len(rows_here) == meta["eligible_hours"]
        if raw_cache:
            verify_raw(raw_cache/"objects"/(first["source_sha256"]+".zip"),cursor,rows_here,meta)
        historical.extend(rows_here)
        cursor = month_shift(cursor,1)
    assert month_shift(cursor,-1) == p["actual_cutoff"].replace("-","")
    if cursor <= intended:
        # A later receipt can exist by audit time, but could not have extended
        # the original contiguous history if first validated after issuance.
        first = state/"observations"/(cursor[:4]+"-"+cursor[4:])/"first.json"
        if first.is_file():
            assert read_time(sealed_record(state,first)["first_seen_utc"]) > issued
    stream_hash = hashlib.sha256()
    for stamp,n in historical:
        stream_hash.update(f"{stamp.isoformat()},{n}\n".encode("ascii"))
    info = p["training"]
    assert stream_hash.hexdigest() == info["history_sha256"]
    assert len(historical) == info["n_hours"] and info["previous_count_always_missing"]
    assert historical[-1][0].isoformat() == info["last_timestamp"]
    verified = validate_panel(month,historical,rows)
    return {**verified, "month":month, "issued_at_utc":issue["issued_at_utc"], "issue_sha256":digest(path),
            "training_raw_archives_checked":len(p["sources"]) if raw_cache else 0}


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--month",choices=("2026-12","2027-01","2027-02"),default="2026-12")
    parser.add_argument("--state",type=Path,default=HERE/"state")
    parser.add_argument("--raw-cache",type=Path,help="verify and reaggregate already-cached historic training ZIPs")
    parser.add_argument("--fixtures-only",action="store_true",help="exercise synthetic temporary store without a live ledger")
    args = parser.parse_args()
    report = {"synthetic_checks":store_fixtures()}
    if not args.fixtures_only:
        report["verified_issue"] = verify_seal(args.state,args.month,args.raw_cache)
    print(json.dumps(report,indent=2,allow_nan=False))


if __name__ == "__main__":
    main()
