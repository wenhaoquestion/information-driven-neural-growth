# Working derivations: retained population inverses versus empirical residuals

Status: working derivation archive; exact identities and proofs developed 2026-09-20. External novelty NOT established. Independent audits completed in reviews/theory_review.md and reviews/theory_numerical_audit.json. The final, precise statements and complete proofs are manuscript/theory.tex (including the square-integrability condition on adaptive B). These are not claims about all memory-limited learners.

Let X~N(0,I_d), H(X)=XX^T−I_d, q_A(X)=<A,H(X)> for A symmetric, Y=q_A*(X)+ξ with independent Eξ=0, Eξ²=σ². A signed quadratic neural network realizes B=Σ_j a_j w_jw_j^T, predictor Σ a_j[(w_j^TX)²−||w_j||²]. Eigenvectors are unknown to the learner.

## T1: exact geometry (classical)

E[q_A q_B]=2 tr(AB); hence R(B)−R(A*)=2||B−A*||_F². Also .5E[YH]=A*. This is Wick/Isserlis, not a new principle.

## T2: a fixed-summary growth trajectory collapses to one spectral estimator

Given a fixed symmetric S, B_0=0. At each step choose a unit eigenvector v of S−B_t having greatest absolute eigenvalue λ, then B_{t+1}=B_t+λvv^T. Ties may use any orthonormal eigenbasis in the tied subspace; do not choose zero when any nonzero eigenvalue remains. Inductively B_t is a hard spectral truncation of S and S−B_t comprises the unselected eigenpairs. A stopping rule |λ|≤τ exactly yields the hard-thresholded S (apart from threshold equality convention). These repeated operations do not extract new information or directions after S was formed.

The empirical residual correlation is instead S_n−T_n(B), where S_n=(2n)^−1ΣY_iH_i and T_n(B)=(2n)^−1Σ<B,H_i>H_i. Conditional on data-adaptive B, neither E[T_n(B)|B]=B nor S_n−T_n(B)=S_n−B follows. For fixed independent B, E T_n(B)=B only after averaging the input sample. T_n is an empirical 4th-order operator. Exact fitting residuals requires applying this operator (replay, stored operator, or equivalent representation); merely keeping S_n does not do that.

## T3: exact finite-sample variance and a fresh-residual correction

Put c_d=(d²+9d+14)/2. For Z_E=.5 q_E(X)H(X),

E||Z_E−E||_F²=c_d||E||_F²+2(tr E)².

For a square-integrable pre-batch B measurable with respect to the complete earlier history, E=A*−B, and n independent fresh observations, define C=B+(2n)^−1Σ(Y_i−q_B(X_i))H_i. Conditional on the complete earlier history,

E[||C−A*||_F² | history]=[c_d||E||_F²+2(tr E)²+σ² d(d+1)/4]/n.

Proof plan: write s=||X||², U=X/||X||, t=tr E, v=tr E². Independence of s and U gives E(U^TEU)=t/d and E(U^TEU)²=(t²+2v)/(d(d+2)). Chi-square moments give E[q_E²]=2v, E[q_E²s]=2(d+4)v, E[q_E²s²]=8t²+2(d+4)(d+6)v. Since ||H||²=s²−2s+d, E[q_E²||H||²]=8t²+2(d²+9d+16)v. Divide by4 and subtract ||E||². Noise cross terms vanish by independence; E||H||²=d(d+1). Averaging independent centered matrices divides variance by n.

Thus unconstrained fresh batch updates obey E||E_{t+1}||²≤κE||E_t||²+ν, κ=(c_d+2d)/n, ν=σ²d(d+1)/(4n). If κ<1, iteration gives κ^T||E_0||²+ν(1−κ^T)/(1−κ). This is a stochastic-gradient/control-variate consequence, NOT new proof of autonomous neural structure discovery. Unconstrained deployment has up to d neurons.

If a known-rank diagnostic truncates C to rank r≥rank A*, best approximation gives ||P_r(C)−A*||≤2||C−A*||, so κ_r=4(c_d+2d)/n and 4ν suffice. This basic bound is loose; no optimal dr sample complexity is claimed. Rank r is supplied and therefore this is a privileged diagnostic, not learned width.

## T4: false growth at an exact fit from a stale population inverse

Take σ=0, B=A* nonzero. Actual sample residuals vanish identically. The stale surrogate residual D=S_n−A* has positive expected squared Frobenius norm V/n, V=c_d||A*||²+2(tr A*)². With top-magnitude eigenpair (λ,v), the stale surrogate gain for adding λvv^T is 2λ²>0 whenever D≠0; the TRUE risk INCREASE is 2λ². Moreover E[increase]≥2V/(dn), because ||D||op²≥||D||F²/d. S_n=A* has probability zero: entries are polynomials of a Gaussian sample and at least one nonzero-variance entry yields a nonzero polynomial whose zero set is null. So the unrestricted positive-score stale rule proposes a harmful change almost surely at the optimum. A genuine uncertainty correction or independent audit can reject it; this is NOT a lower bound for all rules using S_n.

## Serious limitation / possible reduction

These facts distinguish population existence, finite sample estimation and actual optimization. T2 is the spectral theorem; T3 is stochastic approximation with Gaussian moments; T4 is overfitting to the noisy moment operator. Need targeted source review before any novelty claim. Their value may be a sharp explanatory diagnostic rather than a substantial new theorem. Further research must establish a nontrivial consequence beyond these standard reductions.
