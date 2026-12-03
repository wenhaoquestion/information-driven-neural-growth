# HB04 independent formal delta review

Snapshot: 2026-10-13 05:46:04 UTC. Bounded read-only review of the eight proposed closures after accepted `integrated_188_525_20261013T0511Z`; no Lean build, training, formal-source edits, or messages to worker conversations. Exact inspected file hashes, source anchors, counts and raw comparison evidence are in `HB04_FORMAL_DELTA_AUDIT.json`.

## Decision

The new actual mathematical constructions are substantially stronger and their strict/type/axiom evidence is consistent. Seven new complete conclusion closures are supported at the staged-source level. B1's Adam/CE/block conclusions are also supported, but **B1 must not yet receive unqualified full-original-record credit**: its frozen registered statement contains an expressly unproved SGD spectral-maximizer comparison.

Observed canonical registry counts are 188 records, 25 `kernel_checked_faithful`, 1 checked refutation and 162 unfinished; these are the owner's current labels, not an independently accepted 25-full-statement result. My conservative conclusion-level coverage is the accepted 17 plus 7 supported staged closures, with B1 scoped/partial until the issue below closes. Fresh replay and the next immutable integration checkpoint remain separate pending gates.

## Material source-coverage defect: B1

`F09-round4-B1` has statement SHA-256 `3f8f1ac0716f10e8c766d335ee8acd22b585e6d82578253e892405e325d20f64`. Its original frozen statement at `theory_line_20261011/round4/FORMALIZATION_INTERFACE.md:139–183`, file SHA-256 `c522029ddf669f9d84c56838db912bd231ef0bafa111688f465ead8ae55ac773`, includes:

> The source's unclipped SGD comparison yields ||Mv||²_2, whose fixed-outgoing-norm maximizer is a top right singular direction; that is a different criterion.

The registered fidelity findings explicitly say this maximizer “is not proved here,” is separately staged as `SRC-R04-B1-sgd-spectral-comparison`, and that completion credit excludes comparison paragraphs. That conflicts with `kernel_checked_faithful` plus the completion scope's “Exact registered statement in the frozen canonical source.” The actual source hash and statement were checked; this is not a stale-source mismatch.

Action: prove and audit the missing variational singular-value result, or explicitly version/split the registered source obligation and retain the unproved comparison in the canonical denominator. A split can correctly describe scoped progress; it cannot satisfy the user's request to verify every mathematical derivation or erase this obligation. No defect was found in the Adam formulas themselves.

## Supported mathematical scope

