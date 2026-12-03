"""Audit the original issued field reviews and their actual service under the two native policies."""
import argparse
import csv
from collections import Counter,defaultdict
from datetime import datetime
import gzip
import hashlib
import importlib.util
from itertools import groupby
import json
import math
from pathlib import Path
import sys
import numpy as np

HERE=Path(__file__).resolve().parent
spec=importlib.util.spec_from_file_location("matched_native_service", HERE.parents[1]/"round_22/evaluation/mechanism.py")
native=importlib.util.module_from_spec(spec)
sys.modules[spec.name]=native
spec.loader.exec_module(native)
# Only these five original heads have a scored native tree at either site.
native.TREES=("guarded","unguarded","root","immediate","base")
TREES,OTHERS,TREE_FILES=native.TREES,native.OTHERS,native.FILES
CLOCKS,MATCHED,COUNTS,span,tree=native.CLOCKS,native.MATCHED,native.COUNTS,native.span,native.tree
parse_scalar,Block,sha=native.parse_scalar,native.Block,native.sha
SCENARIOS=("permanent",)
SITE={"fremont":("65db-xm6k","fremont_bridge_sb","fremont_bridge_nb"),
      "thomas":("t8i6-tipf","pedestrian_northbound","pedestrian_southbound")}

def read(folder,source,site):
    fields=SITE[site][1:]
    tapes={}
    for sc in SCENARIOS:
        with gzip.open(source/"feedback.csv.gz","rt",newline="") as f:
            rd=csv.DictReader(f);assert rd.fieldnames==["timestamp",*fields]
            tapes[sc]={r["timestamp"]:tuple(int(r[d]) if r[d] else -1 for d in fields) for r in rd}
    blocks=defaultdict(dict);records=defaultdict(list);shadow={};service={}
    with gzip.open(folder/"panels.csv.gz","rt",newline="") as f:
        for (sc,c,t),seq in groupby(csv.DictReader(f),lambda r:(r["scenario"],r["clock"],int(r["block"]))):
            rows=list(seq);stamps=[r["timestamp"] for r in rows];cells=np.array([int(r["cell"]) for r in rows],dtype=np.int8)
            for s,cell in zip(stamps,cells):
                dt=datetime.fromisoformat(s);assert cell==3*dt.hour+max(0,dt.weekday()-4)
            arms=(*TREES,*OTHERS) if rows[0]["phase"]=="scored" else ("base",)
            a={v:parse_scalar(rows,"m_"+v) for v in arms};p={v:tree.probabilities(rows,"p_"+v) for v in arms}
            for v in arms:np.testing.assert_allclose(a[v],p[v][:,1]+p[v][:,3],atol=2e-14,rtol=0)
            y=np.array([tapes[sc][s] for s in stamps],dtype=np.int8)
            assert t not in blocks[sc,c];blocks[sc,c][t]=Block(rows[0]["month"],stamps,cells,y,a,p)
    for (sc,c),block in blocks.items():assert list(tapes[sc])==[ts for b in block.values() for ts in b.stamps]
    with gzip.open(folder/"issues.jsonl.gz","rt") as f:
        for line in f:
            r=json.loads(line)
            if r["phase"]!="warm":records[r["scenario"],r["clock"]].append(r)
    for name,fields,key,dest in (("shadows.csv.gz",("inc","nom","parent"),"shadow_index",shadow),("split_service.csv.gz",("inc","tree","parent","served"),"comparison_index",service)):
        with gzip.open(folder/name,"rt",newline="") as f:
            for ix,seq in groupby(csv.DictReader(f),lambda r:(r["scenario"],r["clock"],r["arm"],int(r["block"]),int(r[key]))):
                sc,c,a,t,i=ix;rows=list(seq);assert [r["timestamp"] for r in rows]==blocks[sc,c][t].stamps and ix not in dest
                probs={k:parse_scalar(rows,"m_"+k) for k in fields}
                for k,p in probs.items():
                    joint=tree.probabilities(rows,k)
                    if p is None:assert joint is None;continue
                    np.testing.assert_allclose(p,joint[:,1]+joint[:,3],atol=2e-14,rtol=0)
                dest[ix]=int(rows[0]["origin"]),probs
    return blocks,records,shadow,service,json.loads((folder/"commission.json").read_bytes())["scenarios"]


