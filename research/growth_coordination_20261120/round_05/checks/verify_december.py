"""Reconstruct the sealed December 2026 forecasts from past hourly totals.

Rebuild FTRL and the tree schedule, integrate every expert's historical
likelihood to form its posterior, then evaluate at each issued hour. No forecast
or model-state file is used to fit these posteriors. No unsettled labels enter.
"""
import csv
from datetime import datetime, timedelta, timezone
import gzip
import hashlib
import json
import math
from pathlib import Path
import sys
from zoneinfo import ZoneInfo

import numpy as np

HERE = Path(__file__).resolve().parent
ROUND = HERE.parent
PROJECT = ROUND.parent
sys.path.insert(0,str(PROJECT / "round_04/checks"))
from continuation_marginals import (FINE, OFFSETS, integrate, likelihoods, replay_boundaries,
                                     schedule, side_sums)

NY = ZoneInfo("America/New_York")
UTC = timezone.utc
HOUR = timedelta(hours=1)
START = datetime(2024,11,1,tzinfo=NY)
CUT = datetime(2025,11,1,tzinfo=NY)
ISSUE_MONTH = datetime(2026,12,1,tzinfo=NY)
AFTER_ISSUE_MONTH = datetime(2027,1,1,tzinfo=NY)
MODES = ("ftrl", "frozen", "fixed", "hard", "global", "local")


def eligible(start, end):
    now = start.astimezone(UTC)
    while now < end.astimezone(UTC):
        stamp = now.astimezone(NY)
        if stamp.replace(fold=0).utcoffset() == stamp.replace(fold=1).utcoffset():
            yield stamp
        now += HOUR


def predictors(stamp):
    h, m, d = stamp.hour, stamp.month, stamp.weekday()
    weekday = d < 5
    dayclass = 0 if weekday else d - 4
    bits = np.array([h >= edge for edge in range(1, 24)] +
                    [m >= edge for edge in range(2, 13)] + [weekday, d == 5, d == 6] +
                    [False] * 7 + [True])
    # The missing-lag categorical tag has index eight after the seven thresholds.
    tags = ((0,), (1,h), (2,m), (3,dayclass), (4,8), (5,h,int(weekday)), (6,h,8), (7,m,8))
    return bits, tags


def fit_baseline(stamps, labels):
    weights = {}
    bits, logits = [], []
    for stamp, y in zip(stamps,labels):
        flag, keys = predictors(stamp)
        logit = sum(weights.get(k,(0.,0.,0.))[2] for k in keys)
        bits.append(flag)
        logits.append(logit)
        g = 1 / (1 + math.exp(-logit)) - y
        for k in keys:
            n,z,w = weights.get(k,(0.,0.,0.))
            next_n = n + g*g
            z += g - (math.sqrt(next_n) - math.sqrt(n))*w/.2
            weights[k] = (next_n,z,-z/(1+(1+math.sqrt(next_n))/.2))
    return weights,np.array(bits),np.array(logits)


def softmax(logs):
    shifted = logs - np.max(logs, axis=-1, keepdims=True)
    e = np.exp(shifted)
    return e / np.sum(e,axis=-1,keepdims=True)


def posterior_bank(coarse, bits, all_rows, inherited, cut):
    past = all_rows[all_rows < cut]
    later = all_rows[all_rows >= cut]
    prior = inherited + coarse[past].sum(axis=0)
    side_prior = side_sums(coarse,bits,past)
    inc = coarse[later].sum(axis=0)
    side_inc = side_sums(coarse,bits,later)
    shared = integrate(prior,inc)
    separate = integrate(side_prior,side_inc).sum(axis=1)
    choice = softmax(np.r_[shared,separate-math.log(bits.shape[1])])
    return softmax(prior+inc), softmax(side_prior+side_inc), choice


def bank_states(coarse,bits,splits,cut):
    banks = {}

    def walk(addr,rows,inherit):
        stop,j = splits.get(addr,(len(bits),None))
        if stop >= cut:
            banks[addr] = posterior_bank(coarse,bits,rows,inherit,cut)
        if j is None:
            return
        past, future = rows[rows<=stop], rows[rows>stop]
        for side in (0,1):
            seed = coarse[past[bits[past,j] == side]].sum(axis=0)
            walk(addr+str(side),future[bits[future,j] == side],seed)
    walk("",np.arange(len(bits)),np.zeros(len(OFFSETS)))
    return banks


def bank_forecast(bank,bits,expert_probs):
    common,sides,choice=bank
    p0 = common @ expert_probs
    pj = sides[np.arange(len(bits)),bits.astype(int)] @ expert_probs
    return float(choice @ np.r_[p0,pj]),float(p0)


