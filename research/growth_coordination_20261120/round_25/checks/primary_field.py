"""Reprice R25 original field issues on independently rebuilt Broadway and Fremont data; no fitting."""
from collections import Counter, defaultdict
import csv
from datetime import datetime, timedelta
import gzip
from hashlib import sha256
import importlib.util
import io
from itertools import groupby
from math import log
import json
from pathlib import Path
import re
import sys
from zoneinfo import ZoneInfo

import numpy as np


HERE=Path(__file__).resolve().parent
R25=HERE.parent/"evaluation"
POOL=HERE.parents[1]
R23=POOL/"round_23/evaluation"
R24=POOL/"round_24/evaluation"
C=("delayed","prompt")
ARMS=("domain_direct","direct","domain_staged","staged","domain_fixed_pair","fixed_pair","band","fixed_stump",
      "global","bank","guarded","unguarded","root","immediate","base","pooled","month","rolling")
OLD24=("direct","staged","fixed_pair","fixed_stump","global","bank")
OLD23=("bank","guarded","unguarded","root","immediate","base","pooled","month","rolling")
STATES=("00","10","01","11")
GRID=np.array([-1.5,-1.,-.5,-.25,-.125,0,.125,.25,.5,1.,1.5])
SITES={
    "broadway":(2015,"j4vh-b42a","R25-A","broadway_cycle_track_north_of_e_union_st_total","nb","sb",
                 R25/"source/broadway/broadway_2015_2018.csv.gz"),
    "fremont":(2013,"65db-xm6k","R23-A","fremont_bridge","fremont_bridge_sb","fremont_bridge_nb",
               R23/"source/fremont/fremont_2013_2016.csv.gz"),
}
# Reuse only the earlier independent raw counting rule, and no field issuer or outcomes module.
spec=importlib.util.spec_from_file_location("raw_membership_rules",POOL/"round_23/checks/source_audit.py")
raw=importlib.util.module_from_spec(spec)
spec.loader.exec_module(raw)


def load(p):
    return json.loads(p.read_bytes())


def sha(p):
    return raw.digest(p.read_bytes())


def csvrows(p):
    with gzip.open(p,"rt",newline="") as f:
        yield from csv.DictReader(f)


def jrows(p):
    with gzip.open(p,"rt") as f:
        for line in f:
            yield json.loads(line)


