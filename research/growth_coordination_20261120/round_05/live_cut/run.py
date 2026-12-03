"""Check companion issues/settlements after the existing primary lead check."""
import argparse
from datetime import datetime
import fcntl
import json
import math
from pathlib import Path
import sys

HERE = Path(__file__).resolve().parent
ROUND = HERE.parent
sys.path[:0] = [str(ROUND / "trial"), str(ROUND / "model")]
from public_model import code_hashes, fit_history
sys.path.insert(0, str(ROUND / "trial"))
from source import eligible_hours, month_bounds
from store import TARGETS, TrialStore, _record, json_sha256
from verify import aggregate_rows, digest, sealed_record

PRIMARY = ROUND / "trial/state"
CUT = TARGETS[0]


def checked(root, path):
    return sealed_record(root, path) if path.exists() else None


def cap_current_routing(bank_growth):
    bank_growth.tree.cap = len(bank_growth.tree.events) + 1


def load_hours(primary, sources, issued_at):
    hours = []
    for item in sources:
        path = primary / item["receipt_relative"]
        receipt = sealed_record(primary, path)
        if (datetime.fromisoformat(receipt["first_seen_utc"]) > issued_at
                or receipt["source_sha256"] != item["raw_sha256"]
                or digest(path) != item["receipt_sha256"]
                or receipt["metadata"]["aggregate_sha256"] != item["aggregate_sha256"]
                or receipt["metadata"]["aggregate_relative"] != item["aggregate_relative"]):
            raise ValueError("Primary input provenance mismatch")
        hours.extend(aggregate_rows(primary / item["aggregate_relative"],
                                    item["month"].replace("-", ""), item["aggregate_sha256"]))
    return hours


def companion_rows(primary, month, base_issue, current_issue):
    cut = base_issue["panel"]
    panel = current_issue["panel"]
    code = code_hashes()
    if any(p["code_sha256"].get(name) != sha for p in (cut, panel) for name, sha in code.items()):
        raise ValueError("The registered model implementation is required for reconstruction")
    count = len(cut["sources"])
    if panel["sources"][:count] != cut["sources"]:
        raise ValueError("Current primary sources do not extend the actual December cut")
    cut_hours = load_hours(primary, cut["sources"], datetime.fromisoformat(base_issue["issued_at_utc"]))
    later = load_hours(primary, panel["sources"][count:], datetime.fromisoformat(current_issue["issued_at_utc"]))
    # This reconstructed clone belongs only to the companion. Keep the entire
    # December model and prevent the shared detector from changing its routing.
    with (ROUND.parents[1] / "pivot_20261024/TRAINING.lock").open("rb") as lock:
        fcntl.flock(lock, fcntl.LOCK_EX)
        clone = fit_history(cut_hours)
        if clone.training_info() != cut["training"]:
            raise ValueError("December state fingerprint mismatch")
        cap_current_routing(clone.growth)
        clone.update_settled(later)
    info = clone.training_info()
    if (info["history_sha256"] != panel["training"]["history_sha256"]
            or info["current_width"] != cut["training"]["current_width"]):
        raise ValueError("Frozen clone differs in training history or routing width")
    year, m = map(int, month.split("-"))
    rows = []
    for r, g in zip(clone.forecast_month(year, m), panel["rows"], strict=True):
        if r["timestamp"] != g["timestamp"] or not 0 < r["local"] < 1:
            raise ValueError("Invalid companion calendar or probability")
        if month == CUT and r["local"] != g["p_local"]:
            raise ValueError("December's reconstructed forecasts must agree exactly")
        rows.append({"timestamp": r["timestamp"], "p_live_cut": r["local"]})
    return rows, info


def issue(db, primary, month):
    now = db.now_utc()
    target, _ = month_bounds(month)
    pp = primary / "issues" / (month + ".json")
    primary_issue = checked(primary, pp)
    existing = db.read_issue(month)
    if existing:
        if not primary_issue or digest(pp) != existing["primary_issue_sha256"]:
            raise ValueError("Companion's primary issue link failed")
        return "issued"
    if now >= target:
        db.miss(month, {"reason": "No timely companion panel"})
        return "missed"
    if not primary_issue:
        return "awaiting primary issue"
    # The store enforces the registered Pacific opening and the NY deadline.
    db._issue_clock(month)
    cut_path = primary / "issues" / (CUT + ".json")
    cut = sealed_record(primary, cut_path)
    rows, training = companion_rows(primary, month, cut, primary_issue)
    issued = db._issue_clock(month)
    if datetime.fromisoformat(primary_issue["issued_at_utc"]) > issued:
        raise ValueError("Primary issue is later than companion clock")
    record = _record("live_cut_issue", month=month, issued_at_utc=issued.isoformat(),
                     primary_issue_sha256=digest(pp), december_primary_issue_sha256=digest(cut_path),
                     protocol_sha256=digest(HERE / "PROTOCOL.md"), registration_sha256=digest(HERE / "registration.json"),
                     code_sha256=digest(Path(__file__)), model_code_sha256=code_hashes(), training=training,
                     actual_cutoff=primary_issue["panel"]["actual_cutoff"], rows=rows, rows_sha256=json_sha256(rows))
    db._write(db.issue_path(month), record, guard=lambda: db._issue_clock(month))
    return "issued"


