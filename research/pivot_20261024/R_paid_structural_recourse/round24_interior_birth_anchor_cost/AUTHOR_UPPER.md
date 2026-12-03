# R24 — the complete comparator, all chords and physical costs

## 1. A criterion on the original risk curve

Take t alternating satellite groups ordered for peeling and three heavy groups, each of raw weight 1. Write V for the sum of all raw weights. The middle weight sits at z near zero between the left and right heavy groups. The successive peels start on the left, alternate side, and leave the remaining satellites on each side attached to the neighboring flank. The ideal unnormalized squared-error residual at capacity k is denoted by v_k. Put L=t+3. In the model used here,

    v_(2+s) = 1/2 + sum_(i>s) c_i,     0 <= s <= t;
    v_b = 0,                             b >= L.

The constants satisfy c_1>...>c_t>1/2. Set g_k=v_k-v_(k+1) and extend g by zero from L onwards. The positive gains are c_1,...,c_t,1/2, in that order. Let gamma be the minimum of 1/2, c_t-1/2 and all c_i-c_(i+1). Then gamma>0, and g_a-g_(a+1)>=gamma for every 2<=a<L, including the last positive gain followed by zero.

For b>=a+2, the ideal chord at the first interior integer exceeds v_(a+1) by

    g_a - (g_a+...+g_(b-1))/(b-a) >= (g_a-g_(a+1))/2 >= gamma/2.   (1)

The first inequality uses monotonicity of every later gain. Thus (1) also covers b>L. Curvature at a single capacity without control of the far endpoint would not suffice.

Let H0 be the actual source's full internal entropy and U_k the original unrestricted at-most-k TOTAL optimum. Suppose there is a positive scale A such that

    |(U_k-H0)/A-v_k| <= theta,          2 <= k <= L,                 (2)

with theta<gamma/16. No fitted approximation to U_b is necessary for b>L: U_b>=H0=H0+A v_b provides the lower half of (2). For any a<L and b>=a+2, compare actual and ideal endpoints and the actual intermediate value at a+1. The common H0 cancels and the convex-combination coefficients sum to one. Thus (1) gives

    L_ab(a+1)-U_(a+1) >= A(gamma/2-2 theta).

One convenient permitted accuracy is epsilon=A gamma/(16 ln 2), with A taken small enough that 0<epsilon<=1/2. Since U_k<=ln 2, every such b violates the frozen multiplicative chord at a+1. For 2<=a<L, v_a>=1/2>=gamma, so

    U_a-H0 >= A(1/2-theta) > epsilon H0.

If the actual group sizes are chosen so N-1>L, a complete certificate therefore reaches each capacity 2,...,L in succession. This applies from the free exact start, including the possibility of zero anchor batches. The conclusion holds whether the certificate eventually takes a pure-S tail or elects more exact batches.

## 2. A single tree with pure-S feasibility

At capacities k=2+s, s=0,...,t, keep the cut between the left flank group and the middle group fixed. Peel the satellite groups 1 through s in order using one permanent cut each. All as-yet unpeeled satellites on a side are consecutive with the nearest flank. These partitions T_k are nested on original positions. The peel of the last satellite on one side separates it from the flank on that side. At k=L additionally split the remaining pair of heavy groups; thus every group occupies its own cell. Throughout this paragraph the fixed side assigned to the middle group may also be reversed consistently.

Here is a quantitative tolerance for verifying this one tree on the strictly ordered source. With h_min any uniform positive lower bound for H0, use a theta in (2) small enough that 2 A theta < epsilon h_min, and require

    (R(T_k)-H0)/A <= v_k+theta,         2 <= k <= L.                 (3)

Then R(T_k)-U_k <= 2 A theta < epsilon U_k at all these k. Moreover, R(T_L)-H0<=A theta<epsilon H0. From the actual T_L, split any remaining nonsingleton cell at each stage to N-1. Entropy concavity gives nonincreasing risk, always at most (1+epsilon)H0 <= (1+epsilon)U_k. T_2 is the single free feasible initial state and this history has M=J=0 and exactly N-3 genuine S. Small within-group perturbations preserving strict order are allowed in (2) and (3); T_L then has small within-group excess, which is why (3) is imposed also at L.

