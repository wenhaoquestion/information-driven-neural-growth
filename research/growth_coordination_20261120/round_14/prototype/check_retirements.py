"""Independent post-hoc verification of pure V opportunities on the primary law."""
from collections import Counter
import json

import numpy as np

import check_ledgers as audit

LAW="add_retire_old"
MODE="mutable_two"
LABELS=("V alone","V and exact U","V and another coefficient on AB","V and an unrelated term")
EVENTS=("ready","historically_better","nominated_V","nominated_direct_retirement","better_but_another_nominee","qualified_V","installed_V")


def seed_rows(seed,record,packed,claimed):
    raw=audit.pr.raw(seed)
    y,_,truth,U,V=audit.law_data(raw,LAW)
    losses=audit.Losses(raw,y)
    get=lambda name:packed[f"seed_{seed}_{name}"]
    assert np.array_equal(get("true_entry_ids"),truth)
    assert np.array_equal(get("bases"),raw[5]) and np.array_equal(get("feature_masks"),raw[3])
    assert np.array_equal(get("labels"),y) and get("valid").all()
    assert record["seed"]==seed and record["U"]==U and record["V"]==V
    states,noms,counts=get("active_ids"),get("nominee_ids"),get("neighbor_counts")
    arm=audit.MODES.index(MODE);gate=audit.GATED.index(MODE)
    rows={}; nominations={}
    for ci,delay in enumerate(audit.DELAYS):
        native=record["clocks"][str(delay)]
        native_ranks={r["block_id"]:r for r in native["policies"][MODE]["rankings"]}
        native_reviews={r["block_id"]:r for r in native["search"][MODE]["reviews"]}
        path=audit.replay(losses,y,MODE,delay,losses.commissioning(delay))
        ranked={r["t"]:r for r in path["ranks"]}
        fresh={r["block_id"]:r for r in path["reviews"]}
        ss=path["states"];final=range(audit.FINAL,audit.B)
        assert np.array_equal(states[ci,arm],[audit.padded(s) for s in ss])
        assert np.array_equal(noms[ci,gate],[(-1,-1) if s is None else audit.padded(s) for s in path["nom"]])
        assert list(native_ranks)==list(ranked) and list(native_reviews)==list(fresh)
        assert np.array_equal(counts[ci,arm],path["sizes"])
        visits=Counter(dict.fromkeys(LABELS,0)); events=Counter(dict.fromkeys(EVENTS,0)); exact_noms=[]
        for t in final:
            s=ss[t]; extra=set(s)-{V}
            assert V in s and len(extra)<=1
            same_pair=any(audit.CAT[i][:2]==audit.CAT[U][:2] for i in extra)
            visits[LABELS[0 if not extra else 1 if U in extra else 2 if same_pair else 3]]+=1
            if t not in ranked:continue
            rank=ranked[t];rr=native_ranks[t]
            assert rr["winner_state"]==list(rank["best"]) and rr["strict"]==rank["strict"]
            assert rr["history_block_ids"]==rank["history"]==list(range(t-delay-3,t-delay+1))
            assert tuple(rr["incumbent_state"])==rank["inc"]==s
            assert (V,) in audit.neighbors(s,2,0)[0]
            # The pure-V entry is a column of the unconditional probability-space
            # loss table. Integrate its valid rows over the actual released panels.
            pure=float(sum(losses.table(0)[0][b,V] for b in rank["history"]))
            better=bool(np.round(pure,10)<rank["incumbent_rounded_loss"])
            nominated=path["nom"][t]==(V,)
            events["ready"]+=1;events["historically_better"]+=int(better)
            if better and not nominated:
                assert t in fresh and rank["strict"] and rank["best"]!=(V,)
                events["better_but_another_nominee"]+=1
            if nominated:
                assert better and t in fresh and rank["best"]==(V,)
                r=fresh[t];a=native_reviews[t]
                assert a["challenger_state"]==[V] and a["qualified"]==r["qualified"] and a["installed"]==r["installed"]
                assert abs(a["gain"]-r["gain"])<1e-11
                events["nominated_V"]+=1
                events["nominated_direct_retirement"]+=int(set(s)=={U,V})
                events["qualified_V"]+=int(r["qualified"])
                events["installed_V"]+=int(r["installed"])
                exact_noms.append(dict(seed=seed,global_issue=t,incumbent=list(s),V=V,qualified=r["qualified"],installed=r["installed"]))
        def first(condition):return next((t-audit.FINAL for t in final if condition(ss[t])),None)
        row=dict(seed=seed,U=U,V=V,final_state=list(ss[-1]),occupancy=dict(visits),eligible_search=dict(events),
            first_omits_exact_U=first(lambda s:U not in s),
            first_omits_AB_pair=first(lambda s:all(audit.CAT[i][:2]!=audit.CAT[U][:2] for i in s)),
            first_exact=first(lambda s:s==(V,)))
        assert row==claimed[str(delay)]["seeds"][audit.SEEDS.index(seed)]
        rows[str(delay)]=row;nominations[str(delay)]=exact_noms
    return rows,nominations