def mix(parent, child, child_log_odds):
    weights = softmax(np.array([0.,child_log_odds]))
    return float(weights @ [parent,child])


def reconstruct(stamps, counts, issue_times):
    cut = next((i for i,stamp in enumerate(stamps) if stamp>=CUT), len(stamps))
    labels = np.array([v>=40 for v in counts],dtype=int)
    weights,bits,logits=fit_baseline(stamps,labels)
    coarse=likelihoods(logits,labels,OFFSETS)
    decisions=schedule(bits,coarse,likelihoods(logits,labels,FINE))
    totals,_,gates=replay_boundaries(coarse,bits,cut,decisions)
    banks=bank_states(coarse,bits,decisions,cut)
    forecasts=[]
    for stamp in issue_times:
        flag,tags=predictors(stamp)
        logit=sum(weights.get(k,(0.,0.,0.))[2] for k in tags)
        experts=1/(1+np.exp(-logit-OFFSETS))
        addr=""
        path=[]
        while addr in decisions:
            stop,j=decisions[addr]
            if stop>=cut:
                path.append(addr)
            addr+=str(int(flag[j]))
        hard,_=bank_forecast(banks[addr],flag,experts)
        local=hard
        fixed,single=bank_forecast(banks[path[0] if path else addr],flag,experts)
        for a in reversed(path):
            parent,_=bank_forecast(banks[a],flag,experts)
            local=mix(parent,local,gates[a]["parent"]-gates[a]["local_children"])
        global_p=mix(fixed,hard,totals["fixed"]-totals["hard"])
        forecasts.append(dict(zip(MODES,(float(experts[2]),single,fixed,hard,global_p,local))))
    structural=dict(warm_hours=cut, postcut_training_hours=len(labels)-cut,
                    warm_splits=sum(k<cut for k,j in decisions.values()), postcut_splits=len(gates),
                    final_banks=len(banks), missing_lag_all_rows=bool(np.all(bits[:,-1])))
    return forecasts,structural


def digest(path):
    with path.open("rb") as stream:
        return hashlib.file_digest(stream,"sha256").hexdigest()


def history_rows(path, expected_digest):
    if digest(path) != expected_digest:
        raise ValueError(f"Aggregate digest mismatch for {path}")
    with gzip.open(path, "rt", newline="") as stream:
        reader=csv.DictReader(stream)
        assert {"timestamp","count"} <= set(reader.fieldnames)
        for row in reader:
            stamp=datetime.fromisoformat(row["timestamp"])
            assert stamp.tzinfo is not None and stamp < ISSUE_MONTH
            count=int(row["count"])
            assert count >= 0
            yield stamp.astimezone(NY),count


def history_fingerprint(rows):
    h=hashlib.sha256()
    for stamp,count in rows:
        h.update(f"{stamp.isoformat()},{count}\n".encode("ascii"))
    return h.hexdigest()


def compare_panel(rows, expected_rows, times):
    assert len(times) == 744 and len(rows) == len(expected_rows) == len(times)
    errors = dict.fromkeys(MODES,0.)
    for row,ref,stamp in zip(rows,expected_rows,times):
        assert row["timestamp"] == stamp.isoformat()
        for arm in MODES:
            p=float(row["p_"+arm])
            assert 0<p<1 and math.isfinite(p)
            errors[arm]=max(errors[arm],abs(p-ref[arm]))
    assert max(errors.values()) < 1e-9, errors
    return errors


def canonical_digest(obj):
    data=json.dumps(obj, sort_keys=True, separators=(",",":"), ensure_ascii=False, allow_nan=False)
    return hashlib.sha256(data.encode("utf-8")).hexdigest()


def checked_record(path, store):
    data=path.read_bytes()
    hash_value=hashlib.sha256(data).hexdigest()
    receipt=json.loads(path.with_name(path.name+".receipt.json").read_text())
    assert receipt=={"artifact":path.relative_to(store).as_posix(), "bytes":len(data), "sha256":hash_value}
    record=json.loads(data)
    without_hash={k:v for k,v in record.items() if k!="content_sha256"}
    assert canonical_digest(without_hash)==record["content_sha256"]
    return record,hash_value


