"""Five frozen control architectures, commissioned from this continuation's warm history."""
from collections import Counter
from functools import lru_cache
import hashlib
import importlib.util
from itertools import chain
import math
from pathlib import Path
import statistics
import struct
import sys
from time import perf_counter_ns


HERE=Path(__file__).resolve().parent
COORD=HERE.parents[1]
FTRL,TABLE,FULL,ADD,DENSE=("prior_ftrl","prior_table","prior_full_share","prior_additive4","prior_dense_common_clock")
ARMS=(FTRL,TABLE,FULL,ADD,DENSE)
LEVELS=("root","lag","lag_hour","hour","hour_work","lag_hour_work","lag_hour_work_quarter")
LEVEL_STARTS=(0,1,10,226,250,298,730,2458)


def _module(alias,path):
    spec=importlib.util.spec_from_file_location(alias,path)
    module=importlib.util.module_from_spec(spec)
    spec.loader.exec_module(module)
    return module


@lru_cache(maxsize=1)
def implementations():
    original=sys.path[:]
    try:
        sys.path.insert(0,str(COORD.parent/"continuation_20261120/application"))
        from benchmark import OnlineLogistic
        baselines=_module("r10_native_fixed_baselines",COORD/"round_07/evaluation/baselines.py")
        common=_module("r10_native_common_clock",COORD/"round_07/checks/common_clock.py")
        table=_module("r10_native_calendar_lag",COORD/"round_09/checks/table_model.py")
        return OnlineLogistic,table.CalendarLag,baselines.make_baseline,common.ShareEveryBlock
    finally:
        sys.path[:]=original


def ftrl_tags(bits):
    """Exact original eight location_tags keys from the corresponding binary calendar/lag features."""
    if len(bits)!=45:
        raise ValueError("FTRL requires the registered 45 predicates")
    hour=sum(bits[:23])
    month=1+sum(bits[23:34])
    working,saturday,sunday=map(int,bits[34:37])
    day=0 if working else 1 if saturday else 2 if sunday else 3
    lag=8 if bits[44] else sum(bits[37:44])
    return ((0,),(1,int(hour)),(2,int(month)),(3,day),(4,int(lag)),
            (5,int(hour),working),(6,int(hour),int(lag)),(7,int(month),int(lag)))


class TableVisits:
    """Keep table visit and cold-cell evidence entirely outside forecast/update timings."""
    def __init__(self):
        self.visits=[0]*2458
        self.unseen=[0]*2458
        self.reads=0
        self.rows=0

    def record(self,table,ticket):
        self.rows+=1
        self.reads+=ticket.reads
        for cell in ticket.cells:
            self.visits[cell]+=1
            prior=table.counts[2*cell]+table.counts[2*cell+1]
            self.unseen[cell]+=int(prior==0)

    def summarize(self):
        visits=sum(self.visits)
        assert visits==self.rows*7
        by_level={}
        for label,lo,hi in zip(LEVELS,LEVEL_STARTS[:-1],LEVEL_STARTS[1:],strict=True):
            total=sum(self.visits[lo:hi])
            cold=sum(self.unseen[lo:hi])
            assert total==self.rows
            by_level[label]={"visits":total,"hits":total-cold,"unseen":cold}
        return dict(forecast_calls=self.rows,update_calls=self.rows,physical_bit_reads=self.reads,
                    count_estimates=visits,positive_negative_counter_reads=2*visits,count_increments=visits,
                    posterior_mixes=8*self.rows,mixture_log_odds_updates=8*self.rows,cell_visits=visits,
                    prelabel_cell_hits=visits-sum(self.unseen),prelabel_unseen_cells=sum(self.unseen),
                    per_level=by_level,cell_visits_by_id=self.visits,prelabel_unseen_visits_by_id=self.unseen)


def _ftrl_work(model,n):
    k=len(model.state)
    return dict(forecast_calls=n,update_calls=n,forecast_tag_reads=8*n,update_tag_reads=8*n,
                ftrl_state_keys=k,state_array_bytes_lower_bound=24*k,
                state_scope="Three numeric values per key; excludes keys and Python container overhead.")


