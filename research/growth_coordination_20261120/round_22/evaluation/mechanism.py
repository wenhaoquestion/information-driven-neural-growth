"""Audit original first-release factorial gate choices, installed parents, prospective alternates and later service."""
import argparse
from collections import Counter,defaultdict
import csv
from datetime import datetime
import gzip
import importlib.util
from itertools import groupby
import json
import math
from pathlib import Path
import sys
import numpy as np
HERE=Path(__file__).resolve().parent
OLD=HERE.parents[1]/"round_21/evaluation/mechanism.py"
spec=importlib.util.spec_from_file_location("r21_service_geometry",OLD);old=importlib.util.module_from_spec(spec);sys.modules[spec.name]=old;spec.loader.exec_module(old)
tree=old.tree
canon,tag,near,sha,parse_scalar,Block,span,pref=old.canon,old.tag,old.near,old.sha,old.parse_scalar,old.Block,old.span,old.pref
CLOCKS=old.CLOCKS;SCENARIOS=("permanent",)
MATCHED=("unguarded","guarded","unguarded_no_fallback","guarded_no_fallback")
GATED=(*MATCHED,"previous","root","topology")
TREES=(*GATED,"immediate","warm_tree","warm_root","base")
OTHERS=old.OTHERS;METRICS=old.METRICS;COUNTS=old.COUNTS
FILES=("review_service.csv","stage_service.csv","state_runs.csv","split_parent.csv","fit_support.csv")

def dispositions(ti,tp,pi):
    values={}
    for mode in MATCHED:
        if ti>=math.log(20) and (mode.startswith("unguarded") or tp>=math.log(10)):role="T"
        elif not mode.endswith("no_fallback") and pi>=math.log(20):role="P"
        else:role="I"
        values[mode]=role
    return values

def crossing(gain,count,panels,terminal_final,threshold):
    if count>0 and gain>=threshold:return "upper"
    if count>0 and gain<=-threshold:return "lower"
    if panels==4:return "horizon"
    if terminal_final:return "terminal_censored"
    return None

def optional_near(actual,expected):
    if expected is None:assert actual is None
    else:near(actual,expected)


def old_fit(blocks,r,phase,arm):
    return _geometry_fit(blocks,r,phase,"a_support" if arm in (*MATCHED,"previous") else arm)

_geometry_fit=old.fit

def read(folder,source):
    tapes={}
    for sc in SCENARIOS:
        with gzip.open(source/f"feedback_{sc}.csv.gz","rt",newline="") as f:
            rd=csv.DictReader(f);assert rd.fieldnames==["timestamp","north","south"]
            tapes[sc]={r["timestamp"]:tuple(int(r[d]) if r[d] else -1 for d in ("north","south")) for r in rd}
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


