# R22 lower author: zero physical recourse in F and a positive exact infimum in C

Author contribution, not independent review. Task P09-R22-EXACT-ANCHOR-PHYSICAL-COMPETITIVENESS.

## 1. Exact scope of the result

There are an explicitly specified fixed epsilon_* in (0,1/2], a fixed positive integer K0, and genuine strictly increasing interior uniform sources D_n, n>=2, with N_n=(3K0+1)n, for which

    mu_F(D_n,epsilon_*) = 0,
    mu_C(D_n,epsilon_*) = 1/(3K0+1) > 0.                 (1)

The lower bound in (1) covers every frozen certificate, including all allowed initial exact optima, anchors, target choices, directions, orders and termination options. A single actual complete certificate attains it. The zero-cost comparator is one actual full F history on the same strict source.

This proves that no finite source-independent multiplicative inequality mu_C <= A mu_F can hold. It does NOT disprove the frozen inequality with its additive 1. In fact the frozen ratio on this family is exactly the constant 1/(3K0+1), and does not diverge. Neither R22 endpoint is established. No original quarter-power or square-root endpoint is resolved.

The mechanism is the difference between the allowed free starts: a slightly suboptimal initial cut is already aligned with the next exact optimum and can be refined for free. The exact initial cut required by C is on the other side of a fixed positive-mass bridge group. Original chord curvature forces every certificate to expose that transition.

## 2. Fixed reports, bridge, and constants

Use natural-log entropy h(x)=-x log x-(1-x)log(1-x). Define the affine cross entropy

    ell_u(x)=-x log u-(1-x)log(1-u).

For u<w its equality threshold is

    tau(u,w)=log((1-u)/(1-w))
              / [log(w/u)+log((1-u)/(1-w))].

It lies in (u,w). For fixed u, implicit differentiation gives

    d tau(u,w)/dw
      = (w-tau(u,w))
         / [w(1-w)(logit(w)-logit(u))] > 0.

Set

    a=1/8, b=1/2, c=5/8, d=(b+c)/2=9/16,
    v=[tau(a,b)+tau(a,d)]/2.

Thus tau(a,b)<v<tau(a,d). Also tau(a,d)<b, because at x=b the strictly increasing affine difference ell_a(x)-ell_d(x) equals

    D(b||a)-D(b||d)
       = (1/2)log(16/7)-(1/2)log(64/63)>0.

Its zero is therefore below b. Hence a<v<b<c, and the two fixed gaps

    gamma_2=ell_d(v)-ell_a(v)>0,
    gamma_3=ell_a(v)-ell_b(v)>0                           (2)

have the needed signs.

Let

    B=log 8,       L=64/7,       Delta=9/64-1/60>0.

Choose, once and for all,

    K0=1+ceil(max{2,L/gamma_2,L/gamma_3,B/Delta,
                   256B,32768B}),
    epsilon_*=8B/K0.                                    (3)

All these are symbolic definitions of fixed real numbers or integers; no numerical evaluation is used. In particular 0<epsilon_*<1/4096<1/2. K0 is a fixed source-design constant; later stage capacity K is a different quantity.

On [a,c], 4<=-h''<=L. On [b,c], -h''<=64/15. For an integer t>=1 define

    I_t(u,v)=(t+1)h((tu+v)/(t+1))-t h(u),
    E_t(u,v)=I_t(u,v)-h(v).

For every u used below, Taylor's formula and concavity imply

    0<=E_t(u,v),
    0<=I_t(u,v)<=ell_u(v)<=B,
    ell_u(v)-L(v-u)^2/[2(t+1)] <= I_t(u,v).              (4)

The last estimate follows by expanding h at u; its affine part is exactly ell_u(v). The lower nonnegativity of E follows from Jensen's inequality. For

    J(u,w)=2h((u+w)/2)-h(u)-h(w),

the same curvature bounds give

    J(a,b)>=9/64,       1/64<=J(b,c)<=1/60.              (5)

Indeed the lower bound with -h''>=4 is (u-w)^2; the upper bound on [b,c] is (64/15)(b-c)^2/4=1/60.

## 3. Direct uniform comparison lists and all their minimizers

For each integer n>=2, consider N=(3K0+1)n original positions, each of mass 1/N. The auxiliary list y^(n), in order, has

    K0 n copies of a;
    n copies of v;
    K0 n copies of b;
    K0 n copies of c.