def _table_work(model,visits):
    v=visits.summarize()
    state=model.state()
    return {**v,**state,"state_array_bytes":state["allocated_numeric_bytes"]}


def _one_pass(tree,warm,cases,all_tags,order,prior):
    ftrl_type,table_type,make_baseline,dense_type=implementations()
    models={}
    costs={}
    warm_diag={}
    zero_table=TableVisits()
    deploy_table=TableVisits()
    warm_triples=[(b,x,y) for _,b,x,y in warm]
    for arm in order:
        c=Counter()
        start=perf_counter_ns()
        if arm==FTRL:
            model=ftrl_type()
        elif arm==TABLE:
            model=table_type()
        elif arm==DENSE:
            model=dense_type(tree,"dense_share")
        else:
            model=make_baseline("additive" if arm==ADD else "full_share",tree,warm_triples)
        c["construction_ns"]=perf_counter_ns()-start
        if arm in (FTRL,TABLE):
            observed=TableVisits() if arm==TABLE else None
            for (_,base,bits,y),keys in zip(warm,all_tags):
                if arm==FTRL:
                    t=perf_counter_ns()
                    p=model.forecast(keys)
                    c["warm_forecast_ns"]+=perf_counter_ns()-t
                    if p!=base:
                        raise ValueError("FTRL warm probability differs from the source clock")
                    t=perf_counter_ns()
                    model.update(keys,p,y)
                else:
                    t=perf_counter_ns()
                    _,ticket=model.forecast(bits)
                    c["warm_forecast_ns"]+=perf_counter_ns()-t
                    observed.record(model,ticket)
                    t=perf_counter_ns()
                    model.update(y,ticket)
                c["warm_update_ns"]+=perf_counter_ns()-t
            warm_diag[arm]=_ftrl_work(model,len(warm)) if arm==FTRL else _table_work(model,observed)
        c["commission_ns"]=c["construction_ns"]+c["warm_forecast_ns"]+c["warm_update_ns"]
        models[arm],costs[arm]=model,c
    def snapshot(visits,n,table_visits):
        return {FTRL:_ftrl_work(models[FTRL],n),TABLE:_table_work(models[TABLE],table_visits),
                FULL:models[FULL].accounting(visits),ADD:models[ADD].accounting(visits),
                DENSE:models[DENSE].accounting()}
    initial=snapshot({},0,zero_table)
    output=[] if prior is None else prior
    route_visits=Counter()
    for i,(_,base,bits,y,route,local) in enumerate(cases):
        route_visits[route]+=1
        if local!=route_visits[route]:
            raise ValueError("control inputs have an inconsistent local route clock")
        predictions={}
        tickets={}
        keys=all_tags[len(warm)+i]
        for arm in order:
            m=models[arm]
            if arm==FTRL:
                t=perf_counter_ns()
                p=m.forecast(keys)
                costs[arm]["forecast_ns"]+=perf_counter_ns()-t
                if p!=base:
                    raise ValueError("FTRL deployment probability differs from the source clock")
            elif arm==TABLE:
                t=perf_counter_ns()
                p,ticket=m.forecast(bits)
                costs[arm]["forecast_ns"]+=perf_counter_ns()-t
                deploy_table.record(m,ticket)
                tickets[arm]=ticket
            else:
                t=perf_counter_ns()
                p,ticket=m.forecast(base,bits)
                costs[arm]["forecast_ns"]+=perf_counter_ns()-t
                actual_route=ticket[0] if arm==FULL else ticket.route
                if actual_route!=route:
                    raise ValueError(f"{arm} disagrees with the warm router")
                tickets[arm]=ticket
            if not 0<p<1:
                raise ValueError(f"{arm} issued a non-interior probability")
            predictions[arm]=float(p)
        if prior is None:
            output.append({arm:predictions[arm] for arm in ARMS})
        elif predictions!=prior[i]:
            raise ValueError("rotated native forecasts differ")
        for arm in order:
            m=models[arm]
            if arm==FTRL:
                t=perf_counter_ns()
                m.update(keys,predictions[FTRL],y)
            elif arm==TABLE:
                t=perf_counter_ns()
                m.update(y,tickets[arm])
            elif arm==FULL:
                t=perf_counter_ns()
                m.native_update(base,y,tickets[arm])
            else:
                t=perf_counter_ns()
                m.update(base,bits,y,tickets[arm])
            costs[arm]["update_ns"]+=perf_counter_ns()-t
    final=snapshot(route_visits,len(cases),deploy_table)
    if models[FTRL].work!=8*(len(warm)+len(cases)):
        raise ValueError("FTRL work mismatch")
    warm_cells=warm_diag[TABLE]["cell_visits_by_id"]
    score_cells=final[TABLE]["cell_visits_by_id"]
    table=models[TABLE]
    if any(w+d!=table.counts[2*i]+table.counts[2*i+1] for i,(w,d) in enumerate(zip(warm_cells,score_cells,strict=True))):
        raise ValueError("table audit fails to conserve individual counter visits")
    return output,dict(initial=initial,final=final,warm=warm_diag),dict(order=list(order),operation_ns=costs)


