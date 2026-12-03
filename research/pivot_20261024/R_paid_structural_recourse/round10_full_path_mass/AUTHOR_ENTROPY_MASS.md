# R10 participating author: entropy rigidity, mass escape, and an endpoint moment

P09-R10-FULL-PATH-MASS. Pure analytic participating-author note; not the formal independent review. Only this author file is written. Scientific numerical runs, scans, simulation, training, external search, installation, upload and new user-chat actions are zero. The designated live STOP file was checked and was absent; any subsequent live STOP or human pause takes priority.

## 1. Scope and new conclusion

The unrestricted absolute-constant question remains open in this author's work. The new statement concerns rigidity of **all factor-two outputs at one capacity**, rather than R5's fixed exact anchors or a strict risk-halving clock.

Let P be an exact continuous k-cell optimum, so R(P)=U_k for the original unrestricted deterministic at-most-k denominator. Call one of its cuts mandatory if every exact-k continuous partition Q with R(Q)≤2U_k retains that cut. One legal one-atom boundary move gives an explicit mass-based criterion for escaping a purported mandatory cut.

If **all** cuts of P are mandatory and every cell has between 2 and B original atoms, then

    sum_i min(i−1,N−i) m_i ≤ 3B−1.                         (EM1)

In particular, a forced full-pair partition B_2 has this endpoint-rank moment at most 5. This is a source-level conclusion for every source having that rigidity; it does not depend on the explicit R9 source construction.

Combined with the separately authored fixed-pivot, outward-token full-path lemma, which bounds a single actual complete exact-output path by this endpoint-rank moment, (EM1) gives a restricted positive theorem:

    M_full(mu) ≤ 3B−1; in the full-pair case M_full(mu)≤5. (EM2)

The physical path lemma is not proved in this entropy note and must be checked in its own author proof before (EM2) is promoted to the consolidated theorem. Equation (EM1), the mass-escape lemma and the rigidity consequences below are fully proved here. No universal bound for sources without the stated rigidity is claimed.

## 2. Same-capacity one-atom mass escape

Write the consecutive cells of an exact optimum as A_1,...,A_k, with masses w_j, means q_j and cell risks e_j=w_j h(q_j). Set U=U_k>0 and alpha_j=e_j/U. Thus alpha_j>0 and sum_j alpha_j=1. Strict posterior order implies q_1<...<q_k. All logarithms are natural and all risks are the original TOTAL risks, including the singleton entropy baseline.

Consider adjacent cells A=A_j and B=A_(j+1). Assume A contains at least two atoms and q_B≤1/2. Let b=max A be its last atom, with mass u=m_b and posterior x=x_b. Move just that atom from A to B, giving

    P' : A\{b} | (B union {b}).

This is a different exact-k continuous partition: A\{b} remains nonempty, the boundary moves from b to b−1, and no other cut changes. It is also a legal single E endpoint, although only its validity as an output competitor is needed here.

Concavity of h gives superadditivity of TOTAL cell risk:

    r(A) ≥ r(A\{b}) + u h(x).                            (EM3)

Because every posterior in B exceeds x, its enlarged mean q' satisfies

    x < q' < q_B ≤ 1/2.

Monotonicity of h on (0,1/2] consequently gives

    r(B union {b}) ≤ (w_B+u)h(q_B).

