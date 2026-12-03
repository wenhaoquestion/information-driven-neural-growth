"""Independent likelihood, path and CLI checks. Writes only temporary state."""
import csv
from datetime import datetime, timedelta
from itertools import product
import io
import json
import math
from pathlib import Path
import subprocess
import sys
import tempfile
from zipfile import ZipFile

HERE = Path(__file__).resolve().parent
APP = HERE.parent
sys.dont_write_bytecode = True
sys.path.insert(0, str(APP))
from benchmark import LOCK
from branch import CalibratedGrowth
from state import DemandModel
import fcntl

GRID = (-2.,-1.,0.,1.,2.)
DENSE = [i/8 for i in range(-16,17)]


def close(actual, reference, atol=1e-9):
    if not math.isclose(actual, reference, rel_tol=0, abs_tol=atol):
        raise AssertionError(f"{actual!r} vs {reference!r} (tol={atol})")


def logsum(values):
    hi = max(values)
    return hi + math.log(sum(math.exp(x-hi) for x in values))


def offset_prob(p, shift):
    return 1./(1.+math.exp(-shift)*(1.-p)/p)


def bernoulli_log(p,y):
    return math.log(p) if y else math.log1p(-p)


def likelihood(obs, theta):
    return math.fsum(bernoulli_log(offset_prob(b,theta),y) for b,y,_ in obs)


def mle(obs):
    def score(x):
        return math.fsum(y-offset_prob(b,x) for b,y,_ in obs)
    if score(-2.)<=0.: return -2.
    if score(2.)>=0.: return 2.
    lo,hi=-2.,2.
    for _ in range(60):
        mid=(lo+hi)/2.
        if score(mid)>0.: lo=mid
        else: hi=mid
    return (lo+hi)/2.


def direct_numerator(obs, j):
    side_ll = []
    for bit in (0,1):
        group = [v for v in obs if v[2][j]==bit]
        side_ll.append([likelihood(group,g) for g in GRID])
    # Explicitly enumerate all 25 normalized joint alternatives.
    return logsum([l+r for l,r in product(*side_ll)])-math.log(25.)


