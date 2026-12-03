# Independent all-domain review of the entropy Lipschitz closure

Review target: `F01-sharp-source-mass-lem-entropy-lipschitz`.
Review date: 2026-10-12 local time. This is an independent paper-proof and source-interface review, not a Lean build receipt. Shared control was active and `STOP.json` absent before the review batches.

**Decision.** The original lemma is true on its full stated domain. The proposed outer-square-root regularization followed by positive-coordinate approximation proves exactly the original constant and domain. No extra positive-entropy hypothesis is needed. The checked scalar log-moment theorem is a suitable dependency. No completed Lean entropy declaration was present when this review was written, so the full source claim must remain open until the actual exported theorem, build, axioms, and source mapping are reviewed.

## Exact source and prerequisites

Let the index set be finite and nonempty, let every weight `mu_i > 0`, and require `sum mu_i = 1`. Set `mu_* = min_i mu_i`, `M = 1/mu_*`, and `C = 2 + log M`. Then `0 < mu_* <= 1`, `M >= 1`, and `C >= 2`. The normalization to a probability vector is substantive: the entropy nonnegativity and normalization cancellation below depend on it. An arbitrary positive finite measure is not the same theorem.

For a nonnegative vector `u`, write

\[
q(u)=\sum_i\mu_i u_i^2,\qquad
\psi(x)=\begin{cases}x\log x,&x>0,\\0,&x=0,\end{cases}
\quad
H(u)=\sum_i\mu_i\psi(u_i^2)-\psi(q(u)).
\]

For `q(u)>0`, this is exactly the source entropy, with `0 log(0/q)=0`. For `q(u)=0`, strict positivity of the weights gives `u=0`, and the displayed expression gives `H(0)=0`. Thus `F(u)=sqrt(H(u))` matches the source convention including its exceptional zero-vector definition. This expression is the useful formalization bridge; defining `Real.log 0 = 0` alone does not supply the required continuity proof.

## Complete proof without an entropy-zero gap

1. **Continuity on the closed domain.** The function `psi` is continuous on `[0,infinity)` because `x log x -> 0` as `x -> 0+`. Finite sums, squares and the displayed entropy identity therefore make `H` continuous on the whole nonnegative orthant, including the zero vector.

2. **Nonnegativity.** For strictly positive `u`, `q>0`, `z_i=u_i^2/q>0`, and `sum mu_i z_i=1`. The elementary inequality `z log z-z+1>=0` gives

   \[
   H(u)=q\sum_i\mu_i(z_i\log z_i-z_i+1)\ge0.
   \]

   For nonnegative `u`, take `u+epsilon*1` and use the continuity from step 1 as `epsilon -> 0+`. Consequently `F=sqrt H` is continuous throughout the closed domain, also at zero entropy and at `u=0`. This argument does not depend on the desired Lipschitz conclusion.

3. **Regularize only the outer square root.** Fix `delta>0` and define `F_delta(u)=sqrt(H(u)+delta)` on the strictly positive orthant. It is continuously differentiable there, even when `H(u)=0`. The exact derivative is

   \[
   \partial_iH(u)=2\mu_i u_i\log(u_i^2/q),\qquad
   \partial_iF_\delta(u)=\frac{\mu_i u_i\log z_i}{\sqrt{H(u)+\delta}}.
   \]

   In particular, differentiating the `-q log q` term is essential: its `+1` contribution cancels the corresponding term from the first sum. There is no omitted factor of two.

4. **Use the scalar inequality on its established domain.** Since `mu_i u_i^2 <= q`, each `z_i <= 1/mu_i <= M`. The already proved scalar log-moment inequality gives

   \[
   \begin{aligned}
   \sum_i\frac{(\partial_iF_\delta(u))^2}{\mu_i}
   &=\frac{q\sum_i\mu_i z_i(\log z_i)^2}{H(u)+\delta}\\
   &\le\frac{Cq\sum_i\mu_i(z_i\log z_i-z_i+1)}{H(u)+\delta}
   =\frac{CH(u)}{H(u)+\delta}\le C.
   \end{aligned}
   \]

   The numerator identity uses both `sum mu_i z_i=1` and `sum mu_i=1`. The positive denominator and `H>=0` justify the last division. At entropy zero the same estimate is valid; no division by `H` occurs.

