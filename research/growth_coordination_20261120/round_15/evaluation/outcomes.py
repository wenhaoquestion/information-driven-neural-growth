"""Score original Burke–Gilman directional forecasts and verify replacement evidence and full-panel sharp bounds."""
import argparse
from collections import Counter, defaultdict
import csv
from dataclasses import dataclass
from datetime import datetime
import io
import gzip
import hashlib
from itertools import combinations
import json
import math
from pathlib import Path

import numpy as np


ARMS = ("separate","joint","strict","no_fallback","immediate","mixture","protected_two","mutable_one","fixed","anchor","base","quarter","cell144")
CLOCKS = ("delayed", "prompt")
GATES = ("separate","joint","strict","no_fallback","protected_two","mutable_one")
CUT_ARMS = ("separate","no_fallback")
THRESHOLDS = (0.20, 0.50, 0.80)
AXIS = (0,)*23 + (1,)*3 + (2,)
ENTRIES = [None] + [(i, j, d) for i, j in combinations(range(27), 2) if AXIS[i] != AXIS[j]
                     for d in (-1., -.5, .5, 1.)]


def digest(path):
    return hashlib.sha256(path.read_bytes()).hexdigest()


def total(values):
    return math.fsum(map(float, values))


def count(mask):
    return int(np.count_nonzero(mask))


def losses(p, y):
    return np.where(y == 1, -np.log(p), -np.log1p(-p))


@dataclass
class Rows:
    block: np.ndarray
    month: np.ndarray
    stamps: list
    y: np.ndarray
    p: dict
    shadow: dict
    signs: np.ndarray
    direction: np.ndarray
    cuts: dict


def read_rows(path):
    grouped = defaultdict(list)
    with gzip.open(path, "rt", newline="") as source:
        for row in csv.DictReader(source):
            if row["phase"] == "scored":
                grouped[row["clock"]].append(row)
    output = {}
    for clock in CLOCKS:
        raw = grouped[clock]
        stamps = [datetime.fromisoformat(row["timestamp"]) for row in raw]
        directions=np.array([r["direction"] for r in raw])
        if (not stamps or len(stamps)%2 or stamps[::2]!=stamps[1::2]
                or any(a>=b for a,b in zip(stamps[::2],stamps[2::2]))
                or not np.all(directions[::2]=="north") or not np.all(directions[1::2]=="south")):
            raise ValueError("missing or unordered north/south issue pair")
        signs=np.array([[int(t.hour>=j) for j in range(1,24)]+[int(t.weekday()<5),int(t.weekday()==5),
                     int(t.weekday()==6),int(di=="north")] for t,di in zip(stamps,directions,strict=True)],dtype=np.int8)*2-1
        p = {a: np.array([float(r["p_"+a]) for r in raw]) for a in ARMS}
        if not all(np.all((values > 0) & (values < 1)) for values in p.values()):
            raise ValueError("a served probability is outside the open unit interval")
        y = np.array([-1 if r["y"] == "" else int(r["y"]) for r in raw], dtype=np.int8)
        if not np.all(np.isin(y, [-1, 0, 1])):
            raise ValueError("invalid settlement")
        output[clock] = Rows(np.array([int(r["block"]) for r in raw]), np.array([r["month"] for r in raw]), stamps, y, p,
                             {g: np.array([float(r["shadow_"+g]) if r["shadow_"+g] else np.nan for r in raw]) for g in GATES}, signs, directions,
                             {g:np.array([float(r["cut_"+g]) if r["cut_"+g] else np.nan for r in raw]) for g in CUT_ARMS})
    if output["delayed"].stamps != output["prompt"].stamps or not np.array_equal(output["delayed"].y, output["prompt"].y):
        raise ValueError("clock comparison uses different target paths")
    return output


