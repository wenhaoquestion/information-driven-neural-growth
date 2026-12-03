"""Attribute the issued Spokane growth/repair contrast using the registered one-slot shadow."""

import argparse
from collections import defaultdict
import csv
from datetime import datetime
import gzip
import hashlib
import io
import json
from math import exp, fsum, log, log1p
from pathlib import Path
from zoneinfo import ZoneInfo


HERE = Path(__file__).resolve().parent
EVALUATION = HERE.parent / "evaluation"
PREDICATES = ([f"hour>={i}" for i in range(1,24)] + [f"month>={i}" for i in range(2,13)]
              + ["working_day","saturday","sunday"])
OCCUPANCIES = ("empty", "anchor_only", "residual_only", "both")
METRICS = ("protected_minus_shadow", "shadow_minus_repair", "protected_minus_repair")


def sha(path):
    return hashlib.sha256(path.read_bytes()).hexdigest()


def nll(h, y):
    s = h if y == 0 else -h
    return max(s, 0.) + log1p(exp(-abs(s)))


def from_probability(p, y):
    return -log(p) if y else -log1p(-p)


def logits_to_p(h):
    return 1/(1+exp(-h)) if h >= 0 else exp(h)/(1+exp(h))


def term(entry, timestamp):
    if entry is None:
        return 0.
    i,j,d = entry
    dow = timestamp.weekday()
    bits = ([timestamp.hour >= k for k in range(1,24)] +
            [timestamp.month >= k for k in range(2,13)] + [dow < 5,dow == 5,dow == 6])
    return d if bits[i] == bits[j] else -d


def project(row, a, b, r, entries):
    ts = datetime.fromisoformat(row["timestamp"])
    q = float(row["p_base"])
    if not 0 < q < 1 or ts.utcoffset() is None or row["month"] != ts.strftime("%Y-%m"):
        raise ValueError("Invalid issue timestamp or seasonal base")
    h = log(q)-log1p(-q)
    za, zb, zr = [term(entries[i],ts) for i in (a,b,r)]
    c = b if b != 0 else a
    zc = zb if b != 0 else za
    protected, shadow, repair = h+za+zb, h+zc, h+zr
    occupancy = OCCUPANCIES[int(bool(a)) + 2*int(bool(b))]
    checked = [(logits_to_p(protected),float(row["p_protected"])),
               (logits_to_p(repair),float(row["p_repair"])),
               (logits_to_p(h+za),float(row["p_anchor"]))]
    probability_error = max(abs(x-y) for x,y in checked)
    if probability_error > 2e-12:
        raise ValueError(f"Issued predictions disagree at {ts}: {checked}")
    label = None if row["y"] == "" else int(row["y"])
    result = dict(clock=row["clock"], month=row["month"], timestamp=row["timestamp"],
                  occupancy=occupancy, anchor_id=a, residual_id=b, repair_id=r, shadow_id=c,
                  y=label, p_shadow=logits_to_p(shadow), probability_error=probability_error)
    if label is None:
        return {**result, "shadow_loss":None, **dict.fromkeys(METRICS), "identity_error":None}
    if label not in (0,1):
        raise ValueError("Invalid settlement")
    lp, lc, lr = [nll(k,label) for k in (protected, shadow, repair)]
    primary = from_probability(checked[0][1],label)-from_probability(checked[1][1],label)
    identity_error = abs((lp-lc)+(lc-lr)-primary)
    if identity_error > 2e-12 or (occupancy != "both" and lp != lc):
        raise ValueError(f"Attribution mismatch at {ts}, error {identity_error}")
    return {**result, "shadow_loss":lc, "protected_minus_shadow":lp-lc, "shadow_minus_repair":lc-lr,
            "protected_minus_repair":primary, "identity_error":identity_error}


