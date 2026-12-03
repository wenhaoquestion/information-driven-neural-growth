# N9 candidate: one joint finite-rate resource-deficit law
2026-10-25. Root candidate derivation, not an accepted result. N8 has been received after finite independent checking. Keep the full model and fixed a in (0,1). No scientific numerical calculations.

## New question and candidate
Replace the restricted beta window by arbitrary TV budget epsilon>=0, retain arbitrary occupancy cap u>=0 and at most seven charged labels. Let Hcap and G=F_infinity-Hcap use the same padded pi7 definition and exact input rate inequality as N7/N8. Define
    k_s = 2s^2/(1+s),
    Delta6 = d_R*s^2/[2(1+s)],
    Delta7 = d_R*s^2/[2(1+s)^2],
    B(R,epsilon,u) = max{Delta7-epsilon, Delta6-epsilon-k_s*u, 0}.
Conjecture: constants 0<c(a)<=C(a)<infinity and common R0 exist such that for all 0<R<R0 and ALL epsilon,u>=0,
    c B^2 <= Gcap(R,epsilon,u) <= C B^2.
This would jointly describe a cardinality-imposed recourse deficit and a small-label-use deficit, including arbitrarily small distances to their crossover, epsilon=0, and the exact free region. It is not a best-constant question or an inference about training/compute. Refute or narrow the domain if necessary.

## A new missing-sign-slot witness for ALL seven-label encoders
For each posterior use actual signs sigma=sgn(alpha), tau=sgn(b), choosing either sign at zero, and recovered z. At most seven labelled points occupy at most seven of the eight sign slots (sigma,tau,z). Some slot (A,B,C) in {+1,-1}^3 is absent, regardless of weights, duplicates or localization. Thus on every label,
    (1+A sigma)(1+B tau)(1+C z)=0.
Expand, average, multiply by s^2, and use E alpha=E b=E gamma=0. With delta_alpha=alpha-s sigma, delta_b=b-s tau, delta_gamma=gamma-s^2 sigma tau, expect the exact relation
    L := s^2 E z + A s E[z alpha] + B s E[z b] + A B E[z gamma]
       = -C s^2 + E[(z+C)(A s delta_alpha+B s delta_b+A B delta_gamma)].
Check signs carefully. From N6 pointwise estimates and its global potential certificate,
    |error| <= 2 E[2|alpha^2-s^2|+2|b^2-s^2|+|gamma-alpha*b|]
            <= sqrt(864 G/K), K=a(1-a).
The bounded TV test F(x,z)=z(s+A x1)(s+B x2) has norm (1+s)^2. Its old expectation is A s s0. Hence by a reverse triangle bound independent of the absent slot,
    2(1+s)^2 D_T >= s(s-s0)-sqrt(864 G/K),
and so the candidate unconditional seven-label inequality is
    G >= K(1+s)^4/216 [Delta7-D_T]_+^2.
Unlike N7's stronger mass-dependent witness, this one should need no six-large-label localization at all. Verify the absent-slot identity for arbitrary posterior signs, zero coordinates, duplicate labels and variable group mass. This proof uses the global potential at all posteriors, not a Taylor assumption on small labels.

## New upper construction changing masses as epsilon changes
Use N8's centered directions, exact-rate convex Taylor repair and fixed-corner reference, but choose the N7 seven-slot mass parameter w instead of identifying it with the allowed cap u. Write
    w_max = d_R*s/[4(1+s)],
    w_marg(epsilon)=(1+s)*epsilon/(2s).
This last bound comes from actual recovered marginal TV: the table has Ez=4ws/(1+s), so TV>=2ws/(1+s).

If epsilon>=Delta6, the accepted free six-label encoder is feasible for every cap, and B=0.
If Delta7<=epsilon<Delta6 and u>=(Delta6-epsilon)/k_s, the N7 free segment is feasible with mass w=(Delta6-epsilon)/k_s and again B=0.
In the remaining cases choose:
- Delta7<=epsilon<Delta6, u<(Delta6-epsilon)/k_s: w=u;
- 0<=epsilon<Delta7: w=min{u,w_marg(epsilon)}.
In either case 0<=w<=w_max, w<=u, and the N7 table has padded minimum w.

Let
    d=Delta6-epsilon-k_s*w >=0, v=2d.
Use N8's moments for this w and define ell,xi,zeta exactly as there. The posteriors are
    alpha=s sigma+v(-ell+k xi), b=s tau+vk zeta,
    gamma=s^2 sigma tau-v ell.
Now v=O(s^2) uniformly over the whole epsilon range, rather than O(s^3). This still gives v/atanh(s)=O(s), and N8's factor-preserving convex-Taylor rate repair should work uniformly without any inverse of w. Prove that extension at the needed bound; do not simply quote the narrower theorem's quantifier.

No absolute sign-margin assumption is needed. Direct algebra for the repaired recovered residual gives exactly
    e(++ )=4epsilon+8ws/(1+s),
    e(-+ )=-4epsilon+8ws/(1+s),
    e(+-)=e(--)=0,
independently of the rate-repair k. By the choices above w<=w_marg(epsilon), so these have the right signs, and TV=epsilon exactly, including epsilon=0 where w=0 and both residuals vanish. Check formulas directly rather than extending N8's interior-window estimate.

All posterior displacements are O(v), densities remain uniformly positive, masses remain fixed during each repair, and exact input rate gives G<=C v^2. Relate d to the proposed barrier B:
- If w=u, d is the second barrier; in the subthreshold region it dominates the first.
- If w=w_marg(epsilon), d=(1+s)(Delta7-epsilon).
Thus expect B<=d<=(1+s)B in every non-free case, yielding the global uniform upper bound. At epsilon=0, the construction has six positive labels and exactly recovers the old joint law; this is consistent with N3's order without re-proving it.

## Combining lower bounds uniformly
The new absent-slot witness controls b1=(Delta7-epsilon)_+ for every optimizer. Let h_s=Delta6-Delta7=Theta(s^3).
If b1>=h_s, the other barrier is <=b1+h_s<=2b1, so the unconditional witness already controls B^2, even if u is O(1) or large.
If b1<h_s and the second barrier b2=Delta6-epsilon-k_s*u is positive, then
    epsilon>Delta7-h_s, epsilon<Delta6,
    u<(Delta6-epsilon)/k_s<2h_s/k_s=O(s).
The upper construction (or its w=0 special case) gives all such optimizers G=O(s^6)=o(R^2) uniformly; TV/R->kappa and pi7<=u=O(s). N7's qualitative localization then supplies its mass-dependent exact witness uniformly over this band, with no need for a positive lower bound on b2. Hence G>=K(1+s)^2/54 b2^2. Combine with the missing-slot bound for b1.
If b2<=0, only b1 matters. If both vanish, the free construction already settles the value.

This argument must be written with genuine uniform quantifiers and optimizer compactness. It does not require claiming universal validity of N7's conditional witness, nor comparing a localization rate to an extremely small B. All inequalities after the sign premise is obtained are exact. Check that no circular use of the sought lower theorem enters the feasible upper/baseline construction.

## Deliverable boundaries
A valid complete theorem would replace several separate windows by a single joint resource law. If a candidate identity or construction fails, retain the actual obstruction and a corrected law; do not tune the model or reinterpret the original question. No best constants, new sources, Shannon entropy of stored labels, physical neuron activity, external novelty or training advantage are asserted. Theory/protocol/RESULT/STATUS, pure analysis preferred; ordinary experimental controls still apply if any numerical diagnosis becomes necessary.