def summary(rows, period):
    y = rows.y[period]
    valid = y >= 0
    pos, neg = y == 1, y == 0
    n = count(valid)
    arms, pairs = {}, {}
    actions, loss = {}, {}
    for a in ARMS:
        p = rows.p[a][period]
        loss[a] = losses(p[valid], y[valid])
        l = total(loss[a])
        thresholds = {}
        for t in THRESHOLDS:
            k = f"{t:.2f}"
            act = p >= t
            actions[a, k] = act
            fp, fn = count(act & neg), count(~act & pos)
            thresholds[k] = dict(issued_alerts=count(act), alerts=count(act & valid), missing_alerts=count(act & ~valid),
                                 false_alarms=fp, misses=fn, true_positives=count(act & pos), true_negatives=count(~act & neg),
                                 unit_cost_errors=fp+fn, weighted_cost=t*fp+(1-t)*fn, exact_threshold=count((p == t) & valid))
        arms[a] = dict(loss_nats=l, nats_per_1000=1000*l/n if n else None, actions=thresholds)
    for a, b in combinations(ARMS, 2):
        delta = total(loss[a]-loss[b])
        changed = rows.p[a][period] != rows.p[b][period]
        thresholds = {}
        for t in THRESHOLDS:
            k = f"{t:.2f}"
            on, off = actions[a,k] & ~actions[b,k], ~actions[a,k] & actions[b,k]
            vals = dict(on_y0=count(on & neg), on_y1=count(on & pos), off_y0=count(off & neg), off_y1=count(off & pos),
                        on_missing=count(on & ~valid), off_missing=count(off & ~valid))
            fp, fn = vals["on_y0"]-vals["off_y0"], vals["off_y1"]-vals["on_y1"]
            thresholds[k] = dict(**vals, action_flips=count((on | off) & valid), issued_action_flips=count(on | off),
                                 delta_false_alarms=fp, delta_misses=fn, delta_alerts=count(on & valid)-count(off & valid),
                                 unit_cost_difference=fp+fn, weighted_cost_difference=t*fp+(1-t)*fn)
        pairs[a+"_minus_"+b] = dict(paired_nats=delta, nats_per_1000=1000*delta/n if n else None,
                                    changed_probabilities=count(changed & valid), changed_issued_probabilities=count(changed),
                                    materially_changed_valid=count((np.abs(rows.p[a][period]-rows.p[b][period]) > 1e-12) & valid),
                                    actions=thresholds)
    return dict(intended=len(y), settled=n, positives=count(pos), negatives=count(neg), missing=count(~valid),
                arms=arms, comparisons=pairs)


def first_stamp(rows, mask):
    indices = np.flatnonzero(mask)
    return rows.stamps[indices[0]].isoformat() if len(indices) else None


def first_unit(rows, mask):
    indices=np.flatnonzero(mask)
    if not len(indices):return None
    i=indices[0]
    return dict(timestamp=rows.stamps[i].isoformat(),direction=str(rows.direction[i]))


def effect(rows, a, b, present):
    valid = present & (rows.y >= 0)
    different = a != b
    material = np.abs(a-b) > 1e-12
    y = rows.y[valid]
    delta = losses(a[valid], y)-losses(b[valid], y)
    by_month = []
    cumulative = []
    first_payback = None
    for block in np.unique(rows.block[present]):
        selected = rows.block[valid] == block
        month = str(rows.month[rows.block == block][0])
        contribution = total(delta[selected])
        cumulative.append(contribution)
        running = total(cumulative)
        by_month.append(dict(block=int(block), month=month, valid=count(selected),
                             new_minus_old_nats=contribution, cumulative_nats=running))
        if first_payback is None and running < 0:
            first_payback = month
    return dict(intended=count(present), valid=count(valid), missing=count(present & ~valid),
                probability_ties=count(~different & valid), issued_probability_ties=count(~different & present),
                distinct_valid_forecasts=count(different & valid), materially_changed_valid=count(material & valid),
                materially_changed_issued=count(material & present), first_intended=first_stamp(rows, present),
                first_valid=first_stamp(rows, valid), first_exactly_changed_valid=first_stamp(rows, valid & different),
                first_materially_changed_issued=first_stamp(rows, present & material),
                first_materially_changed_valid=first_stamp(rows, valid & material),
                first_materially_changed_valid_unit=first_unit(rows,valid & material),
                first_materially_changed_issued_unit=first_unit(rows,present & material),
                new_minus_old_nats=total(delta), first_negative_cumulative_month=first_payback, monthly_path=by_month)


def read_masks(path,rows):
    with gzip.open(path,"rt",newline="") as f:items=list(csv.DictReader(f))
    if len(items)!=len(rows.y):raise ValueError("wrong number of directional source reasons")
    for item,stamp,direction,y in zip(items,rows.stamps,rows.direction,rows.y,strict=True):
        if (item["timestamp"],item["direction"],item["y"])!=(stamp.isoformat(),direction,"" if y<0 else str(y)):
            raise ValueError("different issue and source keys")
    return items