def membership(name):
    start,res,salt,total,A,B,f=SITES[name]
    folder=R25/"source"/name
    receipt=load(folder/"source_receipt.json")
    compressed=f.read_bytes();body=gzip.decompress(compressed)
    assert sha256(compressed).hexdigest()==receipt["gzip_sha256"] and sha256(body).hexdigest()==receipt["raw_response_sha256"]
    tab=csv.reader(io.StringIO(body.decode("utf-8-sig")));assert next(tab)==["date",total,A,B]
    group=defaultdict(Counter);mixed=set();raw_rows=0
    for stamp,*v in tab:
        t=datetime.fromisoformat(stamp);wall=t.replace(minute=0,second=0,microsecond=0)
        assert not t.tzinfo and start<=t.year<start+4 and len(v)==3
        frac=re.search(r"[.,](\d+)$",stamp)
        if t!=wall or (frac and any(x!="0" for x in frac[1])):mixed.add(wall)
        group[wall][tuple(v)]+=1
        raw_rows+=1
    assert raw_rows==receipt["source_records"]<100000
    dates={};stamps=[];labels=[];hidden=[];feed=[];hours=Counter();diag=defaultdict(Counter);missing=[]
    zone=ZoneInfo("America/Los_Angeles");wall=datetime(start,1,1);end=datetime(start+4,1,1)
    assess=iter(csvrows(folder/"assessment.csv.gz"));feedback=iter(csvrows(folder/"feedback.csv.gz"))
    trans={"known":"accepted","off_hour":"unsupported_resolution","absent":"absent","conflicting":"conflict",
           "sum_mismatch":"combined_mismatch","invalid_direct":"invalid_channel"}
    while wall<end:
        target=wall.year>=start+2;phase="score" if target else "warm"
        day=wall.date().isoformat()
        if target and day not in dates:
            dates[day]=sha256(f"{salt}|{res}|{day}".encode()).digest()
        a,b=wall.replace(tzinfo=zone,fold=0),wall.replace(tzinfo=zone,fold=1)
        if a.utcoffset()!=b.utcoffset():
            hours["excluded_wall_labels"]+=1
            wall+=timedelta(hours=1);continue
        cnt,why=raw.decide(group.get(wall),wall in mixed)
        st=a.isoformat();is_audit=target and dates[day][0]<64
        ys=[-1 if v is None else int(v>=25) for v in cnt]
        shown=ys if not target else [-1 if is_audit else ys[0],-1]
        report,tape=next(assess),next(feedback)
        assert report["timestamp"]==tape["timestamp"]==st
        stat=diag[phase];stat["intended"]+=1;stat["audit_slots"]+=is_audit
        for j,(col,role) in enumerate(((A,"A"),(B,"B"))):
            out="" if cnt[j] is None else str(cnt[j])
            assert report[col]==("" if ys[j]<0 else str(ys[j])) and report[role+"_count"]==out
            assert report[role+"_reason"]==trans[why[j]]
            assert tape[col]==("" if shown[j]<0 else str(shown[j]))
            stat[role+"_known"]+=ys[j]>=0;stat[role+"_released"]+=shown[j]>=0
            stat[role+"_busy"]+=ys[j]==1;stat[role+"_zero_count"]+=cnt[j]==0
            if j==0 and is_audit:
                k="missing" if ys[0]<0 else "busy" if ys[0] else "quiet"
                stat["audit_"+k]+=1;stat["audit_recorded_zero"]+=cnt[0]==0
            if j==0 and target and ys[0]<0:
                missing.append(dict(timestamp=st,reason=why[j],held=is_audit))
        stat["both_known"]+=all(x>=0 for x in ys)
        months=diag[wall.strftime("%Y-%m")];months["intended"]+=1;months["audit_slots"]+=is_audit
        if is_audit:months[("audit_quiet","audit_busy","audit_missing")[ys[0]]]+=1
        stamps.append(st);labels.append(ys);hidden.append(is_audit);feed.append(shown)
        wall+=timedelta(hours=1)
    assert next(assess,None) is None and next(feedback,None) is None
    with (folder/"day_mask.csv").open() as fdates:
        mask=list(csv.DictReader(fdates))
    assert list(dates)==[r["date"] for r in mask]
    for r in mask:
        d=dates[r["date"]]
        assert (r["sha256"],int(r["first_byte"]),int(r["A_held_out"]))==(d.hex(),d[0],int(d[0]<64))
    for v in diag.values():
        for k in ("audit_busy","audit_quiet","audit_missing"):v.setdefault(k,0)
        assert sum(v[k] for k in ("audit_busy","audit_quiet","audit_missing"))==v["audit_slots"]
    assert len(stamps)==35056 and len(stamps)==len(set(stamps))
    return stamps,np.array(labels,dtype=np.int8),np.array(hidden,bool),np.array(feed,dtype=np.int8),dict(
        raw_sha256=receipt["raw_response_sha256"],file_sha256={n:sha(folder/n) for n in ("source_receipt.json","assessment.csv.gz","feedback.csv.gz","day_mask.csv")},
        raw_rows=raw_rows,unique_raw_wall_hours=len(group),duplicates=sum(v.total()-len(v) for v in group.values()),
        conflicting_wall_hours=sum(len(v)>1 for v in group.values()),off_hour_wall_hours=len(mixed),excluded_wall_labels=hours["excluded_wall_labels"],
        masked_local_days=sum(d[0]<64 for d in dates.values()),warm=dict(diag.pop("warm")),score=dict(diag.pop("score")),
        missing_scored_A=missing,months=diag)


