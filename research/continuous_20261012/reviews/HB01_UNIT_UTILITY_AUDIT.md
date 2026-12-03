# HB01 independent historical unit-utility audit

Date: 2026-10-12 (America/Los_Angeles). Scope: Round 4 historical Pendigits development diagnostics and their corresponding unified-manuscript subsection. Read-only review of worker files. No new training, official test data, test metrics, or Landsat data were read. No worker files were modified.

## Verdict

The substantive per-method measurements and cautious interpretations pass this audit. A source-to-paper denominator correction is required: **48 saved checkpoint paths are not 48 distinct parameter or optimizer states**. There are **40 distinct full states**, because several archived dynamic methods finish in exactly the same state. Consequently **812 performed unit-deletion evaluations represent 694 distinct source-state/unit interventions**. This is a factual documentation issue, not a reason to reject the per-method 119-unit findings or the actual computation ledger.

The historical milestone does not establish a dynamic-training advantage, an indispensable-neuron guarantee, or an explanation of earlier test CE/accuracy disagreement. The report and interface already state these restrictions accurately.

## Independent numerical checks

Using a separate NumPy calculation rather than the worker's summary script:

- All frozen source and input hashes match.
- Recomputed development logits/probabilities/CE from all 48 saved checkpoints, using only the official training file and frozen development indices.
- Recomputed all 812 physically deleted-model CE differences: maximum discrepancy **0.0**.
- Reconstructed all eight method-level development CE, accuracy, Brier and descriptive ECE means; checked immediate-ablation denominators, threshold counts and medians.
- Recomputed recovered CE differences from all **68 saved recovered states**: maximum discrepancy **0.0**. This checks saved outcomes, not an independent replay of the optimizer updates.
- Recomputed content hashes over parameters and, separately, all saved state arrays. Both give **40 distinct states**. Actual checkpoint paths number 48; method-labelled records number 64.

The independent read/evaluation command completed in approximately 0.5 seconds on the shared host with one BLAS thread. No new learned state was generated.

## Measurements that are supported

For the screened method, all 119 final units across eight optimization seeds have immediate development CE increase above .002; minimum .002963301428007073 and median .05940787597918185. The same-width scratch cohort also has 119/119 units above .002, with median .06785470793449916. Thus this diagnostic is not evidence that dynamic learning uniquely makes units useful.

In the two predeclared source seeds, screened recovery counts are 0/15 and 1/17 within .002. Scratch counts are 1/15 and 2/17. Two scratch effects are nonpositive, with minimum -.000926571282518424. These are fixed two-epoch/82-update interventions within each source checkpoint; they are not equal-compute causal comparisons across methods. Different terminal learning rates, training histories and absolute minibatch epoch indices remain explicit in the protocol. Failure to recover under this short budget cannot establish that no longer or alternative recovery exists.

Screened development CE/Brier/ECE are .0348534808221445 / .015899281193595564 / .010909008463508188; same-width scratch gives .029278288630384425 / .01380487011658628 / .004243544541171895. These are descriptive reused-development outcomes. Scratch has fewer mistakes and lower CE on correct examples, despite larger conditional CE on its mistakes. A smaller dynamic train/development gap is not better absolute development quality, and these data do not identify why the earlier official-test metric ordering differed.

Survival records and the reported 64 + 68 - 13 = 119 conservation identity distinguish accepted births, deaths, and final survivors. Survival does not supply the missing counterfactual contribution of units already deleted. Marginal deletion losses cannot be added to infer joint deletion outcomes.

The additive accounting correction of 154,020 proxy units is retained, producing 3,461,197,364 total diagnostic proxy units. The unchanged raw ledger remains distinguishable from its correction. The 812 evaluations really occurred, so their charged cost must not be reduced to the deduplicated 694 count.

## Required wording correction

The current manuscript subsection `sec:historical-contribution` says “48 distinct parameter states” and “812 distinct model--unit interventions”; both overstate distinctness. The report says “48 unique models” and “A model with multiple labels is evaluated once”, which accurately describes path aliases but is ambiguous about identical states across separate training runs.

Use wording such as:

> The cohort contained 48 saved checkpoint records with 64 method labels. Path aliases were evaluated once. Across methods, these records contained 40 distinct full numerical states. The diagnostics performed 812 single-unit deletion evaluations, corresponding to 694 distinct source-state/unit pairs. Identical states across methods do not add independent evidence; all actual evaluations remain charged.

Duplicate full-state groups are:

- Seed 20112200: cached = screened.
- Seed 20112202: cached = grow_only = screened.
- Seeds 20112203, 20112204, 20112205, 20112206, 20112207: cached = screened.

Parameter SHA-256 values were independently recomputed from contiguous parameter arrays in sorted-key order, matching `final_model_sha256` in the frozen cohort:

| Seed | Shared parameter SHA-256 |
|---|---|
| 20112200 | `65ec3ed4b520951fd7a72844b98c15fc3b9807be20f9c4f716f80a8292a27e37` |
| 20112202 | `06e6ba8898969fa814d6d21eef5abb0f9f10c9ec66216898e5a2aab261c7a12d` |
| 20112203 | `78d57a781be22b6caaf02806cd2a294856c537d6b744f935a48b5fb404060875` |
| 20112204 | `cf558b7c2fa6e2235619e336a01456bb88ce064de316c821788ab7e0e14121f9` |
| 20112205 | `1b63a029bda5209f9dc34693c9f9eda133e051b4d6e3eaf5afdc6930791dacad` |
| 20112206 | `be108d6012fba0c163fdebc4dee0d25bb12edaa5f110570c6055dd2c735b1016` |
| 20112207 | `ff9db92e9e6a5a7aa83b60c14961e7099b07c58384540cd7bd82e76e63f6448e` |

Per-method numbers, recovery summaries, conditional CE summaries, and the report's substantive limitations can remain unchanged. Update the report/interface or add a preserved audit addendum, and have the formal/paper owner correct the manuscript. Do not mutate the frozen experiment or retroactively claim that only 694 evaluations ran.

## Practical next action

Treat this historical branch as complete after the denominator wording correction. Use its immediate/recovered/survival distinctions in subsequent independent-task evaluation, but do not retune the controller or recovery threshold on these historical outcomes. Any method-level comparison of recovery should predeclare source selection and matched schedule/information opportunities. The separate prospective protocol review, not these diagnostics, should determine readiness for new held-out evaluation.
