"""Reconstruct support, historical unsplit refits, original A-loss gates and later structural service."""
import argparse
from collections import Counter,defaultdict
import csv
from dataclasses import dataclass,field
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
OLD=HERE.parents[1]/"round_19/evaluation/mechanism.py"
spec=importlib.util.spec_from_file_location("r19_geometry",OLD);tree=importlib.util.module_from_spec(spec);sys.modules[spec.name]=tree;spec.loader.exec_module(tree)
canon,tag,near=tree.canonical,tree.tag,tree.near
CLOCKS={"delayed":2,"prompt":1};SCENARIOS=("permanent","natural")
TREES=("a_support","legacy","root","topology","immediate","warm_tree","warm_root","base");OTHERS=("bank","month","pooled","rolling")
GATED=("a_support","legacy","root","topology")
FILES=("review_service.csv","stage_service.csv","state_runs.csv","split_parent.csv","fit_support.csv")
COUNTS=("known_a","complete","discordant","a_only","b_only","neither")
METRICS=("a_loss","a_zero_loss","a_one_loss","complete_a_loss")
def sha(x):return hashlib.sha256(x).hexdigest()


@dataclass
class Block:
    month:str
    stamps:list
    cells:np.ndarray
    y:np.ndarray
    a:dict
    p:dict
    cache:dict=field(default_factory=dict)
    def __post_init__(self):
        self.known=self.y[:,0]>=0;e=self.y[:,1]>=0;self.complete=self.known&e;self.disc=self.complete&(self.y[:,0]!=self.y[:,1])
        self.n=dict(known_a=int(self.known.sum()),complete=int(self.complete.sum()),discordant=int(self.disc.sum()),
             a_only=int((self.known&~e).sum()),b_only=int((~self.known&e).sum()),neither=int((~self.known&~e).sum()))
        self.digest=sha(self.y.astype("i1").tobytes())
    def predict(self,tr):
        a=self.a["base"];offset=tree.OFFSETS[tree.cell_leaves(tr)[self.cells]];x=np.exp(offset)
        return np.where(offset==0,a,(a*x)/(1.-a+a*x)).clip(np.nextafter(0.,1.),np.nextafter(1.,0.))
    def parts(self,a):
        y=self.y[:,0];l0=-np.log1p(-a[y==0]).sum();l1=-np.log(a[y==1]).sum()
        cm=float(-np.log(a[self.complete&(y==1)]).sum()-np.log1p(-a[self.complete&(y==0)]).sum())
        return dict(a_loss=float(l0+l1),a_zero_loss=float(l0),a_one_loss=float(l1),complete_a_loss=cm)
    def score(self,tr):
        if tr not in self.cache:self.cache[tr]=self.parts(self.predict(tr))
        return self.cache[tr]


def span(b,ids,new,old):
    ts=list(ids);s=dict(months=len(ts),intended=sum(len(b[t].y) for t in ts))
    s.update({k:sum(b[t].n[k] for t in ts) for k in COUNTS})
    for k in METRICS:s[k+"_gain"]=math.fsum(b[t].score(old)[k]-b[t].score(new)[k] for t in ts)
    near(s["a_loss_gain"],s["a_zero_loss_gain"]+s["a_one_loss_gain"])
    return s


def parse_scalar(rows,k):
    if rows[0][k]=="":assert all(r[k]=="" for r in rows);return None
    p=np.array([float(r[k]) for r in rows]);assert ((p>0)&(p<1)).all()
    return p


def read(folder,source):
    tapes={}
    for sc in SCENARIOS:
        with gzip.open(source/f"feedback_{sc}.csv.gz","rt",newline="") as f:
            rd=csv.DictReader(f);assert rd.fieldnames==["timestamp","west","east"]
            tapes[sc]={r["timestamp"]:tuple(int(r[d]) if r[d] else -1 for d in ("west","east")) for r in rd}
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
    for name,fields,key,dest in (("shadows.csv.gz",("inc","nom","parent"),"shadow_index",shadow),("split_service.csv.gz",("tree","parent"),"comparison_index",service)):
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


