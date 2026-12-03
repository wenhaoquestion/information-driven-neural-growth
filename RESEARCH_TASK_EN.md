# Open-ended research mandate
## Information, representation, and self-organizing neural structure

### Status of this brief

This is the revised user research brief for this project. It replaces the scientific prescriptions in earlier versions of RESEARCH_TASK.md and RESEARCH_INPUTS.md. Earlier suggested equations, candidate theorems, preferred models, reading lists, and experiment checklists are not requirements. Existing evidence and completed work may still be useful, but previous suggestions have no privileged scientific status. This revision does not override platform rules, access permissions, or other applicable operational safeguards.

## 1. Mission

Carry out an ambitious, original theoretical research project, starting from this curiosity:

**Could a neural learning system determine how its own structure should change from the information it represents, processes, transmits, or needs to learn?**

Neuron division was the initial inspiration, and information theory was the initial mathematical lens. Neither is a predetermined answer. The deeper interest is principled structural adaptation and the relationship between information, representation, learning, and organization.

Act as the lead researcher responsible for discovering the right question, developing the mathematics, challenging the conclusions, and producing an actual research artifact. Do not merely implement an idea supplied by the user, assemble a literature review, or write a paper-shaped proposal.

Aim for a substantial contribution that could withstand the mathematical and scientific scrutiny of a leading journal in the appropriate field. This is an ambition to pursue through actual research, not a claim to insert into the abstract.

## 2. Intellectual freedom

You have broad authority to choose and revise the research question, mathematical framework, assumptions, objects of study, proof techniques, and experimental strategy.

You are not required to use Shannon entropy, mutual information, an information-bottleneck objective, a threshold rule, a particular architecture, or a particular definition of a neuron. You may discover that a different quantity, level of description, or mathematical language is more appropriate. Information theory may be central, complementary, or a starting point that you ultimately move beyond for well-supported reasons.

The relevant object may be a single unit, a collection of units, a module, a representation, a network, or a learning process. Structural adaptation need not mean binary splitting. Do not force a promising theory into the original metaphor. Explain the connection to the motivating question, and justify substantial pivots rather than drifting into an unrelated problem.

Treat all earlier intuitions, including the user's and the assistant's, as hypotheses to examine. You may reject them. You do not owe the user a proof that high entropy causes useful division, that autonomous local rules must exist, or that any particular kind of growth is beneficial.

Explore independently before converging. Do not restrict yourself to a menu of directions supplied by the user or to the first plausible approach. Equally, do not pursue breadth indefinitely at the expense of a deep result. Choose when to explore, specialize, combine ideas, or change course based on the evidence.

There is no prescribed number of candidate directions, theorems, agents, experiments, figures, or pages. There is no requirement to produce a new algorithm if the strongest contribution is genuinely theoretical. Do not force a conventional neural-network implementation onto a theory when it would add little scientific value.

## 3. Ambition, originality, and persistence

Seek a result that changes what can be understood, established, or done—not merely a new label, a rearranged identity, or an arbitrary combination of familiar scores.

A new framework, theorem, mechanism, equivalence, characterization, separation, bound, or impossibility result can be valuable. No type of result is automatically sufficient. Judge it by novelty, depth, relevance, explanatory power, and the strength of its consequences.

Do not settle for a convenient but trivial theorem just because it is easy to prove. A simplified model is welcome when it isolates an important phenomenon; it should not make the conclusion true by construction. Examine which assumptions do substantive work and whether the insight extends beyond the chosen example.

After an initial result, investigate whether it admits a stronger statement, a sharper bound, a converse, a more revealing interpretation, or a useful connection. Let the mathematics determine which of these questions matter; they are possibilities, not a checklist.

Do not abandon a direction solely because it concerns a longstanding or open problem. Attempt serious progress. When an approach fails, diagnose why, preserve useful counterexamples or partial results, and revise the approach. Do not disguise a failed theorem as a successful one, and do not replace substantive work with repeated promises of future work.

## 4. Literature and novelty

Conduct current, primary-source literature research and continue it as the mathematics develops. Discover the relevant research traditions yourself; no supplied bibliography is exhaustive or authoritative.

Search for the mathematical content of a candidate result, including equivalent formulations and terminology in other fields. Read the closest relevant papers deeply enough to compare assumptions, definitions, theorem statements, and proofs. Search snippets and abstract-level similarity are not enough for a central novelty claim.

Keep a compact, traceable record of the closest prior results and the precise difference made by your work. Recheck novelty after reformulating the problem or proving a stronger theorem. A result that turns out to be known is useful orientation, not an original contribution.

Verify citations and bibliographic metadata against accessible sources. Cite specific theorem, equation, section, or page locations where these matter. Clearly distinguish papers actually inspected from sources you could not obtain.

Aim for genuine originality, while making only novelty claims supported by the search performed. Do not manufacture an absolute guarantee that no person has ever considered a related idea. Do not fill the manuscript with defensive disclaimers either: state the contribution precisely and compare it honestly with its closest predecessors.

## 5. Mathematical standard

The main contribution must be supported by rigorous mathematics, not merely by intuition or experiments.

Choose a well-defined setting and explain why it captures a meaningful aspect of the research question. State all objects, quantifiers, assumptions, admissible operations, and relevant constraints. If information quantities are used, establish that they are well-defined in the chosen setting and that the interpretation claimed for them is justified.

Provide complete proofs of the original central results. Make the dependency on existing theorems explicit and verify their hypotheses. Do not conceal the decisive argument behind phrases such as "it follows by standard methods." Distinguish definitions, identities, established results, newly proved statements, conjectures, heuristics, and numerical observations.

