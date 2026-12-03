# R23 author theorem on simultaneous boundary probes

Author /root/r23_multiscale_lower. This is an author contribution to P09-R23-ZERO-MOVE-EXACT-ANCHOR-COST. It proves the transfer from the finite heavy skeleton to one actual strictly ordered equal-mass source. The skeleton curvature and the global anchor/cost sum are joined to this result in the main manuscript. All costs below concern the original positions of the atoms.

## 1. Input and conclusion of the transfer

Fix m distinct leaf levels y_1<...<y_m in a compact interval I=[a,b] inside (0,1). Give each heavy leaf equal scalar weight. Assume that for k=2,...,m the minimum unnormalized TOTAL risk among continuous at-most-k heavy partitions has a unique mask B_k with exactly k cells. Assume the masks are nested, with one heavy cell split from k to k+1. These are properties of the constructed heavy skeleton in the companion proof; they are not assumptions on the whole source domain in the frozen question.

Write f(B)=sum_C |C| h(mean_C) on the m heavy levels, u_k=f(B_k)/m and h_b=(1/m)sum_i h(y_i). The transfer constructs one strict original source by direct atom counts. Each leaf is represented by a designed run of n distinct original atoms near y_i, and there are s additional distinct original probe atoms at gap positions. The common n can be taken arbitrarily large subject to finite lower bounds below. N=mn+s and all actual original masses are 1/N. The temporary tied-level list is only an analytic comparison with exactly these same N indices.

For each split of a heavy cell with both external neighbor cells present, insert one probe near each external seam, at values specified below. Each such split then has the following simultaneous properties on this one source.

1. At every k=2,...,m, the exact continuous k-cell mask is unique. Its heavy allocation is B_k, and every probe in each active seam gap has the assignment specified by the heavy reports' affine threshold.
2. At the selected interior split, both incident old cuts move outward, each by one or more actual positions, and other old cuts remain fixed. A new cut appears between the two child heavy groups.
3. Every prescribed scalar tolerance can be met simultaneously for all U_k with k<=m and H0 relative to their heavy values. A single fixed-seam shadow of the heavy tree has arbitrarily small risk deviation from the original U_k at every k<=m. Its m-cell output can also be made arbitrarily close to original intrinsic H0.

These claims hold for every finite skeleton size before taking a family limit. A common rate uniform in m for n and the perturbation is unnecessary: both are part of the explicitly specified finite source at that depth.

## 2. Thresholds are inside the physical gap

For a report u, let ell_u(z)=-z log u-(1-z)log(1-u). If u<w, ell_u-ell_w is strictly increasing in z. Its unique root tau(u,w) lies strictly between u and w because each endpoint strictly prefers reporting itself. This threshold strictly increases in each report with the other fixed. For instance, at a root the z derivative is logit(w)-logit(u)>0. The u derivative of ell_u(z)-ell_w(z) is (u-z)/[u(1-u)]<0 there, and the w derivative is -(w-z)/[w(1-w)]<0 there. Implicit differentiation gives both strict monotonicities.

Consider any active seam of B_k between heavy leaf indices i and i+1. Write u<w for its two contiguous cell means. The last left leaf y_i strictly prefers u to w. Otherwise move this entire leaf into the right cell while holding the two old reports fixed. The cross-entropy sum does not increase. Refitting the right cell strictly improves it because y_i<w, so its new mean differs from w, the previous report. The comparison remains continuous, and a left cell made empty may be omitted in the at-most-k problem. Refitting gives a contradiction to optimality. The first right leaf similarly strictly prefers w to u, because y_(i+1)>u. Thus

    y_i < tau(u,w) < y_(i+1).

This argument also works if a seam cell is a single leaf. The threshold localization follows from the actual finite heavy partition optimum, independently of geometric width estimates.

Suppose the step from k to k+1 splits an interior heavy cell whose old report is c. The two child reports satisfy c_L<c<c_R. Let l<c<r be, respectively, the left neighbor report, the old cell report, and the right neighbor report. The neighbors remain unchanged in the heavy skeleton. At the left seam the threshold goes from tau(l,c) down to tau(l,c_L). At the right seam it goes from tau(c,r) up to tau(c_R,r). Both old and new thresholds in each pair lie in the same physical interleaf gap, by the preceding argument. The two open swept intervals consequently have positive lengths and lie inside their designated physical gaps.

