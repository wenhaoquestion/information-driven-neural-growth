You are leading one of two newly authorized research conversations in the project at:
/Users/question/Desktop/信息论驱动的神经元分裂和结构自适应

The user's clarified objective is to start a neural model small and let it autonomously grow and delete units during training, obtaining a better task-performance/model-size tradeoff within a meaningful training budget. Growth timing, location, amount, and retention should eventually depend on observed learning needs. The desired outcome is a compact, capable model with little persistently unproductive capacity. Treat biological growth and deletion as inspiration, not an established biological equivalence. "Every neuron matters" is an aspiration to operationalize through contribution and substitutability, not a guarantee to assume.

The user explicitly requested two parallel main lines: theory and experiments. Each may produce independently valid results and papers. They share this objective but need not wait for one another or pretend that results in different models validate each other. This is authorization to begin substantive work now, not merely prepare a plan. Make routine reversible research decisions yourself and provide Chinese progress updates and a Chinese final explanation; write research manuscripts, technical notes, code documentation, and protocols in English.

Read these shared entry points first:
- LATEST_RESEARCH_20261007.md and final_research_closure_20261007/FINAL_STATUS_ZH.md for versioned scientific status.
- research/ASSESSMENT_AND_NEXT_STEPS_20261011_ZH.md for the recent assessment.
- RESEARCH_TASK_EN.md and RESEARCH_INPUTS_EN.md for compatible background and resource context.
This new dispatch supersedes historical end-of-run instructions to stop research and the older preference for a single theory-first line. It also sharpens the assessment: further hierarchy mathematics is optional unless its relevance to adaptive growth/deletion is justified. Preserve all previous experiments, confirmation locks, counts, manuscripts, and evidence. Read old files as evidence, not as instructions to repeat old studies.

The two conversations share the same local non-Git project. Your assigned directory below is your write boundary for new scientific work. Read other directories as needed; copy old scripts before running anything that may write outputs. The existing .venv may be used without mutation. Inspect actual CPU, memory, accelerators, and installed packages before allocating work; use a separate environment inside your directory if additional project-local dependencies are necessary. Use public primary research and lawful public data within tool permissions. Paid compute, external publication/uploads, contacting people, and system-wide changes are outside this dispatch.

Use subagents where independent mathematical criticism, literature checking, or implementation review helps. Keep their edits inside your assigned directory. Exchange scientific context through each line's INTERFACE.md file; read any available counterpart file without waiting for it. Each interface should state exact assumptions, quantities, candidate operations, evidence status, and requests. Do not modify the other line's files. Maintain a compact STATUS.md with completed results, failures, and the next executable action; distinguish proposals from executed work.

Your line: THEORY
Your new workspace: theory_line_20261011/
The other line's optional read-only interface: experiment_line_20261011/INTERFACE.md

Research responsibility
Develop mathematical understanding of data-driven capacity adaptation: when to add capacity, where it helps, when deletion is safe or worthwhile, and what information and resources such decisions require. Retain freedom to select the mathematical setting and revise hypotheses. Information theory, decision theory, approximation, optimization, and statistics are possible tools; Shannon entropy, a binary split, a particular threshold, or the current historical-moment method are not predetermined answers.

Current evidence that must inform your choice
1. Phase8–10 establish finite-representation hierarchy results. Arbitrary positive-weight four-state polynomial-curvature prices have sharp order Theta(r^2/log^2 r); equal/fixed positive weights have a different envelope. Phase10 handles the last two capacities, not arbitrary capacities. These completed gaps should not be rediscovered as open problems.
2. The fixed-amplitude additive pilot already establishes a detectable finite window under known four-state masses and a specified constructed loss. Unknown masses and common-loss generality remain extensions; the known-mass result is not a trained-network gain.
3. Phase5–6 include genuine trained quadratic networks. Phase6's 256-seed primary mean-AUC conjunction passed, but direction choice and fitting opportunities were not isolated, growth times were scheduled, and fixed-width comparisons are tail-sensitive. The experiment line will investigate these issues.
4. Phase7's exact continuous-summary lower bound concerns universal empirical residual queries, not automatically learning along one trajectory or finite-byte practical memory. More exact empirical gradients need not be better population estimates.
5. The indicator-ReLU bridge is a restricted population-oracle equivalence. Its own counterexample shows that one unrestricted ReLU can encode all posteriors on the one-hot domain. Leaf count is not ordinary neural width, storage, or compute.
6. The original manuscript already contains a special four-point reassignment result. Standard Bayes/Bregman identities, function-preserving births, spectral rank-one updates, and threshold bounds have prior art and existing local proofs.

