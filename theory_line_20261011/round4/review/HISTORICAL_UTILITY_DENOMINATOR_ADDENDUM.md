# Historical utility denominator correction

Task R04-T01, local2026-10-12. This addendum corrects the distinctness language in the already checkpoint-bound `HISTORICAL_UTILITY_INTERPRETATION.md`; the original file is preserved unchanged. CONTROL was active and STOP absent before this read/write review. No model, forward pass, training, test access or state-hash reconstruction was rerun.

## Correction

The original review inherited “48 unique models” / “48 unique model records” from the experimental report and initial audit. The reviewer checked the number of saved records and path aliases, but did not independently deduplicate full numerical states. The coordinator's subsequent HB01 audit did that additional reconstruction and found:

| Quantity | Correct denominator |
|---|---:|
| Saved checkpoint paths/records |48|
| Method-labelled records |64|
| Distinct complete numerical states |40|
| Actually performed single-unit deletion evaluations |812|
| Distinct source-state/unit deletion pairs |694|

Use this wording wherever the original note is cited:

> The cohort contained 48 saved checkpoint records with 64 method labels. Path aliases were evaluated once. Across methods, those records contained 40 distinct full numerical states. The diagnostics performed 812 single-unit deletion evaluations, corresponding to 694 distinct source-state/unit pairs. Identical states across methods do not add independent evidence; all actual evaluations remain charged.

The coordinator independently recomputed parameter hashes and hashes over all saved state arrays. The duplicate full-state groups are cached=screened for seeds20112200,20112203–20112207, and cached=grow_only=screened for seed20112202. These collapse eight duplicate records. This addendum adopts that explicitly documented independent reconstruction; it does not claim to have rerun it.

## Unchanged results and scope

The correction changes neither per-method denominators nor measured values: screened remains119 immediate unit measurements across eight seeds, all above0.002; same-width scratch also remains119/119 above that threshold. The recovery cohort and its1/32 versus3/32 within-tolerance counts remain unchanged. The probability-quality summaries, continuation-relative definition, survival conservation, counterexample to instantaneous-cost indispensability, and limitations in the original review also remain unchanged.

The original812 deletion evaluations really ran. Therefore the raw and additively corrected ledgers remain intact, including **3,461,197,364** corrected combined diagnostic proxy units. Do not reduce charged work to the694 deduplicated intervention count or claim that only694 evaluations occurred. Neither40 distinct states nor694 distinct state/unit pairs is a valid independent statistical sample size for a method-level or population claim.

No frozen pilot arm, threshold, seed, endpoint or analysis decision changes. This closes a documentation denominator error, not a new empirical experiment or an endorsement of a neuron-necessity guarantee.

## Hash-bound provenance

| Artifact | SHA-256 |
|---|---|
| Preserved original `theory_line_20261011/round4/review/HISTORICAL_UTILITY_INTERPRETATION.md` | `6510e11ace1e880b9e0a4118f2d5f03cc41da4f27d5cc76531fe3d28a82b5d6a` |
| Correction authority/evidence: `research/continuous_20261012/reviews/HB01_UNIT_UTILITY_AUDIT.md` | `ad41b49ea844bddafc97de3802ff0ebc35af116262950a51b198c1a7ee256467` |

The source experiment/raw-record hashes used by the preserved review remain recorded there. Its quoted initial independent audit counts describe its earlier record-level check; this addendum supplies the later content-deduplicated denominator and supersedes only the inaccurate distinctness wording.
