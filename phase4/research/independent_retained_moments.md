# Retained label moments and the residual price of a changed prediction

Independent mathematical investigation, 2026-09-15 UTC. This note derives a complete, bounded characterization. Its upper-bound mechanisms are established control variates and simultaneous inference. Its lower bound is a direct sequential change-of-measure application. The joint characterization is new to this project; substantial external originality is **not established**.

## 1. Model and exact identity

Let X have a known law μ on a finite set of size m, with μ_i>0. Write
⟨a,b⟩=Σ_i μ_i a_i b_i and ||a||_p=(Σ_i μ_i |a_i|^p)^(1/p). Labels Y∈{0,1} have otherwise unrestricted conditional signed mean g_i=E[2Y−1|X=i]∈[−1,1]. A fixed retained dictionary has columns b_1,…,b_d and span V. Its **population-moment interface** reveals only m_j=⟨b_j,g⟩. This is a restriction on information access. It is not a rank lower bound for arbitrary physical memory or for finite-sample real-valued encodings.

For predictions p,q∈[0,1]^m put h=q−p and c=⟨h,1−p−q⟩. Expanding squares gives

    Δ_g(p,q) = E[(Y−p(X))²−(Y−q(X))²] = c+⟨h,g⟩.

Thus only h, not p and q separately, multiplies the unknown label means. The term c can be computed from known μ and the predictions. Unknown μ requires additional covariate-distribution uncertainty; it is not covered by dropping c's error.

## 2. Sharp robust recovery from approximate moments

For nonnegative tolerances e=(e_1,…,e_d), suppose an observed vector z satisfies |z_j−m_j|≤e_j. For fixed h define minimax absolute reconstruction error

    R(h,B,e)= inf_T sup_{g∈[−1,1]^m, |z−Bᵀ diag(μ)g|≤e}
                  |T(z)−⟨h,g⟩|.

The infimum ranges over every function T, including nonlinear ones.

**Theorem 1 (exact retained-moment ambiguity).**

    R(h,B,e)
      = max_{||u||∞≤1, |Bᵀ diag(μ)u|≤e} ⟨h,u⟩
      = min_{a∈R^d} { ||h−Ba||_1 + Σ_j e_j |a_j| }.

In particular R(h,B,0)=dist_{L1(μ)}(h,V), and exact gain recovery for every possible label law is possible if and only if h∈V.

**Proof.** For any a, use T(z)=aᵀz. Its error is
|⟨h−Ba,g⟩+aᵀ(m−z)|≤||h−Ba||_1+Σ e_j|a_j|.
This proves the upper bound by taking the infimum. For the lower bound choose z=0. Every feasible u in the maximum, as well as −u, is consistent with z=0. Their target values are opposite; any one number T(0) has error at least |⟨h,u⟩| on one of them. The feasible set is symmetric, compact and nonempty, so the maximum is attained and nonnegative.

For completeness, the equality of the maximum and minimum is finite linear-program duality. Maximize Σ μ_i h_i u_i subject to −1≤u_i≤1 and −e≤Bᵀdiag(μ)u≤e. Assign nonnegative multipliers s,t to the moment upper/lower constraints. Maximizing the Lagrangian over the box gives ||h−B(s−t)||_1+eᵀ(s+t). For fixed a=s−t the least eᵀ(s+t) is Σ e_j|a_j| (choose positive and negative parts). The primal is feasible and compact, and the dual is feasible (a=0), so elementary finite LP strong duality applies. This also proves attainment. With e=0, a finite-dimensional subspace is closed, hence zero distance is equivalent to membership. Adding known c to T leaves the error unchanged. ∎

**Exact decision obstruction.** Let e=0 and h∉V. Choose symmetric predictors p=(1−h)/2 and q=(1+h)/2, permissible whenever ||h||∞≤1. Then c=0. The maximizing u above yields two label laws g=±u with exactly the same retained moments and strictly opposite gains ±dist_1(h,V). Any randomized no-new-data acceptance rule has the same acceptance probability under both laws. It cannot have type-I error α and power 1−β if α+β<1. This is exact indistinguishability, not a numerical rank argument.

**What the theorem does not say.** A scalar real number can encode a finite label vector. Even a fixed scalar empirical linear sketch with rationally independent weights can encode all finite integer count vectors. Population linear moments do not have this loophole because their domain contains an open real cube; finite-sample distributions of empirical moments can also convey information absent from their expectations. Therefore Theorem 1 does not establish memory bits, neural width, or finite-sample summary sufficiency.

