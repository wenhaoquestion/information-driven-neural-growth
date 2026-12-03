# Independent adversarial review

Date: 2026-10-11. Reviewed the proposed theorem independently, then read `research/INDEPENDENT_MATH.md` and `code/verify_barriers.py`. This review supplies mathematical checks and scope corrections. It is neither an originality certificate nor empirical evidence about trained neural networks.

## Verdict

The exact mixed-support risk, sharp block-exchange threshold, and atomic-path bottleneck formula are correct under the definitions below. I found no counterexample within those definitions. The material risks are interpretation and priority: this is a restricted dictionary revision landscape, not a proof that arbitrary small-start neural growth must get trapped; zero-coefficient resident atoms must count toward width; the full dictionary is singular; and sparse-regression literature already contains strong examples of greedy methods selecting an unnecessarily large exact representation.

The strongest defensible focus is the explicit sharp exchange-size and temporary-width tradeoff. Broad claims that locally indispensable units need not form a globally sparse representation, or that forward/backward greedy schemes can fail, are not new principles.

## 1. Definitions that must be present

Let integers satisfy `m > n >= 2`. Two orthonormal families `E={e_i}_{i=1}^m` and `G={g_j}_{j=1}^n` have all cross inner products `c=1/sqrt(mn)`. Let `y=sum_i e_i=sqrt(m/n) sum_j g_j`. A state is a **resident set** of dictionary atoms, whether or not their fitted coefficients vanish. Its task risk is the minimum squared Hilbert-norm residual after unrestricted signed coefficient refitting. Its objective is that risk plus `lambda` times resident-set cardinality. Hidden features cannot move, and no additional atoms outside `E union G` are available.

For path claims an atomic move adds exactly one absent atom or deletes exactly one resident atom. Simultaneous replacement is a different action. The width cap applies before and after every atomic move. Endpoints are `E` and `G`; arbitrary backtracking is allowed. Every state is refitted, but no time bound for this solve or the structural search is asserted.

The risk is unnormalized: `||y||^2=m`. With unit-norm target `y/sqrt(m)`, divide both risk and the associated penalty thresholds by `m`. An unbounded width ratio as `m` grows is not simultaneously a fixed-signal, fixed-penalty statement.

## 2. Independent projection calculation

Take a state containing `a` old and `p` new atoms. Away from the full union `(m,n)`, its Gram matrix is positive definite. If both families are nonempty its eigenvalues are `1+sqrt(ap/(mn))`, `1-sqrt(ap/(mn))`, and `1` on the remaining directions. If only one family is present all eigenvalues equal one. The empty matrix has no minimum eigenvalue, so conditioning claims must exclude it or use a stated vacuous convention.

Symmetry forces common fitted coefficients `t` on old atoms and `s` on new atoms. The normal equations are

    t + p c s = 1,
    a c t + s = sqrt(m/n).

Solving gives

    t = m(n-p)/(mn-ap),
    s = sqrt(mn)(m-a)/(mn-ap).

Subtracting the fitted inner product with `y` from `||y||^2=m` yields

    R(a,p) = m(m-a)(n-p)/(mn-ap).

At `(m,n)` the formula is `0/0`; define the risk directly as zero because either full family fits. More generally the risk is zero exactly when `a=m` or `p=n`. Otherwise it is positive.

Thus, with `q=m-a`,

    R(m-q,p) = m q(n-p)/[m(n-p)+pq].

This agrees with the independent derivation and rational-support verification code.

## 3. Sharp exchange threshold and gap

For `0 <= b < n`, define

    theta_b = m(n-b)/[n(m-b)].

From `E`, a nonempty edit deletes `q` old atoms and adds `p <= b` new atoms. Its objective change is

    Delta(q,p) = R(m-q,p) + lambda(p-q).

For `q <= p` this is strictly positive when `lambda>0` (including `q=p>0`, because `p<n`). For `q>p`, improvement is governed by the ratio `h_p(q)=R(m-q,p)/(q-p)`. If `p=0`, it equals one. If `p>0`, set `A=m(n-p)` and differentiate on the real interval `q>p`:

    d log h_p(q)/dq = -p/[q(q-p)] - p/[A+pq] < 0.

Therefore the smallest ratio at fixed `p` occurs at `q=m`, where it is `theta_p`. Moreover

    d theta_p/dp = m(n-m)/[n(m-p)^2] < 0.

Consequently all nonempty permitted edits strictly worsen the objective exactly when `0<lambda<theta_b`. At `lambda=theta_b`, the edit `(q,p)=(m,b)` ties; above it that edit improves. When `b=0`, every deletion ties at `lambda=1`, and there are no birth-only moves. This exceptional case matters for the minimum-gap formula.

