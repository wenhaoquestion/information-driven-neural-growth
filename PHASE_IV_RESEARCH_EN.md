# Phase IV — Research beyond the current evidence gate

## Commission and authorship

Continue the existing research project through substantial new theory, actual experiments, and a detailed English LaTeX manuscript. At the same time, prepare the existing findings for a defensible preprint release following `PUBLICATION_STRATEGY_EN.md`. These are related but distinct workstreams: editing a paper is not a new scientific result, and new research need not wait for every old manuscript to become publishable.

Use exactly:

- Author: **Wenyu Huang**
- Affiliation: **University of California San Diego**

No department, laboratory, advisor, coauthor, degree, funding, email, or ORCID is supplied. Do not invent them. Do not change authors of cited works, including other researchers named Huang. Do not assert author verification that has not occurred. Do not upload, submit, publish, contact reviewers, select a binding license, or spend additional money without authorization.

## Current drafting scope

Do not draft or insert an AI-use disclosure, related acknowledgment, or placeholder in this stage. The author will supply that material separately later. This supersedes the earlier instruction to prepare it now. Preserve the scientific evidence, execution logs, and reproducibility records.

## 1. Intellectual freedom and the original motivation

The motivating question is whether information available to a neural learner can guide useful structural adaptation, such as growth, splitting, reorganization, or changes at another appropriate level of representation. Entropy and single-neuron division are inspirations, not conclusions you are required to prove.

You choose the next question, model class, mathematical framework, operations, and experimental program. Neither information-theoretic notation nor a successful new neural algorithm is compulsory. Pursue a genuinely important result, including a substantive negative theorem or a justified change of abstraction. Do not use this freedom to settle for a trivial result or drift into an unrelated problem.

A productive default direction is:

> How can a trained, structurally adaptive learner acquire and retain useful evidence without repeatedly wasting labels or making statistically unjustified commitments, while improving an explicitly defined risk–capacity–data–computation tradeoff?

This is a suggested research priority, not a fixed thesis. Independently explore alternatives before choosing a main line. A deeper result about representation reorganization, information access, or the earlier hierarchy problem can be preferable to an elaborate but uninformative controller. Explain the scientific reason for a pivot.

Aim for the significance, precision, and evidential strength of leading research. Do not convert that ambition into a claim of acceptance, first priority, or proven novelty. Do not generate a fourth paper merely because this is the fourth work phase.

## 2. Recover the actual evidence, not the preceding chat's confidence

Read the three supplied manuscripts and inspect source code, LaTeX, bibliography, raw outcomes, configurations, audit records, and status files actually available in the existing project. Preserve the baseline; work in a new directory or appropriate version-control branch without overwriting results or uncommitted work.

The supplied PDFs are:

- **P1:** `irreversible_representation_growth.pdf`, *The Price of Irreversible Representation Growth: Sharp Four-State Obstructions under Logarithmic Loss*.
- **P2:** `realizable_neural_growth.pdf`, *From Represented Information to Realizable Neural Growth: Observation Limits, Singular Positive Splits, and Finite-Sample Tests*.
- **P3:** `repeated_neural_growth.pdf`, *The Cost of Evidence in Repeated Neural Growth*.

They are project manuscripts, not externally certified results. The prior assistant's novelty ratings and statements that an equivalent result was not found are provisional search impressions, not evidence of worldwide priority. Existing source notes likewise need checking where they become load-bearing.

P3 reports these findings:

- Propositions 3.1–3.2 and Theorem 3.4, pp. 3–5, connect paired Brier-risk gain and prediction movement to testing difficulty through standard identities and testing tools.
- Theorems 4.1–4.2, pp. 6–8, separate a restricted paired-loss-only evidence interface from shared evidence for precommitted local ReLU modules. The modules are supplied. This is not a minimax theorem for arbitrary neural learners or unrestricted historical data.
- Proposition 5.1, p. 10, provides conditional validity for accepted checkpoints under fresh, independent audits. It does not prove that useful proposals will be discovered or accepted.
- Section 6.1, p. 11, states that audit blocks are never returned to the fitting loop; the latter remains at 2,048 labels.
- Section 6.3, pp. 12–16, reports repeated trained growth but no general superiority of residual proposals; retrospective fixed-capacity and full-label-pool controls limit efficiency claims.
- Section 7, pp. 16–19, replaces a conservative empirical-Bernstein gate with an established betting test. It obtains more growth at the same audit-label budget, with more subsequent training compute. The test restarts for each new prediction pair, and the result does not implement the shared-evidence theorem.

Inspect the relevant claims, code, and figures yourself. Do not take failure of one gate as confirmation of an information-theoretic lower bound. Do not take a positive gate comparison as proof that a neuron information score is effective.

## 3. First deliver a real novelty audit, then pursue new mathematics

