# R18 author: arbitrary matching batches and one actual quarter-power tail

Status: stable participating-author derivation, not an independent review. The theorem below removes symmetry, discrete convexity, and geometry assumptions on the realizable pair weights. The convex-cardinality/chord idea and its explicit constant were developed in conversation with the participating entropy/amortization author. All claims needed here are proved below except the explicitly imported, previously accepted R17 rank bound.

## 1. Result and scope

Let the source, original unrestricted TOTAL optima U_k, operation protocol, and all-capacity singleton/adjacent-pair optimum premise be exactly those in frozen R18 QUESTION.md. Put

    Q = floor(N/2),  k0 = N-Q = ceil(N/2),
    alpha = epsilon^(-1/4),  delta = epsilon H0.

There is one actual complete original history sigma in F_(1+epsilon)(D), starting at a once-free exact P2, whose completed k0 state is an exact singleton/pair optimum, and for which

    M_tail(sigma)
      <= [1 + (9/4) sqrt(2 pi)] epsilon^(-1/4)
      < 7 epsilon^(-1/4).

The prefix, including entry into k0, is physically executed and paid. The elementary route below gives the separate finite bound

    M_prefix < (k0-2)(k0-1)/2.

No same-order bound on this prefix is claimed. The tail stops at the original N-1 output. This proves the frozen R18 positive endpoint, conditional only on its stated source-domain premise and the accepted R17 universal rank bound. It is not an arbitrary-source complete-path quarter-power theorem.

The construction chooses exact matching states at its anchors and matching states at intermediate outputs. It does not change the allowed original history class or restrict the all-start/all-output infimum defining nu. Existence of this one complete history proves nu(D,epsilon) < 7 epsilon^(-1/4). No negative endpoint is asserted.

## 2. Original risk and the matching value curve

For every gap i let

    w_i = [2 h((x_i+x_(i+1))/2) - h(x_i) - h(x_(i+1))]/N.

These are the weights of this actual source, not freely assigned numerical data. Strict concavity of h gives w_i > 0. For a matching A in the N-vertex path, its singleton/pair partition has risk

    R(A) = H0 + W(A),       W(A) = sum_(i in A) w_i.

Let F(q) be the minimum weight of a q-edge matching, 0 <= q <= Q, with F(0)=0 only as a mathematical auxiliary value. The frozen original-optimum representative premise gives, for every physical matching capacity in the tail,

    U_(N-q) = H0 + F(q),       1 <= q <= Q.

Indeed a q-matching is an original admissible partition, and the assumed original exact singleton/pair representative has exactly q pairs. Thus neither the original U_k nor the allowed original output class is redefined.

F is increasing: removing a positive-weight edge from an optimal q-matching gives a cheaper (q-1)-matching. It is discretely convex. To prove the latter, take optimal matchings A of size q-1 and B of size q+1. Their symmetric difference has alternating path components; the total surplus of B-edges is two. Consequently there is a component with one extra B-edge. Swapping that one component produces two q-matchings A', B' with

    W(A') + W(B') = F(q-1) + F(q+1).

Both new weights are at least F(q), proving 2F(q) <= F(q-1)+F(q+1).

Define the physical tail index and curve by

    s = k-k0 = Q-q,       c_s = F(Q-s),       0 <= s <= D := Q-1.

The curve c is nonnegative, decreasing, and discretely convex. Its values are the exact original excess risks at the tail capacities.

## 3. Entropy rank bound implies a curve envelope

The sole imported scientific inequality is the R17 accepted universal bound for actual equal-weight sources:

    w_(t) <= 8 pi^2 H0/t^3,       t >= 2,

where w_(t) denotes decreasing order statistics. Nothing is asserted about t=1.

For any integer s >= 1 with s <= D, delete the s largest-weight path edges from consideration. A fixed maximum matching has Q edges; at most s of them were deleted, so at least Q-s survive. Choose exactly Q-s surviving edges. Its weight is at most the sum of all undeleted edges. Therefore

    c_s <= sum_(t=s+1)^(N-1) w_(t)
        <= 8 pi^2 H0 sum_(t=s+1)^infinity t^(-3)
        <= 4 pi^2 H0/s^2.                                  (1)

The last inequality follows by comparison with the integral from s to infinity of t^(-3). The exceptional largest weight is removed whenever this estimate is used. This is an existence argument on the original finite path; it neither evaluates a source instance nor changes any physical state for free.

## 4. Exact endpoints admit disjoint deletion paths

Fix any exact q-matching A and an integer p < q. There is an exact p-matching B whose symmetric difference with A consists of exactly q-p vertex-disjoint alternating deletion paths. Every such path has r old A-edges and r-1 new B-edges, for some r >= 1.

