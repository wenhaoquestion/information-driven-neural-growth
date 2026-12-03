# Round 3 independent adversarial review

2026-10-11. Reviewed `research/COUPLED_PROOF.md`, `PROTOCOL.md`, the preserved controller's gradient, Adam, resizing and eligibility routines, and Round 2's original initialized-state obstruction. All new files from this reviewer are confined to `round3/review/`. No experimental final-test file or test-metric artifact was read. This is an audit of mathematical validity and implementation applicability, not a priority claim.

## Preliminary verdict

R3-C0 through R3-C5 are mathematically valid with their stated hypotheses. The proofs preserve the actual clipped, all-parameter, local-age Adam dynamics and the paired empirical-SE growth gate. No information-theoretic impossibility is established for the complete executed-continuation interface. The useful operational question is still whether a justified, inexpensive interval can eliminate any branch after accounting for its own cost. An endpoint interval obtained from realized future residuals is a paid-shadow diagnostic; an interval obtained by substituting measured prefix curvature is a heuristic until the required bound is independently justified.

The coupling and loss-secant routes are substantive conditional alternatives to the previous independent-coordinate-motion bound. Neither permits reporting a certified compute saving merely because its algebra is sound or a retrospective interval happens to contain an endpoint.

## 1. Coupled Adam proof

I independently checked the first-moment convolution, the second-moment square-root bound, and the denominator decomposition. The vector representation of `sqrt(v_t)` contains a common initial component `sqrt(beta2^t v0)` and weighted signed gradient coordinates. Reverse triangle inequality yields exactly the proposed `B_t`, with the squared residuals inside its sum. Bias correction uses each candidate coordinate's actual initial local age `A`, not the global training step or the continuation coordinate's age. The retained-variance denominator floor is strictly positive because epsilon is positive, even when `v0=0`; the `Dtilde_t-b_t` bound may be negative and is safely combined by taking a maximum.

The triangle decomposition multiplies the denominator error by the surrogate first moment, as written. It does not need a bound on the true first moment. Equal initial candidate/surrogate parameters, moments and ages are essential. Rho zero gives zero trajectory error, however much both trajectories move. Those properties are correctly reflected in the statement.

The exact first residual is zero only if the anchor is the actual **clipped** candidate gradient on the first remaining batch, at the same midpoint state, and the surrogate uses it as its first update. In real arithmetic, `Clip(h1+(g1-h1))=g1`; in floating arithmetic subtraction/addition and re-clipping need not be bitwise identical. An implementation seeking exact anchor agreement should explicitly use the stored `g1` in step one. Otherwise report and cover its small numerical discrepancy. Ordinary NumPy intervals have no outward-rounding guarantee.

The universal `rho=G+abs(gtilde)` is valid coordinatewise because global clipping bounds each actual coordinate by `G`. It may discard almost all useful coupling. The first observed defect gives no upper bound on later residuals, and clipping nonexpansiveness alone does not provide that missing trajectory statement. A measured future-residual envelope is available only after the full branch's gradients have been evaluated. This distinction is stated correctly in the note.

## 2. Mapping and actual optimizer applicability

In the preserved controller, grow/remove resize incoming-weight columns, hidden biases and outgoing-weight rows, while output bias remains unchanged. Moments and coordinate ages are resized with the parameters; new coordinates start at age zero **at birth**, then accumulate the paid prefix updates. Thus the replay must initialize from the complete candidate midpoint, preserving those now-young nonzero ages and moments. Mapping continuation gradients by persistent neuron IDs is a Euclidean coordinate projection/zero-extension for precisely this operation set. It must map the three hidden-related arrays consistently and copy output-bias gradients unchanged.

The candidate and continuation use the same remaining minibatch sequence and learning rates. The proof does not require equal widths, nor zero growth-coordinate moments at the midpoint. Resetting candidate optimizer state, using global ages, clipping separately per tensor, or changing the stream would be a different computation. Only one global clipping factor is used by the preserved implementation.

## 3. Nonlinear endpoint loss bounds