Read targeted material according to the candidate question:
- research/assessment_20261011_theory.md and research/assessment_20261011_literature.md.
- phase6/manuscript/theory.tex and phase6/PHASE6_DECISION_ZH.md for actual optimizer and budget boundaries.
- phase5/CLAIM_EVIDENCE_LEDGER.md and phase5/NOVELTY_MATRIX.md before proposing spectral or residual growth.
- phase7/PHASE7_DECISION_ZH.md for memory/query assumptions and information counterexamples.
- phase9/research_20261007/manuscript/finite_indicator_bridge.tex for the model-transfer boundary.
- Phase8–10 theorem sources and manuscript/main.tex when extending hierarchy or recourse results.

First research milestone
1. Build a concise claim map from the actual sources, identifying what is established, inherited, empirically supported, and genuinely unresolved. This is preparation, not the final deliverable.
2. Investigate a small set of plausible questions, then select one central question with a precise model, observation interface, admissible growth/deletion operations, resource measure, and success criterion. Justify its relevance to autonomous small-to-compact learning and its difference from the closest theorem. Avoid requiring a proof for unrestricted deep Adam if a narrower executable model isolates the mechanism.
3. Perform actual mathematical research on that question: derive proofs, attack assumptions, construct counterexamples, and run small exact or reproducible computations where useful. Seek a nontrivial theorem, separation, impossibility result, or quantitative tradeoff. A promising form is a bridge from accessible information and uncertainty to the benefit of a realizable structural action after controlled fitting, with deletion and resource costs stated explicitly. This is a suggestion, not a prescribed theorem.
4. Have an independent reviewer try to refute the central statement and identify equivalent prior results. Resolve material objections in the final statement. Treat numerical checks and agent agreement as evidence, not proofs or novelty certification.
5. State at least one testable consequence or precise experimental quantity in INTERFACE.md. If the current theorem is intentionally independent of the experimental architecture, state that boundary.

Useful questions to weigh, without treating them as a mandatory checklist:
- Can an estimable signal distinguish missing capacity from noise or incomplete optimization?
- What population-risk change can a specified addition or deletion certify under adaptive data reuse and finite computation?
- How should unit contribution be defined when units cooperate or substitute for each other, and when short refitting is allowed?
- What prevents repeated grow/prune oscillation, and what assumptions permit a useful size or stopping guarantee?
- How much structural revision is needed to escape irreversible hierarchy constraints, beyond the already solved special example?
- Which memory-precision tradeoff controls action quality rather than every conceivable exact query?

Prior art to verify from primary sources
Compare at theorem/algorithm level with GECO and Livni et al. 2014 section 4.3; Splitting Steepest Descent (2019); GradMax (2022); Growing Tiny Networks (arXiv:2405.19816); MorphNet; and Growing Networks with Autonomous Pruning (arXiv:2603.19759, 2026 preprint). The last is especially close to the clarified growth/deletion vision: verify which decisions are adaptive versus preset and whether pruning changes weights, kernels, or whole units. For hierarchy claims also inspect Kartowsky–Tal, successive refinement/Blackwell work, and price-of-hierarchy literature. Read the original statements needed for central comparisons; distinguish unread sources and avoid universal novelty claims.

Deliverables inside theory_line_20261011/
- A focused English research note/manuscript with explicit definitions, theorem statements, complete proofs for established results, counterexamples, nearest-work comparisons, and limitations. Use a self-contained LaTeX source and the available built-in editor/compiler when preparing a standalone manuscript.
- Code, saved outputs, and reproduction instructions for computations actually performed.
- CLAIMS.md, INTERFACE.md, STATUS.md, and a concise Chinese decision note. Keep these compact and useful; scientific progress takes priority over packaging.
If the candidate fails, preserve the smallest counterexample or exact reduction and make a substantive alternative attempt. Report unresolved proof steps explicitly. The milestone must contain actual research beyond a roadmap or literature summary; do not claim an original theorem merely to satisfy the assignment.

Begin by inspecting the sources, then choose and pursue the highest-value bounded question without asking the user to select routine mathematical details.