def summarize(rows):
    observed = [r for r in rows if r["y"] is not None]
    totals = {k:fsum(r[k] for r in observed) for k in METRICS}
    gap = abs(totals[METRICS[0]] + totals[METRICS[1]] - totals[METRICS[2]])
    if gap > 1e-8:
        raise ValueError(f"Period attribution gap {gap}")
    signs = {}
    for k in METRICS:
        signs[k] = {s:sum((r[k] < 0 if s=="negative" else r[k] > 0 if s=="positive" else r[k]==0)
                          for r in observed) for s in ("negative","zero","positive")}
    return dict(issued=len(rows), settled=len(observed), missing=len(rows)-len(observed),
                events=sum(r["y"] for r in observed), shadow_loss=fsum(r["shadow_loss"] for r in observed),
                **totals, hour_sign_counts=signs,
                max_probability_error=max((r["probability_error"] for r in rows),default=0.),
                max_row_identity_error=max((r["identity_error"] for r in observed),default=0.),
                aggregate_identity_error=gap)


def aggregate(rows):
    months, occupancy, paths = defaultdict(list), defaultdict(list), defaultdict(list)
    for r in rows:
        months[r["month"]].append(r)
        occupancy[r["occupancy"]].append(r)
        paths[tuple(r[k] for k in ("anchor_id","residual_id","repair_id"))].append(r)
    return dict(all=summarize(rows),
                occupancy={k:summarize(occupancy[k]) for k in OCCUPANCIES},
                by_month={k:{"occupancy":rs[0]["occupancy"],"anchor_id":rs[0]["anchor_id"],
                             "residual_id":rs[0]["residual_id"],"repair_id":rs[0]["repair_id"],
                             **summarize(rs)} for k,rs in months.items()},
                by_served_id_path=[dict(anchor_id=k[0],residual_id=k[1],repair_id=k[2],
                                        months=sorted({r["month"] for r in rs}),**summarize(rs))
                                   for k,rs in paths.items()])


def fixture():
    # A and R depend on hour/day type, B on month/day type. Includes deletion,
    # empty anchor, a repair equal to the projected shadow, and missing exposure.
    entries = [None, [0,34,.5], [23,35,-1.], [3,36,1.]]
    cases = [(1,0,1,0,.2), (1,2,2,1,.7), (1,2,3,0,.4), (1,0,3,1,.3),
             (0,2,3,0,.8), (0,0,0,None,.5)]
    rows = []
    for m,(a,b,r,y,q) in enumerate(cases,1):
        stamp = datetime(2024,m,1,tzinfo=ZoneInfo("America/Los_Angeles"))
        # Calendar bits on these fixture rows are deliberately explicit and independent.
        working, saturday, sunday = int(stamp.weekday()<5),int(stamp.weekday()==5),int(stamp.weekday()==6)
        offset = [0.,.5*(-1)*(2*working-1), -1.*(2*int(m>=2)-1)*(2*saturday-1), float(-1*(2*sunday-1))]
        def shift(z):
            odds = q/(1-q)*exp(z)
            return odds/(1+odds)
        data = dict(clock="fixture",month=stamp.strftime("%Y-%m"),timestamp=stamp.isoformat(),
                    y="" if y is None else str(y),p_base=q,p_protected=shift(offset[a]+offset[b]),
                    p_repair=shift(offset[r]),p_anchor=shift(offset[a]))
        rows.append(project(data,a,b,r,entries))
    assert rows[0][METRICS[0]]==0. and rows[1][METRICS[1]]==0. and rows[4][METRICS[0]]==0.
    result = aggregate(rows)
    assert result["all"]["issued"] == 6 and result["all"]["settled"] == 5
    assert all(result["occupancy"][k]["issued"] > 0 for k in OCCUPANCIES)
    return result


