# N11 candidate question: does the fifth label buy a strict leading benefit?
2026-10-25. N10's completed theory has been received after full-text and finite independent mathematical checking. This question is prepared without running numerical work.

Keep the exact N10 finite moment model and open interval 0<lambda<kappa. The resource coefficient is
    C_m(lambda)=min[ .5(EUV)^2 + E(U^4+V^4)/12 ], m=4,5,
over group-labelled laws with at most m original support points, P(z=±)=1/2, E(U,V)=0, E(U²+V²)=2, and ||(EzU,EzV)-(mu,0)||_infinity<=2lambda.
N10 establishes existence and global connection to finite encoders, not whether C5 is strictly below C4. The common quadratic gap order does not answer the marginal structural benefit question.

Wanted: either a rigorous equality theorem C5=C4 on the whole open interval, or one explicit lambda and a feasible five-label law with value strictly below a valid global four-label lower bound. A nontrivial four-support reduction or rigorous obstruction is legitimate intermediate progress if the dichotomy remains open. An optimized numerical family is not a global lower bound.

Pitfalls to avoid:
- The four-label rectangle used in N10 is only an achievable comparator, not proved optimal.
- A balanced two-group law need not be centrally symmetric; averaging it with a reflected law can double the charged support and is not an admissible reduction unless compressed with proof.
- Four labels permit allocations 1+3 as well as 2+2 (and smaller support); five labels add 1+4 and 2+3. Actual within-group weights need not be equal.
- b2 may be nonzero, b1 need not lie on the upper box face, and the overall covariance penalty cannot be dropped.
- A moment dual valid for unrestricted support may see the free eight-slot law, so it need not certify the support-restricted four-label optimum. Keep support/rank constraints visible.

A concrete starting route is to parameterize a two-point conditional law by its mean, conditional variance and skewness, obtain exact quartic and cross-moment identities, and treat the singleton/three-point alternative separately. Only then try a three-point conditional law in the fifth-label class. Use algebraic certificates or rigorous inequalities to compare; no preset strict-advantage conclusion.

If numerical diagnosis is indispensable, freeze one explicit diagnostic question and one initial lambda (the midpoint lambda=kappa/2 is a neutral available choice), all solver candidates and cost caps before running. First batch <=30s, task cumulative <=300s/128MiB, existing environment, single-thread and shared TRAINING.lock, check STOP, preserve all failures/costs. A missed gap at one lambda cannot prove equality on the interval. Do not scan lambda values or retune an endpoint merely to obtain a positive claim. New choices require a substantive analytic reason.

No moving finite-rate endpoint, occupancy cap, other source/channel, best-constant-only optimization, or training/compute claim in this task. The question is whether one added charged state provides any strict leading information benefit in an already justified regime. Pure analysis preferred.


## Candidate exact two-point conditional reduction
For a group z with conditional mean z*b and exactly two support atoms, represent its vector as
    (U,V)=z*b+T*d_z, d_z=(x_z,y_z),
    E_z T=0, E_z T^2=1, E_z T^3=r_z, E_z T^4=1+r_z^2.
Any real r_z is realized by some positive two-point weights. The conditional fourth-sum is exactly
    b1^4+b2^4 + 6(b1^2*x_z^2+b2^2*y_z^2)
    +4*z*r_z*(b1*x_z^3+b2*y_z^3)
    +(1+r_z^2)*(x_z^4+y_z^4).
Neither the total energy nor covariance depends on r_z. For a nonzero d_z, minimization in r_z is therefore explicit:
    r_z^*=-2*z*(b1*x_z^3+b2*y_z^3)/(x_z^4+y_z^4),
    minimized fourth-sum = b1^4+b2^4+6(b1^2*x_z^2+b2^2*y_z^2)
      +(x_z^4+y_z^4)-4*(b1*x_z^3+b2*y_z^3)^2/(x_z^4+y_z^4).
