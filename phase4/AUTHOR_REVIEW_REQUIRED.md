# Scientific author-review checklist

Author: **Wenyu Huang**  
Affiliation: **University of California San Diego**

Every box below is deliberately **unchecked**. Execution records and internal reviews are evidence for the author's assessment; they do not establish that the author has personally verified or approved a claim. Complete this checklist against the current PDFs and source hashes in `ARTIFACT_MANIFEST.json`.

## Contribution and organization

- [ ] Decide whether the two-line organization in `PUBLICATION_MAP.md` is scientifically appropriate.
- [ ] Review `NEW_CONTRIBUTIONS.md`; distinguish the new finite theorem from editorial preparation, historical reruns, standard inference corollaries, and new empirical findings.
- [ ] Decide whether the evidence candidate has sufficient contribution for release, or should first incorporate selected new findings from the separate research report.
- [ ] Keep the P2 observation/geometry notes available without implying that every phase warrants its own paper.

## Finite-representation proof review

- [ ] Verify the definitions of total Bayes log loss, excess loss, admissible hard-cardinality representations, deterministic refinement, and stochastic Markov refinement.
- [ ] Check the complete four-state construction, full-support perturbation, asymptotic limits, all deterministic partitions/chains, and claimed minimal source/target sizes.
- [ ] Check the stochastic random-function reduction, lower bound, and matching family construction; distinguish a family-specific leading constant from the unknown universal coefficient.
- [ ] Independently derive the new entropy perturbation lemma, including the scalar inequality, weighted gradient, zero entropy, and zero target probabilities.
- [ ] Verify the one-sided regrouping proof, source-cell distortion term, duplicated posterior bound, weighted Hellinger step, and the empty-cell and zero-optimum cases.
- [ ] Verify the balance giving `2 + 2 sqrt(3 + log(1/gamma))`, its simultaneous capacities-two/three quantifier, and its transfer to total loss and stochastic hierarchies.
- [ ] Verify that the lower family establishes the matching worst-case **order**, while its absolute losses vanish; check the limits as `gamma` tends to zero.
- [ ] Review the general convex-loss extension and its exact regularity assumptions; do not silently extend an excess-loss statement to total loss.
- [ ] Assess the closest primary sources and broader weighted-entropy/hierarchical-quantization literature before making a priority claim.

## Evidence and retained-moment theory

- [ ] Check all Brier identities and concentration constants, including ranges, error allocations, zero variance/residual cases, and stopping assumptions.
- [ ] Verify that each lower bound states the exact information available before and during the test. Include historical distinguishing information in KL accounting where applicable.
- [ ] Check the supplied-module serial/shared separation and zero-coordinate-count behavior. Do not interpret it as a lower bound for the trained learner with unrestricted historical fitting data.
- [ ] Verify the current-audit independence condition using the full pre-audit sigma field, including candidate/proposal randomness, and exact checkpoint holds.
- [ ] Check the exact minimax ambiguity LP duality and all quantifiers over compatible moments, label laws, and estimators.
- [ ] Check the residual upper bound and the symmetric-pair lower construction under known finite input law, exact population moments, small margin, and almost surely terminating tests.
- [ ] Check the finite-history simultaneous region, adaptive coefficient validity, and the distinction between a precommitted dictionary and a dictionary fitted on the same historical labels.
- [ ] Retain attribution to established control-variate, convex-duality, sequential-testing and betting methods; assess whether any stronger external novelty claim is justified.

## Experiments and inference

- [ ] Read each frozen protocol and distinguish development, confirmation, inherited experiments, and explicitly post-hoc controls.
- [ ] Reproduce selected raw trajectories and plotting outputs in a new directory; inspect the stored arrays, parameters, optimizer states, access ledgers and candidate/audit ordering.
- [ ] Review the parameter–example update proxy and the separately reported candidate search, audit prediction, betting, label access and retained inference capacity. It is not a match of FLOPs, elapsed time, memory, or optimizer steps.
- [ ] Check that released audits become fitting data only after the current decision; the final audit cannot affect fitting before the final checkpoint.
- [ ] Check paired seed-level intervals and their descriptive, non-multiplicity-adjusted interpretation. Time points and individual candidate branches are not independent experimental replicates.
- [ ] Preserve null and adverse controls: residual versus random uncertainty, stronger fixed26 risks on interaction/radial tasks, and ungated-tail qualifications.
- [ ] Review finite-state R1 oracle access versus finite historical labels and the post-hoc full-pool/shrunken controls; no oracle resource advantage should be advertised as a realized neural efficiency result.
- [ ] Check R2's adaptive selection mechanism, null ground truth and pointwise error interpretation. Zero observed failures are not a proof of zero error, and the stress case is not a prevalence estimate for neural learning.
- [ ] Decide whether further tasks, seeds or resource measurements are needed before a practical structural-adaptation claim. The current record does not establish such a claim.

## Sources, identity, artifacts and release

- [ ] Inspect the version-specific primary-source audit, quotations/formulas actually used, bibliography metadata and external author names.
- [ ] Confirm the supplied author block and PDF metadata use only the supplied name and affiliation.
- [ ] Review all current PDFs visually, including equations, figure labels, tables and references; inspect the minimal source archives through a clean local build.
- [ ] Review original-preservation hashes and the exact replay scope in `STATUS.md`; do not attribute historical comprehensive audits to the present representative replay.
- [ ] Approve final scientific text, title, abstract and provisional category suggestions only after substantive review.
- [ ] Separately decide whether and where to authorize public release. Any license, contact information, identifier, portal requirements and submission action remain unchosen/unperformed here.

No checked box, approval, author verification, or external peer review is inferred from the existence of this file.
