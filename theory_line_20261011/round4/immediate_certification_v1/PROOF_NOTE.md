# Immediate CE intervals with mandatory abstention

Task R04-T-CU-CERTIFIED-DIAGNOSTIC01. Exact-real mathematics, supplied finite states, no execution or selector adoption. The accepted CU1 identity and CU4 range bound are inputs, not new claims here. Generic sound interval comparison/abstention is already present in Round3 C4/C5.

## IC1. The range-squared remainder

Let C≥2, z∈R^C finite, y∈{0,…,C−1}, and p_c=exp(z_c)/Σ_r exp(z_r). Thus p_c>0 and Σp_c=1. For a finite contribution u∈R^C put

    Δ = CE(z−u,y)−CE(z,y) = u_y+log(Σ_c p_c exp(−u_c)),
    L = u_y−Σ_c p_c u_c,     m=min_c u_c, M=max_c u_c, R=M−m.

For a tanh unit, u=a(v−mean(v)1), where a is its signed activation. Removing the raw contribution av gives the same CE as removing u, because a class-common shift cancels. The following proof also works for an arbitrary probability vector with nonnegative entries summing to1; softmax positivity is the source domain.

**Claim:**

    L ≤ Δ ≤ L+R²/8.                                      (IC1)

Define g(t)=log Σ_c p_c exp(−t u_c) for 0≤t≤1. The finite sum is positive, so g is twice continuously differentiable. Define q_c(t)=p_c exp(−t u_c)/Σ_r p_r exp(−t u_r). Direct differentiation gives

    g(0)=0,  g′(t)=−μ_t,  μ_t=Σ_c q_c(t)u_c,
    g″(t)=Σ_c q_c(t)u_c²−μ_t²
          =Σ_c q_c(t)(u_c−μ_t)² ≥ 0.

For completeness, (u_c−m)(M−u_c)≥0 implies u_c²≤(m+M)u_c−mM. Average with q(t), then subtract μ_t²:

    g″(t) ≤ (M−μ_t)(μ_t−m)
           = R²/4−(μ_t−(m+M)/2)² ≤ R²/4.

Twice applying the fundamental theorem of calculus gives

    g(1)−g(0)−g′(0) = ∫₀¹ (1−t)g″(t) dt.

Indeed g′(s)−g′(0)=∫₀ˢg″(t)dt, and integrating in s over [0,1] yields the displayed integral. Hence the remainder lies in [0,(R²/4)∫₀¹(1−t)dt]=[0,R²/8]. Since Δ−L=g(1)−g′(0), IC1 follows. This proves the constant; no unverified exponential-moment lemma is being cited.

The coefficient 1/8 cannot be decreased uniformly, even for six-class uniform p. Let u have three entries r/2 and three entries −r/2, so R=r and E_p u=0. Then Δ−L=log cosh(r/2). This smooth function has value and first derivative0 and second derivative1/4 at r=0; its integral remainder divided by r² tends to1/8 as r→0. Thus every smaller constant fails for some positive r. This is a sharpness observation about the algebraic bound, not a new independent novelty or formal-coverage credit.

If R=0, u is class-common and Δ=L=0. With softmax p>0 and R>0, the variance is positive for every t, hence Δ>L; the non-strict bound remains convenient and valid in all cases.

## IC2. Dataset interval and optional CU4 intersection

Fix the same nonempty evaluation rows (x_i,y_i), i=1,…,N, and the same full state. No sampling or population statement is involved. For each unit j let a_ij be the signed activation, v̄_j its centered outgoing row, u_ij=a_ij v̄_j, and p_i the **full-model** probabilities on row i. Apply IC1 row by row. For I_j=N⁻¹Σ_i Δ_ij,

    ℓ_j = mean_i L_ij,
    U_j = ℓ_j + mean_i range(u_ij)²/8,
    ℓ_j ≤ I_j ≤ U_j.                                     (IC2)

