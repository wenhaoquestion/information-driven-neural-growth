"""Verify prospective tree confirmations, local parent refits and later service from original public ledgers."""
import argparse
from collections import Counter,defaultdict
import csv
from dataclasses import dataclass,field
from datetime import datetime
from functools import lru_cache
import gzip
import hashlib
import io
from itertools import groupby
import json
import math
from pathlib import Path
import numpy as np

CLOCKS={"delayed":2,"prompt":1}
GATED=("grow","root","marg_grow","marg_root","topology")
TREES=(*GATED,"immediate","base","warm_root","warm_tree")
ALL=(*TREES,"bank","month","pooled","product")
STATES=("00","10","01","11")
OFFSETS=np.array([-1.5,-1.,-.5,-.25,-.125,0.,.125,.25,.5,1.,1.5])
ZERO=(0,5)
SCORES=("conditional","joint","marginal")


def sha(path):return hashlib.sha256(path.read_bytes()).hexdigest()


def near(a,b):
    if not math.isclose(a,b,abs_tol=2e-7,rel_tol=0.):raise ValueError(f"loss mismatch {a} versus {b}")


def canonical(x):
    if x is None:return None
    return tuple(canonical(k) if isinstance(k,(list,tuple)) else k for k in x)


def cell_bits(c):
    hour,day=divmod(c,3)
    return tuple(hour>=k for k in range(1,24))+tuple(day==k for k in range(3))


BITS=np.asarray([cell_bits(c) for c in range(72)])


def subtree(tree,path):
    for side in path:tree=tree[2+side]
    return tree


def swap_leaf(tree,path,new):
    if not path:return new
    sub=list(tree);side=2+path[0];sub[side]=swap_leaf(sub[side],path[1:],new)
    return tuple(sub)


def leaf_count(t):
    return 1 if t[0]==0 else leaf_count(t[2])+leaf_count(t[3])


@lru_cache(maxsize=None)
def cell_leaves(t):
    def leaf(row,node,used):
        if node[0]==0:
            assert len(node)==2 and 0<=node[1]<len(OFFSETS);return node[1]
        tag,j,low,high=node
        assert tag==1 and 0<=j<26 and j not in used and len(used)<2
        return leaf(row,high if row[j] else low,used+(j,))
    return np.array([leaf(row,t,()) for row in BITS],dtype=np.int8)


@dataclass
class Block:
    month:str
    stamps:list
    cells:np.ndarray
    y:np.ndarray
    p:dict
    costs:dict=field(default_factory=dict)

    def __post_init__(self):
        self.complete=(self.y>=0).all(axis=1)
        self.discord=self.complete & (self.y[:,0]!=self.y[:,1])
        self.ncomplete=int(self.complete.sum());self.ndiscord=int(self.discord.sum())

    def prediction(self,tree):
        q=self.p["base"];off=OFFSETS[cell_leaves(tree)[self.cells]]
        if not np.any(off):return q
        # An offset changes only the odds of north versus south within discordance.
        a=q[:,1]*np.exp(off);b=q[:,2];d=q[:,1]+q[:,2];out=q.copy();used=(off!=0)
        out[used,1]=(d*a/(a+b))[used];out[used,2]=(d*b/(a+b))[used]
        return out

    def score(self,tree):
        if tree not in self.costs:self.costs[tree]=self.score_prob(self.prediction(tree))
        return self.costs[tree]

    def score_prob(self,p):
        n=self.y[self.complete,0];s=self.y[self.complete,1];a=p[self.complete]
        d=n!=s;direction=np.where(n[d],a[d,1],a[d,2])
        cond=float((np.log(a[d,1]+a[d,2])-np.log(direction)).sum())
        joint=float(-np.log(a[np.arange(len(n)),n+2*s]).sum())
        pn=np.where(n,a[:,1]+a[:,3],a[:,0]+a[:,2]);ps=np.where(s,a[:,2]+a[:,3],a[:,0]+a[:,1])
        marg=float(-.5*(np.log(pn)+np.log(ps)).sum())
        return dict(conditional=cond,joint=joint,marginal=marg)


