"""Independently replay route-local interaction tests, coefficients, costs and losses."""
import argparse
from collections import Counter, defaultdict
import csv
from dataclasses import dataclass
from datetime import datetime,timedelta,timezone
from decimal import Decimal,InvalidOperation
import gzip
import hashlib
import importlib.util
import itertools
import io
import json
import math
from pathlib import Path
import statistics
import sys
from zoneinfo import ZoneInfo

import numpy as np


HERE=Path(__file__).resolve().parent
COORD=HERE.parents[1]
ROOT=COORD.parents[1]
PREV=COORD/"round_08/evaluation"
sys.dont_write_bytecode=True
spec=importlib.util.spec_from_file_location("previous_pair_audit",PREV/"verify.py")
previous=importlib.util.module_from_spec(spec)
sys.modules[spec.name]=previous
spec.loader.exec_module(previous)
BLOCK=64
CAP=4
START=8
DISMISS=-math.log(16.)
PASS=math.log(10.)
OFFSETS=np.array([-2.,-1.,0.,1.,2.])
AXES=np.repeat(np.arange(4),[23,11,3,8])
PAIRS=list(itertools.combinations(range(45),2))
LEFT,RIGHT=np.array(PAIRS).T
ARMS=("raw64","raw_early","filtered64","filtered_early")
FIXED=("main","fixed4","full")


def exact_dictionary(grid,pairs=PAIRS,axes=AXES):
    """Check the Cartesian design and classify each binary product algebraically."""
    groups=[]
    varying=np.any(grid!=grid[0],axis=0)
    for axis in range(4):
        codes=np.unique(grid[:,axes==axis],axis=0)
        groups.append(len(codes))
        # The constant and these ordered thresholds (or day indicators) cover
        # every unary contrast on the retained coordinate values.
        unary=np.column_stack((np.ones(len(codes)),codes))
        assert np.linalg.matrix_rank(unary,tol=1e-10)==len(codes)
    assert len(np.unique(grid,axis=0))==len(grid)==math.prod(groups)
    ids=[k for k,(i,j) in enumerate(pairs) if axes[i]!=axes[j] and varying[i] and varying[j]]
    # If both factors vary independently, the product's four-cell difference
    # is (+1)-(-1)-(-1)+(+1)=4. Additive functions have difference zero.
    return ids,groups


@dataclass
class PathData:
    eta: np.ndarray
    main_eta: np.ndarray
    width: np.ndarray
    coefficients: np.ndarray
    slot: np.ndarray
    probe: np.ndarray
    age: np.ndarray
    log4: np.ndarray
    log5: np.ndarray
    shadow_p: np.ndarray
    early_check: np.ndarray
    dismissal: np.ndarray
    tested_at_64: np.ndarray
    admission: np.ndarray
    transitions: list
    selected: list
    final_weights: np.ndarray
    partial: int


def replay_route(base,features,y,warm_state,dictionary,early,pairs):
    """Forecast before consuming each label and let only a closing test move the cursor."""
    n=len(y)
    eta=np.empty(n);main_eta=np.empty(n);width=np.zeros(n,int)
    coef=np.full((n,CAP),np.nan)
    slot=np.full(n,-1,int);probe=slot.copy();age=np.zeros(n,int)
    log4=np.full(n,np.nan);log5=log4.copy();shadow_p=log4.copy()
    early_check=np.zeros(n,bool);dismissed=early_check.copy();tested=early_check.copy();admitted=early_check.copy()
    main,acc=warm_state[0].copy(),float(warm_state[1])
    served=[];w=np.empty(0)
    age_now=cursor=0
    active_scores=np.zeros(5)
    transitions=[]
    for i,(q,z,label) in enumerate(zip(base,features,y,strict=True)):
        k=len(served);width[i]=k
        coef[i,:k]=w
        raw=np.array([z[pairs[pid][0]]*z[pairs[pid][1]] for pid in served],dtype=np.int8)
        pred=math.log(q)-math.log1p(-q)+main[0]+float(main[1:]@z)
        main_eta[i]=pred
        if k:
            pred+=np.cumsum(raw*w)[-1]
        eta[i]=pred
        p=previous.sigmoid(pred)
        stopped=k>=min(len(dictionary),CAP)
        pid=None if stopped else dictionary[cursor]
        active=pid is not None and pid not in served
        if pid is not None:
            slot[i]=pid
            age[i]=age_now+1
        if active:
            probe[i]=pid
            a,b=pairs[pid]
            corrected=pred+OFFSETS*int(z[a]*z[b])
            alt_p=np.exp(-np.logaddexp(0.,-corrected))
            mass=np.exp(active_scores-active_scores.max())
            shadow_p[i]=float(mass@alt_p/mass.sum())
        residual=int(label)-p
        acc+=residual*residual
        step=.2*residual/math.sqrt(acc)
        main[0]+=step; main[1:]+=step*z
        w+=step*raw
        if pid is None:
            continue
        age_now+=1
        if active:
            sign=1-2*int(label)
            # The zero offset contributes a constant unit likelihood ratio.
            active_scores+=np.logaddexp(0.,sign*pred)-np.logaddexp(0.,sign*corrected)
            assert active_scores[2]==0.
            log4[i]=np.logaddexp.reduce(active_scores[[0,1,3,4]])-math.log(4.)
            log5[i]=np.logaddexp(0.,log4[i]+math.log(4.))-math.log(5.)
            if early and START<=age_now<BLOCK:
                early_check[i]=True
                dismissed[i]=log4[i]<=DISMISS
            if age_now==BLOCK:
                tested[i]=True
                if log5[i]>=PASS:
                    served.append(pid)
                    w=np.append(w,0.)
                    admitted[i]=True
        if age_now==BLOCK or dismissed[i]:
            transitions.append(dict(i=i,age=age_now,pid=pid,opened=i+1-age_now,review=bool(tested[i]),
                                    dismissed=bool(dismissed[i]),admitted=bool(admitted[i]),skip=not active))
            cursor=(cursor+1)%len(dictionary)
            age_now=0
            active_scores.fill(0.)
    return PathData(eta,main_eta,width,coef,slot,probe,age,log4,log5,shadow_p,early_check,dismissed,tested,admitted,
                    transitions,served,w.copy(),age_now)