R3-C2 includes hidden-feature motion: tanh is 1-Lipschitz and its range bounds hidden differences by two. The actual hidden magnitude is at most `min(1,abs(Htilde)+eH)`. Expanding the true-minus-surrogate contrast as hidden error times the surrogate outgoing contrast plus true hidden value times outgoing-weight error gives the stated radius. The contrast construction preserves known cancellation in surrogate class weights. Summing exponentials with the true-class term equal to one yields valid CE lower and upper bounds. Stable log-sum-exp is necessary; finite floating evaluation is still not formal interval arithmetic.

## 4. Secant remainder and the unproved operational assumption

R3-C3 has the right index range and sharp coefficient. Comparing each future first difference `u_(T+k)` with each term `u_(T-j)` of the observed secant uses exactly the second differences indexed from `T-h+1` through `T+K-1`. Summing their distances gives `K(K+h)/2`. A constant signed second difference attains equality.

The proposed `Chat=2*abs(v2-v1)/(h1+h2)` equals absolute curvature on exact quadratics. For general sequences it is a weighted average of signed prefix second differences, followed by absolute value, not a maximum. Cancellation makes it arbitrarily smaller than a required maximum. For example, with equal prefix lengths two, losses differences `d0,...,d4=(0,1,0,1,0)` have both secants zero and hence `Chat=0`, while their second differences are nonzero. A later value `d5=1` violates the resulting zero-radius extrapolation. Adding a positive common continuation loss makes these candidate losses nonnegative. This example concerns the assumed sequence class, not a claim of realizing that sequence with the actual neural optimizer.

Therefore this measured prefix quantity is a precisely falsifiable operational hypothesis. A failed endpoint enclosure refutes its sufficiency for that candidate. Successful containment neither proves the required per-step curvature bound nor independent-data reliability. The protocol correctly prohibits tuning an inflation multiplier from full-shadow outcomes.

After intersecting candidate-loss intervals with nonnegative CE, require `L<=U`. A negative untruncated upper endpoint is evidence of a failed heuristic interval, not a justification for silently setting `U=L=0` and calling it a certificate. A central loss forecast can be projected into an already valid nonempty interval for R3-C4; that projection does not repair false underlying endpoints.

## 5. Actual eligibility and local regret

The preserved controller uses `gain.std(ddof=1)/sqrt(N)`, exactly `||P gain||/sqrt(N(N-1))`; the proof requires `N>=2`. Reverse triangle inequality plus contraction of `P` gives the stated `kappa`. Combining mean bounds with upper/lower SE bounds is conservative but correct. The strict growth eligibility and weak deletion eligibility boundaries agree with the implementation. Replacing growth eligibility with mean-only improvement would invalidate applicability.

R3-C5's local regret does not accumulate with the number of exclusions. At the time a branch is discarded its score is bounded below by `B_old-epsilon`; the final selected score is no larger than `B_old`. A soundly ineligible discarded branch cannot be the eligible full-menu optimum. This proves a single `epsilon` score gap. Updating the incumbent downward preserves every previous exclusion. Exact score optimality does not necessarily preserve branch identity in ties; the protocol's strict domination or explicit tie-order treatment is required when that identity is reported.

This theorem concerns endpoint selection among candidates from one original checkpoint. It does not imply a subsequent adaptive-policy training or test guarantee. Predicted eligibility is not enough to select a branch: the chosen non-continuation branch must receive its complete remaining original refit and be checked with the original exact gate. The fallback to refitting all uncertain candidates is sound, but can save no work.

## 6. Complete-interface correction

Round 2's constructed states had identical instantaneous model observations and survivor optimizer state, but different final continuation losses. The new interface pays for and observes the entire continuation. It therefore distinguishes that pair: in the example the deletion branch is stationary in both states and the differing continuation itself determines the opposite deletion gaps. The old example cannot prove indistinguishability, mandatory classification error, or a numerical lower bound for this new interface.

The Round 3 proof and protocol make this correction explicitly. Retaining the older result as a theorem about its original smaller observation sigma-field is legitimate; reusing it as an obstacle for the present methods would not be. Full historical training reachability of the initialized states was also not proved, and no such inference is needed for this correction.

## 7. Protocol and cost requirements