def probabilities(rows,key):
    names=[key+"_"+s for s in STATES]
    if not rows[0][names[0]]:
        assert all(not r[n] for r in rows for n in names);return None
    p=np.array([[float(r[n]) for n in names] for r in rows])
    assert np.all(p>0) and np.allclose(p.sum(axis=1),1.,atol=2e-14,rtol=0)
    return p


def read(directory):
    blocks=defaultdict(dict);records=defaultdict(list)
    with gzip.open(directory/"panels.csv.gz","rt",newline="") as f:
        for (clock,t),seq in groupby(csv.DictReader(f),lambda r:(r["clock"],int(r["block"]))):
            rows=list(seq);tick=rows[0];names=ALL if tick["phase"]=="scored" else ("base",)
            ps={a:probabilities(rows,"p_"+a) for a in names}
            stamps=[r["timestamp"] for r in rows];cells=np.array([int(r["cell"]) for r in rows])
            for c,st in zip(cells,stamps,strict=True):
                dt=datetime.fromisoformat(st);assert c==3*dt.hour+max(0,dt.weekday()-4)
            y=np.array([[int(r[k]) if r[k]!="" else -1 for k in ("y_north","y_south")] for r in rows],dtype=np.int8)
            assert np.isin(y,(-1,0,1)).all()
            blocks[clock][t]=Block(tick["month"],stamps,cells,y,ps)
    with gzip.open(directory/"issues.jsonl.gz","rt") as f:
        for line in f:
            r=json.loads(line)
            if r["phase"]!="warm":records[r["clock"]].append(r)
    tables=[]
    for fname,ps,extra in (("shadows.csv.gz",("inc","nom","parent"),"shadow_index"),("split_service.csv.gz",("tree","parent"),"comparison_index")):
        out={}
        with gzip.open(directory/fname,"rt",newline="") as f:
            for key,seq in groupby(csv.DictReader(f),lambda r:(r["clock"],r["arm"],int(r["block"]),int(r[extra]))):
                rows=list(seq);clock,arm,t,idx=key
                assert key not in out and [r["timestamp"] for r in rows]==blocks[clock][t].stamps
                out[key]=(int(rows[0]["origin"]),{a:probabilities(rows,a) for a in ps})
        tables.append(out)
    return blocks,records,*tables,json.loads((directory/"commission.json").read_bytes())


def totals(blocks,ids,tree,kind,discount=False):
    return math.fsum(blocks[t].score(tree)[kind]*(2**(-(len(ids)-i-1)/4) if discount else 1.) for i,t in enumerate(ids))


def ranked_parent(blocks,rank,kind,warm=False):
    old=canonical(rank["incumbent_tree"]);new=canonical(rank["winner_tree"]);hist=rank["history_block_ids"]
    a=totals(blocks,hist,old,kind,warm);b=totals(blocks,hist,new,kind,warm)
    near(a,rank["incumbent_loss"]);near(b,rank["winner_loss"])
    if rank["edit"]!="split":return None
    path=tuple(rank["path"]);parent=canonical(rank["parent_tree"]);leaf=subtree(old,path)
    assert leaf[0]==0 and subtree(new,path)[0]==1 and subtree(new,path)[1]==rank["predicate"]
    options=[swap_leaf(old,path,(0,k)) for k in range(len(OFFSETS))]
    scores=[totals(blocks,hist,x,kind,warm) for x in options]
    rounded=np.round(scores,10);best=leaf[1] if rounded[leaf[1]]==rounded.min() else int(rounded.argmin())
    assert options[best]==parent
    near(scores[best],rank["parent_history_loss"])
    h0=h1=0
    for t in hist:
        bl=blocks[t];selected=bl.discord.copy();where=old
        for side in path:
            selected &= BITS[bl.cells,where[1]]==bool(side);where=where[2+side]
        branch=BITS[bl.cells,rank["predicate"]]
        h0+=int((selected & ~branch).sum());h1+=int((selected & branch).sum())
    assert h0>0 and h1>0
    return dict(parent_history_loss=scores[best],split_history_loss=b,history_gain_vs_parent=scores[best]-b,
                history_discordant_low=h0,history_discordant_high=h1)


