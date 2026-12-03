"""Enumerate the R24 calendar topologies from feature bytes and first-due feedback masks."""
import csv
import gzip
import hashlib
import itertools
import json
from collections import Counter, deque
from datetime import datetime
from pathlib import Path

import numpy as np


HERE = Path(__file__).resolve().parent
SOURCE = HERE.parent / "evaluation/source"
NAMES = [f"hour>={j}" for j in range(1,24)] + ["weekday","Saturday","Sunday"]
PAIRS = list(itertools.combinations(range(len(NAMES)),2))
CELL_ORDER = ["00","01","10","11"]
MIN_SUPPORT = 8
START, STOP = 24,48


def sha(path):
    with path.open("rb") as f:
        return hashlib.file_digest(f,"sha256").hexdigest()


def date_features(hour, day):
    return [hour >= j for j in range(1,24)] + [day<5, day==5, day==6]


def counts(x):
    """Return counts on all 325 binary tables, in lexicographic pair and cell order."""
    features = x.astype(np.int64)
    ones = features.sum(axis=0)
    both = features.T @ features
    i,j = np.array(PAIRS).T
    shared = both[i,j]
    return np.column_stack((len(x)-ones[i]-ones[j]+shared, ones[j]-shared, ones[i]-shared, shared))


def compute_clock(site,clock,delay,structural,archive,issue_receipts):
    src=SOURCE/site;feedback=src/"feedback.csv.gz";archive_file=src/(clock+".npz")
    with np.load(archive_file,allow_pickle=False) as inp:
        starts,x,stamps = inp["start"],inp["x"],inp["timestamp"]
    assert starts.shape==(49,) and x.shape==(starts[-1],26) and starts[24]==17516
    assert np.all((x==0)|(x==1))
    meta=archive["clocks"][clock][:48]
    assert len(meta)==STOP and archive["predicate_ids"]==NAMES
    parsed=[datetime.fromisoformat(stamp.decode("ascii")) for stamp in stamps]
    assert np.array_equal(x,[date_features(d.hour,d.weekday()) for d in parsed])
    windows=set(range(START,STOP,3+delay))
    history=deque(maxlen=4)
    output=[]
    with gzip.open(feedback,"rt",newline="") as f:
        tape=csv.DictReader(f)
        assert tape.fieldnames==["timestamp",*archive["fields"]]
        for t in range(STOP):
            lo,hi=map(int,starts[t:t+2])
            issue=meta[t]
            assert issue["block"]==t and issue["rows"]==hi-lo
            assert hashlib.sha256(x[lo:hi].tobytes()).hexdigest()==issue["input_sha256"]["features_sha256"]
            due=t-delay
            if due>=0:
                start,end=map(int,starts[due:due+2]); y=np.empty((end-start,2),dtype=np.int8)
                for k in range(start,end):
                    row=next(tape)
                    assert row["timestamp"]==stamps[k].decode("ascii")
                    y[k-start]=tuple({"":-1,"0":0,"1":1}[row[field]] for field in archive["fields"])
                assert hashlib.sha256(y.tobytes()).hexdigest()==meta[due]["feedback_sha256"]
                # Only A availability is retained. Both possible A outcomes have identical support weight.
                history.append((due,x[start:end][y[:,0]>=0]))
            if t not in windows:
                continue
            origins=[r[0] for r in history]
            assert origins==list(range(t-delay-3,t-delay+1))
            observed=np.concatenate([r[1] for r in history])
            cells=counts(observed)
            # Literal direct binning independently checks every fast contingency table on this opening.
            for k,(i,j) in enumerate(PAIRS):
                direct=np.bincount(2*observed[:,i]+observed[:,j],minlength=4)
                assert np.array_equal(direct,cells[k]) and np.all(cells[k,structural[k]==0]==0)
            eligible=(cells.min(axis=1)>=MIN_SUPPORT)
            possible=(structural.min(axis=1)>0)
            shortages=np.flatnonzero(possible&~eligible)
            ones=observed.sum(axis=0)
            stump=np.column_stack((len(observed)-ones,ones))
            neighbours=np.zeros(len(NAMES),int)
            for pair in np.flatnonzero(eligible):
                for feature in PAIRS[pair]:neighbours[feature]+=1
            keep=np.flatnonzero(eligible).tolist()
            output.append(dict(opening=t,month=issue["month"],fit_origins=origins,
                first_possible_service=t+3+delay if t+3+delay<STOP else None,
                intended_fit_rows=int(starts[origins[-1]+1]-starts[origins[0]]),available_A=int(len(observed)),
                stump_cells=stump.tolist(),eligible_stumps=np.flatnonzero(stump.min(axis=1)>=MIN_SUPPORT).tolist(),
                pair_cells=cells.tolist(),eligible_pair_ids=keep,eligible_pair_count=len(keep),
                count_shortage_pair_ids=shortages.tolist(),structurally_feasible_min_cell=int(cells[possible].min()),
                limiting_feasible_pair_ids=np.flatnonzero(possible&(cells.min(axis=1)==cells[possible].min())).tolist(),
                possible_extension_count_by_current_stump=neighbours.tolist()))
    assert [r["opening"] for r in output]==sorted(windows)
    issue_receipts[site+"/"+clock]=dict(issue_archive_sha256=sha(archive_file),feedback_sha256=sha(feedback),
        native_commitments_sha256=sha(src/"issue_commitments.json"))
    return output


