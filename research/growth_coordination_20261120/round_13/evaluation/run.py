"""Replay Spokane month-start panels with the sealed warm-anchor growth model."""
import argparse
from collections import Counter
from contextlib import ExitStack, contextmanager
import csv
from datetime import datetime, timezone
import fcntl
import gzip
import hashlib
import io
import json
from pathlib import Path
import platform
from statistics import median
import sys
from time import perf_counter_ns

import numpy as np

HERE = Path(__file__).resolve().parent
ROOT = HERE.parents[3]
sys.path.insert(0, str(HERE.parent / "prototype"))
from anchor_head import AnchorHead
from calendar_base import CalendarBase, PREDICATES, calendar_panel, month_index
from source.issue_grid import iter_stream

WARM = 72
BLOCKS = 96
FIRST = month_index(2017, 1)
CLOCKS = {"delayed": 2, "prompt": 1}
NATIVE = {"base":"base", "anchor":"warm_anchor", "fixed":"warm_two", "immediate":"immediate",
          "bank":"bank", "repair":"single", "protected":"protected"}
MODES = tuple(NATIVE)
ARMS = ("base", "quarter", "cell72", "anchor", "fixed", "immediate", "bank", "repair", "protected")
GATED = ("protected", "repair")
FIELDS = ("anchor_id", "incumbent_id", "nominee_id", "pending_review_block", "incumbent_score", "nominee_score")
PAIRS = tuple((i, j) for i in range(37) for j in range(i+1, 37)
              if (i < 23 <= j) or (23 <= i < 34 <= j))
ENTRIES = [None, *[(i, j, d) for i, j in PAIRS for d in (-1., -.5, .5, 1.)]]
assert len(PAIRS) == 355 and len(ENTRIES) == 1421


def sha(path):
    with path.open("rb") as f:
        return hashlib.file_digest(f, "sha256").hexdigest()


def write_json(path, data):
    path.write_text(json.dumps(data, indent=2, allow_nan=False)+"\n")


def compact(data):
    return json.dumps(data, separators=(",", ":"), sort_keys=True, allow_nan=False)


@contextmanager
def compressed(path):
    with path.open("wb") as binary:
        with gzip.GzipFile(fileobj=binary, filename="", mode="wb", compresslevel=6, mtime=0) as stream:
            with io.TextIOWrapper(stream, encoding="utf-8", newline="") as text:
                yield text


class Ledgers:
    def __init__(self, stack, out):
        self.panels = csv.writer(stack.enter_context(compressed(out/"panels.csv.gz")), lineterminator="\n")
        self.issues = stack.enter_context(compressed(out/"issues.jsonl.gz"))
        self.bank = csv.writer(stack.enter_context(compressed(out/"bank_weights.csv.gz")), lineterminator="\n")
        self.panels.writerow(("clock","phase","block","month","issue_time","timestamp","cell","y",
                              *("p_"+a for a in ARMS), *("shadow_"+a for a in GATED)))
        self.bank.writerow(("clock", "block", "month", *map(str, range(len(ENTRIES)))))


def data():
    panels = [calendar_panel(FIRST+t) for t in range(BLOCKS)]
    source = iter(iter_stream())
    ys = []
    for panel in panels:
        labels = []
        for stamp, bits in zip(panel.stamps, panel.bits, strict=True):
            source_stamp, source_bits, y = next(source)
            assert stamp.isoformat() == source_stamp.isoformat() and np.array_equal(bits, source_bits)
            labels.append(-1 if y is None else y)
        ys.append(np.asarray(labels, dtype=np.int8))
    assert next(source, None) is None
    return panels, ys


def probabilities_hash(h, values):
    h.update(np.asarray(values, dtype=">f8").tobytes())


def full_bank(head,t):
    weights = head.weights
    if t<WARM:
        assert weights is None
        return None
    weights = np.asarray(weights,dtype=np.float64)
    if weights.shape!=(len(ENTRIES),) or not np.isclose(weights.sum(),1.0,atol=1e-13,rtol=0):
        raise ValueError("invalid full-ID bank mixture")
    return weights


def issue_fields(issued,head):
    info={k:getattr(issued,k) for k in FIELDS}
    info["served_ids"]=issued.served_ids
    info["residual_id"]=issued.residual_id
    return info


def cut_receipts(heads):
    cuts={a:heads[a].commission_receipt for a in MODES}
    assert cuts["base"] is None
    anchor=cuts["protected"]["anchor_id"]
    allowed=[k for k,e in enumerate(ENTRIES)
             if k==0 or anchor==0 or e[:2]!=ENTRIES[anchor][:2]]
    for mode,cut in cuts.items():
        if mode!="base":
            assert cut["anchor_id"]==anchor and list(cut["eligible_residual_ids"])==allowed
    return cuts


