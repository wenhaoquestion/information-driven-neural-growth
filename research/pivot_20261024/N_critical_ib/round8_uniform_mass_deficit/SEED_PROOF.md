# N8 candidate: uniform loss law in the occupancy deficit
2026-10-25. Root candidate derivation, not accepted theorem. Keep N7's full source, channel, old law, charged labels, arbitrary new group marginal, and TV budget. Fix a and compact beta interval inside (kappa,2kappa). No scientific numerical calculation.

Question: for every mass cap u >= 0, can one prove at uniformly small R
    c_B s^4 [eta_*(R,beta)-u]_+^2 <= G_cap(R,beta,u)
        <= C_B s^4 [eta_*(R,beta)-u]_+^2,
where s=phi^{-1}(R/2), so s^4 ~ R^2? This includes arbitrarily small deficits, not just fixed rho*sqrt(R) separated from threshold. Do not assert it without exact feasibility and uniform remainder control. Equality at u=eta_* is already exact-free by N7; do not count that as new.

## Lower side, using accepted N7 once received
For 0<=u<=eta_*, u=O_B(s). Six-label baseline gives every cap optimizer G=O_B(R^3), so N7's qualitative localization applies uniformly to all these optimizers, with no dependence on a positive separation from eta_* needed. Its exact conditional witness then yields
    G >= K(1+s)^2/54 [Delta6-epsilon-2u*s^2/(1+s)]_+^2
      = (2K/27) s^4 (eta_*-u)^2,
where K=a(1-a). Check that the uniform localization argument indeed ranges over all u in this interval. For u>=eta_* use N7 free construction and nonnegativity.

## Candidate new achievable construction: preserve masses, repair posterior moments
Take N7 section 3 seven-slot weights at the specified u in [0,eta_*]. Their minimum is exactly u and corner totals remain 1/4. Keep these weights and the label-to-z map fixed throughout. Write E for their weighted expectation, and sigma,tau for their original corner signs. Baseline posteriors have coordinates
    alpha_i=s*sigma_i, b_i=s*tau_i, gamma_i=s^2*sigma_i*tau_i.
Let m=E z, A1=E[z*sigma], A2=E[z*tau], and define
    ell_i=(z_i-m)/(1-m^2),
    xi_i=sigma_i-A1*ell_i,
    zeta_i=tau_i-A2*ell_i.
Since each corner totals 1/4, E sigma=E tau=0. Therefore
    E ell=0, E[z ell]=1,
    E xi=E zeta=E[z xi]=E[z zeta]=0.
The group marginal m=4u*s/(1+s)=O_B(s^2), A1->mu=1/sqrt(2), A2->0 uniformly. Check exact coefficients if needed from N7's table, without fixing marginal to zero.

Put delta=eta_*-u >=0 and
    v=4*s^2*delta/(1+s)=O_B(s^3).
For a bounded scalar k, set
    alpha_i=s*sigma_i + v*(-ell_i+k*xi_i),
    b_i=s*tau_i + v*k*zeta_i,
    gamma_i=s^2*sigma_i*tau_i - v*ell_i.
Every posterior has normalization 1. Their weighted barycenter remains uniform exactly; the weights and padded minimum u are unchanged. Positivity should be uniform for small R, including u=0 (delete the zero slot).

The recovered conditional mean changes exactly by
    -v*x1*(1+x2),
independently of k. N7's original TV is D0=Delta6-2u*s^2/(1+s). Its residual is positive at (++), negative at (-+), and zero at the other two inputs. For beta in a compact interior interval and all 0<=u<=eta_*, those two absolute residuals stay bounded below by a constant times s^2. As v=O(s^3), signs remain fixed. Hence new TV is exactly
    D0-v/2 = epsilon.
Show the residual margin uniformly; do not ignore the absolute values or assume signs after perturbation.

## Exact rate restoration without destroying the small-deficit estimate
Let J(k,v) be the input information of these posteriors at the fixed weights. J(k,0)=R. At the product corners the KL gradient in (alpha,b,gamma) is
    (atanh(s)*sigma, atanh(s)*tau, 0).
Thus the first derivative in v is atanh(s)*(-A+k*D), with
    A=E[sigma*ell]=A1/(1-m^2),
    D=E[sigma*xi+tau*zeta]=2-(A1^2+A2^2)/(1-m^2).
Uniformly, D->3/2, A->mu, so k0=A/D is bounded. The expansion
    J(k,v)-R = v*atanh(s)*(-A+k*D) + O_B(v^2)
should hold with a genuinely uniform constant and bounded k, and its k derivative is
    v*atanh(s)*D + O_B(v^2).
Since v/s=O_B(s^2), use a uniform IVT/implicit argument to choose
    k=k0+O_B(v/s)
with exact J=R. This must work for arbitrarily tiny positive delta; no additive O(R^p) error independent of delta is allowed. At delta=0 simply retain the exact free encoder. One can factor v by an integral remainder before dividing, rather than invoke a singular IFT at v=0 without explanation.

## Output gap
All posterior displacements from the free corner at the same slot are O_B(v). N6's potential P_s is zero with zero gradient at every product corner and has a uniformly bounded Hessian on a fixed neighborhood of uniform. Exact input rate gives
    G=sum_i w_i P_s(q_i) <= C_B v^2
      <= C'_B s^4 delta^2.
This uses a bounded Hessian and exact rate, not N5's pointwise o(R^2). No free auxiliary label or time-sharing variable is introduced. The seventh label may have zero mass at u=0.

If any part fails, record the actual obstruction or correct range. Aim for a uniform theorem or a specific counterexample, not an optimal loss coefficient or a repeated strict-phase expansion. Do not infer neuron/compute costs or external novelty from this finite-alphabet result.
