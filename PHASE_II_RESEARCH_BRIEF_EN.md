# Phase II: Original Research on Information and Structural Adaptation

## Mission and continuity

Continue the existing research project rather than restarting it or merely polishing its current manuscript. The immediate starting artifact is `irreversible_representation_growth.pdf`, titled **The Price of Irreversible Representation Growth: Sharp Four-State Obstructions under Logarithmic Loss**. Inspect the actual supplied project to identify the authoritative manuscript, source code, data, bibliography, and research notes; do not invent files or assume they have been supplied.

The original motivating question was whether learning systems can use information about what their units represent or process to autonomously change their structure—for example, through division, specialization, growth, or other forms of reorganization. Entropy and individual-neuron splitting were initial inspirations, not conclusions to defend. The original interest included decisions based on information available to individual units, but neither a purely local controller nor a single-neuron description is mandatory if another level of analysis is scientifically better justified.

**The objective of this phase is a substantial new theoretical and experimental advance, with an explicit, honest account of how it advances that original question.** Prefer a result that makes structural adaptation more understandable, realizable, or testable over a cosmetic extension of the existing example. A profound theoretical extension is welcome; so is a theoretically motivated mechanism with meaningful computational evidence. You are not required to obtain a positive result, manufacture a universal algorithm, or defend the earlier hypothesis.

Choose the scientific route yourself. No architecture, objective function, information measure, theorem type, dataset, optimizer, experiment count, or particular solution is prescribed. You may revise the framing, pursue an unexpected connection, reject an initially promising route, or develop a separate companion paper. Preserve valid prior work and explain substantive departures. Pursue top-tier research quality, but never turn that aspiration into an unsupported claim of originality, correctness, practical success, or publication readiness.

This brief updates the scientific priorities for the continuation. It does not cancel existing safety, privacy, spending, or resource restrictions. `PHASE_II_HANDOFF_EN.md`, when provided, records practical inputs rather than scientific prescriptions.

## What the current manuscript does—and does not—establish

The following is an orientation to the supplied manuscript, not an independent certification of its claims. Verify the exact statements in the source before relying on them.

- Sections 1–3 study finite representations with hard output-cardinality budgets and Bayes logarithmic loss. Their nested refinement constraint is a restriction on representations, not automatically a restriction satisfied by a neural architecture that adds units. Representation states are not identified with neurons, parameters, real-valued coordinates, or computational cost.
- The main results in Sections 4–5 report unbounded simultaneous multiplicative loss for a particular full-support four-source-state family at the two- and three-state budgets. They distinguish deterministic hierarchies, random choices of hierarchies, and stochastic encoding channels. The factor-of-two result is an asymptotic statement about the specified criterion, not a universal per-step improvement from randomness.
- Section 6.3 reports that splitting and reassigning one rare source input connects the two exact optima in that family. The reassigned probability mass and the conditional entropy of the old label given the new one are precisely computed. This does not establish that the corresponding neural parameter change, optimization effort, memory requirement, or sample cost is small.
- Section 8 evaluates finite mathematical objects by high-precision computation. It does not report neural-network training. The stochastic computations bracket the optimum rather than numerically certify its exact finite-parameter value. The absolute risks approach zero while the ratios grow, and the very rare inputs would not be adequately observed by practical ordinary random sampling at the largest plotted parameter values.
- Section 9 states open questions and important limitations. Those questions are useful leads, not the only permitted research agenda. The source-mass rate gap and reassignment are not mandatory targets for Phase II.

Do not silently inherit the strongest possible interpretation of this paper. In particular, do not equate growth of a parameterized network with irreversible refinement of a discrete partition, or describe the manuscript as an impossibility theorem for information-driven neural adaptation in general.

## Establish a dependable starting point without getting trapped in reproduction

Inspect the project, preserve a baseline, and identify the exact assumptions and dependencies of the results you intend to use. Audit the relevant proofs and independently check representative calculations. When supplied code exists, actually execute a suitable reproduction path and compare the outputs with the manuscript. A second implementation of a load-bearing calculation is preferable to only comparing two outputs produced by the same routine.

Classify discrepancies as mathematical, computational, numerical-precision, exposition, or provenance issues. Record corrections and preserve the original version. Do not build a new theorem on an unexamined step simply because the previous manuscript calls it a theorem. Equally, do not spend the whole phase rewriting or exhaustively rerunning already-understood work while neglecting new research.