def pinned_history(store, cutoff, issued_at):
    start=START
    rows=[]
    sources=[]
    with (ROUND/"trial/training_inventory.csv").open(newline="") as file:
        inventory={r["month"]:r for r in csv.DictReader(file)}
    assert "2025-10" <= cutoff <= "2026-10"
    while start.strftime("%Y-%m") <= cutoff:
        month=start.strftime("%Y-%m")
        next_month=(start.replace(day=28)+timedelta(days=4)).replace(day=1)
        record,_=checked_record(store/"observations"/month/"first.json",store)
        raw=record["source_sha256"]
        pinned,observation_digest=checked_record(store/"observations"/month/(raw+".json"),store)
        assert record==pinned and record["kind"]=="observation" and record["month"]==month
        meta=record["metadata"]
        catalog=inventory[start.strftime("%Y%m")]
        assert (meta["filename"],meta["raw_bytes"],meta["etag"]) == (
            catalog["name"],int(catalog["bytes"]),catalog["etag"])
        assert meta["url"].endswith("/"+catalog["name"])
        assert datetime.fromisoformat(record["first_seen_utc"]) <= issued_at
        assert datetime.fromisoformat(meta["raw_received_utc"]) <= issued_at
        path=store/meta["aggregate_relative"]
        month_rows=list(history_rows(path, meta["aggregate_sha256"]))
        assert [t for t,_ in month_rows] == list(eligible(start,next_month))
        rows.extend(month_rows)
        sources.append(dict(month=month,raw_sha256=raw,aggregate_sha256=meta["aggregate_sha256"],
                            observed_utc=record["first_seen_utc"], receipt_sha256=observation_digest))
        start=next_month
    return rows,sources


def verify():
    store=ROUND/"trial/state"
    issue,issue_hash=checked_record(store/"issues/2026-12.json",store)
    assert issue["kind"]=="issue" and issue["month"]=="2026-12"
    issued=datetime.fromisoformat(issue["issued_at_utc"])
    earliest=datetime(2026,11,20,tzinfo=ZoneInfo("America/Los_Angeles"))
    assert earliest<=issued<ISSUE_MONTH
    lock=json.loads((ROUND/"trial/protocol_lock.json").read_text())
    assert datetime.fromisoformat(lock["locked_at_utc"]) <= issued
    for name,h in lock["sha256"].items():
        assert digest(PROJECT/name)==h
    panel=issue["panel"]
    assert canonical_digest(panel["rows"]) == panel["forecast_rows_sha256"]
    assert panel["intended_cutoff"]=="2026-10"
    cutoff=panel["actual_cutoff"]
    rows,sources=pinned_history(store,cutoff,issued)
    for pinned,declared in zip(sources,panel["sources"],strict=True):
        for field in ("month","raw_sha256","aggregate_sha256","receipt_sha256"):
            assert pinned[field]==declared[field]
        assert pinned["observed_utc"]==declared["first_seen_utc"]
    hist_hash=history_fingerprint(rows)
    training=panel["training"]
    assert hist_hash==training["history_sha256"]
    assert len(rows)==training["n_hours"] and training["previous_count_always_missing"]
    assert rows[-1][0].isoformat()==training["last_timestamp"]
    for name,expected in panel["code_sha256"].items():
        assert digest(PROJECT.parents[1]/name)==expected
    dates=list(eligible(ISSUE_MONTH,AFTER_ISSUE_MONTH))
    assert issued < min(dates)
    expected,stats=reconstruct(*zip(*rows), dates)
    errors=compare_panel(panel["rows"],expected,dates)
    for local_key,recorded_key in (("warm_hours","warm_hours"),("postcut_training_hours","deployed_hours")):
        assert stats[local_key] == training[recorded_key]
    assert training["warm_width"]==stats["warm_splits"]+1
    assert training["current_width"]==stats["warm_splits"]+1+stats["postcut_splits"]
    ps=panel["rows"]
    return dict(issued_at_utc=issued.isoformat(), target_month=issue["month"], actual_cutoff=cutoff,
                training_months=len(sources), first_history_hour=rows[0][0].isoformat(),
                last_history_hour=rows[-1][0].isoformat(), first_issued_hour=dates[0].isoformat(),
                last_issued_hour=dates[-1].isoformat(), eligible_hours=len(dates),
                checked_probabilities=len(MODES)*len(dates), arms=list(MODES), fit=stats,
                issue_file_sha256=issue_hash, panel_rows_sha256=panel["forecast_rows_sha256"],
                history_sha256=hist_hash, max_probability_errors=errors,
                local_fixed_forecasts_differing_above_1e_minus_12=sum(
                    abs(r["p_local"]-r["p_fixed"])>1e-12 for r in ps),
                recorded_clock_to_first_target_hours=(dates[0]-issued).total_seconds()/3600,
                scope="Rebuilt from first-version historical aggregate receipts; used no target outcomes or raw trips. Timestamps and hashes are local ledger evidence.")


if __name__=="__main__":
    record=verify()
    output=json.dumps(record,indent=2,allow_nan=False)+"\n"
    (HERE/"december_verification.json").write_text(output)
    print(output)
