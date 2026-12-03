# R21 lower author: an unavoidable constant span charge with vanishing physical recourse

Author contribution, not independent review. Task: P09-R21-SPAN-WEIGHTED-CHORD-CERTIFICATE. The five frozen inputs and the original source, risk, certificate, and operation definitions are retained.

**Status.** The requested negative endpoint is not proved. The theorem below proves an all-certificate separation, stronger than exhibiting one expensive choice of batch: a genuine strict uniform source family has an exactly determined positive limiting certificate infimum, while a complete legal physical history moves vanishing mass. Its normalized quarter-power quantity tends to zero, not infinity. It therefore does not close the frozen certificate method or give an original full-history recourse lower bound.

## 1. Statement

There are strictly ordered, interior, uniform sources D_n with N_n=3n+1 and eps_n=n^(-2), for every sufficiently large integer n, such that

    inf_{sigma in C(D_n,eps_n)} Lambda(sigma)
        = (n+1)/(2(3n+1)) -> 1/6.                         (1)

Every certificate is forced to have first anchor 3. Its initial exact continuous two-cell partition and its exact continuous three-cell target are unique. The first chain moves one original atom in its cheaper direction but spans n+1 atom positions.

An explicit complete certificate attains (1) and has

    M_full = 1/(3n+1) -> 0.                              (2)

It uses exact anchors 2,3,4 followed by a legal pure-S tail. In particular, no source-independent finite constant C can satisfy

    inf_C Lambda <= C inf_{F_(1+eps)} M_full

throughout the frozen domain: the right side is at most C/(3n+1) on this family. This comparison failure is not the R21 negative endpoint.

## 2. Fixed levels and the bridge

Use natural-log binary entropy h. For a report u, write

    ell_u(x) = -x log u -(1-x) log(1-u).

For u<w, the unique equality ell_u(tau)=ell_w(tau) occurs at

    tau(u,w) = log((1-u)/(1-w))
               / (log(w/u)+log((1-u)/(1-w))).

It lies strictly between u and w. For fixed u it increases strictly in w, since implicit differentiation gives

    d tau / d w = (w-tau)
                  / [w(1-w)(logit(w)-logit(u))] > 0.

Set

    a=1/8, b=1/2, c=5/8, d=(b+c)/2=9/16,
    v=(tau(a,b)+tau(a,d))/2.

Then tau(a,b)<v<tau(a,d). Moreover tau(a,d)<b: at x=b,

    ell_a(b)-ell_d(b)
      = D(b||a)-D(b||d)
      = (1/2)log(16/7)-(1/2)log(64/63) > 0,

whereas ell_a-ell_d is strictly increasing in x and vanishes at tau(a,d). Thus a<v<b, and the fixed positive gaps

    gamma_2 = ell_d(v)-ell_a(v),
    gamma_3 = ell_a(v)-ell_b(v)                            (3)

have the indicated signs.

For the comparison calculation only, let y^(n) consist of n copies of a, one copy of v, n copies of b, and n copies of c in that order. This auxiliary repeated-level list is not the final source. All atoms of the final source below are distinct; there is no conversion of unequal original weights or splitting of any original atom.

Write B=log 8 and L=64/7. On [a,c], 4<=-h''<=L. On [b,c], -h''<=64/15. Define

    I_t(u,v) = (t+1)h((tu+v)/(t+1))-t h(u),
    E_t(u,v) = I_t(u,v)-h(v).

Concavity and Taylor's formula give, for all reports used below,

    0 <= E_t(u,v),  0 <= I_t(u,v) <= ell_u(v) <= B,
    ell_u(v)-L(v-u)^2/[2(t+1)] <= I_t(u,v) <= ell_u(v).    (4)

For J(u,w)=2h((u+w)/2)-h(u)-h(w), the same curvature bounds give

    J(a,b) >= 9/64,
    1/64 <= J(b,c) <= 1/60.