## 3. Simultaneous placement with finite strict margins

Form the finite set T of every threshold at every active heavy seam at every k=2,...,m. For each interior split, choose one value in each of its two open swept intervals. Choose these finitely many values successively, avoiding every element of T, every previously chosen probe and all heavy leaf values. Each choice is possible because an open interval minus finitely many points is nonempty. For a deterministic specification, fix an ordering of the splits and sides, remove the finite forbidden values from the current open interval, and select the midpoint of the leftmost remaining component. This rule requires no executed search or scientific evaluation.

All s chosen probe values are distinct, lie in the appropriate leaf gaps, and avoid threshold ties at every capacity. More than one probe may occupy the same interleaf gap. At an active seam, ideal limiting membership for each probe in that gap assigns it left when its value is below the current tau and right when above. This is a monotone assignment because ell_u-ell_w is increasing. A probe in an inactive interleaf gap necessarily stays in the heavy cell containing both adjoining leaf levels.

For each active seam/probe combination in its own gap, take the absolute difference of its two heavy-report cross entropies. The minimum gamma over all these finitely many comparisons is positive. If this collection is empty, use gamma=1; the comparison is then vacuous. These definitions are scalar existence formulas, without parameter scans or executed enumeration.

At a designated left incident seam, at least its specifically inserted probe belongs to the left side before the split and to the right side after the threshold drops. No probe moves the opposite way there. At the right incident seam, at least its inserted probe goes from right to left as the threshold rises, and no probe moves from left to right. All other previously active seams retain the same pair of heavy reports, so every one of their limiting probe assignments is unchanged. This statement simultaneously allows additional probes to move at an incident seam and allows the same probe to change sides at several distinct capacities.

## 4. Exact assignment on the finite comparison list

For each heavy leaf, directly specify n original equal-mass positions; interleave the s probe positions by their chosen order. At this comparison step each heavy run has value y_i on all its n positions. Each probe has its chosen distinct value. The final original source will be strictly ordered. All scalar sums in this section are unnormalized unless an explicit division by N appears.

Let G be the minimum, over k=2,...,m and every other continuous at-most-k partition of the m leaf indices, of f(P)-f(B_k). The assumed uniqueness and finite leaf set give G>0. Put

    B=max{-log a,-log(1-b)},       L=1/[a(1-b)].

For any reports and posterior values in I, 0<=ell_u(z)<=B and |partial_u ell_u(z)|<=L. Take an integer n with

    nG > sB,        2Ls/n < gamma.                         (1)

It may satisfy any further finite lower bounds required by the overall risk tolerance.

First exclude a cut inside a tied heavy run in every continuous at-most-k comparison optimum. If two adjacent cells share copies of a level v, keep their non-v parts fixed and vary the allocation of their shared v copies. A side with A non-v atoms and sum T has entropy perspective (A+t)h((T+tv)/(A+t)) and second derivative

    h''((T+tv)/(A+t)) (Av-T)^2/(A+t)^3.

It is strictly negative when this side contains non-v values, since contiguity puts all such values on the same side of v. A pure-v side is linear, including zero mass at an endpoint. If either side is nonpure, strict concavity makes some integer endpoint allocation strictly better than the current interior allocation, allowing a cell to be dropped if it empties. If both sides are pure, merge them with the same scalar risk; at most k-1 cells remain but at least m distinct values are present. Some mixed cell can be strictly improved by splitting at a distinct-level seam. This proves the exclusion for every optimum simultaneously. Fewer than k cells are likewise suboptimal whenever k<=m, because a mixed cell can be split.

Remove all probe atoms from such an optimal seam partition and omit any emptied cells. Its heavy part induces an at-most-k contiguous leaf partition P. The full unnormalized entropy risk is at least n f(P). This follows by evaluating the heavy atoms at the full reports and then refitting the heavy reports, and noting that the discarded probe cross entropies are nonnegative. Conversely, any contiguous allocation of probes at seams of B_k has unnormalized risk at most n f(B_k)+sB, by using the heavy reports as competitors before refitting. From (1), a wrong heavy partition cannot be optimal. The heavy allocation must equal B_k. Because B_k uses exactly k cells, every full cell contains heavy atoms and there is no probe-only cell.

