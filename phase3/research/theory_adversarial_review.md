# Independent adversarial review of Phase III theory

Reviewed artifact: `research/independent_theory.md`, complete Sections 1–9 as present at review time. The LaTeX transfer was not yet present. Reviewer is the independent-alternative investigator, not the proof author. The full proof text, not a summary, was inspected. The verdict is **no detected algebraic counterexample to the stated restricted results**, with important scope and framing requirements below. Agreement is not an independent formal verification.

## Checked proof obligations

1. **Brier expansion and variance.** `D=h(2Y-p-q)`, `Delta=2E[h(eta-p)]-E[h^2]`, and total-variance decomposition are correct. The upper bound `Var(D)<=4S` follows from `|2Y-p-q|<=2`; the lower bound under `a<=eta<=1-a` follows from the conditional noise variance. Both require predictions in [0,1] and Brier loss. The nested-Bayes case gives Delta=S because the fitted conditional expectation makes `(Y-q)h` orthogonal. This does not extend to arbitrary retrained neural branches.
2. **Concentration constants.** Centering D gives absolute bound 2. The factorial estimate in the stated Bernstein proof is valid at k=2 and k=3 with equality and remains valid inductively. The proposed radius is conservative but valid. At `n>=128 Sbar u/Delta^2`, its square-root term is at most Delta/4; at `n>=16u/(3Delta)` the linear term is at most Delta/4. Strictness at the acceptance threshold should be stated as in the note. The power conclusion is for a pre-audit bound on S; substituting a measured S without an uncertainty term is not justified.
3. **One-event testing constant.** The two Bernoulli laws differ by Delta/(2d). The chi-square upper bound on KL against Bernoulli(1/2) is Delta squared/d squared. The sequential likelihood-ratio argument is valid for finite expected stopping because increments are bounded here. Binary contraction gives the correct KL direction and lower bound `kl(1-beta,alpha)`. The result matches the leading scaling, not an exact optimal constant. The title “sharp” should mean order-sharp rather than constant-sharp.
4. **Three-ReLU realization.** At integer support points, `rho(x-t+1)-2rho(x-t)+rho(x-t-1)` is the indicator of t. The prescribed coefficients are a realizable addition; the theorem does not cover learning the knots or the amplitude. ReLUs at adjacent knots could be shared to reduce representation size, but that does not invalidate this allowed three-unit module implementation.
5. **Serial lower bound.** Earlier paired losses at s<t have a law depending only on theta_s, since all off-s coordinates map to the zero observation. Consequently the retained transcript really is indistinguishable under P and Q_t for this interface, even with random stopping. The Bernoulli-KL upper bound is actually `(16/15)*epsilon^2/K` at worst, so the used `2*epsilon^2/K` is valid. Each useful action has movement and gain epsilon squared/K. Summing costs yields the displayed K squared law. The sum is over all proposed opportunities, not the random accepted count; the manuscript must retain this distinction.
6. **Matching construction.** Informative paired-loss observations are always nonzero because epsilon>0 and epsilon<1. Waiting for m such observations has mean Km. The threshold gap epsilon/4 gives Hoeffding error `exp(-m epsilon^2/8)`. Matching is in K, epsilon, and comparable small error levels; the upper log(1/min(alpha,beta)) and lower binary KL need not be constant-comparable for every asymmetric error regime.
7. **Shared-batch upper bound.** With the stated n, every coordinate count exceeds n/(2K) except with probability at most `K exp(-n/(8K))`. Conditional label error adds at most `K exp(-n epsilon^2/(16K))`. The two terms sum to at most delta. It is valid because the candidate family, per-coordinate statistic, and threshold are fixed before these labels; installing already-tested disjoint modules sequentially does not make those tests newly adaptive.
8. **Risk-budget corollary.** Cauchy–Schwarz is applied correctly for deterministic positive gains. The premise of an inverse-gain lower bound does the scientific work. It cannot be inferred solely from a fixed loss budget or from the observation that many neural gains are small.

## Objection A: independent new samples do not erase old information

**Severity: high for framing, not a counterexample to the stated theorem.** The serial result is a lower bound for a restricted evidence interface, not for general repeated neural adaptation. It assumes an observer that lacks raw label information about every future candidate coordinate. The main trainable controller has already observed full supervised training examples and fitted candidates; those observations can distinguish the tested environments before any audit. A newly independent audit batch does not imply zero initial KL. Therefore the result must not be described as an unavoidable K squared label complexity of the implemented learner, information-guided growth in general, or growing versus fixed-width training.

**Required resolution.** Name the paired-loss-only/reset interface in the theorem lead and main results summary. Put the sharing escape immediately next to the lower bound. Explicitly state that the empirical controller is covered by the finite-sample acceptance guarantee, if implemented correctly, but is not a member of the lower-bound model with respect to its entire information history. The clean interpretation is a cost of one evidence-handling policy.

