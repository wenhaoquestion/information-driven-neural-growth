"""Independent immediate-feedback replay of triggered second-factor births on Seattle hours."""
import argparse
from collections import Counter,defaultdict
from dataclasses import dataclass
from datetime import datetime,timedelta,timezone
import gzip
import csv
import hashlib
import importlib.util
import itertools
import json
import math
from pathlib import Path
import random
import statistics
import sys
from zipfile import ZipFile
from zoneinfo import ZoneInfo

import numpy as np


HERE=Path(__file__).resolve().parent
COORD=HERE.parents[1]
ROOT=COORD.parents[1]
TEN=COORD/"round_10/evaluation"
sys.dont_write_bytecode=True
spec=importlib.util.spec_from_file_location("r10_independent_numerics",TEN/"verify.py")
ten=importlib.util.module_from_spec(spec);sys.modules[spec.name]=ten;spec.loader.exec_module(ten)
nine=ten.nine
eight=nine.previous
pairs=nine.PAIRS
offsets=np.arange(-2.,3.)
threshold=math.log(10.)
rho=-math.expm1(-math.log(2.)/256.)


def seeds(route,width,allowed,roster):
    choices=random.Random(916271+int(route))
    ends=np.array([p[choices.getrandbits(1)] for p in roster])
    possible=sorted({v for j in allowed for v in roster[j]})
    blind=random.Random(915271+int(route)).choice(possible) if possible else None
    def init(k):
        rng=random.Random(k+int(route))
        return np.array([rng.uniform(-.05,.05) or .025 for _ in range(width)])
    return ends,blind,init(913271),init(914271)


@dataclass
class Gate:
    probe:np.ndarray
    age:np.ndarray
    evidence:np.ndarray
    log4:np.ndarray
    candidate_score:np.ndarray
    reviews:list
    nominations:list
    birth:int|None
    pair:int|None


def gate(eta,z,labels,allowed,roster):
    """Offline scanning is equivalent to the common decision while the rank-one parent still serves."""
    n=len(labels);ix=np.array([roster[i] for i in allowed],dtype=int).reshape(-1,2)
    probe=np.full(n,-1,int);ages=np.zeros(n,int);ev=np.full(n,np.nan);e4=ev.copy();ranked=ev.copy()
    stat=np.zeros(len(allowed));noms=[];reviews=[];born=None;pair=None
    if not allowed:return Gate(probe,ages,ev,e4,ranked,reviews,noms,born,pair)
    candidate=0;lv=0
    while lv<n:
        pid=allowed[candidate];start=lv
        k=roster[pid];end=min(n,lv+64);r=np.arange(lv,end)
        x=z[lv:end]
        signs=x[:,k[0]]*x[:,k[1]]
        response=labels[lv:end];parent=eta[lv:end]
        s=1-2*response
        lr=np.logaddexp(0,s*parent)[:,None]-np.logaddexp(0,s[:,None]*(parent[:,None]+signs[:,None]*offsets))
        sums=np.cumsum(lr,axis=0)
        ev[r]=np.logaddexp.reduce(sums,axis=1)-math.log(5.)
        e4[r]=np.logaddexp.reduce(sums[:,[0,1,3,4]],axis=1)-math.log(4.)
        probe[r]=pid;ages[r]=np.arange(1,len(x)+1)
        for h in range(len(x)):
            p=eight.sigmoid(parent[h]);residual=int(response[h])-p
            stat=(1.-rho)*stat+(rho*residual)*(x[h,ix[:,0]]*x[h,ix[:,1]])
        lv=end
        if lv-start!=64:break
        admit=bool(ev[lv-1]>=threshold)
        reviews.append(dict(at=lv,start=start+1,pair=pid,admit=admit,log_e4=e4[lv-1],log_e5=ev[lv-1]))
        if admit:
            born=lv;pair=pid;break
        free=[i for i in range(len(allowed)) if i!=candidate] if len(allowed)>1 else [candidate]
        score=np.round(np.abs(stat[free]),12)
        at=int(np.argmax(score));candidate=free[at]
        ranked[lv-1]=score[at]
        noms.append(dict(at=lv,pair=allowed[candidate],eligible=len(free),score=float(score[at])))
    return Gate(probe,ages,ev,e4,ranked,reviews,[dict(at=0,pair=allowed[0],eligible=len(allowed),score=None),*noms],born,pair)


@dataclass
class Latent:
    eta: np.ndarray
    added: np.ndarray
    backbone: np.ndarray
    actual_update: np.ndarray
    child_change: np.ndarray
    final_factor: np.ndarray
    final_accumulator: np.ndarray


def latent(route,base,z,labels,mode="rank1",birth=None,anchor=None,pid=None,roster=None,check=False):
    width=z.shape[1]
    raw={s:random.Random(s+int(route)) for s in (913271,914271)}
    vectors=[np.array([raw[s].uniform(-.05,.05) or .025 for _ in range(width)]) for s in raw]
    parent=vectors[0];parent_acc=np.ones(width);other=vectors[1].copy() if mode=="dense" else np.empty(0)
    child_acc=np.ones(len(other));coef=0.;coef_acc=1.;explicit=False
    weights=np.zeros(width+1);main_acc=1.
    n=len(base);eta=np.empty(n);backbone=np.empty(n);added=np.zeros(n);trained=np.zeros(n,bool);moved=np.zeros(n)
    for i,(q,x,label) in enumerate(zip(base,z,labels,strict=True)):
        if birth is not None and i==birth:
            if mode=="pair":explicit=True
            else:
                other=np.zeros(width);other[anchor]=1/math.sqrt(width-1);child_acc=np.ones(width)
        first=float(parent@x)
        t=math.log(q)-math.log1p(-q)+weights[0]+float(weights[1:]@x)+.5*(first*first-float(parent@parent))
        backbone[i]=t
        if len(other):
            second=float(other@x)
            extra=.5*(second*second-float(other@other))
            if check:
                independently=math.fsum(other[a]*other[b]*int(x[a]*x[b]) for a,b in itertools.combinations(range(width),2))
                assert abs(extra-independently)<1e-12
            added[i]=extra
        elif explicit:
            a,b=roster[pid];sign=int(x[a]*x[b]);added[i]=coef*sign
        eta[i]=t+added[i]
        err=int(label)-eight.sigmoid(eta[i])
        pg=np.clip(err*(first*x-parent)-1.e-4*parent,-2.,2.)
        if len(other):
            cg=np.clip(err*(second*x-other)-1.e-4*other,-2.,2.)
            child_acc+=cg*cg
            increment=.1*cg/np.sqrt(child_acc)
            trained[i]=bool(np.any(increment))
            if birth is not None and i==birth:moved[i]=np.linalg.norm(increment)
            other+=increment
        elif explicit:
            cg=min(2.,max(-2.,err*sign-1e-4*coef));coef_acc+=cg*cg
            d=.1*cg/math.sqrt(coef_acc);coef+=d;trained[i]=bool(d);moved[i]=abs(d)
        parent_acc+=pg*pg;parent+=.1*pg/np.sqrt(parent_acc)
        main_acc+=err*err;step=.2*err/math.sqrt(main_acc);weights[0]+=step;weights[1:]+=step*x
    return Latent(eta,added,backbone,trained,moved,other,child_acc)