Proof. Begin with any optimal p-matching B. A symmetric-difference component changes cardinality by -1, 0, or +1 when moving from A to B. If a component has zero cardinality change, replacing A there by B and replacing B there by A both preserve their respective cardinalities. Optimality of A and B forces this component's weight change to be zero. Replace B there by A and remove the component.

If both a +1 and a -1 component remain, perform the same argument on their union, whose total cardinality change is zero. Its total weight change must be zero. Replace B on both components by A. This keeps B optimal and removes two components. Repeat finitely. Since |A|-|B|=q-p, only q-p deletion components remain. A path graph has no alternating cycle, and all symmetric-difference components are vertex-disjoint. This proves the claim.

For these D' := q-p deletion paths define their gains

    g_j = (old A-edge weight on path j)
          - (new B-edge weight on path j).

Their sum is F(q)-F(p). Order the paths by nonincreasing g_j. After executing the first l complete paths, the matching A_l has q-l edges and

    W(A_l) = F(q) - sum_(j=1)^l g_j
           <= (1-l/D') F(q) + (l/D') F(p).                 (2)

This is the elementary fact that the first l entries of a decreasing finite sequence have average at least the whole sequence's average. It does not require a sign assumption on individual gains. Thus all intermediate matching risks lie below the chord between the two exact endpoint risks. The endpoint B selected by this lemma becomes the actual start of the next batch, so independently chosen witnesses are never spliced.

## 5. One deletion path is a legal original stage

Consider one deletion path on consecutive atoms v,...,v+2r-1. Its old pairs are

    [v,v+1], [v+2,v+3], ..., [v+2r-2,v+2r-1],

and its target has singleton endpoints v and v+2r-1 with the r-1 intervening pairs. External cells and boundary tokens stay fixed.

When r >= 2, move each of the r-1 internal old boundary tokens one atom to the right, in left-to-right order, using one actual E per token. Each displacement is legal between its current two neighboring boundaries. The first such move changes two old pairs into a triple and a singleton; subsequent moves change the current singleton and its next pair into a pair and a singleton. After these E operations, split the first triple immediately after v using the stage's unique S. The result is exactly the target matching on this path. When r=1, simply split the old pair with S and use no E.

Every old internal token is the same token after its one-gap move. The S introduces one genuinely new token. No boundary is deleted, crossed, relabeled, or globally replaced. The exact original mass charged is

    M_path = (r-1)/N,       J_path = r-1,       S_path = 1.  (3)

At a stage k -> K=k+1, all E operations occur before S while there are k complete cells. The prescribed one-merge-buffer lifecycle reaches at most k+1=K resident cell objects; S then reaches K complete cells. Hence W <= K, and in particular the required W <= K+1. The temporary true merge has k-1 serving cells; its normalization is nevertheless the same new-stage original U_K.