def issue_tables(name,stamps,feed):
    folder=R25/name;receipt=load(folder/"execution_receipt.json")
    assert receipt["status"]=="passed" and receipt["site"]==name
    files=("panels.csv.gz","issues.jsonl.gz","commitments.jsonl.gz")
    hashes={f:sha(folder/f) for f in files};assert all(receipt["sha256"][k]==v for k,v in hashes.items())
    hashes["execution_receipt.json"]=sha(folder/"execution_receipt.json")
    commits={(r["kind"],r["clock"],r["block"]):r for r in jrows(folder/files[2])}
    meta={(r["clock"],r["block"]):r["arms"] for r in jrows(folder/files[1]) if r["kind"]=="issue"}
    months=sorted(set(s[:7] for s in stamps))
    cut=next(i for i,s in enumerate(stamps) if s[:7]==months[24])
    paths={c:np.empty((len(stamps)-cut,len(ARMS)),float) for c in C}
    seen=Counter();states=defaultdict(list)
    hist=[]
    if name=="fremont":
        for root,names in ((R24,OLD24),(R23,OLD23)):
            path=root/name/files[0];digest=sha(path);hashes[root.parent.name+"_panels"]=digest
            assert digest==load(path.parent/"execution_receipt.json")["sha256"][path.name]
            hist.append((names,iter(csvrows(path))))
    for (c,block),group in groupby(csvrows(folder/files[0]),lambda r:(r["clock"],int(r["block"]))):
        rr=list(group);nn=len(rr);start=seen[c];seen[c]+=nn
        assert rr[0]["timestamp"]==rr[0]["issue_time"]
        for i,r in enumerate(rr,start):
            assert r["timestamp"]==stamps[i] and r["issue_time"]==rr[0]["timestamp"] and r["month"]==months[block]
            assert r["scenario"]=="permanent" and r["phase"]==("warm" if block<24 else "scored")
        sums=commits["issue",c,block]
        assert sums["rows"]==nn
        P={a:np.asarray([float(r["m_"+a]) for r in rr]) for a in ARMS}
        joint={a:np.asarray([[float(r[f"p_{a}_{k}"]) for k in STATES] for r in rr]) for a in ARMS}
        for a in ARMS:
            native=sha256(joint[a].astype(">f8").tobytes()+P[a].astype(">f8").tobytes()).hexdigest()
            assert native==sums["sha256"][a]
            assert np.all((P[a]>0)&(P[a]<1)) and np.max(abs(joint[a].sum(axis=1)-1))<1e-12
            assert np.max(abs(joint[a][:,1]+joint[a][:,3]-P[a]))<1e-12
        for names,old in hist:
            oldrows=[next(old) for r in rr]
            assert all(r["timestamp"]==s["timestamp"] and r["clock"]==s["clock"] and r["block"]==s["block"] for r,s in zip(rr,oldrows))
            for a in names:
                assert np.array_equal(P[a],[float(s["m_"+a]) for s in oldrows])
                assert np.array_equal(joint[a],[[float(s[f"p_{a}_{k}"]) for k in STATES] for s in oldrows])
        release=commits["release",c,block];ys=feed[start:start+nn]
        assert release["feedback_sha256"]==sha256(ys.tobytes()).hexdigest()
        assert (release["known_A"],release["known_B"])==tuple((ys>=0).sum(axis=0))
        day=[datetime.fromisoformat(r["timestamp"]) for r in rr];hour=np.array([t.hour for t in day]);wd=np.array([t.weekday() for t in day])
        x=np.column_stack([*(hour>=h for h in range(1,24)),wd<5,wd==5,wd==6]).astype("i1")
        assert sha256(x.tobytes()).hexdigest()==sums["features_sha256"]
        if block>=24:paths[c][start-cut:start-cut+nn]=np.column_stack([P[a] for a in ARMS])
        for a in ("domain_direct","direct","domain_staged","staged","domain_fixed_pair","fixed_pair","band","global"):
            object_=meta[c,block][a];features,offset=object_["state"]
            cell=np.zeros(nn,dtype="i1")
            for j in features:cell=2*cell+x[:,j]
            off=GRID[np.array(offset)[cell]]
            recon=P["bank"].copy();active=off!=0
            num=recon[active]*np.exp(off[active]);recon[active]=num/((1-recon[active])+num)
            assert np.array_equal(P[a],recon) and np.array_equal(joint[a][~active],joint["bank"][~active])
            if block>=24 and a in ("domain_direct","direct"):
                vals=sorted(set(cell.tolist()));states[c].append(dict(block=block,policy=a,features=features,offset_indices=offset,cell_codes=vals))
                if len(features)==2:
                    assert len(vals) in ((3,4) if a=="domain_direct" else (4,))
                    assert all(offset[k]==5 for k in range(4) if k not in vals)
        if block<24:
            assert all(np.array_equal(P[a],P["bank"]) for a in ARMS[:9])
    assert all(next(old,None) is None for _,old in hist) and seen==dict.fromkeys(C,len(stamps))
    assert len(meta)==96 and len(commits)==192
    return cut,paths,states,hashes


