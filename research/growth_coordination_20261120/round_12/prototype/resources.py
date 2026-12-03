"""Reconcile synthetic per-seed work to stored issues, releases, reviews and cutoff receipts."""
import hashlib
import json
from pathlib import Path
from statistics import mean

import numpy as np


HERE=Path(__file__).resolve().parent
RESULTS=HERE/"results"
LABEL=dict(base="Base", warm_fixed="Warm fixed", immediate="Immediate", bank="Bank",
           permanent="Permanent", replaceable="Replaceable")
LAW=dict(replace_cd="Replace AB with −CD",reverse_ab="Reverse AB",remove_ab="Remove AB",
         add_cd="Add −CD",stationary="Retain AB")


def digest(path):
    with path.open("rb") as f:
        return hashlib.file_digest(f,"sha256").hexdigest()


def avgs(items):
    return {k:mean(r[k] for r in items) for k in items[0]}


def reconcile(row,arm,d,occupied,nominees,W,B,N,J,C):
    g=row["clocks"][str(d)]
    record=g["policies"][arm]
    end=record["work"]
    pre=record["before_terminal_work"]
    warm=end["warm"]
    ordinary=pre["scored"]
    terminal={k:end["scored"][k]-ordinary[k] for k in warm}
    total={k:warm[k]+ordinary[k]+terminal[k] for k in warm}
    assert warm==pre["warm"] and total==record["lifetime"]
    assert len(occupied)==B and all(r["valid_count"]==N for r in record["releases"])
    assert [r["block_id"] for r in record["releases"]]==list(range(B))
    assert [r["block_id"] for r in record["releases"] if r["terminal"]]==list(range(B-d,B))
    assert warm["issue_blocks"]==warm["release_blocks"]==W
    assert ordinary["issue_blocks"]==B-W and ordinary["release_blocks"]==B-W-d
    assert terminal["release_blocks"]==terminal["terminal_releases"]==d and not terminal["issue_blocks"]
    assert total["base_probability_reads"]==B*N and total["validated_input_signs"]==B*N*J
    assert total["pending_rows_enqueued"]==total["pending_rows_released"]==B*N
    cut=record["cut_before_issue_work"]
    assert cut["warm"]["release_blocks"]==W-d+1 and cut["pending_rows"]==(d-1)*N
    P=(C-1)//4
    pos=np.arange(B)
    has_table=arm in ("warm_fixed","immediate","permanent","replaceable")
    taking=has_table*np.ones(B,dtype=bool)
    storing=taking.copy()
    gsearch=g["search"].get(arm,{})
    decisions=gsearch.get("decisions",[])
    reviews=gsearch.get("reviews",[])
    fills=[r for r in reviews if r["installed"]]
    if arm=="warm_fixed":
        taking=pos<=W-d
        storing=pos<W
    if arm=="permanent" and fills:
        assert len(fills)==1
        first=fills[0]
        taking=pos<first["block_id"]
        storing=pos<first["effective_issue_id"]
    assert has_table*C==end["score_table_entries"] and (arm=="bank")*C==end["weight_table_entries"]
    assert (total["score_release_blocks"],total["score_decay_entries"])==(taking.sum(),taking.sum()*C)
    for mask,stats in ((pos<W,warm),((pos>=W)&(pos<B-d),ordinary),(pos>=B-d,terminal)):
        active=int((mask&taking).sum())
        assert stats["score_release_blocks"]==active
        assert stats["score_valid_expert_rows"]==active*N*C
        assert stats["score_pair_products"]==active*N*P
        assert stats["score_projection_terms"]==2*active*N*P
        assert stats["score_offset_log_losses"]==4*active*N and stats["score_base_log_losses"]==active*N
    if arm=="bank":
        assert total["bank_issued_expert_rows"]==total["bank_valid_expert_rows"]==B*N*C
        assert total["bank_issue_pair_products"]==B*N*P
        assert total["bank_mixture_weight_terms"]==8*B*N*P
        assert total["bank_loss_projection_terms"]==2*B*N*P
        assert total["bank_weight_updates"]==total["bank_fixed_share_entries"]==B*C
        assert np.all(occupied==-1)
        payload=np.full(B,N*(8+32+P))
        expected_terms=np.full(B,(C-1)*N)
    else:
        assert np.all(occupied>=0)
        expected_terms=N*(occupied>0)
        assert total["served_empty_rows"]==int((occupied==0).sum())*N
        payload=storing.astype(int)*N*(8+J)
    assert int(expected_terms.sum())==total["served_nonempty_term_rows"]
    if arm in ("permanent","replaceable"):
        assert [i for i in range(B) if nominees[i]>=0]==[e["block_id"] for e in decisions]
        assert total["shadow_pair_products"]==int((nominees>0).sum())*N
        assert total["shadow_rows"]==int((nominees>=0).sum())*N
        assert total["review_loss_rows"]==2*N*len(reviews)
        assert len(decisions)==len(reviews)==total["reviews"]==total["nominations"]
        assert sum(x["terminal"] for x in reviews)==terminal["reviews"]
        assert sum(x["terminal"] and x["qualified"] for x in reviews)==terminal["terminal_qualified_uninstalled"]
        assert not terminal["installations"] and total["installations"]==len(fills)
        payload=payload+(nominees>=0)*16*N
    expected_peak=max(int(payload[max(0,t-d+1):t+1].sum()) for t in range(B))
    assert total["pending_payload_bytes_written"]==int(payload.sum())
    assert end["peak_pending_payload_bytes"]==expected_peak and end["peak_pending_rows"]==d*N
    assert end["state_array_bytes"]==end["static_array_bytes"]
    assert end["peak_state_array_bytes"]==end["static_array_bytes"]+expected_peak
    assert end["pending_rows"]==0 and not end["pending_blocks"] and end["pending_review_block"] is None
    assert end["entry_metadata_bytes"]>0
    times=row["timing"][str(d)][arm]
    summary=dict(score_release_blocks=total["score_release_blocks"],score_valid_expert_rows=total["score_valid_expert_rows"],
        score_pair_products=total["score_pair_products"],score_offset_log_losses=total["score_offset_log_losses"],
        score_base_log_losses=total["score_base_log_losses"],score_projection_terms=total["score_projection_terms"],
        served_nonempty_term_rows=total["served_nonempty_term_rows"],scored_nonempty_term_rows=int(expected_terms[W:].sum()),
        shadow_rows=total["shadow_rows"],shadow_pair_products=total["shadow_pair_products"],
        review_loss_rows=total["review_loss_rows"],reviews=len(reviews),installations=len(fills),
        permanently_stopped_issue_blocks=len(gsearch.get("eligibility",{}).get("permanently_stopped",[])),
        bank_issued_expert_rows=total["bank_issued_expert_rows"],bank_issue_pair_products=total["bank_issue_pair_products"],
        bank_issue_weight_terms=total["bank_mixture_weight_terms"],bank_release_log_losses=total["bank_base_log_losses"]+total["bank_offset_log_losses"],
        bank_projection_terms=total["bank_loss_projection_terms"],bank_weight_updates=total["bank_weight_updates"],
        numeric_static_bytes=end["static_array_bytes"],python_catalog_bytes=end["entry_metadata_bytes"],
        peak_pending_bytes=expected_peak,peak_pending_rows=end["peak_pending_rows"],peak_numeric_bytes=end["peak_state_array_bytes"],
        pending_payload_lifetime_written=total["pending_payload_bytes_written"],terminal_reviews=terminal["reviews"],
        terminal_qualified=terminal["terminal_qualified_uninstalled"],terminal_score_blocks=terminal["score_release_blocks"],
        terminal_bank_weight_updates=terminal["bank_weight_updates"],first_scored_cut_released_blocks=cut["warm"]["release_blocks"],
        score_table_entries=end["score_table_entries"],weight_table_entries=end["weight_table_entries"],
        registered_commission_ms=times["commission_ns"]/1e6,registered_warm_issue_ms=times["warm_issue_ns"]/1e6,
        registered_warm_release_ms=times["warm_release_ns"]/1e6,registered_scored_issue_us_per_row=times["scored_issue_ns"]/((B-W)*N*1e3),
        registered_preissue_scored_release_ms=times["scored_release_ns"]/1e6,registered_terminal_release_ms=times["terminal_release_ns"]/1e6)
    return dict(commission=end["commission"],lifetime=summary,warm_origin=warm,
        scored_ordinary_and_all_scored_issues=ordinary,terminal_release_only=terminal)


