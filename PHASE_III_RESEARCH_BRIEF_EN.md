# PHASE III — OPEN RESEARCH CONTINUATION
## Information and autonomous structural adaptation in neural learning

**Purpose:** Conduct the next phase of the existing project, with new theory, actual experiments, and a reproducible English LaTeX manuscript. This is an execution brief, not a request for a proposal or a cosmetic revision.

**Read first:** This document and `PHASE_III_HANDOFF_EN.md`, followed by the actual source material and project files. The handoff distinguishes findings reported in the supplied manuscripts from directions proposed for this new phase.

**Instruction precedence:** This brief supersedes earlier scientific prescriptions for the next phase. Preserve prior results and practical permissions unless the user changes them, but do not inherit an obligation to defend earlier hypotheses, equations, model classes, or experimental designs. Follow the actual tool, access, and resource constraints of the current environment.

## 1. The research ambition

The original curiosity is whether a learning system can use information about what its units represent or process to decide how its structure should change. Entropy and neuron splitting inspired the question; neither is a conclusion you must validate.

The first phase studied a finite-representation obstruction. The second phase moved to explicit neural parameters, observation limitations, constrained split geometry, and one-event finite-sample training. It established a restricted bridge, not a reliable general mechanism for autonomous structural adaptation. See the handoff and the supplied Phase II manuscript, especially Sections 7–8.

The strategic priority now is a substantial advance toward **structural decisions made repeatedly during learning**, with an explicit relationship between the information available, the actions permitted, and the learning benefit actually realized. Repeating a scheduled operation is not, by itself, evidence that the learner has discovered when or how to adapt.

Seek a scientifically important contribution suitable for serious consideration at a leading venue. That is a standard of ambition, not permission to claim novelty, correctness, or publication readiness without evidence. A small valid theorem should not become the centerpiece merely because it is easy to prove. A complicated controller should not become the centerpiece merely because it generates many experiments.

The desired outcome is new understanding, ideally accompanied by a trainable adaptive process. A significant negative or theoretical result can be valuable, but must change the understanding of the original problem rather than merely reproduce another narrowly restricted failure case. Do not abandon the search for constructive progress before making a serious attempt.

## 2. Intellectual freedom and the scientific connection

Choose the question, mathematical framework, abstraction level, learning system, and experimental design yourself. You may replace a central definition, reject a proposed information score, change the structural operation, introduce a different mathematical tool, or discover that the right unit of analysis is a module or representation rather than an individual neuron.

You are not required to use tanh, parity, four-point distributions, binary classification, curvature splitting, mutual information, a particular loss function, or a specific controller architecture. You are not required to implement splitting, merging, pruning, rewiring, and memory together. Select the smallest set of operations needed to answer the chosen scientific question. There is no obligation to build a large model or to use a GPU when a smaller study is more informative.

Do not treat the prior assistant's suggested next steps as a preselected solution. Let some independent investigations begin from the original curiosity without accepting the lead investigator's favored mechanism. Surprising reformulations are welcome when their connection back to the motivating question is explicit.

The practical emphasis on repeated trainable adaptation is a direction for exploration, not a requirement to manufacture a successful algorithm. A better abstraction or a strong new theoretical result may become the main contribution after comparison with alternatives. Explain that choice with evidence. Conversely, do not retreat to a tractable asymptotic construction simply to avoid the difficulty of ordinary training.

You may write a standalone Phase III paper, a companion paper, or an integrated revision. Choose the form that supports one coherent contribution; do not force all historical results into the new manuscript.

## 3. Establish a dependable starting point, then move beyond it

Inspect the actual workspace, supplied PDFs, source files, previous research notes, and available tools. Preserve the prior project before edits. Use a new branch, snapshot, or clearly separated working directory as appropriate. Do not overwrite the Phase I or Phase II evidence.

Audit and reproduce the prior claims that the new work actually relies on. Prefer a few decisive checks over an indiscriminate rerun of everything. Check the relationship between equations, implementation, reported values, and the precise scope of any inherited theorem. If a relied-upon claim fails, investigate and record the correction before building on it.

The handoff is a navigation aid, not a substitute for reading the manuscript or checking code. The PDF's statement that a script or result exists is not evidence that it is available in this workspace. If source code is missing, label independent reconstruction as reconstruction, not original-code reproduction. Continue work that does not depend on the missing file, and request only genuinely blocking material.

