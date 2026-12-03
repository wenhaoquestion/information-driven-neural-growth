# HB02 — experimental stage and resource audit

Scope: independent, read-only review of completed R04 dynamic tuning, v3 clearance, retained audit provenance, and the prospective storage request. No training, checkpoint forward computation, or official-test access was performed by this reviewer. Observed on 2026-10-12 local time; fixed tuning was still running, so its counts below are only a snapshot.

## Decision

No blocking numerical-source, completed-stage hash, or cost-ledger mismatch found. Recommend approving the requested **2 GiB cumulative R04 storage ceiling**, retaining **1 GiB per stage**, original time/concurrency/work limits, and the fixed scientific cohort. This is a resource recommendation, not the coordinator's authorization and not technical clearance of an unreviewed implementation delta.

The request at `experiment_line_20261011/round4/resource_amendment_v4/REQUEST.md` hashes to `2bd4371a2a1efa74f3edde8dda34a94978a87f3285acd0f21daa11974bfa2e75`, matching the worker's message. Preserving candidate vectors and checkpoint evidence justifies storage growth; no additional model trials or outcome-dependent decision change is proposed. Retain the original completed v3 stages and bind them explicitly to their original signatures in the amended lineage. The proposed source/protocol changes require the already-requested independent theory review before adoption.

## Completed-stage evidence

`REVIEW_CLEARANCE.json` has SHA-256 `bad80ae10d79ec3291230250d65618c6bb453b7dda6efb10cca779f79a1b2210`. Its review hash and immutable manifest hash match the actual files. All six live numerical source hashes remain equal to that signature; all three completed dynamic stage freezes use precisely that signature.

| Stage | Trials | Charged training/search work | Batch seconds | Current stage bytes |
|---|---:|---:|---:|---:|
| tune_cached | 12 | 57,486,779,526 | 36.015 | 178,955,475 |
| tune_screened | 12 | 45,441,759,141 | 77.681 | 244,028,781 |
| tune_grow_only | 12 | 56,008,209,892 | 112.177 | 124,660,244 |
| Total | 36 | 158,936,748,559 | 225.873 | 547,644,500 |

Independently rehashed all **117 files** named by those three completion manifests: all match. Reconciled each of the 36 durable reservations to its matching request, seed and stem receipt; verified strictly positive actual work within its reserved bound, sequential stage/global work-before values, and equality of each receipt's category sum plus development evaluation to charged segment work. All receipts report the fixed 120-epoch terminal horizon and no test access. No failure/partial files were found in actual result stages.

The retained independent audit reports bind the same clearance and their respective unchanged completion hashes. Together they document **900 checkpoints** and **965,927,805 additional audit forward proxy units**, separately from training/search work. This reviewer inspected and reconciled those reports rather than repeating their numerical forward reconstruction. Their exact audit script hash `d7c5a1f12c2739b0d5a7c25cb04db5d0237cd9b70ee6727c313ffd7cb8f6dcfa` is preserved in `review/audit_study_v1.py`. The current `audit_study.py` adds unit-lineage checks; the earlier audits must continue to reference v1 rather than being relabeled as having run the new checks.

## Storage sufficiency and retained conditions

Measured round4 logical file bytes were approximately **584 MB** during review, including the then-incomplete fixed stage. Completed dynamic stage size is about **522.3 MiB**. Measured per-fit retained sizes, allowing for duplication of record JSON in stage summaries, average approximately 13.85 MiB cached, 18.89 MiB screened, 9.66 MiB grow-only, and 2.46 MiB for the first fixed fits. At those observed rates, the remaining 24 dynamic evaluation-seed fits, fixed tuning, conditional-width tuning and fixed evaluation fits plausibly bring the full study to the proposed **1.3–1.5 GiB** range. Thus 2 GiB is a reasonable bounded allowance; it is **not a proved worst-case serialization upper bound**.

Before launching a new stage, account for the full summary serialization and retained evidence. Preserve hard cumulative and per-stage guards and stop if a complete stage cannot fit; do not silently delete evidence or exceed the new ceiling. All tuning horizons, configurations, seeds, selection criteria, numerical kernel/analyzer, 1.5T training/search work ceiling and 30-minute stage limits must remain unchanged. Audits and serialization overhead should remain separately reported rather than hidden in uncharged training totals.

## Nonblocking status issue

`research/continuous_20261012/status/experiments.json` correctly reports the completed tuning and pending resource request. The worker-local `experiment_line_20261011/round4/STATUS.md` was stale and still stated that no training had occurred. Refresh that local summary when the owner next updates the checkpoint. This does not invalidate the immutable stage evidence.

The official test access log still records byte hashing/extraction only, and no evaluation output was present. This reviewer did not decode the test and cannot certify every operation of every process; test-unexposed status is supported by the retained records and stage flow inspected. Neither the overall research acceptance gate nor full formal coverage is met by these development-only results.