def endpoint_rows(rows,items,clock):
    a,b=rows.p["separate"],rows.p["joint"]
    d0=np.log1p(-b)-np.log1p(-a);d1=np.log(b)-np.log(a)
    missing=rows.y<0
    lo=np.where(missing,(d1<d0).astype(int),rows.y)
    hi=np.where(missing,(d1>d0).astype(int),rows.y)
    low=np.where(lo,d1,d0);high=np.where(hi,d1,d0)
    witness=[dict(clock=clock,month=str(rows.month[i]),timestamp=rows.stamps[i].isoformat(),direction=str(rows.direction[i]),
                  reason=items[i]["reason"],p_separate=a[i],p_joint=b[i],delta_if_y0=d0[i],delta_if_y1=d1[i],
                  free_min_label=int(lo[i]),free_max_label=int(hi[i]),free_min_delta=low[i],free_max_delta=high[i])
             for i in np.flatnonzero(missing)]
    return (low,high),witness


def bounds(rows,mask,endpoints,accepted):
    low,high=endpoints;y=rows.y[mask];n=len(y)
    lower,upper=total(low[mask]),total(high[mask])
    assert abs(total(low[mask & (rows.y>=0)])-accepted)<1.e-8
    assert abs(upper-lower-total((high-low)[mask & (rows.y<0)]))<1.e-8
    return dict(intended=n,settled=count(y>=0),missing=count(y<0),accepted_only_nats=accepted,
                free=dict(lower_nats=lower,upper_nats=upper,lower_nats_per_1000_intended=1000*lower/n if n else None,
                          upper_nats_per_1000_intended=1000*upper/n if n else None))


def encode_witness(records):
    fields=("clock","month","timestamp","direction","reason","p_separate","p_joint","delta_if_y0","delta_if_y1",
            "free_min_label","free_max_label","free_min_delta","free_max_delta")
    buf=io.StringIO(newline="");w=csv.DictWriter(buf,fieldnames=fields,lineterminator="\n")
    w.writeheader();w.writerows(records)
    binary=io.BytesIO()
    with gzip.GzipFile(fileobj=binary,mode="wb",filename="",mtime=0) as f:f.write(buf.getvalue().encode())
    return binary.getvalue()

def canonical(value):
    state=tuple(int(k) for k in value)
    if tuple(sorted(set(state)))!=state or len(state)>2 or any(k<=0 or k>=len(ENTRIES) for k in state):
        raise ValueError("noncanonical model state")
    if len({ENTRIES[k][:2] for k in state})!=len(state):
        raise ValueError("repeated pair in served state")
    return state


def probability(rows,state):
    q=rows.p["base"]
    if not state:return q
    eta=np.log(q)-np.log1p(-q)
    for identifier in state:
        i,j,d=ENTRIES[identifier]
        eta+=d*rows.signs[:,i]*rows.signs[:,j]
    e=np.exp(-np.abs(eta))
    return np.where(eta>=0,1/(1+e),e/(1+e))


def edit(old,new,anchor):
    removed=sorted(set(old)-set(new));added=sorted(set(new)-set(old))
    if len(removed)>1 or len(added)>1 or not (added or removed):
        raise ValueError("not a one-edit state change")
    if not removed:kind="insert"
    elif not added:kind="delete"
    elif ENTRIES[removed[0]][:2]!=ENTRIES[added[0]][:2]:kind="replace_pair"
    elif ENTRIES[removed[0]][2]*ENTRIES[added[0]][2]<0:kind="reverse_on_same_pair"
    else:kind="resize_on_same_pair"
    return dict(edit_kind=kind,removed_ids=removed,added_ids=added,retired_original_entry=bool(anchor and anchor in removed),
                restored_original_entry=bool(anchor and anchor in added),
                retired_original_pair=bool(anchor and any(ENTRIES[k][:2]==ENTRIES[anchor][:2] for k in old)
                                           and not any(ENTRIES[k][:2]==ENTRIES[anchor][:2] for k in new)))


