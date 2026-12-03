# Shared-history cost: pre-outcome interpretation

Task: PREDEV-COST-INTERPRETATION-01 • 2026-10-15  
**Disposition: narrow reporting clarification; no new blocker or criterion change.** Both global gates remain unmet.

## Finding

**Yes: shared retained history creates a concrete execution-order dependence in per-arm operational accounting.** Later stages revalidate evidence from earlier arms; shared objects can be charged as newly retained bytes only to their first writer. A stage's measured wall time or storage increment therefore describes its position in that run, not an isolated algorithm cost.

The fundamental proxy/overhead distinction is already explicit in the frozen contract, and cumulative historical reads are already disclosed in the accepted payload review. The addition here is only the consequence for **per-arm attribution**. No timing magnitude, speed ranking or real-data result is inferred.

## Exact source mechanism

“R3” below denotes `experiment_line_20261011/round4/adapter_io_v3_r3/`. All 16 input hashes and sizes are bound in [PREDEV_COST_INTERPRETATION.json](PREDEV_COST_INTERPRETATION.json); the four core source hashes agreed at first read and closure:

| File | SHA-256 |
| --- | --- |
| engine.py | `4d5efad0cac77638d7e8fd3c00646f9d62790301b5e33bb2b29c18a3936ddf1b` |
| durability.py | `d5e5d14139e53dc32de7fafd16eb3746add6957dcc8fd9f3d0e9b4168f9d8fb6` |
| object_pool.py | `c4eb2e0739921bd9c1c015ca667f81448557b233c9582a3d944909d8492ab7d1` |
| costs.py | `9d9937ad65040445759157437625d884444642223420253ca3df269ecae342b3` |

**Shared root:** each Fitter receives the same Journal; scratch loads its candidate's completed selected width there. Cohort certification requires all enrolled arms in that Journal. Utilities load the candidate/scratch terminals there and conclude with the same root's completion. The pool is rooted at `journal.root/objects`. [engine.py](../../../experiment_line_20261011/round4/adapter_io_v3_r3/engine.py), lines 28–42, 88–101, 369–399, 406–432; [durability.py](../../../experiment_line_20261011/round4/adapter_io_v3_r3/durability.py), lines 218–266.

**History-dependent work:** lock entry scans the current root's directories and file sizes. Each numerical call then performs full entry validation: previous call records, snapshot/receipt bytes, stages and the object pool. The pool rereads its full admission log and pack and verifies admitted content. Within-operation tail validation can reuse that entry's prefix; the next public operation performs fresh entry validation again. Standalone guards, loads, stages and completion add further boundaries. Thus later calls include work caused by earlier arms. [durability.py](../../../experiment_line_20261011/round4/adapter_io_v3_r3/durability.py), lines 348–378, 429–452, 618–714, 936–945, 997–1007; [object_pool.py](../../../experiment_line_20261011/round4/adapter_io_v3_r3/object_pool.py), lines 591–648.

**Order constraints:** candidate must precede its matched scratch. The API does not itself impose candidate-versus-screened order. Certification retains the caller's `fit_names` order; utility iteration follows its candidate/scratch subsequence. The scientific protocol fixes seed order. These are source constraints, not evidence that a particular development schedule has run. R3 remains synthetic-only and separately lists scientific orchestration/admission obligations. [engine.py](../../../experiment_line_20261011/round4/adapter_io_v3_r3/engine.py), lines 93–96, 393–398, 415–428; [synthetic.py](../../../experiment_line_20261011/round4/adapter_io_v3_r3/synthetic.py), lines 7, 31–36; [evidence.py](../../../experiment_line_20261011/round4/adapter_io_v3_r3/evidence.py), lines 509–517.

This establishes additional history-dependent work, not a monotone wall-time ranking: numerical workloads, OS caching and payload differences also affect elapsed time.

## Storage and measurement qualifications

