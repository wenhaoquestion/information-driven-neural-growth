"""Independent R26 field reconstruction. Read original panels and raw editions only; no fitting."""
from collections import Counter, defaultdict
import csv
from datetime import datetime, timedelta
import gzip
from hashlib import sha256
import importlib.util
from itertools import groupby, zip_longest
import json
from math import log1p
from pathlib import Path
import sys
from zoneinfo import ZoneInfo
import numpy as np

HERE = Path(__file__).resolve().parent
EVAL = HERE.parent / "evaluation"
OLD = HERE.parents[1] / "round_25"
spec = importlib.util.spec_from_file_location("r25_independent_reader", OLD / "checks/primary_field.py")
old = importlib.util.module_from_spec(spec)
spec.loader.exec_module(old)
READ = old.load
WRAP = ("casewise", "uniform", "subset_common", "hourly_common")
ARMS = WRAP + old.ARMS
SITES = ("broadway_2019", "broadway_2017", "fremont_2015")
EPS = log1p(.05)
TOL = 2e-12


def fresh(prior):
    old_stamps, old_labels, _, _, _ = prior
    folder = EVAL / "source/broadway"
    path = folder / "broadway_2019_2020.csv.gz"
    receipt = READ(folder / "source_receipt.json")
    assert old.sha(path) == receipt["gzip_sha256"]
    assert sha256(gzip.decompress(path.read_bytes())).hexdigest() == receipt["raw_response_sha256"]
    grouped = defaultdict(Counter)
    off = set()
    with gzip.open(path, "rt", newline="") as handle:
        reader = csv.reader(handle)
        assert next(reader) == ["date", old.SITES["broadway"][3], "nb", "sb"]
        for ts, *values in reader:
            t = datetime.fromisoformat(ts)
            hour = t.replace(minute=0, second=0, microsecond=0)
            assert t.tzinfo is None and 2019 <= t.year <= 2020 and len(values) == 3
            if t != hour or ('.' in ts and ts.split('.')[-1].strip('0')):
                off.add(hour)
            grouped[hour][tuple(values)] += 1
    assert sum(c.total() for c in grouped.values()) == receipt["source_records"]
    zone = ZoneInfo("America/Los_Angeles")
    wall, end = datetime(2017, 1, 1), datetime(2021, 1, 1)
    stamps, labels, holds, feeds = [], [], [], []
    prior_assess = {r["timestamp"]:r for r in old.csvrows(old.R25/"source/broadway/assessment.csv.gz")
                    if "2017" <= r["timestamp"] < "2019"}
    prior_index = dict(zip(old_stamps, old_labels))
    assess, tape = old.csvrows(folder/"assessment.csv.gz"), old.csvrows(folder/"feedback.csv.gz")
    mask = {}
    reasons, years, phases = Counter(), defaultdict(Counter), defaultdict(Counter)
    trans = {"known":"accepted", "off_hour":"unsupported_resolution", "absent":"absent",
             "conflicting":"conflict", "sum_mismatch":"combined_mismatch", "invalid_direct":"invalid_channel"}
    while wall < end:
        t = wall
        wall += timedelta(hours=1)
        local = t.replace(tzinfo=zone, fold=0)
        if local.utcoffset() != t.replace(tzinfo=zone, fold=1).utcoffset():
            continue
        ts = local.isoformat()
        target = t.year >= 2019
        actual, released = next(assess), next(tape)
        assert actual["timestamp"] == ts == released["timestamp"]
        held = False
        if not target:
            assert actual == prior_assess[ts]
            y = prior_index[ts].tolist()
            assert all(released[k] == actual[k] for k in ("nb", "sb"))
        else:
            day = str(t.date())
            mask[day] = sha256(("R26-A|j4vh-b42a|" + day).encode()).digest()
            held = mask[day][0] < 64
            counts, why = old.raw.decide(grouped.get(t), t in off)
            y = [-1 if n is None else int(n >= 25) for n in counts]
            for i, field in enumerate(("nb", "sb")):
                role = ("A", "B")[i]
                assert actual[field] == ("" if y[i] < 0 else str(y[i]))
                assert actual[role + "_count"] == ("" if counts[i] is None else str(counts[i]))
                assert actual[role + "_reason"] == trans[why[i]]
                assert released[field] == (actual[field] if i == 0 and not held else "")
            if held:
                reasons[why[0]] += 1
        issued = [int(released[k]) if released[k] else -1 for k in ("nb", "sb")]
        for c in (years[str(t.year)], phases["score" if target else "warm"]):
            c["intended"] += 1
            c["audit_slots"] += held
            for j, role in enumerate(("A", "B")):
                c[role+"_known"] += y[j] >= 0
                c[role+"_released"] += issued[j] >= 0
                c[role+"_busy"] += y[j] == 1
            if held:
                c[{-1:"audit_missing", 0:"audit_quiet", 1:"audit_busy"}[y[0]]] += 1
                c["audit_recorded_zero"] += actual["A_count"] == "0"
        stamps.append(ts); labels.append(y); holds.append(held); feeds.append(issued)
    assert next(assess, None) is None and next(tape, None) is None
    with (folder/"day_mask.csv").open() as handle:
        actual_mask = list(csv.DictReader(handle))
    assert len(actual_mask) == len(mask) == 731
    for row, (day, digest) in zip(actual_mask, mask.items()):
        assert (row["date"], row["sha256"], int(row["first_byte"]), int(row["A_held_out"])) == (day, digest.hex(), digest[0], int(digest[0]<64))
    assert len(prior_assess) == 17516 and len(stamps) == len(set(stamps)) == 35056
    return stamps, np.array(labels, dtype=np.int8), np.array(holds), np.array(feeds, dtype=np.int8), dict(
        raw_file_sha256=old.sha(path),raw_sha256=receipt["raw_response_sha256"],source_records=receipt["source_records"],
        source_distinct_hours=len(grouped),source_conflict_hours=sum(len(c)>1 for c in grouped.values()),
        source_off_hour_groups=len(off),source_duplicate_rows=sum(c.total()-len(c) for c in grouped.values()),
        prior_2017_2018_warm_hours_checked=len(prior_assess),masked_local_days=sum(d[0]<64 for d in mask.values()),
        held_A_reasons=reasons,years=years,**phases)


