# Frozen first pass: C10–C12 risk and evidence audit

Audit date: 2026-10-07. This first pass was completed from the neutral packet, original final proof sources, scientific scripts, raw results, execution logs, and user-facing phase reports. No prior positive review or author response was used. No `.codex/sessions` access, old-file edits, installations, neural training, or scientific-script reruns were performed. The two new bounded checks are identified separately below. Statements of “no error found” are scoped to the reasoning examined, not formal verification or acceptance of other reviewers' conclusions.

## Verdict and precise findings

| ID | Claim | Classification / severity | Finding and impact |
|---|---|---|---|
| RE-01 | C11 | Incorrect report wording / low mathematical, moderate interpretive impact | `phase8_research_work/PHASE8_DECISION_ZH.md:42` says bounded proper-loss normalization “也仅固定损失尺度” (only fixes the loss scale). It imposes an upper bound, not a fixed scale. Multiplying by any further `0<λ≤1` preserves `[0,1/2]` and every price. Replace with “仅给损失尺度设置上界，保留相对价格；没有固定非零绝对尺度”. The following warning about small excess loss is correct. This does not refute a theorem. |
| RE-02 | C12 | Provenance limit / low | The auxiliary Phase 9 asymmetry receipt hashes its research-note theorem source, not the final manuscript source, and no dedicated stdout log was found alongside that auxiliary result. Direct diff shows comments/citations/heading/interpretation edits, with the displayed mathematics unchanged. Its saved hash/result is consistent evidence; do not describe it as an audit-time independent rerun or an exact hash of the final appendix. |
| RE-03 | C10–C12 | Out-of-scope inferences refuted; no such theorem claim found | Ordinary network width, empirical memory, learning speed, generalization, arbitrary signed-input function preservation, and Shannon-entropy improvement do not follow. Explicit counterexamples and assumptions are given below. Phase 9 and Phase 10 reports preserve the main restrictions; no material omitted bridge assumption was found there. |

No theorem refutation or missing proof step was found in the reviewed C10/C11 claims. The archived experiment counts, hashes and saved-cost arithmetic examined under C12 are consistent. C12's evidence supports only its recorded finite scopes; it does not prove the other asymptotic claims.

## C10: exact indicator oracle equivalence

Primary source: `phase9_research_work/manuscript/finite_indicator_bridge.tex:9–108`.

For `X=e_i`, the disjoint 0/1 hidden indicators have exactly one active cell, and the output is its report `q_C∈[0,1]`. The proper-loss conditional regret is `Bφ(x_i,q_C)`. Expanding within a cell and using `Σ p_i(x_i−m_C)=0` yields

`R(P,q)−R* = Dφ(P) + Σ_C p_C Bφ(m_C,q_C)`.

All weights are the original source weights; no conditional renormalization is lost. Strict convexity gives the unique optimal report `m_C`, including at boundary posteriors. The identity holds for a learned partition conditional on its realized training history only when evaluation draws afresh from the fixed population (`:86–88`). It supplies no estimate of the nonnegative report-error term from data.

The backward refinement proof (`:98–108`) is valid: set `Q_N` to singletons. If `Q_{k+1}` has exactly `k+1` cells and refines `H_{k+1}`, it refines `H_k`. Since `H_k` has at most `k` cells, two **Q-cells** lie in the same H-cell. Merging those yields `Q_k` with exactly `k` cells, refining `H_k`. Jensen convexity makes every cost weakly smaller. Reversing gives a binary growth path; arbitrary subset splits make every such reverse merge permissible. A geometric, coordinate-threshold, contiguous-only, or computationally restricted split class would need a different proof.

This handles repeated posterior values and zero flat costs. If `OPT_k=0`, the cost inequality requires exact zero cost at that capacity; refinement preserves that property. If all posteriors agree, all costs are zero and the displayed `inf{c≥0:…}` convention allows price zero. Nothing in the equivalence forces a ratio `0/0` or an artificial lower bound one in that degenerate case. A complete schedule can be selected with full population knowledge; the proof does not assert that a greedy decision or an empirical algorithm finds it. The optimal growth problem can choose its one-leaf optimal report as well as all later exact refits.

Two caveats are indispensable, and are carried in the source and Phase 9 report (`PHASE9_RESULT_ZH.md:74–89`): hidden indicator vectors are N-dimensional and their storage is not charged by leaf count; exact population refitting is an oracle. The Phase 10 report (`PHASE10_RESULT_ZH.md:93`) explicitly retains the Phase 9 model rather than transferring the theorem to ordinary width.

### Counterexamples to wider readings