Content-addressed reuse is root-wide. The first occurrence appends an object's bytes; equal later occurrences reuse it, while snapshot reference metadata remains. Registry rewrites also incur writes beyond final retained size. Consequently, both root size after a stage and marginal new bytes have schedule-dependent attribution. For an identical complete set of outputs, however, the **final raw pack is the union of distinct contents and need not change with order**. Do not generalize marginal attribution into a claim that every final storage total must change. Model size, artifact bytes, transient logical peak, RAM and filesystem allocation remain separate quantities. [object_pool.py](../../../experiment_line_20261011/round4/adapter_io_v3_r3/object_pool.py), lines 719–739, 768–812; [durability.py](../../../experiment_line_20261011/round4/adapter_io_v3_r3/durability.py), lines 429–461, 1048–1057.

Existing `io_call_delta_through_before_receipt` is also incomplete as a whole-run measure: its baseline follows the lock-entry scan, and its endpoint precedes its own receipt/close/exit validation. Separate stage/load/guard/completion operations lie outside those call deltas. Validation and serialization timers are component intervals, not full wall time; a separately opened audit Journal has its own counters. Aggregate `observed_io` read/write/hash fields already include the corresponding pool counters, so adding `pool_*` again double counts. [durability.py](../../../experiment_line_20261011/round4/adapter_io_v3_r3/durability.py), lines 348–367, 530–536, 568–590, 618–731, 1004–1007, 1091–1104, 1158–1174.

## What is already handled

- The [cost contract](../../../experiment_line_20261011/round4/cost_contract/CONTRACT_v1.md), lines 50–52 and 87–99, already separates declared fitting work from hardware time, logging, hashing, auditing and prior research. The [development protocol](../../../experiment_line_20261011/round4/cost_contract/DEVELOPMENT_PROTOCOL_v1.md), lines 20–26 and 38, already defines the 1.15 **ratio of cohort mean complete-fitting proxies**, matched-width scratch and candidate-plus-scratch discovery accounting.
- The adopted [HB10 policy](HB10_E05_OUTCOME_POLICY_v1_EN.md), line 31, already recognizes cumulative historical reads and nonzero I/O for zero-proxy terminal records.
- The accepted [payload scope](../../../theory_line_20261011/round4/adapter_payload_bounds/v2/FAILURE_AND_READ_SCOPE.md), lines 18–24, and [RESUME03 intake](RESUME03_PAYLOAD_V2_INTAKE.md), lines 40–48, already exclude a total-I/O/wall-time guarantee and automatic transfer of tiny successful-path byte bounds to a later complete R3 package.

No new unpriced learner operation was found. I found no explicit order-independent allocation rule for shared per-arm wall/storage costs in these inspected sources; none is needed for the frozen proxy decision.

## Narrow rule for prospective reporting

| Quantity | Interpretation |
| --- | --- |
| Fitting proxy | Apply the frozen 1.15 criterion and other thresholds unchanged. The fixed-width-16 operational cap is not automatically the actual returned-width scratch comparison. |
| Complete learner + utility + audit runtime | Retain complete observed invocation costs and component boundaries, including shared verification, supervision and auditing. Component counters alone do not reconstruct this total. |
| Per-arm elapsed time / incremental bytes | Label as conditional on actual stage order, existing root history and observation boundaries. Do not present as an isolated causal speed/storage comparison; missing observations remain unavailable. |
| Prior engineering / research | Retain separately, including failed attempts and unknown unmetered effort. Do not make it free, assign it silently to the last arm, or double-count contained reservations. |

Every complete failure-free cohort still triggers the prescribed all-unit utilities even if feasibility fails; interrupted cohorts retain charges without complete-case primary claims. This is the existing [R1 addendum](../../../experiment_line_20261011/round4/cost_contract/revisions/r1/DEVELOPMENT_PROTOCOL_ADDENDUM_R1.md), lines 7–11.

**No new blocking ambiguity:** this review neither changes nor delays admitted engineering, adds an arm, reorders runs, weakens guards, or imposes a post-outcome runtime threshold. Existing future full-cohort admission obligations stay with their owners. A proxy pass and slow audited execution can both be reported accurately; unsupported standalone speed claims should simply be withheld.

CONTROL was active and STOP/STOP.json absent at the 07:37:43 UTC binding. Work was source reading, hashing and report writing only: no target imports, model/data runs, tests, numerical scripts, compiler, owner edits or peer messages.