def sources():
    prior = old.membership("broadway")
    return dict(broadway_2019=fresh(prior), broadway_2017=prior, fremont_2015=old.membership("fremont"))


if __name__ == "__main__" and "--source-only" in sys.argv:
    for name, record in sources().items():
        print(name,record[-1]["masked_local_days"],record[-1]["score"],record[-1].get("years"),flush=True)
    sys.exit()


def digest_joint(joint, p):
    return sha256(joint.astype(">f8").tobytes()+p.astype(">f8").tobytes()).hexdigest()


def column(rows, key):
    return np.fromiter((float(r[key]) for r in rows), float, len(rows))


def groups(path):
    return groupby(old.csvrows(path), lambda r:(r["clock"], int(r["block"])))


def protect(q, g, p, joint, c, u, arm):
    """Independent endpoint projection, analytic hourly root, sorted severity bisection."""
    delta = g-q
    severity = np.where(delta>=0, delta/(1-q), -delta/q)
    K = max(1, len(q)//10)
    top = np.sort(severity)[-K:]
    if arm == "uniform":
        weight = 1/21
        wanted = q+weight*delta
    elif arm == "casewise":
        weight = None
        wanted = np.minimum(np.maximum(g,q*(20/21)),q+(1-q)/21)
    elif arm == "hourly_common":
        weight = min(1., (1/21)/max(severity)) if np.any(severity) else 1.
        wanted = q+weight*delta
    else:
        low, high = 0., 1.
        if np.mean(-np.log1p(-top)) <= EPS:
            low = 1.
        else:
            for _ in range(60):
                mid = (low+high)/2
                if np.mean(-np.log1p(-mid*top)) <= EPS:
                    low = mid
                else:
                    high = mid
        weight = low
        wanted = q+weight*delta
    err = np.max(abs(wanted-p))
    assert err < TOL and np.array_equal(p[q==g], q[q==g])
    assert np.all((p>=np.minimum(q,g))&(p<=np.maximum(q,g)))
    assert np.max(abs(q+u*delta-p)) < TOL
    if weight is not None:
        assert np.max(abs(u-weight))<TOL, (arm,u[0],weight)
    adverse = np.maximum(np.log(q)-np.log(p), np.log1p(-q)-np.log1p(-p))
    assert np.max(abs(c-adverse)) < TOL
    sum_top = np.sum(np.sort(adverse)[-K:])
    assert (sum_top/K if arm=="subset_common" else max(adverse)) <= EPS+TOL
    # Bank's original B|A conditionals are preserved under the new A marginal.
    lift = joint.copy()
    for i in range(4):
        lift[:,i] *= (p/q) if i%2 else ((1-p)/(1-q))
    return err, lift, adverse, sum_top


def read_issues(name, data):
    site=name.split("_")[0]
    path=EVAL/name
    native=path/"native" if name=="broadway_2019" else old.R25/site
    files=["transformed.csv.gz","transform_issues.jsonl.gz"]
    receipt=READ(path/"transform_receipt.json")
    orig=READ(native/"execution_receipt.json")
    dig={k:old.sha(path/k) for k in files}
    dig["native_panel"]=old.sha(native/"panels.csv.gz")
    assert receipt["status"] == orig["status"] == "passed"
    assert dig["native_panel"]==receipt["native_panel_sha256"]==orig["sha256"]["panels.csv.gz"]
    if name!="broadway_2019":
        pins=READ(EVAL/"source/transfers.json")[site]["model_and_evaluation"]
        assert dig["native_panel"]==pins["panels.csv.gz"]["sha256"]
        assert old.sha(native/"commitments.jsonl.gz")==pins["commitments.jsonl.gz"]["sha256"]
    assert old.sha(native/"commitments.jsonl.gz")==orig["sha256"]["commitments.jsonl.gz"]
    for k in files: assert dig[k] == receipt["sha256"][k]
    commits={(r["kind"],r["clock"],r["block"]):r for r in old.jrows(native/"commitments.jsonl.gz")}
    cert={(r["clock"],r["block"],r["arm"]):r for r in old.jrows(path/files[1])}
    assert len(commits)==192 and len(cert)==384
    stamps,labels,holds,feed,_=data
    seen=Counter(); chunks=defaultdict(list); results=defaultdict(dict); keys=("scenario","clock","phase","block","month","issue_time","timestamp","cell")
    for (idx,native_group),(idx2,wrapper_group) in zip(groups(native/"panels.csv.gz"),groups(path/files[0]),strict=True):
        assert idx==idx2
        c,t=idx;start=seen[c];original,wrapped=list(native_group),list(wrapper_group);n=len(original);seen[c]+=n
        assert len(wrapped)==n and all(tuple(r[k] for k in keys)==tuple(v[k] for k in keys) for r,v in zip(original,wrapped))
        ts=[r["timestamp"] for r in original];month=ts[0][:7]
        assert ts==stamps[start:start+n] and all(r["issue_time"]==ts[0] and r["timestamp"][:7]==month for r in original)
        assert all(r["phase"]==("warm" if t<24 else "scored") for r in original)
        assert sha256(feed[start:start+n].tobytes()).hexdigest()==commits["release",c,t]["feedback_sha256"]
        pr={}; jnt={}
        for arm in ARMS:
            rows,signature=(wrapped,cert[c,t,arm]["sha256"]) if arm in WRAP else (original,commits["issue",c,t]["sha256"][arm])
            pr[arm]=column(rows,"m_"+arm)
            jnt[arm]=np.column_stack([column(rows,f"p_{arm}_{s}") for s in old.STATES])
            assert digest_joint(jnt[arm],pr[arm])==signature
            assert np.all(jnt[arm]>0) and np.max(abs(jnt[arm].sum(axis=1)-1))<TOL
            assert np.max(abs(jnt[arm][:,1]+jnt[arm][:,3]-pr[arm]))<TOL
        q,g=pr["bank"],pr["domain_direct"]; masks=holds[start:start+n];y=labels[start:start+n,0]
        protection={}
        for a in WRAP:
            err,lift,adverse,top=protect(q,g,pr[a],jnt["bank"],column(wrapped,"c_"+a),column(wrapped,"u_"+a),a)
            assert np.max(abs(jnt[a]-lift))<TOL and np.array_equal(jnt[a][pr[a]==q],jnt["bank"][pr[a]==q])
            r=cert[c,t,a]
            assert r["N"]==n and r["K"]==max(1,n//10) and abs(r["top_k_sum_c"]-top)<2e-10
            protection[a]=dict(maximum_absolute_reconstruction_error=float(err), maximum_adverse=float(max(adverse)),
                sum_top_K=float(top),K=r["K"],sum_held_adverse=float(adverse[masks].sum()),
                sum_known_held_adverse=float(adverse[masks&(y>=0)].sum()))
        if t>=24:
            chunks[c].append((np.column_stack([pr[a] for a in ARMS]),np.stack([jnt[a] for a in ARMS],axis=1)))
            results[c][month]=protection
    assert seen==dict.fromkeys(old.C,len(stamps))
    return {c:(np.concatenate([p for p,_ in v]),np.concatenate([j for _,j in v])) for c,v in chunks.items()},results,dig


def compare(candidate, comparator, y, selected):
    endpoint=np.column_stack([np.log1p(-candidate)-np.log1p(-comparator),np.log(candidate)-np.log(comparator)])
    ind=np.arange(len(y))
    known=selected&(y>=0); missing=selected&~known
    observed=float(endpoint[ind[known],y[known]].sum())
    result=dict(held=int(selected.sum()),valid=int(known.sum()),unknown=int(missing.sum()),gain=observed if known.any() else None,
                bounds=[float(observed+endpoint[missing].min(axis=1).sum()),float(observed+endpoint[missing].max(axis=1).sum())])
    for bit,role in enumerate(("quiet","busy")):
        chosen=selected&(y==bit);g=float(endpoint[chosen,bit].sum());v=endpoint[missing,bit]
        result[role]=dict(n=int(chosen.sum()),gain=g if chosen.any() else None,
                          bounds=[g+float(np.minimum(0,v).sum()),g+float(np.maximum(0,v).sum())])
    return result


def directional(p,y,mask,month):
    ca,un=p[:,0],p[:,1];q=p[:,ARMS.index("bank")];g=p[:,ARMS.index("domain_direct")]
    busy=np.log(ca)-np.log(un);quiet=np.log1p(-ca)-np.log1p(-un)
    # Direct signed gains for each attainable endpoint, then orient by increasing grown probability.
    yes=np.where(g>=q,busy,quiet); no=np.where(g>=q,quiet,busy);w=yes-no
    assert np.min(w)>-1e-14
    sel=mask&(y>=0);U=sel&(g!=q);m=sel&(ca!=un);Y=np.where(g>=q,y,1-y)
    charge=-no[sel].sum();weight=w[sel].sum();outcome=(w[sel]*Y[sel]).sum()
    gain=float(outcome-charge);direct=compare(ca,un,y,mask)["gain"]
    assert abs(gain-(direct or 0))<1e-9
    return dict(known=int(sel.sum()), q_g_changed=int(U.sum()),moved_hours=int(m.sum()),
                moved_months=len(set(month[m])),sum_weights=float(weight),sum_weighted_break_even=float(charge),
                sum_weighted_success=float(outcome),weighted_break_even=float(charge/weight) if weight else None,
                weighted_observed=float(outcome/weight) if weight else None,gain=gain if sel.any() else None,
                quiet_endpoint_gain=float(quiet[sel].sum()),busy_endpoint_gain=float(busy[sel].sum()),
                endpoint_excess_over_bank={arm:dict(y0=float(np.sum(np.log1p(-q[sel])-np.log1p(-p[sel,i]))),
                                                   y1=float(np.sum(np.log(q[sel])-np.log(p[sel,i]))))
                                           for i,arm in enumerate(WRAP)})


def schedule(stamps, p, joint, y, ids):
    # A direction = 0, B = 1, unassigned = -1. Break score ties using original field IDs.
    n=len(stamps);N=len(ARMS);rows=np.arange(n)
    keys=[[sha256(f"BGT-R15-allocation-v1|{ts}|{field}".encode()).digest() for field in ids] for ts in stamps]
    result={};manifest={}
    for design in ("a","exclusive"):
        choices=np.full((n,N),-1,dtype=np.int8)
        for j,a in enumerate(ARMS):
            score=p[:,j];d=np.zeros(n,dtype=int)
            if design=="exclusive":
                u,v=joint[:,j,1],joint[:,j,2]
                d=(v>u).astype(int)
                for i in np.flatnonzero(u==v):
                    d[i]=(keys[i][1],ids[1])<(keys[i][0],ids[0])
                score=np.maximum(u,v)
            for month,axis in groupby(range(n),lambda i:stamps[i][:7]):
                axis=list(axis); chosen=sorted(axis,key=lambda i:(-score[i],keys[i][d[i]],stamps[i],ids[d[i]]))[:len(axis)//10]
                choices[chosen,j]=d[chosen]
                manifest[design,a,month]=[(stamps[i],ids[d[i]]) for i in chosen]
        feasible=np.array([((y[:,0]<0)|(y[:,0]==a))&((y[:,1]<0)|(y[:,1]==b)) for a,b in ((0,0),(1,0),(0,1),(1,1))]).T
        def payoff(a):
            if design=="a":
                return np.column_stack([np.zeros(n),a==0,np.zeros(n),a==0]).astype(np.int8)
            return np.column_stack([np.zeros(n),a==0,a==1,np.zeros(n)]).astype(np.int8)
        p0=payoff(choices[:,0]);known=(y[:,0]>=0) if design=="a" else np.all(y>=0,axis=1)
        truth=np.maximum(y[:,0],0)+2*np.maximum(y[:,1],0)
        def endpoint(r):
            return [int(np.where(feasible,r,2).min(axis=1).sum()),int(np.where(feasible,r,-2).max(axis=1).sum())]
        per_arm={}
        for j,a in enumerate(ARMS):
            d=choices[:,j];active=d>=0;v=payoff(d);difference=p0-v
            a0=choices[:,0]>=0
            per_arm[a]=dict(shifts=int(active.sum()),known_shifts=int((active&known).sum()),known_hits=int(v[rows,truth][known].sum()),
                absolute_bounds=endpoint(v),casewise_minus_arm_hits=int(difference[rows,truth][known].sum()),
                paired_bounds=endpoint(difference),shared_hours=int((a0&active).sum()),opposite_assignments=int((a0&active&(choices[:,0]!=d)).sum()))
        result[design]=per_arm
    return result, manifest


def price_path(name,data,c,p,j):
    stamps,y,held,_,_=data
    n=len(p);stamps=stamps[-n:];y=y[-n:];held=held[-n:];A=y[:,0]
    months=np.array([s[:7] for s in stamps]);years=sorted(set(s[:4] for s in stamps))
    scopes=dict(full=held,**{year:held&np.char.startswith(months,year) for year in years})
    absolute={}
    chosen=held&(A>=0);zeros=held&(A==0);ones=held&(A==1);missing=held&(A<0)
    for i,a in enumerate(ARMS):
        v=p[:,i]
        l0=-np.log1p(-v);l1=-np.log(v);z=l0[zeros].sum();o=l1[ones].sum();total=z+o
        absolute[a]=dict(nats=float(total) if chosen.any() else None,quiet=float(z),busy=float(o),
            full_bounds=[float(total+np.minimum(l0,l1)[missing].sum()),float(total+np.maximum(l0,l1)[missing].sum())])
    for a in ARMS:
        absolute[a]["rank"]=1+sum(r["nats"]<absolute[a]["nats"]-1e-10 for r in absolute.values())
    di={}
    for k,mask in scopes.items():
        di[k]={s:directional(p,A,mask&sel,months) for s,sel in (("all",np.ones(n,bool)),("busy",A==1),("quiet",A==0))}
    prices={a:compare(p[:,0],p[:,i],A,held) for i,a in enumerate(ARMS)}
    controls={}
    for i,a in enumerate(WRAP):
        controls[a]={b:compare(p[:,i],p[:,ARMS.index(b)],A,held) for b in ("bank","domain_direct")}
    monthly={}
    for month in sorted(set(months)):
        take=held&(months==month)
        monthly[month]=dict(primary=compare(p[:,0],p[:,1],A,take),secondary=compare(p[:,2],p[:,3],A,take),
                            direction=directional(p,A,take,months))
    assert abs(sum(r["primary"]["gain"] or 0 for r in monthly.values())-prices["uniform"]["gain"])<1e-9
    for i in (0,1):
        assert abs(sum(r["primary"]["bounds"][i] for r in monthly.values())-prices["uniform"]["bounds"][i])<1e-8
    plans,ranks=schedule(stamps,p,j,y,old.SITES[name.split("_")[0]][4:6])
    q=p[:,ARMS.index("bank")];g=p[:,ARMS.index("domain_direct")]
    return dict(absolute=absolute,casewise_vs_others=prices,secondary=compare(p[:,2],p[:,3],A,held),
                wrapper_vs_native=controls,directional=di,monthly=monthly,schedules=plans,
                q_g_scored_disagreement=int((q!=g).sum()),q_g_held_disagreement=int(((q!=g)&held).sum()),
                q_g_valid_held_disagreement=int(((q!=g)&chosen).sum()),intended=len(p)), ranks


def audit_official(name,clocks,ranks):
    folder=EVAL/name;receipt=READ(folder/"results.json")
    files=receipt["artifacts"]
    for file in ("score_groups.json.gz","schedules.csv.gz"):
        assert old.sha(folder/file)==files[file]["sha256"]
    with gzip.open(folder/"score_groups.json.gz","rt") as f:groups_=json.load(f)["scenarios"]["permanent"]["clocks"]
    comparisons=0
    def near(a,b):
        assert (a is None and b is None) or (a is not None and b is not None and abs(a-b)<1e-8),(a,b)
    for c,our in clocks.items():
        o=groups_[c]["all"]
        for a,ours in our["absolute"].items():
            theirs=o["arms"][a]["a"]["withheld"]
            assert ours["rank"]==theirs["rank"],(name,c,a,ours,theirs)
            near(ours["nats"],theirs["observed_nats"])
            near(ours["full_bounds"][0],theirs["lower_nats"]);near(ours["full_bounds"][1],theirs["upper_nats"])
            for cl in ("busy","quiet"): near(ours[cl],theirs["by_class"][cl]["nats"])
            for design in ("a","exclusive"):
                s=our["schedules"][design][a];t=o["arms"][a]["schedules"][design]["all"]
                assert (s["shifts"],s["known_shifts"],s["known_hits"],*s["absolute_bounds"])==(t["shifts"],t["valid_shifts"],t["additive_observed_hits"],t["identified_hits"],t["possible_hits"])
                if a!="casewise":
                    t=o["comparisons"]["casewise_vs_"+a]["schedules"][design]
                    assert (s["casewise_minus_arm_hits"],*s["paired_bounds"])==(t["additive_observed_hit_gain"],t["lower"],t["upper"])
        tests=[("casewise",a,r) for a,r in our["casewise_vs_others"].items() if a!="casewise"]
        tests += [("subset_common","hourly_common",our["secondary"])]
        tests += [(a,b,r) for a,v in our["wrapper_vs_native"].items() for b,r in v.items()]
        for a,b,r in tests:
            off=o["comparisons"][a+"_vs_"+b]["a"]["withheld"];near(r["gain"],off["observed_nats"]);comparisons+=1
            for i,k in enumerate(("lower_nats","upper_nats")):near(r["bounds"][i],off[k])
            for cl in ("quiet","busy"):
                for i,k in enumerate(("class_gain_lower_nats","class_gain_upper_nats")):near(r[cl]["bounds"][i],off["by_class"][cl][k])
                near(r[cl]["gain"],off["by_class"][cl]["nats"])
    counts=Counter(); rows=0
    for r in old.csvrows(folder/"schedules.csv.gz"):
        k=(r["design"],r["arm"],r["month"]);c=r["clock"];pos=counts[c,k]
        assert int(r["rank"])==pos+1 and ranks[c][k][pos]==(r["timestamp"],r["direction"])
        counts[c,k]+=1;rows+=1
    for c,v in ranks.items():assert all(len(seq)==counts[c,k] for k,seq in v.items())
    return dict(absolute_paths=2*len(ARMS),signed_comparisons_checked=comparisons,original_schedule_assignments_checked=rows,
                results_sha256=old.sha(folder/"results.json"),report_files={f:files[f]["sha256"] for f in ("score_groups.json.gz","schedules.csv.gz")})


def check_clean(name):
    folder = EVAL/name
    file = folder/"reproduction.json"
    if not file.exists():
        return None
    result = READ(file)
    assert result["verified"] and result["status"] == "passed" and result["site"] == name
    assert old.sha(folder/"transform_receipt.json") == result["original_transform_receipt_sha256"]
    assert len(result["sha256"]) == result["byte_identical_files"]
    assert all(old.sha(folder/k) == v for k,v in result["sha256"].items())
    return dict(sha256=old.sha(file),status=result["status"],identical_original_files_verified=len(result["sha256"]))


def main():
    data=sources();doc={}
    for name in SITES:
        baseline=data[name][-1]
        report=doc[name]=dict(source={k:v for k,v in baseline.items() if k not in ("months","missing_scored_A")})
        if not (EVAL/name/"transform_receipt.json").exists():
            report["status"]="awaiting original transform receipt"
            continue
        trajectory,protection,files=read_issues(name,data[name])
        clocks={};ranks={}
        for c,(p,j) in trajectory.items():
            clocks[c],ranks[c]=price_path(name,data[name],c,p,j)
            primary=clocks[c]["casewise_vs_others"]["uniform"]
            print(name,c,primary["gain"],primary["bounds"],"n",primary["valid"],flush=True)
        report.update(status="verified original issues",clocks=clocks,protection=protection,files=files)
        if (EVAL/name/"results.json").is_file():
            report["official"]=audit_official(name,clocks,ranks)
        report["clean_reproduction"]=check_clean(name)
    doc["self_sha256"]=old.sha(Path(__file__))
    path=HERE/"primary_field.json";path.write_text(json.dumps(doc,indent=2,allow_nan=False)+"\n")

if __name__=="__main__":
    if "--clean-only" in sys.argv:
        path = HERE/"primary_field.json"
        doc = READ(path)
        for name in SITES:
            assert doc[name]["official"]["results_sha256"] == old.sha(EVAL/name/"results.json")
            doc[name]["clean_reproduction"] = check_clean(name)
            print(name, doc[name]["clean_reproduction"])
        doc["self_sha256"] = old.sha(Path(__file__))
        path.write_text(json.dumps(doc,indent=2,allow_nan=False)+"\n")
    else:
        main()
