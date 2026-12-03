# Candidate limiting recourse variational problem
Coordinator seed, 2026-10-25. All statements below are candidate interfaces for N5, not accepted conclusions. Keep N4's joint-TV definition and its full encoder class.

Let mu=1/sqrt2, kappa=(1-mu)/2. For fixed m=6 or7 and epsilon_R/R -> rho>=0, consider the N3 conditional laws nu_z of (u,v), with group mass1/2, E_z u=z mu, E_z v=0, global E(u²+v²)=2, total number of group-labelled support points<=m. Write M_z=E_z uv.

Candidate coefficient:
c_m(rho)= min over these laws and |q|<=2rho of
 Q = ((M_+-q)^2+(M_-+q)^2)/4 + (E_+(u4+v4)+E_-(u4+v4))/24.
Proposed global expansion H_m=aR-K c_m(rho) R²+o(R²).

Why a one-dimensional transverse interval might suffice, but needs proof:
- General TV at orderR also contains variations of group masses and critical means. They are not presumed zero in the converse.
- The dual test X1X2 always gives TV >= 1/2 | E[Z' X1X2] - E[Z X1X2] |. The old cross moment is zero. In the local limit, group transverse means are q,-q, hence |q|<=2rho is necessary regardless of those other errors. Global coercivity must justify dropping disappearing labels.
- Conversely, given finite moment law and q, attempt N3's exact group critical mean construction with alpha=z s0(R)+sqrtR k(u-z mu), beta=sqrtR k v, gamma=R(uv-M_z+z q). This exactly retains group masses and the old critical means, so the only new joint-law Walsh term is Rq X1X2 and TV=R|q|/2. The common parameter k(R)=1+O(R) should repair the information budget exactly using the same nonzero derivative as N3. For a general epsilon_R sequence at the boundary, choose q_R with |q_R|<=2epsilon_R/R converging to q; prove no leading-cost penalty.
- Do not skip the compactness/lower semicontinuity and exact rate details. Permitted second-order critical corrections must not accidentally change the objective/attainment.

Candidate transition:
1. Every Q>=1/6 since E(u²+v²)=2. Equality forces u²=v²=1 a.s. and M_+=q, M_-=-q.
2. Equality group laws on the four corners are unique:
 P_z(sigma,tau)=(1+z mu sigma+z q sigma tau)/4.
 They have four positive atoms per group when |q|<1-mu, three per group when |q|=1-mu, and are infeasible beyond that interval. Thus equality with <=7 total labels needs |q|=1-mu, so rho>=kappa, and needs at least6 labels.
3. Fix the equality corner laws with q0=1-mu (three per group). For any smaller budget choose transverse mean q=2rho. This gives Q=1/6+ (q0-2rho)^2/2 =1/6+2(kappa-rho)^2. For rho>=kappa equality is feasible. Therefore this yields an explicit upper bound for both m6,7, if the global realization works.
4. Seek a quantitative lower bound for rho<kappa using delta=Q-1/6. The fourth-moment defect in each group is <=24delta, and |M_z-zq|<=2sqrt(delta). The Gram matrix of (1,u,v,uv) is close to the ideal matrix
 [[1,zmu,0,M_z],[zmu,1,M_z,0],[0,M_z,1,zmu],[M_z,0,zmu,1]],
 whose least eigenvalue is 1-mu-|M_z| >= 2(kappa-rho)-2sqrt(delta).
 The entry errors can be bounded by a universal multiple of sqrt(delta) via Cauchy-Schwarz and fourth moments, as in N3. If delta is too small compared with (kappa-rho)^2, both Gram matrices have rank4, requiring8 labels: contradiction. Derive any valid explicit positive constant, not an optimized one.
This would show c_6,c_7 minus1/6 vanish quadratically at the recourse threshold, a substantive resource/value law beyond an exact-equality label count. It would not determine the entire curve in closed form or imply training benefits.