For `1 <= b < n` and `0<lambda<theta_b`, the exact smallest positive change is

    delta = min{lambda, 1-lambda,
                m(1-b/n)-lambda(m-b)}.

Proof: for fixed positive `p`, `Delta(q,p)` is concave in real `q`, so its minimum on `[0,m]` occurs at `q=0` or `q=m`. At the former endpoint minimize `lambda p` at `p=1`. At the latter, the expression decreases with `p`, since `lambda<theta_b<=1<m/n`, so minimize at `p=b`. For `p=0`, the minimum among nonempty moves is `1-lambda`. For **`b=0` the correct gap is only `1-lambda`**, not the displayed three-term minimum containing an unavailable pure birth.

The simpler sufficient condition `lambda<1-b/n` is valid but strictly weaker when `b>0`; it follows from `R(m-q,p)>=q(1-p/n)`.

## 4. The compact support is globally optimal

The strongest correct statement is: for every `0<lambda<m/n`, the unique globally optimal resident set is `G`.

If `k=a+p<n`, direct subtraction gives

    R(a,p) - m(n-k)/n
      = ma[n(m-n)+p(2n-k)]/[n(mn-ap)] >= 0.

Hence `R(a,p)+lambda k > lambda n`. If `k>=n`, nonnegative risk already gives an objective at least `lambda n`. Equality requires `k=n` and zero risk; because `m>n`, only `a=0,p=n` qualifies. Thus `G` is unique. In particular every local-trap regime above has a global objective ratio `m/n`, not merely a feasible comparator of that ratio.

At `lambda=m/n`, pure-new subsets (including the empty set) tie in objective. For `lambda>m/n`, the empty set is uniquely optimal. Claims beyond the stated open interval should account for those endpoint changes.

## 5. Atomic-path bottleneck: proof, including backtracking

For an integer resident-width cap `m <= w < m+n`, define

    B_w = max_{a=w-n,...,m-1} R(a,w-1-a).

This is exactly the least possible maximum task risk along any atomic path from `E` to `G` under the cap.

**Lower bound.** For every integer `a` in the displayed range, any path must at some time lower its old count from `a+1` to `a`. This remains true with arbitrary reversals. At that deletion, the new count `p` is unchanged. The predecessor cap gives `(a+1)+p<=w`, hence `p<=w-1-a`. Task risk decreases as more new atoms are included, so the post-deletion risk is at least `R(a,w-1-a)`. Taking the maximum proves the lower bound.

**Attainment.** Add `w-m` new atoms to `E`, reaching width `w` at zero risk. Repeatedly delete one old atom and then add one new atom. Each deletion lands at one of the displayed states of width `w-1`; each following birth cannot increase risk. After reaching `(w-n,n-1)`, add the final new atom, then delete all remaining old atoms at zero risk. This has precisely the stated bottleneck.

Let `d=m+n-w`. The equivalent exact expression is

    B_w = m / min_{q=1,...,d} [m/q + n/(d+1-q) - 1].

The denominator is strictly convex for real `q in (0,d+1)` and its unconstrained minimizer is

    q_star = (d+1)sqrt(m)/(sqrt(m)+sqrt(n)).

Thus it suffices to evaluate the clamped floor and ceiling of `q_star`. The continuous expression is an upper bound on the discrete `B_w`, not always an equality; integer rounding must not be dropped.

At `w=m+n-1`, `d=1` and `B_w=m/(m+n-1)`. At cap `m+n`, the minimum is zero. An exactly risk-preserving atomic path therefore needs peak resident width `m+n`. This is a task-risk bottleneck, **not** a proved minimax bottleneck for the penalized objective; the two optimization problems should not be conflated.

## 6. Hard attacks on interpretation

