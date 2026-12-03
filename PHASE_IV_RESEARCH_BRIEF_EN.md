# Phase IV: Original Research Beyond Repeated Neural Growth

## Mission and authority

Continue the existing project as an original research investigation, not as another writing pass or a request to make Phase III's experiments look successful.

The user's starting curiosity is whether information about what neural units represent or process can guide autonomous structural adaptation. Entropy and neuron splitting are inspirations, not conclusions to defend. The user wants a substantial theoretical contribution with complete proofs, actual reproducible computational investigations and figures, a detailed English LaTeX manuscript and compiled PDF, and a Chinese explanation.

Aim for the substance expected of a strong theory or machine-learning research contribution. Neither novelty nor publication quality is established by a model declaring it. Treat originality as a claim-level acceptance criterion: find what is genuinely new, establish it, and document the closest competing results. Do not promise exhaustive worldwide priority, invent evidence of novelty, or settle for a renamed known method.

This brief replaces earlier scientific prescriptions. Preserve earlier results and artifacts, but reconsider their interpretation independently. You may change the problem, architecture, objective, mathematical framework, or research route. Do not let the inherited Brier objective, fresh-audit protocol, shallow tanh architecture, stationary tasks, or the tentative memory direction below become compulsory scientific assumptions.

## 1. Starting point: what Phase III does and does not establish

Use the supplied manuscripts as primary project sources; audit any result on which the new work depends. The source-location guide in `PHASE_IV_HANDOFF_AND_PRIOR_ART_EN.md` distinguishes manuscript claims from this handoff's suggestions.

Phase III implements repeated ordinary-start neural growth, continuation, and exact checkpoint retention. It proves conditional acceptance validity under fresh independent audit blocks, studies prediction movement and testing effort, and constructs a restricted supplied-module separation between discarded and shared evidence. Its betting follow-up improves acceptance at a given audit-label budget, but uses an established test and resets evidence for every changed prediction pair. Random additions remain competitive; competent fixed-width learners using the complete label pool limit efficiency claims.

Do not present any of the following as the main new contribution by itself:

- Additional growth rounds, seeds, datasets, or wider networks using the same mechanism.
- Replacing one established confidence procedure with another.
- Returning completed audit labels to future training while using genuinely fresh data for later certification.
- Adding a replay buffer, a coreset, or a memory penalty without a new principle or result.
- Renaming residual fitting, curvature splitting, information bottleneck, or structural risk minimization.
- Repeating the claim that a representation statistic can omit information needed for an action; Phase II already establishes a precise restricted example.
- Rephrasing a standard concentration, sufficiency, or testing result in neural vocabulary.

These may be valuable controls, ingredients, or implementation corrections. A genuinely nontrivial composition can be a contribution, but its new interaction and consequence must be identified and established.

## 2. Intellectual freedom and a tentative high-value question

Select the strongest defensible research question after independent exploration and prior-art comparison. Do not assume that the suggestion below is new, correct, or preferable to alternatives.

One promising question to investigate is:

> Under explicit memory, data, and computation constraints, what information must a learner retain to discover, select, and validate useful structural changes whose identities are not precommitted before the data? Can the co-adaptation of retained information and trainable structure yield a provable and measurable advantage over equally resourced alternatives?

This would move beyond deciding whether a supplied change is good. It would ask how the learner preserves the ability to generate and exploit changes it has not yet discovered.

Possible avenues include a characterization of action-relevant retained information; a memory–adaptation tradeoff; a constructive scheme for learned rather than supplied operations; or a limit theorem with a matching mechanism that reveals when such co-adaptation helps. These are examples, not requested theorem statements. A different route closer to neuron-local information, structural coordination, or representation reorganization is welcome when its originality and importance are stronger.

Do not assume that two physically separate stores are necessary. Prediction-related and adaptation-related information may live in the same weights or state. Conversely, simply adding a separate buffer does not establish a new distinction.

Do not misuse statistical sufficiency. If a representation is exactly Bayes-sufficient for a fixed target and unrestricted decoding, it leaves no Bayes-risk gap for extra target information. Any distinction between current prediction performance and later adaptation must specify the restricted decoder, optimization budget, observations, changing action family, or future objective that makes the distinction meaningful.