Put Delta=9/64-1/60>0. Take any integer n_0 strictly greater than

    max{2, L/gamma_2, L/gamma_3, B/Delta, 256B, 2048}.     (5)

All following statements hold for n>=n_0. These are symbolic analytic specifications; no numerical source evaluation is used.

## 3. Why all comparison minimizers use level seams

The following argument concerns at-most-k continuous partitions and does not silently restrict the original true-source U_k.

Suppose a boundary lies strictly inside a repeated level u. The two adjacent cells then share positive numbers of u atoms. Keep all their other atoms fixed and vary the allocation of those u atoms between the cells. The sum of the two entropy perspectives is concave in the allocation. If at least one cell also contains a different posterior, that sum is strictly concave: for a cell with fixed mass A and fixed posterior sum T, its perspective as t copies of u are added has second derivative

    h''((T+tu)/(A+t)) (uA-T)^2 / (A+t)^3,

which is strictly negative when its other atoms are not all u. Contiguity implies that all the other atoms in either cell lie on one side of u, so their mean cannot equal u in this case. The present allocation is interior to the range that puts all shared u atoms on either side. A strictly concave function at an interior point is strictly above at least one endpoint. A zero-mass endpoint cell can simply be omitted, as the comparison problem is at most k. Thus the original allocation cannot minimize risk.

If both adjacent cells are pure u, merge them without changing risk. For k<4 there must then be some mixed cell, because four distinct levels remain but fewer than four cells are available. Splitting that mixed cell at a distinct-level seam strictly lowers risk while using at most k cells. This also contradicts optimality. A minimizer with fewer than k cells, when k<4, likewise admits a strict improvement by splitting a mixed cell.

Consequently every comparison minimizer for k=2,3 uses exactly k cells and only the three distinct-level seams. For k=4, Jensen's inequality shows that the minimum equals the intrinsic entropy, and equality requires every cell to be pure. The unique continuous four-cell minimizer therefore separates the four levels. This last argument covers k equal to the number of distinct levels directly.

## 4. The unique comparison optima

All risks in this paragraph are unnormalized entropy sums; divide them by N=3n+1 afterward.

For k=2 there are three seam candidates. The proposed cut p=n+1 gives cells A+v and B+C. Compared with cutting after A, its risk difference is

    I_n(a,v)-I_(2n)(d,v)
        <= -gamma_2 + L/[2(2n+1)] < 0.                  (6)

Compared with the proposed cut, cutting after B has extra risk

    n[J(a,b)-J(b,c)] + I_(2n)((a+b)/2,v)-I_n(a,v)
        >= n Delta-B > 0.                              (7)

Hence p=n+1 is the unique exact continuous two-cell comparison optimum.

For k=3 the proposed cells are A, v+B, C, with cuts

    q_0=n, q_1=2n+1.

The candidate A+v, B, C has greater risk, since proposed minus candidate is

    I_n(b,v)-I_n(a,v)
        <= -gamma_3 + L/[2(n+1)] < 0.                   (8)

The remaining candidate A, v, B+C has excess nJ(b,c) over intrinsic entropy, whereas the proposed partition has excess E_n(b,v)<=B. Since nJ(b,c)>=n/64>B, that candidate also loses strictly. The three-cell optimum is unique. As established above, the unique four-cell comparison optimum has cuts

    n, n+1, 2n+1.

Let u_k^0 denote these normalized continuous comparison minima, and let H_0^0 denote the comparison intrinsic entropy. In particular,

    u_2^0-H_0^0 = [nJ(b,c)+E_n(a,v)]/N,
    u_3^0-H_0^0 = E_n(b,v)/N,
    u_4^0 = H_0^0.                                      (9)

## 5. A specified strict uniform source

For k=2,3,4 let P_k^* be the unique cut set just proved. Define g_n as the minimum, over these three k and over every other exact-k continuous cut set, of

    R_{y^(n)}(P)-R_{y^(n)}(P_k^*).