Build a theorem-level map, not a keyword survey. For every candidate central result, compare exact assumptions, information access, constants or rates, proof ideas, and conclusions against primary sources. Search equivalent formulations across constructive neural learning, adaptive model selection, online testing, bandits, reusable holdouts, and statistical decision theory as relevant.

In particular, determine whether:

- The movement/gain result is a new theorem, a useful specialization of existing variance-sensitive testing, or an elementary corollary.
- The K-scaling separation reveals something specifically neural or implements a classical information-discarding example using ReLUs. Remove the neural terminology mentally and identify what remains new.
- A proposed improvement over P3 is already implied by general conditional validity, stability, sequential inference, or known resource-allocation results.

Search leads whose metadata were checked while preparing this brief, but whose full proofs require independent comparison, include:

1. Amoukou, Mishra, and Veloso, *Correcting Split Selection in Online Decision Trees via Anytime-Valid Inference*, arXiv:2605.31239, submitted 29 May 2026.
2. Zijie Huang, *Self-Certification of Representation Adequacy: Sequential Certification at Minimum Task Loss*, arXiv:2608.02267. The project cites v1; metadata now records v2 dated 12 September 2026. Compare versions and cite the one actually read.
3. Ding, Li, and Sun, *A Geometric Characterization of the Stationary Plateau for Two-Layer Neural Networks*, arXiv:2606.04327.
4. Nakatani and Hashimoto, *Brier-UDAM for Paired Prediction-Rule Comparisons: Latent-Risk Interpretation, Observable Contrasts, and Inference*, arXiv:2609.06945. Do not presume equivalence from a related title.

Also independently inspect the foundational sources actually used in P1–P3, including Cascade-Correlation, AdaNet, splitting steepest descent, Growing Tiny Networks, Kaufmann–Cappé–Garivier, Maurer–Pontil, and bounded-mean betting. This is a starting point, not an exhaustive list or a required fixed bibliography.

Read main theorem statements and proofs of the closest papers. A relevant abstract is a lead, not a completed theorem comparison. Record inaccessible or ambiguous references. Search current versions, but preserve original dates and precise version attribution. Do not repeat unverified claims about a conference acceptance or a historical first.

Let results survive an adversarial question: what would a well-informed reviewer say was already known? State the true increment after answering that question. If no substantial novelty remains, reframe the work honestly and pursue a stronger question rather than improving the rhetoric.

## 4. A high-priority diagnostic: release old audit labels into future training

Investigate the following as a diagnostic baseline before attributing P3's limitations to unavoidable information costs. It is a suggested low-cost experiment, not a prescribed main contribution.

At event t:

1. Construct and fit all candidate branches using history available before the fresh audit.
2. Draw or reveal an independent audit block A_t and make the specified commitment.
3. Only after that decision is complete, permit A_t to enter the fitting data for future events.
4. Fit later candidates using this expanded historical data, and audit them using genuinely fresh future blocks.

P3's Proposition 5.1 conditions on earlier history, so this looks compatible with the same fresh-audit argument. Verify the exact measurability, data flow, and implementation rather than assuming it. Do not change the currently committed predictor through an unaudited training step and still claim its risk is protected.

This observation is likely a straightforward conditional-validity corollary. Do not present it alone as a deep new theorem. Its scientific use is to diagnose the cost of permanently withholding observed labels from fitting and to supply a stronger online control.

Explicitly distinguish:

- **Historical labels reused for fitting:** the next candidate may depend on old labels, but its new certificate uses independent new evidence.
- **Historical labels reused as certification evidence for a new adaptive candidate:** this creates a different selection/dependence problem that requires an additional argument.

Likewise, an old e-product cannot simply be continued after the tested predictor changes. Reusing training information is not automatically transferring statistical evidence about the new hypothesis.

## 5. The substantive research beyond that diagnostic

Discover a result that goes beyond a correct implementation of an already known test. Possible lines include legitimate transfer of evidence between related but adaptively changing predictors; sufficient retained summaries for later actions; how information lost in an observation interface controls extra cost; or a principled allocation of labels among fitting, proposal discovery, and certification. These are examples, not an exclusive menu.

Do not assume the answer must be a theorem of perpetual non-increasing risk. A no-harm certificate can be too conservative for exploratory learning. If you adopt a different objective, such as a cumulative resource-constrained criterion or a controlled probability/magnitude of harm, specify it precisely and evaluate it honestly. Do not quietly replace P3's guarantee with a weaker one while keeping the old language.

If continuing the K-cost analysis, identify which assumptions are necessary and how realistic historical information or additional observations change the result. A lower bound with an interface designed to discard exactly the useful data is not automatically a statement about neural structural complexity. Seek a useful characterization or a meaningful extension, not a relabeled example with more modules.

If choosing the hierarchy branch from P1, pursue a genuinely new mathematical question such as a sharper worst-case bound, a structural characterization, or a quantified reorganization tradeoff. The specific open questions in P1 are not instructions to keep the old proof strategy. Do not attach a neural implementation to such a theorem without establishing the correspondence.