def native_headers():
    return [
        ["scenario","clock","arm","source","origin","origin_month","last_consumed_block","close_release_block","close_release_month","next_issue","incumbent_a_loss","nominee_a_loss","parent_a_loss","support_rule","old_tree","new_tree","parent","edit","predicate","reason","terminal","installed","effective_issue","issued","used","discarded",*COUNTS,
         "gain","zero_gain","one_gain","gain_vs_parent","gain_parent_vs_incumbent","matched_close","whole_threshold","decision_role","installed_role","selected_tree",*[k+"_choice" for k in MATCHED],
         *[p+"_"+k for p in ("service","suffix") for k in span({},[],tree.ZERO,tree.ZERO)]],
        ["scenario","clock","arm","origin","origin_month","block","month","stage","used","terminal","decision",*COUNTS,"incumbent_a_loss","nominee_a_loss","parent_a_loss","gain","zero_gain","one_gain","complete_a_gain","gain_vs_parent",
         "gain_parent_vs_incumbent","cumulative_decision_gain","cumulative_gain_tp","cumulative_gain_pi"],[],
        ["scenario","clock","arm","origin","origin_month","source","closed","decision_role","incumbent","split","parent","history_gain_ti","history_gain_tp","history_a_low","history_a_high",
         "confirmation_gain_ti","confirmation_gain_tp","confirmation_gain_pi","first_issue","first_month","first_intended",*COUNTS,"actual_next_tree","first_loss_measured","first_incumbent_loss","first_parent_loss","first_nominee_loss","first_mean_gain_tp","first_gain_ti","first_gain_tp","first_gain_pi",
         "selected_vs_retaining","selected_zero_vs_retaining","selected_one_vs_retaining"],[]]

OP_KEYS=("site","clock","native_prefix","kind","issue","month","due","origin","origin_month","edit","whole_close",
         "native_decision","guarded_choice","unguarded_choice","different_role","different_tree","future_issue_opportunity",
         "pending_carried_by_native","old_tree","nominee_tree","parent_tree","native_installed","g_tree","u_tree")
PRICES=("site","clock","arm","kind","source","decision_role","origin","block","month","index","sample","intended","known","quiet","busy",
        "incumbent_loss","nominee_loss","parent_loss","served_loss","gain_ti","gain_tp","gain_pi","served_vs_incumbent","ti_quiet","ti_busy")


def opportunities(site,clock,records,reviews):
    by_origin={(r["arm"],r["origin"]):r for r in reviews if r["source"]=="gated"}
    result=[]
    for rec in records:
        for arm in ("guarded","unguarded"):
            event=rec["release"][arm]
            rev=event.get("review") if event else None
            terminal=rec["kind"]=="terminal"
            arm_state=rec.get("arms",{}).get(arm,{})
            row=dict.fromkeys(OP_KEYS)
            row.update(site=site,clock=clock,native_prefix=arm,kind=rec["kind"],issue=rec["block"],month=rec["month"],due=rec["due"],
                       pending_carried_by_native=arm_state.get("pending_review_block"),different_role=False,different_tree=False,
                       future_issue_opportunity=False,native_installed=False)
            if rev:
                o=rev["origin"];r=by_origin[arm,o];native_role=r["decision_role"]
                g,u=r["guarded_choice"],r["unguarded_choice"]
                if g is None:g=u=native_role
                trees={"I":r["old_tree"],"T":r["new_tree"],"P":r["parent"],"censored":r["old_tree"]}
                assert g in trees and u in trees and trees[g] and trees[u]
                assert native_role==(g if arm=="guarded" else u)
                row.update(origin=o,origin_month=r["origin_month"],edit=r["edit"],whole_close=r["reason"],native_decision=native_role,
                           guarded_choice=g,unguarded_choice=u,different_role=g!=u,different_tree=trees[g]!=trees[u],
                           future_issue_opportunity=bool(not terminal and trees[g]!=trees[u]),old_tree=r["old_tree"],nominee_tree=r["new_tree"],
                           parent_tree=r["parent"],native_installed=r["installed"],g_tree=trees[g],u_tree=trees[u])
            result.append(row)
    return result