Subtracting the old risk, while retaining (EM3), proves the exact useful upper bound

    R(P')−U ≤ u [ h(q_B)−h(x) ].                         (EM4)

It follows that

    w_B ≥ u alpha_B / [1+u h(x)/U]                      (EM5)

implies R(P')≤2U. Indeed (EM5) is precisely the inequality

    u e_B/w_B − u h(x) ≤ U.

Thus (EM5) certifies a genuine factor-two output that omits the old boundary. In particular, if w_B≥u alpha_B, then R(P')<2U since u h(x)>0; the simpler sufficient condition w_B≥u also works.

Conversely, if the cut between A and B is mandatory, then P' cannot be factor-two. Equations (EM4)–(EM5) force

    w_B < u alpha_B/[1+u h(x)/U] < u alpha_B ≤ w_A alpha_B.  (EM6)

This is a strict source-mass obstruction to same-capacity output rigidity, with a stronger boundary-atom version than the coarser cell-mass version. There is no hypothesis U_(k−1)>2U_k and no capacity change in the argument.

There is a reflected statement. Suppose B has at least two atoms and q_A≥1/2. Move the first atom b=min B, of mass u and posterior x, into A. Now the enlarged mean of A is at least q_A and at most x, so h decreases on the relevant half interval. The same calculation gives

    R(P')−U ≤ u [ h(q_A)−h(x) ],                         (EM7)

and mandatory-cut rigidity implies

    w_A < u alpha_A/[1+u h(x)/U] < u alpha_A ≤ w_B alpha_A.  (EM8)

This also explains the exact scope of the escape statement. A singleton donating cell does not allow the proposed move. Opposite-half means do not justify the monotonicity step. A merely near-optimal starting P would require replacing the slack U by 2U−R(P), and is not silently treated as exact.

## 3. Rigidity at one capacity forces endpoint mass concentration

Assume every cut of P is mandatory and every cell has at least two atoms. Equivalently for exact-k continuous competitors, P is the unique geometric factor-two output; labels play no role. It is enough to have this uniqueness in the physical continuous output class. No assertion of uniqueness among noncontiguous partitions is needed. The denominator nevertheless remains the original unrestricted U_k, and the exact continuous optimum is supplied by the accepted interval-optimum result.

Classify cells disjointly: q_j≤1/2 is the left class, and q_j>1/2 is the right class. Each class is an interval of cell indices; either class may be empty. An equality q_j=1/2 is included only on the left. The sole adjacency between classes, if present, is never used in a monotonicity estimate.

For a left-class cell j≥2, repeated application of (EM6) gives

    w_j < w_1 product_(s=2)^j alpha_s
        ≤ w_1 (j−1)^(−(j−1)).                          (EM9)

The last step is AM–GM and sum_(s=2)^j alpha_s≤1. Every preceding cell is in the same left class, so every move used is legitimate. The outer cell j=1 has the exact bound w_1.

For a right-class cell j≤k−1, (EM8) gives symmetrically

    w_j < w_k product_(s=j)^(k−1) alpha_s
        ≤ w_k (k−j)^(−(k−j)).                          (EM10)

The outer cell j=k has bound w_k. These statements do not rely on a special treatment of a possibly broad cell that crosses posterior 1/2: cells are classified by their means, and each particular one-atom comparison has all the quantities used in the monotonicity estimate on its assigned half. A left-mean target, for example, receives an atom lying strictly to its left and hence below its mean.

One consequence, for each integer r≥2, is

    sum_(j=r+1)^(k−r) w_j
       ≤ (w_1+w_k) sum_(t=r)^infinity t^(−t)
       ≤ (3/2) r^(−r) ≤ 2 r^(−r).                      (EM11)

An empty central range has mass zero. For the displayed series, successive terms have ratio

    [t/(t+1)]^t /(t+1) ≤ 1/(t+1) ≤ 1/3.

Although the numerical form resembles the accepted R5 adjacent-halving estimate, the premise and proof event here are different: every forbidden one-atom perturbation is at the **same** capacity. This controls all approximate-output rigidity with no halving clock and no assumptions about a selected anchor list.

## 4. The endpoint-rank first moment

Now also suppose each A_j contains at most B atoms. Define its cell-index distance to an endpoint by

    s_j=min(j−1,k−j),

and define the atom-index endpoint distance

    d_i=min(i−1,N−i).

For i in A_j, at most j−1 whole cells and B−1 atoms in A_j lie on its left; the analogous statement holds on its right. Hence

    d_i ≤ B s_j+(B−1).                                  (EM12)

For each left-class cell put r=j−1; for each right-class cell put r=k−j. In either case s_j≤r. The r=0 terms contribute zero to sum_j s_j w_j. Equations (EM9)–(EM10), with each side's endpoint mass preserved, give

    sum_j s_j w_j
       ≤ (w_1+w_k) sum_(r=1)^infinity r^(1−r)
       ≤ 2(w_1+w_k) ≤ 2.                               (EM13)

The series bound is entirely analytic: the r=1 term is 1, and for r≥2,

    r^(1−r) ≤ 2^(1−r),

whose tail sums to 1. The left and right classes are disjoint, so preserving w_1 and w_k in this calculation does not double the total source mass.

Multiply (EM12) by m_i, sum over atoms, and use (EM13) and sum_i m_i=1:

    sum_i d_i m_i
       ≤ B sum_j s_j w_j + (B−1)
       ≤ 3B−1.

This proves (EM1). All cells of B_2 contain exactly two atoms, so B=2 gives the explicit constant 5. More generally any all-multiatom forced partition with a source-independent maximum cell size B gives a source-independent endpoint-rank moment bound.

## 5. A quantitative obstruction to thick equal-block rigidity

Suppose N=kl and the equal-block partition B_l is the unique physical factor-two output at capacity k, where l≥2. Suppose also every original atom has m_i≥rho/N. Every block then has w_j≥rho/k.

For k≥5, choose a central cell with

    s=min(j−1,k−j)=floor((k−1)/2)≥2.

Its assigned half-class distance r is at least s. Since r^(−r) is decreasing for positive integer r, (EM9) or (EM10) implies

    rho/k ≤ w_j < s^(−s),

and therefore

    rho < k s^(−s).                                     (EM14)

Thus rigid equal-block outputs cannot coexist with a fixed positive all-atom mass floor as k grows. In particular, if B_2 is forced, k=N/2 and the mass-floor parameter must collapse faster than any fixed inverse power of k. This blocks the direct strategy of combining R9's forced grids with uniformly thick atom masses to make the weighted corridor lower bound diverge.

More strongly, when B_2 is forced the entire source already satisfies the moment bound ≤5. Once the outward full-path construction is independently established by the participating mass author, this yields a constant upper bound for **every** such source, regardless of how its non-forced intermediate outputs behave. It is not only a diagnosis that the explicit R9 example happens to have small beta.

For a forced B_l with l not bounded independently of N, the conclusion is only M_full≤3l−1 after the physical lemma is invoked. It does not solve the unrestricted question. A divergent-mass counterexample could avoid all bounded-size all-multiatom unique outputs, allow many approximate alternatives, or involve singleton cells that block these particular perturbations.

## 6. Relation to the full physical problem and outstanding gap

The entropy argument is about original exact optima and actual valid same-capacity competitors. It never resets the free P_2, changes original denominators, discards singleton entropy, copies a global physical model, or treats a proof comparison as a free token deletion.

The proposed restricted synthesis uses the other author's single actual full exact-output path, carrying permanent token identities from its one free P_2 through every capacity, with one S per stage and actual E-before-S transactions. The cost is paid on every actual crossing. Its monotone directions, finite action count, resident bound, merge/buffer risks and original-stage normalization must be stated in the consolidated physical proof; this note does not replace those obligations with an endpoint comparison.

The general missing step remains substantial. A generic source need not have any all-multiatom forced output, and same-capacity mass escape provides alternative approximate states without proving that those alternatives can be selected compatibly along one low-mass complete path. The local escape lemma is therefore not asserted to give a universal constant. Neither the restricted positive theorem nor its moment proof repairs the linear-action requirement already refuted by R9.

Author-stage improvements retained: the initial concentration observation used cell masses only; (EM6)/(EM8) retain the stronger donating-atom mass and singleton entropy term. A preliminary crude endpoint-moment constant 5B−1 can be improved to 3B−1 by retaining the factors w_1 and w_k in the two concentration tails. These are proof strengthenings before formal review, not additional experiments or a formal-review correction.

Sources read in bounded scope: R10 QUESTION, OPERATION_PROTOCOL, DISPATCH and DISPATCH_MESSAGE; R9 THEORY, FAILED and COORDINATOR_ACCEPTANCE; R5 and R6 THEORY and COORDINATOR_ACCEPTANCE. No frozen input, old delivery or global control/chat file was modified.