def settle(db, primary, month):
    parent_path = primary / "settlements" / month / "primary.json"
    primary_result = checked(primary, parent_path)
    if not primary_result:
        return None
    path = db.root / "settlements" / month / "primary.json"
    existing = db._read(path)
    if existing:
        if existing["primary_settlement_sha256"] != digest(parent_path):
            raise ValueError("First primary settlement checksum changed")
        return existing
    _, end = month_bounds(month)
    if db.now_utc() < end or not primary_result["is_primary"]:
        raise ValueError("Expected a first primary settlement after month end")
    p = primary / "issues" / (month + ".json")
    companion = db.read_issue(month)
    scores = []
    issued_sha = None
    if companion and primary_result["result"]["scored_hours"]:
        issued_sha = db.issue_sha256(month)
        if companion["primary_issue_sha256"] != digest(p) or primary_result["issue_sha256"] != digest(p):
            raise ValueError("Primary settlement linked to wrong panel")
        parent_rows = sealed_record(primary, p)["panel"]["rows"]
        obs = sealed_record(primary, primary / "observations" / month / "first.json")
        if obs["source_sha256"] != primary_result["source_sha256"]:
            raise ValueError("Expected the first validated target source")
        meta = obs["metadata"]
        labels = aggregate_rows(primary / meta["aggregate_relative"], month.replace("-", ""), meta["aggregate_sha256"])
        for (stamp, count), parent, frozen in zip(labels, parent_rows, companion["rows"], strict=True):
            if parent["timestamp"] != stamp.isoformat() or parent["timestamp"] != frozen["timestamp"]:
                raise ValueError("Paired issue and target clocks do not agree")
            g, f = parent["p_local"], frozen["p_live_cut"]
            scores.append(math.log(f)-math.log(g) if count >= 40 else math.log1p(-f)-math.log1p(-g))
    elif companion or not db.read_miss(month):
        raise ValueError("Expected matching primary and companion issue or a recorded companion miss")
    record = _record("live_cut_settlement", month=month, first_target_sha256=primary_result["source_sha256"],
                     primary_settlement_sha256=digest(parent_path), companion_issue_sha256=issued_sha,
                     expected_hours=len(list(eligible_hours(month))), scored_hours=len(scores),
                     local_minus_live_cut_nats=math.fsum(scores) if scores else None)
    return db._write(path, record)


def check(db, primary, do_check):
    lock = json.loads((HERE / "registration.json").read_text())
    if (lock["protocol_sha256"] != digest(HERE / "PROTOCOL.md")
            or lock["primary_protocol_lock_sha256"] != digest(ROUND / "trial/protocol_lock.json")):
        raise ValueError("Registration mismatch")
    months = {}
    differences = []
    for month in TARGETS:
        if do_check:
            issue(db, primary, month)
            settle(db, primary, month)
        seal = db.read_issue(month)
        score = db._read(db.root / "settlements" / month / "primary.json")
        n = len(list(eligible_hours(month)))
        m = {"expected": n, "issued": len(seal["rows"]) if seal else 0,
             "scored": score["scored_hours"] if score else 0,
             "missed": n if db.read_miss(month) else 0, "issue_sha256": db.issue_sha256(month)}
        if score and score["scored_hours"]:
            m["local_minus_live_cut_nats"] = score["local_minus_live_cut_nats"]
            differences.append(m["local_minus_live_cut_nats"])
        months[month] = m
    totals = {k: sum(m[k] for m in months.values()) for k in ("expected", "issued", "scored", "missed")}
    return {"months": months, **totals,
            "observed_local_minus_live_cut_nats": math.fsum(differences) if differences else None,
            "complete_window_local_minus_live_cut_nats": math.fsum(differences) if totals["scored"] == totals["expected"] else None}


if __name__ == "__main__":
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("command", choices=["check", "status"])
    command = parser.parse_args().command
    db = TrialStore(HERE / "state")
    with (db.root / ".lead.lock").open("a+b") as lock:
        fcntl.flock(lock, fcntl.LOCK_EX)
        print(json.dumps(check(db, PRIMARY, command == "check"), indent=2))
