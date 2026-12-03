# Independent final manuscript review

Reviewed in full: `manuscript/main.tex`, `manuscript/theory.tex`, `manuscript/complementarity.tex`, and, once generated, `manuscript/findings.tex`. Also checked the complete bibliography, `results/summary.csv`, generated main/paired tables, and the relevant implementation in `code/sequential_growth.py`. No primary manuscript or implementation file was edited by this reviewer. This review complements `theory_adversarial_review.md`; it is not a formal correctness certificate.

## Material issue found and corrected during review

The initial reset witness used theta_t=epsilon for every coordinate with eta_t=1/2+theta_t. Its all-useful target was therefore constant: updating only the intercept would remove all initial excess risk. The displayed testing proof was correct under its local-operation restriction, but this artifact weakened its scientific interpretation as neural structural adaptation. The reviewer reported this to the root and theory authors rather than silently accepting the favorable construction.

The theory author revised the witness to an even K>=2 with fixed alternating signs s_t=(-1)^t, eta_t=1/2+s_t theta_t, and module increments s_t epsilon phi_t. The earlier witness and diagnostic are preserved; the decision record explains the change. The revised manuscript was independently re-read and the transformation checked:

\[
\widetilde Y_t=\frac{1+s_t(2Y-1)}2\in\{0,1\},\qquad
\widetilde Y_t\mid X=t\sim\operatorname{Bernoulli}(1/2+\theta_t).
\]

The paired loss is `1{X=t}[2epsilon(tilde Y_t-1/2)-epsilon^2]`, exactly the original observation law. Thus movement, gain, binary KL, nonzero-observation waiting times, all thresholds, and all concentration constants are unchanged. Predictors now lie in [1/4,3/4]. Alternating all-useful targets are nonconstant, and with even K their best constant predictor is the initial 1/2. The revised text explicitly disclaims minimal neural width and SGD discovery. **Resolution: mathematical sign transfer verified; no remaining objection on this point.**

The numerical sufficient-statistic diagnostic must be identified as using signed labels, with ordinary label counts reconstructed by reflection. The current code includes this and records the revision. Unchanged summary costs are expected because the observed paired-loss laws are identical; they are not a sign that the revision was unexecuted.

## Scope checks that pass in the current manuscript

- The abstract identifies the paired-loss-only interface and expressly denies a universal neural sample lower bound. The experimental theorem is separated from the powered lower-bound theorem.
- Conditional error allocation covers all three comparisons per opportunity; the code uses delta/(3*8). Candidate scoring and branch fitting occur before the audit is accessed. Incumbent, continuation, and growth all depend only on previously available information when the fresh block arrives.
- Growth must beat both incumbent and continuation, continuation must beat incumbent, and hold retains the exact incumbent. Therefore the theorem covers the actually deployed sequence rather than silently applying a branch-relative guarantee to uncontrolled continuation updates.
- Sigmoid probabilities make Brier losses bounded without empirical clipping. The empirical-Bernstein transformation from (1-D)/2 yields the implemented variance scaling and factor14 linear term. The weaker mean-gate ablation is labelled uncertified.
- The paper distinguishes conditional type-I validity from the unproved power of the actual learned process. Historical fitting data are expressly excluded from the lower-bound model but present in the implementation.
- Repeated opportunities, learned actions, retained states, candidate fitting, extra labels, hindsight final-width matching, and the offline full-pool baseline are described separately. No semantic-specialization or real-world deep-learning claim is made.
- The complementarity experiment remains in an appendix, clearly identified as a frozen-feature/readout diagnostic with an uncorrected heuristic gate. Its 0.25 Bayes risk and favorable pair outcome are not used to claim a discovered neural growth algorithm.
- The findings retain the adverse random-proposal comparison and the stronger full-pool fixed-model outcome. They explicitly distinguish Monte Carlo input evaluation from exact population calculation.
- The nearest-art statements match inspected sources: AdaNet already stops, Growing Tiny Networks already uses residual/tangent projection, and Huang2026 already studies sequential representation certification under fixed channels. No first-of-kind claim is made for these ingredients.

## Wording and specification corrections sent to the root

These are precise limitations rather than requests for another experimental redesign.

