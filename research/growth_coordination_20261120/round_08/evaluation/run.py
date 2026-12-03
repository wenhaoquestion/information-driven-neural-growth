"""Registered chronological evaluation of pairwise online logistic corrections."""
from collections import Counter, defaultdict
import argparse
import csv
import fcntl
import gzip
import hashlib
import io
import json
import math
import os
from pathlib import Path
import platform
import statistics
import struct
import sys
import tempfile
from time import perf_counter_ns
import tracemalloc

for name in ("OPENBLAS_NUM_THREADS","OMP_NUM_THREADS","MKL_NUM_THREADS","VECLIB_MAXIMUM_THREADS"):
    os.environ[name]="1"
import numpy as np

HERE=Path(__file__).resolve().parent
ROUND=HERE.parent
COORD=ROUND.parent
PROJECT=COORD.parents[1]
SIX=COORD/"round_06"
SEVEN=COORD/"round_07"
APP=COORD.parent/"continuation_20261120/application"
from account import GrowthAccount, WarmScreenAccount, loss
from prior_controls import PRIOR_ARMS, load_controls
sys.path[:0]=[str(ROUND/"prototype"),str(SIX/"evaluation"),str(APP/"shared_offset"),str(SEVEN/"checks")]
from data_adapter import OnlineLogistic, iter_stream
from fresh_source import load_stream
from branch import CalibratedGrowth
from all_bits_model import AllBits
from pair_head import commission
from novelty import check_rosters, feasible_inputs, route_of

STREAMS=("i94","beijing","jc","air")
MODES={"main":"linear","fixed4":"fixed4","full":"full","grow":"growing"}
LOCK="204f4bb88cd988c5a7a772da6fabbfa23a55b8fc3e4575bde80969549c586a01"
FINGERPRINT=struct.Struct(">8d")


def sha(p):
    with Path(p).open("rb") as stream:
        return hashlib.file_digest(stream,"sha256").hexdigest()


def write_doc(p,data):
    def scalar(item):
        if isinstance(item,np.generic):
            return item.item()
        raise TypeError(type(item).__name__)
    p.write_text(json.dumps(data,indent=2,allow_nan=False,default=scalar)+"\n")


def check_lock():
    p=HERE/"protocol_lock.json"
    if sha(p)!=LOCK:
        raise ValueError("registration checksum changed")
    code=HERE/"implementation_lock.json"
    for doc in (p,code):
        for rel,h in json.loads(doc.read_bytes())["sha256"].items():
            if sha(PROJECT/rel)!=h:
                raise ValueError(f"frozen artifact changed: {rel}")
    return sha(code)


def input_stream(name):
    if name=="air":
        yield from load_stream()[0]
    else:
        for observation in iter_stream(name):
            yield (observation.timestamp,observation.bits,observation.tags,observation.y,observation.deployed)


def prepare(name):
    base_model=OnlineLogistic()
    tree=CalibratedGrowth(45,cap=32,alpha=.05)
    warm,dates,cases=[],[],[]
    visits=Counter()
    searched=0
    prev=None
    for stamp,bits,tags,y,deployed in input_stream(name):
        if prev and stamp<=prev:
            raise ValueError("source chronology broke")
        prev=stamp
        base=base_model.forecast(tags)
        if deployed:
            route=route_of(tree,bits)
            visits[route]+=1
            cases.append((stamp,base,bits,y,route,visits[route]))
        else:
            assert not cases
            dates.append(stamp)
            warm.append((base,bits,y))
            _,live=tree.forecast(base,bits)
            searched+=int(len(tree.events)+1<tree.cap)
            tree.update(base,bits,y,live)
        base_model.update(tags,base,y)
    rows=[(route_of(tree,bits),base,bits,y) for base,bits,y in warm]
    return dates,rows,cases,tree,{"warm_candidate_updates":45*searched,"warm_ftrl_tag_updates":8*len(warm),
        "deployment_ftrl_tag_updates":8*len(cases),"main_predicate_bits_materialized":45*(len(warm)+len(cases)),
        "bank_route_visits":dict(visits),"final_ftrl_keys":len(base_model.state),
        "router_splits":{str(node):list(split) for node,split in enumerate(tree.nodes) if isinstance(split,tuple)}}