def analyze(sc,c,blocks,records,shadows,services,cut):
    issued={r["block"]:r for r in records if r["kind"]=="issue"};ids=sorted(issued);lo,hi=ids[0],ids[-1]+1;delay=CLOCKS[c]
    assert ids==list(range(lo,hi))
    tables=[[] for _ in FILES];reviews,stages,runs,splits,ranks=tables;stats={}
    for arm in (*TREES,*OTHERS):
        ident=dict(scenario=sc,clock=c,arm=arm);scope={}
        observed={k:math.fsum(blocks[t].parts(blocks[t].a[arm])[k] for t in ids) for k in METRICS}
        stats[arm]=dict(loss_on_feedback=observed)
        if arm in (*TREES,"bank"):
            for rec in records:
                t=rec["due"]
                if t not in issued:continue
                e=rec["release"][arm];b=blocks[t];scores=b.parts(b.a[arm]);assert e["feedback_sha256"]==b.digest
                assert all(e[k+"_count"]==v for k,v in b.n.items())
                for k in METRICS:near(scores[k],e["served_scores"][k])
                y=b.y[b.complete];p=b.p[arm][b.complete];near(float(-np.log(p[np.arange(len(y)),y[:,0]+2*y[:,1]]).sum()),e["served_scores"]["complete_joint_loss"])
        if arm in OTHERS:continue
        initial=canon(cut[arm]["tree"]);m={t:issued[t]["arms"][arm] for t in ids};served={t:canon(x["tree"]) for t,x in m.items()}
        fits={};groups=defaultdict(list);closed={};progress={};first={};active={};origins={};installs={}
        def history(t,r,phase,index):
            if r is None:return
            if phase=="scored":assert canon(r["incumbent_tree"])==(served[t] if not m[t]["immediate_edit"] else canon(m[t]["immediate_edit"]["incumbent_tree"]))
            f=old_fit(blocks,r,phase,arm);ranks.append(dict(**ident,block=t,month=blocks[t].month,step=index,**f))
            if r["strict"]:fits[phase,t,canon(r["winner_tree"])]=f
        history(lo,cut[arm]["root_ranking"],"warm_root",0)
        for j,r in enumerate(cut[arm]["warm_rankings"],1):history(lo,r,"warm",j)
        for t in ids:
            b=blocks[t];np.testing.assert_allclose(b.predict(served[t]),b.a[arm],atol=3e-15,rtol=0)
            history(t,m[t]["ranking"],"scored",0)
            if m[t]["shadow_index"] is not None:groups[m[t]["review_origin"]].append(t)
        for rec in records:
            t=rec["due"];e=rec["release"][arm]
            if not e:continue
            if e["progress"]:assert t not in progress;progress[t]=rec,e["progress"]
            if e["review"]:
                org=e["review"]["origin"];assert org not in closed;closed[org]=rec,e["review"]
            for i,x in enumerate(e["split_service"]):first[t,i]=x
        for org,panels in groups.items():
            close,rev=closed.pop(org);rank=m[org]["ranking"];old=served[org];nom=canon(m[org]["nominee_tree"]);par=canon(m[org]["parent_tree"])
            assert (canon(rev["incumbent_tree"]),canon(rev["nominee_tree"]),canon(rev["parent_tree"]))==(old,nom,par)
            assert rank["strict"] and canon(rank["winner_tree"])==nom and panels==rev["issued_issue_ids"] and len(panels)<=4 and panels==list(range(org,org+len(panels)))
            f=fits["scored",org,nom];matched=(par is not None and arm in MATCHED);threshold=math.log(20 if matched else 10);cumulative=Counter();retired=[];used=0;end=None
            for idx,t in enumerate(panels,1):
                rec,p=progress.pop(t);origin,ps=shadows.pop((sc,c,arm,t,idx));b=blocks[t];terminal=rec["kind"]=="terminal"
                assert (origin,p["origin"],p["block_id"],p["shadow_index"])==(org,org,t,idx) and (terminal or rec["block"]==t+delay)
                assert terminal==p["terminal"]==(t+delay>=hi)
                loss={}
                for k,tr in (("inc",old),("nom",nom),("parent",par)):
                    if tr is None:assert ps[k] is None;continue
                    np.testing.assert_allclose(ps[k],b.predict(tr),atol=3e-15,rtol=0);loss[k]=b.parts(ps[k])
                assert np.array_equal(ps["inc"],b.a[arm]) and all(p[k+"_count"]==v for k,v in b.n.items())
                gain={k:loss["inc"][k]-loss["nom"][k] for k in METRICS};pg=None if par is None else loss["parent"]["a_loss"]-loss["nom"]["a_loss"]
                pi=None if par is None else loss["inc"]["a_loss"]-loss["parent"]["a_loss"]
                if pg is not None:near(gain["a_loss"],pg+pi)
                allowed=end is None;assert allowed==p["used"] and allowed!=p["discarded"]
                if allowed:
                    used+=1;cumulative.update(b.n)
                    for n,k in (("inc","incumbent_loss"),("nom","nominee_loss"),("parent","parent_loss")):
                        if n in loss:near(loss[n]["a_loss"],p[k]);cumulative[k]+=p[k]
                        else:assert p[k] is None
                    for k,v in gain.items():cumulative[k]+=v
                    near(gain["a_loss"],p["gain"]);near(cumulative["a_loss"],p["cumulative_gain"])
                    assert p["panels_used"]==used and all(cumulative[k]==p["cumulative_"+k] for k in ("known_a","complete","discordant"))
                    optional_near(p["gain_tp"],pg);optional_near(p["gain_pi"],pi);near(p["gain_ti"],gain["a_loss"])
                    cumulative_pi=cumulative["incumbent_loss"]-cumulative["parent_loss"] if par is not None else None
                    cumulative_tp=cumulative["parent_loss"]-cumulative["nominee_loss"] if par is not None else None
                    optional_near(p["cumulative_gain_pi"],cumulative_pi);optional_near(p["cumulative_gain_tp"],cumulative_tp);near(p["cumulative_gain_ti"],cumulative["a_loss"])
                    end=crossing(p["cumulative_gain_ti"],cumulative["known_a"],used,terminal and t==panels[-1],threshold)
                    status=end or "continue"
                    if end:assert close==rec
                else:
                    retired.append(t);status="discarded_after_"+end;assert p["gain"] is None
                stages.append(dict(**ident,origin=org,origin_month=blocks[org].month,block=t,month=b.month,stage=idx,used=allowed,terminal=terminal,decision=status,
                    **b.n,incumbent_a_loss=loss["inc"]["a_loss"],nominee_a_loss=loss["nom"]["a_loss"],parent_a_loss=loss["parent"]["a_loss"] if par is not None else None,gain=gain["a_loss"],zero_gain=gain["a_zero_loss"],one_gain=gain["a_one_loss"],complete_a_gain=gain["complete_a_loss"],gain_vs_parent=pg,
                    gain_parent_vs_incumbent=pi,cumulative_decision_gain=p["cumulative_gain"],cumulative_gain_tp=p["cumulative_gain_tp"],cumulative_gain_pi=p["cumulative_gain_pi"]))
            assert end==rev["reason"] and retired==rev["discarded_issue_ids"] and used==rev["panels_used"]
            assert all(rev["cumulative_"+k]==cumulative[k] for k in ("known_a","complete","discordant"))
            near(cumulative["a_loss"],rev["cumulative_gain"]);pg=None
            for k in ("incumbent_loss","nominee_loss"):near(cumulative[k],rev[k])
            if par is not None:
                near(cumulative["parent_loss"],rev["parent_loss"]);pg=cumulative["parent_loss"]-cumulative["nominee_loss"];near(pg,rev["split_gain_over_parent"])
            terminal=close["kind"]=="terminal";ti=cumulative["a_loss"];pi=None;match_reason=None;choices=None
            if par is not None:
                pi=cumulative["incumbent_loss"]-cumulative["parent_loss"];near(ti,pg+pi)
                match_reason=crossing(rev["gain_ti"],cumulative["known_a"],used,terminal,math.log(20))
                if match_reason in ("upper","lower","horizon"):choices=dispositions(rev["gain_ti"],rev["gain_tp"],rev["gain_pi"])
                else:choices=dict.fromkeys(MATCHED,"censored" if match_reason=="terminal_censored" else "pending")
                assert rev["dispositions"]==choices and (par!=old or choices["guarded"]==choices["unguarded"])
                if nom==par:near(pg,0.)
            assert match_reason==rev["matched_close_reason"];near(rev["gain_ti"],ti)
            optional_near(rev["gain_pi"],pi);optional_near(rev["gain_tp"],pg)
            near(threshold,rev["whole_threshold"]);optional_near(rev["incremental_threshold"],math.log(10) if par is not None else None)
            role="censored" if end=="terminal_censored" else choices[arm] if matched else "T" if end=="upper" else "I"
            pick={"I":old,"T":nom,"P":par,"censored":None}[role];qualified=role in ("T","P");installed=qualified and not terminal
            eff=close["block"] if installed else None
            assert (rev["decision_role"],canon(rev["decision_tree"]),rev["qualified"],rev["installed"],rev["terminal"],rev["effective_issue_id"])==(role,pick,qualified,installed,terminal,eff)
            assert rev["installed_role"]==(role if installed else None) and canon(rev["installed_tree"])==(pick if installed else None)
            assert canon(rev["post_tree"])==(pick if installed else old)
            r=dict(**ident,source="gated",origin=org,origin_month=blocks[org].month,last_consumed_block=rev["block_id"],close_release_block=close["block"],close_release_month=close["month"],next_issue=None if terminal else close["block"],incumbent_a_loss=cumulative["incumbent_loss"],nominee_a_loss=cumulative["nominee_loss"],parent_a_loss=cumulative["parent_loss"] if par is not None else None,support_rule=f["support_rule"],old_tree=tag(old),new_tree=tag(nom),parent=tag(par),edit=rank["edit"],
                predicate=rank["predicate"],reason=end,terminal=terminal,installed=installed,effective_issue=eff,issued=len(panels),used=used,discarded=len(retired),
                **{k:cumulative[k] for k in COUNTS},gain=cumulative["a_loss"],zero_gain=cumulative["a_zero_loss"],one_gain=cumulative["a_one_loss"],gain_vs_parent=pg,gain_parent_vs_incumbent=pi,matched_close=match_reason,whole_threshold=threshold,decision_role=role,installed_role=role if installed else None,
                    selected_tree=tag(pick),**{k+"_choice":choices[k] if choices else None for k in MATCHED})
            origins[org]=r;reviews.append(r)
            if installed:active[eff]=(r,old,pick)
        assert not closed and not progress
        def split_row(org,cand,parent,inc,src,status,role,f,r,t):
            b=blocks[t] if t is not None else None
            sr=dict(**ident,origin=org,origin_month=blocks[org].month,source=src,closed=status,decision_role=role,incumbent=tag(inc),split=tag(cand),parent=tag(parent),
                history_gain_ti=f["history_gain"],history_gain_tp=f["history_gain_vs_parent"],history_a_low=f["a_low"],history_a_high=f["a_high"],
                confirmation_gain_ti=r["gain"] if r else None,confirmation_gain_tp=r["gain_vs_parent"] if r else None,confirmation_gain_pi=r["gain_parent_vs_incumbent"] if r else None,
                first_issue=t,first_month=b.month if b else None,first_intended=len(b.y) if b else 0,**(b.n if b else dict.fromkeys(COUNTS,0)),
                actual_next_tree=tag(served[t]) if b else None,first_loss_measured=bool(b and b.n["known_a"]),first_incumbent_loss=None,first_parent_loss=None,first_nominee_loss=None,first_mean_gain_tp=None,first_gain_ti=None,first_gain_tp=None,first_gain_pi=None,selected_vs_retaining=None,
                selected_zero_vs_retaining=None,selected_one_vs_retaining=None)
            splits.append(sr);return sr
        prev=initial
        for t in ids:
            im=m[t]["immediate_edit"];b=blocks[t]
            if im:
                old=canon(im["incumbent_tree"]);new=canon(im["nominee_tree"]);assert (prev,served[t],t)==(old,new,im["effective_issue_id"])
                f=fits["scored",t,new]
                r=dict(**ident,source="immediate",origin=t,origin_month=b.month,last_consumed_block=None,close_release_block=None,close_release_month=None,next_issue=t,incumbent_a_loss=None,nominee_a_loss=None,parent_a_loss=None,support_rule=f["support_rule"],old_tree=tag(old),new_tree=tag(new),
                    parent=tag(canon(im["parent_tree"])),edit=im["edit"],predicate=im["predicate"],reason="immediate",terminal=False,installed=True,effective_issue=t,issued=0,used=0,
                    discarded=0,**dict.fromkeys(COUNTS,0),gain=None,zero_gain=None,one_gain=None,gain_vs_parent=None,gain_parent_vs_incumbent=None,matched_close=None,whole_threshold=None,decision_role="T",installed_role="T",selected_tree=tag(new),**dict.fromkeys((k+"_choice" for k in MATCHED),None))
                reviews.append(r);active[t]=r,old,new
            assert (prev!=served[t])==(t in active)
            if t in active:assert (prev,served[t])==active[t][1:]
            prev=served[t]
            for i,meta in enumerate(m[t]["service_comparisons"]):
                e=first.pop((t,i));org,ps=services.pop((sc,c,arm,t,i));src=e["source"];role=e["decision_role"]
                assert org==meta["origin"]==e["origin"] and t==e["block_id"] and (src,role)==(meta["source"],meta["decision_role"])
                candidate,parent,inc,actually=(canon(e[k]) for k in ("nominee_tree","parent_tree","incumbent_tree","served_tree"))
                assert (candidate,parent,inc,actually)==tuple(canon(meta[k]) for k in ("nominee_tree","parent_tree","incumbent_tree","served_tree")) and actually==served[t]
                for k,tr in (("tree",candidate),("parent",parent),("inc",inc),("served",actually)):
                    np.testing.assert_allclose(ps[k],b.predict(tr),atol=3e-15,rtol=0)
                assert np.array_equal(ps["served"],b.a[arm])
                ls={k:b.parts(v) for k,v in ps.items()};ti=ls["inc"]["a_loss"]-ls["tree"]["a_loss"];tp=ls["parent"]["a_loss"]-ls["tree"]["a_loss"]
                pi=ls["inc"]["a_loss"]-ls["parent"]["a_loss"];near(ti,pi+tp)
                for k,v in (("gain_ti",ti),("gain_tp",tp),("gain_pi",pi),("gain_over_parent",tp),("tree_loss",ls["tree"]["a_loss"]),("parent_loss",ls["parent"]["a_loss"]),("incumbent_loss",ls["inc"]["a_loss"]),("nominee_loss",ls["tree"]["a_loss"])):near(e[k],v)
                assert all(e[k+"_count"]==b.n[k] for k in ("known_a","complete","discordant"))
                fit=fits["warm" if src=="warm" else "scored",org,candidate];r=origins.get(org) if src in ("confirmed","fallback","retained") else None
                if r is not None:
                    assert r["decision_role"]==role and not r["terminal"] and actually=={"I":inc,"T":candidate,"P":parent}[role];installs[org]=t
                sr=split_row(org,candidate,parent,inc,src,r["reason"] if r else src,role,fit,r,t)
                diff=lambda metric:ls["inc"][metric]-ls["served"][metric]
                sr.update(first_incumbent_loss=ls["inc"]["a_loss"],first_parent_loss=ls["parent"]["a_loss"],first_nominee_loss=ls["tree"]["a_loss"],first_mean_gain_tp=tp/b.n["known_a"] if b.n["known_a"] else None,first_gain_ti=ti,first_gain_tp=tp,first_gain_pi=pi,selected_vs_retaining=diff("a_loss"),
                          selected_zero_vs_retaining=diff("a_zero_loss"),selected_one_vs_retaining=diff("a_one_loss"))
        assert not first
        empty=span(blocks,[],initial,initial)
        for org,r in origins.items():
            if not r["installed"]:r.update(**pref("service",empty),**pref("suffix",empty))
            if r["edit"]!="split":continue
            if not r["terminal"]:
                assert org in installs and (installs[org]==r["effective_issue"] if r["installed"] else True);del installs[org]
            else:
                cand=canon(m[org]["nominee_tree"]);fit=fits["scored",org,cand]
                split_row(org,cand,canon(m[org]["parent_tree"]),served[org],"terminal",r["reason"],r["decision_role"],fit,r,None)
        assert not installs
        changes=sorted({lo,*active});tel=Counter()
        for i,t in enumerate(changes):
            stop=changes[i+1] if i+1<len(changes) else hi;old=served[t-1] if t>lo else initial;new=served[t]
            during=span(blocks,range(t,stop),new,old);suffix=span(blocks,range(t,hi),new,old)
            if t in active:active[t][0].update(**pref("service",during),**pref("suffix",suffix))
            runs.append(dict(**ident,start_block=t,end_block=stop-1,start_month=blocks[t].month,end_month=blocks[stop-1].month,tree=tag(new),description=tree.show_tree(new),
                leaves=tree.leaf_count(new),distinct_offsets=len(set(tree.cell_leaves(new))),old=tag(old),**pref("service",during),**pref("suffix",suffix)))
            for k in METRICS:tel[k]+=suffix[k+"_gain"]
        for k in METRICS:near(tel[k],tree.totals(blocks,ids,initial,k)-observed[k])
        rr=[r for r in ranks if r["arm"]==arm and r["phase"]=="scored"]
        stats[arm].update(initial_tree=initial,reviews=len(origins),edits=len(active),installed_edits=dict(Counter("fallback" if r[0]["installed_role"]=="P" else r[0]["edit"] for r in active.values())),
            decisions=dict(Counter(r["reason"] for r in origins.values())),terminal_uppers=sum(r["terminal"] and r["reason"]=="upper" for r in origins.values()),terminal_qualified_uninstalled=sum(r["terminal"] and r["decision_role"] in ("T","P") for r in origins.values()),split_disposition_counts=dict(Counter(r["decision_role"] for r in origins.values() if r["edit"]=="split")),
            scored_ranks=len(rr),blocked_by_legacy_locations=sum(r["blocked_by_legacy_locations"] for r in rr),
            eligible_a_locations=sum(r["eligible_a_splits"] for r in rr),eligible_legacy_locations=sum(r["eligible_legacy_splits"] for r in rr),
            literal_multi_months=sum(tree.leaf_count(tr)>1 for tr in served.values()),functional_multi_months=sum(len(set(tree.cell_leaves(tr)))>1 for tr in served.values()),telescoped_vs_initial=tel)
    return tables,dict(arms=stats,issues=len(ids),nonterminal_releases=len(ids)-delay,terminal_releases=delay)