Each comparison risk is its original normalized entropy sum with mass 1/N per original position. There are finitely many such cut sets, and the uniqueness proof gives g_n>0. This finite minimum is a mathematical definition of a positive real number; it is not an executed enumeration or source evaluation.

Set

    eta_n = min{ (v-a)/4, (b-v)/4, (c-b)/4, 1/16,
                 g_n/(8B), 1/(4096B), n^(-3) } > 0.     (10)

The actual source D_n, all with mass 1/N, is

    a + eta_n j/(n+1),    j=1,...,n;
    v;
    b + eta_n j/(n+1),    j=1,...,n;
    c + eta_n j/(n+1),    j=1,...,n.                     (11)

This is an explicitly specified family of real, finite, strictly increasing interior posteriors. All its entries lie in [1/8,3/4]. Every posterior changes from the comparison list by at most eta_n, and |h'|<=B on this interval. Therefore, for every fixed partition, continuous or otherwise,

    |R_{D_n}(P)-R_{y^(n)}(P)| <= B eta_n.                (12)

For continuous partitions this implies that every gap defining g_n decreases by at most 2B eta_n<=g_n/4. Thus all three cut sets P_k^* remain unique continuous minimizers on D_n. The accepted exact continuous representation theorem identifies their risks with the original unrestricted at-most-k U_k on this genuine strict source. No restricted optimum replaces U_k.

Similarly,

    |U_k-u_k^0| <= B eta_n  (k=2,3,4),
    |H_0-H_0^0| <= B eta_n.                              (13)

The argument does not need a representation theorem for the tied auxiliary list: its u_k^0 were defined and minimized continuously, while the representation theorem is used only on the strict actual source.

## 6. Every certificate must begin with anchor 3

Define the actual-source gap

    G_n=U_2+H_0-2U_3.

By (9), nonnegativity of E_n(a,v), E_n(b,v)<=B, and n>=256B,

    u_2^0+H_0^0-2u_3^0
       >= [n/64-2B]/N
       >= n/(128N)
       >= 1/512.

The four error contributions in (13), together with eta_n<=1/(4096B), yield

    G_n >= 1/1024.                                      (14)

For every b>=4, original monotonicity and Jensen's inequality give U_2>=U_b>=H_0. The actual multiplicative chord at integer capacity 3 therefore satisfies

    L_(2,b)(3)
      = U_2-(U_2-U_b)/(b-2)
      >= (U_2+H_0)/2
      = U_3+G_n/2
      >= U_3+1/2048.                                    (15)

Since U_3<=log 2<1 and eps_n=n^(-2)<1/2048 by (5), (15) is strictly greater than (1+eps_n)U_3. Every possible first anchor b>=4 is excluded by the original multiplicative integer chord condition itself. No convexity assumption, additive replacement condition, prescribed anchor rule, or local proxy is involved.

A certificate cannot have L=0 either: U_2-H_0>=G_n>=1/1024, whereas eps_n H_0<1/n^2<1/1024. Thus its first anchor exists and must equal 3.

Both its exact initial continuous P_2 and its exact Q_3 are unique. The maximum-common-cut condition consequently leaves no choice. They have no common cuts and form exactly the chain

    q_0=n < p=n+1 < q_1=2n+1.

Hence every certificate pays, already in its first batch,

    Lambda_first=(q_1-q_0)/(2N)=(n+1)/(2N).              (16)

There is only one chain, so current-gain order ties cannot alter (16). Its two physical route costs are respectively 1/N and n/N, so the cheaper route is unique for the chosen n. Since later proxy charges are nonnegative, (16) proves the lower inequality in (1) for all permitted complete certificates, including any later termination choices or exact-target ties.

## 7. Matching complete certificate and physical execution

Choose exact anchors 2,3,4. Both batches are unit batches, so their integer chord conditions hold automatically at their two exact endpoints.