Do not spend this phase entirely on preservation, reproduction, literature summaries, or formatting. Once the relevant foundation is sufficiently dependable, devote the main effort to new research.

## 4. Discover a problem worth solving

Perform independent scientific exploration before convergence. Develop competing explanations for the Phase II successes and failures, not just variants of its preferred score. Look for a problem with both a meaningful theoretical question and an observable consequence for learning.

Use current primary literature when browsing is available. Verify full statements, assumptions, versions, and inspected locations in the nearest sources. The references in the supplied manuscript are leads, not an independently verified novelty certificate. Search for mathematically equivalent formulations under different terminology, not just papers using the phrase “information-driven neuron splitting.” Distinguish an established building block from a new composition and from a new theorem about that composition.

As evidence accumulates, select the strongest direction rather than carrying every exploratory idea into a large framework. Maintain a concise explanation of the chosen question, why it matters, what would count as progress, and what evidence would refute the central hypothesis. Revise that explanation when evidence warrants it; preserve the earlier version and the reason for the change.

Before making large experimental commitments, ask whether the proposed advance is more than a renamed existing method, a new coefficient in a restrictive example, an additional score with no operational interpretation, or an architecture search whose benefits come mainly from extra trials. None of those observations automatically invalidates a project, but each requires a clear argument for the substantive contribution.

Do not allow novelty assessment to become an endless preliminary task. Use it to identify risks and redirect research, then return to it when the actual contribution has become precise.

## 5. Define what the adaptive system is allowed to know and do

For the chosen model, make the following questions answerable. They are specification requirements, not a prescribed architecture.

**Observations.** What does a unit or controller observe, at what time, and from which data? Distinguish activations, presynaptic inputs, targets, residuals, gradients, context, retained history, and active probes. State whether the controller is local, centralized, or hybrid. Calling a controller “local” requires an actual access restriction, not merely a per-neuron score.

**Actions.** What changes in the neural parameters or connectivity? Describe initialization, output weighting, routing if any, optimizer-state handling, subsequent trainable parameters, and the cost of each action. A theoretical representation change must be connected explicitly to a realizable action before making a neural implementation claim.

**Decision process.** When may decisions be made, how are proposals generated, and how are they evaluated? The system must have a meaningful way not to change structure. A scheduled opportunity to decide may be practical, but do not confuse that schedule with a learned or data-dependent reason to grow. Separate deciding whether to act, which unit or structure to act on, what action to take, and how to learn afterward.

**Resources and objective.** Specify the task, loss or utility, and relevant constraints. Prediction quality, capacity, training effort, controller effort, labelled observations, inference cost, and retention of previous behavior are different quantities. Choose the tradeoff appropriate to the question; do not quietly combine incompatible resources into one favorable number.

**Time and setting.** Repeated adaptation on one stationary task is different from continual learning under changing tasks or distributions. Study either or both when justified, but claim only the setting actually investigated. Do not require a continual-learning benchmark merely to use the word “autonomous.”

Operationally define any claims of specialization, modularity, representation quality, or self-organization. A visualization of neuron lineage or distinct weight vectors alone is not the definition of semantic specialization. Analyze distributed or interacting representations when the evidence requires it; do not assume that each neuron should encode one independent concept.

## 6. Make a serious attempt at repeated, trainable adaptation

Develop and test a process that can make multiple structural decisions from a continuing learning history, rather than restarting a crafted example at every event. Use ordinary initialization or naturally reached checkpoints as a primary test of any practical claim. The earlier designed checkpoints may remain useful diagnostics.

Permit the process to decline growth, retain a useful structure, and respond appropriately when the proposed action is not beneficial. Whether reversibility, pruning, merging, consolidation, routing changes, or active probing is necessary is a research question, not a requirement to implement all of them.

The learned process must not receive a supplied latent direction, future labels, exact synthetic probabilities, or evaluator information without explicit accounting. Such information can be used by a clearly labelled diagnostic oracle. If a candidate direction or feature is assumed known in a theorem, distinguish this from discovering it in an experiment.

When a proposal fails, determine what the evidence can actually distinguish: insufficient observations, an unsuitable action family, estimation error, poor candidate generation, a mismatch between score and operation, optimization failure, or simply no need for more structure. Use oracle decompositions or controlled comparisons only when they help separate these explanations. Do not force every failure into the narrative that “entropy is insufficient.”

