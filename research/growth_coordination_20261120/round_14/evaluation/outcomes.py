"""Score frozen 2025 Spokane forecasts, reconstruct edits and witness missing-outcome bounds."""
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


ARMS = ("mutable_two", "protected_two", "mutable_one", "immediate", "fixed", "anchor", "base", "mixture", "quarter", "cell72")
CLOCKS = ("delayed", "prompt")
GATES = ("mutable_two", "protected_two", "mutable_one")
THRESHOLDS = (0.20, 0.50, 0.80)
AXIS = (0,)*23 + (1,)*11 + (2,)*3
ENTRIES = [None] + [(i, j, d) for i, j in combinations(range(37), 2) if AXIS[i] != AXIS[j]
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
        if not stamps or any(a >= b for a, b in zip(stamps, stamps[1:])):
            raise ValueError(f"missing or unordered {clock} targets")
        signs = np.array([([int(t.hour >= k) for k in range(1, 24)] + [int(t.month >= k) for k in range(2, 13)]
                          + [int(t.weekday() < 5), int(t.weekday() == 5), int(t.weekday() == 6)]) for t in stamps], dtype=np.int8)*2-1
        p = {a: np.array([float(r["p_"+a]) for r in raw]) for a in ARMS}
        if not all(np.all((values > 0) & (values < 1)) for values in p.values()):
            raise ValueError("a served probability is outside the open unit interval")
        y = np.array([-1 if r["y"] == "" else int(r["y"]) for r in raw], dtype=np.int8)
        if not np.all(np.isin(y, [-1, 0, 1])):
            raise ValueError("invalid settlement")
        output[clock] = Rows(np.array([int(r["block"]) for r in raw]), np.array([r["month"] for r in raw]), stamps, y, p,
                             {g: np.array([float(r["shadow_"+g]) if r["shadow_"+g] else np.nan for r in raw]) for g in GATES}, signs)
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
                new_minus_old_nats=total(delta), first_negative_cumulative_month=first_payback, monthly_path=by_month)


def read_brackets(path, rows):
    with gzip.open(path,"rt",newline="") as f:
        items=list(csv.DictReader(f))
    if len(items)!=len(rows.stamps):
        raise ValueError("bracket rows do not match issue grid")
    for x, stamp, y in zip(items, rows.stamps, rows.y, strict=True):
        official = "" if y<0 else str(int(y))
        if x["timestamp"]!=stamp.isoformat() or x["y"]!=official or x["labels"] not in ("0","1","01"):
            raise ValueError("inconsistent bracket receipt")
        if y>=0 and x["labels"]!=official:
            raise ValueError("bracket changes a settled label")
    return items


def endpoint_rows(rows, items, clock):
    a,b=rows.p["mutable_two"],rows.p["protected_two"]
    d0=np.log1p(-b)-np.log1p(-a)
    d1=np.log(b)-np.log(a)
    missing=rows.y<0
    labels=np.array([x["labels"] for x in items])
    results={}
    for regime in ("free","bracket"):
        eligible=labels if regime=="bracket" else np.where(missing,"01",labels)
        # Choose zero in a numerical tie whenever both labels are permitted.
        minimum=np.where(eligible=="0", 0, np.where(eligible=="1",1,(d1<d0).astype(np.int8)))
        maximum=np.where(eligible=="0", 0, np.where(eligible=="1",1,(d1>d0).astype(np.int8)))
        results[regime]=(minimum,maximum,np.where(minimum,d1,d0),np.where(maximum,d1,d0))
    witnesses=[]
    for i in np.flatnonzero(missing):
        r=dict(clock=clock,month=str(rows.month[i]),timestamp=rows.stamps[i].isoformat(),reason=items[i]["reason"],
               official_y="",allowed_labels=items[i]["labels"],p_mutable_two=a[i],p_protected_two=b[i],
               delta_if_y0=d0[i],delta_if_y1=d1[i])
        for regime,(minimum,maximum,lo,hi) in results.items():
            r.update({regime+"_min_label":int(minimum[i]),regime+"_max_label":int(maximum[i]),
                      regime+"_min_delta":float(lo[i]),regime+"_max_delta":float(hi[i])})
        witnesses.append(r)
    return results,witnesses