For any full partition having that heavy allocation, the fitted report in each cell differs from its designated heavy report by at most s/n. Indeed there are at least n heavy atoms in that cell, and all posteriors lie in (0,1). For each probe in an active seam, the change in its left-versus-right cross-entropy difference after fitting these candidate reports is at most 2Ls/n. By (1) it therefore strictly prefers the same neighbor as in the limiting heavy assignment. The sign control holds for every candidate allocation, not merely for a selected solution.

If any probe in an optimum were assigned to its nonpreferred side, reassign all probes at the active seams according to their limiting preference, with the old fitted reports held fixed. The new partition is continuous because the assignments at each seam increase monotonically with probe position. Every moved probe strictly improves its fixed-report loss, all heavy assignments stay put, and refitting the new reports can only decrease the sum. This contradicts optimality. All active-gap probes therefore have their unique designated assignments. Inactive-gap probes already have forced assignments. This proves a unique full continuous mask at every k=2,...,m.

Let v_k denote these normalized comparison minima. Only continuous comparison minima are needed in this step. The original actual benchmarks will be identified using the accepted strict-source continuous representative theorem.

## 5. Strict original source and arbitrary prescribed error tolerance

For this fixed n there is a strictly positive normalized comparison gap g_n from every unique comparison mask to every different continuous exact-k mask, minimizing over k=2,...,m. The sets of masks are finite. In the nondegenerate constructed families there are competitors; an empty minimization at a trivial capacity can simply be omitted.

Keep all probes fixed and replace the jth position of each tied heavy run i by

    y_i+eta j/(n+1),   j=1,...,n.