The declared work is retrospective original-path analysis. Excluding q2 duplicate opportunities and checking the saved model/stream identities are appropriate. Parameter hashes do not by themselves certify optimizer-state equality, but deterministic replay through a verbatim source with matching stream and model checkpoints makes moment/age reconstruction inspectable. The new captures should hash complete `p/m/v/age/ids/born` state as well, so later diagnostics can verify exactly what was used. Any provenance mismatch must stop inclusion as the protocol specifies.

The extra candidate anchor includes a genuine gradient and Adam update. If that branch is subsequently completed, resume from that anchored state or avoid double-counting/repeating the paid update. Otherwise a claimed saving overstates efficiency or the candidate receives a different schedule. Replay optimizer arithmetic, mapping, defect formation, loss forwards, interval calculations and copies are additional deployment work. Full-shadow construction/replay is research cost and must remain separate. Wall time and a declared operation proxy are different measurements.

The protocol admits previous exposure to aggregate outcomes and labels this work retrospective. It prohibits any new final-test file access or outcome-based parameter adjustment. This supports a bounded mechanism analysis, not a fresh confirmation claim. Independent training-side transfer opportunities may still be diagnostically useful if the prescribed formulas remain fixed.

## 8. Independent computations executed

`independent_checks.py` imports neither the proposed diagnostic nor any experimental data. Its saved output `independent_checks.json` records all assertions passing:

- 48,360 coordinate/time Adam comparisons, including ages zero and 1000, zero initial variances, and identical-gradient zero-error cases. The independent calculation uses direct convolutions instead of a bound recurrence. The largest observed actual-error/bound ratio was about 0.999054.
- 144 exact-rational loss-secant checks, including equality for quadratic sequences.
- 2,000 sampled paired-SE boxes checked directly against `std(ddof=1)` and the exact growth threshold.

These are finite arithmetic checks, not empirical validation of future residual or curvature assumptions. Reproduction from the project root:

    OPENBLAS_NUM_THREADS=1 OMP_NUM_THREADS=1 PYTHONDONTWRITEBYTECODE=1 .venv/bin/python theory_line_20261011/round3/review/independent_checks.py

## 9. Diagnostic-code integration

Reviewed `code/paired_allocation_diagnostic.py` and its corrected execution with script SHA256 `e9cffa443442bab73f3a3b31cee5ae1e15b2b8dfffb3e696fe62a73f6df1b863`. The code maps persistent IDs correctly, preserves candidate midpoint state and local ages, applies the global clip, uses the implemented growth/deletion gates, and chooses by exact endpoint score, width and order. Its tanh endpoint propagation is valid and slightly tighter than the proof's basic Lipschitz formula: it evaluates monotone tanh at the two preactivation interval endpoints. The first anchor now uses the original raw gradient directly in Adam, and later residuals are measured against the gradient actually used after clipping. The earlier numerical execution is preserved rather than silently erased.

The source checks frozen controller and dependency hashes, training-file/split hashes, start/midpoint/final model hashes, both batch-stream hashes, exact midpoint/final per-example losses, the original selected path, original cost ledgers, and final `p/m/v/age` arrays. New event snapshots also contain complete midpoint optimizer state and IDs. There is no independent original per-event optimizer snapshot; the summary properly identifies this limitation instead of claiming a hash comparison that was impossible. Static inspection finds no final-test loader or test-metric access in the diagnostic. It reads official training files, uses the first two split parts, and does not invoke an evaluation runner.

The allocation function's mathematical interval tests and score comparison are correct. For curvature it retains the raw `pred ± radius` intervals and reports actual endpoint violations. Using `max(lower,0)` only for the score lower bound is safe when the interval is valid, because CE is nonnegative. The eligibility calculation uses the untruncated lower endpoint and its wider radius, which is conservative. It does not conceal failed endpoints by forcing them into a certified nonnegative interval. The point variants are intentionally zero-radius heuristics and are identified as such.

The current cost model includes a common continuation-gradient recording proxy. It intentionally charges both the anchor and a full `K`-update restart for any branch later completed; therefore it does not claim reuse of the first anchor update. This is conservative relative to an implementation that saves and resumes the genuine anchor state. Oracle residual generation still requires complete actual candidate gradients and is explicitly unavailable as a production saving. Declared operation proxies are not hardware FLOP measurements. The shared kernel timer executes more than one method and must not be treated as a per-method deployment timer. A reported median interval width means the median across candidate vectors of their **mean per-example width**.