def controls(tree,warm,cases,*,tags=None):
    """Return row probabilities, deterministic receipts, and three native timing passes.

    warm rows are (final_route, issued_base, bits, y); cases are
    (timestamp, issued_base, bits, y, final_route, one_based_route_visit).
    Optional original tags are in concatenated warm and deployment order.
    No source file is opened here.
    """
    if not cases:
        raise ValueError("control replay requires scored cases")
    all_tags=[ftrl_tags(x) for _,_,x,_ in warm]
    all_tags.extend(ftrl_tags(x) for _,_,x,_,_,_ in cases)
    if tags is not None:
        for expected,original in zip(all_tags,tags,strict=True):
            if expected!=tuple(map(tuple,original)):
                raise ValueError("original FTRL tags differ from the predicate encoding")
    issued=None
    expected=None
    timings=[]
    for rep in range(3):
        k=(2*rep)%len(ARMS)
        order=ARMS[k:]+ARMS[:k]
        issued,receipt,timing=_one_pass(tree,warm,cases,all_tags,order,issued)
        if expected is not None and receipt!=expected:
            raise RuntimeError("rotated native resource receipts differ")
        expected=receipt
        timings.append(timing)
    hashes={}
    totals={}
    summary={}
    for arm in ARMS:
        h=hashlib.sha256()
        for row in issued:
            h.update(struct.pack(">d",row[arm]))
        hashes[arm]=h.hexdigest()
        totals[arm]=math.fsum(-math.log(row[arm]) if c[3] else -math.log1p(-row[arm])
                              for c,row in zip(cases,issued,strict=True))
        cells=[p["operation_ns"][arm] for p in timings]
        samples={"commission_s":[v["commission_ns"]/1e9 for v in cells]}
        for phase in ("forecast","update","total"):
            samples[phase+"_us"]=[(v["forecast_ns"]+v["update_ns"] if phase=="total" else v[phase+"_ns"])/(1000*len(cases)) for v in cells]
        summary[arm]={key:{"median":statistics.median(x),"range":[min(x),max(x)]} for key,x in samples.items()}
    result=dict(n=len(cases),warm_n=len(warm),arm_order=list(ARMS),loss_nats=totals,
                issued_sha256_be_float64=hashes,identical_passes=3,**expected,
                table_cell_id_ranges={k:[i,j-1] for k,i,j in zip(LEVELS,LEVEL_STARTS[:-1],LEVEL_STARTS[1:],strict=True)},
                table_hits_definition="A reached cell's positive plus negative count was already nonzero before its label. Each phase gives per-cell visits and unseen visits. Hits equal their difference.",
                timing_scope="Table and FTRL warm commission includes initialization, measured native forecasts and updates; table hit accounting and the shared tag derivation are outside those numerical timings. Routed banks reuse the same newly fitted warm router; its fit is common upstream work.")
    return issued,result,dict(summary=summary,passes=timings)