New theory must have complete assumptions and proofs, independent counterexample attempts, and comparison with the strongest relevant prior result. Clearly separate population, oracle, finite-sample, computational, and actually trained guarantees. Do not claim a joint lifetime guarantee from a fixed-comparison bound after arbitrary search or stopping.

## 6. Experiments that answer the remaining attribution question

Design experiments around the selected contribution. For the evidence/learning route, begin by recovering representative P3 results, then use new held-out experimental seeds and a frozen analysis plan for new comparisons. Preserve all historical results and exploratory failures.

A useful core comparison, adaptable to the chosen question, distinguishes:

- The original process with audit data permanently excluded from fitting.
- A process that releases completed audits for future fitting while keeping each current audit fresh.
- Random structural proposals using the same fitting/data-release/gating protocol.
- Fixed-capacity online learners receiving the same labels at the same times, with credible matched-compute or tradeoff comparisons.

An offline learner given the entire future label pool is a diagnostic upper-resource alternative, not an identical online information protocol. Avoid letting different label arrival, optimizer persistence, batching, or hidden tuning budgets explain the purported contribution.

Charge all purchased or observed labels once when counting unique labels; separately report repeated accesses, training work, candidate search, rejected branch fits, audit evaluations, and inference capacity. Larger fitting pools change both optimization and computation: define what is matched, and show resource frontiers when simultaneous matching is impossible. Include a competent fixed model without arbitrarily matching it to a weak optimizer.

Evaluate long enough to distinguish optimization head starts from durable improvements. P2 and P3 already show why short-budget wins can mislead. Do not choose the evaluation horizon after looking at which method wins.

For a practical claim, use more than the exact hand-crafted cases that motivated the theorem. Choose additional tasks for scientific reasons. A modest relevant public dataset may help, but a large benchmark is not compulsory for a purely theoretical result. Give the controller no latent factors, population posteriors, future labels, or evaluator output unless explicitly part of its allowed information.

Record structural events, accepted and rejected branches, post-training outcomes, and cumulative costs. Use independent runs as replicates; do not count time points or candidate proposals within a run as independent evidence. Correctly label exploratory findings and account for multiple comparisons where a confirmatory claim needs it.

A failure to outperform random proposals or a strong fixed learner is an informative result. It does not justify selecting only favorable tasks or asserting that every possible information-based method fails. Make the empirical conclusion match the implemented mechanism.

## 7. Two coordinated workstreams

### A. Existing-results release preparation

Follow `PUBLICATION_STRATEGY_EN.md`. Audit the actual contribution and proof dependencies, rewrite for an external reader, prepare clean source packages, and identify author-review blockers. The default editorial plan is two research lines, not three chronological reports and not one concatenated collection. Do not delay a self-contained, audited result merely because unrelated future research is unfinished.

### B. Open-ended new research

Conduct substantive new theory and computation. Preserve the full intellectual freedom above. Do not end after literature notes or a proposal. A publication audit may expose a new question or disprove the intended contribution; adapt the research accordingly and save the evidence.

Use independent subagents when genuinely available: some should explore from the broad motivation without receiving the lead agent's preferred answer; others can attack novelty, proofs, data flow, experimental attribution, or implementation. Keep independent edits separated and integrate critically. Do not equate agent consensus with proof or claim tools/settings you did not actually use.

## 8. Deliverables and operational boundaries

Produce actual artifacts:

- A substantive English LaTeX research manuscript, complete proofs, verified bibliography, genuine figures, and a compiled and visually inspected PDF where tools permit.
- Reproducible code, raw outcomes, configurations, seed records, event/data-access records, tests, and figure-generation commands.
- A theorem-level novelty and dependency assessment with precise source locations and unresolved overlaps.
- A publication-organization decision and clean proposed release sources, with author metadata awaiting the author's approval.
- A Chinese explanation of what is new, what failed, what is proved or merely observed, and how the result advances the original curiosity.
- A concise `STATUS.md` that records what actually ran, what was checked, current artifact paths, and the next precise step.

Use source files if available; reconstruct only what is necessary when only PDFs are supplied, and label reconstruction. Do not silently invent original code or claim reproduction of inaccessible runs. Prefer isolated project-local environments. Inspect current hardware rather than assuming access to a previously mentioned remote GPU.

Additional paid services, paid APIs, rented compute, external uploads, account actions, publication, or correspondence are not authorized. No blank field grants unlimited resources. At a genuine execution boundary, save work and a precise continuation state; do not claim unattended operation after execution ends.

Before any public release, the author must approve the actual manuscript, authorship, affiliation, licenses, and submission metadata. Maintain a checklist for that review; never pre-fill “author verified every proof” or “ready for submission” as an accomplished fact.

## Start

Recover the project, verify the load-bearing foundations, and pursue real new work. The scientific path is open. The required standard is evidence: a precise contribution, complete arguments, actual execution, fair comparisons, and an honest account of what remains unknown.
