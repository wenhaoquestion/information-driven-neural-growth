# Prospective experiment protocol and implementation review

Task R04-T01, local date2026-10-12. **Decision at this snapshot: changes required; no training or unseen-test clearance is issued.** This is a read-only source/metadata review of an implementation under preparation. The core numerical kernel follows the intended prospective design, but budget, failure-accounting and cross-stage provenance conditions in the initial orchestrator are not yet implemented faithfully.

No new study code was executed, no model was trained, and no `sat.tst` bytes or held-out arrays were opened. Only protocol, source, split metadata and file-name/access-record metadata were inspected. No evaluation-lock or test-access record existed at the metadata scan. Shared CONTROL was active and STOP absent at review checkpoints.

## Exact snapshots

| File | Initial reviewed SHA-256 | Later observed SHA-256 |
|---|---|---|
| `experiment_line_20261011/round4/PROTOCOL.md` | `d3f352d21290ba3c5d8ba78551602493d1f0231c0d58cd593bfe2eb54b0928e7` | `cb5594b4ac60cc6f38d96e6861a1af06fd15107197a61a2adb93c99a705bfac7` |
| `experiment_line_20261011/round4/code/kernel.py` | `1a5c5f6292fa3277164a88375d03cc7d2522d3a17601f5e208f4f0486e3535d6` | `faf8f85da328e17bcc53d729be13e7b4e36c0943e0bba6d009242a8bf15045fd` |
| `experiment_line_20261011/round4/code/study.py` | `3e0e65260838fab769a8b301f9c72d4e7ca7bb0d4f72c73cfa7858b050ae5fa8` | Same at the later checkpoint |
| `experiment_line_20261011/round4/configs/satellite_split.json` | `181c14c40cb0da915fbc5328a9b8a7b080530261aeb943b77703e3a4de295160` | Not subsequently reread |

The initial full source was read. The later kernel/protocol deltas relevant to the reported issues were inspected; no blanket approval of subsequent peer edits is implied. This document must not be installed as a `cleared` receipt.

## Material corrections required before training clearance

### B1. Hard work caps are checked after spending the next full trial

In the initial `study.py`, `trial` line75 checks only `all_work()<TOTAL_CAP`, runs all120epochs without a remaining-budget argument, and checks the total again at line89. `execute` checks its stage cap only after appending the completed trial at line104. Thus an arbitrarily small remaining budget can launch a full trial and exceed a purported hard ceiling. Failure after the overspend does not make the bound true. Selection work at `finish` also needs the same accounting boundary. The stage/overall ceilings in the protocol are material design commitments.

Acceptable cheap repairs: reserve a *proved conservative complete-trial upper proxy* before launch, including initialization, all width48 branches, fallback ranking, gate/checkpoint copies/evaluations, outer-dev evaluation and fixed selection overhead; or use a budget-aware ledger that checks before every chargeable operation and records a durable incomplete trial. An empirical average-cost estimate is not an upper bound. If the reservation does not fit, mark the stage/study incomplete without changing the prospective menu, replacing a seed or selecting a cheaper survivor after outcomes. Return unused reservation to the accounting pool, charging actual successful work plus the declared failure treatment. Enforce total and stage budgets with the same ledger semantics.

### B2. Failed work and failed-trial disposition are not preserved

The initial `k.run` owns a local ledger and only returns it on success. If a numerical error, timeout, STOP, serialization exception or process failure interrupts `trial`, the top-level handler writes only exception/traceback. `all_work` sums complete `*/*_s*.json` files and selection completions, omitting those failed computations. `finish` always writes `failures:[]`. A rerun can then restart the same missing trial and produce a successful completion without preserving its failed spent work or blocking the complete-case primary claim, contrary to the protocol.

Persist a trial intent and immutable completion/failure records with the stage/request/seed/signature, elapsed time, spent ledger or explicit conservative reservation charge, and whatever safe checkpoint is available. Interrupted work is not zero. Distinguish operational interruption from a numerical failure while preserving both. Prevent automatic replacement/retry of a numerically failed seed and make the final lock reject a study with unresolved failure/incomplete dispositions. A complete-case primary claim cannot silently omit failures; a resumed operational attempt must retain accumulated cost and the original scientific request. Unknown work may be reported as unknown or conservatively reserved, never silently dropped.

### B3. A new signature can be attached to old completed stages

`begin` validates an existing `freeze.json` only when that stage is entered. `tuning_dynamic` skips any completed stage merely by file existence, selections read earlier summary files without signature validation, and `freeze` lines159–163 checks only completion-file existence before hashing all current files under the **current** signature. Therefore a reviewed source/protocol amendment between stages can produce a mixed study whose earlier completed trials were executed under a different signature. Hashing their bytes at the end certifies storage integrity, not common source provenance.

Before consuming, skipping, selecting from or locking a completed stage, validate its recorded signature against the exact accepted study signature (or a specifically reviewed versioned amendment map). Check required request/seed sets, successful trial status, source/config metadata, file hashes, failure disposition and budgets. The final evaluation lock must enforce these validations over every dependency, not infer completion from a filename. Preserve the original stages if incompatible changes require a new experiment; do not silently relabel them.

## Source fidelity that already checks out