`check_saved_diagnostic.py` performs a separate read-only audit of saved arrays without importing the allocation implementation. It independently reconstructs endpoint eligibility via the centered-vector SE formula, full-menu winners, selected eligible minima, local score regret, excluded-eligible/beneficial counts, coverage and accounting identities. `saved_diagnostic_checks.json` records:

- 120 event menus and 580 complete midpoint state hashes checked.
- 1,200 policy rows checked against exact saved endpoint losses.
- 2,323,460 per-example endpoint coverage comparisons checked.
- Zero coverage failures for either coupled universal or coupled realized-residual interval.
- Curvature-enclosure failure in every one of the 92 Optical and 368 Pendigits candidate vectors.

All assertions passed. This attests the relationship between saved diagnostic arrays and reported local decisions, not a fresh replay or a population guarantee. Reproduction:

    OPENBLAS_NUM_THREADS=1 OMP_NUM_THREADS=1 PYTHONDONTWRITEBYTECODE=1 .venv/bin/python theory_line_20261011/round3/review/check_saved_diagnostic.py

## 10. Final research disposition

The correct bounded conclusion is negative and sufficient to stop this branch. At both fixed regret tolerances, the sound universal coupled bound refits all 460 candidates. Even the unavailable realized-residual version refits all of them, so the propagated error bound has no demonstrated allocation power. The prefix-curvature operational hypothesis is falsified on every candidate vector and also saves no refits in its tested interval policy. The coupled point policy misses 8/24 Optical and 23/96 Pendigits full-menu winners; the secant point policy misses 2/24 and 8/96 at zero tolerance, with positive local score regret. These are original-path checkpoint outcomes, not new adaptive-policy outcomes.

Consequently neither a certified positive compute saving nor a justified hard-screen adoption follows. Preserve the conditional formulas, the full-interface correction and the failed attempts; do not select a new inflation factor from these failures, downgrade the true growth SE gate, or describe this as a universal limit on finite-step structural learning. No material mathematical or integration blocker remains for this precise negative milestone.

## 11. Final manuscript and cost-resolution check

Read the complete standalone `manuscript/paired_allocation.tex`, `code/summarize_failures.py`, and `results/failure_witnesses_and_cost.json` after the native compilation. No extra experimental run or sweep was performed. The mathematical statements preserve the audited hypotheses and no new material error was introduced.

In particular, R3-C5 now uses **strict** lower-score domination. At zero tolerance, a genuine full-menu winner cannot be dropped: its lower bound is at most its score, and that score is at most the current eligible incumbent's score. This also protects a score-tied winner; exact evaluation then resolves width/order ties identically. With positive tolerance the claim remains scalar score regret, not identical branch selection.

The manuscript's point-policy beneficial-exclusion counts agree with the saved records: coupled point excludes 12 on Optical and 31 on Pendigits; paired secant point excludes 7 and 12 respectively. The maximum regrets and the positive-tolerance Pendigits result agree. These are candidate counts, not ratios or statistical error probabilities. The curvature witness's observed remainder exceeds the proposed radius by about 0.002370945; its reported update values, row identity and endpoint interval agree with the supplemental JSON. The count of negative upper endpoints is 6,381 across 464,692 structural-candidate examples.

The six declared final-run research-cost categories sum to exactly 46,328,023,461 units: original production replay, original shadow replay, extra captures, one surrogate plus two bound routes, curvature arithmetic, and policy/summary calculations. The surrogate cost is shared rather than counted as three independent point/universal/oracle replays. The extra half-prefix forward is already included in captures and is not counted again in curvature arithmetic. This is a stated operation model, not a measured hardware count or a theorem that the coefficients bound every machine operation. Its final-run scope is correctly separated from the preserved first execution, whose wall time is also reported; combined wall time is saved as 35.526930916 seconds. The manuscript does not claim production savings from either this research ledger or oracle gradients.

The final stop decision is supported as written: stop these finite-step screening attempts, do not adopt the proposed hard screens, and do not extrapolate their failure to all state-aware allocation or the separately authorized experiment line. No unresolved material blocker remains in this reviewed final milestone.