def month(t):
    year, m = divmod(FIRST+t, 12)
    return f"{year:04d}-{m+1:02d}"


def replay(clock, panels, ys, signs, order, ledgers=None):
    delay = CLOCKS[clock]
    timers = {a: Counter() for a in (*MODES, "calendar_joint")}
    calls = {a: Counter() for a in timers}
    cases = {a: Counter() for a in timers}

    def call(owner, name, n, fn, *args, **kwargs):
        tic = perf_counter_ns()
        result = fn(*args, **kwargs)
        elapsed = perf_counter_ns()-tic
        timers[owner][name] += elapsed
        calls[owner][name] += 1
        cases[owner][name] += n
        return result

    heads = {a: call(a, "commission", 0, AnchorHead, 37, NATIVE[a], delay, WARM, allowed_pairs=PAIRS) for a in order}
    base = call("calendar_joint", "commission", 0, CalendarBase)
    fingerprint = hashlib.sha256()
    checkpoints = {}
    commissioning = {}
    commission_ns = {}
    def snapshot():
        return {"arms": {a: heads[a].accounting() for a in MODES}, "calendar":base.accounting()}
    def settle(origin, terminal):
        phase = "terminal" if terminal else ("warm" if origin < WARM else "scored")
        y = ys[origin]
        release = {a: call(a, phase+"_release", len(y), heads[a].release, origin, y, terminal=terminal) for a in order}
        call("calendar_joint", phase+"_release", len(y), base.release, panels[origin], y)
        return release

    for t, panel in enumerate(panels):
        phase = "warm" if t < WARM else "scored"
        due = t-delay
        release = settle(due, False) if due >= 0 else dict.fromkeys(MODES)
        n = len(panel.stamps)
        anchors = call("calendar_joint", phase+"_issue", n, base.issue, panel)
        if t == WARM:
            checkpoints["cut_after_due_release_before_first_scored_head_issue"] = snapshot()
        # The cut issue includes the shared native selection and residual replay.
        # Bank weights after issue equal those used for that complete panel.
        opname = "cut_issue" if t == WARM else phase+"_issue"
        issued = {a: call(a, opname, n, heads[a].issue, t, anchors.seasonal, signs[t]) for a in order}
        if t == WARM:
            checkpoints["first_scored_issue_after_commission"] = snapshot()
            commissioning = cut_receipts(heads)
            fingerprint.update(compact(commissioning).encode())
            commission_ns = {a:int(heads[a].commission_elapsed_ns) for a in MODES}
        bank_weights = full_bank(heads["bank"], t)
        if bank_weights is not None:
            probabilities_hash(fingerprint, bank_weights)
            if ledgers:
                ledgers.bank.writerow((clock,t,month(t),*bank_weights.tolist()))
        p = {a: v.probabilities for a,v in issued.items()}
        assert np.array_equal(p["base"],anchors.seasonal)
        p.update(quarter=anchors.quarter, cell72=anchors.cell72)
        metadata = {a:issue_fields(issued[a], heads[a]) for a in MODES}
        panel_hash = hashlib.sha256()
        shadow = {}
        for a in ARMS:
            probabilities_hash(panel_hash, p[a])
        for a in GATED:
            shadow[a] = issued[a].shadow_probabilities
            if shadow[a] is not None:
                probabilities_hash(panel_hash, shadow[a])
        rec = dict(kind="issue",clock=clock,phase=phase,block=t,month=month(t),issue_time=panel.stamps[0].isoformat(),
                   due=due if due>=0 else None,history=base.history(),release=release,arms=metadata,
                   pending_origins=list(range(max(0,due+1),t+1)),panel_sha256=panel_hash.hexdigest())
        fingerprint.update(compact(rec).encode())
        if ledgers:
            ledgers.issues.write(compact(rec)+"\n")
            columns = [p[a].tolist() for a in ARMS]
            columns.extend([None]*n if shadow[a] is None else shadow[a].tolist() for a in GATED)
            for stamp,cell,y,*values in zip(panel.stamps,panel.cells,ys[t],*columns,strict=True):
                ledgers.panels.writerow((clock,phase,t,month(t),rec["issue_time"],stamp.isoformat(),int(cell),
                                         None if y<0 else int(y),*values))
        if t == WARM-1:
            checkpoints["last_warm_issue"] = snapshot()
    checkpoints["last_scored_issue"] = snapshot()
    for origin in range(len(panels)-delay, len(panels)):
        release = settle(origin, True)
        rec = dict(kind="terminal",clock=clock,phase="terminal",block=origin,month=month(origin),release=release,
                   due=origin,arms={},history=base.history())
        fingerprint.update(compact(rec).encode())
        if ledgers:
            ledgers.issues.write(compact(rec)+"\n")
    checkpoints["after_terminal"] = snapshot()
    return fingerprint.hexdigest(), checkpoints, commissioning, dict(elapsed_ns=timers,calls=calls,cases=cases,cut_commission_subset_ns=commission_ns)


