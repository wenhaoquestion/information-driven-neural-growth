# PHASE III — SOURCE-GROUNDED HANDOFF AND EXECUTION CONDITIONS

Read this alongside `PHASE_III_RESEARCH_BRIEF_EN.md`. Sections 1–3 describe the supplied manuscripts. Section 4 and the research brief specify the new assignment; they are not findings already established by the project. Section 5 contains optional execution settings.

This packet includes the two PDF snapshots listed below. It does **not** include the original research code, LaTeX sources, raw experiments, or agent research records mentioned inside those PDFs. Inspect the existing project for those materials. Their reported paths are not proof of their presence in the current environment.

## 1. Source identity

**[P1]** `sources/irreversible_representation_growth.pdf`

*The Price of Irreversible Representation Growth: Sharp Four-State Obstructions under Logarithmic Loss.* Research manuscript, September 2026. Seventeen pages.

SHA-256 of the supplied PDF:

```text
06d4c2c91fdbaf0c9a39e8e21db85d783cd7af91141f25624832efc39115bd45
```

**[P2]** `sources/realizable_neural_growth.pdf`

*From Represented Information to Realizable Neural Growth: Observation Limits, Singular Positive Splits, and Finite-Sample Tests.* Phase II companion research manuscript, September 13, 2026. Eighteen pages.

SHA-256 of the supplied PDF:

```text
b0e15e177e56ce1800503a865d56f90f313ba6b952750655fb2da77dc9b28838
```

Locations below use the page numbers printed in these manuscripts. A matching hash identifies the source version, not the correctness of its contents. These are research drafts, not externally certified results. Independently audit the claims that the new work relies on and verify external references before adopting novelty claims.

## 2. What the prior phases actually report

### 2.1 Phase I: a constraint on representation organization

[P1] studies finite encoders under hard alphabet budgets and Bayes logarithmic loss. It constructs a four-state source for which the best two-state and three-state encoders are incompatible under nested refinement. It proves an unbounded best simultaneous multiplicative loss ratio, with a sharp stochastic asymptotic constant in the constructed family. It does not equate encoder states with neurons or analyze neural optimization. **Locations:** [P1], Sections 1 and 3–5, pp. 2–8.

Its reassignment result shows that splitting and moving one rare input of probability mass `w` restores both flat optima in that example. The quantity is reassigned input probability, not parameter displacement, number of neural updates, or computational cost. **Location:** [P1], Section 6.3, Proposition 6.3, p. 10.

The numerical ratios grow while absolute losses shrink; extreme instances use inputs too rare for practical ordinary sampling. This is a boundary for a particular uniform multiplicative guarantee, not evidence that growing neural networks generally have large practical error. **Locations:** [P1], Section 8.2, p. 15; Section 9, p. 16.

### 2.2 Phase II: separate represented information, observed information, and realizable change

[P2] makes these three objects distinct and studies actual tanh units with incoming weights, biases, outgoing coefficients, and an intercept. Its trained split duplicates a unit, halves its outgoing coefficient, perturbs the two incoming weights in opposite directions, and subsequently trains all parameters without tying them. The resulting representation need not be a nested partition. **Locations:** [P2], Section 1, p. 2; Section 7.1, p. 10.

**Observation theorem.** Two full-support four-input classification tasks have identical activation–label–residual laws at a specified constant predictor, which is a population parameter local minimum under a stated condition. They nevertheless require different useful symmetric split directions. A passive controller restricted to that identical law cannot guarantee an immediate expected improvement on both tasks. Input–residual second moments permit strict descent. The associated two-task decision problem has matching necessary and sufficient sample order in signal strength and failure probability. **Locations:** [P2], Proposition 4.1 and Theorems 4.2–4.3, pp. 4–6.

This is not an impossibility of local learning with presynaptic input access, of active probing, or of ordinary training after the split. It also does not say the constant parent already stores substantial target information: the target information is in the input, while the parent activation has zero mutual information with the target. **Locations:** [P2], pp. 4, 6, and Section 8, p. 17.

