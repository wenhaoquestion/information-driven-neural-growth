# Literature-response adjudication

2026-10-07. This is the literature reviewer's adjudication of the drafting coordinator's [response](../author_responses/LITERATURE_RESPONSE.md), read after the independent [first-pass freeze](FIRST_PASS_FREEZE.json). The response identifies itself as an agent drafting response, not human-author endorsement. The five files covered by the freeze were checked against their recorded SHA-256 hashes and byte counts; all match. Neither the first-pass findings nor an old manuscript was changed.

**Decision: accept LA-01–LA-05 with the scope distinctions below. The challenged mathematical dependencies are CLOSED for the finite partition costs and quantitative statements used in this project. Original-text access, historical priority, and implementation of proposed citation edits remain OPEN.** Acceptance does not erase the source-local defects or certify originality.

| Response item | Adjudication | Residual status |
|---|---|---|
| LA-01: Lin version and transfer | Accepted. The inspected author manuscript supports the classical augmentation framework; the independent finite proof establishes the exact transfer needed here. | CLOSED mathematically. OPEN: inspection of the 2010 SIAM journal article, including its actual Theorem 2.3 wording and numbering. |
| LA-02: Grosswendt proof and factor 32 | Accepted. The weighted centroid calculation independently supplies the required augmentation, so the invalid displayed inequality is not a project premise. | CLOSED as a project dependency. The source-local printed proof defect remains recorded; the thesis lemma itself has not been refuted. |
| LA-03: Gzyl orientation | Accepted with the explicit arXiv v1 restriction. The project proves both oriented comparisons independently. | CLOSED as a project dependency. The counterexample to the unrestricted-endpoint reading of the inspected statement remains valid. No adjudication of an uninspected later or published version. |
| LA-04: established tools versus project conclusions | Accepted. The response correctly separates established constructions and identities from the particular quantified conclusions established in the project. | CLOSED as an attribution-policy response. OPEN: historical priority of those conclusions. |
| LA-05: access and search limits | Accepted. The response preserves the actual gaps instead of treating a mathematical repair as literature access. | OPEN: Lin 2010 journal text, Kroó 2015 full text, Kroó–Swetits 1992, and broader priority research. |

## Mathematical dependency check

I checked the argument itself in the [independent stochastic/all-capacity first pass](../reviews/stochastic_allcap_first_pass.md), together with the original weighted proof in `phase8_research_work/manuscript/curvature_hierarchy.tex`, section “Transferring flat approximations to a hierarchy,” and the comparison and minimization proofs in `phase8_research_work/manuscript/all_capacity_bound.tex`. Agreement with another reviewer's verdict is not the reason for closure.

For the finite nonnegative refinement-monotone costs at issue, write `f(k)=OPT_k`, with `f(N)=0`. The independent transfer uses successive budgets at which `f` falls below the preceding value divided by `2γ`. Such a next budget exists whenever the current optimum is positive. Starting at a zero-cost terminal partition and coarsening backwards gives landmark cost at most `2δ f(q)`. Between successive landmarks, retaining the earlier partition costs at most `4γδ f(k)`, by the minimality of the next landmark. If the current partition already fits the target budget, it can be retained because `γ,δ≥1` and costs are nonnegative. The all-zero case is immediate. These steps produce one nested family at every budget, not independently chosen pairs of levels.

This proves the transfer needed here without an assumption of positive flat optima, an exact cell-count convention, Euclidean structure at the abstract transfer stage, or a separate merge-cost/subadditivity axiom. It uses the stated augmentation premise, finiteness, refinement monotonicity, nonnegativity, and zero singleton cost. I do not broaden this adjudication to arbitrary cost systems outside those hypotheses. The stated at-most budgets need no interpolation into exact cardinalities and no efficient algorithm claim is being made.

For weighted squared distances, a fine cell with mass `W`, mean `m`, and variance `V` satisfies

`W min_j ||m-c_j||² ≤ 2V + 2 Σ_i p_i ||x_i-c_a(i)||²`.

Adding `V` through the centroid identity gives the direct `3V+2 target` bound. Assigning each whole fine cell to a minimizing target center, merging the assigned cells, and refitting their centroids can only reduce cost. Summation proves augmentation with `(γ,δ)=(3,2)` and hence the deliberately weaker `(4,2)` used in the manuscript. The transfer yields the claimed factor 32. Positive real weights, repeated locations, and finite data in a Hilbert space are covered directly. No integer replication or appeal to the problematic thesis line is needed. This closes the source-dependency challenge for the weighted factor 32 and, with the project's separate `(1+Q,Q)` augmentation, for the corresponding C03 transfer.