def collect_support(cell_a,cell_d,tr,enabled):
    """Count admissible candidate locations by routing two independent 72-cell count vectors."""
    acc=Counter();details={}
    def visit(node,path,used,mask):
        if node[0]:
            j=node[1];v=tree.BITS[:,j]
            visit(node[2],path+(0,),(*used,j),mask&~v);visit(node[3],path+(1,),(*used,j),mask&v);return
        if not enabled or len(path)>=2:return
        sums=[int(arr[mask].sum()) for arr in (cell_a,cell_d)]
        for j in range(26):
            if j in used:continue
            hi=mask&tree.BITS[:,j];ha=int(cell_a[hi].sum());hd=int(cell_d[hi].sum())
            lo_a,lo_d=sums[0]-ha,sums[1]-hd
            acc["legal_split_locations"]+=1;acc["eligible_a_splits"]+=min(ha,lo_a)>0;acc["eligible_legacy_splits"]+=min(hd,lo_d)>0
            details[path,j]=(lo_a,ha,lo_d,hd)
    visit(tr,(),(),np.ones(72,dtype=bool));return acc,details


def fit(b,r,stage,arm):
    warm=stage!="scored";ids=r["history_block_ids"];old=canon(r["incumbent_tree"]);new=canon(r["winner_tree"])
    def cost(tr):return tree.totals(b,ids,tr,"a_loss",warm)
    oc=cost(old);nc=cost(new);near(oc,r["incumbent_loss"]);near(nc,r["winner_loss"])
    n={k:sum(b[t].n[k] for t in ids) for k in COUNTS}
    assert all(n[k]==r[k+"_rows"] for k in COUNTS)
    cell_a=np.zeros(72,int);cell_d=np.zeros(72,int)
    for t in ids:
        bb=b[t];cell_a+=np.bincount(bb.cells[bb.known],minlength=72);cell_d+=np.bincount(bb.cells[bb.disc],minlength=72)
    enabled=stage=="warm" or (stage=="scored" and arm in ("a_support","legacy","immediate"))
    su,detail=collect_support(cell_a,cell_d,old,enabled)
    assert all(r[k]==su[k] for k in ("legal_split_locations","eligible_a_splits","eligible_legacy_splits"))
    assert r["blocked_by_legacy_locations"]==su["eligible_a_splits"]-su["eligible_legacy_splits"]
    eligible=su["eligible_legacy_splits" if r["support_rule"]=="complete_discordant" else "eligible_a_splits"]
    assert r["eligible_splits"]==eligible and (su["legal_split_locations"]-eligible)*121==r["ineligible_split_candidates"]
    ret=dict(phase=stage,history=tag(ids),support_rule=r["support_rule"],rank_edit=r["edit"],strict=r["strict"],ranked_candidates=r["candidate_count"],
             **n,**{k:r[k] for k in ("legal_split_locations","eligible_a_splits","eligible_legacy_splits","blocked_by_legacy_locations","eligible_splits","ineligible_split_candidates",
             "distinct_partitions","distinct_score_partitions")},history_gain=oc-nc,history_gain_vs_parent=None,a_low=None,a_high=None,discordant_low=None,discordant_high=None)
    if r["edit"]=="split":
        path=tuple(r["path"]);j=r["predicate"];leaf=tree.subtree(old,path);parent=canon(r["parent_tree"]);assert leaf[0]==0
        opts=[tree.swap_leaf(old,path,(0,k)) for k in range(11)];costs=[cost(v) for v in opts];rounded=np.round(costs,10)
        idx=leaf[1] if rounded[leaf[1]]==rounded.min() else int(rounded.argmin());assert opts[idx]==parent
        near(costs[idx],r["parent_history_loss"]);a0,a1,d0,d1=detail[path,j]
        assert min(d0,d1)>0 if r["support_rule"]=="complete_discordant" else min(a0,a1)>0
        ret.update(history_gain_vs_parent=costs[idx]-nc,a_low=a0,a_high=a1,discordant_low=d0,discordant_high=d1)
    return ret