def run():
    grid=np.array([date_features(h,d) for h in range(24) for d in (0,5,6)],np.int8)
    structural=counts(grid)
    kinds=["nested_hours" if j<23 else "exclusive_days" if i>=23 else "hour_by_day" for i,j in PAIRS]
    assert Counter(kinds)=={"nested_hours":253,"exclusive_days":3,"hour_by_day":69}
    for k,kind in enumerate(kinds):
        zeros=np.flatnonzero(structural[k]==0).tolist()
        assert zeros==({"nested_hours":[1],"exclusive_days":[3],"hour_by_day":[]}[kind])
    # A legal 11-offset grid, nonmonotone three-band example. The 01 coefficient is never reached.
    witness=np.array([-1.,1.5,1.,-.5]); hs=np.arange(24)
    leaf=2*(hs>=8)+(hs>=17).astype(int)
    assert np.array_equal(witness[leaf],np.repeat([-1.,1.,-.5],[8,9,7]))
    witness[1]=-1.5
    assert np.array_equal(witness[leaf],np.repeat([-1.,1.,-.5],[8,9,7]))
    pins={}; cases={}; summaries={}
    for site in ("fremont","thomas"):
        meta=json.loads((SOURCE/site/"issue_commitments.json").read_text())
        cases[site]={};summaries[site]={}
        for clock,delay in (("delayed",2),("prompt",1)):
            records=compute_clock(site,clock,delay,structural,meta,pins)
            cases[site][clock]=records
            summaries[site][clock]=dict(openings=len(records),openings_with_possible_future_service=sum(r["first_possible_service"] is not None for r in records),
                minimum_feasible_cell=min(r["structurally_feasible_min_cell"] for r in records),
                admissible_pair_counts=[r["eligible_pair_count"] for r in records],
                admissible_stump_counts=[len(r["eligible_stumps"]) for r in records],
                finite_shortages=sum(len(r["count_shortage_pair_ids"]) for r in records))
    output=dict(scope="Known A row counts on the four first-due releases at synchronized openings; no probability or assessment arrays used.",
        protocol_sha256=sha(HERE.parent/"BRIEF.md"),script_sha256=sha(Path(__file__)),sources_sha256=pins,
        feature_ids=NAMES,pair_id_origin=0,cell_order=CELL_ORDER,minimum_support=MIN_SUPPORT,
        canonical_pairs=[dict(feature_ids=[i,j],family=k,physical_cell_counts=structural[n].tolist()) for n,((i,j),k) in enumerate(zip(PAIRS,kinds,strict=True))],
        clock_summaries=summaries,openings=cases)
    (HERE/"calendar_support.json").write_text(json.dumps(output,separators=(",",":"),allow_nan=False)+"\n")
    for site,dd in cases.items():
        for clock,rs in dd.items():
            print(site,clock,[(r["opening"],r["available_A"],r["eligible_pair_count"],len(r["eligible_stumps"]),r["structurally_feasible_min_cell"]) for r in rs])


if __name__=="__main__":
    run()
