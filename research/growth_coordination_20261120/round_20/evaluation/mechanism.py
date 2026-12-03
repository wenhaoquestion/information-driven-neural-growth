"""Reconstruct original tree service, fitting support and confirmation on the learner feedback tapes."""
import argparse
from collections import Counter, defaultdict
import csv
from datetime import datetime
import gzip
import hashlib
import importlib.util
import io
from itertools import groupby
import json
import math
from pathlib import Path
import sys

import numpy as np

HERE=Path(__file__).resolve().parent
OLD=HERE.parents[1]/"round_19/evaluation/mechanism.py"
spec=importlib.util.spec_from_file_location("r19_fixed_tree_geometry",OLD)
tree=importlib.util.module_from_spec(spec);sys.modules[spec.name]=tree;spec.loader.exec_module(tree)
canon,near,tag=tree.canonical,tree.near,tree.tag
SCENARIOS=("masked","natural")
CLOCKS={"delayed":2,"prompt":1}
GATED=("obs","complete","fit_obs","gate_obs","root_obs","root_complete")
TREES=(*GATED,"base","warm_root","warm_tree","immediate")
OTHERS=("bank_obs","bank_complete","month","pooled","product")
RANK_OBS={"obs","fit_obs","root_obs","immediate"}
GATE_OBS={"obs","gate_obs","root_obs","immediate"}
COUNTS=("complete","discordant","north_only","south_only","neither")
METRICS=("complete","single","joint","coarsened","observed")  # observed = constant-reduced ranking score.
FILES=("review_service.csv","stage_service.csv","state_runs.csv","split_parent.csv","fit_support.csv")


class Block(tree.Block):
    def __post_init__(self):
        super().__post_init__()
        self.one=[(self.y[:,j]>=0)&(self.y[:,1-j]<0) for j in (0,1)]
        self.n=dict(complete=self.ncomplete,discordant=self.ndiscord,north_only=int(self.one[0].sum()),
                    south_only=int(self.one[1].sum()),neither=int((self.y<0).all(axis=1).sum()))
        self.digest=hashlib.sha256(self.y.astype("i1").tobytes()).hexdigest()

    def score_prob(self,p):
        basic=super().score_prob(p)
        losses=[]
        for j,mask in enumerate(self.one):
            a=p[mask];y=self.y[mask,j]
            mass=np.where(y,a[:,3]+a[:,1+j],a[:,0]+a[:,2-j])
            losses.append(-np.log(mass).sum())
        single=float(sum(losses));cond=basic["conditional"];joint=basic["joint"]
        return dict(complete=cond,single=single,joint=joint,coarsened=joint+single,observed=cond+single)


def amounts(blocks,ids,new,old):
    new,old=canon(new),canon(old);ids=list(ids)
    out=dict(months=len(ids),intended=sum(len(blocks[t].y) for t in ids))
    out.update({k:sum(blocks[t].n[k] for t in ids) for k in COUNTS})
    for k in METRICS:out[k+"_gain"]=math.fsum(blocks[t].score(old)[k]-blocks[t].score(new)[k] for t in ids)
    near(out["complete_gain"],out["joint_gain"]);near(out["observed_gain"],out["coarsened_gain"])
    return out