1. **Resident width versus coefficient sparsity.** At `(m,p)` with `p<n`, the unique least-squares fit gives all new coefficients zero. If zero-coefficient candidates are free or silently removed, the path accounting changes. The theorem is correct for instantiated resident units, not for an informal count of nonzero coefficients while retaining uncharged proposals. The penalty definition and implementation must match.
2. **Small-start failure does not follow.** With the complete dictionary available at the empty model, each new atom has squared correlation `m/n`, versus one for an old atom. Greedy exact selection can immediately choose the compact family. After selecting only new atoms, its remaining correlations still favor further new atoms. No assertion that the old checkpoint is reached from a small start is justified without an additional mechanism.
3. **A valid late-revelation corollary is narrower.** If only old atoms are available initially, exact fully corrective one-unit descent run until no improving move remains reaches all `m` old atoms whenever `lambda<1`: each missing old atom improves the objective by `1-lambda`, and each deletion worsens it by the same amount. Revealing `G` only after this convergence creates the stated bounded-birth trap. This proves a changing-candidate-availability example, not a result for a static full dictionary or arbitrary finite training budget.
4. **Unrestricted features bypass the construction.** If a single learned atom `u=y/||y||` is admissible, one unit fits exactly. Continuous hidden-feature changes and multi-unit replacements are excluded. Do not describe this as an impossibility theorem for ordinary trainable neural width.
5. **Conditioning is local to the permitted move class.** Supports containing at most `b` new atoms have minimum Gram eigenvalue at least `1-sqrt(b/n)`. But the full union has a nonzero null vector and minimum eigenvalue zero. Restricted-curvature assumptions on larger unions used by sparse-recovery theorems are not supplied by the local bound. Among proper subsets, eigenvalues can also approach zero with growing dimensions.
6. **Width does not account for all resources.** Candidate-library storage, feature encoding, least-squares solves, and combinatorial search are uncharged. An exact oracle gives more information than training supplies. The result isolates an action/acceptance restriction; it neither proves computational hardness nor offers a budgeted learning algorithm.
7. **Fixed signal scaling changes the conclusion's scale.** Under target normalization, deletion costs become `1/m`, the sharp gate becomes `theta_b/m`, and the bottleneck becomes `B_w/m`. A fixed positive penalty eventually favors removing units. Report width ratios together with this scaling.
8. **Approximate old optimization can alter observed gains.** Exact successor refitting lower-bounds every finite-fit successor risk, so finite fitting cannot escape the stated trap from the exact old fit. If the old checkpoint is itself underfit, an apparent gain can include ordinary coefficient optimization, and the theorem does not isolate it.

## 7. Stability and finite-data limits

The target-perturbation bound in `INDEPENDENT_MATH.md` is valid. With fixed dictionary and `||e||<=eta`, set `Q_S=I-P_S`. Because `Q_E y=0`, expansion gives

    |[R_{y+e}(S)-R_{y+e}(E)]-[R_y(S)-R_y(E)]|
      <= 2 eta sqrt(R_y(S)) + eta^2
      <= 2 eta sqrt(m)+eta^2.

The difference of the two error-only quadratic terms is bounded by `eta^2`, not `2 eta^2`, because each lies in `[0,eta^2]`. A strict gap larger than this perturbation persists. Also `J(E)-J(G)>=lambda(m-n)-eta^2`, as asserted. This changes the target only; it does not establish robustness to arbitrary perturbations of the dictionary.

A uniform absolute query error `epsilon` causes at most `2epsilon` error in an objective difference, so `delta>2epsilon` suffices. This is a deterministic observation-interface statement, not a theorem establishing such an event under adaptive data reuse.

One possible standard sampling transfer is a `(1±epsilon)` subspace embedding on `span(E union G)` (dimension `m+n-1`). It gives `(1-epsilon)R(S)<=R_hat(S)<=(1+epsilon)R(S)` simultaneously for every support, hence the empirical trap for `lambda<(1-epsilon)theta_b`. Obtaining a sample bound requires an actual sampling distribution and moment/leverage assumptions; none should be invented. The embedding transfer itself is standard linear algebra, not a new core result.

## 8. Primary-source priority checks actually performed

