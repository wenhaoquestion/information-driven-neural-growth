"""Compare frozen released-window global search with Spokane's sealed immediate local forecasts."""

import argparse
from collections import defaultdict
import csv
from datetime import datetime
import gzip
import hashlib
import io
import itertools
import json
import math
import os
from pathlib import Path
import platform
import sys
from time import perf_counter

import numpy as np


HERE = Path(__file__).resolve().parent
EVALUATION = HERE.parent/"evaluation"
OFFSETS = (-1.,-.5,.5,1.)
FAMILY_SIZE = 1_006_781


def digest(path):
    return hashlib.sha256(path.read_bytes()).hexdigest()


def state_distance(a,b):
    return max(len(set(a)-set(b)),len(set(b)-set(a)))


def features(stamp):
    weekday = stamp.weekday()
    bits = ([stamp.hour >= i for i in range(1,24)] + [stamp.month >= i for i in range(2,13)]
            + [weekday < 5,weekday == 5,weekday == 6])
    return [1 if v else -1 for v in bits]


def logits(q,z,entries,state):
    out = np.log(q)-np.log1p(-q)
    for idx in state:
        i,j,d = entries[idx]
        out = out+d*z[:,i]*z[:,j]
    return out


def forward(q,z,y,entries,global_state,local_state,p_local):
    valid = y >= 0
    gh = logits(q,z,entries,global_state)
    lh = logits(q,z,entries,local_state)
    gp,lp = 1/(1+np.exp(-gh)),1/(1+np.exp(-lh))
    err = float(np.max(np.abs(lp-p_local)))
    if err > 2e-12:
        raise ValueError(f"Local forecast and archived immediate model disagree, max {err}")
    g = np.logaddexp(0.,(1-2*y[valid])*gh[valid])
    l = -np.where(y[valid],np.log(p_local[valid]),np.log1p(-p_local[valid]))
    delta = math.fsum((g-l).tolist())
    stats = dict(issued=len(q), settled=int(valid.sum()), missing=int((~valid).sum()),
                 events=int(y[valid].sum()), global_loss=math.fsum(g.tolist()),
                 registered_immediate_loss=math.fsum(l.tolist()), global_minus_immediate=delta,
                 differing_issued=int((abs(gp-p_local)>1e-12).sum()),
                 differing_settled=int((abs(gp[valid]-p_local[valid])>1e-12).sum()),
                 max_local_probability_error=err)
    return gp,stats


def fixture(shared=False):
    pairs = [(0,1),(2,3)]
    entries = [None,*[(i,j,d) for i,j in pairs for d in OFFSETS]]
    z = np.array([[1,x,1,y] for x,y in itertools.product((-1,1),repeat=2)])
    q = np.full(4,.5)
    pos = np.array([1,5,5,9])
    neg = 10-pos
    states = [(),*[(i,) for i in range(1,9)],*[(i,j) for i in range(1,5) for j in range(5,9)]]
    def train(s):
        h=logits(q,z,entries,s)
        return 3*math.fsum((p*np.logaddexp(0.,-h)+n*np.logaddexp(0.,h)).item()
                           for p,n,h in zip(pos,neg,h))
    rank=lambda s:(round(train(s),10),len(s),s)
    g=min(states,key=rank)
    local=min((s for s in states if state_distance(s,())<=1),key=rank)
    assert g==(4,8) and local==(4,) and train(g)<train(local)
    if shared:
        from global_scores import Dictionary
        model=Dictionary(pairs)
        with_obs=model.grouped(q,z,neg,pos)
        no_obs=model.grouped(q,z,np.zeros_like(pos),np.zeros_like(pos))
        window=model.window([with_obs,with_obs,no_obs,with_obs])
        assert window.best().state==g and window.best(incumbent=()).state==local
        assert abs(window.loss(g)-train(g))<1e-8
    # A different next block makes the cheaper historical state worse in service.
    y=np.array([1,0,1,-1])
    pl=1/(1+np.exp(-logits(q,z,entries,local)))
    _,next_panel=forward(q,z,y,entries,g,local,pl)
    assert next_panel["issued"]==4 and next_panel["settled"]==3 and next_panel["global_minus_immediate"]>0
    return dict(purpose="four synthetic feature cells; no public observations",
                rank_window=["released","released","empty release","released"],
                global_state=g,local_state=local,neighbor_minus_global=train(local)-train(g),
                next_panel=next_panel,shared_solver_checked=shared)


