"""Reconcile census, certificate and service costs to the original work snapshots."""
from collections import Counter, defaultdict
import csv
import gzip
import json
from statistics import mean
from zipfile import ZipFile
from scores import HERE, OUT, LABELS, ORDER, STRATA, write
from release import sha


RESIDUAL = ("domain_direct","direct","domain_staged","staged","domain_pair","fixed_pair","band","fixed_stump","global")
FULL_CALLS = ("construct_ns","warm_issue_ns","scored_issue_ns","warm_release_ns","scored_release_ns","terminal_release_ns")
STAGES = ("warm_by_issue_time","first_scored_issue","stable_remainder","early_changed","post_early_to_late","late","terminal")
BOUND = ("before_warm","before_first_scored","after_first_scored","before_change","before_post_early","before_late","before_terminal","final")
ORIG_PHASES = ("warm","cut_work","scored","work")
WORK = ("ranked_candidates","structural_candidates","eligible_candidates","ineligible_candidates","historical_grid_values",
        "scored_leaf_offset_options","grouped_loss_row_offsets","support_rows","candidate_objective_rows","penalty_terms",
        "raw_partition_attempts","distinct_partitions","eligible_distinct_partitions","duplicate_eligible_raw_fits",
        "certificate_validated_rows","certificate_validated_values","global_fits","stump_fits","pair_fits","review_loss_slots",
        "distinct_shadow_score_rows","shadow_role_rows","pending_wait_issues","completed_reviews","terminal_censored",
        "terminal_qualified_uninstalled","structural_installs","refit_installs","immediate_selections","candidate_score_rows","known_a_rows")
MEMORY = ("certificate_array_bytes","certificate_lookup_metadata_bytes","catalog_metadata_bytes","peak_catalog_build_workspace_estimate_bytes",
          "peak_validation_workspace_estimate_bytes","peak_group_workspace_bytes","peak_returned_forecast_array_bytes","peak_returned_ranking_metadata_bytes")


def counters(snap):
    total = Counter()
    for part in ORIG_PHASES:
        total.update(snap.get(part,{}))
    return total


def phase_rows(case, policy, writer):
    entry = case["policies"][policy]
    snapshots = {**entry["work_snapshots"], "final":entry["work"]}
    total = Counter()
    rows = 0
    for stage, lo, hi in zip(STAGES, BOUND, BOUND[1:]):
        for part in ORIG_PHASES:
            a, b = snapshots[lo].get(part,{}), snapshots[hi].get(part,{})
            for k,v in b.items():
                diff = v-a.get(k,0)
                assert diff >= 0,(policy,part,k)
                if diff:
                    writer.writerow((case["law"],case["delay"],case["seed"],policy,stage,part,k,diff))
                    total[k] += diff
                    rows += 1
    assert total == counters(entry["work"])
    return rows


def census(entry, raw):
    counts = Counter()
    for ranking in entry.get("openings",[]):
        if "candidates" not in ranking or "attempted_candidates" not in ranking:
            continue
        candidates = ranking["candidates"]
        counts["census"] += len(candidates)
        counts["eligible"] += sum(r["eligible"] for r in candidates)
        counts["distinct"] += ranking.get("distinct_partitions", len(candidates))
        counts["eligible_distinct"] += ranking.get("eligible_distinct_partitions", ranking["eligible_candidates"])
        counts["eligible_three"] += sum(r["eligible"] and r.get("reachable_leaves", 1 << len(r["features"])) == 3 for r in candidates)
        counts["eligible_four"] += sum(r["eligible"] and r.get("reachable_leaves", 1 << len(r["features"])) == 4 for r in candidates)
    assert counts["census"] == raw["structural_candidates"] and counts["eligible"] == raw["eligible_candidates"]
    return counts


