"""Registered, clock-gated public trial. Run check from the existing lead follow-up."""
import argparse
from datetime import datetime
import fcntl
import hashlib
import importlib.util
import json
from pathlib import Path
import platform
import sys
from time import perf_counter

from source import available, eligible_hours, month_bounds, obtain_month
from scoring import combine, settlement_result
from store import ARMS, ConflictError, LA, NY, TARGETS, TrialStore, UTC, json_sha256

HERE = Path(__file__).resolve().parent
COORD = HERE.parents[1]
PROJECT = COORD.parents[1]
STATE = HERE / "state"
CACHE = Path("/tmp/growth-jc-shadow-source")
REGISTRATION = "eaf544e8ea78fed0f588205f65c7bf32bc919f32403da8f4c82e511aa36cea97"
START = "2024-11"
WARM_END = "2025-10"
sys.path.insert(0, str(HERE.parent / "model"))


def file_sha(path):
    with Path(path).open("rb") as f:
        return hashlib.file_digest(f, "sha256").hexdigest()


def check_registration():
    path = HERE / "protocol_lock.json"
    if file_sha(path) != REGISTRATION:
        raise ValueError("registration receipt checksum mismatch")
    lock = json.loads(path.read_bytes())
    for rel, digest in lock["sha256"].items():
        if file_sha(COORD / rel) != digest:
            raise ValueError(f"registered file checksum mismatch: {rel}")
    return datetime.fromisoformat(lock["locked_at_utc"])


def shift(month, steps):
    year, num = map(int, month.split("-"))
    y, m = divmod(year*12 + num-1 + steps, 12)
    return f"{y:04d}-{m+1:02d}"


def boundaries(month):
    if month not in TARGETS:
        raise ValueError("unregistered target")
    year, m = map(int, shift(month,-1).split("-"))
    begin, end = month_bounds(month)
    return datetime(year,m,20,tzinfo=LA), begin, end


def source_shortfall(item, db):
    path = item.get("receipt_path")
    return {"month": item["month"], "status": item["status"], "reason": item["reason"],
            "receipt_relative": str(Path(path).relative_to(db.root)) if path else None}


def training_history(month, db, cache, obtain):
    cutoff = shift(month, -2)
    sources, hours = [], []
    shortfall = None
    cursor = START
    while cursor <= cutoff:
        item = obtain(cursor, cache, db)
        if item["status"] != "available":
            shortfall = source_shortfall(item, db)
            break
        first = db.read_first_observation(cursor)
        if (first is None or first["source_sha256"] != item["raw_sha256"]
                or first["first_seen_utc"] != item["observed_utc"]):
            raise ValueError("unverified or unpinned source version")
        sources.append({"month": cursor, "raw_sha256": item["raw_sha256"],
                        "aggregate_sha256": item["aggregate_sha256"],
                        "aggregate_relative": str(Path(item["aggregate_path"]).relative_to(db.root)),
                        "receipt_relative": str(Path(item["receipt_path"]).relative_to(db.root)),
                        "receipt_sha256": file_sha(item["receipt_path"]),
                        "first_seen_utc": first["first_seen_utc"], "eligible_hours": len(item["rows"])})
        hours.extend(item["rows"])
        cursor = shift(cursor,1)
    return sources, hours, shortfall


def existing_issue(month, db):
    return {"month": month, "status": "issued", "sha256": db.issue_sha256(month)}