**Useful quantitative extension, with a different error convention.** If error requirements are marginal rather than conditional on every possible history, initial information H contributes `I_t=KL(P_H,Q_{t,H})`, giving

\[
E_P N_t\ge\frac{(b_{\alpha,\beta}-I_t)_+}{\kappa_t},
\]

where kappa_t is the KL of one fresh observation. This follows by chain rule for the stopped transcript and binary contraction. In the disjoint-module family, suppose an initial independent full-data batch has n0 samples, after which only old paired-loss summaries are retained. Then `I_t=n0*kappa_t`, since all later s<t observations are generated by an environment-common transition conditional on that initial batch. Using `kappa_t<=2epsilon^2/K` gives

\[
\sum_t E_PN_t\ge K\left(\frac{K b_{\alpha,\beta}}{2\epsilon^2}-n_0\right)_+.
\]

This makes the restriction tangible: enough initial shared evidence can remove the remaining lower bound. It is an elementary extension, not a proposed new major theorem. It must not be inserted under the original stronger conditional-power assumptions without explaining the change.

## Objection B: conditional power is a substantial additional requirement

**Severity: high for interpretation.** Requiring safety and power conditional on every admissible history is stronger than a conventional guarantee averaged over training histories. A controller can have excellent marginal power while failing on unlucky earlier histories. Conversely, even if past-data laws differ, requiring both conditional properties at each common full-support history can force new evidence; initial-information KL cannot simply be credited in such a conditional test.

**Required resolution.** State separately: (i) the implemented fresh gate has conditional type-I control, (ii) its power is measured empirically and not guaranteed at all naturally trained states, and (iii) the serial lower bound assumes conditional power by construction. “It is costly to be both safe and sufficiently powerful under this interface” is supported; “safety is costly” without the power qualifier is not (always-reject has zero cost).

## Objection C: movement/gain is a scale explanation, not a universal optimum

The one-event lower bound is an existence witness at fixed movement and gain; another pair with the same numerical mean can be noiseless and easy. It does not prove a lower bound for every empirical pair with large S/Delta. The implemented empirical-Bernstein gate responds to sample variance, which is related to movement under specified noise assumptions. Large measured S/Delta is consistent with costly certification, but does not alone identify candidate optimization failure, sample optimality, or a causal reason for growth. Report positive, negative, and unresolved candidates separately, and do not stabilize an undefined ratio by quietly excluding hard failures.

## Objection D: oracle realization and finite-support scaling

The theorem is a stationary histogram-like task embedded exactly in a ReLU network; knots, order, and amplitudes are supplied. This is scientifically useful to show that the evidence problem is compatible with neural operations, but it does not advance candidate discovery. As K increases, each candidate's support mass is 1/K. The extra factor K is the cost of acquiring irrelevant labels anew at each isolated test. Shared counters or targeted sampling remove it, as the note correctly proves. It is not a universal curse of serial decisions or proof that retaining more neurons requires quadratic data. The main empirical study must provide the ordinary-state learning contribution independently.

## Objection E: theorem-level novelty remains modest

The one-event argument is standard sequential testing; the sum is a direct tensorized/disjoint-coordinate specialization. AdaNet already supplies repeated empirical stopping, Growing Tiny Networks supplies realizable residual geometry, and the August 2026 Huang preprint already explicitly combines representation-certification semantics with a sequential KL/task-loss bill under fixed channels. The distinctive package can be the exact movement/gain calibration, restricted serial/shared-evidence separation, implemented repeated controller, and honest resource/attribution evidence. It is not presently justified to describe a new general theory of autonomous structural learning or first representation-certification lower bound.

## Minor technical edits

- Replace “conditioning on any earlier transcript of positive probability” with “for almost every earlier transcript under their common law,” since independent randomization may be continuous.
- State `0<alpha,beta<1` and `alpha+beta<1` explicitly wherever binary KL is used.
- If using finite K opportunities, predeclare error allocations; if the number of opportunities is adaptive or unbounded, require a predictable summable schedule. A fixed per-event delta does not give a lifetime guarantee.
- If multiple candidates use one fresh batch, a multiplicity correction must include every audit-dependent choice, or the chosen candidate must already be fixed independently of that batch.
- Distinguish the zero-gain Q_t witness at theta_t=epsilon/2 from a no-signal coordinate theta_t=0. Both are covered by the type-I premise; only the former sets the proof's KL comparison.
- Learning curves for successive acceptances do not themselves telescope safely through untested continuation updates. The gate must compare the actual next installed model to the actual previously installed model, or state a weaker branch-relative guarantee.

## Resolution status at handoff

All objections have been sent to the root and theory authors. The independent theory note already contains most of the required restrictions, initial-information warning, and sharing counterexample; the remaining risk is losing them when condensed into abstract/manuscript claims. No theorem was silently altered by this reviewer. A final LaTeX/implementation cross-check remains necessary after those files are finalized.