- **Data roles:** `kernel.run` receives only fit/gate arrays. Growth SVD and cached ablation ranking use fit rows; candidate decisions and epoch checkpoints use gate rows. `study.trial` evaluates only the selected model on outer-dev. The sole test decoder is inside `evaluate` after signature, clearance and model-file lock checks. Train labels map `[1,2,3,4,5,7]` to six classes. Split metadata has disjoint lists of sizes3102/662/671, 36 means and positive SDs. This source read did not independently recompute the fit-only statistics from raw training data; that is a remaining finite provenance check, not a held-out-data action.
- **Absolute schedule:** each period creates streams for absolute epochs `begin..begin+4`; ordinary epochs use the first three, candidate epoch1 uses `begin+3`, candidate epoch2 uses `begin+4`. Both branches and continuation use the corresponding fixed120 cosine rate. Fixed training uses the same stream/rate function. No refit schedule is restarted and selected earlier checkpoints do not refund the120epoch tail.
- **Checkpoint state:** epochs0,5,...120 save W,b,V,c, first/second moments, every coordinate age, IDs, births, nextID and global step. Strict `ce<best_ce` preserves the earliest exact tie. `load_checkpoint` restores all fields and validates the full-state digest. Returned width is the gate-selected width, and terminal width/state remain separately reported.
- **q1 semantics:** all candidates receive the first refit epoch. Structural candidates rank by midpoint CE+0.001width, then width and original order; continuation always survives. Only continuation plus the leading structural candidate receives the second epoch. Final `legacy.select_candidate` applies strict growth gain `>.002+.5SE` and weak deletion increase `<=.002`, then the same score/width/order policy. The screen does not incorrectly treat midpoint eligibility as final eligibility. Dropped candidates are not executed as uncharged shadows.
- **Class cap:** sorted positive deduplicated `min(nominal,C-1,headroom)` gives4/5 away from the cap, and assertions check actual outgoing/model dimensions. This is a disclosed prospective algorithm adaptation.
- **Conditional-width controls:** dynamic gate-selected widths determine the exact extra tuning requests. Existing grid widths reuse identical tuning evidence. Every missing width receives all six LR/schedule pairs and both tuning seeds. Evaluation fixed requests deduplicate exact(seed,width,LR,schedule) identities, retaining alias and width-supplier records. Scratch does not borrow dynamic parameters or optimizer state.
- **Selection:** outer-dev chooses configuration at each width, with explicit LR/schedule tie rules. Grid-best and compact-within0.005 use only designated grid widths even when extra conditional widths have subsequently been tuned. Fixed16 uses its own configuration. No comparator is selected by official-test outcomes.

## Additional issues and their current resolution

**Branch-memory references — initial defect, later source repair observed.** In the first kernel, `ranking` retained all candidate-state dictionaries after `del alternatives, rows, chosen, candidate`, and the final `row` variable also retained a state. Those arrays survived into next event while new branches were built, contradicting the release comment and undercounting `peak_branch_state_bytes`. The later kernel explicitly deletes `ranking,row` in the screened branch, resolving this particular lingering-reference defect. A final freeze review should retain that change and confirm the branch-memory measure is described as model-state arrays, not total RSS/working memory. The later source also includes the two scalar-state entries in structure-copy charges.

**Primary cost estimator — wording ambiguity repaired, implementation still to bind.** The initial protocol said “mean conditional fitting-work ratio”; the later protocol explicitly says **ratio of mean** conditional fitting work. This resolves mean-of-ratios versus ratio-of-means ambiguity. However, the initial evaluator assigns `fit_work=segment_work`, which includes outer-dev evaluation. State explicitly whether that is the intended complete fitting/selection cost or expose both kernel fitting cost and outer-dev scoring. Freeze the analysis formula, seed pairing, t7 interval and exact0.005/0.85/1.15 decision logic before held-out access. No primary-analysis implementation or Brier/ECE/error-conditioned summary module was present in the two source files inspected; model evaluation code alone does not complete that analysis contract.

**Rank wording.** `rank(R^T X)<=C-1` is correct. At full rank5, the omitted sixth left singular vector is the common-logit direction. If empirical rank is lower, a five-vector prefix can still include nullspace vectors with common-shift components. The code properly avoids a data-dependent singular-value threshold, but the prose must not guarantee that all retained birth directions are nonnull or initially learning. This is a scope clarification, not a request to change the frozen4/5 menu.

**Gate access and inference scope.** Shared row access and checkpoint grid improve comparability, but q1/full candidate procedures have different adaptive gate query counts. The protocol correctly discloses them. The primary eight-seed interval is conditional on one split/test and a width supplied by screened; it cannot independently identify a causal capacity effect, establish general task superiority or make supplied-width scratch free of discovery cost. The secondary CE/accuracy/probability diagnostics are descriptive and must not become alternative success tests after outcomes.

## Exact clearance queue

1. Repair B1–B3, retain immutable pre-amendment protocol/code snapshots and failure records, and publish exact candidate-final hashes.
2. Inspect the actual reservation/budget formula and failure paths, including selection work and interruption behavior; verify source changes do not create uncharged retry paths.
3. Validate completed-stage compatibility, exact request/seed sets, model/checkpoint hashes, no-failure complete-case condition, and final lock rejection for stale signatures.
4. Recheck full-state restore, absolute candidate schedules and released branch references on the final source. Bounded synthetic/training-side smoke may provide implementation evidence; no test decoding is necessary.
5. Bind the precise primary cost formula and prospective analysis code/config to the lock; keep all secondary aliases, failures and unknown overhead visible.
6. Independently verify training-only split/preprocessing generation against the saved metadata. Then issue a new explicit hash-bound decision if requested. This draft is a changes-required review and supplies **no** authority to open the official test or begin the new training study.
