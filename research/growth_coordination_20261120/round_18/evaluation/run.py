"""Issue Thomas Street's eight registered 2026 panels and all original warm panels."""
import argparse
from collections import Counter
from contextlib import ExitStack
import csv
from datetime import datetime, timezone
import fcntl
import gzip
import hashlib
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
PRIOR = HERE.parents[1] / "round_17/evaluation"
sys.path.extend([str(PRIOR), str(HERE.parents[1]/"round_17/prototype")])
from candidates import emit as export_candidates
from site_calendar import CalendarBase, PREDICATES, calendar_panel, month_index
from source.issue_grid import iter_stream, iter_missingness
from contract import ARMS, NATIVE, WRAPPERS, GATED, GUARDED, M, head_factory, wrapper_factory, wrapper_release
from protection_head import GrowthPair
from storage import compressed, compact, sha, write_json

WARM = 48
BLOCKS = 56
FIRST = month_index(2022, 1)
CLOCKS = {"delayed": 2, "prompt": 1}
MODES = tuple(NATIVE)
PAIRS = tuple((i,j) for i in range(27) for j in range(i+1,27) if (i<23<=j) or (23<=i<26<=j))
TRIPLES = tuple((i,j,26) for i in range(23) for j in range(23,26))
PHYSICAL_TERMS = (None,*PAIRS,*TRIPLES)
COARSE = (-1.,-.5,.5,1.)
FINE = (-1.,-.5,-.25,-.125,.125,.25,.5,1.)
ENTRIES = [None,*[(*key,step) for key in PAIRS for step in COARSE]]
BANK_STATES = [(0,0.),*[(tid,a) for tid in range(96,165) for a in FINE]]


class Ledgers:
    def __init__(self, stack, out):
        def table(name, fields):
            w=csv.writer(stack.enter_context(compressed(out/name)),lineterminator="\n")
            w.writerow(fields)
            return w
        self.panels=table("panels.csv.gz",("clock","phase","block","month","issue_time","timestamp","direction","cell","y",
              *("p_"+a for a in ARMS),*("shadow_"+a for a in GATED),*("shadow_inc_"+a for a in GATED)))
        self.issues=stack.enter_context(compressed(out/"issues.jsonl.gz"))
        fields=("clock","block","month","policy","tuple_id","coefficient","loss_nats")
        self.neighbors=table("candidate_losses.csv.gz",fields)
        self.fits=table("candidate_fits.csv.gz",fields)
        self.warm=table("warm_fit_losses.csv.gz",fields)
        self.weights=table("bank_weights.csv.gz",("clock","block","month","expert_index","tuple_id","coefficient","weight"))
        self.risk=table("row_liabilities.csv.gz",("clock","block","month","timestamp","direction","reference","proposal","reference_logit","proposal_logit",
            "adverse_label","d",*("w_"+a for a in GUARDED)))


def data():
    panels = [calendar_panel(FIRST+t) for t in range(BLOCKS)]
    source = iter(iter_stream())
    ys = []
    for panel in panels:
        labels=[]
        for stamp,side,bits in zip(panel.stamps,panel.directions,panel.bits,strict=True):
            other,dr,x,y=next(source)
            assert other.isoformat()==stamp.isoformat() and dr==side and np.array_equal(bits,x)
            labels.append(-1 if y is None else y)
        ys.append(np.asarray(labels,dtype=np.int8))
    assert next(source,None) is None
    assert sum(map(len,ys[:WARM]))==70112 and sum(map(len,ys[WARM:]))==11662
    return panels,ys


def missingness_ledger(out,panels,ys):
    rows=iter(iter_missingness())
    with compressed(out/"bounds_inputs.csv.gz") as f:
        w=csv.writer(f,lineterminator="\n")
        w.writerow(("timestamp","direction","y","reason"))
        for t,panel in enumerate(panels):
            for stamp,dr,known in zip(panel.stamps,panel.directions,ys[t],strict=True):
                other,side,y,why=next(rows)
                assert other.isoformat()==stamp.isoformat() and dr==side and (y if y is not None else -1)==known
                if t>=WARM:w.writerow((stamp.isoformat(),dr,y,why))
    assert next(rows,None) is None


def month(t):
    year,m=divmod(FIRST+t,12)
    return f"{year:04d}-{m+1:02d}"


def issue_fields(panel):
    return {field:getattr(panel,field) for field in ("anchor_id","incumbent_id","incumbent_coef","nominee_id","nominee_coef",
            "shadow_id","shadow_coef","review_origin","shadow_index","pending_review_block","ranking","immediate_edit")}


