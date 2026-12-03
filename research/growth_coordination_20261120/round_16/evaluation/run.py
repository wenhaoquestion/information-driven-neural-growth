"""Replay the registered 2025 Burke-Gilman parent-extension experiment."""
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
import os
from pathlib import Path
import platform
from statistics import median
import sys
from time import perf_counter_ns

import numpy as np

HERE = Path(__file__).resolve().parent
ROOT = HERE.parents[3]
sys.path.insert(0, str(HERE.parent / "prototype"))
from generator_head import GeneratorHead
sys.path.append(str(HERE.parents[1] / "round_15/evaluation"))
from calendar_base import CalendarBase, PREDICATES, calendar_panel, month_index
import importlib.util
_spec = importlib.util.spec_from_file_location("burke_2025_source", HERE / "source/issue_grid.py")
directional_source = importlib.util.module_from_spec(_spec)
_spec.loader.exec_module(directional_source)
iter_stream = directional_source.iter_stream
iter_missingness = directional_source.iter_missingness

WARM = 96
BLOCKS = 108
FIRST = month_index(2017, 1)
CLOCKS = {"delayed": 2, "prompt": 1}
NATIVE = {"parent":"served_parent", "flat":"flat", "shifted":"shifted_parent", "ranked":"ranked_generator",
          "pair":"pair_residual", "base":"base", "anchor":"warm_anchor", "fixed_pair":"warm_two",
          "fixed_child":"warm_child", "fixed_flat":"warm_flat", "immediate":"immediate"}
MODES = tuple(NATIVE)
ARMS = (*MODES, "quarter", "cell144")
GATED = ("parent","flat","shifted","ranked","pair")
AXES = (tuple(range(23)), (23,24,25), (26,))
PAIRS = tuple((i,j) for i in range(27) for j in range(i+1,27) if (i<23<=j) or (23<=i<26<=j))
TRIPLES = tuple((i,j,26) for i in range(23) for j in range(23,26))
ENTRIES = [None,*[(*key,step) for key in (*PAIRS,*TRIPLES) for step in (-1.,-.5,.5,1.)]]
assert (len(PAIRS),len(TRIPLES),len(ENTRIES))==(95,69,657)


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
        self.neighbors=csv.writer(stack.enter_context(compressed(out/"neighbor_losses.csv.gz")),lineterminator="\n")
        self.neighbors.writerow(("clock","block","month","policy","residual_id","loss_nats"))
        self.panels.writerow(("clock","phase","block","month","issue_time","timestamp","direction","cell","y",
                              *("p_"+a for a in ARMS), *("shadow_"+a for a in GATED)))



def data():
    panels = [calendar_panel(FIRST+t) for t in range(BLOCKS)]
    source = iter(iter_stream())
    ys = []
    for panel in panels:
        labels = []
        for stamp,direction,bits in zip(panel.stamps,panel.directions,panel.bits,strict=True):
            source_stamp,source_direction,source_bits,y=next(source)
            assert stamp.isoformat()==source_stamp.isoformat() and direction==source_direction and np.array_equal(bits,source_bits)
            labels.append(-1 if y is None else y)
        ys.append(np.asarray(labels, dtype=np.int8))
    assert next(source, None) is None
    return panels, ys


def probabilities_hash(h, values):
    h.update(np.asarray(values, dtype=">f8").tobytes())


def issue_fields(panel):
    return dict(anchor_id=panel.anchor_id,ranked_parent_id=panel.ranked_parent_id,
                incumbent_id=panel.incumbent_id,nominee_id=panel.nominee_id,
                served_state=panel.served_state,nominee_state=panel.challenger_state,
                pending_review_block=panel.pending_review_block,ranking=panel.ranking,
                immediate_edit=panel.immediate_edit)


def archive_neighbors(writer,clock,t,issued,heads):
    for mode in (*GATED,"immediate"):
        rank=issued[mode].ranking
        if rank is None:
            continue
        losses=heads[mode].neighborhood_losses()
        assert len(losses)==rank["neighborhood_size"]
        assert np.isclose(losses[rank["winner_id"]],rank["winner_loss"],atol=1.e-10,rtol=0)
        for identifier,loss in sorted(losses.items()):
            writer.writerow((clock,t,month(t),mode,int(identifier),float(loss)))