def fixture():
    """Synthetic clock and likelihood checks, including a short exhausted dictionary."""
    rng=np.random.default_rng(991812)
    x=2*rng.integers(0,2,size=(300,4),dtype=np.int8)-1
    pairs=list(itertools.combinations(range(4),2))
    y=(x[:,0]*x[:,1]==1).astype(int)
    args=np.full(300,.5),x,y,(np.zeros(5),1.),[0],False,pairs
    fit=replay_route(*args)
    assert list(np.flatnonzero(fit.admission))==[63]
    assert fit.width[64]==1 and fit.coefficients[64,0]==0 and fit.coefficients[65,0]!=0
    assert np.all(fit.probe[64:]==-1)
    with_empty=replay_route(*args[:4],[],True,pairs)
    assert np.all(with_empty.probe==-1)
    # Alternating outcomes balance the likelihood for each fixed nonzero
    # offset, causing early rejection while the parent stays near one half.
    xx=np.ones((160,4),np.int8)
    yy=np.arange(160)%2
    null=replay_route(np.full(160,.5),xx,yy,(np.zeros(5),1e12),[0,1,2],True,pairs)
    assert null.dismissal.any() and not null.admission.any()
    assert np.all((null.age[null.dismissal]>=8)&(null.age[null.dismissal]<64))
    return True


def reconstruct(key,inputs=None):
    stamps,bases,features,y,cut,routes,warm,routers=previous.load(key) if inputs is None else inputs
    grid=previous.feasible_grid(routers)
    n=len(y)-cut
    eta={a:np.empty(n) for a in ARMS}
    visits=np.empty(n,int)
    ctx={}
    for node in sorted(grid):
        ix=np.flatnonzero(routes==node)
        wn=int((ix<cut).sum())
        warm_ix=ix[:wn];deployment=ix[wn:]
        local=deployment-cut
        visits[local]=np.arange(1,len(local)+1)
        warm_x=np.column_stack((np.ones(wn,np.int8),features[warm_ix]))
        warm_base=np.array([math.log(b)-math.log1p(-b) for b in bases[warm_ix]])
        _,warm_state=previous.train_rows(warm_base,warm_x,y[warm_ix])
        allowed,dims=exact_dictionary(grid[node])
        by_arm={}
        for a in ARMS:
            selected=allowed if a.startswith("filtered") else range(len(PAIRS))
            tr=replay_route(bases[deployment],features[deployment],y[deployment],warm_state,selected,a.endswith("early"),PAIRS)
            eta[a][local]=tr.eta
            by_arm[a]=tr
        ctx[node]=dict(indices=local,grid=grid[node],dims=dims,allowed=allowed,by_arm=by_arm,warm=wn)
    return dict(t=stamps[cut:],base=bases[cut:],X=features[cut:],y=y[cut:],cut=cut,routes=routes[cut:],
                visits=visits,eta=eta,ctx=ctx,warm=warm,routers=routers)