For [2,3], use the single chain above. The legal cheaper R20 route first shifts p=n+1 to q_0=n by a true adjacent merge and re-split restoring the same permanent tokens, moving just the bridge atom and paying 1/N. It then performs one S at q_1=2n+1. The resulting three-cell state is the unique exact P_3. This is a physical same-token operation, not a change of labels or an uncharged replacement.

For [3,4], the unique exact target retains both old cuts n and 2n+1 and adds n+1. All old cuts are common. Its only chain is a single Q cut, with zero span, executed by one actual S. The resulting four-cell state is the unique exact P_4.

Within each of the three perturbed clusters, the posterior range is at most eta_n. Since -h''<=L on the whole source interval, Taylor's formula and the variance bound for an interval give

    U_4-H_0 <= L eta_n^2/8
             <= 8/(7n^6).                               (17)

Also h(x)>=2x(1-x) on (0,1), so H_0>=7/32 on [1/8,3/4]. For n>=2,

    8/(7n^6) <= 7/(32n^2) <= eps_n H_0.

Thus U_4<=(1+eps_n)H_0. Carry out actual pure S operations from P_4 to N-1 cells. Risk never increases, and every later output is at most (1+eps_n)H_0<=(1+eps_n)U_k. This is an admissible frozen pure-S termination, not an unperformed tail.

The only positive-span batch is [2,3]. Equations (16) and (17) therefore prove equality in (1). There is exactly one E, whose original-mass cost is 1/N, proving (2). The two anchor stages and the tail contain exactly

    2+(N-1-4)=N-3

S operations. The accepted R20 route gives the required permanent-token, adjacency, buffering and W<=K witness; subsequent actual splits retain their tokens. All entry and transient risks remain reported against the original new-stage U_K as required. No new transient-risk restriction or J restriction is imposed.

## 8. Scope, remaining lower route, and costs

For this family,

    eps_n^(1/4) inf_C Lambda
      = n^(-1/2) (n+1)/(2(3n+1)) -> 0.

The theorem therefore establishes an unavoidable proxy overcharge relative to physical movement, with all certificate choices quantified. It does not establish an unbounded normalized certificate cost, a lower bound on original inf M_full, or a failure of the general complete quarter-power or square-root target. In fact the exhibited full history has vanishing M_full.

A possible route toward the actual negative endpoint remains unproved. It would place a macroscopic cluster B near zero, another macroscopic cluster A still nearer zero, and a rare multiscale right tail C. Refinement of C might lower its adjacent report, remove right bridge atoms from B, lower B's report, and shift the A/B boundary left. Both ends of B could then translate in the same direction, repeatedly forcing a chain that spans a macroscopic mass. A proof would need actual global optimality of every relevant source partition, enough unavoidable multiplicative anchor batches, the moving-boundary geometry for every admissible target and tie, and exclusion of early pure-S completion. Abstract weighted chains or a heuristic sign of one boundary derivative supply none of those universal statements. This author has not closed them. The accepted R20 plateau source is not asserted to be certificate-expensive.

Scientific numerical evaluations, numerical source instances, scans, enumerations, simulations, training, external searches, installations, payments and uploads executed here: all zero. The finite-gap source definition, exact-optimum selection and route are existence arguments. Source reading, exact risk and rejected-candidate evaluation, precision needed to represent eta_n, selection, risk reporting outside physical execution, routing, logs and storage are separate costs; no computational efficiency or training benefit is claimed. No independent review is performed in this author file.

The immutable early development file remains unchanged. Its provisional convexity-based explanation of first-anchor exclusion is superseded here by the elementary all-anchor inequality (15); this is a proof strengthening, not a reconstruction of the early bytes. Scientific prior files actually opened by this author: none beyond the five frozen R21 inputs. The R20 single-batch result is used only in its already accepted frozen scope. The live STOP marker was checked absent before each authored-file creation.