These are directly specified original uniform positions. The actual source in §5 will give each of them a distinct posterior. No unequal original atom is replicated or split, and the comparison list is never installed as a free physical state.

First, every continuous at-most-k comparison minimizer for k=2,3 uses exactly k cells and places all cuts at distinct-level seams. To see this, a partition with fewer than k cells has a mixed cell, since there are four levels and k<4. Splitting a mixed cell at a seam strictly decreases entropy risk.

Suppose a cut lies inside one repeated level u. Its two adjacent cells both contain some u copies. Hold their other atoms fixed and vary how the copies of u in their union are allocated between the cells. A cell with fixed non-u count A and posterior sum T contributes the perspective

    (A+t)h((T+tu)/(A+t)),

whose second derivative is

    h''((T+tu)/(A+t)) (uA-T)^2/(A+t)^3.

Contiguity places all its non-u values on the same side of u. Hence this second derivative is strictly negative if the cell has any non-u atoms. If at least one of the two adjacent cells has such atoms, their total risk is strictly concave in the allocation. The existing allocation is strictly interior, so one endpoint has smaller risk. A cell that becomes empty at an endpoint may be omitted, because this is an at-most-k comparison. Only integer endpoint allocations are used as competitors.

If both adjacent cells are pure u, merge them at unchanged scalar risk. Fewer than four cells remain, so some other cell is mixed. Splitting that cell at a seam strictly improves risk and keeps the count at most k. Thus such a cut is not optimal either.

At capacity four, the minimum is the intrinsic entropy of y^(n), attained by separating all four levels. Equality in Jensen requires every cell to be pure. With four nonempty cells and four distinct levels, the only continuous minimizer is precisely that seam partition. This covers k=4 without using the k<4 argument.

## 4. The three unique comparison masks

All expressions in this section are normalized by N only at the end. Each of the four groups has a common factor n, so the insertion contribution is n I_t rather than I_t. The comparison at capacities two and three therefore reduces to the same explicit scalar inequalities with t=K0.

At k=2, the proposed partition groups A with V and B with C, where capital letters denote the four consecutive groups. Its cut is

    p=(K0+1)n.

Compared with A | (V+B+C), its unnormalized risk difference, divided by n, is

    I_K0(a,v)-I_(2K0)(d,v)
       <= -gamma_2+L/[2(2K0+1)] < 0.                  (6)

Compared with the proposed partition, the remaining seam candidate (A+V+B) | C has additional unnormalized risk, divided by n, at least

    K0[J(a,b)-J(b,c)]
       +I_(2K0)((a+b)/2,v)-I_K0(a,v)
       >= K0 Delta-B > 0.                             (7)

The strict comparisons and the complete seam lemma prove that p is the unique continuous exact two-cell comparison optimum.

At k=3, the proposed cells are A | (V+B) | C, with cuts

    q0=K0 n,       q1=(2K0+1)n.

Its risk minus that of (A+V) | B | C, divided by n, is

    I_K0(b,v)-I_K0(a,v)
       <= -gamma_3+L/[2(K0+1)] < 0.                    (8)

The third candidate A | V | (B+C) has excess K0 n J(b,c) over intrinsic entropy. The proposed one has excess n E_K0(b,v)<=nB. By (3) and (5), K0 J(b,c)>=K0/64>B. Hence the proposed P3 is uniquely optimal.

The unique four-cell optimum has cuts q0,p,q1. If u_k^0 denotes these normalized continuous minima and H0^0 the comparison intrinsic entropy, then

    u2^0-H0^0=[K0 J(b,c)+E_K0(a,v)]/(3K0+1),
    u3^0-H0^0=E_K0(b,v)/(3K0+1),
    u4^0=H0^0.                                         (9)

Their values do not depend on n, though the finite masks and perturbation gaps do.

## 5. An explicit strict-source family

Let g_n be the minimum normalized risk gap between the unique comparison mask just proved and any different continuous exact-k mask, over k=2,3,4. There are finitely many such masks and all their gaps are strictly positive. Thus g_n>0. This finite minimum is a mathematical definition; no masks are enumerated or evaluated by a program.

Define

    eta_n=min{(v-a)/4,(b-v)/4,(c-b)/4,1/16,
                 g_n/(8B),1/(4096B),1/(16K0),n^(-3)}.   (10)

Replace each constant group at level u and of count m by the increasing coordinates

    u+eta_n j/(m+1),        j=1,...,m.                   (11)

