# Final scientific review of the Phase 10 Chinese result

**Verdict: PASS.** The revised `PHASE10_RESULT_ZH.md` accurately summarizes the reviewed upper proof, the frozen uniform-N lower proof, and the saved finite computations. No remaining scientific wording correction is required for the reviewed version.

Reviewed on 7 October 2026. The result note was read without modification; the coordinating agent applied the wording clarifications. This review wrote only this review file. No scientific experiment, proof build, installation, or training run was performed. A second independent read-only reviewer agreed on the quantifier and exact-identity distinctions. This is internal mathematical review, not external peer review or formal verification.

## Frozen version and source hashes

All hashes below are SHA-256 values computed from the actual current file bytes.

| File relative to `phase10_research_work/` | SHA-256 |
| --- | --- |
| `PHASE10_RESULT_ZH.md` | `3197a0548b63f51fbf4851d860699ce08c410540114d3b85cb7f3f599feda025` |
| `research/upper/top_two_quartet_reduction.tex` | `b09b9d92edefda640bf2a07bd90deac15514b4ec20d7f53626e0bd3a46cff470` |
| `research/adversarial/lower_embedding_subtask/uniform_N_far_anchor_embedding.tex` | `80e0830e85c9f110146d44f941ddec3bd9cb60e3eae6857b221ee5e2d90188fb` |
| `reviews/lower_independent_review.md` | `991688b4aa806271e9ab83addb75ac3b3f9d2aad01ac896316011288096a7a70` |
| `reviews/computation_review.md` | `8a82a0875f33486be0baa7b688278692a7093dd3b3534b17cb9121db3130be23` |

The lower source hash exactly matches the frozen-source hash in its independent PASS review. The Chinese note cites the stronger uniform-N far-anchor proof, rather than the earlier fixed-location construction whose degree threshold depends on N.

## Scientific claims checked

- **Quantifiers and constants.** The upper bound applies for every N≥3 and integer r≥2. The lower statement has one absolute threshold r₀ and constant 1/9216 for every N≥4 and every sufficiently large r. Source masses, posterior locations, and the generator may depend on N and r. The report correctly excludes N=3 from the growing lower bound: its capacities are 1 and 2 and its price is one. It consistently identifies r as curvature degree.
- **Uniformity in N.** The far-anchor distance depends on the smallest mass and may grow with N. The construction therefore keeps the anchor-pair penalty at least one without introducing an N-dependent degree threshold. It does not promise a fixed generator, minimum mass, or minimum posterior gap. The case N=4 is inherited; the new anchors are defined only for N≥5.
- **Upper reduction and exact identities.** Both flat denominators are preserved by the selected quartet restriction, while the deterministic hierarchy price satisfies domination. The fixed-C²-generator all-size deterministic supremum equals the quartet supremum. The exact deterministic equality for the constructed far-anchor sources is a distinct assertion with its own proof. The Chinese note does not replace either assertion by a stochastic exact-equality claim, or by equality for every arbitrary source and its selected quartet.
- **Stochastic consequences.** The stochastic upper bound follows from deterministic admissibility. The lower construction uses the two-level random-table rounding factor two. The report correctly states the same degree order for both models without claiming exact stochastic preservation under embedding.
- **At-most capacities and noncontiguity.** Capacity now explicitly means at most the stated number of nonempty cells. Contiguity is used for flat optimizers only; the hierarchy search and theorems allow noncontiguous cells. Compatible refinement justifies using exact capacities in the finite search and lower proof.
- **Vanishing absolute scale.** The bounds d⁴/16 and d³/2 are stated specifically for the normalized N≥5 construction and are uniform in N. The full-report-domain normalization uses the maximum curvature on the entire inverse image of [0,1], preserves degree and prices, and yields smooth strictly proper losses in [0,1/2]. The auxiliary anchor penalty also scales down. No nonvanishing absolute risk penalty is inferred.
- **Limits of the result.** Arbitrary two-budget and simultaneous-all-budget degree gaps remain unresolved. The note does not infer training, sample-efficiency, network-width, or generalization results from this capacity theorem.

## Finite evidence and wording repairs

The report accurately describes 300 finite parameter cases, 49 prices above one, 807 recorded optimal-choice combinations, and 67,860 compatible hierarchy candidates covered by exact minimization. It explicitly explains that the last number is candidate-space coverage, not a count of individual `max` evaluations. It also retains the limitation that the 807 total is a run counter whose individual combination records were not saved in the row table. The RGS cross-check is limited to N=4,5,6 as stated.

The strict N=7 example supports strict domination, not per-instance equality. The five rational padding checks support only those five values; the full 0<ε<1 statement is attributed to the separate analytic argument. The report correctly says that no stochastic numerical optimizer or far-anchor asymptotic numerical experiment was run.

Read-only final provenance checks reconfirmed that all three experiment source hashes equal their saved JSON `code_sha256` values and that each stdout log equals the corresponding JSON payload, with the main log's intentional omission of rows and examples. No experiment was rerun to make these checks.

The final version incorporates all requested precision repairs:

1. The introduction and contribution statement qualify the matching lower bound by N≥4.
2. The triple case distinguishes direct refinement when the cheapest pair is contained in the triple from the exchange needed otherwise.
3. The upper reduction and fixed-generator envelope retain the proved C² regularity.
4. The anchor construction separates N≥5 from the inherited N=4 case.
5. Capacities explicitly mean at most the specified number of nonempty cells.
6. The padding example specifies four original unnormalized masses equal to one, fixing the relative scale needed for ε∈(0,1).

This review freezes the Markdown content at the hash above. It does not independently certify Library delivery, the 3,285-file archive operation, backend model identity, or the PDF subsequently rendered from this content; those operational claims require their own receipts or build checks. No scientific blocker remains.