## 3. Matching fresh-evidence order after exact retention

Fix h∈[−1,1]^m. Let v be its L2(μ) orthogonal projection on V, r=h−v, S=||r||²_2 and M=||r||∞. Exact retained moments determine A=c+⟨v,g⟩. Draw n fresh iid full pairs, independently of the retained information and of the current pair's construction, and form

    Δhat = A + n^(−1) Σ_i r(X_i)(2Y_i−1).

**Theorem 2 (residual upper bound).** For all u>0,

    P(|Δhat−Δ| > sqrt(2 S u/n)+4 M u/(3n)) ≤ 2 exp(−u).

The one-sided lower endpoint has failure probability exp(−u). Testing positivity at that endpoint has type-I error at most exp(−u). If Δ≥γ>0 and

    n > max{32 S u/γ², 16 M u/(3γ)},

then power is at least 1−exp(−u). The strict sample inequality ensures the radius is less than γ/2 and avoids equality at the acceptance threshold. For integer n, add one to the floor of the displayed maximum.

**Proof.** Put W=r(X)(2Y−1). E W=⟨r,g⟩, E W²=S, Var(W)≤S and |W−E W|≤2M. The centered variable Z obeys, for k≥2, E|Z|^k≤(2M)^(k−2)E Z². The series for its moment generating function, k!≥2·3^(k−2), and log(1+x)≤x give

    log E exp(λZ) ≤ λ² S / [2(1−2M|λ|/3)]

for |λ|<3/(2M). Markov's inequality and independent multiplication give
P(n^(−1)ΣZ_i≥t)≤exp{−nt²/[2(S+2Mt/3)]}.
The radius sqrt(2Su/n)+4Mu/(3n) makes the exponent at least u. Replacing Z by −Z proves the two tails. The sample conditions make the square-root term and linear term each at most γ/4. A strict version of the conditions makes the radius less than γ/2, which proves power from the lower-tail event. If S=0 then r=0 μ-a.s., M=0 on the finite support and the gain is already exactly known; no samples are needed. ∎

**Theorem 3 (matching residual lower bound).** Suppose S>0, 0<γ≤S/(2M), and α,β∈(0,1), α+β<1. Let p=(1−h)/2 and q=(1+h)/2. Consider all binary-label laws and any test which receives the exact V-moments, then a fresh iid stream, may randomize, and stops almost surely under the two laws below. If it accepts with probability at most α under every Δ≤0 law and at least 1−β under every Δ≥γ law, there is a Δ=γ law for which

    E N ≥ kl(1−β,α) · S/γ².

This remains true even if the test observes full fresh inputs and labels, not merely residual loss differences.

**Proof.** Let P_0 have g=0 and P_1 have g=γr/S. The size condition ensures |g|≤1/2, so both laws have conditional probabilities in [1/4,3/4]. Orthogonality gives ⟨b_j,g⟩=0 under both laws, hence the exact initial transcript is identical. Symmetry gives c=0, Δ_0=0, and Δ_1=(γ/S)⟨h,r⟩=γ, because ⟨h,r⟩=S.

For a Bernoulli law with mean (1+t)/2 against mean 1/2,
kl((1+t)/2,1/2)≤t². This follows from kl(a,b)≤(a−b)²/[b(1−b)], obtained by applying log x≤x−1 to both terms. Averaging over unchanged μ gives KL(P_1,P_0)≤γ²/S.

If E_1N=∞ the result is immediate. Otherwise bounded log-likelihood increments and a common stopping/randomization rule give

    KL(stopped transcript under P_1, under P_0)
      = E_1N · KL(P_1,P_0).

Indeed the stopped log ratio is Σ_{i≥1}1_{N≥i}log(dP_1/dP_0)(X_i,Y_i), absolute integrability follows from bounded increments and E_1N<∞, and {N≥i} is measurable before draw i. Conditional expectation yields the identity. Binary data processing onto the acceptance event lower-bounds this by kl(P_1(accept),P_0(accept))≥kl(1−β,α). Combine the bounds. ∎

For α=β=δ≤1/4 the lower logarithm is (1−2δ)log((1−δ)/δ), within constant factors of log(1/δ). The small-margin condition also makes M/γ≤S/(2γ²), so the second upper-bound term is absorbed. Thus upper and lower have the same order S γ^(−2) log(1/δ). This is a minimax statement for the **fixed exact-moment interface**, not for free full historical data. The useful quantity is residual prediction movement; total movement ||h||² can exaggerate the additional evidence requirement arbitrarily.