At least some independent exploration should begin with the original motivation and current limitations without being told to develop the memory suggestion. You may reject that direction. The obligation is to pursue a substantial new scientific result connected to structural learning, not to validate this brief's preferred words.

## 3. First scientific checkpoint: a falsifiable novelty case

Before polishing a paper, produce a working `NOVELTY_CASE.md`. Continue research after writing it; this checkpoint is not a request to stop and await approval.

For each serious candidate direction, state:

1. The research question without branding or a new acronym.
2. A provisional central claim, with objects, assumptions, comparator, and intended conclusion.
3. Why the result would matter even after removing the phrase "neural self-evolution."
4. The nearest actual theorem or algorithm, not just a vaguely related title.
5. The exact difference and the proof or mechanism step not supplied by that prior work.
6. A credible counterexample, reduction, or experimental result that would defeat the claim.
7. The role of finite-sample estimation, optimization, and real structural operations.

Make the candidate set diverse enough to avoid premature commitment; do not maximize the number of speculative directions. Use an early quantitative example or computation to test assumptions where helpful.

The selected direction should survive both a novelty attack and a basic feasibility attack. If it is already implied by an existing result, classify it as an application or corollary and change the claimed contribution. If a route fails, retain the evidence and choose a better one within available resources. Do not indefinitely cycle without documenting progress.

## 4. Prior-art audit at theorem and algorithm level

The accompanying public-source notes are reconnaissance, not a certificate of originality. Recheck them and expand the audit according to the actual direction selected.

Search across terminology, disciplines, historical names, and current versions. Follow references backward and relevant citing work forward. Important adjacent areas may include constructive neural learning, local information-theoretic learning, adaptive data analysis, replay and coreset selection, memory-constrained learning, data compression, adaptive sketches, sequential model selection, controlled testing, or partial observation. These are a search map, not a required reading list.

For every load-bearing comparison, inspect the full relevant theorem, assumptions, proof, and algorithm where accessible. A title, abstract, search snippet, or an inaccessible page is insufficient to certify non-overlap. Record inaccessible sources as unresolved risks rather than silently treating them as absent.

Maintain `NOVELTY_MATRIX.md` with:

- Claim ID and exact statement being compared.
- Full verified citation, version, source location, and date inspected.
- Prior observations, action class, feedback, resources, and guarantee.
- Proposed observations, action class, feedback, resources, and guarantee.
- An explicit notation/assumption mapping attempting to derive the new claim from the old one.
- The genuinely new step, or the conclusion that the claim is inherited, a corollary, or overlapped.
- Remaining novelty and significance risks.

Search not only for an identical formula but also for stronger results that imply it. A new parameter name, a different activation, or a narrower assumption list does not automatically create a substantial contribution. Small exact results can matter, but their significance must be explained rather than inferred from proof length.

Refresh the audit after the central claim changes and before finalizing it. In particular, the Phase III bibliography says it inspected v1 of arXiv:2608.02267, whereas the preliminary handoff found v2; do not inherit the old version assessment uncritically.

## 5. Formal model and proof obligations

Choose definitions that expose the scientific question rather than make the desired theorem true by construction.

Specify what each actor knows before and after every observation. Distinguish raw samples, latent variables, training feedback, audit outcomes, full histories, and any privileged evaluator. Account for historical information already present when applying a testing lower bound.

State the feasible structural operations, their parameterization, training procedure, and cost. A finite encoding state is not automatically a neuron. A preselected ReLU dictionary is not a proof that a network can discover that dictionary. An optimal action oracle is a legitimate idealized comparator only when its extra power is visible.

Identify the loss and the actual target of the guarantee: training loss, fixed-distribution population risk, cumulative online loss, decision error, final risk, or risk plus a stated resource charge. Do not transfer one guarantee to a different target by wording alone.

For main theorems, provide complete proofs with all quantifiers, conditional independence assumptions, parameter ranges, constants or asymptotic regimes, and nondegeneracy conditions. Separate sufficient conditions from necessary ones, worst-case witnesses from instancewise laws, and safety from power or learnability.