1. **Unrestricted width:** `f(z)=ReLU((x_1,…,x_N)^T z)` gives `f(e_i)=x_i` with one hidden unit and output coefficient one. This uses N posterior parameters. The partition lower bounds cannot be carried to that larger class by renaming leaf count “network width.” This is an oracle representability fact, not a cheap learning algorithm.
2. **Copied birth:** with equal masses and posteriors `1/4,3/4`, squared-loss excess risk at report `1/2` is `1/16`. Singleton splitting and copying retains this risk, while the new flat optimum is zero. Every finite multiplicative guarantee fails without a refit assumption (`finite_indicator_bridge.tex:137–142`). Even an exact refit gives zero gain when child means agree; strict improvement is not automatic.
3. **Reporting error:** a lossless singleton partition can still have positive risk if its reports are wrong. The new check uses `φ(x)=x²/2+x⁴/12` and those two posteriors with copied reports `1/2`: `D(P)=0`, but report excess is exactly `121/3072`. A trained network's risk is not identified with oracle partition cost merely because its partition is known.
4. **Input-domain preservation:** parent indicator `(1,1)` with coefficient `1/2`, split into singleton indicators with copied coefficients, yields output zero versus `1/2` at `z=(1,−1)`. Preservation is true on the admissible one-hot domain and the nonnegative orthant (`:90–95`), not all of `R^N`. The manuscript and Phase 9 report correctly state this restriction.
5. **Gradient descent:** the Phase 6 model (`phase6_work/manuscript/theory.tex:18–41`) reduces at `d=1,A*=1,c=0` to excess risk `E(a,w)=2(aw²−1)²`. At `(a,w)=(0,1)`, gradient is `(-4,0)`. One ordinary simultaneous population-gradient step of size `3/4` gives `(3,1)`, increasing risk from 2 to 8. Exact scalar refit to `a=1` gives zero. This correctly refutes an unspecified post-birth descent guarantee; it neither analyzes Adam nor refutes guarantees for adequately controlled step sizes. Phase 9 report `:87` and its exact receipt make that qualification.
6. **Entropy interpretation:** cardinality `|Z|≤k` only bounds Shannon entropy by `H(Z)≤log k`; it neither fixes that entropy nor makes arbitrary proper-loss Jensen distortion Shannon mutual information. Choosing all posteriors equal gives zero excess distortion even when a representation has large entropy. Here `−φ` is a loss-dependent Bayes entropy up to affine terms. No generic Shannon/description-length, parameter-memory, or information-efficiency result follows from these capacity ratios. No contrary explicit theorem statement was found in the final reports.

The stochastic degradation class is separately defined. The deterministic indicator equivalence does not identify its stochastic price with physical randomized neuron growth (`finite_indicator_bridge.tex:158–162`).

## C11: full-report bounded losses and relative versus absolute risk

For an affine inverse coordinate `x=sy+t` and positive M, `φ̃(y)=φ(sy+t)/(s²M)` has `φ̃''(y)=g(sy+t)/M`; Bregman and Jensen distortions all scale by `1/(s²M)`. Ratios, including cost inequalities at zero optima, are unchanged. The required M must control the inverse image of the **entire report interval** `[0,1]`, not just the source hull. All reviewed final normalizations do this.

| Construction | Source and full-domain check | Loss check |
|---|---|---|
| Phase 8 v1 fixed interior quartet | imported `curvature_hierarchy.tex:650–675`: `x=(z+3/2)/4`, M is max of `F''` on `[-3/2,5/2]`, divisor `16M` | Symmetric φ gives endpoint-equal values. Supporting lines give nonnegative loss; derivatives are `−(1−q)φ''(q)` and `qφ''(q)`; common maximum `∫_{1/2}^1 φ''≤1/2`. |
| Phase 8 v2 same fixed quartet | final `curvature_hierarchy.tex:682–707`, same interval and divisor | Same valid argument. |
| Phase 8 v2 / Phase 9 endpoint quartet | `unequal_weights_endpoint.tex:248–269`; Phase 9 `endpoint_lower.tex:187–208`: inverse `x=2y−1/2`, M on `[-1/2,3/2]`, divisor `4M` | Squared-polynomial curvature plus `d²` is positive on the whole real line, so full report curvature stays positive. Symmetry survives the map; same loss proof applies. |
| Phase 10 anchor embedding | `anchor_embedding.tex:138–162`: full source hull `[-mL,1]`; `s=2(1+mL)`, `t=−mL−s/4`, M on `[t,t+s]`; divisor `s²M` | Symmetry is not assumed. `ℓ(q,1)=∫_q^1(1−v)g̃(v)dv`, `ℓ(q,0)=∫_0^q v g̃(v)dv` each lie in `[0,1/2]`; conditional derivative `(q−p)g̃(q)` gives unique optimum and regret `Bφ̃(p,q)`. |

The affine maps preserve distinctness, and their posteriors lie in the stated interior intervals, giving positive probabilities for both outcomes at every positive-mass source state. Curvature degree is preserved; it is not generator degree. None of these normalizations imposes a positive curvature lower bound uniform in r or N, a fixed loss-range diameter, or a fixed positive Bayes excess-risk scale.

