"""Independent numerical reconstruction of Seattle continuation forecasts and candidate selection."""
import argparse
from collections import Counter, defaultdict
import csv
from dataclasses import dataclass
from datetime import datetime,timedelta,timezone
from decimal import Decimal,InvalidOperation
import gzip
import hashlib
import importlib.util
import io
import itertools
import json
import math
from pathlib import Path
import random
import statistics
import sys
from zoneinfo import ZoneInfo

import numpy as np

HERE=Path(__file__).resolve().parent
COORD=HERE.parents[1]
ROOT=COORD.parents[1]
PREV=COORD/"round_09/evaluation"
sys.dont_write_bytecode=True
spec=importlib.util.spec_from_file_location("verified_r9_method",PREV/"verify.py")
nine=importlib.util.module_from_spec(spec)
sys.modules[spec.name]=nine
spec.loader.exec_module(nine)
eight=nine.previous
rho=-math.expm1(-math.log(2.)/256.)
offsets=np.arange(-2.,3.)
threshold=math.log(10.)
pairs=nine.PAIRS


def digest(path):
    with path.open("rb") as f:
        return hashlib.file_digest(f,"sha256").hexdigest()


def load_lock(path):
    record=json.loads(path.read_bytes())
    for name,sha in record["sha256"].items():
        assert digest(ROOT/name)==sha,name
    return record


def close(value,reference,eps=1e-9):
    assert math.isfinite(value) and math.isfinite(reference) and abs(value-reference)<=eps,(value,reference,eps)


@dataclass
class Search:
    eta: np.ndarray
    probe: np.ndarray
    age: np.ndarray
    width: np.ndarray
    weights: np.ndarray
    after_weights: np.ndarray
    log5: np.ndarray
    log4: np.ndarray
    main_eta: np.ndarray
    selected: list
    reviews: list
    nominations: list
    work: Counter
    peak_sketch_error: float


def search(mode,route,base,x,y,warm,dictionary,roster,check_covariance=False):
    """Accumulate cold five-component evidence on the actual next 64 predictions."""
    n,J=x.shape
    main=warm[0].copy();acc=float(warm[1]);w=np.empty(0);selected=[]
    domain=list(dictionary)
    supports=np.asarray([roster[i] for i in domain],dtype=int).reshape(-1,2)
    ix,jx=supports.T
    rng=random.Random(910271+int(route))
    S=np.array([[2*rng.getrandbits(1)-1 for _ in range(4)] for _ in range(J)],dtype=np.int64)
    perm=domain.copy()
    random.Random(912271+int(route)).shuffle(perm)
    cursor=0
    E=np.zeros(len(domain))
    H=np.zeros((J,4))
    covariance=np.zeros((J,J)) if check_covariance and mode=="sketch" else None
    peak_cov_error=0.
    probe=np.full(n,-1,int);age=np.zeros(n,int);width=np.empty(n,int);eta=np.empty(n);main_eta=np.empty(n)
    weights=np.full((n,4),np.nan);after=weights.copy()
    log5=np.full(n,np.nan);log4=log5.copy()
    reviews=[];nominations=[];counts=Counter()
    pid=domain[0] if domain else None
    if pid is not None:nominations.append(dict(at=0,pair=pid,eligible=len(domain),unserved=len(domain),score=None))
    current=0;ratios=np.zeros(5)
    for j,(b,z,label) in enumerate(zip(base,x,y,strict=True)):
        k=len(selected);width[j]=k;weights[j,:k]=w
        active=np.array([z[roster[q][0]]*z[roster[q][1]] for q in selected],dtype=np.int8)
        pred=math.log(b)-math.log1p(-b)+main[0]+float(main[1:]@z)
        main_eta[j]=pred
        if k:pred+=np.cumsum(w*active)[-1]
        eta[j]=pred;p=eight.sigmoid(pred)
        error=int(label)-p
        acc+=error*error;rate=.2*error/math.sqrt(acc)
        main[0]+=rate;main[1:]+=rate*z;w+=rate*active
        after[j,:k]=w
        if pid is None:
            counts["stopped_visits"]+=1
            continue
        probe[j]=pid;current+=1;age[j]=current
        a,b=roster[pid]
        sign_y=1-2*int(label)
        ratios+=np.logaddexp(0.,sign_y*pred)-np.logaddexp(0.,sign_y*(pred+offsets*int(z[a]*z[b])))
        log5[j]=np.logaddexp.reduce(ratios)-math.log(5.)
        log4[j]=np.logaddexp.reduce(ratios[[0,1,3,4]])-math.log(4.)
        counts["confirmation_rows"]+=1
        if mode=="sketch":
            H=(1.-rho)*H+rho*error*(z[:,None]*(z@S)[None,:]-S)
            counts["statistic_rows"]+=1
            if covariance is not None:
                off=np.outer(z,z);np.fill_diagonal(off,0)
                covariance=(1.-rho)*covariance+rho*error*off
                peak_cov_error=max(peak_cov_error,float(np.max(np.abs(H-covariance@S))))
        elif mode=="exact":
            E=(1.-rho)*E+rho*error*(z[ix]*z[jx])
            counts["statistic_rows"]+=1
        if current<64:continue
        admit=bool(log5[j]>=threshold)
        reviews.append(dict(at=j+1,pair=pid,start=j+2-current,age=current,log_e5=float(log5[j]),
                            log_e4=float(log4[j]),admit=admit))
        if admit:
            selected.append(pid);w=np.append(w,0.);after[j,k]=0.
        if len(selected)==min(len(domain),4):
            pid=None
            continue
        free=[i for i,q in enumerate(domain) if q not in selected and q!=pid]
        if not free:free=[i for i,q in enumerate(domain) if q not in selected]
        counts["eligible_at_nominations"]+=len(free)
        ranked_score=None
        if mode=="permutation":
            available={domain[q] for q in free}
            while True:
                q=perm[cursor];cursor=(cursor+1)%len(perm)
                counts["perm_inspected"]+=1
                if q in available:break
                counts["perm_skipped"]+=1
            pid=q
        else:
            if mode=="sketch":
                # Evaluate the two symmetric covariance estimates for eligible pairs.
                score=np.abs(np.einsum("ij,ij->i",H[ix[free]],S[jx[free]])+
                             np.einsum("ij,ij->i",H[jx[free]],S[ix[free]]))/8.
                if covariance is not None:
                    explicit=covariance@S@S.T
                    expected=np.abs((explicit+explicit.T)[ix[free],jx[free]])/8.
                    assert np.allclose(score,expected,atol=1e-12,rtol=0)
            else:
                assert mode=="exact"
                score=np.abs(E[free])
            score=np.round(score,12)
            winner=int(np.argmax(score));ranked_score=float(score[winner]);pid=domain[free[winner]]
        nominations.append(dict(at=j+1,pair=pid,eligible=len(free),unserved=len(domain)-len(selected),score=ranked_score))
        current=0;ratios=np.zeros(5)
    return Search(eta,probe,age,width,weights,after,log5,log4,main_eta,selected,reviews,nominations,counts,peak_cov_error)