Apply this to all four groups, including the n-atom bridge group. Their original masses are all still 1/N. The interlevel safeguards make (11) a strictly increasing source in the original ordering. All its values lie in [1/8,3/4], strictly inside (0,1). This is the genuine source D_n.

On that entire interval, |h'|<=log 7<B. Every fixed partition, continuous or otherwise, therefore satisfies

    |R_Dn(P)-R_yn(P)|<=B eta_n.                         (12)

Each gap defining g_n changes by at most 2B eta_n<=g_n/4. Consequently the actual exact continuous optima at capacities two, three and four retain the unique masks p; q0,q1; and q0,p,q1.

The frozen accepted continuous-representation theorem identifies these strict-source continuous minima with the original unrestricted at-most-k U_k. U_k is never redefined as a seam-only or comparison optimum. Taking continuous minima in (12) and also applying it to singletons yields

    |U_k-u_k^0|<=B eta_n,       k=2,3,4,
    |H0-H0^0|<=B eta_n.                                 (13)

All reports and source values stay in [1/8,3/4], where -h''<=L and h(x)>=2x(1-x)>=7/32. In particular

    H0>=7/32.                                          (14)

## 6. All C histories have the same unavoidable first physical charge

Set G=U2+H0-2U3. By (9), (4) and (5),

    u2^0+H0^0-2u3^0
       >= [K0/64-2B]/(3K0+1)
       >= K0/[128(3K0+1)]
       >= 1/512.

Here K0>256B and K0>=1 suffice. The four contributions in (13), together with eta_n<=1/(4096B), give the actual source bound

    G>=1/1024.                                         (15)

For every possible first anchor b0>=4, the original U2>=U_b0>=H0 implies

    L_(2,b0)(3)
       =U2-(U2-U_b0)/(b0-2)
       >=(U2+H0)/2
       =U3+G/2
       >=U3+1/2048
       >(1+epsilon_*)U3.                               (16)

The last strict inequality uses U3<=log 2<1 and epsilon_*<1/4096. Thus every longer first chord fails the original multiplicative requirement at integer capacity three. No convexity assumption or extra additive chord restriction is used.

The zero-batch option fails too: U2-H0>=G>=1/1024, while epsilon_* H0<1/4096. Therefore every complete certificate must have first anchor three.

The free exact P2 and exact P3 target are unique. They have no common cut and form the only chain

    q0=K0 n < p=(K0+1)n < q1=(2K0+1)n.

Its left route moves the old token across exactly n original atoms; its right route moves across K0 n atoms. Because K0>1, the prescribed cheaper route is uniquely the left route, with cost

    M_first=n/N=1/(3K0+1).                              (17)

There is only one chain, so the current-marginal order has no tie to exploit. Maximum-common target selection has no alternative exact target. Later charges are nonnegative, irrespective of later anchors, targets or eligible termination. Equations (16)–(17) prove

    mu_C>=1/(3K0+1)

over ALL frozen certificates. This is a true-M bound derived from the actual required direction, not a Lambda bound converted into a mass bound.

## 7. Matching complete C certificate

Choose exact unit anchors 2,3,4. Each unit chord has only its exact endpoints as integer capacities and is automatically admissible.

For [2,3], execute the unique cheaper route in (17): truly merge the two adjacent cells, restore the same old token at q0, then perform S at q1. The output is the exact P3. For [3,4], the unique target retains q0,q1 and adds p. The sole chain is a singleton-Q chain, performed by one actual S. It incurs no E fee and reaches the exact P4.

Within each of P4's four source groups, the posterior range is at most eta_n. Taylor's formula around its mean and the variance bound for an interval give

    U4-H0<=L eta_n^2/8
       <=1/(224K0^2)
       <=epsilon_* H0.                                (18)

For the last inequality, (14) gives epsilon_* H0>=7B/(4K0); K0>=1 and B>1 make this larger than 1/(224K0^2). Thus the exact anchor at four qualifies for the frozen pure-S ending. Repeatedly split any nonsingleton cell until N-1 cells are reached. Every later risk is at most U4, hence at most (1+epsilon_*)H0<=(1+epsilon_*)U_k.

The resulting complete certificate has one E of cost 1/(3K0+1) and no other movement. It attains (17), proving the exact value of mu_C in (1). Its total S is 2+(N-1-4)=N-3.

## 8. A zero-movement full F comparator on the same strict source