def main():
    manifest = json.loads((OUT/"controlled.json").read_text())
    runtime = json.loads((OUT/"runtime.json").read_text())
    times = {(r["law"],r["delay"],r["seed"]):r for r in runtime["streams"]}
    records, storage, audited = [], [], []
    phase_count = 0
    with gzip.open(OUT/"phase_costs.csv.gz","wt",newline="") as ph:
        phases = csv.writer(ph)
        phases.writerow(("law","delay","seed","policy","by_issue_time","original_model_phase","counter","units"))
        for law,d in STRATA:
            meta = manifest["conditions"][f"{law}_d{d}"]
            arc,ep = OUT/meta["archive"], OUT/meta["events"]
            fields = defaultdict(Counter)
            with ZipFile(arc) as z:
                for m in z.infolist():
                    fields[m.filename.split("_",2)[-1][:-4]].update(members=1,npy_bytes=m.file_size,compressed_bytes=m.compress_size)
            storage.append(dict(law=law,delay=d,case_bytes=arc.stat().st_size,event_bytes=ep.stat().st_size,npy_members=fields))
            with gzip.open(ep,"rt") as events:
                for line in events:
                    case=json.loads(line);seed=case["seed"];trace=times[law,d,seed]["policies"]
                    bank=case["policies"]["bank"]["work"];bank_work=counters(bank)
                    bank_ns=sum(trace["bank"][k] for k in FULL_CALLS)
                    assert bank_work["bank_expert_rows_issued"]==192*64*1331
                    assert bank_work["bank_expert_rows_scored"]==(24*64+case["released_a"])*1331
                    for m in ORDER:
                        if m=="truth":continue
                        e=case["policies"][m];final=e["work"];w=counters(final)
                        phase_count += phase_rows(case,m,phases)
                        own_ns=sum(trace[m][k] for k in FULL_CALLS)
                        extra=bank_ns if m in RESIDUAL else 0
                        c=census(e,w) if m in RESIDUAL else Counter()
                        peak=final.get("peak_state_array_bytes",final.get("peak_numeric_payload_bytes",0))
                        full_peak=final.get("peak_state_with_certificate_bytes",peak)
                        diag=Counter()
                        for a in e.get("same_history_audits",[]):
                            rank=a["ranking"];cw=a["work"];diag.update({k:v for k,v in cw.items() if "bytes" not in k})
                            audited.append(dict(law=law,delay=d,seed=seed,policy=m,opening=rank["block_id"],**cw))
                        r=dict(law=law,delay=d,seed=seed,policy=m,own_call_ns=own_ns,bank_charge_ns=extra,
                            standalone_call_ns=own_ns+extra,own_peak_state_bytes=peak,own_peak_with_certificate_bytes=full_peak,
                            standalone_sum_of_buffer_peaks_bytes=full_peak+(bank["peak_state_array_bytes"] if m in RESIDUAL else 0),
                            bank_expert_forecast_equivalents=bank_work["bank_expert_rows_issued"] if m in (*RESIDUAL,"bank") else 0,
                            bank_expert_training_equivalents=bank_work["bank_expert_rows_scored"] if m in (*RESIDUAL,"bank") else 0,
                            raw_census=c["census"],distinct_census=c["distinct"],eligible_partitions=c["eligible_distinct"],
                            eligible_three=c["eligible_three"],eligible_four=c["eligible_four"],
                            catalog_partitions=final.get("catalog_work",{}).get("distinct_catalog_partitions",0),
                            catalog_projected_feature_values=final.get("catalog_work",{}).get("projection_feature_values",0),
                            alternate_rank_reads=final.get("diagnostic_work",{}).get("four_cell_nominees_ranked",0),
                            detached_audit_candidates=diag["structural_candidates"],domain_errors=final.get("domain_errors",0),
                            **{k:w[k] for k in WORK}, **{k:final.get(k,0) for k in MEMORY},
                            **{k:trace[m].get(k,0) for k in (*FULL_CALLS,"first_scored_issue_ns","opening_issue_ns","closure_release_ns","stage_release_ns","detached_audit_ns")})
                        assert not r["domain_errors"]
                        records.append(r)
    write(OUT/"seed_resources.csv",records)
    # Fit-specific work keys differ by active incumbent. Use the union for the detached ledger.
    keys=list(dict.fromkeys(k for row in audited for k in row))
    with gzip.open(OUT/"detached_audit_work.csv.gz","wt",newline="") as audit:
        writer=csv.DictWriter(audit,fieldnames=keys);writer.writeheader();writer.writerows(audited)
    total_case=sum(r["case_bytes"] for r in storage);total_event=sum(r["event_bytes"] for r in storage)
    (OUT/"storage.json").write_text(json.dumps(dict(case_bytes=total_case,event_bytes=total_event,archives=storage),indent=2)+"\n")
    by=defaultdict(list)
    for r in records:
        if (r["law"],r["delay"])==("band",2):by[r["policy"]].append(r)
    def avg(m,k):return mean(r[k] for r in by[m])
    lines=["# Search, certificate and bank costs", "",
        "Means cover all 24 delayed band-law seeds, counting warm, scored and terminal calls. A standalone residual pays for the live bank once. The raw census counts every examined structural topology at every opening. Eligibility requires the registered released-label support. Distinct partitions are counted within each opening. The original synthetic dictionary has no equivalent raw feature tuples.", "",
        "| Policy | Raw census | Distinct | Eligible / distinct eligible | Eligible 3 / 4 leaves | Leaf-offset options | Forward role-loss slots | Own / standalone ms |",
        "|---|---:|---:|---:|---:|---:|---:|---:|"]
    for m in (*RESIDUAL,"bank"):
        lines.append(f"| {LABELS[m]} | {avg(m,'raw_census'):,.1f} | {avg(m,'distinct_census'):,.1f} | {avg(m,'eligible_candidates'):,.1f} / {avg(m,'eligible_partitions'):,.1f} | {avg(m,'eligible_three'):,.1f} / {avg(m,'eligible_four'):,.1f} | {avg(m,'scored_leaf_offset_options'):,.0f} | {avg(m,'review_loss_slots'):,.0f} | {avg(m,'own_call_ns')/1e6:.2f} / {avg(m,'standalone_call_ns')/1e6:.2f} |")
    fleet=sum(avg(m,"own_call_ns") for m in (*RESIDUAL,"bank"))
    lines+=["", f"The bank issued 16,355,328 expert-hour equivalents per seed and trained on {avg('bank','bank_expert_training_equivalents'):,.0f} expert-reading equivalents including warm feedback. The bank and all nine residual arms together consumed {fleet/1e6:,.2f} ms in model calls per seed. Separate audit work on original direct, staged and fixed-pair histories consumed {sum(avg(m,'detached_audit_ns') for m in ('direct','staged','fixed_pair'))/1e6:,.2f} additional ms per seed. Each certified opening also counts its four-cell comparison scan; the measured native call includes logging that comparison.", "",
        "## Construction, transient storage and terminal service", "",
        "Retained bytes are maximum measured component peaks across seeds. Standalone bytes include the bank’s 65,016-byte peak numerical state. Its separately measured 256,472 bytes of fixed Python expert metadata apply to bare-bank and every standalone residual in this 12-feature study. The certified rows also count the fixed domain matrix, lookup and projection metadata. Catalogue scratch and validation scratch are implementation estimates. The process RSS measurements include the interpreter and outputs. Times average over seeds and include only the named component unless the heading specifies the bank.", "",
        "| Policy | Build ms | Peak retained incl. certificate | Standalone retained bytes | Peak search scratch | Peak catalogue scratch | Peak returned ranking bytes | Terminal µs incl. bank |",
        "|---|---:|---:|---:|---:|---:|---:|---:|"]
    for m in (*RESIDUAL,"bank"):
        maximum=lambda k:max(r[k] for r in by[m])
        tail=avg(m,"terminal_release_ns")+(avg("bank","terminal_release_ns") if m in RESIDUAL else 0)
        lines.append(f"| {LABELS[m]} | {avg(m,'construct_ns')/1e6:.2f} | {maximum('own_peak_with_certificate_bytes'):,} | {maximum('standalone_sum_of_buffer_peaks_bytes'):,} | {maximum('peak_group_workspace_bytes'):,} | {maximum('peak_catalog_build_workspace_estimate_bytes'):,} | {maximum('peak_returned_ranking_metadata_bytes'):,} | {tail/1e3:.2f} |")
    lines+=["","## Native historical controls","","| Policy | Ranked candidate functions | Candidate-row scores | Native time ms | Peak retained bytes |","|---|---:|---:|---:|---:|"]
    for m in ("guarded","unguarded","immediate","root","base","pooled","rolling"):
        lines.append(f"| {LABELS[m]} | {avg(m,'ranked_candidates'):,.1f} | {avg(m,'candidate_score_rows'):,.0f} | {avg(m,'own_call_ns')/1e6:.2f} | {max(r['own_peak_state_bytes'] for r in by[m]):,} |")
    lines+=["",f"The original {runtime['workers']}-worker run took {runtime['wall_ns']/1e9:.2f} wall seconds and {runtime['user_cpu_seconds']+runtime['system_cpu_seconds']:.2f} combined CPU seconds. Maximum worker RSS was {runtime['peak_worker_rss_bytes']:,} bytes. Case archives occupy {total_case:,} bytes and their event ledgers {total_event:,} bytes. The known-law forecast is priced outside the deployment.",
            "", "[Every original phase and counter](results/phase_costs.csv.gz) · [Per-seed whole costs](results/seed_resources.csv) · [Detached search costs](results/detached_audit_work.csv.gz) · [Standalone timing](timing.json) · [Storage](results/storage.json)"]
    (HERE/"costs.md").write_text("\n".join(lines)+"\n")
    receipt=dict(status="PASS",paths=len(records),phase_rows=phase_count,detached_openings=len(audited),
        checked_sha256={p.name:sha(p) for p in (OUT/"controlled.json",OUT/"runtime.json",OUT/"seed_resources.csv",OUT/"phase_costs.csv.gz",OUT/"storage.json",OUT/"detached_audit_work.csv.gz",HERE/"costs.md")})
    (OUT/"resource_verification.json").write_text(json.dumps(receipt,indent=2)+"\n")


if __name__=="__main__":
    main()