For every actual E on current adjacent cells C,L, the risk report is exactly

    R(P),
    R(P^-) = R(P)-r(C)-r(L)+r(C union L),
    R(P'),

all divided by the original new-stage U_K. Buffer creation still serves P; merge-routing commitment and the prescribed releases serve P^-; the final resplit commitment serves P'. These repeated service states are recorded at their actual occurrence, not omitted. S reports its old and refined serving states under that same denominator. The protocol imposes no additional transient quality ceiling. Every output is taken only after its transaction and S complete and the buffer is released.

The deletion paths in one batch have disjoint vertex supports. Consequently sum_j 2r_j <= N, and the whole batch costs

    M_batch = sum_j (r_j-1)/N <= 1/2.                     (4)

All repeated moves in later batches are charged again. There is no bound or restriction imposed on J. Sorting the disjoint paths only changes their chronological order; it does not change their individual legality or total charge.

## 6. Finite convex chord lemma, proved here

Let f be nonnegative, decreasing and discretely convex on integers a,...,b, with a<b. Define the nonincreasing nonnegative decrements

    d_i = f_i-f_(i+1),       a <= i <= b-1,
    V = d_a-d_(b-1).

For a fixed delta>0, call an interval delta-admissible when its endpoint chord exceeds f by at most delta at every integer in that interval. Starting at a, choose the farthest delta-admissible endpoint, then repeat from that endpoint until b. This finite greedy construction produces m intervals and satisfies

    m <= 1 + sqrt((b-a)V/(2delta)).                       (5)

No infinite limiting partition or continuous source is used.

For the proof, consider any chord on [u,v] and any interior integer t. If L_left and L_right are the averages of the decrements on [u,t] and [t,v], its gap above f_t is

    ((t-u)(v-t)/(v-u)) (L_left-L_right)
      <= (v-u)(d_u-d_(v-1))/4.                           (6)

For a nonfinal greedy interval [u,v], put ell=v-u>=1. The extended interval [u,v+1] is not delta-admissible by maximality. Applying (6) to that rejected extension gives

    delta < (ell+1)(d_u-d_v)/4
          <= ell(d_u-d_v)/2.                             (7)

Sum the Cauchy-Schwarz estimate over the first m-1 intervals. Their lengths sum to at most b-a. Their decrement drops telescope, summing to at most d_a-d_(b-1)=V. Thus

    (m-1) sqrt(2delta) < sqrt((b-a)V),

unless m=1, in which case (5) is immediate. This proves (5). Every one-edge interval is admissible, so the greedy construction always advances.

## 7. A single schedule with explicit absolute constant

Write A0=4pi^2, so (1) is c_s <= A0 H0/s^2. Set

    T = 2 ceil(sqrt(2pi) alpha),       B0 = 2pi alpha^2.

T is an even integer. Choose any exact initial Q-matching at completed k0. Execute exact one-stage batches until s=min(T,D). Each has fee at most 1/2, so this portion costs at most T/2. If D<=T, the physical tail has already ended.

Otherwise the current state at a=T is exact. If a>=B0, go directly to the S-only ending below. If a<B0, use the integer dyadic band

    [a,b],       b=min(2a,D).

Partition this band by the greedy lemma at delta=epsilon H0. Execute each resulting interval by the exact-endpoint batch of Sections 4-5. At the end of every such interval, the actual matching is exact; every intervening output has matching excess at most c_s+delta by (2) and chord admissibility.

For a nonempty band, all indices needed below are physical indices of c, and a/2 is an integer at least one. Monotonicity of decrements gives

    (a/2) d_a <= c_(a/2)-c_a <= c_(a/2),
    d_a <= 8 A0 H0/a^3.                                  (8)

The band's length is at most a, and V<=d_a. Formula (5) therefore bounds its batch count by

    m_band <= 1 + 4pi/(a sqrt(epsilon)).                  (9)

Its actual mass is at most half this quantity by (4).

If b=D, stop at N-1. Otherwise b=2a is the next exact anchor; repeat with a replaced by 2a, unless a>=B0. If such an anchor is reached before the physical endpoint, (1) gives

    c_a <= 4pi^2 H0/B0^2 = epsilon H0 = delta.

From this actual anchor, delete any remaining matching edge by S at each stage, using no E, until exactly q=1 remains at k=N-1. All later matching costs are nonincreasing and at most delta. There is no physical stage to N and no auxiliary singleton output counted as part of the history.

Every constructed output satisfies original quality. In a chord batch,

    R(P_k) <= H0+c_s+epsilon H0
            = U_k+epsilon H0 <= (1+epsilon)U_k.

During the S-only ending,

    R(P_k) <= (1+epsilon)H0 <= (1+epsilon)U_k.

Exact anchors and the exact prefix automatically qualify. Errors do not accumulate across batches: each new batch starts and ends at an actual exact matching selected compatibly with its predecessor.

Let L be the number of nonempty dyadic bands. If B0<=T, L=0. Otherwise

    L <= ceil(log_2(B0/T)) <= B0/T.

The last inequality holds for every real B0/T>1. The geometric sum over band starts is at most 2/T. Equations (4) and (9) give

    M_tail <= T/2 + L/2 + 4pi/(T sqrt(epsilon)).           (10)

Using alpha>=1, T>=2sqrt(2pi)alpha, and
T/2=ceil(sqrt(2pi)alpha)<=sqrt(2pi)alpha+1,

    T/2 <= [sqrt(2pi)+1]alpha,
    L/2 <= sqrt(2pi)alpha/4,
    4pi/(T sqrt(epsilon)) <= sqrt(2pi)alpha.

Substitution into (10) proves

    M_tail <= [1+(9/4)sqrt(2pi)]alpha < 7alpha.

The elementary inequality pi<32/9 suffices for the last strict comparison. If the tail ended before T, its already-established T/2 bound is even smaller. The schedule covers odd N and even N starting at k0, including the additional even-N capacity omitted by the conditional R17 suffix theorem.

## 8. Paid continuous prefix and entry into the chosen matching

First, each original at-most-k optimum has a continuous exactly-k representative. For completeness, use the binary cross-entropy affine loss

    ell(x;mu) = -x log(mu) -(1-x)log(1-mu).

The risk of any cluster equals its sum of these losses evaluated at its mean. Fix the means of any optimal clustering and reassign each atom to a mean minimizing its affine loss. For increasing means, the minimizing assignment can be taken nondecreasing in the sorted atom order, since the difference between two such losses is affine with the ordered single-crossing property. Thus its nonempty clusters are intervals. Reoptimizing each interval's mean cannot increase risk. The resulting continuous partition is still original-optimal. If it had fewer than k cells, a cell containing at least two distinct atoms could be split with a strict entropy-risk decrease, contradicting at-most-k optimality. Hence an exactly-k continuous optimum exists.

Choose a continuous exact P2 once for free. Choose any continuous exact target P_k for 3<=k<k0, and choose as P_k0 the exact Q-matching used in Section 7. These are analytic selections; no target cell objects are resident for free.

At any prefix stage k->k+1, let the current k-1 ordered boundary-token positions be b_1<...<b_(k-1), and let the exact target's k gap positions be t_1<...<t_k. Assign the old tokens, in their existing order, to t_1,...,t_(k-1). Move every left-moving token in increasing rank order by one E per changed token; then move every right-moving token in decreasing rank order. Each target lies strictly between its current neighboring token positions when moved: previously moved neighbors have their correctly ordered target values, and not-yet-moved neighbors remain farther in the direction of travel. This is the standard direct ordered-coordinate argument, with outer positions 0 and N fixed. Each E is a true merge/resplit and keeps the same token.

After those E operations, S creates t_k inside the last current cell. The result is exactly the chosen P_(k+1). There are at most k-1 E operations, each crossing fewer than N atoms, hence

    M_(k->k+1) < k-1.

The resident-cell, buffer, risk-normalization, and transaction reporting rules are exactly as in Section 5: E occurs with k complete cells, W<=k+1=K, all transient risks use original U_K, and the unique S completes the target output. Prefix outputs are exact, while transient risks have no additional imposed ceiling.

Summing from k=2 through k0-1 gives

    M_prefix < sum_(k=2)^(k0-1)(k-1)
             = (k0-2)(k0-1)/2.

This prefix includes entry into the chosen matching state at k0. Its real tokens and geometry are precisely inherited by the tail; there is no fresh k0 initialization. The full count of S is

    (k0-2) + (N-1-k0) = N-3.

All operations are finite, repeated crossings are charged, and all output commits finish the buffer lifecycle. This explicitly proves original-class nonemptiness for the constructed history as well as the required same-history compatibility.

## 9. Routes considered and not used

* The R17 symmetric discrete-convex central-matching argument alone does not cover this domain and was not generalized by silently dropping its hypothesis.
* Discarding all but the top O(epsilon^(-1/2)) pair weights gives only a cruder threshold and does not by itself control chronological movement at the quarter-power scale.
* Batching by a crude bound r times the current deletion marginal can suggest an epsilon^(-1/3) scale in a uniform low-weight region. That route fails to use convex curvature and was superseded by exact endpoint chords.
* A fixed block or forced separator construction needs a separate original-risk defect certificate. No such unproved certificate is used here.
* A one-stage exact deletion lemma, on its own, only gives the linear-in-N tail bound. The new point is endpoint cancellation into disjoint deletion paths, combined with the convex curve envelope and one chronological chord schedule.
* No abstract free-edge-weight family is presented as a source counterexample, and no exact-start obstruction is promoted to an all-history negative statement.

These are failed or insufficient routes, not failed scientific numerical runs. There were no scientific numerical runs.

## 10. Resource and provenance statement

This author performed no scientific source evaluation, optimal-partition/candidate evaluation, enumeration, scan, simulation, training, external search, installation, payment, or upload. All those executed counts are zero. The selections and finite greedy tests above describe a mathematical existence construction, not a claim that their computational cost is free or that they were numerically executed.

An implementation must separately charge original source access, exact population risk reports, optimum/matching and chord-candidate evaluation, rejected candidates, precision, sorting/routing decisions, refits, route writes, token and scalar metadata, all logs, and storage. Such planning objects are not uncharged resident cell objects. The proved resource statement concerns only the actual E mass M_tail, with the separate finite prefix bound and explicit W/S accounting. No total computational, neural-training, finite-precision-efficiency, or universal J bound is asserted.

Exact read source files:

1. round18_arbitrary_pairing_phase/QUESTION.md
2. round18_arbitrary_pairing_phase/OPERATION_PROTOCOL.md
3. round18_arbitrary_pairing_phase/QUALITY_ADDENDUM.md
4. round18_arbitrary_pairing_phase/DISPATCH.json
5. round18_arbitrary_pairing_phase/DISPATCH_MESSAGE.md
6. round17_uniform_arbitrary_geometry/COORDINATOR_ACCEPTANCE.md
7. round17_uniform_arbitrary_geometry/COORDINATOR_ACCEPTANCE.json

All paths above are under research/pivot_20261024/R_paid_structural_recourse. A bounded filename listing identified those paths; no other scientific source contents were read. The requested live research/continuous_20261012/STOP.json was checked before work and immediately before this write; both reads returned file absent. Future live STOP or human pause still takes priority. Author-to-author and author-to-root messages supplied collaborative derivation, not formal review. This stable first write is to be hashed and archived as actual bytes before any later modification; no independent review has been performed by this author.