class Panel:
    def __init__(self, rows):
        self.stamps=[r["timestamp"] for r in rows]
        self.month=rows[0]["month"]
        self.y=np.array([int(r["y"]) if r["y"] else -1 for r in rows],dtype=np.int8)
        self.q=np.array([float(r["p_base"]) for r in rows])
        self.local=np.array([float(r["p_immediate"]) for r in rows])
        # Grouped q, signs and labels yield identical total loss for every state.
        cells = np.array([int(r["cell"]) for r in rows])
        if not np.all((self.q>0)&(self.q<1)) or set(self.y)-{-1,0,1}:
            raise ValueError("Invalid public probabilities/outcomes")
        stamps=[datetime.fromisoformat(s) for s in self.stamps]
        if any(s.utcoffset() is None or s.strftime("%Y-%m")!=self.month for s in stamps):
            raise ValueError("Timestamp disagrees with local issue month")
        self.z=np.array([features(s) for s in stamps],dtype=np.int8)
        uc,ix,inv=np.unique(cells,return_index=True,return_inverse=True)
        if len(uc)!=72 or not np.array_equal(self.z,self.z[ix][inv]) or not np.array_equal(self.q,self.q[ix][inv]):
            raise ValueError("Calendar-cell compression loses forecast inputs")
        self.uq=self.q[ix]
        self.uz=self.z[ix]
        self.neg=np.bincount(inv[self.y==0],minlength=len(uc))
        self.pos=np.bincount(inv[self.y==1],minlength=len(uc))


def pinned():
    lock=json.loads((HERE/"global_public_lock.json").read_text())
    if digest(HERE/"global_public_protocol.md")!=lock["sha256"]["checks/global_public_protocol.md"]:
        raise ValueError("Public search registration changed")
    p=EVALUATION/"execution_receipt.json"
    execution=json.loads(p.read_text())
    if (execution["analysis_status"]!="registered_2025_spokane_transfer"
            or execution["protocol_lock_sha256"]!=digest(EVALUATION/"protocol_lock.json")
            or execution["implementation_lock_sha256"]!=digest(EVALUATION/"implementation_lock.json")
            or execution["identical_passes"]!=3):
        raise ValueError("Wrong archive scope")
    names=("panels.csv.gz","issues.jsonl.gz","neighbor_losses.csv.gz","domain.json","timing.json","work.json")
    pins={n:digest(EVALUATION/n) for n in names}
    if any(v!=execution["sha256"][n] for n,v in pins.items()):
        raise ValueError("Inputs do not match the completed execution receipt")
    return {"execution_sha256":digest(p),**pins}


def get_data():
    issues={}
    with gzip.open(EVALUATION/"issues.jsonl.gz","rt") as f:
        for line in f:
            r=json.loads(line)
            if r["kind"]=="issue" and r["phase"]=="scored":
                key=r["clock"],int(r["block"])
                assert key not in issues
                issues[key]=r
    if len(issues)!=24: raise ValueError("Expected 12 scored issues on each clock")
    wanted={k for (c,t),r in issues.items() for k in [(c,t),*((c,v) for v in range(r["due"]-3,r["due"]+1))]}
    panels={}
    with gzip.open(EVALUATION/"panels.csv.gz","rt",newline="") as f:
        for key,group in itertools.groupby(csv.DictReader(f),lambda r:(r["clock"],int(r["block"]))):
            if key not in wanted: continue
            assert key not in panels
            panels[key]=Panel(list(group))
    if panels.keys()!=wanted: raise ValueError("Missing eligible public history")
    neighbors=defaultdict(dict)
    with gzip.open(EVALUATION/"neighbor_losses.csv.gz","rt",newline="") as f:
        for row in csv.DictReader(f):
            if row["policy"] not in ("immediate","mutable_two"): continue
            key=row["clock"],int(row["block"]),row["policy"]
            s=tuple(int(i) for i in row["state"].split("|") if i)
            if s in neighbors[key]: raise ValueError("Duplicate archived neighbor score")
            neighbors[key][s]=float(row["loss_nats"])
    return issues,panels,neighbors


