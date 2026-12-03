"""Apply the registered issue-total attribution to frozen public and controlled A forecasts."""
import argparse
from collections import Counter, defaultdict
import csv
import gzip
import hashlib
import io
from itertools import groupby
import json
from operator import itemgetter
from pathlib import Path
from time import perf_counter

import numpy as np

from prevalence import hybrids, score

HERE = Path(__file__).resolve().parent
PUB = HERE.parent/"evaluation"
CTRL = HERE.parent/"prototype/results"
ARMS = ("a_support","legacy","root","base","bank")
SCORED = ("gain","total_first","total_last","across_after_total","across_before_total",
          "change_in_total","differences_across_hours")
BASE_SUBSETS = ("withheld", "all", "withheld_busy", "withheld_quiet", "all_busy", "all_quiet")


def digest(path):
    with path.open("rb") as f:
        return hashlib.file_digest(f,"sha256").hexdigest()


def pin(path, expected):
    h = digest(path)
    assert h == expected, str(path)
    return h


def json_file(p):
    return json.loads(p.read_bytes())


def tie_ranks(keys):
    ix = sorted(range(len(keys)), key=keys.__getitem__)
    assert len(set(keys))==len(ix)
    rank = np.empty(len(ix),dtype=np.int32)
    rank[ix] = np.arange(len(ix))
    return rank