The C04 coordinate argument is likewise independent of Gzyl's comparison theorem. For either orientation on an interval of length `L`, put `B=∫s g̃(s) ds` and `A=∫√g̃(s) ds`. The manuscript's Markov localization bounds imply `B≥Lμ/(64r²)` and `M≤512r⁴B/L²`. Splitting at `L/(64r²)` gives `A₀²≤B/8` and `A₁²≤B log(64r²)`, hence `A²≤K_r B`, where `K_r=2log(64r²)+1/4`. Conversely `A²≥μ²/M≥Lμ/(8r²)` and `B≤Lμ` give `B≤8r²A²`. Reflection places either zero-kernel endpoint at `s=0`; no direction assumption is imported.

Weighted summation and minimization over reports then give `V_h(P)/K_r≤D_φ(P)≤8r²V_h(P)`. The image of the increasing coordinate is an interval, so it contains the transformed weighted mean. The proof does not identify that mean with the transform of the original mean. One factor-32 hierarchy for `V_h` therefore gives the stated `256r²K_r` cost bound simultaneously at all capacities. Zero optima are handled without division; positive constant curvature is handled separately. This closes the specific C04 dependency concern.

## What the response does and does not resolve

The recovered Lin author file is the inspected conference-version manuscript: Definition 2.1 and Theorem 2.1, PDF pages 4–5. It is not evidence that the 2010 journal Theorem 2.3 was read. Grosswendt's Definition 2.10 and Theorem 2.11, printed page 29, remain an inspected abstract restatement; Lemma 2.13 and the factor-32 consequence concern the source's own Euclidean setting. LA-01 and LA-02 preserve these distinctions correctly.

The [exact rational checks](source_issue_check.json) remain part of the frozen record. For Grosswendt's inspected proof line, `a=b=1` gives `9>6`. For Gzyl's inspected arXiv:2007.15473v1, the divergence definition agrees with the project's argument order, and `Φ(t)=t⁴/12`, `U(t)=t²/2`, `x=2`, `y=1` give `B_Φ(1,2)=17/12>9/8=½d_U(2,1)²`, a gap of `7/24`. The reversed divergence is `11/12`. The recorded PDF hash is `7bff45f19d276bbff79aa664a6759422fff576bcb397b267e3a1a84491ceafe9`. The source's path convention does not impose endpoint ordering in the inspected setup. Thus the orientation qualification is substantive, while a claim about every version of the paper would exceed the evidence.

LA-04 correctly retains established antecedents for the coordinate, centroid identities, Bregman agglomerative trees, augmentation, polynomial needles, factorization, and moment/spectral machinery. Those identities do not by themselves imply the project's particular uniform quartet, last-two-capacity, or all-capacity quantitative conclusions. Conversely, independently proving a combination does not establish that nobody previously proved it. The first-pass proposition-by-proposition classification remains in force without promotion of “not located” to “new.” The inspected Kroó–Szabados lower-tail issue also remains a source-local finding; the project uses independently derived estimates.

The limited 2025–2026 search and its access gaps remain exactly as documented in [ACCESS_LOG.md](ACCESS_LOG.md). No additional source retrieval or expanded priority search occurred during this response adjudication. Mathematical closure therefore neither completes the unavailable original-text checks nor supplies a publication-level novelty verdict.

Finally, the coordinator proposes future citation and wording changes. This adjudication accepts those proposals; it does not assert that an old manuscript already contains them. A subsequent edited artifact should cite the directly inspected Lin version for the content checked, retain the journal-access limitation, attribute the Gzyl coordinate without importing the challenged unrestricted comparison, and preserve the non-priority language. The requested audit can report the dependency issues as closed now, while tracking those editorial changes and bibliographic questions separately.

## Evidence identity

- Response read: `author_responses/LITERATURE_RESPONSE.md`, SHA-256 `eb2db1fdca457fab2049f47812b87769a288bc751cfaba76f6bde1efd88abcd6`.
- Independent transfer report read: `reviews/stochastic_allcap_first_pass.md`, SHA-256 `4229efa1ba5838e1de4e11183ff113513f0a47ae423cf0aa3fa686bec529a64f`.
- Frozen literature record verified against `FIRST_PASS_FREEZE.json`, dated `2026-10-07T22:07:58.452310+00:00`: all five listed file hashes and byte counts match.
- No external contact, source-file modification, or first-pass revision was made in this adjudication.