def load_inputs(folder,source):
    tapes={}
    for sc in SCENARIOS:
        with gzip.open(source/f"feedback_{sc}.csv.gz","rt",newline="") as f:
            reader=csv.DictReader(f);assert reader.fieldnames==["timestamp","north","south"]
            tape={r["timestamp"]:[int(r[k]) if r[k] else -1 for k in ("north","south")] for r in reader}
        tapes[sc]=tape
    blocks=defaultdict(dict);records=defaultdict(list);shadow={};services={}
    with gzip.open(folder/"panels.csv.gz","rt",newline="") as f:
        for (sc,c,t),seq in groupby(csv.DictReader(f),lambda r:(r["scenario"],r["clock"],int(r["block"]))):
            rows=list(seq);stamps=[r["timestamp"] for r in rows];cells=np.array([int(r["cell"]) for r in rows],dtype=np.int8)
            for ts,cell in zip(stamps,cells):
                dt=datetime.fromisoformat(ts);assert cell==3*dt.hour+max(0,dt.weekday()-4)
            arms=(*TREES,*OTHERS) if rows[0]["phase"]=="scored" else ("base",)
            p={a:tree.probabilities(rows,"p_"+a) for a in arms}
            y=np.array([tapes[sc][ts] for ts in stamps],dtype=np.int8)
            assert (sc,c) in ((s,clk) for s in SCENARIOS for clk in CLOCKS) and t not in blocks[sc,c]
            blocks[sc,c][t]=Block(rows[0]["month"],stamps,cells,y,p)
    for (sc,c),data in blocks.items():
        assert list(tapes[sc])==[s for b in data.values() for s in b.stamps]
    with gzip.open(folder/"issues.jsonl.gz","rt") as f:
        for line in f:
            r=json.loads(line)
            if r["phase"]!="warm":records[r["scenario"],r["clock"]].append(r)
    for name,keys,idname,table in (("shadows.csv.gz",("inc","nom","parent"),"shadow_index",shadow),
                                   ("split_service.csv.gz",("tree","parent"),"comparison_index",services)):
        with gzip.open(folder/name,"rt",newline="") as f:
            for idx,seq in groupby(csv.DictReader(f),lambda r:(r["scenario"],r["clock"],r["arm"],int(r["block"]),int(r[idname]))):
                rows=list(seq);sc,c,a,t,i=idx
                assert idx not in table and [r["timestamp"] for r in rows]==blocks[sc,c][t].stamps
                table[idx]=int(rows[0]["origin"]),{k:tree.probabilities(rows,k) for k in keys}
    return blocks,records,shadow,services,json.loads((folder/"commission.json").read_bytes())["scenarios"]


def fit(b,rank,warm):
    obj=rank["rank_objective"];ids=rank["history_block_ids"];old=canon(rank["incumbent_tree"]);new=canon(rank["winner_tree"])
    counts={k:sum(b[t].n[k] for t in ids) for k in COUNTS}
    assert all(rank[k+"_rows"]==v for k,v in counts.items())
    assert rank["score_rows"]==counts["discordant"]+(counts["north_only"]+counts["south_only"] if obj=="observed" else 0)
    assert rank["ineligible_split_candidates"]==121*rank["ineligible_splits"]
    def loss(tr,k):return tree.totals(b,ids,tr,k,warm)
    old_loss=loss(old,obj);new_loss=loss(new,obj);near(old_loss,rank["incumbent_loss"]);near(new_loss,rank["winner_loss"])
    constant=loss(old,"joint")-loss(old,"complete");near(constant,rank["complete_constant_loss"])
    if obj=="observed":
        near(loss(old,"coarsened"),rank["raw_observed_incumbent_loss"]);near(loss(new,"coarsened"),rank["raw_observed_winner_loss"])
    out=dict(history=tag(ids),rank_objective=obj,rank_complete_rows=counts["complete"],rank_discordant_rows=counts["discordant"],
             rank_north_only_rows=counts["north_only"],rank_south_only_rows=counts["south_only"],rank_neither_rows=counts["neither"],scored_rows=rank["score_rows"],
             eligible_splits=rank["eligible_splits"],ineligible_splits=rank["ineligible_splits"],ineligible_split_candidates=rank["ineligible_split_candidates"],
             distinct_discordant_partitions=rank["distinct_partitions"],distinct_score_partitions=rank["distinct_score_partitions"],candidate_count=rank["candidate_count"],
             edit=rank["edit"],strict=rank["strict"],history_gain=old_loss-new_loss,parent_history_gain=None,discordant_low=None,discordant_high=None)
    if rank["edit"]=="split":
        p=tree.ranked_parent(b,rank,obj,warm);out.update(parent_history_gain=p["history_gain_vs_parent"],discordant_low=p["history_discordant_low"],discordant_high=p["history_discordant_high"])
        if obj=="observed":near(loss(canon(rank["parent_tree"]),"coarsened"),rank["raw_observed_parent_loss"])
    return out


def mark(rows,prefix_name):
    return {prefix_name+"_"+k:v for k,v in rows.items()}