def json_value(v):
    if isinstance(v,dict): return {str(k):json_value(x) for k,x in v.items()}
    if isinstance(v,(tuple,list)): return [json_value(x) for x in v]
    if isinstance(v,np.generic): return v.item()
    if isinstance(v,np.ndarray): return v.tolist()
    return v


def ranking(record):
    return {k:json_value(getattr(record,k)) for k in (
        "state","loss","rounded_loss","contenders","ties","decimal_rechecks","refinement_changed")}


def fold(receipts):
    scored=[r["forward"] for r in receipts]
    stats={k:sum(x[k] for x in scored) for k in (
        "issued","settled","missing","events","global_loss","registered_immediate_loss","global_minus_immediate",
        "differing_issued","differing_settled")}
    d=[r["mutable_two"] for r in receipts if r["mutable_two"] is not None]
    stats.update(month_wins_ties_losses=[sum(x["global_minus_immediate"] < -1e-9 for x in scored),
                                        sum(abs(x["global_minus_immediate"])<=1e-9 for x in scored),
                                        sum(x["global_minus_immediate"] > 1e-9 for x in scored)],
                 mutable_eligible_issues=len(d),positive_rounded_neighbor_gaps=sum(x["rounded_gap"]>0 for x in d),
                 canonical_winner_beyond_one_edit=sum(x["edits_to_global"]>1 for x in d))
    return stats


def check_archived(window,registered,objective,expected):
    if len(objective)!=registered["neighborhood_size"] or tuple(registered["incumbent_state"])!=expected:
        raise ValueError("Incorrect local neighborhood or nonmatching historical incumbent")
    largest=max(abs(window.fast_loss(s)-v) for s,v in objective.items())
    if largest>2e-8:
        raise ValueError(f"Public local window objective mismatch {largest}")
    return dict(candidate_count=len(objective),max_objective_discrepancy_nats=largest,
                published_choice=registered["winner_state"],published_loss=registered["winner_loss"])