def fixture():
    """Exercise opening, post-label nomination, cold evidence and actual serving transitions."""
    pairs6=list(itertools.combinations(range(6),2));ids=list(range(len(pairs6)))
    g=np.random.default_rng(99126)
    x=(2*g.integers(2,size=(490,6))-1).astype(np.int8)
    base=np.full(len(x),.45)
    labels=np.where(np.arange(len(x))<64,x[:,0]*x[:,1]>0,x[:,2]*x[:,5]<0).astype(int)
    for mode in ("sketch","exact","permutation"):
        fit=search(mode,7,base,x,labels,(np.zeros(7),1.),ids,pairs6,True)
        assert fit.reviews[0]["at"]==64 and fit.reviews[0]["admit"]
        assert fit.width[64]==1 and fit.weights[64,0]==0 and fit.weights[65,0]!=0.
        assert np.all(fit.probe[:64]==0)
        assert fit.probe[64]!=0 and fit.age[64]==1
        for e in fit.reviews:
            left=e["start"]-1;right=e["at"]
            assert right-left==64 and np.all(fit.probe[left:right]==e["pair"])
            a,b=pairs6[e["pair"]]
            s=(1-2*labels[left:right])[:,None]
            t=fit.eta[left:right,None]
            z=x[left:right,a]*x[left:right,b]
            evidence=(np.logaddexp(0,s*t)-np.logaddexp(0,s*(t+z[:,None]*offsets))).sum(axis=0)
            close(np.logaddexp.reduce(evidence)-math.log(5),e["log_e5"],1e-12)
        assert fit.peak_sketch_error<1e-12
        singleton=search(mode,7,base,x,labels,(np.zeros(7),1.),[0],pairs6)
        empty=search(mode,7,base,x,labels,(np.zeros(7),1.),[],pairs6)
        assert np.all(singleton.probe[64:]==-1) and np.all(empty.probe==-1)
    return True


def factor_path(route,base,z,y,check_direct=False):
    width=z.shape[1]
    gen=random.Random(913271+int(route))
    v=np.array([gen.uniform(-.05,.05) or .025 for _ in range(width)])
    factor_acc=np.ones(width)
    slopes=np.zeros(width);intercept=0.;main_acc=1.
    eta=np.empty(len(y));max_difference=0.
    for i,(b,row,label) in enumerate(zip(base,z,y,strict=True)):
        projection=float(v@row)
        interaction=.5*(projection*projection-float(v@v))
        if check_direct:
            direct=math.fsum(v[a]*v[c]*int(row[a]*row[c]) for a,c in itertools.combinations(range(width),2))
            max_difference=max(max_difference,abs(direct-interaction))
        eta[i]=math.log(b)-math.log1p(-b)+intercept+float(slopes@row)+interaction
        err=int(label)-eight.sigmoid(eta[i])
        gradient=err*(projection*row-v)-1.e-4*v
        gradient=np.maximum(-2.,np.minimum(2.,gradient))
        factor_acc+=gradient*gradient
        v+=.1*gradient/np.sqrt(factor_acc)
        main_acc+=err*err;step=.2*err/math.sqrt(main_acc)
        intercept+=step;slopes+=step*row
    return eta,max_difference


def table_path(stamps,bits,labels,cut):
    """Compute Jeffreys/context-tree probabilities on the two tuple hierarchies."""
    counts=defaultdict(lambda: [0,0]);odds=defaultdict(float);choice=0.
    def mix(a,b,log_odds):
        if log_odds>=0:
            ratio=math.exp(-log_odds)
            return (a+b*ratio)/(1+ratio)
        ratio=math.exp(log_odds)
        return (a*ratio+b)/(1+ratio)
    def update(a,b,y):
        return math.log(a/b) if y else math.log((1.-a)/(1.-b))
    out=np.empty(len(labels)-cut)
    for i,(t,x,label) in enumerate(zip(stamps,bits,labels,strict=True)):
        h=t.hour;w=int(t.weekday()<5);lag=8 if x[44] else int(x[37:44].sum())
        q=(t.month-1)//3
        roots=[]
        for which,keys in enumerate(((lag,h,w,q),(h,w,lag,q))):
            path=[(which,*keys[:j]) for j in range(5)]
            kt=[(counts[p][1]+.5)/(sum(counts[p])+1.) for p in path]
            child=kt[-1]
            for key,stop in reversed(list(zip(path[:-1],kt[:-1],strict=True))):
                p=mix(stop,child,odds[key])
                odds[key]+=update(stop,child,label)
                child=p
            roots.append(child)
            for key in path:counts[key][int(label)]+=1
        prob=mix(*roots,choice)
        choice+=update(*roots,label)
        if i>=cut:out[i-cut]=prob
    return out


def collect_archive(path,lo,hi):
    fields=["date","fremont_bridge","fremont_bridge_nb","fremont_bridge_sb"]
    by_wall=defaultdict(set);n=0
    raw=gzip.decompress(path.read_bytes())
    reader=csv.DictReader(io.StringIO(raw.decode("utf-8-sig"),newline=""))
    assert reader.fieldnames==fields
    for r in reader:
        stamp=datetime.fromisoformat(r[fields[0]])
        assert lo<=stamp<hi and not any((stamp.minute,stamp.second,stamp.microsecond,stamp.tzinfo))
        by_wall[stamp].add(tuple(r[k] for k in fields[1:]))
        n+=1
    assert 0<n<100000
    return by_wall,n,hashlib.sha256(raw).hexdigest()