Missing source files do not mean the mathematical problem is inaccessible. Locate relevant material in the authorized project first. Where appropriate, reconstruct a computation directly from the PDF, but label it as a reconstruction, not as reproduction of the original implementation. Ask for missing material only when it materially blocks a task; continue independent work that does not need it.

## Select a meaningful advance independently

Explore genuinely different candidate questions before committing to a main line. Let some independent investigators start from the broad original motivation without first being shown the lead investigator's preferred answer. Assess proposals by significance, originality, mathematical depth, connection to structural adaptation, and what evidence could distinguish the proposal from existing explanations.

Do not select a question only because it admits an easy theorem or fits the existing code. Do not spend the whole project producing a catalog of unfinished ideas either. Converge on a coherent main contribution after exploration, retain useful secondary results, and document why important alternatives were abandoned or deferred.

The existing obstruction may serve as a theorem to extend, a stress test, a diagnostic example, or motivation for a different formulation. It does not have to be the centerpiece of the next paper. In particular, the fact that reassignment helps in the quartet example does not establish that reassignment is the uniquely correct mechanism for a learning system. Investigate rather than assume.

For the chosen direction, explain in ordinary language what new understanding would count as progress, what observable result would undermine the hypothesis, and what connects it to the original question. This explanation should guide the work without predetermining its outcome.

## Mathematical standards

Produce complete, inspectable proofs for the claims presented as theorems. State the model class, allowed operations, information accessible to the decision maker, prediction or representation criterion, resource constraints, and quantifiers. Distinguish population knowledge from finite observations; local from global information; existence from an implementable construction; and an abstract construction from optimization that actually finds it.

Use information quantities only in a well-defined probabilistic setting. Where continuous or deterministic representations are involved, justify finiteness, estimation, scaling behavior, and any noise or quantization model you introduce. Do not infer semantic overload from entropy or multimodality alone. Do not call a conditional mutual information a unique-information decomposition without establishing the intended meaning. These are requests for valid definitions and reasoning, not restrictions to particular information measures.

A theorem should genuinely constrain, explain, or enable the phenomenon under study. Avoid guarantees obtained by defining a quantity to be the desired answer, assuming an unavailable oracle, hiding optimization in a definition, or granting the adaptive method extra resources for free. Restricted models and oracle benchmarks can be useful, but their restrictions must remain explicit.

Give counterexamples a serious opportunity to succeed. Check degenerate cases, boundary behavior, changing orders of limits, and assumptions carrying the conclusion. Identify which results are inherited, new, conjectural, or empirical. A proof sketch or numerical check must not quietly become a proof in the abstract. Formal verification may be useful for selected results but is not a compulsory substitute for mathematical judgment.

## Experiments that answer a scientific question

Actually run computational investigations, save their outputs, and produce the relevant figures. Do not stop after writing an experiment plan. Choose experiments from the emerging scientific claims rather than forcing a preset benchmark suite. Their scale should match their purpose and the authorized resources.

First separate two kinds of evidence: evaluating an exact mathematical construction, and learning an adaptive representation from data. Both can be valuable, but neither should be presented as the other. The current finite-state calculations alone cannot establish how a trained neural network grows.

**Make a serious attempt to investigate an explicit bridge to a trainable adaptive system, while preserving freedom to discover that the proposed bridge is invalid or that another abstraction is more appropriate.** If you claim neural behavior, identify the actual parameterized units and structural operations, what triggers them, what information the controller observes, and what was trained. A discretized feature plot or a renamed clustering state is not such a bridge by itself. If the central contribution remains abstract, explain the precise applicability boundary and provide relevant computational tests of that boundary instead of attaching an unrelated neural benchmark for appearance.

For any adaptive mechanism studied, make it possible to distinguish structural decisions justified by the proposed principle from improvement caused merely by larger models, additional training, a privileged initialization, extra tuning, or access to the true data distribution. Choose credible comparisons and ablations appropriate to the claim. Depending on the mechanism, useful comparisons may include nonadaptive training, scheduled or randomized structural decisions, non-information-based decision rules, or allowing versus withholding a proposed operation. These examples are not a compulsory algorithm list.

Account for the resources that actually differ: final and peak model size, training and decision-making compute, data access, stored history, optimization or retraining after structural changes, and inference cost where relevant. When equal-size and equal-compute comparisons cannot both be imposed in one run, report separate, clearly defined comparisons rather than claiming both were matched. Explain what a capacity budget means for the chosen model instead of translating discrete state counts into neuron counts without a derivation.