def missingness_ledger(out,panels,ys):
    rows=iter(iter_missingness())
    with compressed(out/"bounds_inputs.csv.gz") as f:
        w=csv.writer(f,lineterminator="\n")
        w.writerow(("timestamp","direction","y","reason"))
        for t,panel in enumerate(panels):
            for stamp,dr,known in zip(panel.stamps,panel.directions,ys[t],strict=True):
                source_stamp,source_direction,y,reason=next(rows)
                assert source_stamp.isoformat()==stamp.isoformat() and dr==source_direction and (y if y is not None else -1)==known
                if t>=WARM:
                    w.writerow((stamp.isoformat(),dr,y,reason))
    assert next(rows,None) is None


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

    heads = {a: call(a, "commission", 0, GeneratorHead, 27, NATIVE[a], delay, WARM, allowed_pairs=PAIRS, allowed_triples=TRIPLES, axes=AXES) for a in order}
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
        opname = "cut_issue" if t == WARM else phase+"_issue"
        issued = {a: call(a, opname, n, heads[a].issue, t, anchors.seasonal, signs[t]) for a in order}
        if t == WARM:
            checkpoints["first_scored_issue_after_commission"] = snapshot()
            commissioning = {a:heads[a].commission_receipt for a in MODES}
            fingerprint.update(compact(commissioning).encode())
            commission_ns = {a:int(heads[a].commission_elapsed_ns) for a in MODES}
        p = {a: v.probabilities for a,v in issued.items()}
        assert np.array_equal(p["base"],anchors.seasonal)
        if t>=WARM:
            if issued["parent"].anchor_id:
                assert np.array_equal(p["parent"],p["ranked"])
            else:
                assert np.array_equal(p["parent"],anchors.seasonal)
                assert np.array_equal(p["shifted"],anchors.seasonal)
                assert np.array_equal(p["fixed_child"],anchors.seasonal)
        p.update(quarter=anchors.quarter, cell144=anchors.cell144)
        metadata = {a:issue_fields(issued[a]) for a in MODES}
        if ledgers and t>=WARM:
            archive_neighbors(ledgers.neighbors,clock,t,issued,heads)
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
            for stamp,dr,cell,y,*values in zip(panel.stamps,panel.directions,panel.cells,ys[t],*columns,strict=True):
                ledgers.panels.writerow((clock,phase,t,month(t),rec["issue_time"],stamp.isoformat(),dr,int(cell),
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
        missingness_ledger(out,panels,ys)
        tic = perf_counter_ns()
        signs = [2*panel.bits-1 for panel in panels]
        sign_time = perf_counter_ns()-tic
        work = {"clocks":{}, "calendar_grids":[dict(month=month(i),**p.accounting()) for i,p in enumerate(panels)]}
        timing = dict(python=platform.python_version(),numpy=np.__version__,platform=platform.platform(),
                      machine=platform.machine(),processor=platform.processor(),logical_cpus=os.cpu_count(),
                      thread_settings={k:os.environ[k] for k in ("OPENBLAS_NUM_THREADS","OMP_NUM_THREADS","VECLIB_MAXIMUM_THREADS","MKL_NUM_THREADS") if k in os.environ},
                      preparation_ns=prep,calendar_sign_conversion_ns=sign_time,passes=[],medians={})
        write_json(out/"domain.json",dict(predicates=PREDICATES,axes=[23,3,1],entries=ENTRIES,pairs=PAIRS,triples=TRIPLES,policies=ARMS,native_modes=NATIVE))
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
    from aliases import export_aliases
    export_aliases(out)
    deterministic=("alias_counts.csv","alias_groups.json.gz","panels.csv.gz","issues.jsonl.gz","neighbor_losses.csv.gz","bounds_inputs.csv.gz","domain.json","work.json","commission.json")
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
    write_json(out/"execution_receipt.json",dict(analysis_status="registered_2025_burke_gilman_parent_extension",
        protocol_lock_sha256=sha(HERE/"protocol_lock.json"),started_utc=started,finished_utc=datetime.now(timezone.utc).isoformat(),
        implementation_lock_sha256=sha(seal),identical_passes=3,forecast_fingerprints=digests,
        sha256={name:sha(out/name) for name in (*deterministic,"timing.json","audit_storage.json")},deterministic=list(deterministic)))


if __name__ == "__main__":
    p=argparse.ArgumentParser(description=__doc__)
    p.add_argument("--output-dir",required=True,type=Path)
    main(p.parse_args().output_dir)
