"""One exploratory issuance on pinned R21 inputs. Run once, then run predecessor_score.py."""
import csv
import gzip
import hashlib
import json
from collections import Counter, defaultdict
from datetime import datetime, timezone
from pathlib import Path
import sys
from time import perf_counter_ns

import numpy as np


HERE = Path(__file__).resolve().parent
R = HERE.parents[1]
PROTO = HERE.parent / "prototype"
E = R / "round_21/evaluation"
ARMS = ("guarded", "unguarded", "guarded_no_fallback", "unguarded_no_fallback", "original")
CLOCKS = {"delayed": 2, "prompt": 1}


def digest(path):
    with path.open("rb") as f:
        return hashlib.file_digest(f, "sha256").hexdigest()


def adigest(x, dtype):
    return hashlib.sha256(np.asarray(x, dtype=dtype).tobytes()).hexdigest()


def stamp():
    return datetime.now(timezone.utc).isoformat()


def numeric(value):
    if isinstance(value, np.generic):
        return value.item()
    raise TypeError(type(value).__name__)


def write_json(path, data):
    path.write_text(json.dumps(data, allow_nan=False, default=numeric, indent=2) + "\n")


def features(t):
    d = datetime.fromisoformat(t)
    return [d.hour >= k for k in range(1, 24)] + [d.weekday() < 5, d.weekday() == 5, d.weekday() == 6]


def original_inputs():
    commits = {}
    with gzip.open(E / "commitments.jsonl.gz", "rt") as f:
        for line in f:
            v = json.loads(line)
            if v["scenario"] == "permanent":
                commits[v["clock"], v["kind"], v["origin"]] = v
    groups = defaultdict(list)
    with gzip.open(E / "bases.csv.gz", "rt", newline="") as f:
        for row in csv.DictReader(f):
            if row["scenario"] == "permanent":
                nums = tuple(float(row[k]) for k in ("q00", "q10", "q01", "q11", "m"))
                groups[row["clock"], int(row["block"])].append((row["timestamp"], nums))
    blocks = {}
    for (clock, t), rows in groups.items():
        times, values = zip(*rows)
        v = np.array(values)
        q, m = np.ascontiguousarray(v[:, :4]), np.ascontiguousarray(v[:, 4])
        x = np.array([features(ts) for ts in times], dtype=bool)
        c = commits[clock, "issue", t]
        assert c["rows"] == len(rows) and adigest(q, ">f8") == c["original_q_sha256"]
        assert adigest(m, ">f8") == c["original_m_sha256"] and adigest(x, "i1") == c["features_sha256"]
        blocks[clock,t] = times, q, m, x
    assert len(blocks) == 192
    return commits, blocks


def settle(clock, t, terminal, heads, rows, timestamps, commits, timers):
    values = np.empty((len(timestamps), 2), dtype=np.int8)
    for i, ts in enumerate(timestamps):
        r = next(rows)
        assert r["timestamp"] == ts
        values[i] = tuple({"":-1,"0":0,"1":1}[r[k]] for k in ("west", "east"))
    d = adigest(values, "i1")
    c = commits[clock,"release",t]
    assert d == c["feedback_sha256"] and c["terminal"] == terminal and c["rows"] == len(values)
    events = {}
    for name, h in heads.items():
        start = perf_counter_ns()
        event = h.release(t, values, terminal=terminal)
        phase = "terminal" if terminal else "scored" if t >= 48 else "warm"
        timers[name][phase+"_release_ns"] += perf_counter_ns()-start
        assert event["feedback_sha256"] == d
        events[name] = event
    return events