def pref(name,items):return {name+"_"+k:v for k,v in items.items()}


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
            f=fit(blocks,r,phase,arm);ranks.append(dict(**ident,block=t,month=blocks[t].month,step=index,**f))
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
            f=fits["scored",org,nom];cumulative=Counter();retired=[];used=0;end=None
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
                allowed=end is None;assert allowed==p["used"] and allowed!=p["discarded"]
                if allowed:
                    used+=1;cumulative.update(b.n)
                    for n,k in (("inc","incumbent_loss"),("nom","nominee_loss"),("parent","parent_loss")):
                        if n in loss:near(loss[n]["a_loss"],p[k]);cumulative[k]+=p[k]
                        else:assert p[k] is None
                    for k,v in gain.items():cumulative[k]+=v
                    near(gain["a_loss"],p["gain"]);near(cumulative["a_loss"],p["cumulative_gain"])
                    assert p["panels_used"]==used and all(cumulative[k]==p["cumulative_"+k] for k in ("known_a","complete","discordant"))
                    if cumulative["known_a"] and p["cumulative_gain"]>=math.log(10):end="upper"
                    elif cumulative["known_a"] and p["cumulative_gain"]<=-math.log(10):end="lower"
                    elif used==4:end="horizon"
                    elif terminal and t==panels[-1]:end="terminal_censored"
                    status=end or "continue"
                    if end:assert close==rec
                else:
                    retired.append(t);status="discarded_after_"+end;assert p["gain"] is None
                stages.append(dict(**ident,origin=org,origin_month=blocks[org].month,block=t,month=b.month,stage=idx,used=allowed,terminal=terminal,decision=status,
                    **b.n,gain=gain["a_loss"],zero_gain=gain["a_zero_loss"],one_gain=gain["a_one_loss"],complete_a_gain=gain["complete_a_loss"],gain_vs_parent=pg,
                    cumulative_decision_gain=p["cumulative_gain"]))
            assert end==rev["reason"] and retired==rev["discarded_issue_ids"] and used==rev["panels_used"]
            assert all(rev["cumulative_"+k]==cumulative[k] for k in ("known_a","complete","discordant"))
            near(cumulative["a_loss"],rev["cumulative_gain"]);pg=None
            for k in ("incumbent_loss","nominee_loss"):near(cumulative[k],rev[k])
            if par is not None:
                near(cumulative["parent_loss"],rev["parent_loss"]);pg=cumulative["parent_loss"]-cumulative["nominee_loss"];near(pg,rev["split_gain_over_parent"])
            terminal=close["kind"]=="terminal";installed=end=="upper" and not terminal;eff=close["block"] if installed else None
            assert (rev["qualified"],rev["installed"],rev["terminal"],rev["effective_issue_id"])==(end=="upper",installed,terminal,eff)
            r=dict(**ident,source="gated",origin=org,origin_month=blocks[org].month,support_rule=f["support_rule"],old_tree=tag(old),new_tree=tag(nom),parent=tag(par),edit=rank["edit"],
                predicate=rank["predicate"],reason=end,terminal=terminal,installed=installed,effective_issue=eff,issued=len(panels),used=used,discarded=len(retired),
                **{k:cumulative[k] for k in COUNTS},gain=cumulative["a_loss"],zero_gain=cumulative["a_zero_loss"],one_gain=cumulative["a_one_loss"],gain_vs_parent=pg)
            origins[org]=r;reviews.append(r)
            if installed:active[eff]=(r,old,nom)
        assert not closed and not progress
        def split_row(org,cand,parent,src,status,f,confirm,t):
            ready=t is not None;b=blocks[t] if ready else None
            row=dict(**ident,origin=org,origin_month=blocks[org].month,source=src,status=status,support_rule=f["support_rule"],split=tag(cand),parent=tag(parent),
                history_gain_vs_parent=f["history_gain_vs_parent"],history_a_low=f["a_low"],history_a_high=f["a_high"],history_discordant_low=f["discordant_low"],
                history_discordant_high=f["discordant_high"],also_legacy_eligible=min(f["discordant_low"],f["discordant_high"])>0,
                confirmation_gain_vs_parent=confirm,first_issue=t,first_month=b.month if ready else None,first_intended=len(b.y) if ready else 0,
                **(b.n if ready else dict.fromkeys(COUNTS,0)),equals_served=cand==served[t] if ready else None,
                first_gain_vs_parent=None,first_zero_gain_vs_parent=None,first_one_gain_vs_parent=None)
            splits.append(row);return row
        prev=initial
        for t in ids:
            im=m[t]["immediate_edit"];b=blocks[t]
            if im:
                old=canon(im["incumbent_tree"]);new=canon(im["nominee_tree"]);assert (prev,served[t],t)==(old,new,im["effective_issue_id"])
                f=fits["scored",t,new]
                r=dict(**ident,source="immediate",origin=t,origin_month=b.month,support_rule=f["support_rule"],old_tree=tag(old),new_tree=tag(new),
                    parent=tag(canon(im["parent_tree"])),edit=im["edit"],predicate=im["predicate"],reason="immediate",terminal=False,installed=True,effective_issue=t,issued=0,used=0,
                    discarded=0,**dict.fromkeys(COUNTS,0),gain=None,zero_gain=None,one_gain=None,gain_vs_parent=None)
                reviews.append(r);active[t]=r,old,new
            assert (prev!=served[t])==(t in active)
            if t in active:assert (prev,served[t])==active[t][1:]
            prev=served[t]
            for i,metadata in enumerate(m[t]["service_comparisons"]):
                e=first.pop((t,i));org,ps=services.pop((sc,c,arm,t,i));src=e["source"]
                cand=canon(e["tree"]);parent=canon(e["parent_tree"]);assert org==metadata["origin"]==e["origin"] and t==e["block_id"]
                assert (src,cand,parent)==(metadata["source"],canon(metadata["tree"]),canon(metadata["parent_tree"]))
                for k,tr in (("tree",cand),("parent",parent)):np.testing.assert_allclose(ps[k],b.predict(tr),atol=3e-15,rtol=0)
                costs=b.parts(ps["tree"]);pc=b.parts(ps["parent"]);change=pc["a_loss"]-costs["a_loss"]
                near(costs["a_loss"],e["tree_loss"]);near(pc["a_loss"],e["parent_loss"]);near(change,e["gain_over_parent"])
                assert all(e[k+"_count"]==b.n[k] for k in ("complete","discordant","known_a"))
                f=fits["warm" if src=="warm" else "scored",org,cand];assert f["rank_edit"]=="split"
                r=origins[org] if src=="confirmed" else None
                sr=split_row(org,cand,parent,src,r["reason"] if r else src,f,r["gain_vs_parent"] if r else None,t)
                sr.update(first_gain_vs_parent=change,first_zero_gain_vs_parent=pc["a_zero_loss"]-costs["a_zero_loss"],first_one_gain_vs_parent=pc["a_one_loss"]-costs["a_one_loss"])
                if src=="confirmed":installs[org]=t
        assert not first
        empty=span(blocks,[],initial,initial)
        for org,r in origins.items():
            if not r["installed"]:r.update(**pref("service",empty),**pref("suffix",empty))
            if r["edit"]!="split":continue
            if r["installed"]:assert installs.pop(org)==r["effective_issue"];continue
            new=canon(m[org]["nominee_tree"]);f=fits["scored",org,new];split_row(org,new,canon(m[org]["parent_tree"]),"uninstalled",r["reason"],f,r["gain_vs_parent"],None)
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
        stats[arm].update(initial_tree=initial,reviews=len(origins),edits=len(active),installed_edits=dict(Counter(r[0]["edit"] for r in active.values())),
            decisions=dict(Counter(r["reason"] for r in origins.values())),terminal_uppers=sum(r["terminal"] and r["reason"]=="upper" for r in origins.values()),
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
    fallbacks=[["scenario","clock","arm","source","origin","origin_month","support_rule","old_tree","new_tree","parent","edit","predicate","reason","terminal",
        "installed","effective_issue","issued","used","discarded",*COUNTS,"gain","zero_gain","one_gain","gain_vs_parent",*[p+"_"+k for p in ("service","suffix") for k in span({},[],tree.ZERO,tree.ZERO)]],
        ["scenario","clock","arm","origin","origin_month","block","month","stage","used","terminal","decision",*COUNTS,"gain","zero_gain","one_gain","complete_a_gain","gain_vs_parent","cumulative_decision_gain"],
        [],["scenario","clock","arm","origin","origin_month","source","status","support_rule","split","parent","history_gain_vs_parent","history_a_low","history_a_high",
            "history_discordant_low","history_discordant_high","also_legacy_eligible","confirmation_gain_vs_parent","first_issue","first_month","first_intended",*COUNTS,"equals_served",
            "first_gain_vs_parent","first_zero_gain_vs_parent","first_one_gain_vs_parent"],[]]
    packed={n:tree.encode(rows,list(rows[0]) if rows else fs) for n,rows,fs in zip(FILES,all_rows,fallbacks,strict=True)}
    result=dict(scenarios=summary,output_rows=dict(zip(FILES,map(len,all_rows),strict=True)),output_sha256={n:sha(v) for n,v in packed.items()},
        ledger_sha256={n:tree.sha(folder/n) for n in ("panels.csv.gz","issues.jsonl.gz","shadows.csv.gz","split_service.csv.gz","commission.json")},
        feedback_sha256={s:tree.sha(source/f"feedback_{s}.csv.gz") for s in SCENARIOS},
        units="Unnormalized A Bernoulli loss on supplied feedback only. Positive gains favor new tree. First-service parent retains its historically selected coefficient; service intervals and suffixes use original per-issue direct-A baselines.")
    for name,blob in packed.items():tree.publish(folder/name,blob)
    tree.publish(folder/"mechanism.json",(json.dumps(result,indent=2,allow_nan=False)+"\n").encode());return result


if __name__=="__main__":
    p=argparse.ArgumentParser(description=__doc__);p.add_argument("--directory",type=Path,required=True);p.add_argument("--source",type=Path,default=HERE/"source")
    args=p.parse_args();run(args.directory,args.source)