def issue_month(month, db, cache, now, obtain=obtain_month):
    earliest, deadline, _ = boundaries(month)
    if db.read_issue(month):
        return existing_issue(month, db)
    if now >= deadline:
        db.miss(month, {"reason": "hard deadline passed without an immutable panel"})
        return {"month": month, "status": "missed_issue"}
    if now < earliest:
        return {"month": month, "status": "before_window", "opens_utc": earliest.astimezone(UTC).isoformat()}
    locked = check_registration()
    started = perf_counter()
    sources, history, shortfall = training_history(month, db, cache, obtain)
    actual_cutoff = sources[-1]["month"] if sources else None
    if actual_cutoff is None or actual_cutoff < WARM_END:
        return {"month": month, "status": "incomplete_warmup", "last_valid_month": actual_cutoff,
                "shortfall": shortfall}
    import numpy
    import public_model
    # Legacy model modules prepend other directories that also contain verify.py.
    spec = importlib.util.spec_from_file_location("prospective_trial_verifier", HERE / "verify.py")
    verify = importlib.util.module_from_spec(spec)
    spec.loader.exec_module(verify)
    model_code = public_model.code_hashes()
    tested = json.loads((HERE.parent / "model/unit_checks.json").read_bytes())
    if tested["status"] != "PASS" or model_code != tested["code_sha256"]:
        raise ValueError("model files differ from their successful test receipt")
    fit_start = perf_counter()
    with (COORD.parent/"pivot_20261024/TRAINING.lock").open("rb") as lock:
        fcntl.flock(lock, fcntl.LOCK_EX)
        model = public_model.fit_history(history)
    trained = perf_counter()
    info = model.training_info()
    year, m = map(int, month.split("-"))
    raw_rows = model.forecast_month(year,m)
    predicted = perf_counter()
    if raw_rows != model.forecast_month(year,m) or model.training_info() != info:
        raise ValueError("issue-time predictions changed across identical requests")
    rows = [{"timestamp": r["timestamp"], **{"p_"+a: r[a] for a in ARMS}} for r in raw_rows]
    validation = verify.validate_before_seal(month, history, rows)
    publish_check = db.now_utc()
    seen = [datetime.fromisoformat(s["first_seen_utc"]) for s in sources]
    if not all(locked < t <= publish_check for t in seen):
        raise ValueError("source observed outside the registered trial clock")
    scripts = [HERE/name for name in ("run.py", "source.py", "store.py", "scoring.py", "verify.py")]
    scripts.append(HERE.parent / "model/unit_checks.json")
    code = {**model_code, **{str(p.relative_to(PROJECT)): file_sha(p) for p in scripts}}
    panel = {"target": "at least 40 qualifying published native-month starts",
             "intended_cutoff": shift(month,-2), "actual_cutoff": actual_cutoff, "shortfall": shortfall,
             "protocol_lock_sha256": REGISTRATION, "sources": sources, "source_manifest_sha256": json_sha256(sources),
             "training": info, "forecast_rows_sha256": json_sha256(rows), "rows": rows,
             "work": {"banks": len(model.growth.banks), "retained_parents": len(model.growth.gate_odds),
                      "candidate_side_updates": model.growth.candidate_side_updates},
             "validation": validation, "code_sha256": code,
             "runtime": {"python": platform.python_version(), "numpy": numpy.__version__},
             "timing_seconds": {"read_source_history": fit_start-started, "fit_including_lock_wait": trained-fit_start,
                                "predict_panel": predicted-trained,
                                "repeat_and_independent_validation": perf_counter()-predicted}}
    try:
        db.issue(month, panel)
    except ConflictError:
        if not db.read_issue(month):
            raise
    except ValueError:
        if db.now_utc() < deadline:
            raise
        db.miss(month, {"reason": "hard deadline passed during panel preparation"})
        return {"month": month, "status": "missed_issue"}
    return existing_issue(month, db)