def run():
    # Import only after checking frozen model pins and all original inputs.
    if any((HERE / ("predecessor_"+name)).exists() for name in ("forecasts.npz","actions.jsonl.gz","issuance.json")):
        raise FileExistsError("This issuance already has an artifact; use predecessor_score.py for offline scoring.")
    lock = json.loads((PROTO / "model_lock.json").read_text())
    verify = json.loads((PROTO / "native_verification.json").read_text())
    files = [PROTO / "gate_head.py", R / "round_21/prototype/a_head.py", R / "round_19/prototype/tree_head.py"]
    for f in files:
        assert digest(f) == lock["sha256"][f.relative_to(R.parents[1]).as_posix()]
    assert digest(files[0]) == verify["engine_sha256"]
    ex = json.loads((E / "execution_receipt.json").read_text())
    feed = E / "source/feedback_permanent.csv.gz"
    for name in ["bases.csv.gz", "commitments.jsonl.gz"]:
        assert digest(E/name) == ex["sha256"][name]
    assert digest(feed) == ex["scenario_receipts"]["permanent"]["feedback_sha256"]
    input_pins = {str(p.relative_to(R)):digest(p) for p in [*files, PROTO/"model_lock.json",
        E/"execution_receipt.json", E/"commitments.jsonl.gz", E/"bases.csv.gz", feed, HERE/"predecessor_protocol.md", Path(__file__)]}
    sys.path.insert(0,str(PROTO))
    from gate_head import GateHead
    commits, blocks = original_inputs()
    archive, costs, totals = {}, {}, {}
    begin = stamp()
    with gzip.open(HERE/"predecessor_actions.jsonl.gz","xt") as events_file:
        def record(data):
            events_file.write(json.dumps(data, separators=(",",":"), allow_nan=False, default=numeric) + "\n")
        for clock, delay in CLOCKS.items():
            heads = {k:GateHead(26,k,delay,48) for k in ARMS}
            timers = {a: Counter() for a in ARMS}
            values = {a:[] for a in ARMS}
            spans = [0]
            rows_in = rows_out = terminal_rows = 0
            with gzip.open(feed, "rt", newline="") as fb:
                tape = csv.DictReader(fb)
                assert tape.fieldnames == ["timestamp","west","east"]
                for t in range(96):
                    times, q, m, x = blocks[clock,t]
                    due = t-delay
                    release = None
                    if due >= 0:
                        stamps = blocks[clock,due][0]
                        release = settle(clock,due,False,heads,tape,stamps,commits,timers)
                        rows_in += len(stamps)
                    issued = {}
                    for a,h in heads.items():
                        start = perf_counter_ns()
                        v = h.issue(t,q,x,m=m)
                        elapsed = perf_counter_ns()-start
                        timers[a]["cut_issue_ns" if t==48 else "warm_issue_ns" if t<48 else "scored_issue_ns"] += elapsed
                        values[a].append(np.column_stack((v.a_probabilities,v.probabilities)))
                        if a == "original":
                            c = commits[clock,"issue",t]
                            assert adigest(v.a_probabilities,">f8") == c["arm_m_sha256"]["a_support"]
                            assert adigest(v.probabilities,">f8") == c["arm_sha256"]["a_support"]
                        issued[a] = dict(tree=v.tree, ranking=v.ranking, review_origin=v.review_origin,
                                         parent=v.parent_tree, nominee=v.shadow_tree, shadow_index=v.shadow_index)
                        if t==48:
                            issued[a]["commission"] = h.commission_receipt
                    record(dict(clock=clock,issue=t,month=times[0][:7],due=due if due>=0 else None,
                                terminal=False,issued=issued,release=release))
                    spans.append(spans[-1]+len(times))
                    rows_out += len(times)
                for due in range(96-delay,96):
                    stamps = blocks[clock,due][0]
                    release = settle(clock,due,True,heads,tape,stamps,commits,timers)
                    rows_in += len(stamps)
                    terminal_rows += len(stamps)
                    record(dict(clock=clock,issue=None,due=due,terminal=True,release=release))
                assert next(tape,None) is None
            archive[clock+"_spans"] = np.array(spans)
            for a in ARMS:
                archive[clock+"_"+a] = np.concatenate(values[a])
            costs[clock] = {a:dict(native=heads[a].accounting(),elapsed_ns=dict(timers[a]),
                                    commission_ns=heads[a].commission_elapsed_ns) for a in ARMS}
            assert rows_in == rows_out == 70112 and spans[48] == 35056
            totals[clock] = dict(issued_blocks=96,base_rows=rows_out,feedback_blocks=96,feedback_rows=rows_in,
                                terminal_feedback_rows=terminal_rows,warm_issued_rows=spans[48],scored_issued_rows=rows_out-spans[48],
                                original_control_west_and_joint_commits_verified=96,head_issue_calls=96*len(ARMS))
    np.savez_compressed(HERE/"predecessor_forecasts.npz", **archive)
    write_json(HERE/"predecessor_costs.json", costs)
    artifacts = {n:digest(HERE/n) for n in ["predecessor_forecasts.npz","predecessor_actions.jsonl.gz","predecessor_costs.json"]}
    write_json(HERE/"predecessor_issuance.json",dict(started_utc=begin,sealed_utc=stamp(),
        purpose="One retrospective permanently suppressed east replay on the R21 development site",
        clocks=CLOCKS,arms=ARMS,passes=1,forecasts_columns=["m","q00","q10","q01","q11"],
        input_sha256=input_pins,output_sha256=artifacts,rows=totals,assessment_opened=False,
        python=sys.version,numpy=np.__version__))


if __name__ == "__main__":
    run()