def main(out):
    out.mkdir(parents=True, exist_ok=True)
    seal = HERE/"implementation_lock.json"
    locked = json.loads(seal.read_bytes())["sha256"]
    def verify_inputs():
        for name, expected in locked.items():
            if sha(ROOT/name) != expected:
                raise ValueError("changed registered input: "+name)
    verify_inputs()
    started = datetime.now(timezone.utc).isoformat()
    with (ROOT/"research/pivot_20261024/TRAINING.lock").open("rb") as mutex:
        fcntl.flock(mutex, fcntl.LOCK_EX)
        tic = perf_counter_ns()
        panels, ys = data()
        prep = perf_counter_ns()-tic
        tic = perf_counter_ns()
        signs = [2*panel.bits-1 for panel in panels]
        sign_time = perf_counter_ns()-tic
        work = {"clocks":{}, "calendar_grids":[dict(month=month(i),**p.accounting()) for i,p in enumerate(panels)]}
        timing = dict(python=platform.python_version(),numpy=np.__version__,platform=platform.platform(),
                      preparation_ns=prep,calendar_sign_conversion_ns=sign_time,passes=[],medians={})
        write_json(out/"domain.json",dict(predicates=PREDICATES,axes=[23,11,3],entries=ENTRIES,policies=ARMS,native_modes=NATIVE))
        digests = {}
        cuts = {}
        for i in range(3):
            order = MODES[2*i:]+MODES[:2*i]
            clock_order = tuple(CLOCKS) if i!=1 else tuple(reversed(CLOCKS))
            measured = dict(order=order,clock_order=clock_order,clocks={})
            with ExitStack() as stack:
                ledgers = Ledgers(stack,out) if i==0 else None
                for clock in clock_order:
                    digest, checkpoints, cut, native = replay(clock,panels,ys,signs,order,ledgers)
                    if i==0:
                        digests[clock]=digest
                        cuts[clock]=cut
                        work["clocks"][clock]=checkpoints
                    else:
                        assert digest==digests[clock] and checkpoints==work["clocks"][clock] and cut==cuts[clock]
                    measured["clocks"][clock]=native
            timing["passes"].append(measured)
            print("Verified chronological pass",i+1,flush=True)
        for clock in CLOCKS:
            passes=[v["clocks"][clock] for v in timing["passes"]]
            timing["medians"][clock]={}
            for a in passes[0]["elapsed_ns"]:
                values=passes[0]["elapsed_ns"][a]
                timing["medians"][clock][a]={op:median(v["elapsed_ns"][a][op] for v in passes) for op in values}
        verify_inputs()
    write_json(out/"commission.json",cuts)
    write_json(out/"work.json",work)
    write_json(out/"timing.json",timing)
    deterministic=("panels.csv.gz","issues.jsonl.gz","bank_weights.csv.gz","domain.json","work.json","commission.json")
    archive_sizes={}
    for name in (*deterministic,"timing.json"):
        path=out/name
        if name.endswith(".gz"):
            with gzip.open(path,"rb") as src:
                decoded=sum(len(chunk) for chunk in iter(lambda:src.read(1024*1024),b""))
            archive_sizes[name]=dict(gzip_bytes=path.stat().st_size,uncompressed_bytes=decoded)
        else:
            archive_sizes[name]=dict(plain_bytes=path.stat().st_size)
    write_json(out/"audit_storage.json",dict(scope="Observed archive bytes of the original numerical ledgers and work artifacts. These audit files are separate from model state and pending live inputs.",files=archive_sizes))
    write_json(out/"execution_receipt.json",dict(analysis_status="supplemental_after_source_resolution_amendment",
        original_status="unavailable_under_original_source_registration",
        supplemental_lock_sha256=sha(HERE/"supplemental_lock.json"),started_utc=started,finished_utc=datetime.now(timezone.utc).isoformat(),
        implementation_lock_sha256=sha(seal),identical_passes=3,forecast_fingerprints=digests,
        sha256={name:sha(out/name) for name in (*deterministic,"timing.json","audit_storage.json")},deterministic=list(deterministic)))


if __name__ == "__main__":
    p=argparse.ArgumentParser(description=__doc__)
    p.add_argument("--output-dir",required=True,type=Path)
    main(p.parse_args().output_dir)