- **Tong Zhang, NIPS 2008, Sections 2–3, Figure 3, Theorem 3.1.** FoBa already combines adaptive forward selection, backward deletion, and coefficient refitting. Its recovery theorem assumes sparse-eigenvalue and signal conditions. Its example removes an earlier wrong feature after new features arrive. This is a mandatory antecedent for any claim about adaptive growth/pruning. The theorem here concerns a specific resident checkpoint and does not refute FoBa's from-zero guarantees. [Primary paper](https://proceedings.neurips.cc/paper_files/paper/2008/file/7380ad8a673226ae47fce7bff88e9c33-Paper.pdf).
- **Foster, Karloff, and Thaler, 2015, Appendix B, pages 20–21 of the arXiv version.** Their greedy bad example has many orthogonal disjoint-pair columns representing an all-ones target, while two highly anticorrelated columns also represent it. The greedy procedure selects the large family. This already establishes the underlying larger-versus-smaller-representation phenomenon and a from-zero failure for a different geometry. Our two internally orthonormal families, exhaustive bounded-birth exchanges, and precise atomic-width bottleneck are different statements; a bounded search does not certify their originality. [Primary full version](https://arxiv.org/pdf/1412.4832).
- **Axiotis and Sviridenko, JMLR 2021, Sections 5.1–5.2, Lemma 28.** Section 5.1 discusses the preceding greedy lower-bound family. Lemma 28 gives an `Omega(s* kappa^2)` OMPR obstruction using a diagonal design and gradient/magnitude choices. It is algorithm-specific and does not state an exhaustive exact-refit block-exchange bottleneck. Thus it is relevant prior art, not an identified equivalent of the sharp formula here. Their results make a broad claim of first local-search failure untenable. [Primary paper](https://jmlr.org/papers/volume22/20-661/20-661.pdf).

The independent derivation also cites coherence/uncertainty principles and Fujii's local-search guarantees. I did not redo a complete primary-source equivalence audit of those sources here. The exact circuit/minimax formula's priority remains unresolved; mathematical agreement and finite verification do not settle it.

## 9. Code review

`verify_barriers.py` checks named subsets via rational normal equations, all permitted `q,p` in a finite parameter grid, the global minimizer, and a Dijkstra search allowing all four atomic count changes and arbitrary backtracking. Its rational rescaling of new atoms preserves their spans and is correct. Its path test is genuinely independent of the proposed staircase path, though both use the analytically supplied count-risk function; the separate normal-equation test reduces that dependency.

The recorded computations are useful sanity checks, not proofs or trained-network experiments. The reviewed version does not separately test the exact minimum-gap formula, the rounded closed form for `B_w`, or target perturbations. These are covered by the derivations above; additional checks are optional rather than required for mathematical validity. I did not rerun the script, so I do not independently attest the saved execution counts.

## Recommended final wording

"For an explicit fixed dictionary, a fully refitted exact predictor can have positive deletion cost for every resident unit yet be a strict local minimum of risk plus resident width against every exchange containing at most b births and arbitrarily many deletions. We determine the sharp penalty threshold and the exact minimum risk excursion needed to reach a smaller exact representation under an atomic-edit width cap. These are revision constraints under a specified action class, with complete information and exact coefficient fitting."

Keep publication novelty provisional, identify the prior greedy obstructions, and present the construction as an interpretable stress test for compaction protocols. Any connection to the experimental quadratic-network architecture requires a separate model-transfer argument or explicit empirical test.

## 10. Final manuscript integration review

Read the complete `manuscript/structural_recourse.tex` after its first successful built-in compilation. No manuscript edits were made by this reviewer. The sharp exchange theorem, global uniqueness, exact path formula, stability result, conditioning scope, and target normalization were integrated correctly. The manuscript now explicitly handles the `b=0` exception. For maximal clarity its gap sentence should say `b=0 and 0<lambda<1`; outside this strict-trap interval the minimum pure-deletion increment is not always `1-lambda`.

The small-start claim is also correct. After selecting `p<n` new features, an unused old feature has residualized gain

    (1-p/n)^2 / [1-p/(mn)] <= 1,

whereas an unused new feature has gain `m/n>1`. The inequality follows by expanding the square and using `p/n<1` and `1/m<1`. Thus an exact risk-greedy rule with all candidates available stays in the compact family. The late-library corollary is valid when old-only improving additions continue until none remains; it should not be read as a guarantee for a controller allowed to stop prematurely.

The fresh-audit appendix has the correct paired Hoeffding constant: differences lie in `[-H_t,H_t]`, so two-sided failure at radius `h_t` is at most `2 exp[-N_t h_t^2/(2 H_t^2)]`. A conditional union bound permits selection among candidates and adaptation to **past** audit batches. Its explicit warning against telescoping comparisons to a possibly worsening continuation is correct. The accepted-move bound requires fixed nonnegative objective and comparisons to the retained state, or a continuation whose objective never increases. No erroneous unconditional trajectory guarantee is present.

One material assumption wording should be tightened before finalizing: the appendix currently says `M_t,N_t,H_t,delta_t` are fixed before audit **labels** are viewed. This is insufficient by itself, since choosing sample size or confidence thresholds after seeing audit **inputs**, or stopping according to those inputs, can invalidate fixed-sample population Hoeffding. Require these quantities and all candidate predictors to be measurable with respect to the pre-audit history, fixed before drawing audit inputs **or** labels. Specify i.i.d. audit examples from the population defining `R(f)=E[loss(f(X),Y)]`, independent of that history, and `sum_t delta_t <= delta` almost surely if the allocation is random. The preceding freeze-then-draw ordering suggests that this is already the intended model; this is a precision repair, not a failure of the intended theorem. Conditional failure is then at most the predictable `delta_t`; taking expectations and a countable union bound proves the claimed adaptive event.

The loss-range and compute remarks are correct: bounded logits imply the stated cross-entropy upper bound, clipping changes the risk being certified, and all audit/proposal/fitting cost must be charged. The appendix establishes only local realized-candidate certificates under fresh sampling; it does not establish global compactness, sample-efficient learning, or improvement after further uncontrolled fitting.