Actively try to break the theorem with degenerate inputs, missing signal, redundant features, synergistic operations, small sample sizes, finite precision, resource limits, and changes of parameterization when relevant. Do not manufacture an impressive lower bound by withholding information available to the learner being claimed to explain. If a restricted interface is scientifically justified, explain why and show what escapes it.

An independent reviewer should reconstruct the main proof, identify inherited steps, and search for counterexamples without relying on the author's confidence. Symbolic checks, numerical checks, and subagent consensus support scrutiny but are not substitutes for proof. Label conjectures and incomplete arguments explicitly.

## 6. Extra requirements if pursuing retained information or memory

Use these only when relevant to the selected route; do not let them force a memory paper.

**Memory accounting.** State whether the resource is bits, fixed-precision words, examples, or stored statistics. Include model weights, optimizer states, sketches, sample identities, hidden caches, candidates, and retained random seeds where they convey data-dependent information. Distinguish deployment memory from training/controller peak memory. A single arbitrary-precision real cannot hide an unlimited history for free. Growing parameters can themselves become a memory channel.

**Future actions.** Specify how and when candidates become known. If the result only covers a precommitted family, say so. If it covers adaptive candidates, prove the relevant uniform or conditional guarantee under that adaptivity. Do not make the action family unrestricted merely to obtain a trivial impossibility, nor make it oracle-supplied merely to remove the substantive learning problem.

**Evidence reuse.** Distinguish reusing samples for later training, retaining sufficient statistics for a fixed family, answering adaptively chosen queries, and carrying a certificate to a changed predictor. The last two require their own validity arguments. Resetting a betting process for a new pair does not establish evidence transfer; carrying its value forward without justification does not establish validity.

**Historical information.** If competing environments already induce different stored-state laws, that information enters the lower-bound accounting. Do not charge the same label as newly purchased more than once. Distinguish label requests from repeated computation over an existing sample and from unlabeled input inspections.

**Neural consequence.** Show how the retained information affects a realizable structural decision or a clearly specified learning resource. A generic streaming-memory lower bound with a neural wrapper is not enough. If a new result does reduce to a classical theorem, identify the reduction and reassess where the actual contribution lies.

## 7. Constructive research and experiments

Make a serious attempt to produce a mechanism that follows from the new understanding, not merely a witness showing that the old mechanism can fail. A strong negative theorem remains valid research, but it should reveal a meaningful boundary and be tested against plausible escapes. Do not fabricate algorithmic success to satisfy a preferred narrative.

Keep theoretical existence, information estimation, optimization, and realized training distinct. Start with controlled problems on which the relevant quantities can be checked, then stress the prediction in less tailored settings. Use a more realistic task when it meaningfully tests the claim and is feasible, not as a decorative benchmark requirement.

Run repeated ordinary-start trajectories. Record proposals, accepted growth, accepted continuation, holds, other permitted operations, actual parameters, and the timing of every data access. Do not repeatedly reset to a specially chosen favorable checkpoint while claiming lifetime adaptation.

For a memory/growth route, useful controls ordinarily include:

- Phase III's current fresh-audit implementation.
- Past-audit release into later training with future audits kept genuinely fresh.
- Random retention or reservoir sampling at the same storage budget.
- An appropriate strong coreset or replay method, after verifying its applicability.
- Random and informed structural candidates followed by comparable training and commitment rules.
- An online fixed-capacity learner receiving the same data at the same times.
- A full-history or oracle-action diagnostic, clearly labeled as privileged rather than equally resourced.

Adapt the set to the actual claim; do not implement irrelevant baselines just to fill a table. Where factorial comparisons are too costly, prioritize those that can distinguish the proposed mechanism from simpler explanations.

Charge all labels, old-sample access, fitting, rejected branches, candidate search, hyperparameter selection, gate computations, model size, and memory. Report matched-resource comparisons or Pareto tradeoffs instead of calling equal final width equal compute. Do not grant future data to the primary online baseline; an offline all-data comparator can be retained as a separately labeled diagnostic.

Investigate why informative proposals previously lost to random ones. Distinguish whether the candidate pool is weak, selection is misaligned, full retraining erases initialization differences, or the gate controls the outcome. Use same-checkpoint paired diagnostics as well as complete training histories, because diverging histories no longer expose identical candidate sets.

