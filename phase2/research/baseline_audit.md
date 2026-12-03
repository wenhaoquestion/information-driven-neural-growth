# Independent baseline and claim audit

Auditor: Phase II baseline/adversarial subagent. Date: 2026-09-13.

## Scope and preservation

Read `PHASE_II_RESEARCH_BRIEF_EN.md` and `PHASE_II_HANDOFF_EN.md` in full. Inspected the supplied manuscript source `manuscript/main.tex`, included `general_losses.tex`, the original computation `code/quartet_experiment.py`, saved population outputs, bibliography, source manifest, and existing independent audits. No Phase I file was modified. The source-based audit does not independently certify that the supplied PDF and source match byte-for-byte; baseline provenance is separately owned by the lead investigator.

The results intended for reliance are the exact quartet optima, deterministic all-path obstruction, the stochastic interpretation, and the boundary separating population partitions from trained neural units. The general-loss and source-mass arguments were also read for obvious load-bearing defects, but no fresh exhaustive proof formalization of every secondary claim was attempted.

## Actual independent reproduction

Command: `.venv/bin/python phase2/code/audit_quartet.py`.

This second implementation generates assignments by all 4^4 function tables and canonicalizes their labels, rather than using the original recursive partition routine. It computes total risk directly from the eight joint source-label probabilities using sum of `p(z,y) log[p(z)/p(z,y)]`, rather than subtracting within-cell posterior entropies. It independently enumerates compatibility and computes diagonal crossings of risk vectors. The original `evaluate` function is separately rerun without invoking its file-writing `main`. The independent values, rerun values, and saved Phase I results agree within relative `1e-58` on all nine compared fields at each of four scales.

Raw output: `phase2/results/audit_quartet.json`.

| L | Independently evaluated deterministic total-risk price | Unique flat two-cell optimum | Unique flat three-cell optimum |
|---:|---:|---|---|
| 16 | 2.19132719965038790820 | AC\|DB | A\|CD\|B |
| 64 | 4.64118510681726018097 | AC\|DB | A\|CD\|B |
| 256 | 9.49942762516865799670 | AC\|DB | A\|CD\|B |
| 2048 | 27.1253849977005680851 | AC\|DB | A\|CD\|B |

All 15 partitions, seven two-cell partitions, six three-cell partitions, and 18 compatible chains are obtained. Compared quantities include baseline, both excess flat optima, deterministic total and excess prices, randomized-hierarchy value, feasible stochastic upper bound, and both stochastic construction risks. This is an independent algorithmic calculation using the same arbitrary-precision library, not a second formal arithmetic certificate. It evaluates a known population law and is not finite-sample learning.

## Mathematical audit disposition

No substantive mathematical discrepancy was found in the audited Phase I core.

1. The two-cell excess costs `2a,2b,q+r,t,t,u,u` and three-cell costs `a,a,b,b,r,q` exhaust all set partitions. The exact eventual Pareto frontier follows once strict asymptotic ordering is established.
2. The near-pair expansion correctly cancels the `delta log(1/delta)` and linear `delta` terms. The required limits `delta→0`, `delta L→infinity`, and `log(1/delta)=o(L)` hold. The crucial baseline `2c h(w^2)+2w h(delta)=o(w)` is valid under the current scale choice. An older noise scaling mentioned in research notes cannot be imported to the total-risk claim.
3. The random-function construction reproduces the joint law of both channels. Revealing the random tables provides a lower bound, rather than giving a decoder free side information in the original model. Completion from at-most to exact alphabet sizes can be done while keeping both levels nested.
4. The explicit stochastic construction is a feasible encoder. Its half-constant statement is asymptotic. The numerical curve is an upper bound, not an exact finite-L global optimizer.
5. The source-mass comparison handles zero posterior coordinates legitimately because mixture support contains component support. The weighted Euclidean factor-five construction retains the chosen pair and can restore two nonempty cells if reassignment emptied one cell.
6. The endpoint-slope generalization explicitly selects the rare mass after fixing the interior anchor parameter. This protects the differentiability remainder. Setting the rare mass to its upper allowed value without this additional reduction would not follow from the stated assumptions.

## Interpretations that remain prohibited

The population alphabet is not a list of neurons. A new real-valued coordinate is not a nested partition split. The hierarchy obstruction permits an oracle knowing the joint law and cannot be used as a sample-complexity lower bound. The reassigned mass `w` and recovery entropy `2w log 2` do not bound parameter displacement, training cost, memory, or gradient optimization difficulty. The source masses at the largest scale are too rare for ordinary random sampling. The divergent ratios coexist with vanishing absolute risks; this motivates, rather than substitutes for, a new nonrare learning experiment.

## Phase II witness: independent challenges and numerical check

Command: `.venv/bin/python phase2/code/audit_controller_witness.py`.

Raw output: `phase2/results/audit_controller_witness.json`.