In the three-heavy scheme the ideal SSE for either central assignment at capacity 2+s equals v_(2+s)+o(1) as the satellite-radius separation T tends to infinity at fixed t. One can see the tree calculation directly: a retained group with raw weight c_i/r_i^2 and coordinate of magnitude r_i contributes c_i to its uncentered square sum, but O_t(1/T) to the first moment of its adjoining core cell. It contributes O_t(1/T^2) to its mass. Each original core cell retains mass at least 1. The core z tends to zero. The fitted sum-of-squares adjustment changes by o(1); both heavy assignments have limiting residual 1/2. Peeled satellites contribute zero. At L the unperturbed residual is zero. For the optimum, the accompanying structural proof also rules out configurations with the wrong set of peeled satellites or number of core cells. These finite-stage comparisons justify (2) and (3) once the entropy and equal-weight perturbations are sufficiently small. Specifically one fixes t and gamma and takes theta less than min(gamma/16, gamma h_min/(32 ln 2)), then chooses radii, the strict central bias, entropy scaling and within-group perturbation to meet the allowances for (2) and (3). A is the scale for raw SSE, including the weight normalization. For posteriors 1/2+lambda x, the leading entropy excess has A=2 lambda^2/V. On [1/4,3/4] one may take h_min=3/8. The parameter lambda may additionally ensure epsilon tends to zero as t increases. The tiny strict orientation gaps need to survive the entropy and positional perturbations; they need not exceed epsilon. At the exact L-anchor, U_L<=R(T_L)<=(1+epsilon)H0 also yields existence of a valid exact unit prefix followed by a pure-S tail from that actual exact state.

## 3. Every insertion choice pays for the complete family

At a left peel the old core cut p is before the middle heavy group. The new center cut q_1 is after that group, and the new satellite cut q_0 lies to the left of the left heavy group. The word is q_0<p<q_1, with every earlier satellite cut fixed. The actual chain has r=1. With birth at q_0 the unique old token moves to q_1, crossing the entire middle group. With birth at q_1 it moves to q_0, crossing the entire left heavy group. A right peel reverses the ordering and the roles of the sides. Even the best allowed birth consequently pays at least the smaller normalized mass of the middle and relevant flank. In the rational three-heavy design each has physical mass 1/V, preserved exactly by separating the posteriors within each group when forming the final ordered uniform source. The charge is measured on original indices, using the half-open interval (min(p,q),max(p,q)].

The strict orientations and unique target cut masks in the construction leave the same single chain in all t charged unit steps. In each unit batch the maximal marginal gain rule has just one chain to process. Each target is reached from the inherited exact state; the cost argument depends on the actual location of the token at that step and remains valid for every earlier assignment of its ancestry. The lower bound t/V follows by summing the actual charges in each individual complete certificate. In particular, substituting the larger insertion class on a longer chain cannot evade these r=1 events.

Each charged step is one E then one S. E prepares one merge buffer, commits the true merged cell, releases its two old objects, and reuses the same ordered token on resplit. Its service risks are old risk R, merged risk R-r(A_old)-r(B_old)+r(A_old union B_old), and the resplit risk with the two new cell risk terms instead of the merged term. Preparation serves the old partition; after merge commit and during old-object release and resplit preparation the merged partition serves; resplit commit serves the new partition. With K-1 initial cells, even the buffer fits in K resident cells. The final S also fits within K. Ordinary S serves its old then its refined partition. Initial risk is reported against U_2; the new stage's U_K is the denominator for the entering state and every subsequent service state, including the merge. All histories have one S per stage and N-3 in total; there is no extra transient threshold or J cap.

## 4. Conditional comparison considered on the upper-bound route

There is a useful sufficient condition for bounded physical cost of unit exact anchors. In a unit step the unique nontrivial surplus word, if present, is q_0<p_1<q_1<...<p_r<q_r. All exterior cuts are common. Take an ordered pairing of old cuts with all but one of the new cuts. If the omitted cut is q_j, the pairing cost equals actual D_j. If the omitted cut is strictly to the left of q_0, sliding the omission to q_0 fixes the affected common prefix and reduces the pairing cost by the distance from the omitted cut to q_0, normalized by N. This follows by summing the successive right shifts on the common prefix; they telescope. A deletion right of q_r works symmetrically. The same proof covers a singleton surplus word. Thus the physical minimum on this unit step is the minimum cost over all monotone pairings omitting one target.

For a chosen successive exact path and a fixed pure-S comparator, label the comparator's cuts by permanent tokens. At each k pair these to the exact cuts of that capacity by rank and denote their total physical distance by e_k. On the step k to k+1 match exact positions labelled by the same old comparator token and omit the exact position corresponding by rank to the newborn. The comparator itself keeps the old positions fixed, so the triangle inequality gives a monotone pairing of cost at most e_k+e_(k+1). The physical minimum is at most this value, even if this particular pairing would have moved a common cut; the preceding paragraph supplies the legal choice. The frozen geometric output is the same whichever legal pivot is chosen. Consequently if an admissible exact unit prefix runs from 2 to b>2 with a legal cost-zero tail, its paid cost can be bounded by e_2+2 sum_(k=3)^(b-1) e_k+e_b. A bound on risk discrepancies alone does not supply the required summability. In the construction above the locations of exact center seams alternate despite near-equal assignment risks and a single fixed pure-S tree. This conditional comparison does not alter the actual lower bound.

This manuscript contains only analytic estimates. Source access, checking exact optima and positive gaps, choosing coordinates and precision, refitting, routing, reporting and storage are separate costs.