def process(clock,issues,panels,neighbors,model,entries):
    cached,block_receipts,monthly={}, {}, []
    hourly=[]
    previous_local=None
    for c,t in sorted(issues):
        if c!=clock:
            continue
        issue=issues[c,t]
        local=issue["arms"]["immediate"]
        mutable=issue["arms"]["mutable_two"]
        due=issue["due"]
        if due != t-{"delayed":2,"prompt":1}[clock]:
            raise ValueError("Wrong release cutoff")
        origins=list(range(due-3,due+1))
        for stale in set(cached)-set(origins):
            del cached[stale]
        for k in origins:
            if k in cached: continue
            panel=panels[c,k]
            tic=perf_counter()
            block=model.grouped(panel.uq,panel.uz,panel.neg,panel.pos)
            elapsed=perf_counter()-tic
            cached[k]=block
            block_receipts[k]={"month":panel.month,"issued_rows":len(panel.y),
                               "preparing_seconds":elapsed,**block.cost}
        tic=perf_counter()
        window=model.window([cached[k] for k in origins])
        global_win=window.best()
        rank_seconds=perf_counter()-tic
        # Snapshot before running the two audit-only local searches.
        global_cost=dict(window.cost)
        panel=panels[c,t]
        tic=perf_counter()
        gh=logits(panel.q,panel.z,entries,global_win.state)
        global_served=1/(1+np.exp(-gh))
        inference_seconds=perf_counter()-tic

        if previous_local is None:
            a=local["anchor_id"]
            previous_local=(a,) if a else ()
        local_win=window.best(incumbent=previous_local)
        local_audit=check_archived(window,local["ranking"],neighbors[c,t,"immediate"],previous_local)
        old_score=window.rounded_loss(previous_local)
        reconstructed=local_win.state if local_win.rounded_loss<old_score else previous_local
        recorded=tuple(local["served_state"])
        local_state_gap=window.rounded_loss(recorded)-min(old_score,local_win.rounded_loss)
        if abs(local_state_gap)>1e-7 or state_distance(previous_local,recorded)>1:
            raise ValueError(f"Reconstructed local winner off objective: {c}, {t}, {local_state_gap}")
        gp,score=forward(panel.q,panel.z,panel.y,entries,global_win.state,recorded,panel.local)
        if not np.array_equal(gp,global_served):
            raise ValueError("Global forecast changes between issue and scoring")
        eligible=mutable["pending_review_block"] in (None,t)
        if eligible != (mutable["ranking"] is not None):
            raise ValueError("Mutable eligibility disagrees with issued ranking receipt")
        diagnostic=None
        if eligible:
            incumbent=tuple(mutable["served_state"])
            best=window.best(incumbent=incumbent)
            gate_audit=check_archived(window,mutable["ranking"],neighbors[c,t,"mutable_two"],incumbent)
            gap=best.rounded_loss-global_win.rounded_loss
            if gap < -1e-10:
                raise ValueError("Historical global winner above local loss")
            inc_score=window.rounded_loss(incumbent)
            proposal=best.state if best.rounded_loss<inc_score else None
            recorded_nom=mutable["nominee_state"]
            raw_gap=None
            if recorded_nom is not None or proposal is not None:
                actual=tuple(recorded_nom) if recorded_nom is not None else incumbent
                raw_gap=window.rounded_loss(actual)-min(inc_score,best.rounded_loss)
                if abs(raw_gap)>1e-7:
                    raise ValueError(f"Recorded and local historical rankings disagree: {clock}, {t}, {raw_gap}")
            diagnostic=dict(incumbent=incumbent,incumbent_rounded_loss=inc_score,neighbor=ranking(best),
                            archived_neighborhood=gate_audit,
                            rounded_gap=gap, raw_gap=best.loss-global_win.loss,
                            edits_to_global=state_distance(incumbent,global_win.state),
                            any_rounded_global_minimum_reachable=(gap==0),
                            strict_proposed=proposal, recorded_proposed=recorded_nom,
                            recorded_choice_rounded_gap=raw_gap,
                            nomination_id_matches=proposal==(tuple(recorded_nom) if recorded_nom is not None else None))
        monthly.append(dict(month=panel.month,block=t,cutoff=due,history_blocks=origins,
                            history_months=[panels[c,k].month for k in origins],global_best=ranking(global_win),
                            registered_immediate=dict(previous_state=previous_local,earlier_rounded_loss=old_score,
                                candidate=ranking(local_win),reconstructed_state=reconstructed,
                                archived_neighborhood=local_audit,
                                served_state=recorded, matches_state=(recorded==reconstructed),
                                recorded_rounded_gap=local_state_gap),
                            mutable_two=diagnostic,forward=score,
                            global_scoring_and_ranking_seconds=rank_seconds,
                            global_issue_predictions_seconds=inference_seconds,global_window_cost=global_cost))
        for stamp,y,p,other in zip(panel.stamps,panel.y,global_served,panel.local,strict=True):
            hourly.append((c,issue["issue_time"],stamp,"" if y<0 else int(y),
                           ",".join(map(str,global_win.state)),",".join(map(str,recorded)),p,other))
        previous_local=recorded
        del window
    if len(monthly)!=12 or sum(r["forward"]["issued"] for r in monthly)!=8758:
        raise ValueError("Incomplete 2025 public window")
    work=dict(
        distinct_releases_prepared=len(block_receipts),
        release_rows_prepared_once=sum(b["issued_rows"] for b in block_receipts.values()),
        release_valid_prepared_once=sum(b["valid_rows"] for b in block_receipts.values()),
        four_block_valid_exposure=sum(r["global_window_cost"]["valid_rows"] for r in monthly),
        global_ranking_states=sum(r["global_window_cost"]["ranking_candidates_seen"] for r in monthly),
        local_immediate_ranking_states=sum(r["registered_immediate"]["archived_neighborhood"]["candidate_count"] for r in monthly),
        gram_dot_terms=sum(b["gram_dot_terms"] for b in block_receipts.values()),
        global_prepare_seconds=sum(b["preparing_seconds"] for b in block_receipts.values()),
        global_window_and_rank_seconds=sum(r["global_scoring_and_ranking_seconds"] for r in monthly),
        global_predictions_seconds=sum(r["global_issue_predictions_seconds"] for r in monthly),
        peak_catalog_plus_window_and_block_arrays_bytes=max(model.cost["static_index_array_bytes"]+
            r["global_window_cost"]["resident_score_array_bytes"]+
            r["global_window_cost"]["retained_block_numeric_array_bytes"] for r in monthly))
    return dict(all=fold(monthly),work=work,months=monthly,prepared_releases=block_receipts),hourly