Let T2 be the actual two-cell partition with cut q0=K0 n. This is the alternative A | (V+B+C) mask. Its comparison risk exceeds u2^0 by

    [I_(2K0)(d,v)-I_K0(a,v)]/(3K0+1)
       <=B/(3K0+1).

By (12)–(13), its actual excess obeys

    R(T2)-U2
       <=B/(3K0+1)+2B eta_n
       <=B/(3K0+1)+B/(8K0)
       <11B/(24K0)
       <7B/(4K0)
       <=epsilon_* H0
       <=epsilon_* U2.                                (19)

Therefore T2 is an allowed free initial state of the original F class.

At stage three, split its right cell at q1. The actual output is precisely the unique exact P3. At stage four, split the middle cell at p to reach the unique exact P4. Equation (18) then permits the same actual S-only ending through N-1.

This complete path never uses E. All outputs are qualified, including the free approximate T2, and all tokens are created by S and retained. It has total movement zero. Since movement is nonnegative for every history, mu_F=0 exactly.

The proof does not join the risk of one path to the fee of another. It gives one fully specified C path attaining its lower bound and a separate fully specified F comparator on precisely the same actual source D_n.

## 9. Physical reports, resident cells, and computation

At the C initial state, R=U2 and the denominator is U2. Its first E takes place at new stage capacity K=3. Both old cells are actually merged into the whole original source, then re-split at q0 with the same boundary token. If T2 is the state in §8, the required risk sequence, normalized throughout by the original U3, is

    U2/U3,        h(mean all original x)/U3,        R(T2)/U3.

Buffer creation serves the old state; merged routing, releases and preparation serve the merged state; re-split commit serves T2. Starting from q=2 cells, the prescribed lifecycle q,q+1,q+1,q,q-1,q,q and then S to three uses at most W=3=K resident cells, within the permitted K+1. The following S at q1 commits P3 and serves its old state until commit. The one E moves only the original bridge group of n atoms, with original mass n/N. No token is deleted, replaced, relabeled, crossed or reset.

At the next stage, S at p creates the third boundary token and the fourth cell. Every later stage is a true S-only refinement. Entry, old and newly committed reports use that stage's original U_K. There is no extra transient ceiling and no new J bound. The C witness has J=1 and S=N-3.

The F comparator begins with its single free qualified T2, reporting R(T2)/U2. Its first and every later action is S; therefore W<=K, S=N-3, J=0 and M=0. Its later entry and output reports again use original new-stage U_K. It never needs a free merge or a replacement state.

The calculation is an existence proof. Choosing exact optima, the finite positive gap g_n, sufficient precision for eta_n, candidate comparisons and rejections, full-source access, report/refit computation, token tables, routing, logs and storage are separate costs. No efficient search, universal precision guarantee or neural-training benefit is claimed.

## 10. Provenance, corrected exploratory formula, and pause boundary

This author's actual scientific file reads were only the five frozen R22 inputs. No prior source manuscript, old formal report, M72 material, global control or other chat was read or modified. The accepted continuous-representation and R20 batch interface are used only in their frozen scope; this is not a new review of those results. The proof above provides the needed inequalities for the changed positive-mass bridge construction directly.

DEVELOPMENT_LOWER_01.md records the actual early work and is preserved unchanged. It candidly records the author's rejected initial 32/27 dyadic-grid formula: the correct ratio is (1-3t/4)(1+t)^2 with maximum 343/243, exactly the endpoint-chord ratio. This erroneous exploratory proposal was corrected by the parent before the development file's first save and before any stable scientific claim; it is not used in this theorem. No historical preimage is reconstructed.

All scientific numerical/source-instance/candidate evaluations, executed enumerations, parameter scans, simulations, training, external searches, installations, payments and uploads are zero. File-size/hash operations and the STOP read are administrative.

At intake STOP was absent. Before the first development save it was present in finish_current_then_pause mode, explicitly allowing existing R22 authors and the sole stable-draft formal review to close the already-running round. A simple absence assertion initially aborted before any file was written; the STOP content was then read, and the parent confirmed authorized current-round closeout. This author completes only the theorem already under proof. No new nested-gadget attempt, successor question or expansion of the frozen endpoints is initiated. After bounded R22 delivery, pause.

Both frozen endpoints remain open. The ratio in the actual question is exactly 1/(3K0+1) on this family; it neither diverges nor proves a universal upper comparison.