def seattle_inputs():
    root=HERE/"new_source"
    lock=json.loads((root/"source_lock.json").read_text())
    receipt=json.loads((root/"source_receipt.json").read_text())
    assert datetime.fromisoformat(receipt["first_acquired_utc"])>datetime.fromisoformat(lock["locked_utc"])
    assert previous.audit.digest(root/"source_lock.json")==receipt["source_lock_sha256"]
    for path,h in lock["sha256"].items():
        assert previous.audit.digest(ROOT/path)==h,path
    blob=(root/receipt["preserved_file"]).read_bytes()
    assert hashlib.sha256(blob).hexdigest()==receipt["gzip_sha256"] and len(blob)==receipt["gzip_bytes"]
    data=gzip.decompress(blob)
    assert hashlib.sha256(data).hexdigest()==receipt["raw_response_sha256"] and len(data)==receipt["raw_response_bytes"]
    by_wall=defaultdict(set)
    source_rows=0
    reader=csv.DictReader(io.StringIO(data.decode("utf-8-sig")))
    fields=("date","fremont_bridge","fremont_bridge_nb","fremont_bridge_sb")
    assert tuple(reader.fieldnames)==fields
    for row in reader:
        t=datetime.fromisoformat(row["date"])
        assert not any((t.minute,t.second,t.microsecond,t.tzinfo))
        by_wall[t].add(tuple(row[c] for c in fields[1:]))
        source_rows+=1
    assert 0<source_rows<100000
    def integer(s):
        try: d=Decimal(s)
        except (ValueError,InvalidOperation): return None
        return int(d) if d.is_finite() and d>=0 and d==d.to_integral_value() else None
    begin,cut_time,end=datetime(2017,1,1),datetime(2019,1,1),datetime(2021,1,1)
    la=ZoneInfo("America/Los_Angeles")
    valid={}
    local={}
    hour=timedelta(hours=1)
    tally=defaultdict(Counter)
    for i in range((end-begin)//hour):
        wall=begin+i*hour
        phase=tally["warm" if wall<cut_time else "scored"]
        phase["wall_hours"]+=1
        candidates={wall.replace(tzinfo=la,fold=fold).astimezone(timezone.utc) for fold in (0,1)}
        candidates={u for u in candidates if u.astimezone(la).replace(tzinfo=None)==wall}
        if len(candidates)!=1:
            phase["ambiguous" if candidates else "nonexistent"]+=1
            continue
        records=by_wall.get(wall,set())
        if len(records)!=1:
            phase["conflicting" if records else "absent"]+=1
            continue
        total,nb,sb=map(integer,next(iter(records)))
        if total is None or (nb is not None and sb is not None and nb+sb!=total):
            phase["invalid_total_or_side_sum"]+=1
            continue
        utc=candidates.pop()
        valid[utc]=total;local[utc]=utc.astimezone(la)
    assert all(begin<=t<end for t in by_wall)
    stamps=[];bits=[];labels=[]
    for u in sorted(valid):
        t=local[u]
        phase=tally["warm" if t.replace(tzinfo=None)<cut_time else "scored"]
        phase["n"]+=1
        prev=valid.get(u-hour)
        phase["missing_lag"]+=int(prev is None)
        wk=t.weekday()<5
        lag=[prev is not None and prev>=edge for edge in (25,50,100,150,200,300,450)]
        bits.append([t.hour>=j for j in range(1,24)]+[t.month>=j for j in range(2,13)]
                    +[wk,t.weekday()==5,t.weekday()==6]+lag+[prev is None])
        stamps.append(t);labels.append(int(valid[u]>=100))
        phase["positive"]+=labels[-1]
    cut=tally["warm"]["n"];bits=np.asarray(bits,bool);y=np.asarray(labels)
    assert cut>0 and len(y)>cut
    bases,_,_=previous.audit.direct_ftrl(stamps,bits,y,cut)
    logits=np.log(bases)-np.log1p(-bases)
    coarse,contexts,warm,relative=previous.audit.partition(bits,logits,y,cut,bases)
    routers={}
    def route(b):
        node=0
        while node in routers:
            column,left=routers[node]
            node=left+int(b[column])
        return node
    for ev in warm["route_splits"]:
        node=route(bits[ev["sample"]-1]);routers[node]=(ev["feature"],2*len(routers)+1)
    routed=np.array([route(b) for b in bits])
    return (stamps,bases,bits.astype(np.int8)*2-1,y,cut,routed,warm,routers),dict(
           source_sha256=receipt["raw_response_sha256"],source_rows=source_rows,coverage=dict(tally)),(coarse,contexts,relative)


def seattle_controls(inputs,banks):
    stamps,bases,z,y,cut,routes,warm,_=inputs
    coarse,contexts,relative=banks
    bit=z>0
    offsets=np.array([math.log(b)-math.log1p(-b) for b in bases])
    n=len(y)-cut
    losses={k:np.empty(n) for k in (*FIXED,"prior_full_share","prior_dense_common_clock")}
    seed_ids={}
    prior7_path=COORD/"round_07/evaluation/verify.py"
    loader=importlib.util.spec_from_file_location("previous_adaptive_audit",prior7_path)
    seven=importlib.util.module_from_spec(loader);sys.modules[loader.name]=seven;loader.loader.exec_module(seven)
    losses["prior_additive4"],_,routed=seven.additive(bit,bases,y,cut,warm)
    assert np.array_equal(routed,routes[cut:])
    losses["prior_ftrl"]=-coarse[cut:,2]
    for node,context in contexts.items():
        _,future,center,seeds,rank,relative_seed=context
        all_ix=np.flatnonzero(routes==node);wn=int((all_ix<cut).sum());local=future-cut
        x=np.column_stack((np.ones(len(all_ix),np.int8),z[all_ix]))
        products=z[all_ix][:,LEFT]*z[all_ix][:,RIGHT]
        main,_=previous.train_rows(offsets[all_ix],x,y[all_ix])
        ranks=previous.screening(main[:wn],y[all_ix[:wn]],products[:wn])
        ids=sorted(sorted(range(len(PAIRS)),key=lambda i:(-round(float(ranks[i]),12),i))[:4])
        seed_ids[str(node)]=[list(PAIRS[i]) for i in ids]
        for a in FIXED:
            if a=="main": eta=main
            else:
                design=np.column_stack((x,products if a=="full" else products[:,ids]))
                eta,_=previous.train_rows(offsets[all_ix],design,y[all_ix])
            losses[a][local]=np.logaddexp(0,(1-2*y[future])*eta[wn:])
        trace=seven.Trace.empty(n)
        seven.fixed("full_share",trace,cut,node,context,bit,coarse)
        losses["prior_full_share"][local]=trace.losses[local]
        resident=rank[:3];sides={j:seeds[j].copy() for j in resident}
        origin={j:(relative_seed[j],0) for j in resident}
        incumbent=previous.audit.maths.loss_path(coarse[future],center)
        mix=previous.audit.choice_prior(3)
        for start in range(0,len(future),64):
            indices=future[start:start+64]
            comps=[]
            for j in resident:
                loss,sides[j]=previous.audit.candidate_path(j,indices,bit,coarse,sides[j])
                comps.append(loss)
            deployed,mix=previous.audit.mixture(np.column_stack((incumbent[start:start+64],*comps)),mix)
            losses["prior_dense_common_clock"][indices-cut]=deployed
            if len(indices)<64: continue
            probe=(start//64)%45
            if probe not in resident:
                cold,trained=previous.audit.candidate_path(probe,indices,bit,coarse,np.zeros((2,5)))
                sums=np.array([math.fsum(v) for v in comps])
                worst=int(np.flatnonzero(sums>=sums.max()-1e-12)[0])
                if max(sums)-math.fsum(cold)>=math.log(10) and sum(sums.max()-sums<1e-8)>1:
                    worst=seven.resolve_weakest(resident,future,start,origin,bit,relative,bases,y)
                if sums[worst]-math.fsum(cold)>=math.log(10):
                    resident[worst]=probe
                    sides[probe]=trained;origin[probe]=(np.zeros((2,5)),start)
            mix=seven.apply_share(mix,3)
    return losses,seed_ids


def close(x,y,atol=2e-8):
    if not (math.isfinite(x) and math.isfinite(y)) or abs(x-y)>atol:
        raise ValueError(f"{x} differs from {y} by {abs(x-y)}, tolerance {atol}")


def many(text,kind=float):
    return [kind(v) for v in text.split(",")] if text else []


def core_work(r,a):
    n=len(r["y"])
    shape={k:np.zeros(n,int) for k in ("served_pair_products","shadow_pair_products","probe_blocks_started","stop_checks",
                "reviews","admissions","abandoned","closed_tests","skipped_resident_visits","skipped_resident_blocks",
                "stopped_capacity_visits","evidence_resets","schedule_membership_comparisons",
                "admission_old_coefficient_copies","admission_old_index_copies","partial_window_visits")}
    shape["distinct_started_ids"]=np.full(n,-1,int)
    shape["distinct_completed_ids"]=np.full(n,-1,int)
    partial=0
    peak=dictionary_bytes=memory=0
    byte_changes=Counter()
    initial_resets=0
    new_probes={}
    for node,c in r["ctx"].items():
        d=c["by_arm"][a];idx=c["indices"]
        allowed=c["allowed"] if a.startswith("filtered") else range(len(PAIRS))
        explicit_bytes=len(allowed)*2*np.dtype(np.intp).itemsize if a.startswith("filtered") else 0
        dictionary_bytes+=explicit_bytes
        start_probe=bool(allowed)
        initial_resets+=int(start_probe)
        room=(47+5*int(start_probe))*8+explicit_bytes
        memory+=room
        tested=d.probe>=0
        served=d.width
        stopped=d.slot<0
        starts=d.age==1
        skipped=(d.slot>=0)&~tested
        shape["served_pair_products"][idx]=served
        shape["shadow_pair_products"][idx]=tested
        shape["stop_checks"][idx]=d.early_check
        shape["reviews"][idx]=d.tested_at_64
        shape["admissions"][idx]=d.admission
        shape["abandoned"][idx]=d.dismissal
        shape["closed_tests"][idx]=d.dismissal|d.tested_at_64
        shape["stopped_capacity_visits"][idx]=stopped
        shape["skipped_resident_visits"][idx]=skipped
        shape["skipped_resident_blocks"][idx]=skipped&starts
        shape["probe_blocks_started"][idx]=tested&starts
        shape["distinct_started_ids"][idx[tested&starts]]=d.probe[tested&starts]
        shape["distinct_completed_ids"][idx[d.dismissal|d.tested_at_64]]=d.probe[d.dismissal|d.tested_at_64]
        shape["admission_old_coefficient_copies"][idx]=served*d.admission
        shape["admission_old_index_copies"][idx]=2*served*d.admission
        cursor=0
        new_probe=start_probe
        for window in d.transitions:
            j=window["i"];size_after=int(served[j])+int(d.admission[j])
            cursor=(cursor+1)%len(allowed)
            after_slot=allowed[cursor]
            roster=d.selected[:size_after]
            capacity=min(len(allowed),CAP)
            comparisons=0 if size_after>=capacity else (roster.index(after_slot)+1 if after_slot in roster else size_after)
            shape["schedule_membership_comparisons"][idx[j]]=comparisons
            next_probe=after_slot not in roster and size_after<capacity
            shape["evidence_resets"][idx[j]]=int(next_probe)
            byte_changes[idx[j]]+=8*(3*int(d.admission[j])+5*(int(next_probe)-int(new_probe)))
            new_probe=next_probe
        new_probes[str(node)]=new_probe
        if d.partial and (d.probe[-1]>=0):
            partial+=1
            shape["partial_window_visits"][idx[-d.partial:]]=1
    peak=memory
    initial_bytes=memory
    for j in sorted(byte_changes):
        memory+=byte_changes[j]
        peak=max(peak,memory)
    ones=np.ones(n,int)
    shape.update(forecast_calls=ones,update_calls=ones,issued_predictions=ones,
                 served_pair_coefficient_updates=shape["served_pair_products"],shadow_component_forecasts=5*shape["shadow_pair_products"],
                 shadow_evidence_updates=5*shape["shadow_pair_products"],shadow_mixture_terms=5*shape["shadow_pair_products"],
                 evidence_reset_writes=5*shape["evidence_resets"], review_logsumexp_terms=5*shape["reviews"],
                 served_product_operand_reads=2*shape["served_pair_products"],shadow_product_operand_reads=2*shape["shadow_pair_products"],
                 forecast_bit_reads=45*ones,validation_bit_reads=45*ones,main_slope_updates=45*ones,
                 intercept_updates=ones,accumulator_updates=ones)
    return shape,dict(initial_bytes=initial_bytes,final_bytes=memory,peak_bytes=peak,initial_resets=initial_resets,
                      dictionary_bytes=dictionary_bytes,partial_windows=partial,terminal_prepared_by_route=new_probes)


def read_ledger(path,r,old_path=None):
    n=len(r["y"])
    data={k:np.empty(n) for k in ARMS}
    eta={k:np.empty(n) for k in ARMS}
    errors=dict.fromkeys(ARMS,0.);bf_error=0.
    with gzip.open(path,"rt",newline="") as f:
        reader=csv.DictReader(f)
        names=[k[2:] for k in reader.fieldnames if k.startswith("p_")]
        assert all(a in names for a in (*ARMS,*FIXED))
        for a in names:
            data.setdefault(a,np.empty(n))
            if "eta_"+a in reader.fieldnames: eta.setdefault(a,np.empty(n))
        oldfile=gzip.open(old_path,"rt",newline="") if old_path else None
        try:
            old=csv.DictReader(oldfile) if oldfile else None
            for i,row in zip(range(n),reader,strict=True):
                route=int(r["routes"][i]); j=r["visits"][i]-1
                assert (int(row["sample"]),row["timestamp"],int(row["y"]),int(row["route"]),int(row["local_visit"]))==(
                    r["cut"]+i+1,r["t"][i].isoformat(),r["y"][i],route,j+1)
                close(float(row["base"]),r["base"][i],1e-15)
                for a in names:
                    data[a][i]=float(row["p_"+a])
                    if a in eta: eta[a][i]=float(row["eta_"+a])
                if old is not None:
                    ref=next(old)
                    assert all(ref[k]==row[k] for k in ("sample","timestamp","y","route","local_visit"))
                    for a in names:
                        if a.startswith("prior_") or a in FIXED:
                            assert row["p_"+a]==ref["p_"+a],(path.name,i+1,a)
                        if a in FIXED:
                            assert row["eta_"+a]==ref["eta_"+a]
                    assert row["p_raw64"]==ref["p_grow"] and row["eta_raw64"]==ref["eta_grow"]
                for a in ARMS:
                    tr=r["ctx"][route]["by_arm"][a]
                    issued=r["eta"][a][i]
                    errors[a]=max(errors[a],abs(issued-eta[a][i]))
                    close(issued,eta[a][i],1e-9)
                    close(previous.sigmoid(issued),data[a][i],1e-10)
                    app=lambda k:row[a+"_"+k]
                    present=tr.probe[j]>=0
                    assert app("candidate")==(str(tr.probe[j]) if present else "")
                    k=tr.width[j]
                    assert many(app("served"),int)==tr.selected[:k]
                    assert np.allclose(many(app("weights")),tr.coefficients[j,:k],atol=1e-10,rtol=0)
                    out=k+int(tr.admission[j])
                    after=tr.coefficients[j+1,:out] if j+1<len(tr.width) else tr.final_weights
                    assert np.allclose(many(app("after_weights")),after,atol=1e-10,rtol=0)
                    assert int(app("age"))==(tr.age[j] if present else 0)
                    end="early" if tr.dismissal[j] else "admit" if tr.admission[j] else "reject" if tr.tested_at_64[j] else ""
                    assert app("exit")==end,(path.name,a,i+1,end,app("exit"))
                    value=app("exit_log_evidence")
                    if end:
                        bf=tr.log4[j] if end=="early" else tr.log5[j]
                        bf_error=max(bf_error,abs(float(value)-bf));close(float(value),bf,2e-9)
                    else:
                        assert value==""
            if old is not None: assert next(old,None) is None
        finally:
            if oldfile: oldfile.close()
    scores={a:np.logaddexp(0,(1-2*r["y"])*eta[a]) if a in eta else np.where(
               r["y"],-np.log(p),-np.log1p(-p)) for a,p in data.items()}
    return data,eta,scores,errors,bf_error


def subset(actual,expected):
    for k,v in expected.items():
        assert actual[k]==v,(k,actual[k],v)


def geometry(report,r):
    digest=hashlib.sha256()
    d=report["dictionary"]
    realized=Counter()
    rank_counts=Counter()
    assert d["router_splits"]=={str(k):list(v) for k,v in r["routers"].items()}
    depth={0:0}
    for node,(_,child) in sorted(r["routers"].items()):
        depth[child]=depth[child+1]=depth[node]+1
    descents=0
    for node,c in r["ctx"].items():
        label=str(node); ids=c["allowed"];coords=[list(PAIRS[i]) for i in ids]
        allowed=set(ids);levels=c["dims"];g=c["grid"];nr=len(g);rank=1+sum(x-1 for x in levels)
        descents+=depth[node]*nr
        cert=d["routes"][label]
        assert coords==report["allowed_pairs"][label]
        digest.update(f"{node} {len(coords)}\n".encode());digest.update(np.asarray(coords,dtype=">i8").tobytes())
        subset(cert,dict(grid_states=nr,hour_month_day_lag_levels=levels,main_rank_numeric=rank,
                         main_rank_exact=rank,retained=len(ids),redundant=990-len(ids),
                         ambiguous=0,numeric_exact_disagreements=0,rank_cutoff_ambiguous=False))
        assert len(cert["classifications"])==990
        for i,(pid,kept,ambiguous,resid,exact) in enumerate(cert["classifications"]):
            assert pid==i and kept==(i in allowed)==(resid>1e-8)
            assert not ambiguous and exact==4*int(kept)
        charges=dict(routed_grid_states=nr,signed_grid_coordinates=45*nr,main_design_entries=46*nr,
                float_svd_matrices=1,float_svd_rows=nr,float_svd_columns=46,float_projection_blocks=21,
                pair_columns=990,pair_products=nr*990,product_operand_reads=2*nr*990,
                float_projection_inner_product_terms=2*nr*rank*990,float_max_residual_entries=nr*990,
                exact_factor_basis_rank_checks=4,exact_anchor_combinations=nr*990,
                exact_unary_anchor_lookups=4*nr*990,exact_redundancies_certified=990-len(ids),
                retained_id_bytes=len(ids)*16)
        assert charges==cert["logical_work"]
        realized.update(charges)
        index_labels=["intercept",*(f"z{i}" for i in range(45))]
        for arm in (*ARMS,"fixed4"):
            states=report["route_grid_rank"][arm]["routes"][label]
            chosen=([PAIRS.index(tuple(v)) for v in report["final"]["fixed4"]["selected"][label]]
                    if arm=="fixed4" else c["by_arm"][arm].selected)
            dims=previous.parity_dimensions(g,PAIRS,chosen)
            dim=sum(v["independent"] for v in dims);rank_counts[arm]+=dim
            subset(states,dict(main_rank=rank,grid_rows=nr,final_rank=rank+dim,independent_directions_added=dim))
            table={k:v for k,v in zip(index_labels,[np.ones(nr,int),*g.T],strict=True)}
            for pid,entry,observed in zip(chosen,dims,states["terms"],strict=True):
                i,j=PAIRS[pid]
                subset(observed,dict(pair=[i,j],rank_before=entry["before"],rank_after=entry["after"],
                                     independent=entry["independent"]))
                col=g[:,i]*g[:,j]
                if not entry["independent"]:
                    ident=observed["identity"]
                    lhs=col.astype(np.int64)*ident["denominator"]
                    rhs=sum(table[k].astype(np.int64)*v for k,v in ident["numerators"].items())
                    assert np.array_equal(lhs,rhs)
                table[f"z{i}*z{j}"]=col
    realized.update(grid_states_enumerated=7776,grid_router_predicate_decisions=descents,
                    grid_signed_predicates_materialized=7776*45,all_route_candidate_classifications=990*len(r["ctx"]))
    assert realized==d["work"] and digest.hexdigest()==d["retained_ids_sha256"]
    for arm,rank in rank_counts.items(): assert rank==report["route_grid_rank"][arm]["independent_directions_added"]
    return dict(grid_classifications=990*len(r["ctx"]),retained_id_bytes=realized["retained_id_bytes"],
                dictionary_sha256=digest.hexdigest(),additional_ranks=dict(rank_counts))


def policy_checks(report,r,a):
    charge,memory=core_work(r,a)
    sums={k:int(np.sum(v)) for k,v in charge.items() if not k.startswith("distinct_")}
    meta=report["policies"][a];ending=report["final"][a];opening=report["initial"][a]
    sums["evidence_resets"]+=memory["initial_resets"];sums["evidence_reset_writes"]+=5*memory["initial_resets"]
    sums.update(stop_logsumexp_terms=4*sums["stop_checks"],terminal_rejections=sums["reviews"]-sums["admissions"],
                diagnostic_e4_terms=4*sums["reviews"],diagnostic_e5_terms=5*sums["abandoned"],
                duration_full_visits=64*sums["reviews"],slot_advances=0,duration_abandoned_visits=0)
    exits=[];starts=set();completed=set();unused=0
    influences=Counter();work=Counter()
    events={(int(e["route"]),e["pair_id"]):e for e in meta["admissions"]}
    for node,c in r["ctx"].items():
        tr=c["by_arm"][a];idx=c["indices"];n=len(idx);label=str(node)
        roster=tr.selected; unused+=CAP-len(roster)
        dictionary=c["allowed"] if a.startswith("filtered") else range(len(PAIRS))
        eof=tr.partial
        assert opening["eligible_pair_counts"][label]==ending["eligible_pair_counts"][label]==len(dictionary)
        assert opening["selected"][label]==[] and ending["selected"][label]==[list(PAIRS[i]) for i in roster]
        assert opening["route_visits"][label]==0 and ending["route_visits"][label]==n
        assert opening["partial_windows"][label] is None
        assert bool(ending["partial_windows"][label])==bool(eof)
        phase=meta["routes"][label]
        if eof: assert phase["terminal_window"]==ending["partial_windows"][label]
        stop=len(roster)>=min(CAP,len(dictionary))
        slot=None if stop else dictionary[len(tr.transitions)%len(dictionary)]
        probe=slot if slot is not None and slot not in roster else None
        window=phase["terminal_window"]
        subset(window,dict(kind="stopped" if stop else "probe" if probe is not None else "resident_skip",
                          age=eof,slot=list(PAIRS[slot]) if slot is not None else None,
                          candidate_pair=list(PAIRS[probe]) if probe is not None else None,route_visit=n))
        if probe is not None:
            close(window["log_e4"],tr.log4[-1] if eof else 0.,2e-9)
            close(window["log_e5"],tr.log5[-1] if eof else 0.,2e-9)
        else: assert window["log_e4"] is window["log_e5"] is None
        sums["slot_advances"]+=len(tr.transitions)
        sums["duration_abandoned_visits"]+=int(tr.age[tr.dismissal].sum())
        started=set(tr.probe[(tr.probe>=0)&(tr.age==1)]);closed=set(tr.probe[tr.dismissal|tr.tested_at_64])
        starts.update(started);completed.update(closed)
        def where(j):
            i=int(idx[j])
            return dict(timestamp=r["t"][i].isoformat(),case=i+1,route=int(node),local_visit=int(j)+1)
        for transition in tr.transitions:
            if transition["skip"]:continue
            j=transition["i"]
            exits.append((int(idx[j]),where(j),transition,tr.log4[j],tr.log5[j]))
        q=dict(visits=n,probe_visits=int((tr.probe>=0).sum()),started_tests=int(((tr.probe>=0)&(tr.age==1)).sum()),
               stop_checks=int(tr.early_check.sum()),served_products=int(tr.width.sum()),
               visits_with_served_pairs=int((tr.width>0).sum()),early=int(tr.dismissal.sum()),
               reject=int((tr.tested_at_64&~tr.admission).sum()),admit=int(tr.admission.sum()))
        for k,v in q.items():assert phase.get(k,0)==v,(a,node,k)
        work.update(q);closed_n=q["early"]+q["admit"]+q["reject"]
        subset(phase,dict(completed_tests=closed_n,distinct_started=len(started),distinct_completed=len(closed),
                          open_probes=int(probe is not None and eof>0),
                          unfinished_observed_visits=eof if probe is not None else 0))
        for pos,(pid,j0) in enumerate(zip(roster,np.flatnonzero(tr.admission),strict=True)):
            event=events.pop((node,pid));subset(event,where(j0))
            subset(event,dict(pair=list(PAIRS[pid]),subsequent_visits=n-int(j0)-1));close(event["log_e5"],tr.log5[j0],2e-9)
            first={k:None for k in ("first_served","first_update","first_exact_influence","first_material_influence")}
            diffs=[]
            for j in range(j0+1,n):
                i=idx[j];k=tr.width[j]
                wg=tr.coefficients[j,:k]
                signed=[r["X"][i,PAIRS[item][0]]*r["X"][i,PAIRS[item][1]] for item in roster[:k]]
                ablated=tr.main_eta[j]+sum((w*z for at,(w,z) in enumerate(zip(wg,signed,strict=True)) if at!=pos),0.)
                delta=previous.sigmoid(tr.eta[j])-previous.sigmoid(ablated)
                w=wg[pos]
                after=tr.coefficients[j+1,pos] if j+1<n else tr.final_weights[pos]
                diffs.append(np.logaddexp(0,(1-2*r["y"][i])*tr.eta[j])-np.logaddexp(0,(1-2*r["y"][i])*ablated))
                if first["first_served"] is None:
                    assert w==delta==0.;first["first_served"]=where(j)
                if first["first_update"] is None and after!=w: first["first_update"]={**where(j),"before":w,"after":after}
                for key,yes in (("first_exact_influence",delta!=0.),("first_material_influence",abs(delta)>=1e-12)):
                    if first[key] is None and yes: first[key]={**where(j),"delta_probability":delta,"coefficient":w}
            total=math.fsum(diffs);close(total,event["same_state_ablated_loss_difference_nats"],1e-8)
            for key,val in first.items():
                if val is None: assert event[key] is None
                else:
                    for k,v in val.items():
                        if isinstance(v,(float,np.floating)): close(v,event[key][k],1e-10)
                        else: assert event[key][k]==v,(a,node,pid,key,k)
            influences["no_later_material_influence"]+=first["first_material_influence"] is None
            influences["positive_ablation_loss"]+=total>0.
    assert not events
    for key,val in work.items(): assert meta["work"].get(key,0)==val
    subset(meta,dict(**influences,unused_slots=unused,completed_tests=len(exits),
                     distinct_started_anywhere=len(starts),distinct_completed_anywhere=len(completed)))
    if exits: close(meta["early_abandon_fraction"],sums["abandoned"]/len(exits))
    else: assert meta["early_abandon_fraction"] is None
    for (_,location,tr,e4,e5),actual in zip(sorted(exits),meta["tests"],strict=True):
        subset(actual,dict(**location,pair_id=tr["pid"],age=tr["age"],start_local_visit=tr["opened"]+1,
                           status="early" if tr["dismissed"] else "admit" if tr["admitted"] else "reject"))
        close(e4,actual["log_e4"],2e-9);close(e5,actual["log_e5"],2e-9)
    nr=len(r["ctx"]);expected_new=set()
    for k,v in sums.items():
        if k=="partial_window_visits":continue
        assert k in ending and ending[k]==v,(a,k,v,ending.get(k))
        assert opening[k]==(memory["initial_resets"] if k=="evidence_resets" else
                            5*memory["initial_resets"] if k=="evidence_reset_writes" else 0),(a,k)
        expected_new.add(k)
    for e,b,g,params in ((ending,memory["final_bytes"],memory["peak_bytes"],46*nr+sums["admissions"]),
                         (opening,memory["initial_bytes"],memory["initial_bytes"],46*nr)):
        subset(e,dict(state_array_bytes=b,peak_state_array_bytes=g,parameter_count=params,width=45,block=64,
                      dictionary_id_bytes=memory["dictionary_bytes"],mode="early" if a.endswith("early") else "fixed64"))
        structural={"state_array_bytes","peak_state_array_bytes","parameter_count","width","block","dictionary_id_bytes","mode",
                    "warm","partial_windows","route_visits","selected","eligible_pair_counts"}
        assert set(e)==expected_new|structural,(set(e)-expected_new-structural)
    return dict(tests=len(exits),early=sums["abandoned"],admissions=sums["admissions"],unused_slots=unused,
                distinct_completed=len(completed),probe_visits=sums["shadow_pair_products"],stop_checks=sums["stop_checks"],
                served_products=sums["served_pair_products"],peak_state_bytes=memory["peak_bytes"],
                no_later_material_influence=influences["no_later_material_influence"],
                positive_same_state_ablation_loss=influences["positive_ablation_loss"])


def warm_witness(report,path,inputs):
    stamps,q,x,y,cut,routes,*_=inputs
    r=dict(cut=cut,pairs=PAIRS,stamps=stamps,warm_routes=routes[:cut],warm_y=y[:cut],warm_q=q[:cut],
           warm_x=x[:cut],warm_main=np.empty(cut),contexts={})
    for node in np.unique(routes[:cut]):
        ix=np.flatnonzero(routes[:cut]==node)
        design=np.column_stack((np.ones(len(ix),np.int8),x[ix]))
        eta,_=previous.train_rows(np.array([math.log(b)-math.log1p(-b) for b in q[ix]]),design,y[ix])
        r["warm_main"][ix]=eta
        scores=previous.screening(eta,y[ix],x[ix][:,LEFT]*x[ix][:,RIGHT])
        fixed=sorted(report["warm_pair_scores"][str(node)]["pair_ids_by_rank"][:4])
        assert [list(PAIRS[j]) for j in fixed]==report["final"]["fixed4"]["selected"][str(node)]
        r["contexts"][node]=dict(training=len(ix),scores=scores,fixed=fixed)
    return previous.check_warm({**report,"warm_score_tables":report["warm_pair_scores"]},path,r)


def fixed_resources(report,r):
    cut=r["cut"];n=len(r["y"]);nr=len(r["ctx"])
    for a in (*ARMS,*FIXED):
        k={"fixed4":4,"full":990}.get(a,0)
        before=report["initial"][a];now=report["final"][a]
        warm=dict(fit_visits=cut,fit_main_bit_reads=45*cut,fit_pair_products=k*cut,fit_predictions=cut,
                  fit_main_slope_updates=45*cut,fit_bias_updates=cut,fit_accumulator_updates=cut,
                  fit_pair_coefficient_updates=k*cut)
        if a=="fixed4":
            warm.update(selection_visits=cut,selection_main_bit_reads=45*cut,selection_parent_predictions=cut,
                        selection_main_slope_updates=45*cut,selection_bias_updates=cut,selection_accumulator_updates=cut,
                        selection_pair_products=990*cut,selection_product_operand_reads=2*990*cut,
                        selection_offset_likelihoods_evaluated=5*cut,selection_pair_offset_evidence_additions=5*990*cut,
                        selection_ranked_pairs=990*nr,selection_evidence_and_id_bytes=8*(2*990+5*990*nr),
                        selection_backbone_bytes=8*47*nr,buffered_warm_rows=cut)
            assert before["warm"]["buffered_warm_feature_bytes"] in (45*cut,45*cut*8)
        assert before["warm"]==now["warm"];subset(now["warm"],warm)
        if a in ARMS: continue
        served={str(node):([list(pair) for pair in PAIRS] if k==990 else
                           [list(PAIRS[j]) for j in sorted(report["warm_pair_scores"][str(node)]["pair_ids_by_rank"][:4])]
                           if k==4 else []) for node in r["ctx"]}
        for snap,visits in ((before,0),(now,n)):
            size=8*nr*(47+3*k)
            subset(snap,dict(parameter_count=(46+k)*nr,selected=served,state_array_bytes=size,peak_state_array_bytes=size))
            counts=dict(forecast_calls=visits,update_calls=visits,served_pair_products=k*visits,
                        issued_predictions=visits,forecast_bit_reads=45*visits,validation_bit_reads=45*visits,
                        main_slope_updates=45*visits,served_pair_coefficient_updates=k*visits,
                        accumulator_updates=visits,intercept_updates=visits,served_product_operand_reads=2*k*visits)
            assert all(val==counts.get(key,0) for key,val in snap.items()
                       if isinstance(val,int) and key not in {"width","block","parameter_count","state_array_bytes","peak_state_array_bytes"})


def compare_timing(timing,report):
    rec=timing["passes"];n=report["n"];arms=(*ARMS,*FIXED)
    assert len(rec)==report["identical_passes"]==3
    assert timing["shared_input_preparation_ns"]>0
    for i,row in enumerate(rec):
        assert row["order"]==list(arms[2*i:]+arms[:2*i])
    for arm in arms:
        for label,cols,denom in (("commission_s",("commission_ns",),1e9),
                                  ("forecast_us",("forecast_ns",),1000*n),("update_us",("update_ns",),1000*n),
                                  ("total_us",("forecast_ns","update_ns"),1000*n)):
            t=[sum(entry["operation_ns"][arm][k] for k in cols) for entry in rec]
            assert min(t)>0
            close(statistics.median(t)/denom,timing["summary"][arm][label],1e-9)
    build=timing["filter_construction"]
    assert build["construction_ns"]>0 and build["traced_commissioning_peak_extra_bytes"]>0
    assert build["retained_numeric_id_bytes"]==report["dictionary"]["work"]["retained_id_bytes"]
    assert build["measured_construction_passes"]==build["separate_traced_construction_passes"]==1


def score_report(report,r,p,eta,scores):
    n=len(r["y"]);digest=hashlib.sha256()
    arms=(*ARMS,*FIXED)
    buf=np.column_stack([p[k] for k in arms]+[eta[k] for k in arms]).astype(">f8")
    digest.update(buf.tobytes())
    assert digest.hexdigest()==report["forecast_logit_sha256"]
    months=defaultdict(list)
    for i,t in enumerate(r["t"]): months[t.strftime("%Y-%m")].append(i)
    routes={str(k):c["indices"] for k,c in r["ctx"].items()}
    assert set(report["loss_nats"])==set(scores)
    for field,groups in (("monthly_loss_nats",months),("route_loss_nats",routes)):
        assert set(report[field])==set(groups)
        for group,idx in groups.items():
            for a,v in scores.items(): close(report[field][group][a],math.fsum(v[idx]),2e-9)
    for a,v in scores.items():
        close(report["loss_nats"][a],math.fsum(v),2e-9)
        issued=p[a]>=.5
        obs=report["actions_at_half"][a]
        subset(obs,dict(alerts=int(issued.sum()),false_alarms=int((issued&(r["y"]==0)).sum()),misses=int((~issued&(r["y"]==1)).sum())))
        for b in ARMS:
            delta=math.fsum(scores[b]-v)
            close(delta,report["paired_nats"][b][a],2e-9)
            close(delta*1000/n,report["paired_nats_per_1000"][b][a],2e-9)
    effects={a:math.fsum(scores[a+"_early"]-scores[a+"64"]) for a in ("raw","filtered")}
    close(report["duration_by_dictionary_interaction_nats"],effects["filtered"]-effects["raw"],2e-9)
    return dict(early_minus_fixed64_nats=effects,forecast_logit_sha256=digest.hexdigest(),
                paired_losses_checked=len(ARMS)*len(scores),calendar_months=len(months))


def audit_stream(key,report,timing,folder):
    source=None
    if key=="seattle":
        inputs,source,banks=seattle_inputs()
        all_controls,fixed=seattle_controls(inputs,banks)
        assert fixed==report["final"]["fixed4"]["selected"]
        valid=json.loads((folder/"coverage.json").read_text())
        assert valid["raw_csv_sha256"]==source["source_sha256"]
        assert valid["source_counts"]["source_records"]==source["source_rows"]
        for ph,k in (("warm","warm"),("scored","deployment")):
            c=source["coverage"][ph]
            subset(valid["phases"][k],dict(retained=c["n"],wall_hours=c["wall_hours"],positive=c["positive"],
                       missing_lag=c["missing_lag"],ambiguous_hours=c["ambiguous"],nonexistent_hours=c["nonexistent"]))
    else:
        inputs=previous.load(key)
    r=reconstruct(key,inputs)
    n=len(r["y"]);cut=r["cut"]
    ledger=folder/"ledgers"/(key+".csv.gz");warmpath=ledger.with_name(key+"_warm.csv.gz")
    assert previous.audit.digest(ledger)==report["ledger_sha256"]
    assert previous.audit.digest(warmpath)==report["warm_ledger_sha256"]
    assert report["n"]==n and report["warm_n"]==cut
    reused=key!="seattle"
    old=PREV/"ledgers"/ledger.name if reused else None
    checks=dict(warm_n=cut,n=n,positive=int(r["y"].sum()),first=r["t"][0].isoformat(),last=r["t"][-1].isoformat(),
                routes=len(r["ctx"]),ledger_sha256=report["ledger_sha256"],warm_ledger_sha256=report["warm_ledger_sha256"])
    if reused:
        s8=json.loads((PREV/"results.json").read_bytes())["streams"][key]
        prior_receipt=json.loads((PREV/"verification.json").read_bytes())
        assert prior_receipt["status"]=="passed" and prior_receipt["results_sha256"]==previous.audit.digest(PREV/"results.json")
        assert prior_receipt["streams"][key]["sha256"]==s8["ledger_sha256"]
        assert prior_receipt["verifier_sha256"]==previous.audit.digest(PREV/"verify.py")
        assert previous.audit.digest(PREV/"results.json")==report["earlier_controls"]["receipt_sha256"]
        assert previous.audit.digest(old)==s8["ledger_sha256"]==report["earlier_controls"]["ledger_sha256"]
        assert previous.audit.digest(PREV/"ledgers"/warmpath.name)==report["warm_ledger_sha256"]
        assert s8["warm_score_tables"]==report["warm_pair_scores"] and s8["warm_screening"]==report["warm_screening"]
        assert s8["shared_work"]==report["shared_work"]
        checks["round08_bitwise_raw64_rows"]=n
    checks["max_warm_prelabel_logit_error"]=warm_witness(report,warmpath,inputs)
    p,eta,scores,errors,bf=read_ledger(ledger,r,old)
    checks.update(max_abs_grow_logit_error=errors,max_abs_exit_log_evidence_error=bf)
    if not reused:
        deviation={}
        for a,v in all_controls.items():
            difference=float(np.max(np.abs(scores[a]-v)))
            deviation[a]=difference
            assert difference<1e-8,(a,difference)
            close(math.fsum(scores[a]),math.fsum(v),1e-8)
        checks["max_abs_independent_control_row_loss_error"]=deviation
        checks["source"]=source
        earlier=report["earlier_controls"];names=earlier["arm_order"]
        assert {a:hashlib.sha256(p[a].astype(">f8").tobytes()).hexdigest() for a in names}==earlier["issued_sha256_be_float64"]
    checks.update(score_report(report,r,p,eta,scores))
    shared=report["shared_work"]
    assert shared["router_splits"]=={str(node):list(split) for node,split in r["routers"].items()}
    assert shared["bank_route_visits"]=={str(node):len(c["indices"]) for node,c in r["ctx"].items()}
    assert len(r["routers"])<31 and shared["warm_candidate_updates"]==45*cut
    assert shared["main_predicate_bits_materialized"]==45*(n+cut)
    if reused:
        subset(shared,dict(warm_ftrl_tag_updates=8*cut,deployment_ftrl_tag_updates=8*n))
    else:
        subset(shared,dict(ftrl_tag_reads=8*(n+cut),ftrl_tag_updates=8*(n+cut)))
        _,_,fkeys=previous.audit.direct_ftrl(inputs[0],inputs[2]>0,inputs[3],cut)
        assert fkeys==shared["final_ftrl_keys"]
    fixed_resources(report,r)
    checks["geometry"]=geometry(report,r)
    checks["policies"]={a:policy_checks(report,r,a) for a in ARMS}
    compare_timing(timing,report)
    return checks


def verify(group):
    if not __debug__:raise RuntimeError("Verification requires enabled Python assertions")
    modules={previous:"round_08/evaluation/verify.py",previous.audit:"round_06/evaluation/verify.py",
             previous.audit.old:"round_04/evaluation/verify.py",previous.audit.jc:"round_03/evaluation/verify.py",
             previous.audit.maths:"round_02/evaluation/verify.py",
             sys.modules[previous.audit.traffic_stream.__module__]:"checks/replay_traffic.py"}
    for module,relative in modules.items():
        assert Path(module.__file__).resolve()==COORD/relative,(module,relative)
    assert fixture()
    expected=({"reused":["i94","beijing","jc","air"],"new":["seattle"]})[group]
    folder=HERE if group=="reused" else HERE/"new_source"
    results=folder/"results.json";timefile=folder/"timing.json"
    doc=json.loads(results.read_bytes());clock=json.loads(timefile.read_bytes())
    assert doc["group"]==group and set(expected)==set(doc["streams"])==set(clock["streams"])
    locks={"protocol_sha256":HERE/"protocol_lock.json","implementation_sha256":HERE/"implementation_lock.json"}
    if group=="new":
        locks.update(source_protocol_sha256=folder/"source_lock.json",new_implementation_sha256=folder/"implementation_lock.json")
    for ref,path in locks.items():
        assert previous.audit.digest(path)==doc[ref]
        for name,sha in json.loads(path.read_bytes())["sha256"].items(): assert previous.audit.digest(ROOT/name)==sha,name
    assert doc["protocol_sha256"]=="701268338c8c0272c6f6de015ef81cedadff80ab51fb9cae5efe89b837c87f17"
    if group=="new":assert doc["source_protocol_sha256"]=="e7bdf702eaf2c26ea8a7f202d7bd8228bf9b6318d7b62d42e4fc68b4df13a683"
    streams={k:audit_stream(k,doc["streams"][k],clock["streams"][k],folder) for k in expected}
    return dict(verified=True,group=group,results_sha256=previous.audit.digest(results),timing_sha256=previous.audit.digest(timefile),
                verifier_sha256=previous.audit.digest(Path(__file__)),locks={k:doc[k] for k in locks},
                warm_total=sum(s["warm_n"] for s in streams.values()),deployment_total=sum(s["n"] for s in streams.values()),
                scope="Independent causal forecast, evidence, stop/continue/admit, state size, exposure, influence, dictionary rank, log loss, and descriptive action checks. Wall-clock medians are recalculated from the three recorded passes; elapsed durations depend on the host.",
                controls=("Archived round-eight forecast and warm ledgers are compared exactly and linked to their checked receipt. Jersey City reuses the previously audited hourly count aggregate."
                          if group=="reused" else "Separate municipal-source replication. Every control loss is reconstructed independently."),
                streams=streams)


def main():
    parser=argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--group",choices=("reused","new"),default="reused",
                        help="Select the four archived streams or the separate Seattle replication.")
    parser.add_argument("--output",type=Path,help="Save JSON only after all assertions pass; otherwise print to stdout.")
    args=parser.parse_args()
    result=json.dumps(verify(args.group),indent=2,allow_nan=False)+"\n"
    if args.output:args.output.write_text(result)
    else:print(result,end="")


if __name__=="__main__":
    main()