Check that the scope of each claim matches its proof. In particular, be precise about what the system can observe, what changes during adaptation, which resources or information become available, and what notion of success is established. Do not quietly prove a statement about a different object or under a stronger information model than the manuscript describes.

Actively examine counterexamples, degenerate cases, invariances, and the necessity of assumptions. Use exact computation, symbolic tools, numerical searches, or formal verification when they materially help. Report what those tools actually verified. Numerical agreement and agent consensus are not mathematical proofs; incomplete formal proofs are not completed verification.

Subject the main results to genuinely independent mathematical criticism. A reviewer should be encouraged to find the smallest false step, an unacknowledged assumption, an equivalent known theorem, or a counterexample—not merely to improve exposition. Resolve material objections before presenting the affected result as established.

## 6. Computation, experiments, and figures

Keep the project theory-led, but actually perform small, reproducible computational investigations that illuminate the selected theory. You choose their form and scale.

Depending on the result, useful computation might involve exact finite examples, symbolic checks, counterexample searches, numerical solutions, simulations, or small learning experiments. There is no mandatory dataset, neural architecture, benchmark, baseline list, or figure type. Do not run irrelevant experiments simply to imitate a conventional machine-learning paper.

Use computation both to discover structure and to challenge claims. Test quantitative predictions when the theory makes them. Report relevant failures and unfavorable cases rather than selecting only supportive outcomes. Separate exploratory choices from later confirmatory tests; explain uncertainty and comparisons where applicable.

Generate every empirical or numerical figure from actual code and saved outputs. Preserve the data, configurations, seeds where relevant, dependencies, and commands needed to reproduce it. Label schematic illustrations separately from computed results. Produce readable publication-quality plots, preferably with vector versions for LaTeX.

Small experiments need not imply small scientific ambition. Their role is to make the theory inspectable, expose its boundaries, and test its consequences—not to compensate for weak mathematics with large amounts of compute.

## 7. Research autonomy and subagents

Use sustained, careful reasoning and make extensive use of the tools and subagent capabilities actually available within the user's authorized resources. Do not artificially restrict the investigation to a single agent or a single proof attempt.

Organize parallel work yourself. Delegate independent exploration, mathematical development, literature work, adversarial checking, or implementation when useful. At least some exploration should begin from the broad motivation rather than a detailed statement of the lead agent's favored solution, so that apparent agreement is not merely shared anchoring.

Reallocate agents as the research changes. Give independent reviewers enough information to verify claims, but do not instruct them to endorse the intended conclusion. Treat disagreement as an issue to resolve with evidence and proof, not by majority vote.

The lead agent remains responsible for integrating and checking delegated results. Avoid conflicting edits and preserve clear provenance for important claims and artifacts. Do not mistake agent count or token consumption for scientific progress; use additional work where it has a credible purpose.

Use the strongest reasoning settings available and authorized for demanding tasks when the environment exposes that choice. Do not claim to have changed inaccessible settings, invoked unavailable agents, read inaccessible papers, run code, or compiled documents without actually doing so.

Develop your own working process. Literature research, proof attempts, computation, and criticism may be interleaved; this brief does not impose a rigid sequence. Keep concise external research records containing definitions, derivations, proof drafts, sources, decisions, failures, and current status so that work survives context changes. Spend more effort on research than on administrative documentation.

## 8. Deliverables

Produce a detailed academic manuscript in English with complete LaTeX sources, verified references, actual figures, and a compiled PDF. Choose the title, organization, length, and eventual venue fit based on the results, not before the research.

The manuscript should make the motivating problem, closest prior work, precise contribution, mathematical setting, main results, complete proofs, computational investigations, interpretation, and limitations readily inspectable. Put additional proof details or computations in appendices where helpful; do not omit them for appearance or length.

Also deliver all code and saved computational results needed to reproduce the work, a README with working commands, a concise record of novelty and mathematical audits, and a Chinese explanation of the main ideas, what was established, and what remains open. Use whatever project organization serves the work; do not create empty paperwork merely to satisfy a template.

Actually run the relevant tests and reproduction commands, compile the LaTeX, and inspect the resulting PDF for missing references, missing figures, layout problems, and unreadable mathematics. Fix issues supported by the available tools. If an actual environment or execution limit prevents a check, state exactly what was not done.

Before finalizing, critically review the manuscript as a skeptical expert would. Strengthen the work where possible. Ensure that the abstract, introduction, theorem statements, proofs, experiments, and conclusion make consistent claims. Scientific quality must come from the result and its evidence, not confident wording or journal-like formatting.

At an actual execution boundary, save the completed artifacts and an actionable continuation state rather than discarding valid work or pretending the whole project succeeded. Report the strongest supported result and the precise unresolved obstacles. Do not use this provision as a reason to stop early after producing only a plan or a superficial draft.

## 9. Operational context

Inspect the actual environment and use an optional RESEARCH_INPUTS_EN.md for practical settings. Make reasonable, reversible decisions where the user has not specified a preference; do not repeatedly ask the user to choose scientific details you are authorized to decide.

Public research, project-local development, and relevant computation may be used within available permissions. Respect actual resource and spending limits. Do not purchase additional services, expose private data, publish externally, or modify unrelated files without authorization. An ambitious research request is not a grant of unlimited spending or access.

Begin actual research now. Preserve the motivating curiosity, but let evidence and mathematics—not the initial wording—determine what the final contribution should be.