def price(p,y,use):
    z=-np.log1p(-p);o=-np.log(p)
    parts=[use&(y==i) for i in (0,1)]
    unknown=use&(y<0);n=int(sum(s.sum() for s in parts))
    abs_class=[cost[selection].sum(axis=0) for cost,selection in zip((z,o),parts,strict=True)]
    gu=z-z[:,[0]];go=o-o[:,[0]]
    class_gain=[g[sel].sum(axis=0) for g,sel in zip((gu,go),parts,strict=True)]
    loss=sum(abs_class);gain=sum(class_gain)
    assert np.max(abs(loss-loss[0]-gain))<1e-8
    abslo=loss+np.minimum(z,o)[unknown].sum(axis=0);abshi=loss+np.maximum(z,o)[unknown].sum(axis=0)
    lo=gain+np.minimum(gu,go)[unknown].sum(axis=0);hi=gain+np.maximum(gu,go)[unknown].sum(axis=0)
    out=dict(intended=int(use.sum()),known=n,quiet=int(parts[0].sum()),busy=int(parts[1].sum()),missing=int(unknown.sum()),policies={})
    for j,a in enumerate(ARMS):
        v=dict(loss=float(loss[j]) if n else None,absolute_bounds=[float(abslo[j]),float(abshi[j])],
               rank=1+int((loss<loss[j]).sum()) if n else None,gain=float(gain[j]) if n else None,gain_per_known=float(gain[j]/n) if n else None,
               gain_bounds=[float(lo[j]),float(hi[j])])
        for i,k in enumerate(("quiet","busy")):
            u=(gu,go)[i][unknown,j];v[k+"_loss"]=float(abs_class[i][j]) if out[k] else None
            v[k+"_gain"]=float(class_gain[i][j]) if out[k] else None
            v[k+"_bounds"]=[float(class_gain[i][j]+np.minimum(0,u).sum()),float(class_gain[i][j]+np.maximum(0,u).sum())]
        out["policies"][a]=v
    return out