def settle_month(month, db, cache, now, obtain=obtain_month):
    _, _, closed = boundaries(month)
    if now < closed:
        return {"month": month, "status": "awaiting_month_end", "closes_utc": closed.astimezone(UTC).isoformat()}
    issue = db.read_issue(month)
    if issue is None:
        db.miss(month, {"reason": "hard deadline passed without an immutable panel"})
    previously_seen = db.read_first_observation(month) is not None
    initial = obtain(month,cache,db)
    if initial["status"] != "available":
        return source_shortfall(initial, db)

    def score_version(item):
        digest = item["raw_sha256"]
        if not db.read_settlement(month, digest):
            result = settlement_result(month, issue, item["rows"])
            result["aggregate_sha256"] = item["aggregate_sha256"]
            db.settle(month, digest, result)

    score_version(initial)
    latest = obtain(month,cache,db,refresh=True) if previously_seen else initial
    if latest["status"] == "available":
        score_version(latest)
    # Recover any validated revision observed between a previous fetch and scoring.
    for p in sorted((db.root / "observations" / month).glob("*.json")):
        if len(p.stem) == 64 and not db.read_settlement(month,p.stem):
            score_version(available(db,db.read_observation(month,p.stem)))
    primary = db.read_primary(month)
    return {"month": month, "status": "settled", "primary_source_sha256": primary["source_sha256"],
            "latest_observed_sha256": latest["raw_sha256"], "latest_check": latest["status"],
            "source_shortfall": source_shortfall(latest,db) if latest["status"] != "available" else None}


def summary(db):
    months, scored = {}, []
    expected = issued = labelled = missed = 0
    for month in TARGETS:
        n = len(list(eligible_hours(month)))
        issue = db.read_issue(month)
        miss = db.read_miss(month)
        primary = db.read_primary(month)
        result = primary["result"] if primary else None
        if result and result["scored_hours"]:
            scored.append(result)
        expected += n
        issued += n if issue else 0
        missed += n if miss else 0
        labelled += result["labelled_hours"] if result else 0
        months[month] = {"expected_hours": n, "issued_hours": n if issue else 0,
                         "missed_hours": n if miss else 0, "issue_utc": issue["issued_at_utc"] if issue else None,
                         "issue_sha256": db.issue_sha256(month) if issue else None, "primary": result}
    observed = combine(scored)
    complete = observed["scored_hours"] == expected
    return {"months": months, "expected_hours": expected, "issued_hours": issued, "missed_issue_hours": missed,
            "labelled_hours": labelled, "unscored_hours": expected-observed["scored_hours"],
            "observed": observed, "complete": complete,
            "complete_window_local_minus_fixed_nats": observed["local_minus_fixed_nats"] if complete else None}


def check_all(db, cache, now, obtain=obtain_month):
    check_registration()
    actions = []
    for month in TARGETS:
        if now >= boundaries(month)[2]:
            actions.append(settle_month(month,db,cache,now,obtain))
    for month in TARGETS:
        actions.append(issue_month(month,db,cache,now,obtain))
    coverage = summary(db)
    details = {"actions": actions, "expected_hours": coverage["expected_hours"],
               "issued_hours": coverage["issued_hours"], "scored_hours": coverage["observed"]["scored_hours"],
               "missed_issue_hours": coverage["missed_issue_hours"]}
    db.check(details, "lead-check-"+json_sha256(details))
    return details


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    sub = parser.add_subparsers(dest="command", required=True)
    sub.add_parser("status", help="read verified local coverage and all available scores")
    sub.add_parser("check", help="execute all actions eligible on the real clock")
    for command in ("issue", "settle"):
        sub.add_parser(command).add_argument("--month", required=True, choices=TARGETS)
    args = parser.parse_args()
    db = TrialStore(STATE)
    # Serialize a full lead check, including preparation, across overlapping CLI invocations.
    with (db.root / ".driver.lock").open("a+b") as lock:
        fcntl.flock(lock, fcntl.LOCK_EX)
        now = datetime.now(UTC)
        if args.command == "status":
            result = summary(db)
        elif args.command == "check":
            result = check_all(db,CACHE,now)
        else:
            check_registration()
            run = issue_month if args.command == "issue" else settle_month
            result = run(args.month,db,CACHE,now)
            db.check(result, args.command+"-"+json_sha256(result))
        print(json.dumps(result, indent=2, allow_nan=False))


if __name__ == "__main__":
    main()