def tag(v):return json.dumps(v,separators=(",",":")) if v is not None else None


def show_tree(t):
    if t[0]==0:return f"{OFFSETS[t[1]]:+g}"
    j=t[1];word=f"hour>={j+1}" if j<23 else ("weekday","Saturday","Sunday")[j-23]
    return f"{word} ? ({show_tree(t[3])}) : ({show_tree(t[2])})"


def span(blocks,ids,new,old):
    x=dict(months=len(ids),intended=sum(len(blocks[t].y) for t in ids),complete=sum(blocks[t].ncomplete for t in ids),
           discordant=sum(blocks[t].ndiscord for t in ids))
    for k in SCORES:x[k+"_gain"]=math.fsum(blocks[t].score(old)[k]-blocks[t].score(new)[k] for t in ids)
    near(x["conditional_gain"],x["joint_gain"])
    return x


def prefix(x,label):return {label+"_"+k:v for k,v in x.items()}


def read_clock(clock,blocks,recs,shadow,service,comm):
    delay=CLOCKS[clock];issues={r["block"]:r for r in recs if r["kind"]=="issue"}
    ids=sorted(issues);start,end=ids[0],ids[-1]+1
    assert ids==list(range(start,end))
    reviews=[];stages=[];runs=[];splits=[];stats={}
    for arm in TREES:
        kind="marginal" if arm in ("marg_grow","marg_root") else "conditional"
        meta={t:issues[t]["arms"][arm] for t in ids};trees={t:canonical(v["tree"]) for t,v in meta.items()}
        cut=comm[arm];initial=canonical(cut["tree"]);prev=initial
        active={};stage_groups=defaultdict(list);progress={};closed={};first_service={};rank_groups={}
        if cut["root_ranking"]:ranked_parent(blocks,cut["root_ranking"],"conditional",True)
        for n,rank in enumerate(cut["warm_rankings"]):
            p=ranked_parent(blocks,rank,"conditional",True)
            if p is not None:rank_groups["warm",start,canonical(rank["winner_tree"])]=(rank,p)
        for r in recs:
            release=(r.get("release") or {}).get(arm) or {}
            p=release.get("progress");review=release.get("review")
            if p:
                assert p["block_id"] not in progress;progress[p["block_id"]]=(r,p)
            if review:
                assert review["origin"] not in closed;closed[review["origin"]]=(r,review)
            for idx,event in enumerate(release.get("split_service",[])):
                first_service[r["due"],idx]=event
        for t in ids:
            original=blocks[t];m=meta[t]
            np.testing.assert_allclose(original.p[arm],original.prediction(trees[t]),atol=3e-15,rtol=0)
            if m["shadow_index"] is not None:stage_groups[m["review_origin"]].append(t)
            rank=m["ranking"]
            parentdata=ranked_parent(blocks,rank,kind) if rank is not None else None
            if rank and rank["edit"]=="split":
                new=canonical(rank["winner_tree"])
                source="immediate" if arm=="immediate" else "confirmed"
                rank_groups[source,t,new]=(rank,parentdata)
        by_origin={}
        for org,stamps in sorted(stage_groups.items()):
            assert org in closed and 1<=len(stamps)<=4 and stamps==list(range(org,org+len(stamps)))
            closing,review=closed.pop(org)
            info=meta[org];rank=info["ranking"]
            old=canonical(info["tree"]);new=canonical(info["nominee_tree"]);parent=canonical(info["parent_tree"])
            assert canonical(review["incumbent_tree"])==old and canonical(review["nominee_tree"])==new and canonical(review["parent_tree"])==parent
            assert canonical(rank["incumbent_tree"])==old and canonical(rank["winner_tree"])==new and rank["strict"]
            assert (rank["edit"],rank["predicate"],rank["path"])==(review["edit"],review["predicate"],review["path"])
            assert stamps==review["issued_issue_ids"]
            totals_used=[0.,0.,0.];used=complete=discord=0;stopped=None;retired=[]
            for idx,t in enumerate(stamps,1):
                b=blocks[t];m=meta[t];dre,s=progress.pop(t);o,probs=shadow.pop((clock,arm,t,idx))
                assert (o,m["review_origin"],m["shadow_index"],s["origin"],s["shadow_index"])==(org,org,idx,org,idx)
                assert canonical(m["tree"])==old and canonical(m["shadow_tree"])==new and canonical(m["parent_tree"])==parent
                terminal=dre["kind"]=="terminal";assert terminal==(t+delay>=end) and (terminal or dre["block"]==t+delay)
                assert s["terminal"]==terminal and (s["complete_count"],s["discordant_count"])==(b.ncomplete,b.ndiscord)
                losses=[]
                for key,tree in (("inc",old),("nom",new),("parent",parent)):
                    if tree is None:assert probs[key] is None;losses.append(None);continue
                    preds=probs[key];np.testing.assert_allclose(preds,b.prediction(tree),atol=3e-15,rtol=0)
                    losses.append(b.score_prob(preds)[kind])
                assert np.array_equal(probs["inc"],b.p[arm]);x,y,z=losses
                authoritative=stopped is None;assert s["used"]==authoritative and s["discarded"]!=authoritative
                if authoritative:
                    used+=1;complete+=b.ncomplete;discord+=b.ndiscord
                    for j,(v,k) in enumerate(zip(losses,("incumbent_loss","nominee_loss","parent_loss"),strict=True)):
                        if v is None:assert s[k] is None
                        else:near(v,s[k]);totals_used[j]+=s[k]
                    near(x-y,s["gain"]);gain=totals_used[0]-totals_used[1];near(gain,s["cumulative_gain"])
                    assert (used,complete,discord)==(s["panels_used"],s["cumulative_complete"],s["cumulative_discordant"])
                    evid=discord if kind=="conditional" else complete
                    if evid and s["cumulative_gain"]>=math.log(10):stopped="upper"
                    elif evid and s["cumulative_gain"]<=-math.log(10):stopped="lower"
                    elif used==4:stopped="horizon"
                    elif terminal and idx==len(stamps):stopped="terminal_censored"
                    why=stopped or "continue"
                    if stopped:assert dre==closing and review["block_id"]==t
                else:
                    why="discarded_after_"+stopped;retired.append(t)
                    assert s.get("gain") is None
                stages.append(dict(clock=clock,arm=arm,objective=kind,origin=org,origin_month=blocks[org].month,issue=t,issue_month=b.month,
                     shadow_index=idx,release_month=None if terminal else dre["month"],terminal=terminal,used=authoritative,status=why,
                     intended=len(b.y),complete=b.ncomplete,discordant=b.ndiscord,incumbent_loss=x,nominee_loss=y,parent_loss=z,
                     gain=x-y,split_gain_vs_parent=None if z is None else z-y,cumulative_used_gain=s.get("cumulative_gain")))
            assert stopped==review["reason"] and retired==review["discarded_issue_ids"]
            near(totals_used[0],review["incumbent_loss"]);near(totals_used[1],review["nominee_loss"])
            gain=totals_used[0]-totals_used[1];near(gain,review["cumulative_gain"])
            pg=None if parent is None else totals_used[2]-totals_used[1]
            if parent is not None:near(totals_used[2],review["parent_loss"]);near(pg,review["split_gain_over_parent"])
            else:assert review["parent_loss"] is None
            assert (used,complete,discord)==(review["panels_used"],review["cumulative_complete"],review["cumulative_discordant"])
            terminal=closing["kind"]=="terminal";qual=stopped=="upper";ins=qual and not terminal
            eff=closing["block"] if ins else None
            assert (qual,ins,eff,terminal)==(review["qualified"],review["installed"],review["effective_issue_id"],review["terminal"])
            e=dict(clock=clock,arm=arm,source="confirmed",objective=kind,origin=org,origin_month=blocks[org].month,
                   old_tree=tag(old),new_tree=tag(new),parent_tree=tag(parent),edit=review["edit"],path=tag(review["path"]),predicate=review["predicate"],
                   history_gain=rank["incumbent_loss"]-rank["winner_loss"],confirmation_gain=gain,confirmation_gain_vs_parent=pg,
                   stages_issued=len(stamps),stages_used=used,stages_discarded=len(retired),complete_used=complete,discordant_used=discord,
                   reason=stopped,qualified=qual,terminal=terminal,installed=ins,effective_issue=eff,effective_month=None if eff is None else blocks[eff].month)
            if ins:active[eff]=(e,old,new);assert trees[eff]==new
            by_origin[org]=e;reviews.append(e)
        assert not closed and not progress
        for t in ids:
            m=meta[t];im=m["immediate_edit"]
            if im:
                rank=m["ranking"];old=canonical(im["incumbent_tree"]);new=canonical(im["nominee_tree"])
                assert arm=="immediate" and old==prev and new==trees[t] and im["effective_issue_id"]==t
                e=dict(clock=clock,arm=arm,source="immediate",objective=kind,origin=t,origin_month=blocks[t].month,old_tree=tag(old),new_tree=tag(new),
                     parent_tree=tag(canonical(im["parent_tree"])),edit=im["edit"],path=tag(im["path"]),predicate=im["predicate"],
                     history_gain=rank["incumbent_loss"]-rank["winner_loss"],confirmation_gain=None,confirmation_gain_vs_parent=None,
                     stages_issued=0,stages_used=0,stages_discarded=0,complete_used=0,discordant_used=0,
                     reason="immediate",qualified=None,terminal=False,installed=True,effective_issue=t,effective_month=blocks[t].month)
                active[t]=(e,old,new);reviews.append(e)
            assert (trees[t]!=prev)==(t in active)
            prev=trees[t]
            for idx,ev in enumerate(m["service_comparisons"]):
                src=ev["source"];org=ev["origin"];candidate=canonical(ev["tree"]);par=canonical(ev["parent_tree"])
                r=first_service.pop((t,idx));b=blocks[t]
                assert (src,org,canonical(r["tree"]),canonical(r["parent_tree"]))==(r["source"],r["origin"],candidate,par)
                origin,ps=service.pop((clock,arm,t,idx));assert org==origin and r["block_id"]==t
                for k,tree in (("tree",candidate),("parent",par)):
                    np.testing.assert_allclose(ps[k],b.prediction(tree),atol=3e-15,rtol=0)
                score=b.score_prob(ps["tree"])[kind];rscore=b.score_prob(ps["parent"])[kind]
                near(score,r["tree_loss"]);near(rscore,r["parent_loss"]);near(rscore-score,r["gain_over_parent"])
                rank,d=rank_groups[src,org,candidate];assert canonical(rank["parent_tree"])==par
                rr=by_origin[org] if src=="confirmed" else None
                splits.append(dict(clock=clock,arm=arm,objective=kind,source=src,origin=org,origin_month=blocks[org].month,
                    split_tree=tag(candidate),parent_tree=tag(par),predicate=rank["predicate"],path=tag(rank["path"]),**d,
                    confirmation_gain_vs_parent=None if rr is None else rr["confirmation_gain_vs_parent"],
                    first_service_month=b.month,first_service_block=t,first_service_intended=len(b.y),first_service_complete=b.ncomplete,
                    first_service_discordant=b.ndiscord,first_service_gain_vs_parent=rscore-score,
                    first_service_tree_nats=score,first_service_parent_nats=rscore,decision_status=rr["reason"] if rr else src,
                    first_service_comparison=True,first_service_tree_equals_served=candidate==trees[t]))
        assert not first_service
        for org,e in by_origin.items():
            if e["edit"]!="split":continue
            if e["installed"]:
                assert any(v["clock"]==clock and v["arm"]==arm and v["origin"]==org and v["source"]=="confirmed" for v in splits)
            else:
                tree=canonical(meta[org]["nominee_tree"]);rank,d=rank_groups["confirmed",org,tree]
                splits.append(dict(clock=clock,arm=arm,objective=kind,source="uninstalled",origin=org,origin_month=blocks[org].month,
                    split_tree=tag(tree),parent_tree=tag(canonical(rank["parent_tree"])),predicate=rank["predicate"],path=tag(rank["path"]),**d,
                    confirmation_gain_vs_parent=e["confirmation_gain_vs_parent"],first_service_month=None,first_service_block=None,
                    first_service_intended=0,first_service_complete=0,first_service_discordant=0,first_service_gain_vs_parent=None,
                    first_service_tree_nats=None,first_service_parent_nats=None,decision_status=e["reason"],first_service_comparison=False,
                    first_service_tree_equals_served=None))
        changes=sorted(set([start,*active]));arm_runs=[]
        for begin,stop in zip(changes,(*changes[1:],end),strict=True):
            old=trees[begin-1] if begin>start else initial
            new=trees[begin];interval=span(blocks,list(range(begin,stop)),new,old);suffix=span(blocks,list(range(begin,end)),new,old)
            if begin in active:
                e,ex,ey=active[begin];assert ex==old and ey==new
                e.update(**prefix(interval,"service"),**prefix(suffix,"suffix"))
            arm_runs.append(dict(clock=clock,arm=arm,objective=kind,start_month=blocks[begin].month,end_month=blocks[stop-1].month,
                start_block=begin,end_block=stop-1,tree=tag(new),tree_text=show_tree(new),leaves=leaf_count(new),previous_tree=tag(old),
                origin=active[begin][0]["origin"] if begin in active else None,**prefix(interval,"service"),**prefix(suffix,"suffix")))
        empty=span(blocks,[],ZERO,ZERO)
        for e in by_origin.values():
            if not e["installed"]:e.update(**prefix(empty,"service"),**prefix(empty,"suffix"))
        observed={k:math.fsum(blocks[t].score(trees[t])[k] for t in ids) for k in SCORES}
        initial_loss={k:totals(blocks,ids,initial,k) for k in SCORES}
        telescoped={k:math.fsum(r["suffix_"+k+"_gain"] for r in arm_runs) for k in SCORES}
        for k in SCORES:near(initial_loss[k]-observed[k],telescoped[k])
        ar=[r for r in reviews if r["arm"]==arm and r["clock"]==clock]
        timeline=[dict(block=t,month=blocks[t].month,tree=meta[t]["tree"],leaves=leaf_count(trees[t]),
                  changed=t in active,pending_origin=meta[t]["pending_review_block"],shadow_index=meta[t]["shadow_index"],
                  ranking_strict=meta[t]["ranking"]["strict"] if meta[t]["ranking"] is not None else None,
                  ranking_edit=meta[t]["ranking"]["edit"] if meta[t]["ranking"] is not None else None,
                  ranking_candidates=meta[t]["ranking"]["candidate_count"] if meta[t]["ranking"] is not None else None,
                  distinct_partitions=meta[t]["ranking"]["distinct_partitions"] if meta[t]["ranking"] is not None else None,
                  distinct_score_partitions=meta[t]["ranking"]["distinct_score_partitions"] if meta[t]["ranking"] is not None else None,
                  history_valid=meta[t]["ranking"]["complete_rows"] if meta[t]["ranking"] is not None else None,
                  history_discordant=meta[t]["ranking"]["discordant_rows"] if meta[t]["ranking"] is not None else None,
                  eligible_splits=meta[t]["ranking"]["eligible_splits"] if meta[t]["ranking"] is not None else None,
                  ineligible_splits=meta[t]["ranking"]["ineligible_splits"] if meta[t]["ranking"] is not None else None) for t in ids]
        stats[arm]=dict(initial_tree=initial,initial_leaves=leaf_count(initial),observed=observed,initial_tree_loss=initial_loss,telescoped_gain_vs_initial=telescoped,
             changes=len(active),reviews=sum(r["source"]=="confirmed" for r in ar),decisions=dict(Counter(r["reason"] for r in ar)),
             installed_edits=dict(Counter(r["edit"] for r in ar if r["installed"])),terminal_qualified_no_service=sum(r["terminal"] and r["qualified"] for r in ar),
             shadows_issued=sum(r["stages_issued"] for r in ar),shadows_used=sum(r["stages_used"] for r in ar),shadows_discarded=sum(r["stages_discarded"] for r in ar),
             first_multileaf_month=next((v["month"] for v in timeline if v["leaves"]>1),None),multi_leaf_months=sum(v["leaves"]>1 for v in timeline),
             max_leaves=max(v["leaves"] for v in timeline),timeline=timeline)
        runs.extend(arm_runs)
    for arm in ("bank","month","pooled","product"):
        stats[arm]=dict(observed={k:math.fsum(blocks[t].score_prob(blocks[t].p[arm])[k] for t in ids) for k in SCORES})
    return reviews,stages,runs,splits,dict(arms=stats,releases_affecting_later_service=max(0,len(ids)-delay),terminal_releases=min(len(ids),delay))