def allocations(stamps,pp,y,held,A):
    months=defaultdict(list)
    for i,s in enumerate(stamps):months[s[:7]].append(i)
    tie=[sha256(f"BGT-R15-allocation-v1|{s}|{A}".encode()).digest() for s in stamps]
    selection=np.zeros(pp.shape,dtype="i1");ranks={}
    for j,a in enumerate(ARMS):
        for m,ids in months.items():
            chosen=sorted(ids,key=lambda i:(-pp[i,j],tie[i],stamps[i],A))[:len(ids)//10]
            selection[chosen,j]=1;ranks[m,a]=[stamps[i] for i in chosen]
    diff=selection[:,[0]]-selection
    out={}
    for scope,sel in (("all",np.ones(len(stamps),bool)),("withheld",held)):
        missing=sel&(y<0);known=sel&(y==1)
        absolute=selection[known].sum(axis=0);g=diff[known].sum(axis=0)
        lo=g+np.minimum(diff[missing],0).sum(axis=0);hi=g+np.maximum(diff[missing],0).sum(axis=0)
        out[scope]={a:dict(selections=int(selection[sel,j].sum()),known_selected=int(selection[sel&(y>=0),j].sum()),hits=int(absolute[j]),
                            abs_bounds=[int(absolute[j]),int(absolute[j]+selection[missing,j].sum())],domain_minus_comparator_hits=int(g[j]),
                            paired_hit_bounds=[int(lo[j]),int(hi[j])],shared=int((sel&(selection[:,j]==1)&(selection[:,0]==1)).sum()))
                    for j,a in enumerate(ARMS)}
    return out,ranks


def near(a,b):
    if a is None or b is None:assert a is None and b is None,(a,b)
    else:assert abs(a-b)<1e-8,(a,b)


def check_official(doc,result):
    for c,v in result.items():
        official=doc["scenarios"]["permanent"]["clocks"][c]["all"]
        for s,q in v["scores"].items():
            for a,p in q["policies"].items():
                f=official["arms"][a]["a"][s]
                assert [q[k] for k in ("intended","known","missing")]==[f[k] for k in ("intended","valid","missing")]
                assert p["rank"]==f["rank"]
                near(p["loss"],f["observed_nats"])
                for j,k in enumerate(("lower_nats","upper_nats")):near(p["absolute_bounds"][j],f[k])
                for k in ("busy","quiet"):near(p[k+"_loss"],f["by_class"][k]["nats"])
                if a==ARMS[0]:continue
                pair=official["comparisons"][ARMS[0]+"_vs_"+a]["a"][s]
                near(p["gain"],pair["observed_nats"]);near(p["gain_per_known"],pair["nats_per_valid"])
                for j,k in enumerate(("lower_nats","upper_nats")):near(p["gain_bounds"][j],pair[k])
                for k in ("busy","quiet"):
                    cls=pair["by_class"][k];assert cls["n"]==q[k]
                    near(p[k+"_gain"],cls["nats"])
                    near(p[k+"_bounds"][0],cls["class_gain_lower_nats"]);near(p[k+"_bounds"][1],cls["class_gain_upper_nats"])
        for a,s in v["busy_hour_plans"]["all"].items():
            ref=official["arms"][a]["schedules"]["a"]["all"]
            assert (s["hits"],s["known_selected"],s["selections"],*s["abs_bounds"])==(ref["additive_observed_hits"],ref["valid_shifts"],ref["shifts"],ref["identified_hits"],ref["possible_hits"])
            if a!=ARMS[0]:
                ref=official["comparisons"][ARMS[0]+"_vs_"+a]["schedules"]["a"]
                assert (s["domain_minus_comparator_hits"],*s["paired_hit_bounds"])==(ref["additive_observed_hit_gain"],ref["lower"],ref["upper"])


def verify_closures(name):
    actions=defaultdict(list)
    arms=("domain_direct","direct")
    states={}
    for r in jrows(R25/name/"issues.jsonl.gz"):
        c,t=r["clock"],r["block"]
        if r["kind"]=="issue":
            for a in arms:states[c,t,a]=r["arms"][a]["state"]
            continue
        for a in arms:
            v=r["arms"][a]["review"]
            if not v:continue
            roles=v["role_states"];loss=v["role_losses"];gain=v["gains"];reason=v["reason"]
            if reason=="four_releases":
                assert v["panels_used"]==4
                for k,reference,choice in (("ti","I","T"),("tr","R","T"),("ts0","S0","T"),("ts1","S1","T"),("ri","I","R")):
                    if gain[k] is not None:
                        near(gain[k],loss[reference]-loss[choice])
                passes="T" in roles and gain["ti"]>=log(20) and all(gain[k]>=log(10) for k in ("tr","ts0","ts1") if gain[k] is not None)
                role="T" if passes else "R" if gain["ri"]>=log(20) else "I"
                assert role==v["decision_role"]
            else:
                assert reason=="terminal_censored" and v["decision_role"]=="censored"
            first=None if v["terminal"] else t+(2 if c=="delayed" else 1)
            assert v["effective_issue_id"]==(first if v["decision_role"] in ("T","R") else None)
            actions[c].append(dict(policy=a,opening=v["origin"],last_review_block=t,first_possible_service=first,
                                  terminal=v["terminal"],decision=v["decision_role"],selected_state=v["post_state"],
                                  nominated_features=roles.get("T",[None])[0],vetoes=v["vetoes"]))
    for c,rows_ in actions.items():
        for r in rows_:
            if r["first_possible_service"] is not None:
                assert states[c,r["first_possible_service"],r["policy"]]==r["selected_state"]
    return actions


def run(name):
    stamps,labels,held,feed,source=membership(name)
    cut,paths,states,hashes=issue_tables(name,stamps,feed)
    stamps=stamps[cut:];labels=labels[cut:,0];held=held[cut:]
    masks={"all":np.ones(len(stamps),bool),"withheld":held,"nonwithheld":~held}
    clocks={};ranks={};actions=verify_closures(name);A=SITES[name][4];months=sorted(set(t[:7] for t in stamps))
    for c,p in paths.items():
        res={k:price(p,labels,sel) for k,sel in masks.items()}
        al,ranks[c]=allocations(stamps,p,labels,held,A)
        month={}
        for m in months:
            sel=np.array([t[:7]==m for t in stamps])&held
            out=price(p,labels,sel);p1=out["policies"]["direct"]
            month[m]=dict(intended=out["intended"],known=out["known"],missing=out["missing"],busy=out["busy"],quiet=out["quiet"],
                         **{k:p1[k] for k in ("gain","gain_bounds","quiet_gain","busy_gain")})
        for k in ("gain","busy_gain","quiet_gain"):
            near(sum(r[k] or 0 for r in month.values()),res["withheld"]["policies"]["direct"][k])
        changed=p[:,0]!=p[:,1]
        witnesses=[]
        for i in np.flatnonzero(labels<0):
            g0=np.log1p(-p[i,0])-np.log1p(-p[i,1]);g1=np.log(p[i,0])-np.log(p[i,1])
            witnesses.append(dict(timestamp=stamps[i],held=bool(held[i]),domain_probability=p[i,0],original_probability=p[i,1],possible_gain_quiet=g0,possible_gain_busy=g1))
        clocks[c]=dict(scores=res,busy_hour_plans=al,monthly_primary=month,served_pair_states=states[c],review_dispositions=actions[c],
            original_vs_domain_unequal_rows=int(changed.sum()),unequal_held_rows=int((held&changed).sum()),missing_primary_completions=witnesses)
    folder=R25/name;official_checked=False;nassign=0
    if (folder/"schedule_costs.json").is_file():
        doc=load(folder/"results.json");assert doc["original_panel_sha256"]==hashes["panels.csv.gz"]
        check_official(doc,clocks)
        sched=folder/"schedule.csv.gz";assert sha(sched)==doc[sched.name]["sha256"]
        offsets={t:i for i,t in enumerate(stamps)};counts=Counter()
        for r in csvrows(sched):
            if r["design"]!="a":continue
            c,m,a=r["clock"],r["month"],r["arm"];idx=counts[c,m,a]
            t=r["timestamp"];assert r["direction"]==A and int(r["rank"])==idx+1 and ranks[c][m,a][idx]==t
            y=labels[offsets[t]];assert r["observed_hit"]==("" if y<0 else str(int(y)))
            counts[c,m,a]+=1
        assert all(counts[c,m,a]==len(seq) for c in C for (m,a),seq in ranks[c].items())
        nassign=sum(counts.values());official_checked=True;hashes["results.json"]=sha(folder/"results.json")
    return dict(site=name,gain_definition="Comparator loss minus domain_direct loss on the same held readings; positive favors certified direct.",
                source=source,issue_files=hashes,verified_original_A_assignments=nassign,official_prices_checked=official_checked,clocks=clocks)


if __name__=="__main__":
    if "--source-only" in sys.argv:
        for name in SITES:
            v=membership(name)[-1];print(name,v["score"],v["missing_scored_A"],flush=True)
    else:
        missing=[name for name in SITES if not (R25/name/"execution_receipt.json").exists()]
        if missing:raise SystemExit("Awaiting issued panel receipts for "+", ".join(missing))
        results={n:run(n) for n in SITES}
        (HERE/"primary_field.json").write_text(json.dumps(results,indent=2,allow_nan=False)+"\n")
        for n,r in results.items():
            print(n,[(k,v["scores"]["withheld"]["policies"]["direct"]["gain"]) for k,v in r["clocks"].items()],r["official_prices_checked"])