1. **Inference capacity prevents global resource dominance.** `findings.tex` says that the width-ten full-pool baseline “rules out” the controller as an efficient overall use of labels. The fixed model has more deployed parameters than adaptive mean widths 3.25 and 5.625. It establishes better predictive risk at the specified total-label/training-proxy endpoint, with a larger deployed model; it does not Pareto-dominate risk, inference capacity, data, training, and online access together. Suggested wording: it prevents claiming a predictive-risk advantage at that total label/training budget; final inference capacity remains a tradeoff.
2. **Null intervals do not identify a mechanism.** The paragraph title saying capacity and longer optimization “explain much” of the benefit should be read as an interpretation. Absence of a resolved difference against fixed-final-capacity models does not prove equivalence or causally isolate capacity. The reported controls limit the claim; they do not measure a unique decomposition of improvement.
3. **Movement and gain do not uniquely determine variance.** `main.tex` says they “determine paired-loss variance.” The exact formula also depends on eta and the distribution of the conditional mean. They bound and help characterize variance and worst-case difficulty. Replace “determine” by an appropriately weaker verb.
4. **Nominal updates versus retained updates.** The 1,000 updates given to ungated fixed-width baselines are the 200 warmup plus eight 100-step branch opportunities. A hold discards the branch updates, so “retained-path total” is inaccurate. Call this the nominal warmup-plus-one-branch-per-opportunity budget. The actual controller's two-branch costs are correctly logged regardless of holds.
5. **General gate statement needs n>=2.** The implemented audit sizes satisfy this, but the generalized proposition should specify n_A>=2 because its variance and linear correction use n_A-1.
6. **Separate probability and regression notation.** The appendix begins with continuous Gaussian Y and a scalar least-squares readout. Its later logarithmic-loss identity should explicitly introduce a separate binary-label prediction problem (or general conditional predictive distributions). Otherwise scalar q(H) could incorrectly be read as a Gaussian regression mean inside KL. The identity itself is correct under the intended probability interpretation.
7. **Auxiliary figure coverage and fit counts.** Its band caption should identify pointwise 95% Student-t intervals over32 runs. The null totals781 and121 count all readout fits including the initial intercept fit; candidate-only totals are780 and120. Calling them readout fits avoids an off-by-one label.
8. **Matching terminology.** “Sharp” should refer to order, with comparable fixed error targets, not exact minimax constants or arbitrary asymmetric alpha/beta regimes. The conservative constants and differing binary-KL/log-error terms are otherwise presented correctly.

Resolution of these textual items is controlled by the root's final manuscript edits; this reviewer did not alter the primary files.

## Numerical cross-checks of the findings

The generated summary supports: 20 residual additive additions and58 interaction additions at the larger audit; final widths3.25 and5.625; additive residual risk .1394769 and interaction .1506670; no finite-bound changes on null/linear tasks; no additive growth and exactly one residual interaction addition at the smaller audit. The reported adverse random comparisons and matched-capacity values agree with the saved tables. The floor formula log(960) follows from alpha=.05/24 and 2/alpha=960; its two quoted numerical scales are correct. The diagnostic counts253/237 and168/90 are explicitly scoped to residual trajectories, not all832 controller trajectories.

The files present192 task-seed-protocol configurations: two finite-bound protocols each with64 configurations and five rules, plus64 mean-gate configurations with three rules, giving832 trajectories and6656 opportunities. These counts are internally consistent.

The bibliography key check finds no missing citation keys and no duplicate keys after the Huang-key correction. Exact cited theorem locations for AdaNet, Growing Tiny Networks, Das–Kempe, Elenberg, and Huang were independently inspected in earlier source work. Other primary-source locations rely on the parallel source audit and are not claimed as newly reverified in this manuscript pass.

## Remaining limits of this review

The newly running betting-gate follow-up was not in the reviewed primary manuscript and is not certified by this pass. Any inclusion requires its own complete guarantee, configuration/seed distinction, resource account, and outcome check. PDF rendering was not reviewed here. The final scientific contribution remains an inspectable small-scale continuation with a restricted theory and adverse attribution evidence; this review does not establish publication priority or broad practical effectiveness.