def gzip_text(path):
    # Caller owns the returned stack and closes all three layers before hashing.
    from contextlib import ExitStack
    stack=ExitStack()
    file=stack.enter_context(path.open("wb"))
    packed=stack.enter_context(gzip.GzipFile(fileobj=file,mode="wb",mtime=0,filename=""))
    return stack,stack.enter_context(io.TextIOWrapper(packed,encoding="utf-8",newline=""))


def warm_witness(dates,rows,routes,path):
    """Replay the prelabel backbone independently and form every warm ranking from its emitted logits."""
    witness=WarmScreenAccount()
    ref=commission(45,routes,[],mode="linear")
    previous=AllBits(45,routes)
    pair_ids=np.array([(i,j) for i in range(45) for j in range(i+1,45)])
    tables={r:np.zeros((len(pair_ids),5)) for r in routes}
    stack,file=gzip_text(path)
    with stack:
        w=csv.writer(file,lineterminator="\n")
        w.writerow(("timestamp","route","y","prelabel_base","prelabel_main_eta","prelabel_main_p","residual_after_label"))
        for stamp,(r,base,bits,y) in zip(dates,rows,strict=True):
            p,ticket=ref.forecast(r,base,bits)
            old,old_ticket=previous.forecast(r,base,bits)
            if abs(old-p)>1e-11:
                raise ValueError("prior main implementation differs in warm replay")
            witness.observe(stamp,r,p,y,ticket.eta)
            w.writerow((stamp.isoformat(),r,y,base,ticket.eta,p,y-p))
            # Positive and negative pair signs reverse the same five offset likelihoods.
            corrected=ticket.eta+np.arange(-2.,3.)
            s=1-2*y
            ll=np.logaddexp(0.,s*ticket.eta)-np.logaddexp(0.,s*corrected)
            same=ticket.signs[pair_ids[:,0]]==ticket.signs[pair_ids[:,1]]
            tables[r]+=np.where(same[:,None],ll,ll[::-1])
            ref.update(r,base,bits,y,ticket)
            previous.update(r,base,bits,y,old_ticket)
    rankings={}
    selected={}
    for r,table in tables.items():
        scores=np.logaddexp.reduce(table,axis=1)-math.log(5)
        order=np.argsort(-np.round(scores,12),kind="stable")
        rankings[str(r)]={"pair_ids_by_rank":order.tolist(),"log_bf_by_pair_id":scores.tolist()}
        selected[str(r)]=pair_ids[np.sort(order[:4])].tolist()
    return witness.finish(),rankings,selected,ref,previous


def new_head(name,routes,warm):
    return commission(45,routes,warm,mode=MODES[name],block=64)


def fit_memory(r,y):
    result={}
    for a in MODES:
        tracemalloc.start()
        try:
            obj=new_head(a,r,y)
            current,peak=tracemalloc.get_traced_memory()
            result[a]={"traced_current_bytes":current,"traced_peak_bytes":peak}
            del obj
        finally:
            tracemalloc.stop()
    return result


def check_fit(models,witness,selected):
    assert models["fixed4"].accounting()["selected"]==selected
    for r,s in witness.states.items():
        for name in ("main","grow"):
            other=models[name].states[r]
            assert np.array_equal(s.main,other.main) and np.array_equal(s.accumulator,other.accumulator)
            assert not len(other.pair_weights)