Examine finite-sample and non-pathological regimes whenever making claims about learnability or usefulness. Keep oracle information estimates separate from estimates obtained from training data. An importance-weighted or explicitly enumerated rare-event experiment must disclose its sampling scheme and weighting. Report absolute effects alongside ratios when small denominators matter. Do not replace prediction risk with a different metric without explaining the change.

For stochastic experiments, use independent repetitions and uncertainty summaries appropriate to the claim. Choose their number using cost and observed variability rather than treating a tiny default seed count as automatically sufficient. Separate exploration and tuning from final evaluation; preserve unsuccessful runs and relevant negative findings. Exact deterministic calculations do not need artificial error bars.

When structural dynamics are central, save enough event-level evidence to understand what changed, when, why, and with what subsequent effect—not only the final accuracy. Choose useful diagnostics yourself. A system that benefits from unnecessary growth, fails to specialize, or works only under an oracle can still yield an important result, but its description must say so.

Every result figure must be generated from saved outputs by rerunnable code. Distinguish theory curves, measurements, bounds, and schematics in captions. State units, aggregation, uncertainty, and population versus sampled evaluation where applicable. Visual polish must not conceal weak or adverse evidence.

## Literature, novelty, and adversarial review

Update the literature search using primary sources and inspect the closest results beyond their titles or abstracts. Search for mathematical equivalences and adjacent formulations, not only the project's terminology. Recheck novelty when the research direction changes. Maintain a concise record of the nearest prior results, their assumptions, and the exact difference claimed here. Bound novelty statements by what the search supports; do not assert that no one anywhere has done related work.

Use extensive, purposeful subagent work when the active environment supports it and the resource budget permits it. Distribute independent exploration, literature challenges, proofs, counterexample searches, implementation checks, and scientific criticism as useful. Some reviewers should receive the statement and assumptions without being anchored by the proposed proof. Others should specifically question whether an alleged improvement is just extra capacity or compute, or whether a neural claim has an actual mathematical and experimental bridge.

Choose the number and organization of agents dynamically. Avoid recursive duplication or treating agreement among agents as a proof. Give parallel writers separate files, branches, or work areas and integrate changes deliberately. Require concrete outputs—proofs, counterexamples, citations, runnable checks, or precise objections—rather than generic endorsements. Do not claim to have used agents or tools that were not actually available and invoked.

## Deliverables and evidence of genuine progress

Deliver a coherent research package, not merely a longer manuscript:

1. A detailed English LaTeX manuscript or clearly separated companion manuscript, with a compiled and visually checked PDF when a compiler is available. Include full proofs, assumptions, verified references, meaningful figures, limitations, and the relationship to the original motivation. Preserve the earlier manuscript and identify what changed.
2. Working code, environment information, configurations, raw results, figure-generation scripts, and exact reproduction commands for the computations actually performed. Distinguish completed, failed, exploratory, and unrun experiments.
3. A compact contribution-and-evidence ledger mapping each main claim to its proof, source, experiment, or unresolved gap, and distinguishing Phase I results from Phase II advances. Include material reviewer objections and their resolutions.
4. A Chinese explanation answering: What is genuinely new? What has been established rather than conjectured? How does it relate to information-driven structural adaptation? Which step toward the original neuron-level idea has been achieved, and which step remains unsupported?
5. A resumable project status recording current files or revision, completed work, actual run results, promising and rejected directions, blockers, and the next meaningful actions. Record research outcomes and decisions, not private model scratchpads.

Use a lean project organization. Do not create a large administrative apparatus that competes with the scientific work. Reuse appropriate existing project files. A negative result or a necessary correction can be a substantive contribution; an unsupported algorithm with a polished paper cannot.

## Execution and stopping boundaries

Begin substantive work now. Plan only enough to coordinate research, then perform it. Use sustained reasoning, independent checks, and repeated refinement instead of ending after the first plausible proof or plot.

Use only resources actually available and authorized. Inspect the environment; do not assume access to a previously mentioned GPU, a disconnected machine, paid API, or unlimited background execution. Preserve unrelated files and secrets. Do not publish the project, upload private material to external services, spend additional money, or modify system-wide settings without authorization. Installing project-local dependencies and obtaining lawful public research sources may be used within the stated permissions.

When a material resource or access limit is reached, save a precise, usable handoff and explain what actually completed. Do not imply continued work after the run ends. Persistence means trying serious alternative approaches and leaving verifiable progress, not suppressing limitations or fabricating completion.

**Guiding principle: keep the scientific path open, make the evidence demanding, and make the connection to the original question explicit.**