def encode(rows,fields):
    b=io.StringIO(newline="");writer=csv.DictWriter(b,fieldnames=fields,lineterminator="\n");writer.writeheader();writer.writerows(rows)
    return b.getvalue().encode()


def publish(path,blob):
    if path.exists():
        if path.read_bytes()!=blob:raise ValueError(f"existing {path.name} differs")
    else:
        with path.open("xb") as f:f.write(blob)


def run(directory):
    directory=Path(directory);blocks,recs,sd,serv,cut=read(directory);out=[[],[],[],[]];clocks={}
    for clock in CLOCKS:
        *rr,clocks[clock]=read_clock(clock,blocks[clock],recs[clock],sd,serv,cut[clock])
        for arr,data in zip(out,rr,strict=True):arr.extend(data)
    assert not sd and not serv
    files=("review_service.csv","stage_service.csv","state_runs.csv","split_parent.csv")
    fallback=(("clock","arm","source","objective","origin","origin_month","old_tree","new_tree","parent_tree","edit","path","predicate",
       "history_gain","confirmation_gain","confirmation_gain_vs_parent","stages_issued","stages_used","stages_discarded","complete_used","discordant_used",
       "reason","qualified","terminal","installed","effective_issue","effective_month",*[f"{p}_{k}" for p in ("service","suffix") for k in span({},[],ZERO,ZERO)]),
       ("clock","arm","objective","origin","origin_month","issue","issue_month","shadow_index","release_month","terminal","used","status","intended","complete","discordant",
        "incumbent_loss","nominee_loss","parent_loss","gain","split_gain_vs_parent","cumulative_used_gain"),
       (),("clock","arm","objective","source","origin","origin_month","split_tree","parent_tree","predicate","path","parent_history_loss","split_history_loss",
           "history_gain_vs_parent","history_discordant_low","history_discordant_high","confirmation_gain_vs_parent","first_service_month","first_service_block",
           "first_service_intended","first_service_complete","first_service_discordant","first_service_gain_vs_parent","first_service_tree_nats","first_service_parent_nats","decision_status","first_service_comparison","first_service_tree_equals_served"))
    packed={n:encode(rows,list(rows[0]) if rows else header) for n,rows,header in zip(files,out,fallback,strict=True)}
    summary=dict(clocks=clocks,output_counts=dict(zip(files,map(len,out),strict=True)),output_sha256={k:hashlib.sha256(b).hexdigest() for k,b in packed.items()},
         input_sha256={n:sha(directory/n) for n in ("panels.csv.gz","issues.jsonl.gz","shadows.csv.gz","split_service.csv.gz","commission.json")},
         score_sign="Positive gain favors the new tree. Each split compares with a refit of its edited parent leaf only. Service interval stops at the next tree edit; suffix holds both comparison trees fixed on original future base probabilities through the last scored panel.")
    for n,b in packed.items():publish(directory/n,b)
    publish(directory/"mechanism.json",(json.dumps(summary,indent=2,allow_nan=False)+"\n").encode())
    return summary


if __name__=="__main__":
    parser=argparse.ArgumentParser(description=__doc__);parser.add_argument("--directory",type=Path,required=True);run(parser.parse_args().directory)