def source_inputs():
    src=HERE/"source"
    start,split,end=(datetime(yr,1,1) for yr in (2017,2021,2023))
    path=PREV/"new_source/fremont_2017_2020.csv.gz"
    assert digest(path)=="586cfb1e523f90865e3224edc9a59d5bed0a030d395e85edd8f54a4de5fd7057"
    warm,nw,h1=collect_archive(path,start,split)
    assert h1=="8ebc6a71748d1e3881ebe4f2f9860964c8eaae44a1141588d18181c497c8d1e5"
    receipt=json.loads((src/"source_receipt.json").read_text())
    path=src/"fremont_2021_2022.csv.gz"
    assert digest(path)==receipt["gzip_sha256"]
    fresh,nf,h2=collect_archive(path,split,end)
    assert h2==receipt["raw_response_sha256"]
    raw={**warm,**fresh}
    zone=ZoneInfo("America/Los_Angeles");hour=timedelta(hours=1)
    start_utc=start.replace(tzinfo=zone).astimezone(timezone.utc)
    end_utc=end.replace(tzinfo=zone).astimezone(timezone.utc)
    physical=defaultdict(list)
    for i in range((end_utc-start_utc)//hour):
        u=start_utc+i*hour;physical[u.astimezone(zone).replace(tzinfo=None)].append(u)
    def count(s):
        try:d=Decimal(s)
        except (ValueError,InvalidOperation):return None
        return int(d) if d.is_finite() and d==d.to_integral_value() and d>=0 else None
    values={};labels=[];times=[];bits=[];pending=[]
    coverage=defaultdict(Counter);sample_digest=hashlib.sha256()
    for i in range((end-start)//hour):
        local=start+i*hour
        is_scored=local>=split
        tally=coverage["deployment" if is_scored else "warm"]
        tally["wall_hours"]+=1
        rows=raw.get(local,())
        if len(physical[local])!=1:
            tally["ambiguous_hours" if physical[local] else "nonexistent_hours"]+=1
            continue
        if len(rows)!=1:
            tally["conflicting_unique_hour" if rows else "missing_record"]+=1
            continue
        volume,n1,n2=map(count,next(iter(rows)))
        if volume is None:
            tally["invalid_total"]+=1
            continue
        if n1 is not None and n2 is not None and n1+n2!=volume:
            tally["total_mismatch"]+=1
            continue
        u,=physical[local];stamp=u.astimezone(zone);prev=values.get(u-hour);values[u]=volume
        bit=list(map(int,[stamp.hour>=j for j in range(1,24)]+[stamp.month>=j for j in range(2,13)]
                  +[stamp.weekday()<5,stamp.weekday()==5,stamp.weekday()==6]+
                  [prev is not None and prev>=k for k in (25,50,100,150,200,300,450)]+[prev is None]))
        b=8 if prev is None else sum(bit[37:44]);w=bit[34]
        day=0 if w else stamp.weekday()-4;h,m=stamp.hour,stamp.month
        tags=((0,),(1,h),(2,m),(3,day),(4,b),(5,h,w),(6,h,b),(7,m,b))
        y=int(volume>=100)
        sample_digest.update((json.dumps([stamp.isoformat(),volume,prev,bit,tags,y,int(is_scored)],
                                         separators=(",",":"))+"\n").encode())
        times.append(stamp);labels.append(y);bits.append(bit);pending.append(prev)
        tally.update(retained=1,positive=y,missing_lag=int(prev is None),zero_count=int(volume==0))
    cut=coverage["warm"]["retained"];bit=np.asarray(bits,dtype=bool);y=np.asarray(labels)
    q,_,fkeys=eight.audit.direct_ftrl(times,bit,y,cut)
    baseline_logits=np.log(q)-np.log1p(-q)
    coarse,contexts,warm_stats,relative=eight.audit.partition(bit,baseline_logits,y,cut,q)
    tree={}
    def route(row):
        node=0
        while node in tree:
            k,left=tree[node];node=left+int(row[k])
        return node
    for ev in warm_stats["route_splits"]:
        node=route(bit[ev["sample"]-1]);tree[node]=(ev["feature"],2*len(tree)+1)
    routes=np.array([route(v) for v in bit])
    sample=dict(warm_raw_sha256=h1,fresh_raw_sha256=h2,warm_archive_rows=nw,fresh_archive_rows=nf,
                sample_sha256=sample_digest.hexdigest(),coverage=dict(coverage),boundary_lag=pending[cut],
                first_scored=times[cut].isoformat(),last_scored=times[-1].isoformat(),final_ftrl_keys=fkeys)
    return (times,q,2*bit.astype(np.int8)-1,y,cut,routes,warm_stats,tree),sample,(coarse,contexts,relative)


def boundary_fixture():
    gen=np.random.default_rng(13);roster=list(itertools.combinations(range(5),2))
    x=(2*gen.integers(2,size=(65,5))-1).astype(np.int8);y=gen.integers(2,size=65)
    for name,expected in (("sketch",[4,1]),("exact",[4,2])):
        path=[]
        for outcome in (0,1):
            y[63]=outcome
            path.append(search(name,11,np.full(65,.5),x,y,(np.zeros(6),1.),range(10),roster,True))
        assert [p.probe[64] for p in path]==expected
        assert np.array_equal(path[0].eta[:64],path[1].eta[:64])
        assert np.array_equal(path[0].probe[:64],path[1].probe[:64])
        for p in path:
            one=64;s=1-2*y[one];a,b=roster[p.probe[one]]
            logits=p.eta[one]+offsets*int(x[one,a]*x[one,b])
            cold=np.logaddexp(0,s*p.eta[one])-np.logaddexp(0,s*logits)
            close(np.logaddexp.reduce(cold)-math.log(5),p.log5[one],1e-12)
    eta,discrepancy=factor_path(11,np.full(65,.5),x,y,True)
    assert np.all(np.isfinite(eta)) and discrepancy<1e-12
    return True


def reconstruct(inputs,banks):
    t,q,z,y,cut,routes,warm,routers=inputs
    n=len(y)-cut
    controls,fixed=nine.seattle_controls(inputs,banks)
    control_table=table_path(t,z>0,y,cut)
    grid=eight.feasible_grid(routers)
    warm_eta=np.empty(cut);visits=np.empty(n,int)
    etas={k:np.empty(n) for k in ("lex64","early","permutation","compressed","exact","fm")}
    ctx={}
    for node,g in grid.items():
        ix=np.flatnonzero(routes==node);nw=int((ix<cut).sum());widx=ix[:nw];future=ix[nw:];local=future-cut
        visits[local]=np.arange(1,len(local)+1)
        xb=np.column_stack((np.ones(nw,np.int8),z[widx]))
        off=np.array([math.log(b)-math.log1p(-b) for b in q[widx]])
        warm_eta[widx],state=eight.train_rows(off,xb,y[widx])
        allowed,dims=nine.exact_dictionary(g)
        paths={}
        for a in ("lex64","early"):
            paths[a]=nine.replay_route(q[future],z[future],y[future],state,allowed,a=="early",pairs)
            etas[a][local]=paths[a].eta
        for a in ("compressed","exact","permutation"):
            paths[a]=search("sketch" if a=="compressed" else a,node,q[future],z[future],y[future],state,allowed,pairs,True)
            etas[a][local]=paths[a].eta
        fm,_=factor_path(node,q[ix],z[ix],y[ix])
        etas["fm"][local]=fm[nw:]
        ctx[node]=dict(indices=local,paths=paths,allowed=allowed,grid=g,dims=dims,warm=nw)
    return dict(t=t[cut:],X=z[cut:],y=y[cut:],cut=cut,base=q[cut:],routes=routes[cut:],visits=visits,ctx=ctx,
                eta=etas,controls=controls,table=control_table,routers=routers,warm=warm,warm_eta=warm_eta,fixed=fixed)


GROW=("lex64","early","permutation","compressed","exact")
MODERN=(*GROW,"main","fixed4","full","fm")
NATIVE=("prior_ftrl","prior_table","prior_full_share","prior_additive4","prior_dense_common_clock")
NEW=("permutation","compressed","exact")


def ledger(r,path):
    n=len(r["y"]);ps={a:np.empty(n) for a in (*MODERN,*NATIVE)}
    eta={a:np.empty(n) for a in MODERN};max_evidence=0.
    with gzip.open(path,"rt",newline="") as file:
        reader=csv.DictReader(file)
        for i,row in zip(range(n),reader,strict=True):
            node=int(r["routes"][i]);j=int(r["visits"][i])-1
            assert (row["timestamp"],int(row["sample"]),int(row["y"]),int(row["route"]),int(row["local_visit"]))==(
                r["t"][i].isoformat(),i+1+r["cut"],int(r["y"][i]),node,j+1)
            assert float(row["base"])==r["base"][i]
            for a in ps:
                ps[a][i]=float(row["p_"+a])
                if a in eta:
                    eta[a][i]=float(row["eta_"+a]);assert ps[a][i]==eight.sigmoid(eta[a][i])
            for a in GROW:
                tr=r["ctx"][node]["paths"][a]
                col=lambda v:row[a+"_"+v]
                k=int(tr.width[j]);pid=int(tr.probe[j])
                assert nine.many(col("served"),int)==tr.selected[:k]
                assert (int(col("candidate")) if col("candidate")!="" else -1)==pid
                assert int(col("age"))==(int(tr.age[j]) if pid>=0 else 0)
                if a in NEW:
                    weights=tr.weights[j,:k];after=tr.after_weights[j];after=after[np.isfinite(after)]
                    end=("admit" if tr.log5[j]>=threshold else "reject") if tr.age[j]==64 else ""
                else:
                    weights=tr.coefficients[j,:k];post=k+int(tr.admission[j])
                    after=tr.coefficients[j+1,:post] if j+1<len(tr.width) else tr.final_weights
                    end="early" if tr.dismissal[j] else "admit" if tr.admission[j] else "reject" if tr.tested_at_64[j] else ""
                assert np.allclose(nine.many(col("weights")),weights,rtol=0,atol=1e-11)
                assert np.allclose(nine.many(col("after_weights")),after,rtol=0,atol=1e-11)
                assert col("exit")==end
                if end:
                    e=tr.log4[j] if end=="early" else tr.log5[j]
                    diff=abs(float(col("exit_log_evidence"))-e)
                    assert diff<1e-9;max_evidence=max(max_evidence,diff)
                else: assert col("exit_log_evidence")==""
    logits_err={a:float(np.max(np.abs(v-eta[a]))) for a,v in r["eta"].items()}
    for a,err in logits_err.items():assert err<1e-10,(a,err)
    scores={a:np.logaddexp(0,(1-2*r["y"])*eta[a]) if a in eta else np.where(r["y"],-np.log(v),-np.log1p(-v))
            for a,v in ps.items()}
    controls_err={a:float(np.max(np.abs(scores[a]-v))) for a,v in r["controls"].items()}
    for a,err in controls_err.items():assert err<1e-8,(a,err)
    table_err=float(np.max(np.abs(ps["prior_table"]-r["table"])))
    assert table_err<1e-11
    numerical=dict(max_abs_grow_and_factor_logit_error=logits_err,max_abs_row_control_loss_error=controls_err,
                   max_abs_calendar_table_probability_error=table_err,max_abs_closed_log_evidence_error=max_evidence)
    return ps,eta,scores,numerical


def outcome_checks(doc,r,ps,scores):
    n=len(r["y"]);labels=r["y"].astype(bool)
    def compare(obs,idx):
        reference=ps["compressed"][idx];y=labels[idx];nn=len(y)
        nine.subset(obs,dict(n=nn,positive=int(y.sum()),negative=int((~y).sum())))
        for a,v in scores.items():
            close(obs["loss_nats"][a],math.fsum(v[idx]),2e-8)
            close(obs["compressed_minus_other_nats"][a],math.fsum(scores["compressed"][idx]-v[idx]),2e-8)
            for t in (.2,.5,.8):
                q=ps[a][idx]>=t;ref=reference>=t
                switched=q!=ref;f=int(np.sum(q&~y));m=int(np.sum(~q&y))
                nine.subset(obs["actions"][a][f"{t:.2f}"],dict(alerts=int(q.sum()),false_alarms=f,misses=m,
                    switches_vs_compressed=int(switched.sum()),added_alerts_vs_compressed=int((q&~ref).sum()),
                    removed_alerts_vs_compressed=int((~q&ref).sum()),
                    correct_on_switch_vs_compressed=int((switched&(q==y)).sum()),weighted_cost=f*t+m*(1-t)))
    compare(doc,slice(None))
    months=defaultdict(list)
    for i,ts in enumerate(r["t"]): months[ts.strftime("%Y-%m")].append(i)
    for m,idx in months.items():compare(doc["months"][m],idx)
    for k,c in r["ctx"].items():compare(doc["routes"][str(k)],c["indices"])
    for a,x in scores.items():
        for b,v in scores.items():
            d=math.fsum(x-v)
            close(doc["paired_nats"][a][b],d,1e-8);close(doc["paired_nats_per_1000"][a][b],1000*d/n,1e-8)
            if a in ("compressed","lex64"):
                delta=np.abs(ps[a]-ps[b]);nz=np.flatnonzero(delta>=1e-12);at=int(np.argmax(delta))
                changes=doc["probability_changes"][a][b]
                nine.subset(changes,dict(different=int(np.sum(delta!=0)),materially_different=len(nz),
                            first_material_timestamp=r["t"][nz[0]].isoformat() if len(nz) else None,
                            max_at=r["t"][at].isoformat()))
                close(changes["max_abs_delta"],delta[at],1e-14);close(changes["mean_abs_delta"],float(delta.mean()),1e-14)
    d=math.fsum(scores["compressed"]-scores["lex64"]);close(doc["primary_compressed_minus_lex64_nats"],d)
    return dict(primary_compressed_minus_lex64_nats=d,months=len(months),paired_contrasts=len(scores)**2)


def geometric_checks(doc,r):
    totals=Counter();h=hashlib.sha256();cross=0
    for node,c in sorted(r["ctx"].items()):
        g=c["grid"];key=str(node);allowed=c["allowed"];ids=set(allowed)
        official=doc["dictionary"]["routes"][key];cross+=990
        rank=1+sum(n-1 for n in c["dims"])
        nine.subset(official,dict(grid_states=len(g),hour_month_day_lag_levels=c["dims"],main_rank_exact=rank,
                                 main_rank_numeric=rank,retained=len(allowed),redundant=990-len(allowed),
                                 ambiguous=0,numeric_exact_disagreements=0))
        coords=[list(pairs[q]) for q in allowed];assert doc["allowed_pairs"][key]==coords
        h.update(f"{node} {len(allowed)}\n".encode());h.update(np.asarray(coords,dtype=">i8").tobytes())
        for q,(pid,kept,amb,residual,integer) in enumerate(official["classifications"]):
            assert q==pid and (pid in ids)==kept==(residual>1e-8) and not amb and integer==4*int(kept)
        for a in (*GROW,"fixed4"):
            selected=([pairs.index(tuple(p)) for p in r["fixed"][key]] if a=="fixed4" else c["paths"][a].selected)
            report=doc["route_grid_rank"][a]["routes"][key];dims=eight.parity_dimensions(g,pairs,selected)
            delta=sum(int(d["independent"]) for d in dims);totals[a]+=delta
            nine.subset(report,dict(grid_rows=len(g),main_rank=rank,final_rank=rank+delta,independent_directions_added=delta))
            for actual,d in zip(report["terms"],dims,strict=True):
                q=d["pair"];nine.subset(actual,dict(pair=list(pairs[q]),rank_before=d["before"],
                                                    rank_after=d["after"],independent=d["independent"]))
    assert h.hexdigest()==doc["dictionary"]["retained_ids_sha256"]
    assert all(v==doc["route_grid_rank"][a]["independent_directions_added"] for a,v in totals.items())
    return dict(eligible_dictionary_sha256=h.hexdigest(),classified_pairs=cross,rank_increases=dict(totals))


def nominations(doc,r,a):
    observed=doc["policies"][a];actual={(e["route"],e["after_local_visit"]):e for e in observed["nominations"]}
    pool=Counter();tested=0
    for node,c in r["ctx"].items():
        tr=c["paths"][a];idx=c["indices"];D=c["allowed"]
        if a in NEW: records=tr.nominations
        else:
            records=[dict(at=0,pair=D[0],eligible=len(D))] if D else []
            for ordinal,e in enumerate(tr.transitions,1):
                j=e["i"];k=int(tr.width[j])+int(tr.admission[j])
                pid=D[ordinal%len(D)]
                if k>=min(4,len(D)) or pid in tr.selected[:k]:continue
                records.append(dict(at=j+1,pair=pid,eligible=len(D)-k))
        for e in records:
            j=e["at"];pid=e["pair"];row=actual.pop((node,j))
            source_i=int(idx[j-1]) if j else None
            case=source_i+1 if j else 0
            nine.subset(row,dict(after_case=case,timestamp=r["t"][source_i].isoformat() if j else None,
                                pair_id=pid,pair=list(pairs[pid]),eligible=e["eligible"],
                                first_confirming_local_visit=(j+1 if j<len(idx) else None)))
            if "kernel" in row:
                kernel=row["kernel"]
                nine.subset(kernel,dict(step=case,route=node,route_visit=j,pair=list(pairs[pid]),
                                        eligible_count=e["eligible"],unserved_count=e["unserved"]))
                if e["score"] is None:assert kernel["score"] is None
                else: close(e["score"],kernel["score"],1e-12)
            elif a in NEW and j:raise AssertionError("missing post-closure numerical nomination")
            pool[str(e["eligible"])]+=1;tested+=1
    assert not actual and dict(pool)==observed["eligibility_histogram_at_nomination"]
    return tested


def new_work(doc,r,a):
    nr=len(r["ctx"]);n=len(r["y"]);keys={str(k):len(c["allowed"]) for k,c in r["ctx"].items()}
    eligible=sum(keys.values());Dmax=max(keys.values());n0=sum(bool(v) for v in keys.values())
    censored=0;tot=Counter();peak_pool=0;byte_deltas=Counter()
    fixed_bytes=dict(unserved_mask_bytes=eligible,sketch_sign_bytes=nr*45*4*8 if a=="compressed" else 0,
                     statistic_bytes=nr*45*4*8 if a=="compressed" else eligible*8 if a=="exact" else 0,
                     permutation_bytes=eligible*8 if a=="permutation" else 0)
    static=dict(**fixed_bytes,dictionary_id_bytes=16*eligible,
                initial_rng_draws=nr*4*45 if a=="compressed" else 0,
                permutation_shuffle_items=eligible if a=="permutation" else 0,
                statistic_update_workspace_bound_bytes=8*(5*45+4) if a=="compressed" else 10*Dmax if a=="exact" else 0)
    serial=[];events={(e["route"],e["pair_id"]):e for e in doc["policies"][a]["admissions"]}
    epsilon=0.;regime=doc["final"][a];opening=doc["initial"][a]
    for node,c in r["ctx"].items():
        key=str(node);tr=c["paths"][a];idx=c["indices"];D=len(c["allowed"]);widths=tr.width
        learned=int(widths.sum());live=int((tr.probe>=0).sum());nrw=len(tr.reviews)
        ns=len(tr.nominations);nad=len(tr.selected);later=tr.nominations[1:];hist=Counter();allfree=Counter()
        for nom in tr.nominations:
            hist[str(nom["eligible"])]+=1;allfree[str(nom["unserved"])]+=1
        assert hist==regime["eligible_pool_histogram"][key] and allfree==regime["unserved_pool_histogram"][key]
        assert regime["selected"][key]==[list(pairs[pid]) for pid in tr.selected]
        assert regime["route_visits"][key]==len(idx)
        ranked=sum(v["eligible"] for v in later)
        rank=a!="permutation";sk=a=="compressed";ex=a=="exact"
        if later:peak_pool=max(peak_pool,max(v["eligible"] for v in later))
        tot.update(served_pair_products=learned,served_pair_coefficient_updates=learned,shadow_pair_products=live,
                   stopped_capacity_visits=len(idx)-live,statistic_live_labels=live*rank,exact_score_updates=live*D*ex,
                   exact_sign_products=live*D*ex,projection_dot_terms=live*180*sk,sketch_outer_products=live*180*sk,
                   sketch_coordinate_updates=live*180*sk,decoded_pairs=ranked*sk,decode_dot_terms=8*ranked*sk,
                   ranked_pairs=ranked*rank,nomination_pool_mask_reads=len(later)*D*rank,
                   scored_nominations=len(later)*rank,nomination_excluded_previous=sum(v["unserved"]!=v["eligible"] for v in later),
                   permutation_ids_scanned=tr.work["perm_inspected"],permutation_ids_skipped=tr.work["perm_skipped"],
                   nominations=ns,slot_advances=len(later),schedule_membership_comparisons=sum(D-v["unserved"] for v in later),
                   admissions=nad,reviews=nrw,probe_blocks_started=int(np.count_nonzero(tr.age==1)),closed_tests=nrw,
                   terminal_rejections=nrw-nad,review_logsumexp_terms=5*nrw,diagnostic_e4_terms=4*nrw,
                   duration_full_visits=64*nrw,evidence_resets=ns,evidence_reset_writes=ns*5)
        for event in tr.reviews:
            j=event["at"]-1;global_index=int(idx[j])
            serial.append((global_index,node,event))
            if not event["admit"]:continue
            tot.update(admission_old_coefficient_copies=int(widths[j]),admission_old_index_copies=2*int(widths[j]))
            closed=int(widths[j])+1>=min(4,D)
            byte_deltas[global_index]+=24-40*int(closed)
            pos=int(widths[j]);pid=event["pair"];observed=events.pop((node,pid))
            delta=0.;first={k:None for k in ("first_served","first_update","first_exact_influence","first_material_influence")}
            def location(j):
                ii=int(idx[j])
                return dict(timestamp=r["t"][ii].isoformat(),case=ii+1,route=node,local_visit=int(j)+1)
            nine.subset(observed,{**location(j),"subsequent_visits":len(idx)-j-1})
            for h in range(j+1,len(idx)):
                i=int(idx[h]);s=1-2*r["y"][i];k=int(widths[h]);w=tr.weights[h,:k]
                partial=0.
                for t,(m,v) in enumerate(zip(tr.selected[:k],w,strict=True)):
                    if t!=pos: partial+=v*r["X"][i,pairs[m][0]]*r["X"][i,pairs[m][1]]
                ablated=tr.main_eta[h]+partial;change=eight.sigmoid(tr.eta[h])-eight.sigmoid(ablated)
                delta+=np.logaddexp(0,s*tr.eta[h])-np.logaddexp(0,s*ablated)
                if first["first_served"] is None:
                    assert w[pos]==0. and change==0.;first["first_served"]=location(h)
                aft=tr.after_weights[h,pos]
                if aft!=w[pos] and first["first_update"] is None:
                    first["first_update"]={**location(h),"before":w[pos],"after":aft}
                for field,yes in (("first_exact_influence",change!=0.),("first_material_influence",abs(change)>=1e-12)):
                    if yes and first[field] is None:first[field]={**location(h),"coefficient":w[pos],"delta_probability":change}
            for field,expected in first.items():
                if expected is None:assert observed[field] is None
                else:
                    for k,v in expected.items():
                        if isinstance(v,(float,np.floating)):close(observed[field][k],v,1e-10)
                        else:assert observed[field][k]==v,(a,node,pid,field,k)
            close(delta,observed["same_state_ablated_loss_difference_nats"],1e-8)
        ending=doc["policies"][a]["routes"][key]["terminal_window"]
        stopped=nad>=min(4,D)
        age=0 if stopped or not tr.nominations else len(idx)-tr.nominations[-1]["at"]
        nominee=None if stopped else list(pairs[tr.nominations[-1]["pair"]])
        nine.subset(ending,dict(kind="stopped" if stopped else "probe",age=age,slot=nominee,candidate_pair=nominee,
                                route_visit=len(idx)))
        assert regime["partial_windows"][key]==(ending if age else None)
        if not stopped:
            close(ending["log_e5"],tr.log5[-1] if age else 0.)
            close(ending["log_e4"],tr.log4[-1] if age else 0.)
        censored+=int(age>0)
        epsilon=max(epsilon,tr.peak_sketch_error)
    assert not events
    for (i,node,e),record in zip(sorted(serial),doc["policies"][a]["tests"],strict=True):
        nine.subset(record,dict(case=i+1,timestamp=r["t"][i].isoformat(),route=node,local_visit=e["at"],
                    start_local_visit=e["start"],age=64,pair_id=e["pair"],status="admit" if e["admit"] else "reject"))
        close(record["log_e5"],e["log_e5"]);close(record["log_e4"],e["log_e4"])
    tot.update(peak_nomination_workspace_bound_bytes=peak_pool*(104 if a=="compressed" else 24 if a=="exact" else 0),
               forecast_calls=n,update_calls=n,issued_predictions=n,forecast_bit_reads=45*n,validation_bit_reads=45*n,
               main_slope_updates=45*n,intercept_updates=n,accumulator_updates=n,
               served_product_operand_reads=2*tot["served_pair_products"],shadow_product_operand_reads=2*tot["shadow_pair_products"])
    for k in ("shadow_component_forecasts","shadow_mixture_terms","shadow_evidence_updates"):tot[k]=5*tot["shadow_pair_products"]
    room0=(nr*47+n0*5)*8+sum(fixed_bytes.values())+static["dictionary_id_bytes"]
    room=peak=room0
    for t,v in sorted(byte_deltas.items()):
        room+=v;peak=max(room,peak)
    def check(state,start):
        nums=Counter() if start else tot.copy()
        if start:nums.update(nominations=n0,evidence_resets=n0,evidence_reset_writes=5*n0)
        nums.update(state_array_bytes=room0 if start else room,peak_state_array_bytes=room0 if start else peak,
                    parameter_count=46*nr+(0 if start else tot["admissions"]),block=64,width=45,**static)
        for k,v in state.items():
            if isinstance(v,int):assert nums[k]==v,(a,k,v,nums[k])
        assert state["eligible_pair_counts"]==keys
    check(opening,True);check(regime,False)
    return dict(nominations=tot["nominations"],closed=tot["reviews"],admissions=tot["admissions"],partial=censored,
                probe_rows=tot["shadow_pair_products"],served_pair_products=tot["served_pair_products"],peak_state_bytes=peak,
                ranked_pairs=tot["ranked_pairs"],max_covariance_projection_discrepancy=epsilon)


def fixed_and_inherited(doc,r):
    mapping=dict(raw64="lex64",raw_early="early",filtered64="lex64",filtered_early="early")
    data=dict(doc)
    for s in ("initial","final","policies"):
        data[s]={**doc[s],**{dest:doc[s][source] for dest,source in mapping.items()}}
    ctx={node:{**c,"by_arm":{dest:c["paths"][src] for dest,src in mapping.items()}} for node,c in r["ctx"].items()}
    r9view={**r,"ctx":ctx}
    nine.fixed_resources(data,r9view)
    result={original:nine.policy_checks(data,r9view,alias) for original,alias in (("lex64","filtered64"),("early","filtered_early"))}
    nr=len(r["ctx"]);cut=r["cut"];n=len(r["y"])
    for stage,steps in (("initial",0),("final",n)):
        fm=doc[stage]["fm"]
        expected=dict(issued_predictions=steps,forecast_calls=steps,update_calls=steps,forecast_bit_reads=45*steps,
                      validation_bit_reads=45*steps,main_slope_updates=45*steps,intercept_updates=steps,
                      accumulator_updates=steps,parameter_count=91*nr,optimizer_scalar_count=46*nr,
                      state_array_bytes=8*137*nr,peak_state_array_bytes=8*137*nr,ticket_array_bytes_per_forecast=45,width=45)
        for k,v in fm.items():
            if not isinstance(v,int):continue
            expected_value=steps if k=="factor_projection_squares" else 45*steps if k.startswith("factor_") else expected.get(k,0)
            assert v==expected_value,(k,v,expected_value)
        for key,v in fm["warm"].items():
            if key.startswith("fit_factor_"):
                assert v==(cut if key=="fit_factor_projection_squares" else 45*cut)
        nine.subset(fm["warm"],dict(fit_visits=cut,fit_predictions=cut,fit_main_slope_updates=45*cut,
                    initial_factor_draws=45*nr,fit_main_bit_reads=45*cut,fit_accumulator_updates=cut,fit_bias_updates=cut))
    return result


def filter_work(doc,r):
    expected=Counter();parents={}
    for k,(_,left) in r["routers"].items():
        parents[left]=parents[left+1]=k
    for node,c in r["ctx"].items():
        n=len(c["grid"]);rank=1+sum(v-1 for v in c["dims"])
        k=len(c["allowed"]);p=node;dep=0
        while p in parents:p=parents[p];dep+=1
        resource=dict(routed_grid_states=n,signed_grid_coordinates=45*n,main_design_entries=46*n,
            float_svd_matrices=1,float_svd_rows=n,float_svd_columns=46,float_projection_blocks=21,pair_columns=990,
            pair_products=990*n,product_operand_reads=1980*n,float_projection_inner_product_terms=1980*n*rank,
            float_max_residual_entries=990*n,exact_factor_basis_rank_checks=4,exact_anchor_combinations=990*n,
            exact_unary_anchor_lookups=3960*n,exact_redundancies_certified=990-k,retained_id_bytes=16*k)
        assert resource==doc["dictionary"]["routes"][str(node)]["logical_work"]
        expected.update(resource);expected["grid_router_predicate_decisions"]+=dep*n
    expected.update(grid_states_enumerated=7776,grid_signed_predicates_materialized=7776*45,
                    all_route_candidate_classifications=len(r["ctx"])*990)
    assert expected==doc["dictionary"]["work"]


def native_resources(control,inputs,r):
    dates,base,z,y,cut,routes,warm,tree=inputs
    def reads(level,size):
        lo=0;hi=size;n=0
        while lo<hi:
            mid=(lo+hi)//2;n+=1
            if level>mid:lo=mid+1
            else:hi=mid
        return n
    occupancy=np.zeros(2458,bool);warm_keys=0;keys=set()
    bounds=(0,1,10,226,250,298,730,2458)
    levels=("root","lag","lag_hour","hour","hour_work","lag_hour_work","lag_hour_work_quarter")
    for phase,start,stop in (("warm",0,cut),("initial",cut,cut),("final",cut,len(y))):
        count=np.zeros(2458,int);cold=np.zeros(2458,int);binary_reads=0
        for i in range(start,stop):
            t=dates[i];h=t.hour;m=t.month
            w=int(t.weekday()<5);day=0 if w else t.weekday()-4
            lag=8 if z[i,-1]>0 else int((z[i,37:44]>0).sum())
            keys.update([(0,),(1,h),(2,m),(3,day),(4,lag),(5,h,w),(6,h,lag),(7,m,lag)])
            joint=(lag*24+h)*2+w;quarter=(m-1)//3
            cells=[0,1+lag,10+lag*24+h,226+h,250+2*h+w,298+joint,730+4*joint+quarter]
            count[cells]+=1;cold[cells]+=~occupancy[cells];occupancy[cells]=True
            binary_reads+=reads(h,23)+(0 if lag==8 else reads(lag,7))+4
        n=stop-start;reads_all=7*n;hits=int(reads_all-cold.sum())
        fg=control[phase]["prior_ftrl"]
        nine.subset(fg,dict(forecast_calls=n,update_calls=n,forecast_tag_reads=8*n,update_tag_reads=8*n,
                            ftrl_state_keys=len(keys),state_array_bytes_lower_bound=24*len(keys)))
        tab=control[phase]["prior_table"]
        gates=int(occupancy[1:730].sum())+3*int(occupancy[0]);used=int(occupancy.sum())
        nine.subset(tab,dict(forecast_calls=n,update_calls=n,physical_bit_reads=binary_reads,count_estimates=reads_all,
                    positive_negative_counter_reads=2*reads_all,count_increments=reads_all,posterior_mixes=8*n,
                    mixture_log_odds_updates=8*n,cell_visits=reads_all,prelabel_cell_hits=hits,
                    prelabel_unseen_cells=int(cold.sum()),cell_visits_by_id=count.tolist(),prelabel_unseen_visits_by_id=cold.tolist(),
                    allocated_count_cells=2458,occupied_count_cells=used,allocated_mixture_odds=732,occupied_mixture_odds=gates,
                    allocated_numeric_bytes=8*(2458+732),occupied_numeric_bytes=8*(used+gates),state_array_bytes=8*(2458+732)))
        for k,lo,hi in zip(levels,bounds[:-1],bounds[1:],strict=True):
            visits=int(count[lo:hi].sum());miss=int(cold[lo:hi].sum())
            assert tab["per_level"][k]==dict(visits=visits,hits=visits-miss,unseen=miss)
    reads_by_route=0
    for row in z[cut:]:
        node=0
        while node in tree:
            k,ch=tree[node];node=ch+int(row[k]>0);reads_by_route+=1
    n=len(y)-cut;share=sum(len(c["indices"])//64 for c in r["ctx"].values())
    for arm in ("prior_full_share","prior_additive4","prior_dense_common_clock"):
        w=control["final"][arm]
        nine.subset(w,dict(forecast_calls=n,update_calls=n))
        if arm=="prior_full_share":
            nine.subset(w,dict(served_candidate_forecasts=45*n,served_candidate_updates=45*n,offset_weight_updates=46*5*n,
                     mixture_score_updates=46*n,share_boundaries=share,forecast_route_bit_reads=reads_by_route,
                     forecast_selected_bit_reads=45*n,cached_candidate_side_reads_at_update=45*n))
        elif arm=="prior_additive4":
            nine.subset(w,dict(additive_dot_product_terms=4*n,additive_slope_updates=4*n,additive_bias_updates=n,
                          additive_common_accumulator_updates=n,forecast_route_bit_reads=reads_by_route))
        else:
            nine.subset(w,dict(served_candidate_forecasts=3*n,served_candidate_updates=3*n,mixture_score_updates=4*n,
                         mixture_forecast_terms=4*n,share_transitions=share,mixture_transition_entries=4*share,
                         forecast_route_decisions=reads_by_route,update_route_decisions=reads_by_route))
            assert w["proposal_forecasts"]==w["proposal_updates"] and w["candidate_forecasts"]==3*n+w["proposal_forecasts"]
            assert w["offset_weight_updates"]==5*(4*n+w["proposal_forecasts"])
    return {"table_cells_checked_per_phase":2458,"historical_controls":len(NATIVE),"held_router_decisions":reads_by_route}


def timing(timers,n):
    for report,arms,increment,native in ((timers,MODERN,3,False),(timers["historical_control_timing"],NATIVE,2,True)):
        assert len(report["passes"])==3
        for i,t in enumerate(report["passes"]):
            j=(i*increment)%len(arms)
            assert t["order"]==list(arms[j:]+arms[:j])
        for a in arms:
            for key,units,div in (("commission_s",["commission_ns"],1e9),("forecast_us",["forecast_ns"],n*1000),
                                  ("update_us",["update_ns"],n*1000),("total_us",["forecast_ns","update_ns"],n*1000)):
                values=[sum(t["operation_ns"][a][k] for k in units)/div for t in report["passes"]]
                assert min(values)>0
                median=statistics.median(values)
                if native:
                    obs=report["summary"][a][key]
                    close(obs["median"],median,1e-9);assert obs["range"]==[min(values),max(values)]
                else:close(report["summary"][a][key],median,1e-9)


def verify():
    if not __debug__:raise RuntimeError("Verification requires enabled assertions")
    assert fixture() and boundary_fixture()
    assert Path(eight.__file__).resolve()==COORD/"round_08/evaluation/verify.py"
    assert Path(sys.modules[eight.audit.traffic_stream.__module__].__file__).resolve()==COORD/"checks/replay_traffic.py"
    lockpaths=[HERE/"protocol_lock.json",HERE/"source/source_lock.json",HERE/"source/implementation_lock.json",HERE/"implementation_lock.json"]
    locks={};adapted=[]
    for f in lockpaths:
        v=json.loads(f.read_bytes())
        for name,sha in v["sha256"].items():
            path=ROOT/name;live=digest(path)
            if live!=sha and path==HERE.parent/"prototype/API.md":
                saved=HERE/"registration/prototype_api.md"
                assert path.read_bytes().startswith(saved.read_bytes()) and digest(saved)==sha
                adapted.append(dict(registered=name,live_sha256=live,original_sha256=sha,effective_sha256=digest(saved),
                                    effective_file=str(saved.relative_to(ROOT))))
            else:assert live==sha,(f,name)
        locks[str(f.relative_to(HERE))]=digest(f)
    assert list(locks.values())[0]=="33847cf1e94b6b49e9b304c209d28d38e02eb6216c174fee3928dc5cd5b14e47"
    assert list(locks.values())[-1]=="39b872a40b003f7cf718c549bb0f61436ead41cea54361465c158e9187b78c85"
    result=HERE/"results.json";time=HERE/"timing.json";allocation=HERE/"allocations.json"
    doc=json.loads(result.read_bytes());clocks=json.loads(time.read_bytes())
    assert doc["protocol_sha256"]==locks["protocol_lock.json"] and doc["source_protocol_sha256"]==locks["source/source_lock.json"]
    assert doc["implementation_sha256"]==locks["implementation_lock.json"]
    src_meta=json.loads((HERE/"source/source_receipt.json").read_bytes())
    start=datetime.fromisoformat(src_meta["request_start_utc"])
    for path in lockpaths[:2]:
        assert datetime.fromisoformat(json.loads(path.read_bytes())["locked_utc"])<start
    inputs,source,banks=source_inputs()
    coverage=json.loads((HERE/"source/coverage.json").read_bytes())
    assert source["sample_sha256"]==coverage["sample_sha256"]
    for phase,d in source["coverage"].items():nine.subset(coverage["phases"][phase],d)
    r=reconstruct(inputs,banks);n=len(r["y"]);cut=r["cut"]
    assert n==doc["n"] and cut==doc["warm_n"]
    w=HERE/"ledgers/seattle_warm.csv.gz";p=HERE/"ledgers/seattle.csv.gz"
    assert doc["ledger_sha256"]==digest(p) and doc["warm_ledger_sha256"]==digest(w)
    witness_max=nine.warm_witness(doc,w,inputs)
    prob,eta,scores,precision=ledger(r,p)
    h=hashlib.sha256(np.column_stack([prob[a] for a in MODERN]+[eta[a] for a in MODERN]).astype(">f8").tobytes()).hexdigest()
    assert doc["forecast_logit_sha256"]==h
    shared=doc["shared_work"]
    nine.subset(shared,dict(final_ftrl_keys=source["final_ftrl_keys"],ftrl_tag_reads=(n+cut)*8,
                ftrl_tag_updates=(n+cut)*8,predicate_bits_materialized=(n+cut)*45,
                warm_candidate_updates=45*cut,bank_route_visits={str(k):len(c["indices"]) for k,c in r["ctx"].items()},
                router_splits={str(k):list(pair) for k,pair in r["routers"].items()}))
    assert len(r["routers"])<31
    ctrl=doc["control_receipt"];assert ctrl["n"]==n and ctrl["warm_n"]==cut
    for a in NATIVE:
        assert hashlib.sha256(prob[a].astype(">f8").tobytes()).hexdigest()==ctrl["issued_sha256_be_float64"][a]
        close(ctrl["loss_nats"][a],math.fsum(scores[a]),1e-8)
    assert ctrl["identical_passes"]==doc["identical_passes"]==3
    output=outcome_checks(doc,r,prob,scores)
    filter_work(doc,r)
    geometry=geometric_checks(doc,r)
    policies=fixed_and_inherited(doc,r)
    for a in NEW: policies[a]=new_work(doc,r,a)
    for a in GROW:policies[a]["nominations_checked"]=nominations(doc,r,a)
    native_work=native_resources(ctrl,inputs,r)
    timing(clocks,n)
    alloc=json.loads(allocation.read_bytes())
    assert set(alloc["arms"])==set(MODERN)
    for costs in alloc["arms"].values():assert all(v>=0 for v in costs.values()) and costs["warm_peak_above_start_bytes"]>=costs["postwarm_current_above_start_bytes"]
    return dict(verified=True,verifier_sha256=digest(Path(__file__)),locks=locks,documentary_lock_resolution=adapted,
                results_sha256=digest(result),timing_sha256=digest(time),allocations_sha256=digest(allocation),
                ledger_sha256=digest(p),warm_ledger_sha256=digest(w),forecast_logit_sha256=h,
                warm_n=cut,n=n,source=source,geometry=geometry,native_work=native_work,all_policy_probabilities_checked=n*len(prob),
                precision={**precision,"max_abs_warm_prelabel_logit_error":witness_max},outcomes=output,policies=policies,
                timing_scope="Pass order and medians recomputed from stored measurements. Allocation receipt checked for internal consistency. Absolute elapsed time and traced bytes are host measurements.")


def main():
    parser=argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--output",type=Path,help="Write the receipt only if all checks pass; otherwise print JSON.")
    parser.add_argument("--fixtures",action="store_true",help="Use only generated examples; do not open either source edition.")
    args=parser.parse_args()
    if args.fixtures:print(json.dumps({"fixture":fixture(),"closing_label_and_factor":boundary_fixture()}));return
    output=json.dumps(verify(),indent=2,allow_nan=False)+"\n"
    if args.output:args.output.write_text(output)
    else:print(output,end="")


if __name__=="__main__":main()