**Constrained positive-split theorem.** For an even-dimensional noisy-parity construction, fixed positive child proportions give increasing log loss at small incoming radius. A proportion of order `t^(d-4)` produces a decreasing path of order `t^(2d-4)`, with two children, positive normalized outgoing weights, a conserved weighted incoming mean, and a fixed intercept. The residual splitting matrix is zero at the parent. **Location:** [P2], Theorem 5.1, pp. 7–8.

The path approaches a zero-output-child embedding, not a small full-parameter perturbation of equal-weight duplication. It uses population knowledge to select its direction and coefficient. It is neither a theorem that SGD discovers the path nor a general obstruction to other operations or intercept refitting. The reported gains can be exceedingly small. The raw-score estimation cost in Proposition 5.2 is specific to that estimator, not a minimax lower bound on learning the task. **Locations:** [P2], pp. 8–10, especially Proposition 5.2 and Section 6.

**Prior-art boundary.** [P2] explicitly identifies its curvature controller as an implementation of established splitting steepest descent, not a new entropy algorithm. It identifies precedents for high-order effectiveness and escape through zero outgoing weight. Its proposed novelty lies in exact restricted witnesses and quantitative statements, subject to further external comparison. Treat all cited external results as verification leads. **Location:** [P2], Section 3, p. 3.

### 2.3 Phase II: real neural training, with limited success

The geometry-based and random-direction branches share a pre-split checkpoint, final architecture, training samples, optimizer, and update count. The geometric branch has additional matrix-estimation and eigendecomposition costs. Fixed-width compute matching uses an approximate parameter-update proxy, not measured equal FLOPs or equal wall time. **Locations:** [P2], Sections 7.1–7.3, pp. 10–13.

At the designed four-state checkpoint with 1,024 training samples, average log loss after 30 post-growth updates is about 0.65606 for the geometric split versus 0.66809 for random splitting. At 300 updates both are about 0.64928. The short-budget directional advantage is therefore not a durable advantage in that experiment. Ordinary random-start training does not establish a reliable benefit. **Locations:** [P2], Table 1, p. 13; Section 7.4, p. 14.

No-signal tests show harmful forced growth. A disjoint-validation gate can reject proposals, but consumes extra labels and fits an additional continuation branch. Its normal-approximation threshold is expressly heuristic, not a theorem-level finite-sample safety certificate. **Locations:** [P2], Section 7.2, p. 12; Section 7.4, p. 14; Section 8, p. 17.

### 2.4 Phase II: information scores did not establish a reliable selection principle

An initial information score used an antisymmetric activation contrast that did not match the initial symmetric split deformation. The project retained those runs and added an operation-aligned score with new seeds after identifying the mismatch. The aligned score is a binned plug-in conditional mutual information: a three-bin candidate feature conditioned on a three-bin current prediction, not the full neural representation. **Location:** [P2], Section 7.5, pp. 14–15.

The aligned score has no resolved advantage over random growth in the three reported fresh-seed tasks. On the localized nonlinear task, however, the specified entropy proxy has a positive paired advantage over random growth, while the fixed-width comparison still has lower average loss. Preserve both the nulls and this favorable entropy result; neither proves a universal principle. **Locations:** [P2], Section 7.5, p. 15; Table 2 and Figure 4, p. 16.

These selectors were forced to grow. On the linear-null task, continuing with two units outperforms the aligned-score growth method. Thus the experiment did not solve whether growth was warranted. Trained validation can evaluate candidates more directly but pays to train all eight candidates. **Locations:** [P2], pp. 15–16.

### 2.5 The central remaining gap

Each reported neural run contains **one structural decision**. There is no demonstrated stable repeated controller, broad deep-learning benchmark, or nonstationary continual-learning study. The narrow supported bridge is: estimate an input–residual statistic, choose one real split, train the children, and optionally accept or reject with a disjoint holdout. **Locations:** [P2], pp. 16–17, especially Sections 7–8.

