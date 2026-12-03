# HB08 immutable formal checkpoint intake

Reviewed snapshot: 2026-10-13 07:38:41 UTC. Reviewer: `/root/hb06_formal_delta`. Authorization and active control were read; STOP was absent. Read/hash/source inspection only: no compiler, kernel replay, numeric tests, owner edit, or worker message.

## Accepted checkpoint

**ACCEPT** `formal_verification_20261011/round4/checkpoints/integrated_224_993_R04_F05_20261013T073131Z/MANIFEST.json`.

Manifest SHA-256: `743bc925a9c6ac514613115e5609bfc267ed9f7212c17dce1eff438b87545360`.

All **745 bound files**, totaling **120,500,062 bytes**, match their recorded sizes and hashes. Paths are unique and remain within the checkpoint. The accepted counts are:

| Scope | Count |
|---|---:|
| Registered source records | 224 |
| Fully verified original records | 30 |
| Checked original refutations | 1 |
| Unfinished original records | 193 |
| Checked auxiliary declarations | 993 |
| Stable modules | 59 |

These are source-status and evidence counts, not a coverage percentage. The semantic denominator remains incomplete, and neither the full-project verification gate nor the empirical research gate is met.

## New replay closes the HB07 pending condition

The retained command is `lake env leanchecker --fresh VerifyAll`, started **07:17:43.807989 UTC** and completed **07:25:26.191967 UTC**, with **exit code 0**, elapsed **462.383565 seconds**, and `source_unchanged: true`.

All **60 replay-bound source hashes**—59 modules plus `VerifyAll`—match the checkpoint and exactly match the frozen module scope. The captured driver completion output agrees with the replay JSON. The replay log is empty, which is not used as proof of success; acceptance rests on the explicit matching completed-process receipts and exact source bindings. This is a fresh replay by the same pinned Lean kernel, not an independently implemented proof checker.

The earlier independent HB07 intake already inspected every actual exported type/axiom and all 64 unified command receipts. Here, **131 relevant frozen evidence files** were matched byte-for-byte against that reviewed snapshot before reusing its 59-module / 993-declaration / 993-dependency / 64-command conclusion. No expensive build or replay was repeated.

## Exactly seven original-parent promotions

The immutable registry adds exactly these seven full originals to the accepted 23, with none lost:

1. `F01-main-lem-stoch-lower` — actual arbitrary-channel stochastic converse.
2. `F01-main-prop-stoch-upper` — matching stochastic construction.
3. `F01-main-thm-main` — complete rare-source main theorem.
4. `F01-sharp-source-mass-cor-sharp-mass-order` — worst-case source-mass envelope order.
5. `F01-main-prop-recourse` — exact reassignment cost and connection of actual flat optima.
6. `F09-round4-O1` — ordinary moving-old first-step orientation comparison.
7. `F09-round4-O2` — actual fixed-old block Hessian/Taylor result, including exact tanh sharpness.

Each immutable registry declaration group equals its independently reviewed completion group, every member appears in the current verified export, and each completion scope retains the registered statement and original source hash. Full-statement/model-bridge fidelity is supported by the prior HB05/HB06/HB07 delta audits. This integration therefore closes the previously staged seven original conclusions; it does not infer completion from the 259 extra helper declarations.

All **224 prebuild original statements, statement hashes, and canonical source identities** are preserved. All **30 full-parent source inputs** are retained in the checkpoint with exact source-file hashes. The fixed-theta stochastic derivation remains source-route coverage of its existing parent, rather than another parent completion.

## B2 amendment and incomplete parents

The B2 metadata correction is valid and bounded. Its original statement, identity, partial status and partial declaration list are unchanged. Completion mappings/groups and the refutation mappings are also unchanged by the amendment.

Its blocker now correctly recognizes that the actual tanh second-derivative supremum and finite attainment are proved. All six referenced `TanhSharpness` declarations are in the verified export. It still explicitly requires B2's arbitrary-outgoing-vector rank-one Hessian formula and associated operator-norm assertions. B2 remains **partially formalized**.

B1 remains partially formalized, with the generic fixed-norm spectral maximizer missing. B3 and O3 remain unformalized original statements. Their unfinished witness sources and the small-source hierarchy draft are excluded from this frozen proof scope. No accidental parent upgrade was observed.

## Retention and live-state boundary

The prior 734 checkpoint's manifest remains unchanged. Its successful 329-file independent verification from HB07 is reused; this intake does not repeat that old batch. The new checkpoint retains the preservation receipt and exact inherited source identities.

The 163-page manuscript and PDF are byte-identical to the previously accepted versions:

- TeX: `5695176d8643b364da7dad881883e7ab17cf26a64b1dcd9165877c8bc4d3c8f4`.
- PDF: `8743ea93d57e313fdc2ae4176a26ea73ba21344ade660cad941db3d71dd48c48`.

No new paper compilation or visual-review credit is claimed. At the recorded live-state snapshot, the current canonical registry also matched this immutable checkpoint exactly; future live edits are outside this acceptance. The immutable checkpoint must remain unchanged.

Detailed comparisons, 745 file checks, replay fields, exact promotion checks and live-state observation are retained in `HB08_FORMAL_CHECKPOINT_INTAKE.json`.