def replay(routes,warm,cases,priors,round_id,writer=None,old=None,witness=None,selected=None):
    detailed=writer is not None
    order=list(MODES)[round_id:]+list(MODES)[:round_id]
    models,clocks={},{}
    for a in order:
        t=perf_counter_ns()
        models[a]=new_head(a,routes,warm)
        clocks[a]={"commission_ns":perf_counter_ns()-t,"forecast_ns":0,"update_ns":0}
    initial={a:m.accounting() for a,m in models.items()}
    check_fit(models,witness,selected)
    digest=hashlib.sha256()
    old_hash=hashlib.sha256()
    old_loss=[]
    old_max=0.
    account=GrowthAccount()
    all_arms=(*MODES,*PRIOR_ARMS)
    month_losses=defaultdict(lambda:{a:[] for a in all_arms})
    actions={a:Counter() for a in all_arms}
    for i,(stamp,base,bits,y,route,local) in enumerate(cases,1):
        p,eta,tickets={},{},{}
        for a in order:
            t=perf_counter_ns()
            prob,ticket=models[a].forecast(route,base,bits)
            clocks[a]["forecast_ns"]+=perf_counter_ns()-t
            p[a],eta[a],tickets[a]=prob,ticket.eta,ticket
        g=models["grow"]
        st=g.states[route]
        if detailed:
            frame={"served":st.ids.tolist(),"coefficients":st.pair_weights.tolist(),"eta":eta["grow"],
                   "probe":tickets["grow"].candidate_pair,
                   "main_eta":math.log(base)-math.log1p(-base)+st.main[0]+float(st.main[1:]@tickets["grow"].signs)}
            before=st.visits
            if before+1!=local:
                raise ValueError("route clock differs")
        for a in order:
            t=perf_counter_ns()
            models[a].update(route,base,bits,y,tickets[a])
            clocks[a]["update_ns"]+=perf_counter_ns()-t
        digest.update(FINGERPRINT.pack(*(p[a] for a in MODES),*(eta[a] for a in MODES)))
        if not detailed:
            continue
        prior_p,pt=old.forecast(route,base,bits)
        old.update(route,base,bits,y,pt)
        old_hash.update(struct.pack(">d",prior_p))
        old_loss.append(-math.log(prior_p) if y else -math.log1p(-prior_p))
        old_max=max(old_max,abs(prior_p-p["main"]))
        review=g.last_review if g.last_review and g.last_review["step"]==i else None
        event=g.last_event if g.last_event and g.last_event["step"]==i else None
        frame.update(review=bool(review),log_bf=review["log_lr"] if review else None,
                     admission=event["pair"] if event else None,after_ids=st.ids.tolist(),
                     after_coefficients=st.pair_weights.tolist())
        row=account.observe(stamp,y,route,local,bits,p,frame,eta)
        earlier=priors[i-1]
        costs=month_losses[stamp.strftime("%Y-%m")]
        for a in all_arms:
            if a in MODES:
                prob=p[a]
                costs[a].append(loss(eta[a],y))
            else:
                prob=earlier[a]
                costs[a].append(-math.log(prob) if y else -math.log1p(-prob))
            actions[a]["positive_alerts"]+=int(prob>=.5)
            actions[a]["false_alarms"]+=int(prob>=.5 and not y)
            actions[a]["misses"]+=int(prob<.5 and y)
        row={"sample":len(warm)+i,**row,**{"p_"+a:earlier[a] for a in PRIOR_ARMS}}
        if i==1:
            writer.writerow(row.keys())
        writer.writerow(row.values())
    final={a:m.accounting() for a,m in models.items()}
    out=None
    if detailed:
        audit=account.finish(reported_work=final["grow"])
        totals={a:math.fsum(x for b in month_losses.values() for x in b[a]) for a in all_arms}
        contrasts={a:{b:math.fsum(x-y for v in month_losses.values() for x,y in zip(v[a],v[b],strict=True))
                      for b in all_arms} for a in MODES}
        months={m:{"n":len(b["grow"]),"loss_nats":{a:math.fsum(v) for a,v in b.items()}} for m,b in month_losses.items()}
        if old_max>1e-10:
            raise ValueError("main head failed parity with the independently implemented previous policy")
        out={"n":len(cases),"warm_n":len(warm),"initial":initial,"final":final,
             "loss_nats":totals,"paired_nats":contrasts,
             "paired_nats_per_1000":{a:{b:1000*v/len(cases) for b,v in d.items()} for a,d in contrasts.items()},
             "months":months,"growth":audit,"actions_at_half":actions,"main_parity":{
                 "prior_probability_sha256":old_hash.hexdigest(),"prior_loss_nats":math.fsum(old_loss),
                 "maximum_probability_difference":old_max}}
    return digest.hexdigest(),final,{"order":order,"operation_ns":clocks},out