def attribution(rows, records, primary_nats):
    blocks=list(map(int,np.unique(rows.block)))
    months={b:str(rows.month[rows.block==b][0]) for b in blocks}
    issues={int(r["block"]):r for r in records if r["kind"]=="issue" and int(r["block"]) in months}
    if set(blocks)!=set(issues):raise ValueError("missing scored issue metadata")
    anchor=int(issues[blocks[0]]["arms"]["separate"]["anchor_id"])
    initial=(anchor,) if anchor else ()
    stop=blocks[-1]+1
    cache={}
    def get(state):
        if state not in cache:cache[state]=probability(rows,state)
        return cache[state]
    assert np.allclose(get(initial),rows.p["anchor"],rtol=0,atol=2.e-15)
    assert np.array_equal(rows.p["mixture"],.5*(rows.p["protected_two"]+rows.p["mutable_one"]))
    mixture_timeline=[]
    for b in blocks:
        mix=issues[b]["arms"]["mixture"]["components"]
        for branch in ("protected_two","mutable_one"):
            assert mix[branch]["served_state"]==issues[b]["arms"][branch]["served_state"]
        mixture_timeline.append(dict(block=b,month=months[b],component_states={k:v["served_state"] for k,v in mix.items()}))
        true_state=canonical(issues[b]["arms"]["fixed"]["served_state"])
        mask=rows.block==b
        assert np.allclose(get(true_state)[mask],rows.p["fixed"][mask],rtol=0,atol=2.e-15)
    analysis={}
    for arm in (*GATES,"immediate"):
        reviews=[];installs=[];timeline=[]
        if arm in GATES:
            for rec in records:
                release=(rec.get("release") or {}).get(arm)
                if not release or not release.get("review"):continue
                r=dict(release["review"])
                origin=int(r["block_id"])
                opening=issues[origin]["arms"][arm]
                before=canonical(opening["served_state"])
                proposed=canonical(opening["nominee_state"])
                cut=tuple(sorted(set(before)&set(proposed)))
                assert canonical(r["incumbent_state"])==before and canonical(r["challenger_state"])==proposed and r["anchor_id"]==anchor
                assert canonical(r["cut_state"])==cut
                mask=rows.block==origin
                valid=mask & (rows.y>=0)
                assert np.allclose(rows.shadow[arm][mask],get(proposed)[mask],rtol=0,atol=2.e-15)
                candidate_loss=losses(rows.shadow[arm][valid],rows.y[valid])
                incumbent_loss=losses(rows.p[arm][valid],rows.y[valid])
                replacement=r["proposed_action"]=="replace"
                has_cut=arm in CUT_ARMS
                assert canonical(opening["cut_state"])==cut
                if has_cut:
                    assert np.allclose(rows.cuts[arm][mask],get(cut)[mask],rtol=0,atol=2.e-15)
                    k_probs=rows.cuts[arm][valid]
                else:
                    k_probs=get(cut)[valid]
                cut_loss=losses(k_probs,rows.y[valid])
                ls,lk,lt=map(total,(incumbent_loss,cut_loss,candidate_loss))
                st,sk,kt=ls-lt,ls-lk,lk-lt
                for key,value in (("incumbent_loss",ls),("challenger_loss",lt),("cut_loss",lk),
                                  ("gain_st",st),("gain_sk",sk),("gain_kt",kt)):
                    assert abs(r[key]-value)<1e-7
                assert abs(r["gain_st"]-r["gain_sk"]-r["gain_kt"])<1e-7 and count(valid)==r["valid_count"]
                threshold=math.log(20) if replacement and arm in ("strict",*CUT_ARMS) else math.log(10)
                assert abs(r["threshold"]-threshold)<1e-13
                assert r["incremental_threshold"]==(math.log(10) if replacement and arm in CUT_ARMS else None)
                assert r["fallback_threshold"]==(math.log(20) if replacement and arm=="separate" else None)
                is_separate=replacement and arm in CUT_ARMS
                if not count(valid):
                    branch,cause="S","no_valid"
                elif r["gain_st"]>=threshold and (not is_separate or r["gain_kt"]>=math.log(10)):
                    branch,cause="T",("incremental" if is_separate else "joint" if replacement else "direct")
                elif is_separate and arm=="separate" and r["gain_sk"]>=math.log(20):
                    branch,cause="K","fallback"
                else:
                    branch,cause="S","retain"
                chosen={"S":before,"T":proposed,"K":cut}[branch]
                terminal=rec["kind"]=="terminal"
                assert (r["decision_branch"],r["cause"],canonical(r["decision_state"]))==(branch,cause,chosen)
                assert r["qualified"]==(branch!="S") and r["installed"]==(branch!="S" and not terminal)
                eff=int(rec["block"]) if r["installed"] else None
                assert r["effective_issue_id"]==eff and r["terminal"]==terminal
                assert canonical(r["result_state"])==(chosen if r["installed"] else before)
                assert (canonical(r["installed_state"]) if r["installed_state"] is not None else None)==(chosen if r["installed"] else None)
                r.update(anchor_id=anchor,validation_month=months[origin],incumbent_state=before,nominee_state=proposed,
                         release_month=None if terminal else rec["month"],effective_issue_id=eff,terminal=terminal,
                         terminal_qualification_without_exposure=bool(terminal and r["qualified"]),
                         gain_recomputed_nats=st,removal_gain_recomputed_nats=sk,incremental_gain_recomputed_nats=kt,
                         replacement=replacement,cut_forecast_in_primary_ledger=has_cut,added_term_passed_ln10=bool(replacement and count(valid) and r["gain_kt"]>=math.log(10)),
                         proposed_edit_kind=edit(before,proposed,anchor)["edit_kind"])
                reviews.append(r)
                if r["installed"]:
                    assert canonical(issues[eff]["arms"][arm]["served_state"])==chosen
                    installs.append(dict(r,effective_month=months[eff],effective_state=chosen,**edit(before,chosen,anchor)))
        prev=initial
        for b in blocks:
            meta=issues[b]["arms"][arm]
            state=canonical(meta["served_state"])
            active=rows.block==b
            assert np.allclose(rows.p[arm][active],get(state)[active],rtol=0,atol=2e-15)
            if arm=="immediate" and state!=prev:
                immediate_meta=meta["immediate_edit"]
                assert canonical(immediate_meta["old_state"])==prev and canonical(immediate_meta["new_state"])==state and immediate_meta["effective_issue_id"]==b
                installs.append(dict(anchor_id=anchor,incumbent_state=prev,nominee_state=state,effective_state=state,effective_issue_id=b,
                                     effective_month=months[b],validation_month=None,release_month=None,
                                     installed=True,gain=None,**edit(prev,state,anchor)))
            installed=any(r["effective_issue_id"]==b for r in installs)
            assert installed==(state!=prev)
            timeline.append(dict(**meta,block=b,month=months[b],installed=installed,active_terms=len(state)))
            prev=state
        for i,r in enumerate(installs):
            begin=r["effective_issue_id"]
            until=installs[i+1]["effective_issue_id"] if i+1<len(installs) else stop
            old,new=get(r["incumbent_state"]),get(r["effective_state"])
            r["until_next_change"]=effect(rows,new,old,(rows.block>=begin)&(rows.block<until))
            r["through_horizon"]=effect(rows,new,old,rows.block>=begin)
            if r.get("replacement"):
                s,k,t=r["incumbent_state"],canonical(r["cut_state"]),r["nominee_state"]
                interval=(rows.block>=begin)&(rows.block<until)
                r["replacement_followup_until_next_change"]={name:effect(rows,get(a),get(b),interval) for name,a,b in
                    (("cut_minus_incumbent",k,s),("challenger_minus_cut",t,k),("challenger_minus_incumbent",t,s))}

        suffix=total(e["through_horizon"]["new_minus_old_nats"] for e in installs)
        actual=effect(rows,rows.p[arm],rows.p["anchor"],np.ones(len(rows.y),dtype=bool))["new_minus_old_nats"]
        assert abs(suffix-actual)<1e-7
        stats=dict(scored_issues=len(blocks),reviews=len(reviews),installations=len(installs),qualified=sum(r["qualified"] for r in reviews),
                   terminal_reviews=sum(r["terminal"] for r in reviews),terminal_qualified_uninstalled=sum(r["terminal_qualification_without_exposure"] for r in reviews),
                   zero_valid_reviews=sum(r["valid_count"]==0 for r in reviews),no_change_months=[r["month"] for r in timeline if not r["installed"]],
                   redundant_on_all_valid_suffix_hours=sum(e["through_horizon"]["valid"]>0 and not e["through_horizon"]["distinct_valid_forecasts"] for e in installs),
                   materially_redundant_on_served_interval=sum(e["until_next_change"]["valid"]>0 and not e["until_next_change"]["materially_changed_valid"] for e in installs),
                   first_two_term_month=next((r["month"] for r in timeline if r["active_terms"]==2),None),
                   first_retired_original_month=next((e["effective_month"] for e in installs if e["retired_original_entry"]),None),
                   first_removed_original_pair_month=next((e["effective_month"] for e in installs if e["retired_original_pair"]),None))
        stats.update(replacement_reviews=sum(r["replacement"] for r in reviews),fallback_installations=sum(r["cause"]=="fallback" and r["installed"] for r in reviews),
                     incremental_installations=sum(r["cause"]=="incremental" and r["installed"] for r in reviews),
                     rejected_new_terms=sum(r["replacement"] and r["decision_branch"]!="T" for r in reviews),
                     proposed_replacement_weak_new_term=sum(r["replacement"] and r["valid_count"] and not r["added_term_passed_ln10"] for r in reviews))
        analysis[arm]=dict(initial_state=initial,anchor_id=anchor,timeline=timeline,reviews=reviews,installations=installs,summary=stats,
                           suffix_nats_vs_anchor=suffix,observed_nats_vs_anchor=actual)
    x=analysis["separate"]["suffix_nats_vs_anchor"];y=analysis["joint"]["suffix_nats_vs_anchor"]
    assert abs(x-y-primary_nats)<1e-7
    identity=dict(anchor_id=anchor,separate_suffix_nats=x,joint_suffix_nats=y,
                  suffix_contribution_nats=x-y,observed_separate_minus_joint_nats=primary_nats,discrepancy_nats=x-y-primary_nats)
    return dict(by_arm=analysis,primary_identity=identity,mixture_timeline=mixture_timeline)