def record_risk(writer, clock, t, panel, probabilities, mixtures):
    r,p=probabilities["reference"],probabilities["proposal"]
    up=p>=r
    d=np.where(up,(p-r)/(1-r),(r-p)/r)
    lr,lp=np.log(r)-np.log1p(-r),np.log(p)-np.log1p(-p)
    labels=np.where(r==p,"both",np.where(up,"0","1"))
    charges=[mixtures[a].row_reserves for a in GUARDED]
    for a in GUARDED:
        np.testing.assert_allclose(d,mixtures[a].d,atol=2e-15,rtol=0)
    for stamp,side,*row in zip(panel.stamps,panel.directions,r.tolist(),p.tolist(),lr.tolist(),lp.tolist(),labels.tolist(),
                               d.tolist(),*(w.tolist() for w in charges),strict=True):
        writer.writerow((clock,t,month(t),stamp.isoformat(),side,*row))


def replay(clock,panels,ys,signs,order,ledgers=None):
    delay=CLOCKS[clock]
    timers={a:Counter() for a in (*MODES,*WRAPPERS,"growth_pair","calendar_joint")}
    calls={a:Counter() for a in timers}
    cases={a:Counter() for a in timers}
    def call(a,op,n,fn,*args,**kwargs):
        tic=perf_counter_ns()
        res=fn(*args,**kwargs)
        timers[a][op]+=perf_counter_ns()-tic
        calls[a][op]+=1
        cases[a][op]+=n
        return res
    # Time endpoint issue/release calls inside the single native GrowthPair used by every wrapper.
    pair=call("growth_pair","commission",0,GrowthPair,27,delay,WARM,allowed_pairs=PAIRS,allowed_triples=TRIPLES)
    class MeteredEndpoint:
        def __init__(self,head,arm):
            self.head=head
            self.arm=arm
        def __getattr__(self,name):
            return getattr(self.head,name)
        def issue(self,t,q,z):
            op="warm_issue" if t<WARM else "cut_issue" if t==WARM else "scored_issue"
            return call(self.arm,op,len(q),self.head.issue,t,q,z)
        def release(self,t,y,*,terminal=False):
            op="terminal_release" if terminal else "warm_release" if t<WARM else "scored_release"
            return call(self.arm,op,len(y),self.head.release,t,y,terminal=terminal)
    heads={}
    for a in order:
        if a in ("reference","proposal"):
            heads[a]=getattr(pair,a)
            setattr(pair,a,MeteredEndpoint(heads[a],a))
            # Independent isolated construction only, so individual endpoint start-up is observable.
            call(a,"commission",0,head_factory,a,delay,WARM,PAIRS,TRIPLES)
        else:
            heads[a]=call(a,"commission",0,head_factory,a,delay,WARM,PAIRS,TRIPLES)
    controls=[a for a in order if a not in ("reference","proposal")]
    wrappers={a:call(a,"commission",0,wrapper_factory,a,delay,WARM) for a in WRAPPERS}
    base=call("calendar_joint","commission",0,CalendarBase)
    digest=hashlib.sha256()
    checkpoints={}
    cut={}
    cut_times={}
    warm_q={}
    def snapshot():
        return dict(arms={**{a:heads[a].accounting() for a in MODES},**{a:wrappers[a].accounting() for a in WRAPPERS}},
                    growth_pair=pair.accounting(),calendar=base.accounting())
    def settle(origin,terminal):
        phase="terminal" if terminal else ("warm" if origin<WARM else "scored")
        y=ys[origin]
        result={a:call(a,phase+"_release",len(y),heads[a].release,origin,y,terminal=terminal) for a in controls}
        result.update(call("growth_pair",phase+"_release",len(y),pair.release,origin,y,terminal=terminal))
        mix={a:call(a,phase+"_release",len(y),wrapper_release,wrappers[a],origin,y,terminal) for a in WRAPPERS}
        call("calendar_joint",phase+"_release",len(y),base.release,panels[origin],y)
        return result,mix

    for t,panel in enumerate(panels):
        phase="warm" if t<WARM else "scored"
        due=t-delay
        release,mix_release=settle(due,False) if due>=0 else (dict.fromkeys(MODES),{})
        n=len(panel.stamps)
        assert n<=M
        anchors=call("calendar_joint",phase+"_issue",n,base.issue,panel)
        if ledgers and t<WARM:warm_q[t]=anchors.seasonal
        if t==WARM:checkpoints["cut_after_due_release_before_first_scored_head_issue"]=snapshot()
        op="cut_issue" if t==WARM else phase+"_issue"
        issued={a:call(a,op,n,heads[a].issue,t,anchors.seasonal,signs[t]) for a in controls}
        endpoints=call("growth_pair",op,n,pair.issue,t,anchors.seasonal,signs[t])
        issued.update(reference=endpoints.reference,proposal=endpoints.proposal)
        p={a:v.probabilities for a,v in issued.items()}
        assert np.array_equal(p["base"],anchors.seasonal)
        p.update(quarter=anchors.quarter,cell144=anchors.cell144)
        mixtures={a:call(a,op,n,wrappers[a].issue,t,p["reference"],p["proposal"]) for a in WRAPPERS}
        status={a:v.receipt for a,v in mixtures.items()}
        p.update({a:v.probabilities for a,v in mixtures.items()})
        if t==WARM:
            checkpoints["first_scored_issue_after_commission"]=snapshot()
            cut={a:heads[a].commission_receipt for a in MODES}
            cut_times={a:int(heads[a].commission_elapsed_ns) for a in MODES}
            assert np.array_equal(p["reference"],p["proposal"])
            for key in ("selected_residual_id","selected_residual_coef","anchor_id"):
                assert cut["reference"][key]==cut["proposal"][key],key
            digest.update(compact(cut).encode())
        weights=issued["bank"].bank_weights
        if t>=WARM and ledgers:
            assert len(weights)==len(BANK_STATES)
            for i,((tid,coef),weight) in enumerate(zip(BANK_STATES,weights,strict=True)):
                ledgers.weights.writerow((clock,t,month(t),i,tid,coef,float(weight)))
            for a in GATED:
                rank=issued[a].ranking
                if rank is not None:
                    export_candidates(ledgers.neighbors,ledgers.fits,clock,t,month(t),a,heads[a],rank,heads[a]._window,False,COARSE,FINE)
            if t==WARM:
                head=heads["reference"]
                ranking=head.commission_receipt["selection"]
                archive=[(u,warm_q[u],signs[u],ys[u]) for u in ranking["history_block_ids"]]
                export_candidates(ledgers.warm,ledgers.fits,clock,t,month(t),"reference",head,ranking,archive,True,COARSE,FINE)
                warm_q.clear()
            record_risk(ledgers.risk,clock,t,panel,p,mixtures)
        shadow={a:issued[a].shadow_probabilities for a in GATED}
        h=hashlib.sha256()
        arrays=[p[a] for a in ARMS]
        if weights is not None:arrays.append(weights)
        for a in GATED:
            if shadow[a] is not None:arrays.extend((shadow[a],p[a]))
        for arr in arrays:h.update(np.asarray(arr,dtype=">f8").tobytes())
        rec=dict(kind="issue",clock=clock,phase=phase,block=t,month=month(t),issue_time=panel.stamps[0].isoformat(),
            due=due if due>=0 else None,history=base.history(),release=release,mix_release=mix_release,
            arms={a:issue_fields(issued[a]) for a in MODES},wrappers=status,
            pending_origins=list(range(max(0,due+1),t+1)),panel_sha256=h.hexdigest())
        digest.update(compact(rec).encode())
        if ledgers:
            ledgers.issues.write(compact(rec)+"\n")
            columns=[p[a].tolist() for a in ARMS]
            columns.extend([None]*n if shadow[a] is None else shadow[a].tolist() for a in GATED)
            columns.extend([None]*n if shadow[a] is None else p[a].tolist() for a in GATED)
            for stamp,side,cell,y,*values in zip(panel.stamps,panel.directions,panel.cells,ys[t],*columns,strict=True):
                ledgers.panels.writerow((clock,phase,t,month(t),rec["issue_time"],stamp.isoformat(),side,int(cell),None if y<0 else int(y),*values))
        if t==WARM-1:checkpoints["last_warm_issue"]=snapshot()
    checkpoints["last_scored_issue"]=snapshot()
    for u in range(len(panels)-delay,len(panels)):
        release,mix_release=settle(u,True)
        rec=dict(kind="terminal",clock=clock,phase="terminal",block=u,month=month(u),due=u,release=release,
                 mix_release=mix_release,arms={},wrappers={},history=base.history())
        digest.update(compact(rec).encode())
        if ledgers:ledgers.issues.write(compact(rec)+"\n")
    checkpoints["after_terminal"]=snapshot()
    return digest.hexdigest(),checkpoints,cut,dict(elapsed_ns=timers,calls=calls,cases=cases,cut_commission_subset_ns=cut_times)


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
        write_json(out/"domain.json",dict(predicates=PREDICATES,axes=[23,3,1],entries=ENTRIES,physical_terms=PHYSICAL_TERMS,pairs=PAIRS,triples=TRIPLES,bank_states=BANK_STATES,policies=ARMS,native_modes=NATIVE,wrapper_modes=WRAPPERS,max_panel_rows=M))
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
    deterministic=("row_liabilities.csv.gz","bank_weights.csv.gz","candidate_fits.csv.gz","warm_fit_losses.csv.gz","panels.csv.gz","issues.jsonl.gz","candidate_losses.csv.gz","bounds_inputs.csv.gz","domain.json","work.json","commission.json")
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
    write_json(out/"execution_receipt.json",dict(analysis_status="registered_january_august_2026_thomas_pedestrian_reserved_loss",
        protocol_lock_sha256=sha(HERE/"protocol_lock.json"),started_utc=started,finished_utc=datetime.now(timezone.utc).isoformat(),
        implementation_lock_sha256=sha(seal),identical_passes=3,forecast_fingerprints=digests,
        sha256={name:sha(out/name) for name in (*deterministic,"timing.json","audit_storage.json")},deterministic=list(deterministic)))


if __name__ == "__main__":
    p=argparse.ArgumentParser(description=__doc__)
    p.add_argument("--output-dir",required=True,type=Path)
    main(p.parse_args().output_dir)