def timings(passes,n):
    per_arm={}
    for a in MODES:
        data={}
        cells=[p["operation_ns"][a] for p in passes]
        for key,scale,out in (("commission_ns",1e9,"commission_s"),("forecast_ns",1000*n,"forecast_us"),
                              ("update_ns",1000*n,"update_us"),("total_ns",1000*n,"total_us")):
            values=[(v["forecast_ns"]+v["update_ns"] if key=="total_ns" else v[key])/scale for v in cells]
            data[out]={"median":statistics.median(values),"range":[min(values),max(values)]}
        per_arm[a]=data
    return {"summary":per_arm,"passes":passes}


def main():
    parser=argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--output-dir",type=Path,default=HERE)
    out=parser.parse_args().output_dir
    ledger_dir=out/"ledgers"
    ledger_dir.mkdir(exist_ok=True,parents=True)
    frozen=check_lock()
    result={"protocol_sha256":LOCK,"implementation_sha256":frozen,"streams":{}}
    clocks={"python":platform.python_version(),"numpy":np.__version__,"platform":platform.platform(),"streams":{}}
    historical=json.loads((SEVEN/"checks/all_bits_real.json").read_bytes())["streams"]
    for stream in STREAMS:
        with (COORD.parent/"pivot_20261024/TRAINING.lock").open("rb") as lock:
            fcntl.flock(lock,fcntl.LOCK_EX)
            prep_start=perf_counter_ns()
            dates,warm,cases,tree,shared=prepare(stream)
            prep_ns=perf_counter_ns()-prep_start
            routes=[i for i,n in enumerate(tree.nodes) if not isinstance(n,tuple)]
            priors,context=load_controls(stream,tree,cases)
            prior_timing=context.pop("timing")
            grid=feasible_inputs(tree)
            with tempfile.TemporaryDirectory(dir=ledger_dir) as stage:
                warmfile=Path(stage)/(stream+"_warm.csv.gz")
                witness_work,ranks,chosen,witness,old=warm_witness(dates,warm,routes,warmfile)
                primary=Path(stage)/(stream+".csv.gz")
                stack,txt=gzip_text(primary)
                with stack:
                    first,reference,elapsed,report=replay(routes,warm,cases,priors,0,csv.writer(txt,lineterminator="\n"),
                                                         old,witness,chosen)
                passes=[elapsed]
                for rep in (1,2):
                    h,metrics,t,_=replay(routes,warm,cases,priors,rep,witness=witness,selected=chosen)
                    if first!=h or metrics!=reference:
                        raise ValueError(f"nondeterministic forecasts or costs on {stream}")
                    passes.append(t)
                assert report["main_parity"]["prior_probability_sha256"]==historical[stream]["forecast_sha256"]
                for a in PRIOR_ARMS:
                    assert abs(report["loss_nats"][a]-context["loss_nats"][a])<1e-8
                report.update(ledger_sha256=sha(primary),warm_ledger_sha256=sha(warmfile),forecast_logit_sha256=first,
                              warm_screening=witness_work,warm_score_tables=ranks,shared_work=shared,
                              previous_controls=context,passes_with_identical_predictions_and_work=3,
                              route_grid_rank={a:check_rosters(grid,reference[a]["selected"]) for a in ("grow","fixed4")})
                primary.replace(ledger_dir/primary.name)
                warmfile.replace(ledger_dir/warmfile.name)
            cost=timings(passes,len(cases))
            cost.update(traced_warm_allocations=fit_memory(routes,warm),prior_control_timings=prior_timing,
                        shared_preparation_ns=prep_ns)
            result["streams"][stream]=report
            clocks["streams"][stream]=cost
        print(f"{stream}: {len(cases):,} forecasts per arm; three identical replays; {report['ledger_sha256']}",flush=True)
    assert frozen==check_lock()
    write_doc(out/"results.json",result)
    write_doc(out/"timing.json",clocks)


if __name__=="__main__":
    main()