A zero d_z is a singleton limit and should be handled directly, not by dividing by zero.
For a 2+2 allocation the remaining global constraints are
    |b|^2+(|d_+|^2+|d_-|^2)/2=2,
    E UV=b1*b2+(x_+*y_++x_-*y_-)/2,
plus b in the original box. This reduces a genuine branch of C4, but it does not prove global optimality or remove the 1+3 allocation. Verify it independently; it may be useful for rigorous comparison rather than numerical assumption.


## Singleton-group exclusion (short scout lemma to verify and use)
Let A=b1^2 and B=b2^2. If either balanced group has only one conditional atom, its fourth-sum is A^2+B^2. The other group's energy is 4-A-B, so Jensen gives its fourth-sum at least (4-A-B)^2/2. Dropping the nonnegative overall covariance penalty,
    Q >= [A^2+B^2+(4-A-B)^2/2]/24.
Throughout the allowed box A<1 and B<(1-mu)^2<1/10. The numerator decreases in each coordinate on 0<=A<=1, 0<=B<=1/10, since its derivatives are 3A+B-4 and A+3B-4. Thus
    Q > 1043/4800 > 5/24.
The available rectangular four-label law has Q<=5/24 for every lambda in (0,kappa). Consequently no optimal four- or five-label law has a singleton group. In particular C4 reduces to exactly 2+2 and C5 to 2+2 or2+3, rather than assuming that restriction by symmetry. This lemma does not establish the rectangle's optimality or the actual C4/C5 comparison.


## New candidate priority: strict benefit on an interior interval next to kappa
A scout produced a shorter route that may answer the strict-benefit question without solving the whole C4 curve. Root checked the witness algebra, but the global limiting argument remains for this task to prove. This is a sequential limit of the coefficient curve, NOT a simultaneous moving-lambda finite-R expansion.

Write t=mu+2lambda, delta=1-t=2(kappa-lambda), and s_v^2=(3-t^2)/2. Construct five group-labelled atoms with each group of mass1/2:
- z=+: (U,V)=(1,s_v),(1,-s_v),(-1,s_v), conditional weights t/2,1/2,(1-t)/2;
- z=-: (U,V)=(-t,s_v),(-t,-s_v), conditional weights1/2,1/2.
Then conditional means are ±(t,0), energy2, and E UV=-s_v*delta/2. Direct polynomial algebra gives
    Q5_witness = 1/6 + delta^2*(3-delta)/8.
All five weights are positive when mu<t<1. This witness alone only beats the rectangle and is not yet a global advantage certificate.

Candidate global C4 comparison as delta->0:
The rectangular law gives C4-1/6=O(delta^2). Any sequence of global four-label minimizers therefore has vanishing quartic defect; tightness/equality force the uniform four free corners and a balanced deterministic assignment. Among those balanced assignments, only U=z is compatible with the limiting mean box at lambda=kappa. Because there are exactly four positive limiting corner/group slots and only four labels, there are no disappearing extra labels, and eventually the actual sign of U on every retained label is z. Prove this rigorously without imposing symmetry in advance.

Let D=C4-1/6. In that eventual sign pattern,
    E|U|=E[zU]=b1<=t=1-delta,
    E(|U|-1)^2<=E(U^2-1)^2<=12D=O(delta^2).
Consequently EU^2-1 <= -2delta+O(delta^2). Total energy2 gives EV^2-1=-(EU^2-1), so Jensen in the exact defect identity yields
    D >= [(EU^2-1)^2+(EV^2-1)^2]/12
      >= (2/3)delta^2+o(delta^2).
The rectangle has gap (1-t^2)^2/6 ~ (2/3)delta^2, suggesting
    C4-1/6 ~ (2/3)delta^2,
while the genuine five-label witness has gap ~ (3/8)delta^2.
If the global localization proof succeeds, this proves C5<C4 for every lambda in some nonempty interval immediately below kappa; an explicit endpoint is not necessary. No optimized C5 constant, full-interval ordering gap, or joint finite-R moving-boundary claim is needed. Preserve this as a conjectural proof route until verified; a missing limiting-support step would be a real obstruction.