Do not retain entropy or mutual information merely to preserve the project's name. If information theory remains central, define the information quantity and show how it relates to the actual decision. If another framework explains the process more accurately, make that change and explain what has been learned about the original information-based intuition.

## 7. Theory should explain a nontrivial part of the process

Aim for complete, inspectable proofs of a substantive new claim. Select the theorem that matters to the discovered mechanism or principle; do not preselect a convenient theorem and build an unrelated experiment around it.

Every theorem must identify its model, observation channel, allowed actions, randomness, quantifiers, resource assumptions, and comparator. Distinguish population statements from finite-sample statements, immediate changes from post-training outcomes, existence from learnability, and properties of a fixed event from properties of an adaptive sequence.

If the analysis idealizes training or information estimation, state the idealization and what would be required to transfer the result to the implementation. A proof for a different encoder, exact Bayes refitting, an oracle direction, or an inaccessible global optimum cannot silently become a guarantee for the implemented network.

If a repeated acceptance rule is called safe or certified, justify its use under the actual history of proposals, model fitting, data reuse, multiple candidates, and stopping decisions. Treat a one-event normal-approximation threshold as an empirical heuristic unless a theorem establishes the claimed scope. In particular, explain what assumptions are needed for any concentration result used with the chosen loss; do not insert boundedness assumptions that the implementation does not satisfy.

For an information-based definition, make its random variables and observation model explicit. Investigate scale, precision, noise, quantization, estimator bias, feature interactions, and invariances when they affect the claim. Do not identify conditional mutual information with a formally defined unique-information component without establishing that equivalence. Do not turn a low marginal score into a pruning theorem without checking interactions and the implemented decoder.

Search for counterexamples before and after proving the main statement. Use independent proof attempts and reviewers with an explicit remit to find false implications, missing uniformity, hidden resource advantages, vacuous constants, and equivalence to prior results. Formal or symbolic checks are useful where proportionate, but numerical agreement and agent agreement do not replace proof.

An impossibility theorem or lower bound can be central when its restriction is meaningful and its consequence changes what an adaptive system must observe or do. Prefer results that identify a consequential boundary or tradeoff over another construction that fails only because a controller was denied the relevant input by definition.

## 8. Experiments should distinguish explanations, not decorate the paper

Start with small informative pilots, then spend resources on the direction supported by them. Use scalable implementations when scaling addresses a scientific question. There is no reward for training a larger network without a clearer comparison.

Separate exploratory development from confirmation. Before new confirmatory runs, record the selected method, primary comparisons, outcomes, evaluation protocol, and planned randomness. After a data-dependent method change, preserve the earlier results and use new confirmation data or seeds as appropriate. Do not retroactively describe adaptive exploration as a prespecified study.

For a repeated controller, trace the whole learning process: structural opportunities, proposals, rejections, accepted events, capacity over time, post-event behavior, and resource consumption. Include runs where the system remains small, overgrows, oscillates, or fails. Investigate whether an advantage persists with longer optimization and across ordinary starts, rather than reporting only the moment when an initialization trick looks best.

### Comparisons and attribution

Choose controls that answer the chosen scientific question. For a practical adaptive-growth claim, the comparison set should normally cover continued training without growth; appropriately trained fixed-capacity alternatives; an uninformative or random structural proposal with the same acceptance and training machinery; and the closest relevant established adaptive method. Add or remove comparisons with an explicit rationale rather than obeying a fixed benchmark checklist.

Disentangle benefits from proposal quality, decision timing, acceptance, additional capacity, extra labelled data, optimizer resets, and extra training. Comparing a new selector plus a strong validation gate against ungated random growth does not isolate the selector. Comparing a grown model with an undertrained fixed-width network does not establish a capacity-efficiency advantage.

Account for candidate scoring, candidate fitting, rejected branches, retained checkpoints, eigensolvers or probes, model selection, and controller tuning. Report actual timing and memory when making hardware-efficiency claims. Parameter-update counts may be useful proxies, but label them as proxies and explain what they omit. Report both matched-final-capacity and appropriately matched-resource comparisons when they answer different questions; do not pretend there is one uniquely fair matching of every resource.

### Statistical and information access discipline

Separate training, controller development, action selection, and final evaluation according to the actual dependencies. For repeated decisions, state exactly how held-out data are used across the sequence. A fresh independent set, a justified reusable-data procedure, or an explicitly heuristic protocol are different choices. Do not silently count the same repeatedly consulted labels as untouched test evidence.