def f(x,places=0):
    return f"{x:,.{places}f}"


def table(header,rows):
    return ["| "+" | ".join(header)+" |","|"+"|".join("---" for _ in header)+"|",
            *["| "+" | ".join(map(str,r))+" |" for r in rows]]


def report(data):
    W,B,N,C=data["warm_blocks"],data["blocks"],data["block_rows"],data["candidate_entries"]
    delayed=data["conditions"]["replace_cd"]["clock_means"]["2"]
    lines=["# Work and storage of one-slot repair","",
        f"Each registered seed supplies {B} blocks of {N} valid rows, including {W} warm blocks. At 12 features "
        f"the catalog has {C} entries, one empty and four offsets for each of 66 pairs. A single served correction "
        "takes one signed pair product per affected row. Historical ranking, fresh confirmation and bank mixing "
        "are additional work. The following totals include commissioning, all warm and scored issues, and terminal "
        "settlement where applicable. The reported work counts are means per seed. [Protocol](PROTOCOL.md) · "
        "[Phase counters and per-seed receipts](results/resources.json)","","## Constructed replacement law",""]
    for dd in data["delays"]:
        clock=str(dd)
        g=data["conditions"]["replace_cd"]["clock_means"][clock]
        lines += [f"### {dd}-block release delay",""]
        lines += table(["Policy","Score table entries","Scored blocks used by historical ranking¹","Served nonempty term-rows, lifetime",
                        "Expert-row gains, lifetime","Fresh review rows","Reviews / installs","Static / peak pending B"],
            [(LABEL[a],f(m["score_table_entries"]),f(m["score_release_blocks"]-data["conditions"]["replace_cd"]["warm_score_means"][clock][a],1),
              f(m["served_nonempty_term_rows"]),f(m["score_valid_expert_rows"]),f(m["shadow_rows"]),
              f(m["reviews"],1)+" / "+f(m["installations"],1),f(m["numeric_static_bytes"])+" / "+f(m["peak_pending_bytes"]))
             for a,m in g.items()])
        lines.append("")
    s,p,b=delayed["replaceable"],delayed["permanent"],delayed["bank"]
    lines += ["¹ Block phase is the original issue phase. Historical-score updates include zero for empty at every processed release. "
        "Bank weights are separate from historical ranks. Fresh review rows count challenger forecasts, with two "
        "losses compared per valid reviewed row.","",
        f"On the two-block clock, replaceable evaluated {f(s['score_valid_expert_rows'])} expert-row gains per seed "
        f"versus {f(p['score_valid_expert_rows'])} for permanent. Permanent stopped ranking for "
        f"{f(p['permanently_stopped_issue_blocks'],1)} scored issues on average. All live score tables exploit sign "
        f"symmetry. For replaceable, {f(s['score_base_log_losses'])} base losses and {f(s['score_offset_log_losses'])} "
        f"distinct offset losses, {f(s['score_pair_products'])} signed products and {f(s['score_projection_terms'])} "
        "contraction terms reproduce the full table. These operations have different units.","",
        f"The bank served {f(b['bank_issued_expert_rows'])} expert-row probabilities, including empty, and updated "
        f"{f(b['bank_weight_updates'])} individual weights over its lifetime. Each row needs four shifted probabilities, "
        "while the product sign chooses which offset each pair receives. The native mixing kernel examined "
        f"{f(b['bank_issue_weight_terms'])} masked weight terms; release used {f(b['bank_release_log_losses'])} distinct "
        f"log losses and {f(b['bank_projection_terms'])} contraction terms. Each issue used one frozen set of weights.",
        "","## How long each policy kept searching",""]
    rows=[]
    for law,group in data["conditions"].items():
        for d in map(str,data["delays"]):
            pr,rp=group["clock_means"][d]["permanent"],group["clock_means"][d]["replaceable"]
            rows.append((LAW[law],d,f(pr["score_release_blocks"],1),f(rp["score_release_blocks"]),
                         f(pr["reviews"],1),f(rp["reviews"],1),f(rp["installations"],1),
                         f(rp["terminal_reviews"],2),f(rp["terminal_qualified"],2)))
    lines+=table(["Law","Delay","Permanent score blocks","Replaceable score blocks","Permanent reviews","Replaceable reviews",
                  "Replaceable installs","Terminal reviews","Terminal qualified"],rows)
    lines+=["",f"Both clocks scored {(B-W)*N:,} rows after {W*N:,} warm rows. At the cut the one-block clock had "
        f"{W} released warm blocks and the two-block clock had {W-1}. Warm fixed freezes at that point. "
        "A permanent installation stops score accumulation before the triggering release enters its table. "
        "Replacing continues through all releases. Any terminal review can qualify with zero installation and zero "
        "subsequent service. The receipts split ordinary releases from terminal settlement and preserve warm-origin "
        "releases that arrived after the cut. [Original event ledger](results/controlled.json)","",
        "## Retention and measured native costs","",
        f"All policies carry the same Python ID catalog, {f(s['python_catalog_bytes'])} bytes on this runtime, "
        "in addition to the numerical buffers above. Each score arm retains one original q and twelve sign bytes per "
        "active row. Reviews retain the two issued logits. The bank retains base plus four offset logits and the "
        "66 pair signs per row for later release. Under delays one and two the peaks are respectively "
        f"{N} and {2*N} pending rows. Numeric pending bytes can be zero for policies that retain only row counts. "
        "Pending payload totals exclude caller-owned records. [Catalog and structural memory scope](API.md)","",
        "A separate fixture uses 48 blocks across both clocks and contains variable row counts, partial missingness and "
        "all-missing blocks. Time is the median per block over three serial rotations; warm/scored release timing uses "
        "the original issue block. The two scratch columns show maximum traced allocations above both call endpoints "
        "on ordinary scored issues and releases. The registered parallel-study timings are preserved separately, "
        "with release time classified by when the caller performed the release. [Timing methodology](timing.json)",""]
    trows=[]
    for d in data["delays"]:
        for a in LABEL:
            arm=data["fixture"][f"{a}_{d}"]
            t,m=arm["median_us_per_call"],arm["allocation_high_water"]
            trows.append((LABEL[a],d,f(t["commission"],2),f(t["warm_issue"],2),f(t["warm_release"],2),
                          f(t["scored_issue"],2),f(t["scored_release"],2),f(t["terminal_release"],2),
                          f(m["scored_issue"]["peak_over_endpoints_bytes"]),f(m["scored_release"]["peak_over_endpoints_bytes"])))
    lines+=table(["Policy","Delay","Init µs","Warm issue µs","Warm release µs","Scored issue µs","Scored release µs",
                  "Terminal release µs","Issue scratch B","Release scratch B"],trows)
    return "\n".join(lines)+"\n"