def bounds(rows, period, items, endpoints, accepted):
    mask=rows.y<0
    labels=np.array([x["labels"] for x in items])
    n=count(period)
    result=dict(intended=n,settled=count(period & ~mask),missing=count(period & mask),accepted_only_nats=accepted,
                bracket_fixed_negative_excluded=count(period & mask & (labels=="0")),
                bracket_fixed_positive_excluded=count(period & mask & (labels=="1")),
                bracket_free_excluded=count(period & mask & (labels=="01")))
    for regime,(_,_,low,high) in endpoints.items():
        lo,hi=total(low[period]),total(high[period])
        assert abs(total(low[period & ~mask])-accepted)<1e-8
        assert abs(hi-lo-total((high-low)[period & mask]))<1.e-8
        result[regime]=dict(lower_nats=lo,upper_nats=hi,lower_nats_per_1000_intended=1000*lo/n if n else None,
                            upper_nats_per_1000_intended=1000*hi/n if n else None)
    assert result["free"]["lower_nats"] <= result["bracket"]["lower_nats"]+1e-9
    assert result["bracket"]["upper_nats"] <= result["free"]["upper_nats"]+1e-9
    return result


def encode_witness(records):
    fields=("clock","month","timestamp","reason","official_y","allowed_labels","p_mutable_two","p_protected_two",
            "delta_if_y0","delta_if_y1","free_min_label","free_max_label","free_min_delta","free_max_delta",
            "bracket_min_label","bracket_max_label","bracket_min_delta","bracket_max_delta")
    buf=io.StringIO(newline="")
    writer=csv.DictWriter(buf,fieldnames=fields,lineterminator="\n")
    writer.writeheader();writer.writerows(records)
    output=io.BytesIO()
    with gzip.GzipFile(fileobj=output,mode="wb",filename="",mtime=0) as f:
        f.write(buf.getvalue().encode())
    return output.getvalue()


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
    anchor=int(issues[blocks[0]]["arms"]["mutable_two"]["anchor_id"])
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
                assert canonical(r["incumbent_state"])==before and canonical(r["challenger_state"])==proposed and r["anchor_id"]==anchor
                mask=rows.block==origin
                valid=mask & (rows.y>=0)
                assert np.allclose(rows.shadow[arm][mask],get(proposed)[mask],rtol=0,atol=2.e-15)
                incumbent_loss=losses(rows.p[arm][valid],rows.y[valid]); challenger_loss=losses(rows.shadow[arm][valid],rows.y[valid])
                assert abs(r["incumbent_loss"]-total(incumbent_loss))<1e-7 and abs(r["challenger_loss"]-total(challenger_loss))<1e-7
                delta=total(incumbent_loss-challenger_loss)
                assert abs(r["gain"]-delta)<1e-7 and r["valid_count"]==count(valid)
                terminal=rec["kind"]=="terminal"
                assert r["qualified"]==bool(count(valid) and r["gain"]>=math.log(10)) and r["installed"]==bool(r["qualified"] and not terminal)
                eff=None if not r["installed"] else int(rec["block"])
                assert r["effective_issue_id"]==eff and r["terminal"]==terminal and abs(r["threshold"]-math.log(10))<1e-14
                r.update(anchor_id=anchor,validation_month=months[origin],incumbent_state=before,nominee_state=proposed,
                         release_month=None if terminal else rec["month"],effective_issue_id=eff,terminal=terminal,
                         terminal_qualification_without_exposure=bool(terminal and r["qualified"]),gain_recomputed_nats=delta,
                         **edit(before,proposed,anchor))
                reviews.append(r)
                if r["installed"]:
                    assert canonical(issues[eff]["arms"][arm]["served_state"])==proposed
                    installs.append(dict(r,effective_month=months[eff]))
        prev=initial
        for b in blocks:
            meta=issues[b]["arms"][arm]
            state=canonical(meta["served_state"])
            active=rows.block==b
            assert np.allclose(rows.p[arm][active],get(state)[active],rtol=0,atol=2e-15)
            if arm=="immediate" and state!=prev:
                immediate_meta=meta["immediate_edit"]
                assert canonical(immediate_meta["old_state"])==prev and canonical(immediate_meta["new_state"])==state and immediate_meta["effective_issue_id"]==b
                installs.append(dict(anchor_id=anchor,incumbent_state=prev,nominee_state=state,effective_issue_id=b,
                                     effective_month=months[b],validation_month=None,release_month=None,
                                     installed=True,gain=None,**edit(prev,state,anchor)))
            installed=any(r["effective_issue_id"]==b for r in installs)
            assert installed==(state!=prev)
            timeline.append(dict(**meta,block=b,month=months[b],installed=installed,active_terms=len(state)))
            prev=state
        for i,r in enumerate(installs):
            begin=r["effective_issue_id"]
            until=installs[i+1]["effective_issue_id"] if i+1<len(installs) else stop
            old,new=get(r["incumbent_state"]),get(r["nominee_state"])
            r["until_next_change"]=effect(rows,new,old,(rows.block>=begin)&(rows.block<until))
            r["through_horizon"]=effect(rows,new,old,rows.block>=begin)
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
        analysis[arm]=dict(initial_state=initial,anchor_id=anchor,timeline=timeline,reviews=reviews,installations=installs,summary=stats,
                           suffix_nats_vs_anchor=suffix,observed_nats_vs_anchor=actual)
    x=analysis["mutable_two"]["suffix_nats_vs_anchor"];y=analysis["protected_two"]["suffix_nats_vs_anchor"]
    assert abs(x-y-primary_nats)<1e-7
    identity=dict(anchor_id=anchor,mutable_two_suffix_nats=x,protected_two_suffix_nats=y,
                  suffix_contribution_nats=x-y,observed_mutable_two_minus_protected_two_nats=primary_nats,discrepancy_nats=x-y-primary_nats)
    return dict(by_arm=analysis,primary_identity=identity,mixture_timeline=mixture_timeline)