def analyze(sc,clk,b,records,shadows,services,cut):
    issued={v["block"]:v for v in records if v["kind"]=="issue"}
    ids=sorted(issued);start,end=ids[0],ids[-1]+1;assert ids==list(range(start,end))
    delay=CLOCKS[clk];summ={};allrows=[[] for _ in FILES]
    reviews,stages,runs,splits,ranks=allrows
    for arm in (*TREES,*OTHERS):
        common=dict(scenario=sc,clock=clk,arm=arm)
        native=arm not in ("month","pooled","product")
        obj="observed" if arm in GATE_OBS else "complete";rank_obj="observed" if arm in RANK_OBS else "complete"
        totals={k:math.fsum(b[t].score_prob(b[t].p[arm])[k] for t in ids) for k in METRICS}
        summ[arm]={"loss_on_feedback":totals}
        if native:
            for r in records:
                t=r["due"]
                if t not in issued:continue
                released=r["release"][arm];bb=b[t]
                assert released["feedback_sha256"]==bb.digest and all(released[k+"_count"]==v for k,v in bb.n.items())
                score=bb.score_prob(bb.p[arm])
                for k,stored in (("complete","complete_loss"),("joint","complete_joint_loss"),("single","single_loss"),("coarsened","observed_loss")):
                    near(score[k],released["served_scores"][stored])
        if arm in OTHERS:continue
        meta={t:issued[t]["arms"][arm] for t in ids};served={t:canon(v["tree"]) for t,v in meta.items()};init=canon(cut[arm]["tree"])
        fits={};active={};service_events={};closing={};progress={};stage_ids=defaultdict(list);origin_rows={};adoptions={}
        def addfit(t,rank,stage,n,warm):
            if rank is None:return
            assert rank["rank_objective"]==("complete" if warm else rank_obj) and rank["confirm_objective"]==obj
            data=fit(b,rank,warm);ranks.append(dict(**common,block=t,month=b[t].month,phase=stage,step=n,**data))
            if rank["strict"]:fits[(stage,t,canon(rank["winner_tree"]))]=data
        addfit(start,cut[arm]["root_ranking"],"warm_root",0,True)
        for i,rank in enumerate(cut[arm]["warm_rankings"]):addfit(start,rank,"warm",i+1,True)
        for t in ids:
            m=meta[t];np.testing.assert_allclose(b[t].p[arm],b[t].prediction(served[t]),rtol=0,atol=3e-15)
            addfit(t,m["ranking"],"scored",0,False)
            if m["shadow_index"] is not None:stage_ids[m["review_origin"]].append(t)
        for r in records:
            e=r["release"][arm]
            if e is None:continue
            if e["progress"]:
                assert r["due"] not in progress;progress[r["due"]]=(r,e["progress"])
            if e["review"]:
                entry=e["review"];assert entry["origin"] not in closing;closing[entry["origin"]]=(r,entry)
            for i,entry in enumerate(e["split_service"]):service_events[r["due"],i]=entry
        for org,ts in sorted(stage_ids.items()):
            closure,v=closing.pop(org);m=meta[org];rank=m["ranking"];old=served[org];new=canon(m["nominee_tree"]);parent=canon(m["parent_tree"])
            assert (canon(v["incumbent_tree"]),canon(v["nominee_tree"]),canon(v["parent_tree"]))==(old,new,parent)
            assert rank["strict"] and canon(rank["winner_tree"])==new and ts==v["issued_issue_ids"] and ts==list(range(org,org+len(ts))) and len(ts)<=4
            cum=Counter();used=0;stop=None;discarded=[]
            for idx,t in enumerate(ts,1):
                rr,p=progress.pop(t);org_id,prob=shadows.pop((sc,clk,arm,t,idx));bb=b[t]
                assert (org_id,p["origin"],p["shadow_index"],meta[t]["shadow_index"])==(org,org,idx,idx)
                assert p["rank_objective"]==rank_obj and p["confirm_objective"]==obj and all(p[k+"_count"]==v for k,v in bb.n.items())
                terminal=rr["kind"]=="terminal";assert terminal==p["terminal"]==(t+delay>=end) and (terminal or rr["block"]==t+delay)
                losses={}
                for field,tr in (("inc",old),("nom",new),("parent",parent)):
                    if tr is None:assert prob[field] is None;continue
                    np.testing.assert_allclose(prob[field],bb.prediction(tr),atol=3e-15,rtol=0);losses[field]=bb.score_prob(prob[field])
                assert np.array_equal(prob["inc"],bb.p[arm])
                gain=losses["inc"][obj]-losses["nom"][obj]
                rawgain=losses["inc"]["coarsened"]-losses["nom"]["coarsened"]
                parentgain=losses["parent"][obj]-losses["nom"][obj] if parent is not None else None
                authoritative=stop is None;assert p["used"]==authoritative and p["discarded"]!=authoritative
                if authoritative:
                    used+=1;cum.update(bb.n)
                    for fld,stem in (("inc","incumbent"),("nom","nominee"),("parent","parent")):
                        if fld not in losses:assert p[stem+"_loss"] is None;continue
                        for met,key in ((obj,stem+"_loss"),("coarsened",stem+"_observed_loss")):
                            near(losses[fld][met],p[key]);cum[key]+=p[key]
                    near(gain,p["gain"]);cum["gain"]+=p["gain"];near(cum["gain"],p["cumulative_gain"])
                    assert all(cum[k]==p["cumulative_"+k] for k in COUNTS)
                    evidence=cum["discordant"]+(cum["north_only"]+cum["south_only"] if obj=="observed" else 0)
                    if evidence and p["cumulative_gain"]>=math.log(10):stop="upper"
                    elif evidence and p["cumulative_gain"]<=-math.log(10):stop="lower"
                    elif used==4:stop="horizon"
                    elif terminal and t==ts[-1]:stop="terminal_censored"
                    if stop:assert rr==closure
                    status=stop or "continue"
                else:
                    discarded.append(t);status="discarded_after_"+stop;assert p["gain"] is None
                stages.append(dict(**common,origin=org,origin_month=b[org].month,block=t,month=bb.month,stage=idx,used=authoritative,
                    decision=status,terminal=terminal,rank_objective=rank_obj,confirm_objective=obj,**bb.n,confirmation_gain=gain,
                    singleton_gain=losses["inc"]["single"]-losses["nom"]["single"],complete_gain=losses["inc"]["complete"]-losses["nom"]["complete"],
                    coarsened_gain=rawgain,parent_gain=parentgain,cumulative_decision_gain=p["cumulative_gain"]))
            assert stop==v["reason"] and discarded==v["discarded_issue_ids"] and used==v["panels_used"]
            for k in COUNTS:assert cum[k]==v["cumulative_"+k]
            for key in ("incumbent_loss","nominee_loss","incumbent_observed_loss","nominee_observed_loss"):
                near(cum[key],v[key])
            pg=None
            if parent is not None:
                near(cum["parent_loss"],v["parent_loss"]);near(cum["parent_observed_loss"],v["parent_observed_loss"])
                pg=cum["parent_loss"]-cum["nominee_loss"];near(pg,v["split_gain_over_parent"])
            term=closure["kind"]=="terminal";installed=stop=="upper" and not term;eff=closure["block"] if installed else None
            assert (v["qualified"],v["installed"],v["terminal"],v["effective_issue_id"])==(stop=="upper",installed,term,eff)
            rr=dict(**common,source="gated",origin=org,origin_month=b[org].month,rank_objective=rank_obj,confirm_objective=obj,old_tree=tag(old),nominee=tag(new),
                    parent=tag(parent),edit=rank["edit"],predicate=rank["predicate"],reason=stop,terminal=term,installed=installed,effective=eff,issued=len(ts),used=used,
                    discarded=len(discarded),**{k:cum[k] for k in COUNTS},gain=cum["gain"],coarsened_gain=cum["incumbent_observed_loss"]-cum["nominee_observed_loss"],
                    confirmation_gain_vs_parent=pg)
            reviews.append(rr);origin_rows[org]=rr
            if installed:active[eff]=(rr,old,new)
        assert not progress and not closing
        previous=init
        for t in ids:
            m=meta[t];im=m["immediate_edit"]
            if im:
                old,new=canon(im["incumbent_tree"]),canon(im["nominee_tree"]);assert old==previous and new==served[t] and t==im["effective_issue_id"]
                rr=dict(**common,source="immediate",origin=t,origin_month=b[t].month,rank_objective=rank_obj,confirm_objective=obj,
                        old_tree=tag(old),nominee=tag(new),parent=tag(canon(im["parent_tree"])),edit=im["edit"],predicate=im["predicate"],reason="immediate",
                        terminal=False,installed=True,effective=t,issued=0,used=0,discarded=0,**dict.fromkeys(COUNTS,0),gain=None,coarsened_gain=None,confirmation_gain_vs_parent=None)
                reviews.append(rr);active[t]=(rr,old,new)
            assert (previous!=served[t])==(t in active)
            if t in active:assert (previous,served[t])==active[t][1:]
            previous=served[t]
            for i,meta_serv in enumerate(m["service_comparisons"]):
                src=meta_serv["source"];org=meta_serv["origin"];cand=canon(meta_serv["tree"]);par=canon(meta_serv["parent_tree"])
                e=service_events.pop((t,i));o,ps=services.pop((sc,clk,arm,t,i))
                assert o==org==e["origin"] and (cand,par,src,obj)==(canon(e["tree"]),canon(e["parent_tree"]),e["source"],e["confirm_objective"])
                for k,tr in (("tree",cand),("parent",par)):np.testing.assert_allclose(ps[k],b[t].prediction(tr),atol=3e-15,rtol=0)
                trl=b[t].score_prob(ps["tree"]);pal=b[t].score_prob(ps["parent"])
                near(trl[obj],e["tree_loss"]);near(pal[obj],e["parent_loss"]);near(pal[obj]-trl[obj],e["gain_over_parent"])
                near(trl["coarsened"],e["tree_observed_loss"]);near(pal["coarsened"],e["parent_observed_loss"])
                assert all(e[k+"_count"]==v for k,v in b[t].n.items())
                f=fits["warm" if src=="warm" else "scored",org,cand]
                assert f["edit"]=="split" and f["discordant_low"]>0 and f["discordant_high"]>0
                confirmation=origin_rows.get(org) if src=="confirmed" else None
                splits.append(dict(**common,origin=org,origin_month=b[org].month,source=src,status=confirmation["reason"] if confirmation else src,
                    rank_objective=f["rank_objective"],confirm_objective=obj,split=tag(cand),parent=tag(par),historical_gain_vs_parent=f["parent_history_gain"],
                    historical_discordant_low=f["discordant_low"],historical_discordant_high=f["discordant_high"],
                    confirmation_gain_vs_parent=confirmation["confirmation_gain_vs_parent"] if confirmation else None,first_service=t,first_service_month=b[t].month,
                    intended=len(b[t].y),**b[t].n,served_tree=cand==served[t],gain_vs_parent=pal[obj]-trl[obj],coarsened_gain_vs_parent=pal["coarsened"]-trl["coarsened"]))
                if src=="confirmed":adoptions[org]=t
        assert not service_events
        empty=amounts(b,[],init,init)
        for org,rr in origin_rows.items():
            if not rr["installed"]:rr.update(**mark(empty,"service"),**mark(empty,"suffix"))
            if rr["edit"]!="split":continue
            if rr["installed"]:assert adoptions.pop(org)==rr["effective"];continue
            cand=canon(meta[org]["nominee_tree"]);f=fits["scored",org,cand]
            splits.append(dict(**common,origin=org,origin_month=b[org].month,source="uninstalled",status=rr["reason"],rank_objective=rank_obj,confirm_objective=obj,
                split=rr["nominee"],parent=rr["parent"],historical_gain_vs_parent=f["parent_history_gain"],historical_discordant_low=f["discordant_low"],
                historical_discordant_high=f["discordant_high"],confirmation_gain_vs_parent=rr["confirmation_gain_vs_parent"],first_service=None,first_service_month=None,
                intended=0,**dict.fromkeys(COUNTS,0),served_tree=None,gain_vs_parent=None,coarsened_gain_vs_parent=None))
        assert not adoptions
        changes=sorted({start,*active});telescope=Counter()
        for i,begin in enumerate(changes):
            stop=changes[i+1] if i+1<len(changes) else end;old=served[begin-1] if begin>start else init;new=served[begin]
            inv=amounts(b,range(begin,stop),new,old);suffix=amounts(b,range(begin,end),new,old)
            if begin in active:active[begin][0].update(**mark(inv,"service"),**mark(suffix,"suffix"))
            runs.append(dict(**common,start=begin,end=stop-1,start_month=b[begin].month,end_month=b[stop-1].month,tree=tag(new),tree_text=tree.show_tree(new),
                previous_tree=tag(old),leaves=tree.leaf_count(new),**mark(inv,"service"),**mark(suffix,"suffix")))
            for k in METRICS:telescope[k]+=suffix[k+"_gain"]
        for k in METRICS:near(telescope[k],tree.totals(b,ids,init,k)-totals[k])
        arm_fits=[x for x in ranks if x["arm"]==arm and x["phase"]=="scored"]
        summ[arm].update(initial_tree=init,initial_leaf_count=tree.leaf_count(init),changes=len(active),reviews=len(origin_rows),
                decisions=dict(Counter(x["reason"] for x in origin_rows.values())),terminal_qualified_uninstalled=sum(x["terminal"] and x["reason"]=="upper" for x in origin_rows.values()),
                multi_leaf_months=sum(tree.leaf_count(tr)>1 for tr in served.values()),max_leaves=max(tree.leaf_count(tr) for tr in served.values()),
                edits_installed=dict(Counter(x[0]["edit"] for x in active.values())),post_cut_rank_calls=len(arm_fits),
                no_eligible_splits_rank_calls=sum(x["eligible_splits"]==0 for x in arm_fits),
                scored_history_ineligible_split_candidates=sum(x["ineligible_split_candidates"] for x in arm_fits),gains_vs_initial=telescope)
    return allrows,dict(arms=summ,issues=len(ids),nonterminal_scored_releases=max(0,len(ids)-delay),terminal_scored_releases=min(len(ids),delay))