def run(folder,source):
    folder=Path(folder);source=Path(source);b,r,sd,sv,cut=read(folder,source);all_rows=[[] for _ in FILES];summary={}
    for sc in SCENARIOS:
        summary[sc]={}
        for c in CLOCKS:
            tables,summary[sc][c]=analyze(sc,c,b[sc,c],r[sc,c],sd,sv,cut[sc]["clocks"][c])
            for a,z in zip(all_rows,tables,strict=True):a.extend(z)
    assert not sd and not sv
    fields=[
        ["scenario","clock","arm","source","origin","origin_month","last_consumed_block","close_release_block","close_release_month","next_issue","incumbent_a_loss","nominee_a_loss","parent_a_loss","support_rule","old_tree","new_tree","parent","edit","predicate","reason","terminal","installed","effective_issue","issued","used","discarded",*COUNTS,
         "gain","zero_gain","one_gain","gain_vs_parent","gain_parent_vs_incumbent","matched_close","whole_threshold","decision_role","installed_role","selected_tree",*[k+"_choice" for k in MATCHED],
         *[p+"_"+k for p in ("service","suffix") for k in span({},[],tree.ZERO,tree.ZERO)]],
        ["scenario","clock","arm","origin","origin_month","block","month","stage","used","terminal","decision",*COUNTS,"incumbent_a_loss","nominee_a_loss","parent_a_loss","gain","zero_gain","one_gain","complete_a_gain","gain_vs_parent",
         "gain_parent_vs_incumbent","cumulative_decision_gain","cumulative_gain_tp","cumulative_gain_pi"],[],
        ["scenario","clock","arm","origin","origin_month","source","closed","decision_role","incumbent","split","parent","history_gain_ti","history_gain_tp","history_a_low","history_a_high",
         "confirmation_gain_ti","confirmation_gain_tp","confirmation_gain_pi","first_issue","first_month","first_intended",*COUNTS,"actual_next_tree","first_loss_measured","first_incumbent_loss","first_parent_loss","first_nominee_loss","first_mean_gain_tp","first_gain_ti","first_gain_tp","first_gain_pi",
         "selected_vs_retaining","selected_zero_vs_retaining","selected_one_vs_retaining"],[]]
    packed={n:tree.encode(rows,list(rows[0]) if rows else fs) for n,rows,fs in zip(FILES,all_rows,fields,strict=True)}
    result=dict(scenarios=summary,output_rows=dict(zip(FILES,map(len,all_rows),strict=True)),output_sha256={n:sha(v) for n,v in packed.items()},
        ledger_sha256={n:tree.sha(folder/n) for n in ("panels.csv.gz","issues.jsonl.gz","shadows.csv.gz","split_service.csv.gz","commission.json")},
        feedback_sha256={s:tree.sha(source/f"feedback_{s}.csv.gz") for s in SCENARIOS},
        units="Unnormalized A Bernoulli loss on supplied feedback only. Positive gains favor new tree. First-service parent retains its historically selected coefficient; service intervals and suffixes use original per-issue direct-A baselines.")
    for name,blob in packed.items():tree.publish(folder/name,blob)
    tree.publish(folder/"mechanism.json",(json.dumps(result,indent=2,allow_nan=False)+"\n").encode());return result


if __name__=="__main__":
    p=argparse.ArgumentParser(description=__doc__);p.add_argument("--directory",type=Path,required=True);p.add_argument("--source",type=Path,default=HERE/"source")
    args=p.parse_args();run(args.directory,args.source)
