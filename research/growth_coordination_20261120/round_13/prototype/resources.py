"""Audit commissioning, terminal work, active terms and physical result files without fitting heads."""
import hashlib
import json
from pathlib import Path
from statistics import mean
from zipfile import ZipFile

import numpy as np


HERE=Path(__file__).resolve().parent
OUT=HERE/"results"
REPLAY=("warm_two","immediate","bank","protected")
LIVE=("immediate","bank","single","protected")
NAMES=dict(base="Base",warm_anchor="Warm anchor",warm_two="Fixed warm two",immediate="Immediate residual",
           bank="Residual bank",single="Single-slot repair",protected="Protected growth")
LAWS=dict(add_cd="Add −CD",replace_cd="Replace AB with −CD",reverse_ab="Reverse AB",remove_ab="Remove AB",stationary="Retain AB")


def sha(path):
    with path.open("rb") as f:
        return hashlib.file_digest(f,"sha256").hexdigest()


def mean_dict(records):
    return {k:mean(r[k] for r in records) for k in records[0]}


def audit(row,mode,delay,d,active,nominees):
    J,W,T,N=d["width"],d["warm_blocks"],d["scored_blocks"],d["block_rows"]
    total=W+T
    C=len(d["entries"])
    clock=row["clocks"][str(delay)]
    rec=clock["policies"][mode]
    work=rec["work"]
    cut=work["cut_work"]
    warm=work["warm"]
    online=rec["before_terminal_work"]["scored"]
    terminal={k:work["scored"][k]-online[k] for k in warm}
    allwork={k:warm[k]+online[k]+terminal[k]+cut.get(k,0) for k in warm}
    A=rec["anchor_id"]
    arrived=W-delay+1
    rem=delay-1
    P=(C-1)//4
    legal=0 if mode=="base" else C-4*bool(A)
    residual_pairs=max(0,(legal-1)//4)
    if mode!="base":
        receipt=rec["commission"]
        assert receipt["arrived_warm_block_ids"]==list(range(arrived))
        assert receipt["pending_warm_block_ids"]==list(range(arrived,W))
        expected=[i for i,e in enumerate(d["entries"]) if not i or not A or d["entries"][A][:2]!=e[:2]]
        assert receipt["eligible_residual_ids"]==expected and len(expected)==legal
        assert cut["original_ranking_entries"]==C
    assert warm["issue_blocks"]==W and online["issue_blocks"]==T
    assert warm["release_blocks"]==W and online["release_blocks"]==T-delay and terminal["release_blocks"]==delay
    assert work["pending_blocks"]==[] and work["archive_bytes"]==0
    assert allwork["issued_rows"]==allwork["valid_rows"]==total*N
    assert allwork["base_probability_reads"]==total*N and allwork["validated_input_signs"]==total*N*J
    raw_blocks=(total if mode=="single" else arrived if mode!="base" else 0)
    res_blocks=(arrived if mode=="warm_two" else total if mode in ("protected","immediate") else 0)
    bank_blocks=total if mode=="bank" else 0
    assert allwork["raw_score_blocks"]==raw_blocks
    assert allwork["residual_score_blocks"]==res_blocks and allwork["residual_bank_blocks"]==bank_blocks
    assert allwork["score_valid_expert_rows"]==N*(C*raw_blocks+legal*res_blocks)
    assert allwork["score_pair_products"]==N*(P*raw_blocks+residual_pairs*res_blocks)
    assert allwork["score_projection_terms"]==2*allwork["score_pair_products"]
    assert allwork["bank_valid_expert_rows"]==N*bank_blocks*legal
    assert allwork["bank_issued_expert_rows"]==(N*T*legal if mode=="bank" else 0)
    assert allwork["bank_weight_updates"]==bank_blocks*legal
    assert allwork["late_warm_assimilations"]==(rem if mode in LIVE else 0)
    replay=mode in REPLAY
    archived_rows=arrived*N*int(replay)
    archived_bytes=archived_rows*(8+J+1)
    assert cut["archive_reread_rows"]==cut["archive_reread_valid"]==archived_rows
    assert cut["archive_reread_payload_bytes"]==cut["archive_released_bytes"]==archived_bytes
    assert work["peak_archive_bytes"]==warm["warm_archive_payload_bytes_added"]==archived_bytes
    assert warm["warm_archive_label_bytes_written"]==archived_rows
    assert rec["cut_before_issue_work"]["pending_rows"]==rem*N
    expected_served=int((active>0).sum())*N
    if mode=="bank":
        assert np.all(active[W:]==-1)
        expected_served=T*N*((legal-1)+bool(A)*legal)
    assert allwork["served_nonempty_term_rows"]==expected_served
    payload=np.zeros(total,dtype=np.int64)
    if mode!="base":
        payload[:W]=(8+J)*N
    if mode in ("single","protected","immediate"):
        payload[W:]=(8+J)*N
    elif mode=="bank":
        payload[W:]=N*(8+(32+residual_pairs if residual_pairs else 0))
    if mode in ("single","protected"):
        events=clock["search"][mode]["reviews"]
        assert [e["block_id"] for e in events]==np.flatnonzero(nominees>=0).tolist()
        assert allwork["reviews"]==len(events)
        assert allwork["review_loss_rows"]==2*N*len(events)
        assert terminal["reviews"]==sum(e["terminal"] for e in events)
        assert terminal["installations"]==0
        payload+=16*N*(nominees>=0)
    peak=max(int(payload[max(0,t-delay+1):t+1].sum()) for t in range(total))
    assert peak==work["peak_pending_payload_bytes"] and int(payload.sum())==allwork["pending_payload_bytes_written"]
    times=row["timing"][str(delay)][mode]
    metrics=dict(arrived_warm_blocks=arrived,outstanding_warm_blocks=rem,
        raw_score_blocks=raw_blocks,raw_warm_origin_blocks=warm["raw_score_blocks"],
        cut_reread_rows=archived_rows,cut_reread_bytes=archived_bytes,late_warm_assimilation_rows=allwork["late_warm_assimilation_rows"],
        original_entries=C,legal_residual_entries=legal,raw_pair_count=P,residual_pair_count=residual_pairs,
        raw_score_table_resident=work["original_score_entries"],residual_score_table_resident=work["residual_score_entries"],
        bank_weights_resident=work["weight_table_entries"],residual_score_blocks=res_blocks,bank_blocks=bank_blocks,
        lifetime_expert_row_gains=allwork["score_valid_expert_rows"],lifetime_score_pair_products=allwork["score_pair_products"],
        score_contraction_terms=allwork["score_projection_terms"],score_ranked_entries=allwork["rank_entries"]+cut["original_ranking_entries"],
        distinct_score_log_losses=allwork["score_base_log_losses"]+allwork["score_offset_log_losses"],
        cut_replayed_expert_rows=cut["score_valid_expert_rows"]+cut["bank_valid_expert_rows"],
        served_term_rows=expected_served,anchor_issue_pair_products=allwork["anchor_issue_pair_products"],
        served_slot_products=allwork["served_pair_products"],shadow_slot_products=allwork["shadow_pair_products"],
        reused_anchor_rows_in_bank=allwork["bank_expert_anchor_term_rows"],
        bank_expert_rows_served=allwork["bank_issued_expert_rows"],bank_expert_rows_trained=allwork["bank_valid_expert_rows"],
        bank_weight_updates=allwork["bank_weight_updates"],bank_mixture_terms=allwork["bank_mixture_weight_terms"],
        bank_pair_products=allwork["bank_issue_pair_products"],bank_release_contraction_terms=allwork["bank_loss_projection_terms"],
        nonempty_slots_per_scored_row=expected_served/(N*T),reviewed_rows=allwork["shadow_rows"],reviews=allwork["reviews"],
        installs=allwork["installations"],terminal_reviews=terminal["reviews"],terminal_qualifications=terminal["terminal_qualified_uninstalled"],
        final_static_bytes=work["static_array_bytes"],peak_numeric_bytes=work["peak_state_array_bytes"],
        peak_pending_bytes=peak,peak_pending_rows=work["peak_pending_rows"],peak_archive_bytes=archived_bytes,
        coexisting_cut_bytes=work["peak_cut_numeric_bytes"],catalog_metadata_bytes=work["entry_metadata_bytes"],
        residual_id_metadata_bytes=work["residual_id_metadata_bytes"],cut_receipt_metadata_bytes=work["commission_receipt_metadata_bytes"],
        snapshot_float_payload_bytes=work["snapshot_float_payload_bytes"],constructor_ms=times["construct_ns"]/1e6,
        first_scored_issue_ms=times["first_scored_issue_ns"]/1e6,cut_commission_ms=times["native_cut_commission_ns"]/1e6,
        scored_issue_ms=times["scored_issue_ns"]/1e6,scored_release_ms=times["scored_release_ns"]/1e6,
        terminal_settlement_ms=times["terminal_release_ns"]/1e6)
    return dict(metrics=metrics,by_phase=dict(warm_origin=warm,cut=cut,scored_issues_and_ordinary_releases=online,
                                               terminal_release_only=terminal))


def f(x,d=0):
    return f"{x:,.{d}f}"


def tb(columns,rows):
    return ["| "+" | ".join(columns)+" |","|"+"|".join("---" for _ in columns)+"|",
            *["| "+" | ".join(map(str,r))+" |" for r in rows]]


def write_report(r):
    primary=r["conditions"]["add_cd"]["mean"]["2"]
    sel,single,bank=(primary[k] for k in ("protected","single","bank"))
    paragraphs=["# The cost of keeping the warm interaction","",
        "Each controlled run contains 24 warm blocks and 192 scored blocks of 64 rows. The catalog has one empty "
        "entry and four offsets for each of 66 signed pairs. The following means give physical work per seed, including "
        "all eligible warm and terminal releases. Every head independently validated 165,888 signed feature values "
        "and read 13,824 supplied base probabilities. Upstream simulation, ledger encoding and post-hoc risk calculations "
        "are outside these model costs. [Registered protocol](PROTOCOL.md) · [Per-seed and phase counters](results/resources.json)",
        "","## Additive change with two-block delay",""]
    paragraphs+=tb(["Policy","Warm rows reread at cut","Expert-row score gains, lifetime","Bank expert-rows trained",
                    "Nonempty served term-rows¹","Fresh reviewed rows","Final / peak numeric B"],
        [(NAMES[a],f(m["cut_reread_rows"]),f(m["lifetime_expert_row_gains"]),f(m["bank_expert_rows_trained"]),
          f(m["served_term_rows"]),f(m["reviewed_rows"]),f(m["final_static_bytes"])+" / "+f(m["peak_numeric_bytes"]))
         for a,m in primary.items()])
    paragraphs+=["","¹ A deterministic head charges each nonempty term in its issued logit. For the residual bank "
        "this count charges the common anchor once for every expert that uses it; its numerical implementation "
        "computes the anchor projection once per issued row and reuses it. Scores and reviews are separate from service.","",
        f"Protected growth reread {f(sel['cut_reread_bytes'])} archived bytes per seed and assessed "
        f"{f(sel['lifetime_expert_row_gains'])} historical expert-row gains, compared with "
        f"{f(single['lifetime_expert_row_gains'])} for single-slot repair. Its gain computation used "
        f"{f(sel['lifetime_score_pair_products'])} distinct signed pair products, {f(sel['distinct_score_log_losses'])} "
        f"base or shifted log losses and {f(sel['score_contraction_terms'])} contraction terms. The original single-slot "
        f"head needed {f(single['lifetime_score_pair_products'])} signed pair products and "
        f"{f(single['reviewed_rows'])} prospective review rows. The average scored row served "
        f"{f(sel['nonempty_slots_per_scored_row'],3)} nonempty terms for protected and "
        f"{f(single['nonempty_slots_per_scored_row'],3)} for single.","",
        f"The bank served {f(bank['bank_expert_rows_served'])} expert-row probabilities and trained on "
        f"{f(bank['bank_expert_rows_trained'])} expert-outcome rows, including the warm replay. Its "
        f"{f(bank['bank_weight_updates'])} individual weight updates and {f(bank['bank_mixture_terms'])} "
        "masked weight contractions use different operations. A two-term conditional score consists of the "
        "original baseline plus the common anchor plus a legal residual. Anchor choice removes the four offsets "
        "on its own coordinate pair. Other pairs that can have the same realized effect keep their separate costs.",
        "","## Warm replay, retention and terminal work","",
        "The two-block clock released 23 of 24 warm panels by the cut, leaving 64 outstanding rows. The prompt "
        "clock had all 24 warm panels available. Only the four residual competitors retain released q, signs and "
        "labels for cut replay. Each archived row uses 8 bytes of q, 12 sign bytes and one label byte. Late warm "
        "rows enter the live bank or learner once on their actual first release. Warm two stays frozen after the "
        "cut. Single-slot repair continues its original score table. The table below compares both clocks on "
        "the additive law. [Commissioning and byte definitions](API.md)",""]
    for delay in (2,1):
        group=r["conditions"]["add_cd"]["mean"][str(delay)]
        paragraphs += [f"### Delay {delay}",""]
        paragraphs+=tb(["Policy","Original / residual score entries","Cut rows / bytes reread","Outstanding warm rows assimilated",
                        "Bank weights","Cut numeric B","Peak pending B","Cut-receipt Python B"],
            [(NAMES[a],f(m["raw_score_table_resident"])+" / "+f(m["residual_score_table_resident"]),
              f(m["cut_reread_rows"])+" / "+f(m["cut_reread_bytes"]),f(m["late_warm_assimilation_rows"]),
              f(m["bank_weights_resident"]),f(m["coexisting_cut_bytes"]),f(m["peak_pending_bytes"]),
              f(m["cut_receipt_metadata_bytes"])) for a,m in group.items()])
        paragraphs.append("")
    paragraphs += [f"Every native head retained the Python catalog, {f(sel['catalog_metadata_bytes'])} bytes in this "
        "runtime. Nonbase heads retain their original numerical score table as commissioning provenance even after "
        "its final update. The cut snapshot also contains Python numbers and ID lists; its object-graph size "
        "can share interned integers with the catalog. Peak numeric state includes overlapping retained arrays, "
        "warm archive and pending panels. Transient traced working memory appears below.", "",
        "## Search exposure across shifts",""]
    paragraphs+=tb(["Shift","Delay","Single reviews / installs","Protected reviews / installs",
                    "Protected terminal reviews / qualified","Protected terms per scored row"],
        [(LAWS[law],delay, f(m["single"]["reviews"],2)+" / "+f(m["single"]["installs"],2),
          f(m["protected"]["reviews"],2)+" / "+f(m["protected"]["installs"],2),
          f(m["protected"]["terminal_reviews"],2)+" / "+f(m["protected"]["terminal_qualifications"],2),
          f(m["protected"]["nonempty_slots_per_scored_row"],3))
         for law,cond in r["conditions"].items() for delay,m in cond["mean"].items()])
    paragraphs+=["","## Native timing and audit storage","",
        "The separate timing fixture has 12 warm and 36 scored blocks, with variable block size and missing outcomes. "
        "Three serial rotations give median microseconds per native call. Cut issue includes residual commissioning "
        "and its first scored forecast. Scratch is the maximum traced allocation above both call endpoints at cut. "
        "Each registered seed's caller elapsed time and internal cut timer are in the receipt. The internal timer "
        "is a subset of the first scored issue. [Timing scope](timing.json)",""]
    paragraphs+=tb(["Policy","Delay","Construct µs","Warm release µs","Cut issue µs","Later issue µs","Scored release µs",
                    "Terminal release µs","Cut scratch B"],
        [(NAMES[a],d,*(f(r["fixture"][f"{a}_{d}"]["median_us_per_call"][k],2)
          for k in ("commission","warm_release","cut_issue","later_scored_issue","scored_release","terminal_release")),
          f(r["fixture"][f"{a}_{d}"]["allocation_high_water"]["cut_issue"]["peak_over_endpoints_bytes"]))
         for d in (2,1) for a in NAMES])
    storage=r["external_audit_bytes"]
    paragraphs+=["",f"The five compressed prediction and truth ledgers occupy {storage['ledgers_compressed']:,} bytes. "
        f"Their arrays contain {storage['arrays_uncompressed']:,} uncompressed bytes, including "
        f"{storage['fields_uncompressed']['bank_weights']:,} bytes of recorded bank weights. The original JSON study "
        f"receipt occupies {storage['controlled_json']:,} bytes. These files support audit and reconstruction and are "
        "accounted separately from the state needed to make forecasts. [Original receipts](results/controlled.json)"]
    return "\n".join(paragraphs)+"\n"


def main():
    source=OUT/"controlled.json"
    timing=HERE/"timing.json"
    d=json.loads(source.read_text())
    t=json.loads(timing.read_text())
    assert d["freeze_sha256"]==sha(HERE/"freeze.json") and t["model_lock_sha256"]==sha(HERE/"model_lock.json")
    resource=dict(status="PASS",scope="Independent reconstruction from native source-phase counters, warm cut receipts, "
        "original served-term IDs, nominee arrays, first releases and the complete terminal settlement. "
        "All counters and times are per independently instantiated head. External audit storage is separated.",
        hashes=dict(source=sha(source),timing=sha(timing),script=sha(Path(__file__)),ledgers=d["ledgers"]),
        fixture={k:{f:v[f] for f in ("median_us_per_call","median_us_per_case","allocation_high_water")}
            for k,v in t["arms"].items()},conditions={})
    physical=0
    fields={k:0 for k in d["fields"]}
    for law,grp in d["conditions"].items():
        seeds={}
        path=OUT/(law+".npz")
        assert sha(path)==d["ledgers"][path.name] and path.stat().st_size==d["audit_storage"][law]["compressed_archive_bytes"]
        physical+=path.stat().st_size
        sizes={k:0 for k in fields}
        with ZipFile(path) as archive:
            for name in archive.namelist():
                field=name.split("_",2)[2][:-4]
                with archive.open(name) as stream:
                    version=np.lib.format.read_magic(stream)
                    shape,_,dt=(np.lib.format.read_array_header_1_0 if version==(1,0)
                                else np.lib.format.read_array_header_2_0)(stream)
                sizes[field]+=int(np.prod(shape,dtype=np.int64))*dt.itemsize
        assert sizes==d["audit_storage"][law]["uncompressed_array_bytes"]
        for k,v in sizes.items():
            fields[k]+=v
        with np.load(path,allow_pickle=False) as arr:
            for row in grp["seeds"]:
                s=str(row["seed"])
                active=arr["seed_"+s+"_active_ids"]
                noms=arr["seed_"+s+"_nominee_ids"]
                seeds[s]={str(delay):{arm:audit(row,arm,delay,d,active[ci,pi],noms[ci,d["search_policies"].index(arm)]
                                  if arm in d["search_policies"] else None) for pi,arm in enumerate(d["policies"])}
                          for ci,delay in enumerate(d["delays"])}
        groups={str(k):{arm:mean_dict([r[str(k)][arm]["metrics"] for r in seeds.values()]) for arm in d["policies"]}
                for k in d["delays"]}
        resource["conditions"][law]=dict(per_seed=seeds,mean=groups)
    resource["external_audit_bytes"]=dict(ledgers_compressed=physical,fields_uncompressed=fields,
        arrays_uncompressed=sum(fields.values()),controlled_json=source.stat().st_size,per_law=d["audit_storage"])
    (OUT/"resources.json").write_text(json.dumps(resource,separators=(",",":"),allow_nan=False)+"\n")
    (HERE/"costs.md").write_text(write_report(resource))
    print("Verified all 1,680 native seed/policy/clock paths and physical ledger sizes.")


if __name__=="__main__":
    main()
