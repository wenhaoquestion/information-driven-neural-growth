# N10: a different scale for five charged labels
2026-10-25. Candidate question and interfaces, not a theorem. N9's seven-label law has been received after full-text and finite independent checking. No new numerical work is launched by this seed.

Keep the old two-sign source/channel model and deterministic recovered old label. Consider at most five charged labels, with no minimum-mass cap in this first batch. Let epsilon_R/sqrt(R)->lambda for a fixed 0<lambda<kappa=(1-1/sqrt(2))/2. N4's exact five-label free threshold is ~kappa sqrt(R). N5 treats epsilon_R/R->finite rho and proves a strict four-/five-label second-order deficit throughout that smaller scale; it does NOT settle this new regime. Do not simply substitute diverging rho in N5. Do not start with two coupled resource caps or endpoint beta windows.

The substantive objective is a global second-order value theorem in this mesoscopic recourse regime, with a nontrivial property of the resulting resource curve, rather than only a renamed variational definition or a corner count. A rigorous leading moment theorem with matching feasible encoders and a quantitative curve bound is acceptable even if no closed-form optimum is found. A counterexample to the candidate below is also useful.

## Candidate limiting problem
Use an unconditional probability law nu of (z,U,V), z in {-1,+1}, total group-labelled support <=5 and P(z=+)=P(z=-)=1/2. Let
    E(U,V)=0, E(U^2+V^2)=2,
    b=(E[zU], E[zV]), mu=1/sqrt(2),
    max{|b1-mu|,|b2|} <= 2lambda.
Because group masses tend to 1/2, conditional means are +b and -b. A candidate coefficient is
    C5(lambda) = min { .5(E UV)^2 + E(U^4+V^4)/12 }.
Candidate asymptotic: H5(R,epsilon_R)=aR-a(1-a) C5(lambda) R^2+o(R^2), so the loss against F_infinity has coefficient a(1-a)(C5(lambda)-1/6).

Why this is not N5: recourse of order sqrt(R) moves the first critical group moments, and transverse group means are no longer constrained at leading order. The overall transverse barycenter still must vanish. Minimizing the transverse penalty over it gives .5(E UV)^2, not zero and not N5's conditional-q penalty. Vanishing labels must be treated by the existing global coercivity interfaces, not presumed local.

TV necessity follows by the z X1 and z X2 tests at the critical scale. Sufficiency of the limiting box should use (1/2)E|d1 X1+d2 X2|=(1/2)max(|d1|,|d2|). The actual marginal imbalance of Z' can be O(sqrt(R)); minimizing an added scalar intercept over a symmetric pair distribution does not reduce that norm below its value at zero. Check that no allowed varying marginal invalidates the candidate and that exact finite-rate construction does not add storage.

## Achievability issue that must be solved
A boundary minimizer may use the full first-order TV allowance, while gamma terms cost O(R). An exact encoder therefore needs a small inward adjustment of b, followed by centered within-group scaling to repair I(X;T)=R. Uniformly for lambda in compact subsets of (0,kappa), the box gives |b|^2<2 with a positive margin, suggesting a nonzero within-group variance for this repair. Use actual s0(R) and arbitrary budget sequences, retain original support, source barycenter and finite rate. Do not assert feasibility from a leading Taylor expansion alone.

## Candidate curve properties to investigate, not assumptions
A four-label rectangular law gives a simple achievable benchmark: z=sign(U), U=±b1 with b1=mu+2lambda, V=±sqrt(2-b1^2), independent signs. Its coefficient is
    1/6 + (1-b1^2)^2/6.
Check support and first moments. It suggests an upper gap of order (kappa-lambda)^2 near threshold. Whether a fifth label beats it, whether there is a matching quantitative lower bound, and the curve's behavior require actual proof; do not force strict five-versus-four improvement or chase exact constants.

At zero gap the quartic identities require U^2=V^2=1 and E UV=0, giving four equally weighted source corners. A balanced recovered group assignment with at most five distinct corner/group slots has at most one split corner; its group-balance constraint may force that split to collapse. This suggests that the nearest zero-gap mean b is (1,0), at distance 2kappa from (mu,0). Counting alone is insufficient as a deliverable: require quantitative stability or another genuine curve property plus the full global value theorem.

Keep lambda=0, lambda=kappa, a mass cap, a moving near-threshold boundary, exact C5 constants, and other channels out of the first batch unless a direct corollary follows without new work. No training or computational advantage is inferred from this finite-alphabet problem. Pure analysis preferred; all existing experimental controls apply if a diagnostic becomes necessary.