def write_once(path, data):
    if path.exists():
        if data!=path.read_bytes():raise ValueError(f"existing {path.name} differs")
    else:
        path.write_bytes(data)


def run(directory):
    panel,issue,mask_path=(directory/p for p in ("panels.csv.gz","issues.jsonl.gz","bounds_inputs.csv.gz"))
    rows_by_clock=read_rows(panel)
    receipts=defaultdict(list)
    with gzip.open(issue,"rt") as f:
        for line in f:
            r=json.loads(line);receipts[r["clock"]].append(r)
    masks=read_masks(mask_path,rows_by_clock["delayed"])
    result=dict(analysis="Burke–Gilman bicycle direction-hour, 2023–2024 preregistered holdout",arms=ARMS,thresholds=THRESHOLDS,
                phase="scored",input_sha256={p.name:digest(p) for p in (panel,issue,mask_path)},clocks={})
    witnesses=[]
    for clock,rows in rows_by_clock.items():
        outputs,witness=endpoint_rows(rows,masks,clock);witnesses.extend(witness)
        def group(mask):
            g=summary(rows,mask)
            accepted=g["comparisons"]["separate_minus_joint"]["paired_nats"]
            g["primary_bounds"]=bounds(rows,mask,outputs,accepted)
            return g
        all_mask=np.ones(len(rows.y),dtype=bool)
        month_masks={str(m):rows.month==m for m in np.unique(rows.month)}
        year_masks={str(y):np.array([t.year==y for t in rows.stamps]) for y in sorted({t.year for t in rows.stamps})}
        dir_masks={di:rows.direction==di for di in ("north","south")}
        overall=group(all_mask)
        years={y:group(v) for y,v in year_masks.items()};months={m:group(v) for m,v in month_masks.items()}
        directions={di:group(v) for di,v in dir_masks.items()}
        years_di={y:{di:group(v & dm) for di,dm in dir_masks.items()} for y,v in year_masks.items()}
        months_di={m:{di:group(v & dm) for di,dm in dir_masks.items()} for m,v in month_masks.items()}
        for total_group,component_groups in [(overall,list(years.values())),(overall,list(months.values())),(overall,list(directions.values())),
                   *((v,list(years_di[y].values())) for y,v in years.items()),*((v,list(months_di[m].values())) for m,v in months.items())]:
            for key in ("lower_nats","upper_nats"):
                assert abs(total(v["primary_bounds"]["free"][key] for v in component_groups)-total_group["primary_bounds"]["free"][key])<1e-8
        att=attribution(rows,receipts[clock],overall["primary_bounds"]["accepted_only_nats"])
        result["clocks"][clock]=dict(all=overall,months=months,years=years,directions=directions,years_by_direction=years_di,
                                     months_by_direction=months_di,attribution=att)
    packed=encode_witness(witnesses)
    result["bounds_witness"]=dict(file="bounds_witness.csv.gz",rows=len(witnesses),sha256=hashlib.sha256(packed).hexdigest(),
                                  tie_rule="min and max choose zero in an exact tie")
    write_once(directory/"bounds_witness.csv.gz",packed)
    write_once(directory/"results.json",(json.dumps(result,allow_nan=False,indent=1)+"\n").encode())
    return result


if __name__=="__main__":
    parser=argparse.ArgumentParser(description=__doc__);parser.add_argument("--directory",type=Path,required=True)
    run(parser.parse_args().directory)
