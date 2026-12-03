# Candidate occupancy threshold and robust witness
Coordinator derivation, 2026-10-25. Unproved candidate interfaces for N7; do not label them established results.

Keep N6, let K=a(1-a), s=phi^-1(R/2), c=s0/s,d_R=1-c. Let epsilon=kappa R-beta R^(3/2), beta in (kappa,2kappa). Define pi7 as the smallest probability in a vector padded with zeros to length7. Optimize over at most7 labels; six-label solutions then have pi7=0. Repeated labels remain charged.

Candidate free occupancy minimum:
 eta_* = (1+s)/(2s²) (Delta6-epsilon) ~ ((beta-kappa)/2)sqrtR.
For small R, Delta7<epsilon<Delta6. In the common corner/group alphabet, interpolate the N4 optimal six-label b vector and seven-label b vector, with theta=(Delta6-epsilon)/(Delta6-Delta7). Both use the same four posterior corners, each with total weight1/4; the support union has seven labels. Their residual conditional-mean errors are supported on (++),(-+) with matching signs (the seven-label endpoint has zero at(-+)), so TV is affine in theta. The new small label has weight theta*d_R*s/[4(1+s)], which simplifies to eta_*. All other six masses have positive limits. Verify these details independently and show no extra labels/rate changes. A mixture of weights defines one encoder; it is not a free external randomized label or additional memory.

Robust lower interface:
For a sequence with G=F∞-IY=o(R²), TV/R->kappa and pi7=O(sqrtR), N5/N6 compactness should force exactly six positive limiting corner/group masses plus at most one disappearing label. The six large labels occupy a critical endpoint sign pattern with orientation eta=+1 or-1. If there is no extra label pad with a zero one. Its posterior need not be local.
Assign actual signs sigma=sgn(alpha),tau=sgn(b) to all labels (arbitrary sign choice at zero). The algebraic identity valid for any signs and group z is
 z sigma+eta z sigma tau = 1+eta tau-4*1{tau=eta,z sigma=-1}.
The six large labels have zero indicator, so its actual total probability m_bad<=pi7 eventually.
Repeating the N6 actual-weight witness with the exact source barycenter gives
 2(1+s)TV >= s(s-s0)-4m_bad s² - sqrt(216G/K).
The global potential controls the error even for a nonlocal small label. Hence the candidate inequality is
 G >= K(1+s)²/54 * (Delta6-TV-2pi7*s²/(1+s))_+².
Use localization only where needed, and prove uniformity on compact beta ranges (and strict usage-gap ranges). It is not yet an unconditional finite-rate statement for arbitrary encoders.

For exact-free occupancy minimization, the explicit upper construction makes the optimizing pi7=O(sqrtR), so localization could justify the lower bound and prove the exact formula for sufficiently small R. Check attained minima on the padded simplex and avoid silently fixing the new label marginal.
For usage cap pi7<=rho sqrtR with rho<(beta-kappa)/2, the six-label N6 construction gives an O(R³) achievable gap and forces optimizers into the above regime. Then the witness predicts a positive multiple of (beta-kappa-2rho)^2 R³. A rho above that threshold should admit the explicit exact-free seven-label construction eventually. The equality case rho=(beta-kappa)/2 is not part of this task.
This provides a robust state-use threshold, rather than only counting exact free corner labels. Neither occupancy nor label count is a compute-cost or physical-neuron claim.