| Source claim | Evidence and limits of independent review |
|---|---|
| `F01-main-lem-asymptotics` | `RareSourceAsymptotics` derives all six actual rare-source cost limits and baseline `o(w)`. Near/far/triple mass scaling and eventual domains are proved and substituted into entropy bounds; the final family limit does not assume its desired asymptotics. |
| `F09-round4-C2` | `DuplicationConjugacy` independently iterates actual minibatch mean-CE gradients in original and expanded state spaces. Input moments/epsilon, output parameters/rates, weighted clipping, local ages and bias state have the specified transformations. The inductive state equality implies logits, probabilities, CE and shared prediction-rule equality. Positive epsilon is explicit; zero-epsilon extension requires and propagates positive updated denominators. |
| `F09-round4-C3` | `OrdinaryDuplicationWitness` runs ordinary Adam and ordinary clipping on both actual initialized networks. Raw gradients, nonzero coordinates, inactive clipping and positive zero-epsilon denominators are derived. The exact logit gap is `±eta*tanh(1+2*eta)`, with strict probability/CE departure. The finite-epsilon incoming-coordinate obstruction is a separate supporting result. |
| `F09-round4-B1` (scoped) | `BirthStep`/`FrozenBirthLoss` use actual `softmax−label` residuals, augmented finite inputs, zero incoming newborn parameters/moments/local age, nonempty batch, actual full-gradient norm-floor clipping, and arbitrary fixed old-logit arrays. Fresh Adam gives `g/(abs(g)+epsilon/alpha)`, outgoing first update is zero, exact frozen-path CE derivative is the summed score, and support-count/L1 bounds and epsilon limit are proved. This does not imply full simultaneous inherited-state loss descent. The SGD maximizer is still missing, as above. |
| `F01-main-thm-mass-bound` | `SourceMassCorollaries` derives the historical weaker `10(2+log(1/gamma))` two/three-level bounds from the already accepted stronger source-mass theorem, including zero optimum. This alternative proof closes the conclusion, not all historical Hellinger/Taylor/hierarchy proof paragraphs. |
| `F01-main-prop-pareto` | `RareSourcePareto` derives eventual cost ordering from the actual limits, establishes flat optima using complete finite partition enumeration, proves every actual hierarchy dominates one of the two vectors, and exhibits both attainable vectors. No abstract unattached two-point optimization substitutes for the hierarchy model. |
| `F01-main-prop-randomized` | `RareSourceMixtures` quantifies over normalized nonnegative laws on the actual finite hierarchy space, proves a supporting-line lower bound for every law, constructs an attaining two-hierarchy law, and derives the stated `sqrt(L)/(4 sqrt(log 2))` equivalent. The objective is `max` of expected level ratios, not expectation of the per-hierarchy maximum or a claim about arbitrary stochastic encoders. |
| `F09-round4-B2` | `SoftmaxCurvature` and `FrozenBirthRemainder` derive actual softmax directional variance, its range bound, the tanh second-derivative upper bound, actual composed CE derivatives, scalar Taylor remainder and batch Cauchy bound. The final theorem has exactly the frozen-old-logit loss, `A_X[D²/4+4D/(3 sqrt(3))]`, and B1 score. Constant class direction/H=0 is allowed. An alternative scalar proof avoids requiring a matrix-norm proof; historical matrix-norm and sharp-supremum-attainment derivations remain separate obligations. |

## Technical evidence and integration boundary

- 42 modules / 734 declarations are in the current integrated strict audit `round4/audits/integrated_20261013T053700Z`; the delta is 11 modules / 209 declarations. All 11 new modules are imported by `VerifyAll`.
- All 47 integrated command receipts exit zero. Actual compiler-exported types and actual transitive axiom reports are compared against all 734 metadata entries; source hashes match, and only `propext`, `Classical.choice`, `Quot.sound` occur. This consistency check does not re-review the baseline 525 semantics.
- All inspected frozen source/proof anchors match their registered hashes. Per-module fidelity reviews and strict receipts are included in the exact-byte audit list.
- At this snapshot, `technical/kernel_replay.json` still reports the earlier successful 05:01:42–05:10:16 replay, with 32 source entries and the 525-declaration audit path. It does **not** cover the new 11 modules. The new replay log exists but is still empty. No post-0511 immutable integrated proof checkpoint had been observed; the newer paper checkpoint is not a proof checkpoint.
- Pending next integration: require successful fresh replay bound to the 42-module entry point, frozen manifest verification including command logs and replay receipt, and correction of the B1 full-source coverage discrepancy. Do not reuse the old replay as evidence for the staged 734.

Full semantic inventory, remaining original proof paragraphs, mathematical-to-code correspondence and autonomous-growth empirical success are still open. Auxiliary declaration totals and these local closures do not discharge those requirements.

## Final replay update — 05:48 UTC

After the snapshot, fresh same-kernel replay completed successfully at 05:46:18 UTC (started 05:39:06). I verified its receipt and all 43 source hashes against the actual inspected entry point/modules: no mismatches, source unchanged, all 11 new modules included. The exact receipt/log hashes and source map are now recorded under `final_replay_verified` in the JSON. No new immutable integrated proof checkpoint was present at 05:48:09. Thus the replay gate is now passed for the staged 734; checkpoint packaging and B1 complete-source coverage remain pending. This supersedes the earlier pending-replay observation without rewriting that observation as if it had already passed.