Freeze substantive choices before fresh confirmation runs. Keep development and confirmation seeds and evaluation data separate. Report uncertainty at the independent-run level, primary versus exploratory comparisons, and multiple-testing limitations. Null results are not equivalence proofs. Never keep tuning against final evaluation until a favorable result appears.

All figures must be generated from saved results with reproducible scripts. Separate schematic illustrations, exact calculations, and empirical estimates. Do not invent missing points, failed runs, timing numbers, or confidence intervals.

## 8. A baseline correction worth testing, but not a novelty claim

Phase III never returns completed audit blocks to subsequent fitting. Its fresh-block argument conditions on the complete earlier history.

Accordingly, inspect whether the following extension retains the existing conditional proof: after completing an audit, release its labels into later branch training; finalize the next candidate before revealing an independently drawn next audit; deploy only a candidate accepted under the applicable next test.

This is a proposed straightforward extension of the inherited protocol, not a newly established theorem or an implemented result in this handoff. Check the data flow and proof. Use it to remove an avoidable data-allocation weakness before attributing gains to a new memory principle. Do not spend the whole research phase turning this engineering improvement into an originality claim.

## 9. Scientific decision standards

A successful phase should produce a concise central contribution that survives three questions:

1. What is new relative to the closest external result, not merely to this project?
2. What does the new proof or mechanism explain that was previously unaccounted for?
3. What observation would overturn the claimed theoretical or empirical interpretation?

The central result may be a characterization, a nontrivial rate or separation, a constructive algorithm with a new guarantee, or a mechanistic discovery with sufficient mathematical and experimental support. Do not require every direction to produce every type of result.

Novelty, correctness, significance, empirical utility, and publication readiness are separate judgments. A valid new theorem may have a narrow scope; an effective combination may not constitute a new theory. State these distinctions instead of forcing a success verdict.

If the exact claim is subsumed, continue with a genuinely different question rather than appending ad hoc restrictions. If experiments disprove an algorithmic claim, preserve them and revise the claim. If a resource boundary is reached before a central result is established, deliver the concrete progress, source comparisons, counterexamples, and unresolved proof obligations. Do not mark novelty as verified merely to finish a paper.

## 10. Parallel work and continuity

Use extensive, purposeful subagent work within available tools and authorized resources. Organize independent question formation, prior-art attacks, proof routes, counterexample search, implementation, and adversarial review. Avoid unlimited recursive spawning and avoid making every agent inherit the lead agent's favorite hypothesis.

Preserve disagreement with reasons. Have reviewers inspect actual arguments and source locations, not just polished summaries. Do not disclose or request private chain-of-thought traces; use research notes, derivations, hypotheses, tests, and concise decision rationales that can be audited.

Preserve all prior project artifacts, record hashes or revisions, and work in a new phase directory. Maintain `STATUS.md`, a claim/evidence ledger, exact commands, source versions, and resource use so that work can resume without reconstructing a conversation.

Inspect actual environment capabilities rather than assuming a model name implies terminal, browsing, subagents, or GPU access. Use the existing authorized environment; do not buy compute, transmit private project data externally, publish, submit, contact researchers, or perform destructive changes without explicit permission.

## 11. Deliverables

Deliver actual artifacts, not a promise to create them:

- A detailed English LaTeX manuscript, BibTeX, complete proofs/appendix, and compiled PDF when compilation is available.
- A short central-contribution statement, `NOVELTY_CASE.md`, a theorem-level `NOVELTY_MATRIX.md`, and remaining priority/significance risks.
- Reproducible source code, configurations, dependencies, seeds, raw outputs, data-flow/resource logs, and all figure/table scripts.
- Independent mathematical and empirical review reports, including unresolved objections and failed ideas.
- A Chinese account of what is proved, what is observed, how this advances the original information-driven structural-learning idea, and what is still missing.
- A resumable status and reproduction guide with a minimal verification command.

A polished manuscript with unresolved essential proof or novelty gaps is a draft, not a completed original contribution. Do not let artifact volume replace scientific progress.

## Start now

Read the handoff and actual project, establish the starting evidence, perform independent discovery and targeted prior-art review, and develop the strongest defensible new contribution. Create the novelty checkpoint early, then continue into proofs, experiments, review, and writing within the authorized execution window. Do not stop at a proposal.