Let d_0 be the minimum gap between consecutive distinct values of the comparison list, including probes. Let I^+=[a/2,(1+b)/2] and set H=max{1, sup_(z in I^+) |h'(z)|}. Choose

    0 < eta < min{d_0/3, (1-b)/4, g_n/(4H)}.             (2)

Any additional desired upper bound on eta may be imposed. For example half the displayed minimum together with all additional positive bounds fixes the choice. The N=(mn+s) actual posteriors are strictly increasing, remain in I^+, and are given equal original mass 1/N. This prescription does not alter original masses or replace a physically defined unequal atom by copies.

For every fixed partition, including a noncontinuous one, every cell mean changes by at most eta compared with the corresponding same-index comparison partition. Hence its normalized TOTAL risk changes by at most H eta. The gap of any competing continuous exact-k mask decreases by at most 2H eta<g_n/2. This retains all unique masks proved in §4 at every k=2,...,m on the strictly ordered source. The accepted strict-source representation theorem identifies their minima with original unrestricted at-most-k U_k. There is no substitution of a compressed-source benchmark in any submitted risk or denominator.

To state the error budget explicitly, put alpha=mn/N. For all k<=m in our range,

    alpha u_k <= v_k <= alpha u_k + sB/N,
    |U_k-v_k| <= H eta.

The actual intrinsic entropy H0 differs from alpha h_b by at most sB/N+H eta. Since u_k,h_b<=B and 1-alpha=s/N, it follows that simultaneously

    |U_k-u_k| <= sB/N+H eta,
    |H0-h_b| <= sB/N+H eta.                            (3)

For example the lower side U_k>=alpha u_k-H eta is at least u_k-sB/N-H eta, and the upper side U_k<=alpha u_k+sB/N+H eta is at most u_k+sB/N+H eta. Thus no factor depending on the number of capacities multiplies this error.

Fix any one seam-cut position per heavy interleaf gap between the last heavy atom on its left and the first heavy atom on its right; the cut just after the last left heavy position is always available. The m-1 gap choices are disjoint and ordered. Let T_k be the original-index partition retaining precisely these fixed positions at the seams of B_k. Because the skeleton is nested, all T_k belong to one genuinely nested sequence. In the comparison list T_k has normalized risk at most alpha u_k+sB/N, by using the unperturbed heavy reports before refitting. On the actual source,

    R(T_k)-U_k <= sB/N+2H eta       (2<=k<=m),
    R(T_m)-H0  <= sB/N+2H eta.                          (4)

For the second inequality use u_m=h_b and H0>=alpha h_b-H eta from the pointwise lower bound on the comparison intrinsic entropy. The same argument gives U_m-H0<=sB/N+2H eta.

For any fixed positive requested tolerance delta, first increase n in (1) until sB/N<delta/2, and then decrease eta in (2) until 2H eta<delta/2. The positive g_n in (2) is taken after n is fixed, so there is no circular dependence between n and the target tolerance. Equations (3) and (4) then all hold with strict error less than delta. A constant h_*=min_(z in I^+)h(z)>0 supplies H0>=h_*. If delta<=epsilon h_*, the one free T_2 and every T_k through m meet their original multiplicative quality requirements. After T_m, genuine splits of nonsingleton cells down to N-1 preserve quality because risk does not increase and U_k>=H0. This shows explicitly why the same strict source can satisfy both the required value-gap margins (by (3)) and the complete pure-S premise (by (4)). The main proof makes the concrete choice for the particular skeleton.

## 6. Consequence for each designated stage and actual charges

At a fully interior parent split let its two old bounding cuts be p_L,p_R. The unique new cuts at those external leaf gaps are q_L<p_L and q_R>p_R by the outward probe switches of §3. The split introduces exactly one q_M inside the old heavy block. All other cuts stay fixed, by the unchanged limiting assignments at their seams and by actual mask preservation. Hence the changed word in this single unit stage is

    q_L < p_L < q_M < p_R < q_R.

The targets are unique exact continuous masks. The two extreme R22 directions are the only certificate routes for this chain; there is just one chain and no current-gain order choice. The left direction includes the movement p_R to q_M, crossing every original heavy atom of the right heavy child. The right direction includes p_L to q_M, crossing every original heavy atom of the left child. With n indivisible heavy atoms per leaf, even the cheaper actual direction costs at least

    (n/N) min{number of leaves in left child,
               number of leaves in right child}.          (5)

This argument bounds the true charged original mass in both routes. It does not infer a physical lower bound from a span estimate. It also handles any additional switches by other probes within the two incident gaps, since all heavy positions of each child remain strictly between the cuts used for its displacement.

When unit anchor transitions through the skeleton are forced by the independent original multiplicative chord and early-finish barriers, (5) applies to all certificates on that same source. Summing over fully interior balanced nodes repeatedly charges positive fractions of the same leaf masses at different depths. This is the role of this transfer lemma in the complete negative construction. The accepted batch implementation supplies real adjacent E, buffer and original new-stage U_K reports, with permanent ordered tokens, exactly one S per stage and every repeated crossing paid. The pure-S comparator uses only its fixed seam tokens and later insertions. No physical route accepts an intermediate comparison partition for free.

## 7. Provenance and costs

I read the five frozen R23 files in full and checked live STOP absent before work and each author-file write. I opened no prior scientific manuscript. Existing R20/R22 compatibility, exact continuous representation and physical protocol are inherited in their accepted scopes. No old result received a second scientific review. This manuscript is an author contribution; only the separate reviewer can supply the formal verdict.

EARLY_LOWER.md is the unchanged actual early development, 5757 bytes and SHA256 47fac7fd4a11cacda30f5f5833f9ba7ff0edf156c44ceb252c00d20998fb3776. Its bytes were reported for archival before this polished manuscript was written. No earlier unsaved file has been reconstructed. No revisions were made to either first-written manuscript here.

Scientific source-instance/candidate numerical evaluations, executed enumeration, parameter scans, simulations, training, external search, installation, payment and upload are all zero. The finite minima and threshold choices above are analytic definitions. Discovering exact optima and their gaps, checking candidates and rejections, representing the perturbations, refitting and reporting risks, computing routes, storing logs/tokens and executing routing writes are separate costs. No algorithmic efficiency, finite universal precision or neural-training guarantee follows.