def record(k):
    return (.1+.8*((17*k+3)%31)/30, int((k*11 + k//3) % 17 < 8),
            (k%2,(k//3)%2,(k%11>=3)))


def check_likelihoods():
    tree=CalibratedGrowth(3,cap=2,alpha=1e-90)
    obs=[]
    for k in range(1,80):
        b,y,bits=record(k)
        _,i=tree.forecast(b,bits)
        tree.update(b,bits,y,i)
        obs.append((b,y,bits))
        node=tree.nodes[0]
        base=likelihood(obs,0.)
        for actual,g in zip(node.null_grid,DENSE):
            close(actual,likelihood(obs,g)-base)
        upper=max(node.null_grid)+k/2048+base
        optimum=likelihood(obs,mle(obs))
        assert optimum-1e-10 <= upper <= optimum+k/2048+1e-10
        for j in range(3):
            numerator=direct_numerator(obs,j)
            stored=base+sum(logsum(side)-math.log(5.) for side in node.searches[j])
            close(stored,numerator)
    for y in (0,1):
        boundary=[(.27,y,(0,))]*17
        assert mle(boundary)==(-2. if y==0 else 2.)
        close(max(likelihood(boundary,g) for g in DENSE), likelihood(boundary,mle(boundary)))
    # Outcome-dependent next bases and bits still give total joint probability one.
    total=0.
    for path in product((0,1),repeat=6):
        data=[]
        for k,y in enumerate(path):
            past=sum(path[:k])
            data.append((.15+.1*(past%6),y,((k+past)%2,)))
        total+=math.exp(direct_numerator(data,0))
    close(total,1.,1e-12)

    raw=CalibratedGrowth(1,cap=2)
    data=[]
    for t in range(250):
        bit=t%2
        b=.3 if t%3==0 else .6
        data.append((b,bit,(bit,)))
        _,i=raw.forecast(b,(bit,))
        raw.update(b,(bit,),bit,i)
        cert=direct_numerator(data,0)-max(likelihood(data,g) for g in DENSE)-len(data)/2048.
        threshold=math.log(2./.05)
        eligible=min(sum(x[2][0]==u for x in data) for u in (0,1))>=16
        if raw.events:
            close(raw.events[0]["log_evidence"],cert)
            assert eligible and cert>=threshold and raw.events[0]["sample"]==t+1
            for u in (0,1):
                child=raw.nodes[1+u]
                assert child.visits==0 and not child.searches.any()
                selected=[v for v in data if v[2][0]==u]
                for actual,g in zip(child.weights,GRID):
                    close(actual,likelihood(selected,g)-likelihood(selected,0.))
            break
        assert not eligible or cert<threshold
    else:
        raise AssertionError("Heterogeneous test did not split")


def check_city(city,reports,temp):
    washington=city=="Washington"
    archive=APP/("data/bike+sharing+dataset.zip" if washington else "seoul/data/seoul.zip")
    monthly={}
    base=adaptive=guard=0.
    model=DemandModel()
    n=0
    with ZipFile(archive) as z,z.open("hour.csv" if washington else "SeoulBikeData.csv") as member,\
            io.TextIOWrapper(member,encoding="utf8" if washington else "latin-1",newline="") as inp:
        for idx,row in enumerate(csv.DictReader(inp)):
            if washington:
                dt=datetime.fromisoformat(row["dteday"]).replace(hour=int(row["hr"]))
                wd=bool(int(row["workingday"]))
                test=dt.year==2012
                target_key="cnt"
            else:
                dt=datetime.strptime(row["Date"],"%d/%m/%Y").replace(hour=int(row["Hour"]))
                wd=dt.weekday()<5 and row["Holiday"]=="No Holiday"
                test=idx>=4380
                target_key="Rented Bike Count"
            if test and n==0:
                model.log_model_odds=0.
            f=model.predict(dt,wd)
            cnt=int(row[target_key]); y=int(cnt>=200)
            if test:
                n+=1
                l0=-bernoulli_log(f["base"],y)
                l1=-bernoulli_log(f["adaptive"],y)
                lg=-bernoulli_log(f["guarded"],y)
                base+=l0;adaptive+=l1;guard+=lg
                exact=-logsum([-base,-adaptive])+math.log(2.)
                close(guard,exact,atol=1e-8)
                m=monthly.setdefault(dt.strftime("%Y-%m"), [0,0.,0.,0.])
                m[0]+=1;m[1]+=l0;m[2]+=l1;m[3]+=lg
            assert model.learn(dt,wd,cnt)==f
    published=reports[city]
    assert n==published["n"]
    for k,v in (("ftrl",base),("shared_offset_tree",adaptive),("guarded",guard)):
        close(v/n,published["log_loss"][k])
    close(guard-min(base,adaptive),published["guard_excess_total_nats"])
    close(model.log_model_odds,base-adaptive,atol=1e-8)
    for month,(count,*vals) in monthly.items():
        assert published["monthly"][month]["n"]==count
        for k,v in zip(("ftrl","shared_offset_tree","guarded"),vals):
            close(v/count,published["monthly"][month]["loss"][k])
    path=temp/f"{city}.json"
    model.save(path)
    snapshot=HERE/f"{city.lower()}.json"
    assert json.loads(path.read_text())==json.loads(snapshot.read_text())
    assert DemandModel.load(snapshot).predict(dt+timedelta(hours=1),False)==model.predict(dt+timedelta(hours=1),False)
    return n


def cli(args,ok=True):
    run=subprocess.run([sys.executable,"-B",str(HERE/"forecast.py"),*map(str,args)],capture_output=True,text=True)
    assert (run.returncode==0)==ok,(run.stdout,run.stderr)
    return json.loads(run.stdout) if ok else None


def check_cli(temp):
    old,new=temp/"fresh.json",temp/"updated.json"
    assert cli(["init","--out",old])["leaves"]==1
    start=["--model",old,"--at","2040-01-01T03:00","--working-day",0]
    first=cli(["predict",*start])
    learned=cli(["learn",*start,"--actual-count",203,"--out",new])
    for k in ("timestamp","target_rentals","base","adaptive","guarded","adaptive_weight","leaf","leaves","previous_count"):
        assert learned[k]==first[k]
    assert DemandModel.load(old).last_stamp is None
    saved=DemandModel.load(new)
    assert saved.last_count==203 and saved.tree.seen==1
    common=["--model",new,"--working-day",0]
    assert cli(["predict",*common,"--at","2040-01-01T04:00"])["previous_count"]==203
    assert cli(["predict",*common,"--at","2040-01-01T06:00"])["previous_count"] is None
    before=new.read_bytes()
    for bad in ("2040-01-01T03:00","2040-01-01T02:00","2040-01-01T04:01"):
        cli(["learn",*common,"--at",bad,"--actual-count",100,"--out",new],False)
    assert new.read_bytes()==before


def main():
    check_likelihoods()
    reports=json.loads((HERE/"results.json").read_text())
    with tempfile.TemporaryDirectory(prefix="shared-offset-audit-") as tmp:
        folder=Path(tmp)
        with LOCK.open("rb") as lock:
            fcntl.flock(lock,fcntl.LOCK_EX)
            n={city:check_city(city,reports,folder) for city in ("Washington","Seoul")}
        check_cli(folder)
    print(json.dumps({"result":"PASS","guarded_prefixes_verified":n,
                      "continuum_maximum_and_25_point_marginal":"PASS","CLI_and_snapshots":"PASS"}))


if __name__=="__main__":
    main()