The Phase 8 numerical endpoint normalization deliberately differs from the full-support interior construction. `manuscript/experiments.tex:96–112` and `hierarchy_core.py:113–118` correctly restrict its curvature maximum/evaluator to `[0,1]`. In particular, the displayed `OPT_2≈3.84307e−21`, `OPT_3≈4.68112e−27` at `r=16384` apply to the endpoint source, not the affinely moved full-support family. Reusing those absolute numbers after the latter map would be invalid; the paper explicitly forbids that reuse.

### Uniform absolute-cost arithmetic

For Phase 10 (`anchor_embedding.tex:177–192`), the raw nearpair/fine bounds give

`OPT̃_{N−1} ≤ λd⁴/(s²M)`, `OPT̃_{N−2} ≤ 8λd³/(s²M)`.

For `N≥5`, `λ=1/2`, `s≥2`, and `[t,t+s]` contains `[0,1]`, so `M≥∫_0^1g=2+d²≥2`. Therefore these are at most `d⁴/16,d³/2`, uniformly in N. For `N=4`, the inverse interval `[-1/2,3/2]` contains `[0,1]`, divisor is `4M≥8`, and the bounds are `d⁴/8,d³`. Phase 9's `weighted_four_state_upper.tex:267–277` states the equivalent pre-simplification bounds. Since `d=(4 log n/n)²→0`, all these flat costs vanish. No N-dependent degree threshold enters these normalization inequalities. The theorem's positivity/asymptotic lower construction still uses sufficiently large n.

The stronger possible interpretation “flat costs vanish, so any hierarchical risk vanishes” would be false in general. For these witnesses, however, an explicit **good absolute-cost hierarchy** exists: merge AB at the fine level and use AB|CD at the coarse level, retaining anchors as singleton cells. Its normalized fine/coarse costs are bounded by `4λd³/(s²M),8λd³/(s²M)`, hence by `d³/4,d³/2` for `N≥5` (and `d³/2,d³` for N=4). Thus a compatible hierarchy can indeed have both absolute excess risks vanish while relative prices diverge. This does not assert that every ratio-minimizing hierarchy has the same absolute-cost bound.

Finally, for any finite bounded-loss instance further scale `0<λ≤1` makes every population excess risk arbitrarily small while leaving every relative price invariant (`finite_indicator_bridge.tex:145–156`). Even an equality such as `max g=1`, rather than an upper bound, would by itself require separate analysis before claiming a positive risk separation. The paper does not prove a large total-risk ratio, which also includes Bayes risk and changes under outcome-dependent additive loss constants.

## C12: evidence audit and new checks

The companion `cross_stage_audit_work/experiments/REPRODUCIBILITY_INDEX.md` records script, input, output, arithmetic, saved execution evidence, scope and limitations. Its decisive audit receipts are:

- All 36 Phase 8 final manifest entries match current files; all four recorded execution environments' five source hashes match.
- All seven primary Phase 9/10 JSON source hashes match their current scripts, and each saved stdout summary reconciles with its result JSON.
- The new receipt audit independently re-enumerates partition labels and recomputes deterministic minima and two-dimensional convex-hull minima from **108 saved cost arrays**. They agree with the archive. This checks arithmetic/report extraction, not the original integrations or stochastic global optima.
- The Phase 10 300 saved rows reproduce 49 prices above one and maximum `20000/10001`; the candidate count `60 Σ_{N=4}^8 [3 C(N,3)+6 C(N,4)] = 67,860` checks. The code covers those candidates by minimizing the fine pair within each coarse shape; its JSON key `all_hierarchy_pairs_evaluated` should be understood as candidates covered, not 67,860 separate executed max operations. The final manuscript `computational_checks.tex:25–31` already gives this distinction.
- Existing “independent” quadrature checks are separate numerical formulations within the archive, not independent audit-time reexecution. The Phase 9 100-digit coordinate check verifies four interval integrals at m=4,16, not the tiny weighted partition distortions; the final text explicitly says so. Exact combinatorial enumeration in Phase 8 still uses floating-point cell costs. No interval certification or stochastic global numerical optimization is present.

New audit execution only:

1. `python3 cross_stage_audit_work/experiments/evidence_receipt_audit.py` produced `evidence_receipt_audit.json`. An initial auditor-only assertion mistakenly compared a summarized row count to the full row list; it was corrected to compare their lengths. No archived artifact failed that correction. The final result is a receipt/saved-arithmetic audit, not a science rerun.
2. `python3 cross_stage_audit_work/experiments/risk_boundary_checks.py` produced `risk_boundary_checks.json`. Exact rational checks covered 127 at-most-budget four-capacity schedules against three sources (including duplicate/all-equal posteriors), 15 deliberately non-optimal-report decompositions, the counterexamples above, and 441 report/posterior pairs under an asymmetric full-domain affine normalization. This bounded check supports the algebraic audit; it does not prove the universal equivalence by enumeration.

Remaining limitations: historical receipts and hashes are self-recorded provenance, not authenticated external execution attestations; no broad scientific reexecution was requested or done. No manuscript compile or remote archive/Library delivery validation was performed by this reviewer. The first-pass conclusion is unaffected by previous reviewers' opinions, which remain unread.