def prices(site,roles,blocks,shadows,service,assessment):
    result=[]
    for kind,registry in (("issued_shadow",shadows),("first_service",service)):
        for (scenario,clock,arm,t,index),(origin,ps) in registry.items():
            block=blocks[scenario,clock][t]
            y=np.array([assessment[s] for s in block.stamps],dtype="i1")
            public=block.y[:,0]>=0; known=y>=0
            assert np.array_equal(y[public],block.y[public,0])
            digest=SITE[site][0]
            held=np.array([hashlib.sha256(f"R23-A|{digest}|{s[:10]}".encode()).digest()[0]<64 for s in block.stamps])
            assert np.array_equal(public,known & ~held)
            for name,sel in (("released",~held),("withheld",held),("all",np.ones(len(y),dtype=bool))):
                key="nom" if kind=="issued_shadow" else "tree"
                scores={}
                for k,v in ps.items():
                    if v is not None:
                        scores[k]=(-np.log1p(-v[sel & (y==0)]).sum(),-np.log(v[sel & (y==1)]).sum())
                gap=lambda left,right:float(sum(scores[left])-sum(scores[right])) if left in scores and right in scores else None
                if "parent" in scores:native.near(gap("inc",key),gap("inc","parent")+gap("parent",key))
                src,role=roles.get((clock,arm,t,index),(None,None)) if kind=="first_service" else ("prospective",None)
                if kind=="first_service":assert src is not None
                def measurable(k):return float(sum(scores[k])) if k in scores and (sel&known).any() else None
                result.append(dict(site=site,clock=clock,arm=arm,kind=kind,source=src,decision_role=role,origin=origin,block=t,month=block.month,
                    index=index,sample=name,intended=int(sel.sum()),known=int((known&sel).sum()),quiet=int((sel&(y==0)).sum()),busy=int((sel&(y==1)).sum()),
                    incumbent_loss=measurable("inc"),nominee_loss=measurable(key),parent_loss=measurable("parent"),served_loss=measurable("served"),
                    gain_ti=gap("inc",key),gain_tp=gap("parent",key),gain_pi=gap("inc","parent"),served_vs_incumbent=gap("inc","served"),
                    ti_quiet=float(scores["inc"][0]-scores[key][0]),ti_busy=float(scores["inc"][1]-scores[key][1])))
    return result


def run(site,folder,source):
    folder,source=Path(folder),Path(source)
    with gzip.open(source/"assessment.csv.gz","rt") as f:
        reader=csv.DictReader(f)
        assert reader.fieldnames==["timestamp",*SITE[site][1:],"A_reason","B_reason","A_count","B_count"]
        a={r["timestamp"]:int(r[SITE[site][1]]) if r[SITE[site][1]] else -1 for r in reader}
    b,r,sd,sv,cut=read(folder,source,site)
    roles={}
    for (sc,clock),recs in r.items():
        for rec in recs:
            if rec["kind"]=="issue":
                for arm,row in rec["arms"].items():
                    for i,serv in enumerate(row["service_comparisons"]):
                        roles[clock,arm,rec["block"],i]=serv["source"],serv["decision_role"]
    rp=prices(site,roles,b,sd,sv,a)
    all_rows=[[] for _ in TREE_FILES];op=[];summary={}
    for c in CLOCKS:
        sc="permanent"
        tables,summary[c]=native.analyze(sc,c,b[sc,c],r[sc,c],sd,sv,cut[sc]["clocks"][c])
        op.extend(opportunities(site,c,r[sc,c],tables[0]))
        for arr,rows in zip(all_rows,tables,strict=True):
            arr.extend(dict(site=site,**row) for row in rows)
    assert not sd and not sv
    files={}
    for n,rows,header in zip(TREE_FILES,all_rows,native_headers(),strict=True):
        fields=list(rows[0]) if rows else ["site",*header]
        files[n]=tree.encode(rows,fields)
    for n,rows,keys in (("switch_opportunities.csv",op,OP_KEYS),("issued_shadow_prices.csv",rp,PRICES)):files[n]=tree.encode(rows,keys)
    for n,blob in files.items():tree.publish(folder/n,blob)
    result=dict(site=site,fields=SITE[site][1:],clocks=summary,output_rows={k:v.count(b"\n")-1 for k,v in files.items()},
        output_sha256={k:sha(v) for k,v in files.items()},source_sha256={k:tree.sha(source/k) for k in ("assessment.csv.gz","feedback.csv.gz")},
        ledger_sha256={k:tree.sha(folder/k) for k in ("panels.csv.gz","issues.jsonl.gz","shadows.csv.gz","split_service.csv.gz","commission.json")},
        switch_opportunities={c:{arm:sum(x["future_issue_opportunity"] for x in op if x["clock"]==c and x["native_prefix"]==arm) for arm in ("guarded","unguarded")} for c in CLOCKS},
        units="Natural-log A loss. Native review decisions and served intervals use the released A tape. Issued shadow prices separately include held-out readings and all valid readings. A positive comparison favors the candidate. No hybrid continuation was generated.")
    tree.publish(folder/"mechanism.json",(json.dumps(result,indent=2,allow_nan=False)+"\n").encode())
    return result


if __name__=="__main__":
    cli=argparse.ArgumentParser(description=__doc__)
    cli.add_argument("--site",choices=SITE,required=True)
    cli.add_argument("--directory",type=Path);cli.add_argument("--source",type=Path)
    args=cli.parse_args()
    run(args.site,args.directory or HERE/args.site,args.source or HERE/"source"/args.site)