def write_once(path, data):
    if path.exists():
        if data!=path.read_bytes():raise ValueError(f"existing {path.name} differs")
    else:
        path.write_bytes(data)


def run(directory):
    panel_path,issue_path,bracket_path=(directory/p for p in ("panels.csv.gz","issues.jsonl.gz","bounds_inputs.csv.gz"))
    rows_by_clock=read_rows(panel_path)
    receipts=defaultdict(list)
    with gzip.open(issue_path,"rt") as f:
        for line in f:
            r=json.loads(line);receipts[r["clock"]].append(r)
    items=read_brackets(bracket_path,rows_by_clock["delayed"])
    result=dict(analysis="Spokane Street Bridge, 2025 preregistered holdout",arms=ARMS,thresholds=THRESHOLDS,phase="scored",
                input_sha256={p.name:digest(p) for p in (panel_path,issue_path,bracket_path)},clocks={})
    witnesses=[]
    for clock,rows in rows_by_clock.items():
        outputs,per_hour=endpoint_rows(rows,items,clock)
        witnesses.extend(per_hour)
        def group(mask):
            g=summary(rows,mask)
            accepted=g["comparisons"]["mutable_two_minus_protected_two"]["paired_nats"]
            g["primary_bounds"]=bounds(rows,mask,items,outputs,accepted)
            return g
        overall=group(np.ones(len(rows.block),dtype=bool))
        months={str(m):group(rows.month==m) for m in np.unique(rows.month)}
        years={str(y):group(np.array([t.year==y for t in rows.stamps])) for y in sorted({t.year for t in rows.stamps})}
        for mode in ("free","bracket"):
            for side in ("lower_nats","upper_nats"):
                assert abs(total(m["primary_bounds"][mode][side] for m in months.values())-overall["primary_bounds"][mode][side])<1e-8
        receipt=attribution(rows,receipts[clock],overall["primary_bounds"]["accepted_only_nats"])
        result["clocks"][clock]=dict(all=overall,months=months,years=years,attribution=receipt)
    witness=encode_witness(witnesses)
    result["bounds_witness"]=dict(file="bounds_witness.csv.gz",rows=len(witnesses),sha256=hashlib.sha256(witness).hexdigest(),
                                  tie_rule="min and max choose label zero in an exact tie if permitted")
    write_once(directory/"bounds_witness.csv.gz",witness)
    write_once(directory/"results.json",(json.dumps(result,allow_nan=False,indent=2)+"\n").encode())
    return result


if __name__=="__main__":
    parser=argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--directory",type=Path,required=True)
    run(parser.parse_args().directory)
