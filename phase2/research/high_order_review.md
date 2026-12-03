# Independent review of the nonuniform positive-split theorem

Reviewed `phase2/manuscript/high_order.tex` and the separate grouped population implementation `phase2/code/high_order.py`. Verdict: the theorem and raw-score asymptotics are mathematically supported under their stated fixed-intercept, even-parity, smooth-activation assumptions. No blocking proof error found. This verdict is an audit outcome, not a substitute for the written proof.

## Independent derivation

For each Taylor order n>=2 the coefficient multiplying `sigma^(n)(b) t^n V^n/n!` is

`A_n(p) = p + (-1)^n p^n/(1-p)^(n-1)`.

Thus `A_2=p/(1-p)` and, for even d, `A_d=p+O(p^d)`. Uniformly for p<=1/2, the order-k weighted Taylor remainder is `O(p t^k)`, since the second child contributes at most `C(1-p)[p/(1-p)]^k t^k <= C p t^k`. This validates the important factor p in the joint-limit remainder; a bare `O(t^k)` would not suffice.

Under parity, moments below d vanish, the degree-d moment is `d! product(v_j)`, and degree d+1 vanishes by global sign symmetry. Therefore task signal is `eta B p t^d[1+O(p^(d-1))+O(t^2)]`. The convexity penalty is `K p^2 t^4[1+O(p)+O(t)]`. Setting `p=kappa t^(d-4)` yields exactly the manuscript's coefficient `K kappa^2-eta B kappa`, including its optimal kappa and sign.

Fixed p has a positive fourth-order term; compact p-interval uniformity follows because `E V^4>=1` for every unit direction and the minimum p is positive. The zero second-order matrix and low-degree label-derivative claims follow from the same moment cancellation and have their proper limited scope in the manuscript.

For the raw score, `(Y-1/2)^2=1/4` exactly, so variance coefficient is `sigma''(b)^2 E V^4/16=2K`. The claimed sample order is valid for the specified standard-error-to-mean criterion. It is correctly *not* presented as a universal learning lower bound.

## Independent numerical implementation actually run

Command: `.venv/bin/python phase2/research/high_order_independent.py`.

The independent code enumerates every individual hypercube vertex, evaluates direct Bernoulli log loss using the two label probabilities rather than the cosh risk identity, and obtains tanh derivatives from an integer polynomial recurrence rather than `mpmath.diff`. It uses 100 decimal digits. Raw output is `phase2/research/high_order_independent.json`.

Forty cases were evaluated: d=6,8; t=0.2,0.1,0.03,0.01; fixed p=0.5 and p=0.2; and vanishing-p paths with 0.5, 1, or 3 times the predicted optimal kappa. Applicable entries agree with the parent's grouped enumeration to relative error at most 1.39e-60. At t=0.01 every normalized asymptotic coefficient is within 0.2% of one. The factor-3 kappa path has positive risk change, while factors 0.5 and 1 have negative change; this checks the predicted sign reversal rather than only confirming the preferred path. Independently computed raw-score mean and variance also approach the stated coefficients.

Representative d=6, t=0.01: balanced split increases risk by 4.40092e-10 nats; optimal vanishing-p split decreases it by 3.60417e-19 nats. Representative d=8, t=0.01: balanced increase 4.53860e-10, vanishing-p decrease 7.70587e-28. The tiny absolute size matters.

## Nonblocking corrections and scope cautions

1. Call `E log cosh(f/2)` a **convexity penalty** or a **quadratic loss penalty**, rather than a variance penalty: its leading term is `E f^2/8`, which includes a nonzero mean contribution under the fixed intercept. This is terminology, not a coefficient error.
2. As t approaches zero, p approaches zero. In a fixed two-unit parameterization the limit has a zero-output child; it is a singular neuron birth/unbalanced split. Do not describe this as a fixed positive-weight duplication limit.
3. The direction and kappa use the known target interaction and population derivatives. Their existence is not an implemented mechanism for discovering unknown parity. The manuscript currently discloses this.
4. The proof does not establish stability after intercept refitting, after untied subsequent training, or against all finite displacements. Those restrictions are explicitly acknowledged and should remain visible in the abstract/conclusion.
5. Splitting steepest descent already says zero eigenvalues require higher-order analysis, and boundary-weight escape/signed splitting have prior results. The restricted exact weight-radius asymptotics is the candidate new contribution, not a refutation of existing splitting theory.

## Additional nearest prior found after the numerical review

Ding, Li, and Sun, *A Geometric Characterization of the Stationary Plateau for Two-Layer Neural Networks*, arXiv:2606.04327, submitted June 3, 2026: https://arxiv.org/pdf/2606.04327 . The primary PDF was opened and Theorem 3 with its proof in Section 6.3.1 was inspected. They establish saddle existence after splitting a locally effective neuron even when its inner Hessian is zero. Their construction starts with a zero-output child and then adjusts that child's incoming vector and output coefficient, balancing a linear residual term against a quadratic term. Thus general escape near a vanishing child weight is explicitly prior. Their setting is empirical squared loss and unrestricted coefficient perturbation; the inspected proof does not preserve positive normalized two-child weights and a zero weighted incoming mean, nor derive the present parity-specific exponents. The defensible difference is the constrained, quantitative weight-radius separation, rather than the existence of boundary escape itself.

## Separate checks of the activation-observation theorem

Command: `python3 phase2/research/theory_checks.py` (stdlib only). Output `phase2/research/theory_checks.json`.

At b=0.5, eta=0.15, the local-minimum threshold is 0.2127295321 and the two incoming-weight Hessian eigenvalues are 0.1318271532 and 0.0227978560; independent finite differences agree within 4.0e-9. Direct risk and the exact finite-split formula agree to 2.33e-16 across 1,010 task/direction/radius combinations. The correct-axis immediate gain at epsilon=0.4 is 0.0038769321 nats. Exact binomial classification errors for n=4,...,128 lie between the theorem's testing lower bound and Hoeffding upper bound.