def main():
    original=RESULTS/"controlled.json"
    timing=HERE/"timing.json"
    d=json.loads(original.read_text())
    t=json.loads(timing.read_text())
    assert d["freeze_sha256"]==digest(HERE/"freeze.json") and t["model_lock_sha256"]==digest(HERE/"model_lock.json")
    W,N,J=d["warm_blocks"],d["block_rows"],d["width"]
    B,C=W+d["scored_blocks"],len(d["entries"])
    receipt=dict(scope="Independent work reconciliation against issued IDs, eligible review events, original release "
                       "order, final/cut snapshots and terminal deltas. Warm and ordinary/terminal scored blocks partition "
                       "native work. Registered caller elapsed time labels use execution phase.",
                 warm_blocks=W,blocks=B,block_rows=N,candidate_entries=C,delays=d["delays"],
                 sha256=dict(controlled=digest(original),fixture=digest(timing),script=digest(Path(__file__)),ledgers=d["ledgers"]),
                 fixture={k:{f:v[f] for f in ("median_us_per_call","median_us_per_case","allocation_high_water")}
                          for k,v in t["arms"].items()},conditions={})
    for law,group in d["conditions"].items():
        path=RESULTS/(law+".npz")
        assert digest(path)==d["ledgers"][path.name]
        seeds={}
        with np.load(path,allow_pickle=False) as records:
            for row in group["seeds"]:
                seed=str(row["seed"])
                occupied=records["seed_"+seed+"_incumbent_ids"]
                nominated=records["seed_"+seed+"_nominee_ids"]
                result={}
                for i,delay in enumerate(d["delays"]):
                    result[str(delay)]={a:reconcile(row,a,delay,occupied[i,j],nominated[i,d["search_policies"].index(a)]
                        if a in d["search_policies"] else None,W,B,N,J,C) for j,a in enumerate(d["policies"])}
                seeds[seed]=result
        clock_means={str(k):{a:avgs([r[str(k)][a]["lifetime"] for r in seeds.values()])
                             for a in d["policies"]} for k in d["delays"]}
        warm_score_means={str(k):{a:mean(r[str(k)][a]["warm_origin"]["score_release_blocks"] for r in seeds.values())
                                  for a in d["policies"]} for k in d["delays"]}
        receipt["conditions"][law]=dict(per_seed=seeds,clock_means=clock_means,warm_score_means=warm_score_means)
    (RESULTS/"resources.json").write_text(json.dumps(receipt,separators=(",",":"),allow_nan=False)+"\n")
    (HERE/"costs.md").write_text(report(receipt))
    print("Reconciled per-phase work, active releases and pending buffers for all 1,440 seed-policy-clock combinations.")


if __name__=="__main__":
    main()