The next phase should not silently rebrand those one-event results as repeated autonomous self-organization. Equally, their limitations are not proof that information-guided structural adaptation is impossible.

## 3. Project materials to locate and preserve

[P2] reports that its materials are under `phase2/`, with a `README.md`, `code/reproduce.py`, research notes including `research/prior_art.md`, raw results, figures, and LaTeX sources. It reports preserving the original Phase I files. These are manuscript-reported relative paths, not verified paths for the next runtime. **Locations:** [P2], Section 3, p. 3; Section 9, pp. 17–18.

Inspect the actual directory before running anything. Prioritize the latest source manuscript and bibliography, main experiment runners and configurations, seed-level raw outputs, candidate/event logs, environment instructions, proof objections, and unsuccessful research notes. A Git revision or a file manifest is useful when available; the absence of either should not block scientifically independent work.

The runtime listed in [P2] is historical. Do not assume the next environment has the same operating system, packages, CPUs, or lack of a GPU. Detect the actual environment and follow current documentation when implementation details require it.

Do not treat statements made by a previous chat assistant as additional proofs or raw experimental records. Consult the artifacts. If they are missing, state what cannot yet be checked and label any reconstructed implementation accurately.

## 4. The new assignment — preference, not a predetermined result

The user wants continued original research, rigorous mathematics, actual experiments and plots, an English LaTeX manuscript and PDF, and a clear Chinese explanation. The user has explicitly asked not to restrict the researcher's ideas to a preselected framework.

The next phase should seriously investigate repeated data-dependent structural decisions during training, including the option not to grow, rather than merely producing another one-event toy demonstration. A meaningful process should expose what information guides each action, whether it can be learned from the available data, and what performance/resource consequences follow over a sequence.

No particular entropy estimator, neural architecture, theorem, operation family, benchmark, or positive result has been selected in advance. The researcher may change the framing after independent investigation. Significant theoretical or negative progress is acceptable when it advances the original question and follows genuine exploration, rather than becoming an easy substitute for it.

The detailed research and evidence standards are in `PHASE_III_RESEARCH_BRIEF_EN.md`. These are new instructions, not claims that Phase II already proved them achievable.

## 5. Optional user settings and defaults

These fields may be left unchanged. First inspect available tools, files, and prior explicit permissions; ask only about genuinely blocking ambiguity. Resource settings limit execution, not scientific imagination.

| Setting | User value or default |
|---|---|
| Existing project root | Auto-detect from the workspace; identify before editing. |
| Working output location | A separate `phase3/` directory or non-destructive branch in the project. |
| Source of truth | The supplied PDF versions above, plus explicitly identified newer project files. Investigate discrepancies. |
| Existing CPU/GPU access | Use only resources actually provided and authorized; do not infer hardware from historical notes. |
| Additional paid expenditure | None unless explicitly authorized by the user. |
| Local dependencies | Project-local environment only, within available permissions; no unapproved system-wide changes. |
| Public research access | Use available browsing to inspect lawful public primary sources; record blocked or unavailable sources. |
| External services and private data | No paid APIs, external private-data uploads, publication, or submission without permission. |
| Runtime limit | Respect actual session and user-specified limits; save resumable state at a real boundary. |
| Subagents | Use available parallel research capabilities purposefully within authorized resources; no fixed agent count. |
| Scientific priority | Substantial theory plus serious investigation of repeated trainable adaptation; freedom to reformulate. |
| Required tools or model family | None beyond those actually available; do not invent capabilities. |
| Output language | English manuscript, code documentation, and technical record; Chinese explanatory report. |
| Publication target | No mandatory venue/template; prioritize correctness, importance, originality, and evidence. |
| Author metadata | Leave unset until supplied; do not infer affiliation or submit on the user's behalf. |

An empty budget or runtime field is not unlimited authorization. Unavailable source files do not require abandoning unrelated theory or independent experiments. Preserve existing work, proceed where authorized, and keep uncertainties explicit.