def selected(p, ties):
    return set(np.lexsort((ties, -p))[:len(p)//10].tolist())


def breakdown(p, q, y, mask, true=None):
    logits, meta=hybrids(p,q)
    meta["nontrivial_shifts"] = int(meta["tree_mass"]!=meta["comparator_mass"])*2
    out={}
    known=y>=0
    for scope,held in (("withheld",mask&known),("all",known)):
        for suffix,sel in (("",held),("_busy",held&(y==1)),("_quiet",held&(y==0))):
            v=score(logits,y,sel)
            v["across_after_total"]=v["gain"]-v["total_first"]
            v["across_before_total"]=v["gain"]-v["total_last"]
            direct=float(np.where(y[sel]==1,np.log(p[sel]/q[sel]),np.log((1-p[sel])/(1-q[sel]))).sum())
            assert abs(v["gain"]-direct)<2e-10
            out[scope+suffix]=v
        for key in ("n",*SCORED):
            assert abs(out[scope][key]-out[scope+"_busy"][key]-out[scope+"_quiet"][key])<2e-10
        if true is not None:
            v=score(logits,true,held)
            v["across_after_total"]=v["gain"]-v["total_first"]
            v["across_before_total"]=v["gain"]-v["total_last"]
            truth=true[held]
            direct=float((truth*np.log(p[held]/q[held])+(1-truth)*np.log((1-p[held])/(1-q[held]))).sum())
            assert abs(v["gain"]-direct)<2e-10
            out[scope+"_expected"]=v
    return meta,out


def flatten(prefix, out):
    return {prefix+"_"+k:v for k,v in out.items()}


def issue_rows(keys,arms,y,hold,ties,true=None):
    slots={arm:selected(p,ties) for arm,p in arms.items()}
    p=arms["a_support"]
    for arm in ARMS[1:]:
        meta,breaks=breakdown(p,arms[arm],y,hold,true)
        r=dict(**keys,comparator=arm,intended=len(y),budget=len(y)//10,shared_hours=len(slots["a_support"]&slots[arm]),
               audit_intended=int(hold.sum()),**meta)
        for name,out in breaks.items():
            r.update(flatten(name,out))
        yield r


def public():
    start=perf_counter()
    receipt=json_file(PUB/"execution_receipt.json")
    records={name:pin(PUB/name,receipt["sha256"][name]) for name in ("panels.csv.gz","commitments.jsonl.gz")}
    source=PUB/"source/assessment.csv.gz"
    records["assessment.csv.gz"]=pin(source,json_file(PUB/"source/source_verification.json")["files"][source.name]["sha256"])
    with gzip.open(source,"rt") as f:
        label={r["timestamp"]:(int(r["west"]) if r["west"] else -1) for r in csv.DictReader(f)
               if "2018"<=r["timestamp"][:4]<="2021"}
    commits={}
    with gzip.open(PUB/"commitments.jsonl.gz","rt") as f:
        for line in f:
            r=json.loads(line)
            if r["kind"]=="issue" and 48<=r["origin"]<96:
                commits[r["scenario"],r["clock"],r["origin"]]=r
    assert len(commits)==192 and len(label)==35056
    rows=[]
    seen=defaultdict(set)
    with gzip.open(PUB/"panels.csv.gz","rt",newline="") as f:
        reader=csv.DictReader(line for i,line in enumerate(f) if i==0 or ",scored," in line[:40])
        for (sc,cl,m,block),group in groupby(reader,itemgetter("scenario","clock","month","block")):
            group=list(group); st=[r["timestamp"] for r in group]
            commit=commits.pop((sc,cl,int(block)))
            assert commit["rows"]==len(st) and len(st)==len(set(st))
            assert seen[sc,cl].isdisjoint(st);seen[sc,cl].update(st)
            arms={a:np.array([float(r["m_"+a]) for r in group]) for a in ARMS}
            for a,p in arms.items():
                assert hashlib.sha256(p.astype(">f8").tobytes()).hexdigest()==commit["arm_m_sha256"][a]
            y=np.array([label[t] for t in st])
            hold=np.array([hashlib.sha256(("R21-west-audit|"+t[:10]).encode()).digest()[0]<64 for t in st])
            ties=tie_ranks([hashlib.sha256(("BGT-R15-allocation-v1|"+t+"|west").encode()).digest() for t in st])
            rows.extend(issue_rows(dict(scenario=sc,clock=cl,issue=m),arms,y,hold,ties))
    assert not commits and all(st==label.keys() for st in seen.values())
    report(rows,"public",records, start, len(rows)//4*5)
    verify_public()


def artifact(part, ext):
    return HERE/f"prevalence_issued.{part}.{ext}"


def report(rows,part,pins,start,panel_checks):
    # Per-seed aggregation preserves pairing across simulated issues.
    synth=part=="controlled"
    groups=defaultdict(Counter)
    intervals={}
    fields=("intended","budget","shared_hours","audit_intended","comparator_mass","tree_mass","nontrivial_shifts")
    scopes=BASE_SUBSETS+(("withheld_expected","all_expected") if synth else ())
    fields+=tuple(s+"_"+k for s in scopes for k in ("n",*SCORED))
    out=artifact(part,"issues.csv.gz")
    temp=out.with_name(out.name+".tmp")
    n=solves=0
    error=0.
    with gzip.GzipFile(filename=str(temp),mode="wb",mtime=0) as compressed:
        with io.TextIOWrapper(compressed,newline="",encoding="utf-8") as text:
            writer=None
            for r in rows:
                if writer is None:
                    writer=csv.DictWriter(text,fieldnames=list(r));writer.writeheader()
                writer.writerow(r)
                key=(r["scenario"],r["clock"],r["comparator"],r.get("seed",0))
                groups[key].update({k:r[k] for k in fields})
                n+=1
                solves+=r["nontrivial_shifts"]
                error=max(error,r["max_mass_error"])
    temp.replace(out)
    totals=[]
    for (sc,cl,c,seed),v in groups.items():
        for scope in scopes:
            assert abs(v[scope+"_gain"]-v[scope+"_change_in_total"]-v[scope+"_differences_across_hours"])<2e-8
        totals.append(dict(scenario=sc,clock=cl,comparator=c,seed=seed,**v))
    if synth:
        for cl in ("delayed","prompt"):
            for arm in ARMS[1:]:
                cohort=[r for r in totals if r["clock"]==cl and r["comparator"]==arm]
                assert len(cohort)==24
                intervals[cl+"/"+arm]={}
                for k in fields:
                    values=np.asarray([r[k] for r in cohort],dtype=float)
                    mean=float(values.mean());h=1.96*float(values.std(ddof=1))/len(values)**.5
                    intervals[cl+"/"+arm][k]=dict(mean=mean,lo=mean-h,hi=mean+h)
    else:
        assert len(totals)==16
        assert all((r["audit_intended"],r["withheld_busy_n"],r["withheld_quiet_n"])==(8661,142,7632) for r in totals)
    j=dict(scope=part, sha256=pins, helper_sha256=digest(HERE/"prevalence.py"),
           protocol_sha256=digest(HERE/"prevalence_protocol.md"), issue_csv_sha256=digest(out),
           issue_model_checks=panel_checks, comparison_issues=n, totals=totals, intervals=intervals,
           max_mass_error=error, requested_shifts=2*n,
           bisection_shifts=solves, wall_seconds=perf_counter()-start)
    artifact(part,"json").write_text(json.dumps(j,indent=2,allow_nan=False)+"\n")


def verify_public():
    path=PUB/"results.json"
    if not path.exists():
        return False
    official=json_file(path)
    jpath=artifact("public","json");j=json_file(jpath)
    assert official["original_panel_sha256"]==j["sha256"]["panels.csv.gz"]
    assert official["source_sha256"]["assessment.csv.gz"]==j["sha256"]["assessment.csv.gz"]
    n=0
    with gzip.open(artifact("public","issues.csv.gz"),"rt") as f:
        for r in csv.DictReader(f):
            z=official["scenarios"][r["scenario"]]["clocks"][r["clock"]]["months"][r["issue"]]
            pair=z["comparisons"]["a_support_vs_"+r["comparator"]]
            assert int(r["shared_hours"])==pair["schedules"]["west"]["shared_slot"]
            for scope in ("withheld","all"):
                item=pair["west"][scope]
                assert int(r[scope+"_n"])==item["valid"] and abs(float(r[scope+"_gain"])-item["additive_nats"])<1e-8
                for label in ("busy","quiet"):
                    cell=item["by_class"][label]
                    assert int(r[scope+"_"+label+"_n"])==cell["n"]
                    assert abs(float(r[scope+"_"+label+"_gain"])-cell["additive_nats"])<1e-8
            n+=1
    j["official_monthly_gain_count_overlap_checks"]=n
    j["sha256"]["results.json"]=digest(path)
    jpath.write_text(json.dumps(j,indent=2,allow_nan=False)+"\n")
    return True


def controlled():
    start=perf_counter()
    manifest=json_file(CTRL/"controlled.json")
    path=CTRL/"subgroup_permanent.npz"
    m=manifest["conditions"]["subgroup_permanent"]
    assert path.name==m["archive"]
    pins={"controlled.json":digest(CTRL/"controlled.json"),path.name:digest(path)}
    indices=dict(a_support=5,legacy=6,root=7,base=0,bank=8)
    assert len(m["seeds"])==24
    ties={t:tie_ranks([hashlib.sha256(f"R19-synthetic|{t}|{h}|N".encode()).digest() for h in range(64)])
          for t in range(24,216)}
    def all_issues():
        with np.load(path) as z:
            for rec in m["seeds"]:
                seed=rec["seed"]
                def field(name):
                    data=z[f"seed_{seed}_{name}"]
                    assert hashlib.sha256(np.ascontiguousarray(data).view("u1")).hexdigest()==rec["array_sha256"][name]
                    return data
                pred=field("a_probabilities"); truth=field("true_a"); labels=field("labels")
                mask=field("assessment_mask").astype(bool);received=field("released_labels")
                for t in range(24,216):
                    y=labels[t,:,0].astype(np.int8,copy=False)
                    hold=np.array([hashlib.sha256(f"R21-A|{seed}|{t}|{h}".encode()).digest()[0]<64 for h in range(64)])
                    assert np.array_equal(hold, mask[t]) and np.array_equal(received[t,:,0],np.where(hold,-1,y))
                    assert np.all(received[t,:,1]==-1)
                    for i,cl in enumerate(("delayed","prompt")):
                        arms={a:pred[i,n,t] for a,n in indices.items()}
                        yield from issue_rows(dict(scenario="permanent",clock=cl,seed=seed,issue=t),arms,y,hold,ties[t],truth[t])
    report(all_issues(),"controlled",pins,start,5*24)
    verify_controlled()


def verify_controlled():
    jpath=artifact("controlled","json");j=json_file(jpath)
    inputs=("seed_scores.csv","issued_schedules.npz")
    if not all((CTRL/name).exists() for name in inputs):
        return False
    with (CTRL/"seed_scores.csv").open() as f:
        scores={(int(r["seed"]),r["delay"],r["policy"]):r for r in csv.DictReader(f)
                if r["law"]=="subgroup" and r["scenario"]=="permanent" and r["window"]=="full" and r["policy"] in ARMS}
    fields=dict(withheld="held_a_loss",withheld_busy="held_positive_loss",withheld_quiet="held_negative_loss",
                all="all_a_loss",all_busy="all_positive_loss",all_quiet="all_negative_loss",
                withheld_expected="held_expected_a_loss",all_expected="all_expected_a_loss")
    for record in j["totals"]:
        k=(record["seed"],"2" if record["clock"]=="delayed" else "1")
        candidate=scores[*k,"a_support"]; ref=scores[*k,record["comparator"]]
        for scope,name in fields.items():
            assert abs(record[scope+"_gain"]-(float(ref[name])-float(candidate[name])))<1e-8
        assert record["withheld_busy_n"]==int(ref["held_positive"])
        assert record["withheld_quiet_n"]==int(ref["held_negative"])
    tested=0
    with np.load(CTRL/"issued_schedules.npz") as z, gzip.open(artifact("controlled","issues.csv.gz"),"rt") as f:
        for seed,group in groupby(csv.DictReader(f), itemgetter("seed")):
            schedules=z["subgroup_permanent_"+seed+"_assignments"]
            for r in group:
                clock=int(r["clock"]=="prompt")
                comp={"legacy":6,"root":7,"base":0,"bank":8}[r["comparator"]]
                t=int(r["issue"])-24
                a,b=schedules[clock,[5,comp],0,t]
                assert all(v%2==0 for v in (*a,*b))
                assert int(r["shared_hours"])==len(set(a)&set(b))
                tested+=1
    assert tested==36864
    j["official_seed_score_checks"]=len(j["totals"])
    j["official_issue_overlap_checks"]=tested
    j["sha256"].update({name:digest(CTRL/name) for name in inputs})
    jpath.write_text(json.dumps(j,indent=2,allow_nan=False)+"\n")
    return True


if __name__=="__main__":
    parser=argparse.ArgumentParser();parser.add_argument("part",choices=("public","controlled","verify_public","verify_controlled"))
    args=parser.parse_args()
    if args.part=="public":public()
    elif args.part=="controlled":controlled()
    elif args.part=="verify_public":assert verify_public()
    else:assert verify_controlled()