Use independent runs as the unit of replication when appropriate. Report paired effects and uncertainty when runs share seeds or starting states. Explain how multiple methods, conditions, and repeated looks affect the interpretation of the reported intervals. Keep evaluator-only oracles separate; do not select a deployable method on the same final evaluation values later presented as unbiased performance.

When exact synthetic risks are available, distinguish them from sampled-input evaluations and sampled-label training. Preserve the absolute magnitude of improvements, not just ratios or signs. A mathematically positive change below relevant numerical or sampling scales is not evidence of useful learning.

### Plots and checks

Choose figures that answer the paper's questions. For a repeated learner, informative choices may include performance versus cumulative resource use, capacity and event histories, predicted versus realized action benefit, and failure or no-growth behavior. These are suggestions, not mandatory figures. Any representation or specialization plots must match an operationally defined claim.

Generate every empirical figure and table from saved outputs with scripts. Separate schematics, theoretical curves, oracle curves, and measured results in captions. Show uncertainty and state the evaluation population, units, and relevant resource conditions. Verify the implementation, including structural transformations, parameter counts, optimizer-state handling, and numerical stability. Add gradient or function-preservation checks where the method calls for them.

## 9. Use independent research effort effectively

Use the subagent and computational capabilities actually available and authorized. Organize independent exploration, nearest-prior-art criticism, proof development, counterexample search, implementation, and adversarial evaluation as useful; do not launch duplicate agents merely to maximize a count.

Some investigators should formulate questions independently before convergence. Later reviewers should receive the exact claims and artifacts, not just a persuasive summary from their author. Reconcile disagreements using explicit evidence. Do not treat consensus as a correctness test or conceal unresolved objections.

Spend effort where it changes the result. Avoid building a large research infrastructure before there is a worthwhile question. Keep concise decision records, proof obligations, source notes, and execution logs; do not substitute a transcript of internal deliberation for scientific evidence.

## 10. Deliver a complete, inspectable research package

The main deliverable is an English LaTeX manuscript with a compiled PDF when the environment supports compilation. It should state the original question, the actual new contribution, the precise relation to prior phases and external work, full theorem statements and proofs, implemented methods, experimental evidence, and limitations. Use the length needed for completeness, not an arbitrary page target or padded prose.

Provide the following content, consolidated into a sensible directory structure rather than unnecessarily many files:

- LaTeX sources, bibliography, figures, and build instructions; full proofs may be in a clearly linked appendix.
- Runnable code, dependency and environment records, configurations, seed and data-generation information, saved raw outputs, and scripts that regenerate reported tables and plots. Include significant unfavorable and failed runs.
- A concise claim-to-evidence record marking inherited results, verified prior results, new proofs, conjectures, heuristics, and empirical observations. Include unresolved objections and precise locations in the nearest prior work.
- A Chinese explanation of the main question, the new result, the strongest positive and negative evidence, the relationship to the original neuron-information idea, and what remains unestablished.
- A resumable `STATUS.md` or equivalent recording what was actually completed, what commands ran, available artifacts, unresolved issues, and the next concrete research step.

The final scientific account must answer: What is new relative to Phase II? What can the system repeatedly decide, learn, or preserve that it could not before? Which part is proved and which part is empirical? Under what conditions is there an advantage, and what is its cost? What important version of the original idea remains unanswered?

A carefully documented negative result is preferable to a fabricated breakthrough, but do not use that principle as a reason to stop after the first failed controller. Investigate alternatives and choose the final contribution on scientific merit.

## 11. Execution boundaries

Inspect actual capabilities rather than assuming a particular model, operating system, GPU, package version, network permission, or multi-agent interface. Use public literature and project-local installations within the provided permissions. Do not purchase compute, invoke paid external APIs, publish, submit, or upload private project data to outside services without explicit authorization.

Work substantively in the current execution. Do not stop after delivering a plan when further authorized research is possible. At a genuine runtime, access, or budget boundary, save the state and report completed work precisely. Do not imply background work will continue after execution has stopped. Missing compilation or an unrun experiment must be recorded as such, not represented by a fabricated artifact or result.

Begin with the handoff, the actual project, and independent scientific exploration. Choose the route yourself. The final claims must follow from the mathematics and evidence, not from a need to defend the original intuition or produce a predetermined success story.
