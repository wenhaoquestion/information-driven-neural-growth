# Skeptical integrated-manuscript review B

## Scope and disposition

Read `manuscript/main.tex` in full (including a second segmented read of the stochastic, regularity, computation, and interpretation sections), `manuscript/general_losses.tex` in full, `manuscript/references.bib`, the numerical table, `code/quartet_experiment.py`, `code/plot_results.py`, and the saved verification report. Inspected the primary Gneiting--Raftery PDF, Theorem 1, before adding that citation.

No unresolved mathematical objection to the principal deterministic or stochastic theorem was found. The upper-bound theorem and general-generator extension also pass this audit after the local support-condition correction below. This review is not formal verification and did not inspect the compiled PDF; PDF/layout review is a separate project check.

Only the two changes explicitly permitted in the assignment were made to scientific manuscript sources: rare input names U,V were normalized to C,D in `general_losses.tex`, and its proper-score interpretation now cites `gneiting2007`, Theorem 1. Other proposed corrections were reported to the root and applied there.

## Material issues found and resolved during review

1. **Missing absolute-continuity hypothesis in the KL--Hellinger comparison.** The initial proof assumed a bounded likelihood ratio only on the support of Q, then asserted P=0 wherever Q=0. That implication was false: P=(1,0), Q=(0,1) is a counterexample to the stated upper bound. The actual mixture application already had the needed support inclusion, so this did not invalidate the final source-mass theorem. The root changed the assumption to `P_j <= M Q_j for every coordinate`; this correction was reread and verified.

2. **Numerical precision claims exceeded the saved fields and actual check scope.** The initial data file saved some principal scalars and excess chain ratios at 60 digits, but saved the feasible stochastic value only as a float, omitted total chain coordinates at high precision, and compared only the excess price in its extra-precision reruns. The prose and table caption covered more quantities. The root added 60-digit stochastic risks/bounds and total hierarchy coordinates, expanded the 70-extra-digit comparison to six principal scalars, and narrowed/clarified the prose. The revised code and prose were reread and verified; final execution status of this expanded rerun belongs to the root's reproduction log.

3. **Incorrect author given name.** The initial `charvin2023` entry listed Leandro Catenacci Volpi, while the inspected primary paper lists Nicola Catenacci Volpi. The root corrected the bibliography, and the corrected entry was reread.

These issues were not paper-wide mathematical failures. No material issue remains open from this audit, subject to successful completion of the revised reproduction command already running under the root.

## Independent mathematical checks

### Logarithmic quartet

The six cluster costs cover every one of the seven two-cell and six three-cell partitions. The near-pair centroid formula uses c+w=1/2 exactly. With w=e^{-L}, epsilon=w^2 and delta=sqrt(log(2)/L), the error bounds in the entropy expansion are smaller than their stated leading terms. In particular, the cancellation producing

    a=w delta(L-log(2))+O(w delta^2+w^2 L)

is correct. The triple expansion is correct, and the irreducible loss B0=o(w) is the decisive property making total-risk rather than merely excess-risk ratios diverge. The main text correctly warns against transferring this conclusion from the earlier reverse-scale construction.

The inequalities eventually needed for unique flat optima and Pareto dominance follow from the six asymptotics. The two attainable Pareto vectors are correctly identified, and every remaining deterministic hierarchy is dominated by one of them. The exact eventual minimum and its balanced asymptotic constant follow without assuming a greedy algorithm.

The generalized delta statement explicitly includes delta L -> infinity, delta -> 0 and log(1/delta)=o(L), which suffice to preserve the error bounds and baseline comparison. Its sharpness is appropriately restricted to the chosen family.

### Stochastic converse and upper construction

The random-function representation reproduces the entire Markov law because the fine function table and coarsening table are sampled independently of the source and one another. Revealing both tables reduces conditional entropy. For each realization, at-most-three/at-most-two nested partitions can indeed be refined to exactly three and two cells and extended to a complete hierarchy without increasing either risk. This checks the delicate direction of the comparison.