def normalized(base,z,y):
    width=z.shape[1];ij=np.array(list(itertools.combinations(range(width),2)));n=len(y)
    slopes=np.zeros(width+1);w=np.zeros(len(ij));acc=1.
    rate=.2*math.sqrt((width+1)/(width+1+len(ij)));eta=np.empty(n)
    for i,(q,x,label) in enumerate(zip(base,z,y,strict=True)):
        cross=x[ij[:,0]]*x[ij[:,1]]
        parent=math.log(q)-math.log1p(-q)+slopes[0]+float(slopes[1:]@x)
        eta[i]=parent+np.cumsum(w*cross)[-1]
        err=int(label)-eight.sigmoid(eta[i]);acc+=err*err
        step=rate*err/math.sqrt(acc)
        slopes[0]+=step;slopes[1:]+=step*x;w+=step*cross
    return eta


def fixture():
    J=6;roster=list(itertools.combinations(range(J),2));allowed=list(range(len(roster)));route=11
    endpoint,blind,_,_=seeds(route,J,allowed,roster)
    rng=np.random.default_rng(44012);z=(2*rng.integers(2,size=(240,J))-1).astype(np.int8)
    y=(z[:,0]*z[:,1]==1).astype(int);q=np.full(len(z),.5)
    rank1=latent(route,q,z,y)
    result=gate(rank1.eta,z,y,allowed,roster)
    assert result.birth==64 and result.pair==0 and np.all(result.probe[64:]==-1)
    for mode,coord in (("selected",endpoint[0]),("blind",blind),("pair",None)):
        derived=latent(route,q,z,y,mode,64,coord,0,roster,check=True)
        assert np.array_equal(derived.eta[:65],rank1.eta[:65]) and derived.added[64]==0. and derived.actual_update[64]
        assert np.any(derived.eta[65:]!=rank1.eta[65:])
    for signs in itertools.product((-1.,1.),repeat=J):
        v=np.zeros(J);v[endpoint[0]]=1./math.sqrt(J-1)
        assert (v@signs)**2==v@v
    null=gate(np.zeros(65),np.ones((65,J),np.int8),np.arange(65)%2,[0],roster)
    assert null.birth is None and null.age[-1]==1 and null.probe[-1]==0 and null.nominations[-1]["at"]==64
    empty=gate(np.zeros(3),z[:3],y[:3],[],roster);assert not empty.nominations and np.all(empty.probe==-1)
    return True