def run(folder,source):
    folder=Path(folder);source=Path(source);blocks,records,sh,sv,cut=load_inputs(folder,source);all_rows=[[] for _ in FILES];summary={}
    for sc in SCENARIOS:
        summary[sc]={}
        for c in CLOCKS:
            rows,summary[sc][c]=analyze(sc,c,blocks[sc,c],records[sc,c],sh,sv,cut[sc]["clocks"][c])
            for table,part in zip(all_rows,rows,strict=True):table.extend(part)
    assert not sh and not sv
    fallback=[
        ["scenario","clock","arm","source","origin","origin_month","rank_objective","confirm_objective","old_tree","nominee","parent","edit","predicate","reason",
         "terminal","installed","effective","issued","used","discarded",*COUNTS,"gain","coarsened_gain","confirmation_gain_vs_parent",
         *[s+"_"+k for s in ("service","suffix") for k in amounts({},[],tree.ZERO,tree.ZERO)]],
        ["scenario","clock","arm","origin","origin_month","block","month","stage","used","decision","terminal","rank_objective","confirm_objective",*COUNTS,
         "confirmation_gain","singleton_gain","complete_gain","coarsened_gain","parent_gain","cumulative_decision_gain"],
        [],
        ["scenario","clock","arm","origin","origin_month","source","status","rank_objective","confirm_objective","split","parent","historical_gain_vs_parent",
         "historical_discordant_low","historical_discordant_high","confirmation_gain_vs_parent","first_service","first_service_month","intended",*COUNTS,
         "served_tree","gain_vs_parent","coarsened_gain_vs_parent"],[]]
    payloads={n:tree.encode(r,list(r[0]) if r else fields) for n,r,fields in zip(FILES,all_rows,fallback,strict=True)}
    result=dict(scenarios=summary,output_rows={k:len(v) for k,v in zip(FILES,all_rows,strict=True)},
            output_sha256={n:hashlib.sha256(x).hexdigest() for n,x in payloads.items()},
            ledger_sha256={n:tree.sha(folder/n) for n in ("issues.jsonl.gz","panels.csv.gz","shadows.csv.gz","split_service.csv.gz","commission.json")},
            feedback_sha256={s:tree.sha(source/f"feedback_{s}.csv.gz") for s in SCENARIOS},
            metrics="Feedback only. Positive gain reduces loss. 'observed' is complete conditional plus singleton Bernoulli loss, 'coarsened' is full joint on complete plus singleton Bernoulli, and both have identical tree gains. Intervals end at next edit; suffix holds edited and previous tree fixed through the final panel on original q. No hidden assessment inputs.")
    for n,x in payloads.items():tree.publish(folder/n,x)
    tree.publish(folder/"mechanism.json",(json.dumps(result,indent=2,allow_nan=False)+"\n").encode())
    return result


if __name__=="__main__":
    p=argparse.ArgumentParser(description=__doc__);p.add_argument("--directory",type=Path,required=True);p.add_argument("--source",type=Path,default=HERE/"source")
    args=p.parse_args();run(args.directory,args.source)
