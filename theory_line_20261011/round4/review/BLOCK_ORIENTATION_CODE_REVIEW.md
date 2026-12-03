# Block-orientation diagnostic: independent pre-execution code review

Decision: **PASS for one execution of the frozen 64-record protocol.** This is static source and accounting review, not a numerical result. The reviewer did not import/run the diagnostic, perform Adam updates, open pilot outcomes, or access test data. AST parsing and independent integer evaluation of the storage formula were the only computations. Active control and absent STOP were checked before work batches.

## Reviewed identities

Paths are relative to `theory_line_20261011/round4/`, except the inherited controller.

| File | SHA-256 |
| --- | --- |
| `BLOCK_ORIENTATION_PROTOCOL.md` | `e07ffc093fa29773a9a17f34190dc49539312b9f8400136d290a28d29db05636` |
| `research/BLOCK_ORIENTATION_ASSESSMENT.md` | `bca8598d4277c1a8db5bb063111a7509de8cd1707376f475716e300def1f9d73` |
| `review/BLOCK_ORIENTATION_MATH_REVIEW.md` | `f8a57e30d5ba44ee7800753eca66006b0168fb9f50cec07c195f80b12e8636a2` |
| `code/block_orientation_diagnostic.py` — accepted version | `65936941d596f98ac764e869009268e1bac553681893769eac8a57df75997511` |
| `code/duplicate_control_diagnostic.py` — imported helper | `1a3d995981bde322fab462b96176bf22ca883ffc68bfca3b30d07e7a4ca4e31d` |
| `results/duplication/summary.json` — prior input hash manifest | `a2437cc9cfe5be0dcfcccb00540b5590f6507dcf745f8710d48406cacacf455f` |
| `theory_line_20261011/round3/reference/code/controller.py` | `d84189630bfe0f88a9a330262f14d4ecb9bc04f3a54c91d06fb53dad14fe29fe` |

The first inspected script was `e25da5ebf5fe24cfcdc8a21c1ae456901b579342b3c74f5fcb2a23995159e9ac`. Before execution, the author explicitly named preprocessing/scaling among unmetered costs, increased the journal/metadata allowance, and made failure JSON safe for nonfinite residuals. The accepted hash above includes these preservation/accounting changes. No scientific loop or formula was changed.

## Source and mathematical fidelity

The loops fix two exposed tasks, events 1 and 8, widths 4 and 8, exactly source and Hadamard orientations, clip thresholds 5 and .02, and small/inherited rates. This yields 64 distinct records and 32 pairs, checked against the predeclared record-key set. There is no rotation search, sign selection, restart, outcome-based width truncation, or extra birth-only arm. Production proposals are actually called on each prescribed minibatch; their singular values, scale, inherited proposal ledger and requested output shape are retained. Both tasks have ten classes. The source call includes the computed/discarded random QR and is not represented as reconstruction of a historical full-data proposal.

Fit indices use exactly `SeedSequence([20261012, task_index, event, 101])`, 256 fit rows without replacement, and the first 512 structure rows. Inputs are checked against the prior exposed-data/state manifest; reference sources are checked against their own frozen manifest. No new-task or test path is present in the diagnostic's data flow. Shared before-state references remain unmodified: every Adam state is a distinct deepcopy, and the inherited Adam does not mutate its supplied gradient arrays.

The outgoing comparison is `O` versus `Q.T @ O`. Checks include Hadamard orthogonality, common-scale row Gram matrices, output projector equality, initial logits on both batches, and actual incoming gradient relation. Crucially, `M_augmented` and the stacked incoming gradient include the hidden-bias row. The complete raw-gradient norm includes inherited coordinates and newborn coordinates. New outgoing gradients are checked to vanish; newborn parameter/moment/age initialization is checked.

For each positive clipping multiplier alpha, the script computes `psi = G / (abs(G) + 1e-8/alpha)` and `F = sum(G*psi)`, matching the exact fresh-state Adam formula at finite epsilon. It invokes the inherited full Adam update and checks new incoming updates/moments/second moments/ages, zero outgoing update/moments, outgoing age, and global step. The paired comparison checks **all** inherited p/m/v/age entries, including output bias c, plus identifiers and metadata. Thus its old-state cancellation check is not restricted to weights or to a frozen-old surrogate.

The sign convention is consistent: paired slopes and losses are Hadamard minus source, so predicted full-slope difference is `-(F_H-F_S)`, and negative differences prefer Hadamard. Individual full slopes include inherited motion. Those slopes are numerically obtained from `gradient · (after-before) / eta`; finite precision therefore remains part of the recorded tolerance check. They are not treated as symbolic proofs. Small-rate observed slope differences are recorded descriptively, with no added acceptance threshold. Actual-rate fit and structure differences, exact ties, reversals, and clipping flags are retained for every pair. A structure reversal is only a comparison against the training-score ordering, not a violation of a structure-loss theorem.

## Accounting, preservation and storage

The declared proxy charges eight actual inherited proposals, twenty full gradient calls (four original plus sixteen grown), sixty-four inherited Adam calls, sixteen grows and sixty-four deepcopies. Separate forwards/loss calls, augmented and rotated matrix products, full external norms, score arithmetic, comparisons and enumerated array construction are charged as they occur. The inherited proposal proxy is checked against the source ledger and supplemented for residual/scaling/output arithmetic. State-copy charges use the inherited proxy and verify the grown byte-size formula. No saved shared reference is falsely counted as another deepcopy.

The complete train-array preprocessing/scaling, RNG, hashes, input loading, Python/report work, serialization/compression and filesystem overhead are explicitly unmetered. Consequently `total_declared_work` is an arithmetic/copy model subtotal, not total hardware work or an efficiency result. Precharges are journaled before the corresponding numerical operation; on failure these are attempted-operation reservations, not exact measured completed FLOPs. The report names this convention.

The per-case saved-array count matches the shape estimate: one original state, two born states and eight after states; original/two born full gradients; before logits; nine fit/structure loss-vector pairs; the augmented matrix and 29 augmented block-sized matrices; bases/Grams/projectors/Q; and source indices. Each case has a 128 KiB archive-header allowance. With the final 1 MiB journal/metadata allowance, independent integer recomputation gives **6,703,648 bytes final estimate** and **7,949,368 bytes estimated peak** including one temporary NPZ replacement, below **8,388,608 bytes**. This is the protocol's declared pre-run estimate; serialization metadata padding is an estimate, not a proof for arbitrary library versions. Repeated checkpoint writes contribute I/O/time, which are explicitly unmetered, while at most one replacement is in flight in this serial implementation.

Single-thread environment settings precede NumPy import. Active/STOP checks precede each source state and each update; a real 120-second process timer bounds the run. The exclusive output-directory creation refuses reruns over completed or failed evidence. An exception stops the timer, retains the current arrays/tables and partial ledger, records any serialization failure, and writes nonfinite-safe failure JSON. A forced termination can leave a partial directory/journal; the same exclusive-directory rule prevents silent overwrite. No claim of power-loss durability or automatic reconstruction is made.

No code-level blocker remains within the prescribed one-step source-check scope. Actual results, hashes and measured storage/time remain to be inspected after the root's single execution; this pass makes no claim that any numerical assertion has already passed or that either orientation improves the pilot.