def execute():
    receipt_path = EVALUATION / "execution_receipt.json"
    receipt = json.loads(receipt_path.read_text())
    if (receipt["analysis_status"] != "supplemental_after_source_resolution_amendment"
            or receipt["supplemental_lock_sha256"] != sha(EVALUATION/"supplemental_lock.json")):
        raise ValueError("Execution is not pinned to the supplemental source protocol")
    original = EVALUATION / "source/original_availability.json"
    availability = json.loads(original.read_text())
    if availability["status"] != "unavailable" or availability["outcome"] is not None:
        raise ValueError("Original source-resolution result changed")
    names = ("panels.csv.gz","issues.jsonl.gz","domain.json")
    pins = {n:receipt["sha256"][n] for n in names}
    if any(sha(EVALUATION/name) != pin for name,pin in pins.items()):
        raise ValueError("Input does not match the completed execution receipt")
    domain = json.loads((EVALUATION/"domain.json").read_text())
    entries = domain["entries"]
    if list(PREDICATES) != domain["predicates"] or len(entries)!=1421 or entries[0] is not None:
        raise ValueError("Unexpected dictionary")
    issues = {}
    with gzip.open(EVALUATION/"issues.jsonl.gz","rt") as fp:
        for line in fp:
            record = json.loads(line)
            if record["kind"] != "issue" or record["phase"] != "scored":
                continue
            key = record["clock"],record["block"]
            if key in issues:
                raise ValueError("Duplicate issue")
            g,s = (record["arms"][a] for a in ("protected","repair"))
            a,b,r = g["anchor_id"],g["residual_id"],s["incumbent_id"]
            if (b != g["incumbent_id"] or g["served_ids"] != [i for i in (a,b) if i]
                    or s["served_ids"] != ([r] if r else []) or a != s["anchor_id"]):
                raise ValueError(f"Inconsistent incumbent and served term IDs on {key}")
            issues[key] = (record["month"],a,b,r)
    if len(issues)!=48:
        raise ValueError("Expected both clocks and all 24 scored issues")
    seen = defaultdict(set)
    rows = defaultdict(list)
    with gzip.open(EVALUATION/"panels.csv.gz","rt",newline="") as fp:
        for row in csv.DictReader(fp):
            if row["phase"] != "scored":
                continue
            clock = row["clock"]
            month,a,b,r = issues[clock,int(row["block"])]
            if row["month"]!=month or row["timestamp"] in seen[clock]:
                raise ValueError("Invalid target or duplicate issue")
            seen[clock].add(row["timestamp"])
            rows[clock].append(project(row,a,b,r,entries))
    if set(rows)!={"delayed","prompt"} or seen["delayed"]!=seen["prompt"] or len(seen["prompt"])!=17540:
        raise ValueError("Mismatched common target coverage")
    if [(r["timestamp"],r["y"]) for r in rows["delayed"]]!=[(r["timestamp"],r["y"]) for r in rows["prompt"]]:
        raise ValueError("Mismatched outcome or target order")
    groups = {clock:aggregate(rs) for clock,rs in rows.items()}
    for c in groups:
        if len(groups[c]["by_month"])!=24 or len({r["anchor_id"] for r in rows[c]})!=1:
            raise ValueError("Incomplete panel or drifting fixed anchor")
    hourly = HERE/"coexistence_public_hours.csv.gz"
    with hourly.open("wb") as raw:
        with gzip.GzipFile(filename="",mode="wb",fileobj=raw,mtime=0) as z:
            with io.TextIOWrapper(z,encoding="utf-8",newline="") as fp:
                fields = ("clock","month","timestamp","occupancy","anchor_id","residual_id","repair_id",
                          "shadow_id","y","p_shadow","shadow_loss",*METRICS)
                writer = csv.DictWriter(fp,fieldnames=fields,extrasaction="ignore",lineterminator="\n")
                writer.writeheader()
                for rs in rows.values():
                    writer.writerows(rs)
    return {"analysis":"Spokane 2017–2024, mixed-resolution hours withheld (amended retrospective sensitivity)",
            "original_registered_outcome":None,"original_availability_sha256":sha(original),
            "supplemental_lock_sha256":sha(EVALUATION/"supplemental_lock.json"),
            "protocol_sha256":sha(HERE/"coexistence.md"),"code_sha256":sha(Path(__file__)),
            "execution_receipt_sha256":sha(receipt_path),"pinned_inputs":pins,
            "hourly_audit_sha256":sha(hourly),"clocks":groups}


if __name__ == "__main__":
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--fixture",action="store_true")
    args = parser.parse_args()
    if args.fixture:
        result = {"purpose":"deterministic fixture only","code_sha256":sha(Path(__file__)),**fixture()}
        path = HERE/"coexistence_public_fixture.json"
    else:
        result = execute()
        path = HERE/"coexistence_public_results.json"
    path.write_text(json.dumps(result,indent=2,allow_nan=False)+"\n")
    print("PASS",path.name)