This script independently evaluates the proposed two-task tanh witness using direct logistic risk. The source is uniform on `±e1,±e2`. With `b=.5`, signal `eta=.1`, and task posteriors `(.4,.4,.6,.6)` versus their complements, the constant parent logit is zero. Its ordinary parameter Hessian has eigenvalues approximately `0.0409694055` and `0.1136556037`; central finite differences agree within `1e-7`. The residual-weighted split matrix is diagonal with opposite signs; changing tasks reverses it. The corresponding directions improve different tasks. Direct checks over 721 directions and five split radii satisfy the exact average-risk identity below. Ten thousand arbitrary logit tables were also tested as an adversarial numerical check, with seed 809241.

Important boundary failures were deliberately included and confirmed:

- With `b=0`, an equal-weight symmetric tanh split gives zero logit identically, at every radius, although the target carries information.
- With `b=.5, eta=.3`, the parent Hessian has a negative eigenvalue approximately `−.0317168`; the parent is no longer a local minimum. Any theorem asserting that growth escapes a parameter local minimum needs the explicit signal condition.
- A controller seeing the incoming vector `X`, or per-example residual jointly with the weight gradient, escapes the observation restriction. Thus the theorem concerns activation summaries, not all local learning: synapses can ordinarily see presynaptic input.
- A controller allowed task-specific probing or SGD after its first split gains new information. The indistinguishability theorem below is about the immediate selected operation, not the entire later training trajectory.

### Complete stronger finite-operation indistinguishability argument

Let two tasks have the same source law and complementary Bernoulli posteriors `p_−(x)=1−p_+(x)`. Suppose the controller's complete observation has the same distribution in both tasks, and its randomized output logit function is a measurable function of that observation and task-independent internal randomness. Then its distribution `Q` over logit functions is the same under both tasks. This allows arbitrarily many observations as long as their joint law is the same, including iid samples of `(activation,Y,residual)` at the constant parent in the witness.

For any fixed logit function `f`, logistic cross-entropy is

`R_t(f)=E_X[log(1+exp f(X))−p_t(X) f(X)]`.

Therefore, by the pointwise identity `log(1+exp z)−z/2 = log 2 + log cosh(z/2)`,

`[R_+(f)+R_−(f)]/2 = log 2 + E_X log cosh(f(X)/2) >= log 2`.

Integrating over the common `Q` preserves this inequality. The zero-logit parent's risk is `log 2` in either task, so at least one task has nonpositive expected immediate improvement. This proof is exact at finite operation radius; no Taylor argument is needed. It covers any chosen function family, including the two-child tanh split. A direction using paired input geometry can improve the respective task, so the result isolates unavailable decision information rather than lack of representational capacity. This elementary indistinguishability argument is newly applied here, not claimed as a new general decision-theoretic principle.

### Stability calculation for the concrete tanh witness

Write `s1=tanh'(b)` and `s2=tanh''(b)`. At the zero parent, `E XX^T=I/2`, residual means on the two axes are `eta` and `−eta`, and

`S=(eta s2/2) diag(1,−1)`,
`H=(s1^2/8) I + S`.

Hence `H` is positive definite exactly when `eta < s1^2/(4 |s2|)` for nonzero `s2`. At `b=.5`, the upper endpoint is approximately `.2127295321`. A symmetric split at `±r v` changes risk by `r^2 v^T S v/2+O(r^4)`. Since `s2<0`, splitting on the first axis improves the task whose posterior is lower there; the swapped task needs the other axis. These derivative formulas specialize the existing splitting-steepest-descent theory and must be credited as such.

## High-order positive-weight boundary: adversarial prior comparison

The lead's later noisy-parity construction was checked at the level of its stated expansion. For even `d>=6`, let `h=v·X` and use two children with positive weights `p,1−p`, incoming offsets `t v` and `−p t v/(1−p)`. Their weighted mean is unchanged. The leading output perturbation is `tanh''(b) p t^2 h^2/[2(1−p)]`. Parity correlation first appears at order `p t^d`, with coefficient `tanh^(d)(b) product(v_i)`. Logistic prediction cost starts at `p^2 t^4`. Thus setting `p=kappa t^(d−4)` balances both at order `t^(2d−4)`, with coefficient `K kappa^2−eta B kappa`, where `K=tanh''(b)^2 E h^4/32` and `B=tanh^(d)(b) product(v_i)`.

This is consistent with the proposed negative coefficient at `kappa=eta B/(2K)` when `B>0`. It is not a substitute for the lead's uniform remainder proof or numerical run. The fixed-weight obstruction must quantify the weights bounded away from zero if it is to hold uniformly. At each nonzero `t`, the constructive weights are positive; the path approaches the boundary as `t→0`. Calling the construction a fixed positive-weight local descent direction would be false.

Nearest-prior caveat: Ding, Li, and Sun (2026), Theorem 3 and its proof in Section 6.3.1, already obtain escape at a zero output coefficient by taking a suitably small outgoing-weight perturbation correlated with the residual. The possible new claim is therefore the constrained two-positive-child, normalized-weight, preserved-mean, logistic-loss separation with an explicit rate. The prior-art record gives the exact source and narrower comparison. Discovery of boundary-weight escape or the insufficiency of a zero splitting Hessian in general is not a defensible novelty claim.