def source_records():
    bounds=[datetime(y,1,1) for y in (2017,2021,2023,2025)]
    folders=(nine.HERE/"new_source",TEN/"source",HERE/"source")
    source_hashes=[];records={};archive_rows=[]
    for j,(lo,hi,folder) in enumerate(zip(bounds[:-1],bounds[1:],folders,strict=True)):
        proof=json.loads((folder/"source_receipt.json").read_bytes())
        path=folder/proof["preserved_file"];raw,count,sha=ten.collect_archive(path,lo,hi)
        assert ten.digest(path)==proof["gzip_sha256"] and sha==proof["raw_response_sha256"]
        assert not set(raw).intersection(records);records.update(raw);source_hashes.append(sha);archive_rows.append(count)
    assert source_hashes[:2]==["8ebc6a71748d1e3881ebe4f2f9860964c8eaae44a1141588d18181c497c8d1e5",
                              "7862f523545d6a8b86c0765ab6e01e457f0569777f80d10f4aa2b94aed11e58d"]
    zone=ZoneInfo("America/Los_Angeles");hour=timedelta(hours=1)
    physical=defaultdict(list)
    first=bounds[0].replace(tzinfo=zone).astimezone(timezone.utc)
    last=bounds[-1].replace(tzinfo=zone).astimezone(timezone.utc)
    for i in range((last-first)//hour):
        u=first+i*hour;physical[u.astimezone(zone).replace(tzinfo=None)].append(u)
    coverage=defaultdict(Counter);times=[];labels=[];bits=[];values={};h=hashlib.sha256();seams={}
    for i in range((bounds[-1]-bounds[0])//hour):
        wall=bounds[0]+i*hour;held=wall>=bounds[-2]
        c=coverage["deployment" if held else "warm"];c["wall_hours"]+=1
        if len(physical[wall])!=1:
            c["ambiguous_hours" if physical[wall] else "nonexistent_hours"]+=1;continue
        rows=records.get(wall,())
        if len(rows)!=1:
            c["conflicting_unique_hour" if rows else "missing_record"]+=1;continue
        def valid(s):
            try:v=ten.Decimal(s)
            except (ten.InvalidOperation,ValueError):return None
            return int(v) if v.is_finite() and v>=0 and v==v.to_integral_value() else None
        total,side1,side2=map(valid,next(iter(rows)))
        if total is None:c["invalid_total"]+=1;continue
        if side1 is not None and side2 is not None and total!=side1+side2:c["total_mismatch"]+=1;continue
        u,=physical[wall];t=u.astimezone(zone);prev=values.get(u-hour);values[u]=total
        w=int(t.weekday()<5);yy=int(total>=100)
        z=list(map(int,[t.hour>=j for j in range(1,24)]+[t.month>=j for j in range(2,13)]+[w,t.weekday()==5,t.weekday()==6]
                    +[prev is not None and prev>=k for k in (25,50,100,150,200,300,450)]+[prev is None]))
        lag=8 if prev is None else sum(z[37:44]);day=0 if w else t.weekday()-4
        tags=((0,),(1,t.hour),(2,t.month),(3,day),(4,lag),(5,t.hour,w),(6,t.hour,lag),(7,t.month,lag))
        h.update((json.dumps([t.isoformat(),total,prev,z,tags,yy,int(held)],separators=(",",":"))+"\n").encode())
        times.append(t);labels.append(yy);bits.append(z)
        c.update(retained=1,positive=yy,missing_lag=int(prev is None),zero_count=int(total==0))
        if wall in bounds[1:3]:seams[t.isoformat()]=prev
    cut=coverage["warm"]["retained"];bit=np.asarray(bits,bool);y=np.asarray(labels,int)
    desc=dict(raw_sha256=source_hashes,archive_rows=archive_rows,sample_sha256=h.hexdigest(),coverage=dict(coverage),
              lag_at_new_edition=seams,first=times[cut].isoformat(),last=times[-1].isoformat())
    return times,bit,y,cut,desc


def input_source():
    times,bit,y,cut,desc=source_records()
    base,_,fkeys=eight.audit.direct_ftrl(times,bit,y,cut)
    desc["final_ftrl_keys"]=fkeys
    logits=np.log(base)-np.log1p(-base)
    coarse,contexts,warm_summary,relative=eight.audit.partition(bit,logits,y,cut,base)
    tree={}
    def route(row):
        node=0
        while node in tree:
            col,ch=tree[node];node=ch+int(row[col])
        return node
    for ev in warm_summary["route_splits"]:
        leaf=route(bit[ev["sample"]-1]);tree[leaf]=(ev["feature"],2*len(tree)+1)
    routes=np.array([route(v) for v in bit])
    return (times,base,2*bit.astype(np.int8)-1,y,cut,routes,warm_summary,tree),desc,(coarse,contexts,relative)


def route_models(inputs,banks):
    times,q,z,y,cut,routes,warm,tree=inputs
    old,contexts,_=banks
    n=len(y)-cut
    labels=("selected","blind","explicit","rank1","rank2","cut","exact","linear","full_scaled")
    eta={a:np.empty(n) for a in labels};visits=np.empty(n,int);ctx={}
    historical={a:np.empty(n) for a in ("prior_full_share","prior_additive4","prior_ftrl")}
    historical["prior_ftrl"]=-old[cut:,2]
    spec=importlib.util.spec_from_file_location("r7_route_verification",COORD/"round_07/evaluation/verify.py")
    seven=importlib.util.module_from_spec(spec);sys.modules[spec.name]=seven;spec.loader.exec_module(seven)
    historical["prior_additive4"],_,check=seven.additive(z>0,q,y,cut,warm)
    assert np.array_equal(check,routes[cut:])
    grid=eight.feasible_grid(tree)
    for node,g in grid.items():
        ix=np.flatnonzero(routes==node);nw=(ix<cut).sum();dep=ix[nw:];idx=dep-cut
        visits[idx]=np.arange(1,len(idx)+1)
        trace=seven.Trace.empty(n);seven.fixed("full_share",trace,cut,node,contexts[node],z>0,old)
        historical["prior_full_share"][idx]=trace.losses[idx]
        eligible,dims=nine.exact_dictionary(g);ends,blind,v1,v2=seeds(node,z.shape[1],eligible,pairs)
        state=latent(node,q[ix],z[ix],y[ix]);ref=state.eta[nw:];eta["rank1"][idx]=ref
        gate_path=gate(ref,z[dep],y[dep],eligible,pairs)
        birth=gate_path.birth;pid=gate_path.pair;anchor=ends[pid] if pid is not None else None
        branches={}
        for a,mode,installed,which in (("selected","selected",birth,anchor),("blind","blind",birth,blind),
                                       ("explicit","pair",birth,None),("rank2","dense",None,None),
                                       ("cut","blind",0 if blind is not None else None,blind)):
            branch=latent(node,q[ix],z[ix],y[ix],mode,None if installed is None else nw+installed,which,pid,pairs)
            eta[a][idx]=branch.eta[nw:]
            branches[a]=dict(extra=branch.added[nw:],backbone=branch.backbone[nw:],updated=branch.actual_update[nw:])
        exact_offsets=np.array([math.log(v)-math.log1p(-v) for v in q[ix]])
        linear=np.column_stack((np.ones(len(ix),np.int8),z[ix]))
        _,warm_state=eight.train_rows(exact_offsets[:nw],linear[:nw],y[ix[:nw]])
        linear_eta,_=eight.train_rows(exact_offsets,linear,y[ix])
        eta["linear"][idx]=linear_eta[nw:]
        ex=ten.search("exact",node,q[dep],z[dep],y[dep],warm_state,eligible,pairs)
        eta["exact"][idx]=ex.eta
        eta["full_scaled"][idx]=normalized(q[ix],z[ix],y[ix])[nw:]
        ctx[node]=dict(indices=idx,warm=nw,allowed=eligible,dims=dims,grid=g,gate=gate_path,birth=birth,
                       pair=pid,anchor=None if anchor is None else int(anchor),blind=blind,branches=branches,exact=ex)
    return dict(ctx=ctx,t=times[cut:],y=y[cut:],cut=cut,base=q[cut:],X=z[cut:],routes=routes[cut:],visits=visits,
                eta=eta,controls=historical,routers=tree)


def outcome_checks(doc,r,ps,scores):
    n=len(r["y"]);labels=r["y"].astype(bool)
    def compare(obs,idx):
        reference=ps["selected"][idx];y=labels[idx];nn=len(y)
        nine.subset(obs,dict(n=nn,positive=int(y.sum()),negative=int((~y).sum())))
        for a,v in scores.items():
            ten.close(obs["loss_nats"][a],math.fsum(v[idx]),2e-8)
            ten.close(obs["selected_minus_other_nats"][a],math.fsum(scores["selected"][idx]-v[idx]),2e-8)
            for t in (.2,.5,.8):
                q=ps[a][idx]>=t;ref=reference>=t
                switched=q!=ref;f=int(np.sum(q&~y));m=int(np.sum(~q&y))
                nine.subset(obs["actions"][a][f"{t:.2f}"],dict(alerts=int(q.sum()),false_alarms=f,misses=m,
                    switches_vs_selected=int(switched.sum()),added_alerts_vs_selected=int((q&~ref).sum()),
                    removed_alerts_vs_selected=int((~q&ref).sum()),
                    correct_on_switch_vs_selected=int((switched&(q==y)).sum()),weighted_cost=f*t+m*(1-t)))
    compare(doc,slice(None))
    months=defaultdict(list)
    for i,ts in enumerate(r["t"]): months[ts.strftime("%Y-%m")].append(i)
    for m,idx in months.items():compare(doc["months"][m],idx)
    years=defaultdict(list)
    for i,ts in enumerate(r["t"]):years[str(ts.year)].append(i)
    for yr,idx in years.items():compare(doc["years"][yr],idx)
    for k,c in r["ctx"].items():compare(doc["routes"][str(k)],c["indices"])
    for a,x in scores.items():
        for b,v in scores.items():
            d=math.fsum(x-v)
            ten.close(doc["paired_nats"][a][b],d,1e-8);ten.close(doc["paired_nats_per_1000"][a][b],1000*d/n,1e-8)
            if a in ("selected","rank2"):
                delta=np.abs(ps[a]-ps[b]);nz=np.flatnonzero(delta>=1e-12);at=int(np.argmax(delta))
                changes=doc["probability_changes"][a][b]
                nine.subset(changes,dict(different=int(np.sum(delta!=0)),materially_different=len(nz),
                            first_material_timestamp=r["t"][nz[0]].isoformat() if len(nz) else None,
                            max_at=r["t"][at].isoformat()))
                ten.close(changes["max_abs_delta"],delta[at],1e-14);ten.close(changes["mean_abs_delta"],float(delta.mean()),1e-14)
    d=math.fsum(scores["selected"]-scores["rank2"]);ten.close(doc["primary_selected_minus_rank2_nats"],d)
    return dict(primary_selected_minus_rank2_nats=d,years=len(years),months=len(months),paired_contrasts=len(scores)**2)


GATED=("selected","blind","explicit")
FACTOR=(*GATED,"rank1","rank2","cut")
NATIVE=("prior_ftrl","prior_additive4","prior_full_share")


def factor_accounting(r,doc):
    n=len(r["y"]);cut=r["cut"];nr=len(r["ctx"])
    result={}
    for a in FACTOR:
        gated=a in GATED;has_table=gated or a=="cut"
        endpoints=sum(len({v for q in c["allowed"] for v in pairs[q]}) for c in r["ctx"].values())
        E=sum(len(c["allowed"]) for c in r["ctx"].values());opened=sum(bool(c["allowed"]) for c in r["ctx"].values())
        biggest=max(len(c["allowed"]) for c in r["ctx"].values())
        for stage in ("initial","final"):
            end=stage=="final";rows=n if end else 0
            totals=Counter()
            extra_params=0;changes=Counter()
            position={};selected={};open_after=0;hist={};eligible={};visits={};checkpartial={}
            max_pool=0;nr_birth=0;seconds_live=0;scalar_live=0
            for node,c in r["ctx"].items():
                idx=c["indices"];m=len(idx) if end else 0;D=len(c["allowed"]);g=c["gate"]
                birth=g.birth if end and gated else None;born=birth is not None
                had=int(born);key=str(node)
                visits[key]=m;eligible[key]=D if has_table else 0
                selected[key]=[list(pairs[c["pair"]])] if a=="explicit" and born else []
                coord=c["blind"] if a=="cut" or (a=="blind" and born) else c["anchor"] if a=="selected" and born else None
                position[key]=coord;record=Counter()
                if gated and D:
                    nom=g.nominations if end else g.nominations[:1]
                    scored=nom[1:]
                    record.update(str(e["eligible"]) for e in nom)
                    max_pool=max(max_pool,max((e["eligible"] for e in scored),default=0))
                    active=g.birth if born else m
                    ended=g.reviews if end else []
                    partial=active%64
                    open_after+=int(not born)
                    totals.update(statistic_live_labels=active,exact_score_updates=active*D,exact_sign_products=active*D,
                        shadow_pair_products=active,shadow_product_operand_reads=2*active,shadow_component_forecasts=5*active,
                        shadow_mixture_terms=5*active,shadow_evidence_updates=5*active,stopped_gate_visits=m-active,
                        nominations=len(nom),nomination_pool_mask_reads=D*len(scored),scored_nominations=len(scored),
                        ranked_pairs=sum(e["eligible"] for e in scored),nomination_excluded_previous=len(scored)*int(D>1),
                        probe_blocks_started=(active+63)//64,closed_tests=len(ended),reviews=len(ended),
                        terminal_rejections=len(ended)-had,review_logsumexp_terms=5*len(ended),diagnostic_e4_terms=4*len(ended),
                        admissions=had,evidence_resets=len(nom),evidence_reset_writes=5*len(nom))
                    if partial:
                        pair=list(pairs[int(g.probe[-1])]);checkpartial[key]=dict(kind="probe",age=partial,
                            slot=pair,candidate_pair=pair,route_visit=m,log_e4=g.log4[-1],log_e5=g.evidence[-1])
                    else:checkpartial[key]=None
                    if born:
                        nr_birth+=1;changes[int(idx[birth-1])]+=(16 if a=="explicit" else 720)-40
                else:
                    checkpartial[key]=None
                    if gated:totals["stopped_gate_visits"]+=m
                hist[key]=dict(record)
                second=(a=="rank2" or (a=="cut" and D) or (born and a in ("blind","selected")))
                explicit=born and a=="explicit"
                seconds_live+=bool(second);scalar_live+=bool(explicit)
                actual=m if a=="rank2" or (a=="cut" and D) else m-birth if born and second else 0
                fresh=int(actual>0 and a!="rank2")
                new_rows=(m-birth) if explicit else 0
                totals.update(second_factor_forecasts=actual,second_factor_updates=actual,singleton_forecasts=fresh,
                    singleton_projection_scalar_products=fresh,explicit_pair_forecasts=new_rows,explicit_pair_updates=new_rows,
                    explicit_clip_coordinates=new_rows,explicit_ridge_coordinates=new_rows,explicit_accumulator_updates=new_rows,
                    served_pair_products=new_rows,served_pair_coefficient_updates=new_rows,served_product_operand_reads=2*new_rows)
            totals.update(parameter_count=91*nr+45*seconds_live+scalar_live,
                          optimizer_scalar_count=46*nr+45*seconds_live+scalar_live,
                          optimizer_bytes=8*(46*nr+45*seconds_live+scalar_live),ticket_array_bytes_per_forecast=45,
                          endpoint_bit_draws=990*nr*int(a=="selected"),endpoint_bit_bytes=990*nr*int(a=="selected"),
                          blind_coordinate_draws=opened*int(a in ("cut","blind")),
                          blind_endpoint_operand_reads=2*E*int(a in ("cut","blind")),
                          blind_distinct_endpoint_count=endpoints*int(a in ("cut","blind")),
                          birth_endpoint_lookups=nr_birth*int(a in ("selected","blind")),
                          factor_births=nr_birth*int(a in ("selected","blind")),explicit_births=nr_birth*int(a=="explicit"),
                          cut_installations=opened*int(a=="cut"),dictionary_id_bytes=16*E*int(gated),
                          statistic_bytes=8*E*int(gated),unserved_mask_bytes=E*int(gated),evidence_bytes=open_after*40,
                          peak_nomination_workspace_bound_bytes=24*max_pool,statistic_update_workspace_bound_bytes=10*biggest*int(gated))
            fore=rows+totals["second_factor_forecasts"]-totals["singleton_forecasts"];upd=rows+totals["second_factor_updates"]
            totals.update(forecast_calls=rows,update_calls=rows,issued_predictions=rows,forecast_bit_reads=45*rows,
                          validation_bit_reads=45*rows,main_slope_updates=45*rows,intercept_updates=rows,accumulator_updates=rows,
                          factor_projection_terms=45*fore,factor_norm_terms=45*fore,factor_projection_squares=fore)
            for k in ("factor_gradient_coordinates","factor_ridge_coordinates","factor_clip_coordinates","factor_accumulator_updates",
                      "factor_parameter_updates"): totals[k]=45*upd
            totals.update(ticket_sign_array_bytes_per_forecast=45,issued_ticket_array_bytes=45*rows+40*totals["shadow_pair_products"],
                          peak_issued_ticket_array_bytes=45*int(rows>0)+40*int(totals["shadow_pair_products"]>0))
            storage=137*8*nr+720*seconds_live+16*scalar_live+sum(totals[k] for k in (
                "dictionary_id_bytes","statistic_bytes","unserved_mask_bytes","endpoint_bit_bytes","evidence_bytes"))
            start=storage-sum(changes.values());peak=start
            for step,delta in sorted(changes.items()):
                start+=delta;peak=max(peak,start)
            totals.update(width=45,state_array_bytes=storage,peak_state_array_bytes=peak)
            observed=doc[stage][a]
            for k,v in observed.items():
                if isinstance(v,int):assert totals[k]==v,(a,stage,k,totals[k],v)
            nine.subset(observed,dict(route_visits=visits,selected=selected,birth_coordinates=position))
            if a!="rank1":
                nine.subset(observed,dict(eligible_pair_counts=eligible,eligible_pool_histogram=hist))
                for k,v in checkpartial.items():
                    now=observed["partial_windows"][k]
                    if v is None:assert now is None
                    else:
                        for field,value in v.items():
                            if field.startswith("log_"):ten.close(value,now[field])
                            else:assert value==now[field]
            w=observed["warm"]
            nine.subset(w,dict(fit_visits=cut,fit_predictions=cut,fit_pair_products=0,fit_main_bit_reads=45*cut,
                               fit_main_slope_updates=45*cut,fit_bias_updates=cut,fit_accumulator_updates=cut,
                               fit_pair_coefficient_updates=0,initial_factor_draws=45*nr*(2 if a=="rank2" else 1)))
            if a!="rank1":
                rows_commission=E if has_table else 0
                nine.subset(w,dict(commission_dictionary_pair_id_rows=rows_commission,commission_dictionary_index_writes=2*rows_commission,
                    commission_dictionary_array_bytes=16*rows_commission,commission_released_cut_dictionary_bytes=16*E*int(a=="cut"),
                    commission_endpoint_bit_draws=totals["endpoint_bit_draws"],commission_blind_coordinate_draws=totals["blind_coordinate_draws"],
                    commission_blind_endpoint_operand_reads=totals["blind_endpoint_operand_reads"],
                    commission_blind_distinct_endpoint_count=totals["blind_distinct_endpoint_count"]))
            for k,v in w.items():
                if k.startswith("fit_factor_"):
                    assert v==cut*(2 if a=="rank2" else 1)*(1 if k=="fit_factor_projection_squares" else 45)
            if end:
                result[a]=dict(births=nr_birth,parameter_count=totals["parameter_count"],peak_state_bytes=peak,
                               recorded_confirmations=totals["closed_tests"],tested_labels=totals["statistic_live_labels"],
                               ranked_pairs=totals["ranked_pairs"],second_factor_rows=totals["second_factor_updates"],
                               explicit_pair_rows=totals["explicit_pair_updates"])
    return result


def ledger(r,path):
    keys=tuple(r["eta"])+NATIVE;n=len(r["y"])
    p={a:np.empty(n) for a in keys};eta={a:np.empty(n) for a in r["eta"]}
    max_evidence=0.;max_component=0.
    with gzip.open(path,"rt",newline="") as file:
        reader=csv.DictReader(file)
        for i,row in zip(range(n),reader,strict=True):
            node=int(r["routes"][i]);j=int(r["visits"][i])-1;c=r["ctx"][node];g=c["gate"]
            assert (row["timestamp"],int(row["route"]),int(row["local_visit"]),int(row["sample"]),int(row["y"]))==(
                r["t"][i].isoformat(),node,j+1,i+1+r["cut"],int(r["y"][i]))
            assert r["base"][i]==float(row["base"])
            for a in keys:
                p[a][i]=float(row["p_"+a])
                if a in eta:
                    eta[a][i]=float(row["eta_"+a])
                    assert p[a][i]==eight.sigmoid(eta[a][i])
            confirmed=g.birth==j+1
            for col,value in (("confirmed_pair",g.pair),("selected_anchor",c["anchor"]),("blind_anchor",c["blind"])):
                assert row[col]==(str(value) if confirmed else "")
            for a in (*GATED,"exact"):
                tr=c["exact"] if a=="exact" else g
                pid=tr.probe[j]
                assert row[a+"_candidate"]==(str(pid) if pid>=0 else "")
                end=tr.age[j]==64
                value=tr.log5[j] if a=="exact" else g.evidence[j]
                assert row[a+"_exit"]==(("admitted" if value>=threshold else "rejected") if end else "")
                if end:
                    err=abs(float(row[a+"_log_e5"])-value);assert err<1e-9
                    max_evidence=max(max_evidence,err)
                else: assert row[a+"_log_e5"]==""
                if a!="exact":
                    bb=c["branches"][a]["backbone"][j]
                    effect=eight.sigmoid(r["eta"][a][i])-eight.sigmoid(bb)
                    difference=abs(float(row[a+"_rank1_component_eta"])-bb)
                    assert difference<1e-10
                    ten.close(float(row[a+"_new_structure_probability_effect"]),effect,1e-11)
                    max_component=max(max_component,difference)
            if g.birth is None or j<=g.birth:
                for a in GATED:
                    assert p[a][i]==p["rank1"][i] and eta[a][i]==eta["rank1"][i]
    err={a:float(np.max(abs(r["eta"][a]-v))) for a,v in eta.items()}
    for a,d in err.items():assert d<1e-9,(a,d)
    scores={a:np.logaddexp(0,(1-2*r["y"])*eta[a]) if a in eta else
            np.where(r["y"],-np.log(v),-np.log1p(-v)) for a,v in p.items()}
    base_error={a:float(np.max(np.abs(v-scores[a]))) for a,v in r["controls"].items()}
    for a,d in base_error.items():assert d<1e-8,(a,d)
    return p,eta,scores,dict(max_abs_logit_error=err,max_abs_native_row_loss_error=base_error,
                             max_abs_rank1_component_error=max_component,max_abs_confirming_log_evidence_error=max_evidence)


def birth_records(doc,r,p,eta):
    result={};prefix=0
    for node,c in r["ctx"].items():
        idx=c["indices"];m=len(idx);b=c["birth"];g=c["gate"];key=str(node);ev=doc["births"][key]
        valid=m if b is None else min(m,b+1);prefix+=valid
        nine.subset(ev,dict(route=node,scored_visits=m,common_prefix_rows=valid,eligible_pairs=len(c["allowed"]),
                            status="censored" if b is None else "opened",last_observed_timestamp=r["t"][int(idx[-1])].isoformat()))
        if b is None:
            assert ev["qualifying"] is None and ev["arms"]=={}
            result[key]=dict(right_censored=True,opportunities=m,matched_prefix=m)
            continue
        def location(j):
            ii=int(idx[j]);return dict(case=ii+1,local_visit=int(j)+1,timestamp=r["t"][ii].isoformat())
        pid=g.pair;trigger=ev["qualifying"];nine.subset(trigger,{**location(b-1),"pair":list(pairs[pid]),
            "pair_id":pid,"confirmation_start":b-63})
        ten.close(trigger["log_e5"],g.evidence[b-1])
        result[key]=dict(right_censored=False,opportunities=m,matched_prefix=valid,local_birth=b,
                         at=r["t"][idx[b-1]].isoformat(),pair=pid,selected_coordinate=c["anchor"],blind_coordinate=c["blind"],
                         later_visits=m-b)
        for a in GATED:
            arm=ev["arms"][a]
            coordinate={"selected":c["anchor"],"blind":c["blind"],"explicit":None}[a]
            nine.subset(arm,dict(coordinate=coordinate,later_visits=m-b))
            singleton=np.zeros(45)
            if coordinate is None:assert arm["initial_new_parameters"]==[0.,1.]
            else:
                singleton[coordinate]=1./math.sqrt(44.)
                nine.subset(arm["initial_new_parameters"],dict(coordinates=singleton.tolist(),accumulators=np.ones(45).tolist()))
            if b==m:
                assert all(arm[k] is None for k in ("first_training","first_material_influence","first_subsequent_issue"))
                continue
            future=idx[b:];loc=location(b)
            nine.subset(arm["first_subsequent_issue"],{**loc,"p":p[a][future[0]],"extra_logit":0.})
            update=arm["first_training"];nine.subset(update,loc)
            residual=int(r["y"][future[0]])-p[a][future[0]];x=r["X"][future[0]]
            assert update["residual"]==residual
            if coordinate is None:
                i,j=pairs[pid];grad=residual*x[i]*x[j];acc=1+grad*grad
                assert np.allclose(update["after"],[.1*grad/math.sqrt(acc),acc],rtol=0,atol=1e-14)
            else:
                grad=np.clip(residual*((singleton@x)*x-singleton)-1e-4*singleton,-2.,2.)
                acc=1.+grad*grad
                assert np.allclose(update["after"]["coordinates"],singleton+.1*grad/np.sqrt(acc),rtol=0,atol=1e-14)
                assert np.allclose(update["after"]["accumulators"],acc,rtol=0,atol=1e-14)
            bb=c["branches"][a]["backbone"][b:];extra=p[a][future]-np.array([eight.sigmoid(t) for t in bb])
            trajectory=p[a][future]-p["rank1"][future]
            for field,mask,change in (("first_exact_influence",extra!=0,extra),("first_material_influence",abs(extra)>=1e-12,extra),
                                      ("first_path_divergence",abs(trajectory)>=1e-12,trajectory)):
                hits=np.flatnonzero(mask)
                if not len(hits):assert arm[field] is None
                else:
                    j=hits[0];nine.subset(arm[field],location(b+j));ten.close(arm[field]["probability_effect"],change[j],1e-11)
                    if field=="first_material_influence":ten.close(arm[field]["new_logit_term"],eta[a][future[j]]-bb[j])
            s=1-2*r["y"][future]
            deployed=np.logaddexp(0,s*eta[a][future])
            ten.close(arm["same_state_extra_structure_loss_nats"],math.fsum(deployed-np.logaddexp(0,s*bb)),1e-8)
            ten.close(arm["trajectory_minus_rank1_nats"],math.fsum(deployed-np.logaddexp(0,s*eta["rank1"][future])),1e-8)
    return result,prefix


def search_records(r,schedules):
    lengths={}
    for a in (*GATED,"exact"):
        reports=schedules[a];tests=[];noms=[];h=Counter()
        for node,c in r["ctx"].items():
            idx=c["indices"];m=len(idx);D=c["allowed"]
            tr=c["exact"] if a=="exact" else c["gate"]
            for review in tr.reviews:
                j=review["at"]-1;i=idx[j];good=review["admit"]
                tests.append((int(i),dict(route=node,route_visit=j+1,step=int(i)+1,start_route_visit=j-62,age=64,
                    timestamp=r["t"][i].isoformat(),pair=list(pairs[review["pair"]]),status="admitted" if good else "rejected",
                    admitted=good),review))
            for e in tr.nominations:
                j=e["at"];step=int(idx[j-1])+1 if j else 0
                noms.append((step,int(node),dict(route=node,route_visit=j,step=step,pair=list(pairs[e["pair"]]),
                    eligible_count=e["eligible"],first_possible_local_visit=j+1),e["score"],e.get("unserved",len(D))))
                h[str(e["eligible"])]+=1
            if a=="exact":
                stopped=len(tr.selected)>=min(4,len(D));age=0 if stopped else m-tr.nominations[-1]["at"]
            else:
                stopped=not D or tr.birth is not None;age=0 if stopped else m-tr.nominations[-1]["at"]
            pid=None if stopped else tr.nominations[-1]["pair"]
            rows=reports["terminal_windows"][str(node)]
            nine.subset(rows,dict(route_visit=m,age=age,kind="stopped" if stopped else "probe",
                                  slot=list(pairs[pid]) if pid is not None else None,
                                  candidate_pair=list(pairs[pid]) if pid is not None else None))
            if not stopped:
                value=(tr.log5 if a=="exact" else tr.evidence)[-1] if age else 0.
                ten.close(rows["log_e5"],value);ten.close(rows["log_e4"],tr.log4[-1] if age else 0.)
            else:assert rows["log_e4"] is rows["log_e5"] is None
        assert h==reports["eligible_pool_histogram"]
        for (_,expected,v),obs in zip(sorted(tests),reports["tests"],strict=True):
            nine.subset(obs,expected);ten.close(obs["log_e5"],v["log_e5"]);ten.close(obs["log_e4"],v["log_e4"])
        order=sorted(reports["nominations"],key=lambda e:(e["step"],e["route"]))
        for (_,_,expected,score,unserved),obs in zip(sorted(noms),order,strict=True):
            nine.subset(obs,expected)
            if score is None:assert obs["score"] is None
            else:ten.close(obs["score"],score,1e-12)
            if expected["step"]:assert obs["unserved_count"]==unserved
        lengths[a]=dict(nominations=len(noms),reviews=len(tests))
    return lengths


def original_heads(doc,r):
    n=len(r["y"]);cut=r["cut"];nr=len(r["ctx"]);E=sum(len(c["allowed"]) for c in r["ctx"].values())
    initial_live=sum(bool(c["allowed"]) for c in r["ctx"].values());peak_pool=max(map(lambda c:len(c["allowed"]),r["ctx"].values()))
    for a in ("linear","full_scaled","exact"):
        k=990 if a=="full_scaled" else 0
        for stage in ("initial","final"):
            end=stage=="final";m=n if end else 0;s=doc[stage][a];charges=Counter()
            admitted=0;spent=0;resident=0;probed=0;started=0;closed=0;end_live=0;high=0;changes=Counter()
            for node,c in r["ctx"].items():
                tr=c["exact"];idx=c["indices"];D=len(c["allowed"]);key=str(node)
                used=tr.selected if a=="exact" and end else []
                if a=="exact":
                    expected=[list(pairs[j]) for j in used];admitted+=len(used);end_live+=len(used)<min(D,4)
                    if not end:
                        assert s["nominations"]==initial_live
                    else:
                        nom=tr.nominations[1:];nnew=len(nom);charged=sum(e["eligible"] for e in nom)
                        nn=int(np.sum(tr.probe>=0));nrw=len(tr.reviews);started+=int(np.sum(tr.age==1))
                        closed+=nrw;probed+=nn;resident+=int(tr.width.sum());spent+=nn*D
                        addsteps=[e["at"]-1 for e in tr.reviews if e["admit"]]
                        for j in addsteps:
                            extra=24-40*int(tr.width[j]+1==min(D,4));changes[int(idx[j])]+=extra
                        charges.update(slot_advances=nnew,nomination_excluded_previous=sum(e["eligible"]!=e["unserved"] for e in nom),
                            ranked_pairs=charged,nomination_pool_mask_reads=D*nnew,scored_nominations=nnew,
                            stopped_capacity_visits=len(idx)-nn,terminal_rejections=nrw-len(used),
                            admission_old_coefficient_copies=sum(tr.width[j] for j in addsteps),
                            admission_old_index_copies=2*sum(tr.width[j] for j in addsteps),
                            schedule_membership_comparisons=sum(D-e["unserved"] for e in nom))
                        high=max(high,max((e["eligible"] for e in nom),default=0));charges["nominations"]+=len(tr.nominations)
                else:expected=list(map(list,pairs)) if a=="full_scaled" else []
                assert s["selected"][key]==expected and s["route_visits"][key]==(len(idx) if end else 0)
            if a=="exact":
                total=charges["nominations"] if end else initial_live
                charges.update(nominations=initial_live if not end else 0,probe_blocks_started=started,reviews=closed,
                    evidence_resets=total,evidence_reset_writes=5*total,closed_tests=closed,admissions=admitted,
                    duration_full_visits=64*closed,diagnostic_e4_terms=4*closed,review_logsumexp_terms=5*closed,
                    shadow_pair_products=probed,shadow_product_operand_reads=2*probed,shadow_evidence_updates=5*probed,
                    shadow_component_forecasts=5*probed,shadow_mixture_terms=5*probed,
                    statistic_live_labels=probed,exact_score_updates=spent,exact_sign_products=spent,
                    peak_nomination_workspace_bound_bytes=24*high,statistic_update_workspace_bound_bytes=10*peak_pool,
                    dictionary_id_bytes=16*E,unserved_mask_bytes=E,statistic_bytes=8*E)
            served=k*m+resident;size0=(47+3*k)*8*nr+(25*E+40*initial_live if a=="exact" else 0)
            size=peak=size0
            for step,d in sorted(changes.items()):size+=d;peak=max(peak,size)
            charges.update(width=45,block=64,forecast_calls=m,update_calls=m,issued_predictions=m,forecast_bit_reads=45*m,
                           validation_bit_reads=45*m,intercept_updates=m,main_slope_updates=45*m,accumulator_updates=m,
                           served_pair_products=served,served_product_operand_reads=2*served,served_pair_coefficient_updates=served,
                           state_array_bytes=size,peak_state_array_bytes=peak,optimizer_bytes=8*nr,optimizer_scalar_count=nr,
                           parameter_count=(46+k)*nr+admitted)
            for ii,vv in s.items():
                if isinstance(vv,int):assert charges[ii]==vv,(a,stage,ii,charges[ii],vv)
            nine.subset(s["warm"],dict(fit_visits=cut,fit_predictions=cut,fit_main_bit_reads=45*cut,fit_pair_products=k*cut,
                fit_main_slope_updates=45*cut,fit_bias_updates=cut,fit_accumulator_updates=cut,fit_pair_coefficient_updates=k*cut))


def fixed_resources(doc,r,inputs):
    fm=doc["control_receipt"];n=len(r["y"]);warm=r["cut"];tree=r["routers"]
    for a in NATIVE:
        nine.subset(fm["initial"][a],dict(forecast_calls=0,update_calls=0))
        nine.subset(fm["final"][a],dict(forecast_calls=n,update_calls=n))
    nine.subset(fm["final"]["prior_ftrl"],dict(forecast_tag_reads=8*n,update_tag_reads=8*n))
    count=0
    for row in inputs[2][warm:]:
        node=0
        while node in tree:
            j,ch=tree[node];node=ch+int(row[j]>0);count+=1
    nine.subset(fm["final"]["prior_additive4"],dict(additive_slope_updates=4*n,additive_bias_updates=n,
            forecast_route_bit_reads=count,additive_dot_product_terms=4*n))
    nine.subset(fm["final"]["prior_full_share"],dict(served_candidate_forecasts=45*n,served_candidate_updates=45*n,
        offset_weight_updates=46*5*n,share_boundaries=sum(len(c["indices"])//64 for c in r["ctx"].values()),
        forecast_route_bit_reads=count,cached_candidate_side_reads_at_update=45*n))
    return count


def geometry(r,doc):
    h=hashlib.sha256()
    for node,c in sorted(r["ctx"].items()):
        key=str(node);ids=c["allowed"];chosen=set(ids);coords=[list(pairs[j]) for j in ids]
        assert coords==doc["allowed_pairs"][key]
        h.update(f"{node} {len(ids)}\n".encode());h.update(np.asarray(coords,dtype=">i8").tobytes())
        cert=doc["dictionary"]["routes"][key];rank=1+sum(n-1 for n in c["dims"])
        nine.subset(cert,dict(grid_states=len(c["grid"]),hour_month_day_lag_levels=c["dims"],main_rank_numeric=rank,
                   main_rank_exact=rank,retained=len(ids),redundant=990-len(ids),ambiguous=0,numeric_exact_disagreements=0))
        assert len(cert["classifications"])==990
        for i,(pid,kept,amb,resid,exact) in enumerate(cert["classifications"]):
            assert i==pid and (i in chosen)==kept==(resid>1e-8) and exact==4*int(kept) and not amb
    assert doc["dictionary"]["retained_ids_sha256"]==h.hexdigest()
    ten.filter_work(doc,r)
    return h.hexdigest()


def timing(report,r):
    n=len(r["y"]);before=sum(len(c["indices"]) if c["birth"] is None else c["birth"] for c in r["ctx"].values())
    modern=(*GATED,"rank1","rank2","cut","exact","linear","full_scaled")
    for entry,arms in ((report,modern),(report["historical_control_timing"],NATIVE)):
        passes=entry["passes"];assert len(passes)==3
        for a in arms:
            for key,cols,units in (("commission_s",["commission_ns"],1e9),("forecast_us",["forecast_ns"],1000*n),
                ("update_us",["update_ns"],1000*n),("total_us",["forecast_ns","update_ns"],1000*n)):
                values=[sum(v["operation_ns"][a][s] for s in cols)/units for v in passes]
                assert min(values)>0
                t=entry["summary"][a][key]
                if isinstance(t,dict):
                    ten.close(t["median"],statistics.median(values),1e-9)
                    assert t["range"]==[min(values),max(values)]
                else:ten.close(t,statistics.median(values),1e-9)
        for j,p in enumerate(passes):
            assert len(p["order"])==len(set(p["order"]))==len(arms)
            assert set(p["order"])==set(arms)
            if arms==modern:
                assert p["order"]==list(arms[3*j:]+arms[:3*j])
                for a in GATED:
                    op=p["operation_ns"][a]
                    assert op.get("prebirth_or_trigger_visits",0)==before and op.get("postbirth_visits",0)==n-before
                    for metric in ("forecast_ns","update_ns"):
                        assert op[metric]==op.get("prebirth_or_trigger_"+metric,0)+op.get("postbirth_"+metric,0)
        if arms==NATIVE:
            for a in arms:
                peaks=[entry["passes"][i]["operation_ns"][a]["standalone_warm_ns"]/1e9 for i in range(3)]
                expected=entry["summary"][a]["standalone_warm_s"]
                ten.close(expected["median"],statistics.median(peaks),1e-9)
                assert expected["range"]==[min(peaks),max(peaks)]
    return before


def verify():
    if not __debug__:raise RuntimeError("Independent verification requires enabled assertions.")
    assert fixture()
    assert Path(ten.__file__).resolve()==TEN/"verify.py"
    assert Path(sys.modules[eight.audit.traffic_stream.__module__].__file__).resolve()==COORD/"checks/replay_traffic.py"
    docs=[HERE/"protocol_lock.json",HERE/"source/source_lock.json",HERE/"source/implementation_lock.json",
          HERE.parent/"prototype/model_lock.json",HERE/"implementation_lock.json"]
    locks={}
    for path in docs:
        record=json.loads(path.read_bytes());locks[str(path.relative_to(COORD))]=ten.digest(path)
        for name,sha in record["sha256"].items():assert ten.digest(ROOT/name)==sha,(path,name)
    release=ten.digest(HERE/"implementation_lock.json")
    assert release=="cea134f2210af4d2a8b908497741750e040e85be7ca455d6060537c019243252"
    assert ten.digest(HERE/"protocol_lock.json")=="8b244dd939b2c02106c4435fe35332136e2118253c48f483f16ca292adb534ab"
    manifest=json.loads((HERE/"implementation_lock.json").read_bytes())
    execution=json.loads((HERE/"execution_receipt.json").read_bytes())
    assert execution["verified"] and execution["runner_exit"]==0 and execution["implementation_sha256"]==release
    assert ten.digest(HERE/"execution_files.zip")==manifest["package_sha256"]==execution["frozen_package_sha256"]
    for name,sha in execution["sha256"].items():assert ten.digest(HERE/name)==sha
    execution_files=manifest["sha256"]
    with ZipFile(HERE/"execution_files.zip") as package:
        omitted=set(execution_files)-set(package.namelist())
        assert len(omitted)==3 and all(name.endswith(".csv.gz") for name in omitted)
        assert len(set(package.namelist()))==len(package.namelist())
        for name in package.namelist():assert hashlib.sha256(package.read(name)).hexdigest()==execution_files[name]
    model=HERE.parent/"prototype/model_lock.json"
    assert ten.digest(model)==manifest["shared_model_lock_sha256"]
    with ZipFile(model.with_name("shared_model.zip")) as package:
        files={**json.loads(model.read_bytes())["sha256"],str(model.relative_to(ROOT)):ten.digest(model)}
        assert set(package.namelist())==set(files) and len(package.namelist())==len(files)
        for name,sha in files.items():assert hashlib.sha256(package.read(name)).hexdigest()==sha
    receipt=json.loads((HERE/"source/source_receipt.json").read_bytes())
    for path in (HERE/"source/source_lock.json",HERE/"protocol_lock.json"):
        assert datetime.fromisoformat(json.loads(path.read_bytes())["locked_utc"])<datetime.fromisoformat(receipt["request_start_utc"])
    resultfile=HERE/"results.json";timingfile=HERE/"timing.json";allocationfile=HERE/"allocations.json"
    doc=json.loads(resultfile.read_bytes());clock=json.loads(timingfile.read_bytes())
    assert doc["implementation_sha256"]==release and doc["protocol_sha256"]==ten.digest(HERE/"protocol_lock.json")
    inputs,source,banks=input_source()
    old=json.loads((HERE/"source/coverage.json").read_bytes())
    assert source["sample_sha256"]==old["sample_sha256"]
    for phase,count in source["coverage"].items():nine.subset(old["phases"][phase],count)
    r=route_models(inputs,banks)
    n=len(r["y"]);cut=r["cut"];ld=HERE/"ledgers/seattle.csv.gz";wl=HERE/"ledgers/seattle_warm.csv.gz"
    assert r["cut"]==doc["warm_n"] and n==doc["n"]
    assert ten.digest(ld)==doc["ledger_sha256"] and ten.digest(wl)==doc["warm_ledger_sha256"]
    with gzip.open(wl,"rt",newline="") as f:
        for i,v in zip(range(cut),csv.DictReader(f),strict=True):
            assert (v["timestamp"],int(v["route"]),float(v["base"]),int(v["y"]))==(inputs[0][i].isoformat(),inputs[5][i],inputs[1][i],inputs[3][i])
            assert v["bits"]=="".join(str(int(x>0)) for x in inputs[2][i])
    p,eta,scores,precision=ledger(r,ld)
    order=(*GATED,"rank1","rank2","cut","exact","linear","full_scaled")
    assert hashlib.sha256(np.column_stack([p[a] for a in order]+[eta[a] for a in order]).astype(">f8").tobytes()).hexdigest()==doc["forecast_logit_sha256"]
    shared=doc["shared_work"]
    assert len(r["routers"])<31
    nine.subset(shared,dict(warm_n=cut,warm_router_candidates_updated=45*cut,ftrl_reads_and_updates_each=8*(n+cut),
                final_ftrl_keys=source["final_ftrl_keys"],route_visits={str(k):len(c["indices"]) for k,c in r["ctx"].items()},
                router_splits={str(k):list(pair) for k,pair in r["routers"].items()}))
    for a in NATIVE:
        assert hashlib.sha256(p[a].astype(">f8").tobytes()).hexdigest()==doc["control_receipt"]["issued_sha256_be_float64"][a]
        ten.close(doc["control_receipt"]["loss_nats"][a],math.fsum(scores[a]),1e-8)
    outcomes=outcome_checks(doc,r,p,scores)
    dictionary=geometry(r,doc)
    births,prefix=birth_records(doc,r,p,eta)
    details=search_records(r,doc["search"])
    opened=sum(not v["right_censored"] for v in births.values())
    nine.subset(doc,dict(opened_routes=opened,censored_routes=len(r["ctx"])-opened,identical_passes=3))
    work=factor_accounting(r,doc)
    original_heads(doc,r)
    reads=fixed_resources(doc,r,inputs)
    billed_before=timing(clock,r)
    alloc=json.loads(allocationfile.read_bytes())["arms"]
    assert set(alloc)==set(order)
    for item in alloc.values():assert min(item.values())>=0 and item["warm_peak_above_start_bytes"]>=item["postwarm_current_above_start_bytes"]
    return dict(verified=True,verifier_sha256=ten.digest(Path(__file__)),results_sha256=ten.digest(resultfile),
                timing_sha256=ten.digest(timingfile),allocations_sha256=ten.digest(allocationfile),locks=locks,
                execution_package_sha256=manifest["package_sha256"],execution_receipt_sha256=ten.digest(HERE/"execution_receipt.json"),
                warm_ledger_sha256=ten.digest(wl),scored_ledger_sha256=ten.digest(ld),source=source,
                n=n,warm_n=cut,twelve_policy_predictions_checked=12*n,precision=precision,outcomes=outcomes,
                eligible_dictionary_sha256=dictionary,search=details,factor_work=work,
                routes_born=opened,routes_right_censored=len(births)-opened,common_prefix_rows_per_matched_arm=prefix,
                births=births,scored_native_router_feature_reads=reads,
                prebirth_including_trigger_timed_cases=billed_before,postbirth_timed_cases=n-billed_before,
                timing_scope="Recomputed medians and validated numerical work from the published three passes. Elapsed times and traced allocation peaks are machine measurements.")


def main():
    parser=argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--output",type=Path,help="Save the receipt only after all checks pass; otherwise print JSON.")
    parser.add_argument("--fixtures",action="store_true",help="Run only generated examples.")
    args=parser.parse_args()
    if args.fixtures:print(json.dumps({"generated_checks_passed":fixture()}));return
    text=json.dumps(verify(),indent=2,allow_nan=False)+"\n"
    if args.output:args.output.write_text(text)
    else:print(text,end="")


if __name__=="__main__":main()