def public():
    from global_scores import Dictionary
    pins=pinned()
    start=perf_counter()
    issues,panels,neighbors=get_data()
    domain=json.loads((EVALUATION/"domain.json").read_text())
    entries=domain["entries"]
    if len(entries)!=1421 or entries[0] is not None: raise ValueError("Unexpected correction catalog")
    pairs=[tuple(v[:2]) for v in entries[1::4]]
    if entries != [None,*[[i,j,d] for i,j in pairs for d in OFFSETS]]:
        raise ValueError("Invalid full-ID ordering")
    input_seconds=perf_counter()-start
    t=perf_counter()
    model=Dictionary(pairs)
    setup_time=perf_counter()-t
    assert model.size==FAMILY_SIZE
    clocks,all_issued={},[]
    for c in ("delayed","prompt"):
        clocks[c],rows=process(c,issues,panels,neighbors,model,entries)
        all_issued.append(rows)
    timing=json.loads((EVALUATION/"timing.json").read_text())
    for c in clocks:
        clocks[c]["registered_local_native_operation_ns_medians"]=timing["medians"][c]["immediate"]
    if [(r[2],r[3]) for r in all_issued[0]] != [(r[2],r[3]) for r in all_issued[1]]:
        raise ValueError("Clock denominators differ")
    fpath=HERE/"global_public_forecasts.csv.gz"
    with fpath.open("wb") as fp:
        with gzip.GzipFile(filename="",fileobj=fp,mode="wb",mtime=0) as gz:
            with io.TextIOWrapper(gz,encoding="utf-8",newline="") as stream:
                writer=csv.writer(stream,lineterminator="\n")
                writer.writerow(("clock","historical_issue_time","timestamp","y","global_state",
                                 "registered_immediate_state","p_global","p_registered_immediate"))
                for rows in all_issued: writer.writerows(rows)
    return dict(scope="registered 2025 Spokane retrospective release scenarios",pins=pins,
                plan_sha256=digest(HERE/"global_public_protocol.md"),adapter_sha256=digest(Path(__file__)),
                global_solver_sha256=digest(HERE/"global_scores.py"),hourly_sha256=digest(fpath),
                timing=dict(python=sys.version,numpy=np.__version__,platform=platform.platform(),
                            thread_settings={k:os.environ.get(k) for k in
                                ("OPENBLAS_NUM_THREADS","VECLIB_MAXIMUM_THREADS","OMP_NUM_THREADS","MKL_NUM_THREADS")},
                            group_and_parse_diagnostic_inputs_seconds=input_seconds,dictionary_setup_seconds=setup_time),
                dictionary_cost=model.cost, clocks=clocks)


if __name__=="__main__":
    parser=argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--fixture",action="store_true")
    parser.add_argument("--shared-solver-fixture",action="store_true")
    args=parser.parse_args()
    if args.fixture or args.shared_solver_fixture:
        result=fixture(args.shared_solver_fixture)
        p=HERE/"global_public_fixture.json"
        result["adapter_sha256"]=digest(Path(__file__))
    else:
        result=public()
        p=HERE/"global_public_results.json"
    p.write_text(json.dumps(json_value(result),indent=2,allow_nan=False)+"\n")
    print("PASS",p.name)