5. **Apply the one-dimensional mean value theorem.** For strictly positive `u,v`, the entire line segment `w(t)=(1-t)u+tv`, `0<=t<=1`, stays strictly positive. Weighted Cauchy–Schwarz and step 4 yield

   \[
   |(F_\delta\circ w)'(t)|
   \le\Bigl(\sum_i(\partial_iF_\delta)^2/\mu_i\Bigr)^{1/2}
       \Bigl(\sum_i\mu_i(v_i-u_i)^2\Bigr)^{1/2}
   \le\sqrt C\,\|v-u\|_\mu.
   \]

   Continuity on the closed interval and differentiability in its interior give `|F_delta(v)-F_delta(u)| <= sqrt(C)*||v-u||_mu`. This includes segments containing any entropy-zero points; regularization makes counting those intersections unnecessary.

6. **First limit: remove delta.** For fixed strictly positive `u,v`, send `delta -> 0+`. By continuity of the real square root on nonnegative arguments, `F_delta(u)->F(u)` and likewise for `v`. The right side is independent of `delta`, so the inequality survives. No exchange of a derivative and a limit, and no uniform convergence theorem, is needed.

7. **Second limit: restore zero coordinates.** For arbitrary nonnegative `u,v`, apply step 6 to `u+epsilon*1` and `v+epsilon*1`, `epsilon>0`. Their difference is exactly `u-v`. Send `epsilon -> 0+` and use step 1–2 continuity of `F`. This gives the full source conclusion

   \[
   |F(u)-F(v)|\le\sqrt{2+\log(1/\mu_*)}
                    \sqrt{\sum_i\mu_i(u_i-v_i)^2}.
   \]

The one-coordinate probability vector is allowed: its entropy is identically zero. The proof also covers either or both endpoint vectors equal to zero. Neither a lower bound on the vector coordinates nor strictly positive endpoint entropy belongs in the final exported theorem.

## Exact Lean closure review queue

1. Export actual finite-sum definitions of `q`, `H`, and `F`, and prove equality to the source ratio formula when `q>0` plus the source value at `q=0`. Specify a nonempty finite type (or derive nonemptiness from a probability-vector structure).
2. Prove `H>=0` and whole-domain continuity from a noncircular `x log x` boundary argument. A lemma merely assuming continuous entropy or assuming an entropy gradient bound leaves part of this source claim unresolved.
3. Derive the regularized partial or line derivative from those definitions. Show the weighted dual norm estimate using `Project.LogMoment.scalar_logarithmic_moment`; do not replace it with an assumed Lipschitz/gradient premise.
4. Prove the interval theorem with explicit positive-coordinate, `delta>0`, probability-mass and constant-domain obligations. If this is the only compiled declaration, label it a component.
5. Include both limiting arguments and export the original all-nonnegative theorem with exactly the source constant. A conclusion restricted to positive vectors or positive entropy is not full closure.
6. Inspect the exported type, strict build and foundational-axiom receipt for the completed declaration. This review does not certify artifacts that did not yet exist.

This target is an analytic dependency for the four-state source-mass theorem; it is not a theorem about learned hidden features, small-start training, optimizer reachability, or capacity growth. Its full closure is valuable for assurance, but does not close any of those modeling bridges.

## Hash-bound evidence read

| Artifact | SHA-256 |
|---|---|
| `phase4/publication/finite/manuscript/sharp_source_mass.tex` (lemma statement lines 29–46, proof through line 77) | `612b8796921f0828aba1f5db56847227e9c90b1f17eda6c739c33c1363a13e82` |
| `formal_verification_20261011/lean/Project/LogMoment.lean` | `6decc62d81b8c0f820c22305464d3a7ea9dcd741bb7c84b2b5db4fd12bef71ad` |
| `formal_verification_20261011/round4/PLAN.md` | `369d159fdbd8f089ed972701779a5867be795094c4194a32d6b700a263f179fe` |
| `formal_verification_20261011/audit/claim_registry.json` at read time | `5e81101b62f801940adb157c42338a882ac711820aa87946b2512d1075b578cb` |

At this snapshot the scalar lemma is marked `kernel_checked_faithful`; the entropy lemma remains `unformalized_source_statement`. No `Project/*Entropy*.lean` file existed at the read checkpoint. Registry/dashboard counts are not evidence that this target is already closed.