## 4. Finite historical evidence and adaptive pairs

Fix b_j before an old iid sample H of size N_0. Let |b_j|≤B_j. Store z_j=N_0^(−1)Σ b_j(X_i)(2Y_i−1) and e_j=B_j sqrt[2 log(2d/δ_0)/N_0]. Hoeffding and a union bound imply the single event E_0={|z_j−m_j|≤e_j for all j} has probability at least 1−δ_0. An arbitrary amount of fitting, predictor selection and adaptation may use H afterward.

At decision t, condition on all pre-audit history; choose p_t,q_t,a_t, and audit size n_t before seeing the next audit. Set v_t=B a_t, r_t=q_t−p_t−v_t, c_t as above, historical radius H_t=Σ e_j|a_tj|, and fresh radius F_t=sqrt[2||r_t||² log(1/δ_t)/n_t]+4||r_t||∞log(1/δ_t)/(3n_t). Then

    L_t = c_t+a_tᵀz + average_fresh[r_t(X)(2Y−1)] − H_t−F_t

satisfies P(there exists t with L_t>Δ_t)≤δ_0+Σ_tδ_t. This holds for adaptively chosen candidates and arbitrary reuse of the old moments.

**Proof.** On E_0, all coefficients a simultaneously obey |aᵀ(z−m)|≤Σe_j|a_j|; this is deterministic, so adaptive a_t is harmless. Conditional on each history, the fresh residual is fixed and Theorem 2 gives the one-sided failure probability δ_t. A union bound over the old failure event and conditional fresh failures gives the result. Countably many decisions follow by continuity from finite unions. ∎

Completed fresh labels may later enter fitting, provided each later residual audit is again independent. Adding them to the *retained inference region* needs simultaneous confidence bounds for the updated moment estimator across update times. If the dictionary itself changes based on old labels, evaluating its new columns on those old labels is not justified by E_0. Raw retrospective reevaluation needs a uniform class argument or fresh data.

This is a standard simultaneous-confidence-set construction. It transfers retained estimates and their uncertainty; it never restarts an old product as though the prediction pair were unchanged. The variance-minimizing L2 projection need not minimize total H_t+F_t with noisy history. Shrinking a_t, or even a_t=0, may be better. When r_t=0, H_t is an uncertainty floor; no amount of **residual-only** audit can shrink it. A new raw audit or refreshed moment confidence region can remove that floor.

## 5. Scope, prior art, and recommendation

The exact Brier reduction is elementary. Theorem 1 is a finite optimal-recovery/LP-duality specialization. Theorem 2 is classical control-variate variance reduction plus Bernstein. Theorem 3 is a project-derived residual construction inside classical sequential testing; no new change-of-measure principle is claimed. Section 4 is standard uniform inference. This is a coherent extension of the earlier disjoint-module illustration into arbitrary finite action geometry, but an original major theorem has not been established by this investigation.

Relevant primary-source comparisons and reading scope are in `independent_source_audit.md`. Executable checks and controlled simulations are in `independent_checks.py`; raw outcomes and plots use the `independent_` prefix. The interpretation is that historical evidence can have action-specific value, not that all structural adaptation must pay a universal cost or that entropy is the correct score.

## 6. Adversarial audit

- **Real scalar encoding:** addressed by explicit population-moment interface; no physical memory claim.
- **Empirical-moment distribution leaks:** the lower bound does not apply to all empirical-summary distributions merely because their population expectations match.
- **Known μ:** essential for c, Gram matrix and residual norms. Unknown μ needs independent uniform bounds or new full loss audits.
- **Projection range:** v may exceed [−1,1]; this does not invalidate W, but M must be the actual residual sup norm. M is not assumed ≤1.
- **Small margin:** necessary for the specific bounded posterior lower construction. No lower rate is claimed outside γ≤S/(2M).
- **Stopping:** fixed-size upper bound is not an anytime-valid test. Allocate error across fixed inspection times or use a valid confidence sequence.
- **Histories:** exact oracle moments cannot silently stand for arbitrary informative training histories; the latter could distinguish P_0 and P_1 and invalidate the lower bound.
- **Adaptive queries:** Section 4 covers adaptation because moment coverage is simultaneous. It does not cover fitting a new dictionary on the same old labels without a class-uniform argument.
- **Scientific novelty:** known control-variates and optimal-recovery results sharply limit any novelty rhetoric. Treat this as a carefully proved research note until a stronger original increment survives primary-source review.
