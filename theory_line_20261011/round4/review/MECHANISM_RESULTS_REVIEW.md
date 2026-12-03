# Independent audit of the mechanism summary

Reviewer: `/root/prior_art`. Local date 2026-10-12. Exact audited report: `round4/MECHANISM_RESULTS.md`, SHA-256 **`76fe53618527383850f0802ca05c6d79bb97a102530a4a7e6c27a8798392305f`**. Line references below refer to this snapshot.

**Verdict: the mathematical, numerical and cost conclusions pass within their stated mechanism scope. No material scientific correction or new experiment is required.** Four small presentation corrections below would make the summary self-contained and literally accurate. None changes the result or warrants rerunning training.

The active CONTROL and absent STOP were checked before work. This audit read the completed proofs, saved summary records, cost addenda, prior-art report and completed independent reviews. It performed no model updates, new numerical experiment, test-data access or new literature search. The earlier birth review contains my independent mathematical and saved-output audit; the duplication endpoint audit is another reviewer's completed work, which I inspected rather than reran. No root report, source, result or earlier review was edited.

## Actionable presentation findings

1. **Define the support count in the displayed inequality (line 40).** The symbol `s(v)` is not defined in the summary. Add `s(v)=#{a:(Mv)_a≠0}`, the number of nonzero incoming-plus-bias gradient coordinates. This is the count used by the proven finite-epsilon inequality; it is not width or sample size.

2. **Cite Kwak directly when naming PCA-L1 (lines 9 or 58).** The attribution is substantively correct because the summary explicitly calls the iteration established and points to `BIRTH_GEOMETRY_REVIEW.md`, which supplies the primary source. A direct citation will prevent readers from mistaking the direction construction for a new method: Nojun Kwak, *Principal Component Analysis Based on L1-Norm Maximization*, TPAMI 2008, §III.A, Eq. (6), Algorithm PCA-L1, [DOI](https://doi.org/10.1109/TPAMI.2008.114). The inspected author manuscript is linked in the birth review. The map is `d ← Aᵀ sign(Ad)/||Aᵀ sign(Ad)||₂`, with Kwak's data matrix `X=Aᵀ`. The present eight iterations and zero-tie convention do not inherit that paper's complete convergence/local-maximum argument. The summary correctly claims only a truncated heuristic, so no substantive attribution correction is needed.

3. **State the rate for the 4/8 gate comparison (line 69).** Say “At the inherited task learning rates, across the eight state × clip conditions…” The experiment also contains the diagnostic rate `1e-6`; identifying the rate explicitly makes the denominator and comparison unambiguous. Retain the existing disclosure that these are four exposed states, not eight independent replications.

4. **Avoid downward rounding after “at most” (line 60).** The saved maxima are `5.551115123125783e-17` and `1.1102230246251565e-15`; the displayed `5.55e-17` and `1.11e-15` are slightly smaller. Use “approximately” or outward-rounded upper values `5.56e-17` and `1.12e-15`. This is a reporting precision issue, not a failed check. The separately stated small-eta bound `2.35e-5` is rounded upward correctly.

## Claims that pass

The duplication map, inherited ages, incoming moment/epsilon scaling, outgoing learning-rate scaling and weighted global norm agree with R04-C1/C2. Equality is a real-arithmetic, shared-batch, fixed-duplication statement; the empirical values are numerical agreement with it. The summary correctly distinguishes a larger unrestricted architecture from the realized symmetric family and does not claim that the production zero-input birth implements this map. The clipping evidence is properly separated: inactive at threshold 5, active only in the disclosed 0.02 stress setting.

The real-state widths, 1,120 branch updates, 1,008 repeated trajectory records, roundoff errors, ordinary-Adam departures, both signs of structure-CE change, exact saved replica symmetry and collapse residual agree with the completed duplication audit and saved summaries. The 18-case, 1,440-step synthetic check and preserved initial acceptance failure are accurately described. No fixed-history reachability claim is made for the synthetic initialized states.

The birth gradient convention `R=P−Y`, `M=[X,1]ᵀR/N`, exact first Adam coefficient, finite-epsilon inequality and fixed-old-coordinate Hessian remainder agree with R04-B1/B2. The three-class witness has zero old updates and inactive clipping; the strict actual finite-step CE gap greater than 0.000384 follows from R04-B3, not merely from a surrogate ranking. It is correctly limited to the specified initialized state and one-unit intervention. It does not contradict GradMax's stated L2 optimization objective.

The 96-cell diagnostic, full-candidate clipping in both modes, restoration of all old parameter/moment/age coordinates in birth-only mode, preserved inherited state in full Adam, finite-step Pendigits reversal and lack of gate guarantee agree with my completed birth audit. No outcome-selected direction or new-task arm is asserted. The summary does not present the synthetic witness or four-state diagnostic as a population or full-refit result.

Prior-art scope passes: μpscaling receives direct priority for unclipped all-step Adam duplication/state transfer; Adam sign/L1 geometry and PCA-L1 are treated as inherited ideas. No novelty is asserted for the project-specific clipping specialization. The summary neither attributes an Adam-optimality theorem to GradMax nor claims to refute its actual theorem.

Both accounting corrections are retained separately from the executed records. The duplicate adjusted subtotal is 4,637,464,472 and the birth adjusted subtotal is 161,085,280; their sum is 4,798,549,752. Recorded execution times and decimal-MB RSS agree with the source records. The text correctly denies a complete hardware-FLOP count or efficiency inference and retains the unmetered failed synthetic check and overhead qualifications. The Landsat paragraph describes the existing prospective decision v1; this audit does not itself clear that separate study or inspect its outcomes.

## Evidence fingerprints

| Inspected artifact | SHA-256 |
|---|---|
| `research/OPTIMIZER_CONJUGACY_PROOF.md` | `db2e21f0b136cee7b253df8bccf3e594f2660229504110de16fa8320ac3d5827` |
| `research/BIRTH_STEP_GEOMETRY.md` | `f9a6f39c586259681092b7ec18ac80eda61c149e29a01cc2b5b16b9e65ac90d3` |
| `research/PRIOR_ART_OPTIMIZER_CONJUGACY.md` | `0fce3b1b996e46ec117163386401f7a39f7667474b9cb7df241ce0f4fd50317e` |
| `review/DUPLICATION_REVIEW.md` | `dfc978a81dcd8a2969675004d42a20555379d756fcd329c6d8eb85b261be863a` |
| `review/BIRTH_GEOMETRY_REVIEW.md` | `65f8a37c1758eb27e784ef412155db7ffd73380f518678e2f1dfd578afa71ee1` |
| `results/duplication/summary.json` | `a2437cc9cfe5be0dcfcccb00540b5590f6507dcf745f8710d48406cacacf455f` |
| `results/birth_geometry/summary.json` | `d4e9635693407bf0462607d61478766648b863adace083dbbdd31d16e0155d80` |
| `results/duplication/COST_ADDENDUM.json` | `8135a15b9ee720c8019fee36626895dd5290e7fa591f9f5a99bb6cf68cb7c7d3` |
| `results/birth_geometry/COST_ADDENDUM.json` | `8075474db16f4e01d4f464a5d25deb7cc36552b502cdf59f129c67bb3f8d4eea` |

This is a hash-bound scientific-summary audit. It is not new formal verification, a replay of scientific computation, an exhaustive novelty search, or acceptance of the wider research objective.