N=1 is allowed. Since range(u_ij)=|a_ij|range(v_j), the width is range(v_j)² mean_i a_ij²/8. It is not range(v_j)²(mean_i a_ij)²/8; signed cancellations do not remove the second moment. The source raw row can be used directly in the linear term:

    L_ij = a_ij (v_j,y_i − Σ_c p_ic v_jc).

The row mean cancels because Σp_i=1; centering and multiplying every u entry need not be materialized to compute the interval. This is an exact-real algebraic simplification, not a floating-equivalence result.

CU4 supplies Δ_ij≤u_ij,y_i−min_c u_ijc. Therefore a prespecified tightening is

    U*_j = mean_i min{L_ij+range(u_ij)²/8,
                     u_ij,y_i−min_c u_ijc}.

Then I_j∈[ℓ_j,U*_j]⊆[ℓ_j,U_j]. CU4's lower endpoint adds nothing here: E_p u≤maxu implies L_ij≥u_ij,y_i−maxu_ij. Intersect per row before averaging; any implementation must freeze whether the basic or tightened interval is used. Both operands of the minimum are valid upper bounds, so the intersection is nonempty in exact arithmetic.

## IC3. Strict ordering and limits

For any two distinct eligible IDs j,k, simultaneous valid intervals imply

    U_j < ℓ_k  ⇒  I_j < I_k.

This follows directly from I_j≤U_j<ℓ_k≤I_k, also with U*. If U_j=ℓ_k, only a weak inequality follows. Closed intervals that overlap or touch do not themselves certify a strict pair order: the interval stage must return UNRESOLVED. The actual effects may nevertheless differ; a later exact-real oracle or a sufficiently tight, outward-certified computation may resolve the pair. An upper-bound value is not a harm score. Do not sort upper bounds and label that the true ordering.

An exact singleton interval [b,b] determines I=b. Equal singleton intervals can certify equality; otherwise a tie must be proved or remain unresolved. Canonical stable-ID order may be used to display unresolved/tied records, never as evidence of strict harm ordering. The algorithm contract states these obligations and distinguishes a partial relation from a completed ranking. This is the existing generic interval-abstention principle specialized to an immediate CE supplier; it is not a new general screening theorem.

## IC4. Minimal scalar examples

Take C=6, z=0, p uniform, y=0, q=(1,−1,0,0,0,0), and u=tq. Then L=t, R=2|t| and

    Δ(t)=t+log((2cosh(t)+4)/6),
    interval(t)=[t,t+t²/2].

| Contributions being compared | Basic intervals | Permitted interval-stage output |
|---|---|---|
| t=−1/2 versus t=1/2 | [−1/2,−3/8] and [1/2,5/8] | Certify Δ(−1/2)<Δ(1/2) |
| t=1/2 versus t=3/5 | [1/2,5/8] and [3/5,39/50] | Overlap; UNRESOLVED |
| t=0 versus t=0 | [0,0] and [0,0] | Exact tie, no strict order |

The overlap example has Δ(1/2)<Δ(3/5): differentiating gives 1+sinh(t)/(cosh(t)+2)>0 for t>0. This uses additional exact-formula information and does not justify interval-stage guessing. For two rows t=±1/2, mean L=0 and the basic mean interval is [0,1/8], whereas the actual mean effect is log((2cosh(1/2)+4)/6)>0; replacing mean a² by (mean a)² would incorrectly collapse it to zero. These are scalar logit examples, not executed neural checkpoints or new dataset experiments.

## Scope

All statements are exact-real deterministic statements on fixed rows and a fixed unchanged full model. They concern instantaneous physical deletion with surviving parameters unchanged, not any refit/recovery endpoint, gate threshold, future trajectory, or statistical confidence interval. A signed activation, correct row-aligned probability vector and true label direction are necessary inputs to this supplier; they are not free information. Stdlib checks corroborate formulas only. Float64 exp/log/tanh/matmul, centering, dot products, cancellation, summation and interval rounding are unverified; using the same formula in floats does not create a certificate. No new selector, frozen threshold change, implementation adoption, or formal completion is made.