def main():
    out=audit.OUT;source=out/"retirements.json";archive=out/(LAW+".npz")
    result=json.loads(source.read_text())
    report=audit.GroupFile(out/"controlled.json")
    verification=json.loads((audit.HERE/"ledger_verification.json").read_text())
    assert audit.digest(archive)==verification["ledger_sha256"][archive.name]
    assert audit.digest(out/"controlled.json")==verification["controlled_sha256"]
    assert audit.digest(audit.HERE/"freeze.json")==verification["freeze_sha256"]
    rows={str(d):[] for d in audit.DELAYS};nominees={str(d):[] for d in audit.DELAYS}
    try:
        root=report.get(LAW)
        with np.load(archive,allow_pickle=False) as packed:
            for seed,row in zip(audit.SEEDS,root["seeds"],strict=True):
                ss,ns=seed_rows(seed,row,packed,result["delays"])
                for d in rows:rows[d].append(ss[d]);nominees[d].extend(ns[d])
    finally:report.close()
    summary={}
    for d,ss in rows.items():
        def total(key,fields):return {k:sum(s[key][k] for s in ss) for k in fields}
        sums=dict(occupancy=total("occupancy",LABELS),eligible_search=total("eligible_search",EVENTS),
            exact_at_end=sum(s["final_state"]==[s["V"]] for s in ss),
            unrelated_at_end=sum(any(audit.CAT[i][:2] not in (audit.CAT[s["U"]][:2],audit.CAT[s["V"]][:2])
                                     for i in s["final_state"]) for s in ss))
        assert sums=={k:v for k,v in result["delays"][d].items() if k!="seeds"}
        summary[d]=dict(**sums,exact_V_nominations=nominees[d])
    assert [summary["2"]["eligible_search"][k] for k in ("ready","historically_better","nominated_V","better_but_another_nominee")]==[1215,932,4,928]
    receipt=dict(status="PASS",scope="Post-hoc exact final-term retirement on all 24 primary streams and both clocks",
        original_freeze_sha256=verification["freeze_sha256"],controlled_sha256=verification["controlled_sha256"],
        archive_sha256=audit.digest(archive),retirements_sha256=audit.digest(source),
        verifier_sha256=audit.digest(audit.HERE/"check_retirements.py"),independent_replay_sha256=audit.digest(audit.HERE/"check_ledgers.py"),
        matched_seed_clock_records=48,final_issues_checked=2*len(audit.SEEDS)*(audit.B-audit.FINAL),clocks=summary)
    (out/"retirements_verification.json").write_text(json.dumps(receipt,indent=2,allow_nan=False)+"\n")
    for d,item in summary.items():print("PASS",d,item["eligible_search"])


if __name__=="__main__":main()