The randomized objective is the maximum of expected risks, not the expected maximum. The manuscript distinguishes these quantities correctly. Its two-vector mixing calculation is exact. The table in the converse is not incorrectly counted as free information available to the actual predictor.

In the feasible stochastic encoder, the middle state's contribution is O(w), the high state's rare failures contribute (1-theta)w delta L, and the merged low state's positive mass is asymptotic to theta w. For fixed theta in (0,1), these give the stated leading risks. Setting theta=1/2 yields the upper constant matching the converse. No finite-L global stochastic optimum is claimed or numerically implied.

### Source-mass upper bound

After the support-condition fix, the scalar KL--Hellinger comparison is valid. The second-derivative argument also works on z<1 because the integral Taylor kernel is nonnegative in the correctly reversed integral. The Euclidean square-root-centroid comparison has the correct directions and factor two.

The four-point Euclidean hierarchy argument was independently checked: minimum pair cost s_* implies V_2^* >= 2s_*; moving the lighter point of a crossing pair bounds cost by 3V_2^*+4s_* <= 5V_2^*. The resulting clusters remain unions of the selected three-cell partition. If a cell empties, splitting the single remaining cell into unions of those three cells cannot increase the cost. Zero-optimum cases are therefore covered without illegal division. This establishes the advertised factor 10(2+log(1/gamma)) and its extension to total risk.

### General convex generators

The adaptive rare-mass selection is necessary and valid. Differentiability at each fixed epsilon yields a uniform o(w) remainder over the shrinking interval containing all relevant centroids. It does not silently assume uniform differentiability at the boundary. The supporting-line bound epsilon s <= 2[phi(epsilon/2)-phi(epsilon)] proves epsilon s -> 0, hence the ordering of source posteriors and ws -> 0. The six-cost asymptotics and hierarchy enumeration follow. The scope is correctly limited to excess loss; neither the theorem nor the abstract upgrades it to total risk.

The bounded-curvature comparison is a valid transfer between hierarchy factors and does not import an unverified numerical squared-error approximation constant. The proper-scoring interpretation uses the correct negative orientation of the convex generator. Gneiting and Raftery (2007), Theorem 1, supports the stated convex representation; the paper is a reward-oriented convention, so Bayes loss here is its negative.

### Minimality, recourse, robustness

The minimal-cardinality argument is correct; the analogous stochastic conclusion also follows since deterministic paths are admissible and no channel beats the flat benchmark. Recovery error w and conditional entropy 2w log(2) are exact for the two optimal partitions. The explicit reassignment sequence moves precisely one rare source state. Open-neighborhood robustness correctly uses continuity of the finite collection of normalized risk vectors and of their convex-mixture minimax value, rather than assuming unproved continuity of stochastic optimizers.

## Claims, computation, and limitations

The abstract, theorem, figure captions, and conclusion consistently distinguish total risk, excess risk, deterministic hierarchies, randomized hierarchy lower bounds, and actual stochastic encoders. The code enumerates the stated 15 partitions and 18 chains, and plot axes use the correct risk versions. The lower stochastic curve is not mislabeled as the stochastic optimum. The manuscript explicitly reports vanishing absolute risks, exponentially rare states, the impracticality of estimating those states by ordinary samples, and the finite-state abstraction's limits for neurons or parameterized networks.

The prior-work discussion identifies the known four-point merge conflict and avoids claiming its qualitative discovery. The unbounded all-hierarchy ratio and the matching stochastic constant are the supported novelty targets. This audit did not establish a universal novelty guarantee and does not convert the targeted search into one.

The squared-loss comparison is reported as the outcome of the sampled family, not a claim that every squared-loss instance has hierarchy factor one. The unresolved sqrt(log(1/gamma)) versus log(1/gamma) worst-case gap is stated as open, consistent with the proved lower and upper bounds.
