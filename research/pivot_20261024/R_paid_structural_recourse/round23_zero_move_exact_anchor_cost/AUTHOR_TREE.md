# R23 tree author. A single complete pure-S witness for a heavy hierarchy with light gap atoms

The task is P09-R23-ZERO-MOVE-EXACT-ANCHOR-COST. This appendix proves the comparator construction and a uniform transfer of the original optimum curve used in the multiscale lower construction. The assumptions about the finite heavy hierarchy are interface hypotheses of the lemmas below. Their realization and the physical lower bound over all C certificates require the other parts of the R23 proof.

## 1. Finite skeleton, original source and a single lifted tree

Fix an integer m>=3, m strictly ordered interior numbers z_1<...<z_m, and equal mathematical weights 1/m. Let h be natural-log binary entropy. Write

    H_H=(1/m) sum_j h(z_j)>0,
    V_k=min R_H(P), over all deterministic at-most-k partitions of the m levels.

Suppose there are exact continuous k-cell optima A_k for V_k at every k=2,...,m with A_k's cuts contained in A_(k+1)'s cuts. This is a hypothesis on one nested sequence. It is sufficient that the selected sequence exists, without a uniqueness assumption here.

The actual source has n original uniform positions in the run near each z_j, hence mn heavy positions, and L additional original uniform light positions in the intervening gaps. Light counts can differ by gap. Let N=mn+L, w=mn/N and lambda=L/N. The actual posterior of every heavy position in run j differs from z_j by at most delta<=1/2. The final list consists of strictly increasing interior values and every position has mass 1/N. Choose n large enough that m<=N-1. These are direct specifications of a finite uniform list. The skeleton is a risk comparison. Its atoms or weights are not moved or replicated in any history.

For every gap between run j and run j+1 fix the actual integer cut immediately after the last original position in run j, before that gap's light positions. Lift every cut of every A_k by this one fixed rule. Denote the resulting actual partition by T_k. Restriction to the heavy positions gives the A_k block membership for every copy in every run. Each actual cell has a nonempty heavy run. Gap lights are in actual cells from the start, regardless of what an exact optimum on the full source would do with them.

A new seam in the skeleton lies inside exactly one current actual cell. Both heavy children remain nonempty. Therefore T_(k+1) follows T_k by one real S, preserving every preceding boundary token. The construction starts with the one free T_2. We next prove that every submitted state is qualified and that the same history can continue through N-1.

## 2. Perturbation and unrestricted lower comparison

For |x-y|<=delta<=1/2,

    |h(x)-h(y)|<=h(delta).                                (1)

Indeed for a fixed step t in [0,delta], h(x+t)-h(x) decreases with x by concavity, with endpoint values h(t) and -h(t) by symmetry. Use h(t)<=h(delta). Thus changing all heavy coordinates by at most delta changes the normalized risk of *any fixed partition* of the heavy positions by at most h(delta), since every cell mean moves by at most delta. The normalized heavy intrinsic entropy also changes by at most h(delta).

On the comparison list of mn positions at the tied values z_j with n copies each, the original unrestricted at-most-k minimum equals V_k. Lifting an m-level competitor gives one inequality. For the opposite inequality take any partition of the mn positions, possibly noncontinuous and splitting multiple copies of a level. With its reports fixed, Bernoulli cross entropy is affine in each posterior. Assign all copies of each z_j to one least-cost report among the current reports and refit all nonempty reports to their new cell means. These two scalar minimizations can only decrease risk and use at most k reports. The resulting deterministic level assignment, with weight 1/m per level, is a competitor in V_k. Hence every initial comparison partition has risk at least V_k. This argument does not assert that physical reassignments or refits are free.

In particular, if an arbitrary actual at-most-k partition P is restricted to just its heavy positions and any empty cells are dropped, its normalized true heavy risk obeys

    R_H,actual(P restricted)>=V_k-h(delta).              (2)

This applies also to noncontinuous P and to masks cutting through heavy runs. For the actual shadow T_k the corresponding *upper* bound is V_k+h(delta), from the very same lifted mask and (1).

## 3. Heavy/light mixture and uniform shadow regret

Represent the source by one uniformly chosen original index and a Bernoulli outcome Y sampled conditionally at that index's true posterior. This is a mathematical identity for entropy, with no sampling or numerical experiment executed. Let Z denote heavy or light type and C the cell of the chosen index under any fixed deterministic partition. The true TOTAL risk satisfies

    R(P)=H(Y|C),
    H(Y|C,Z)<=R(P)<=H(Y|C,Z)+H(Z|C)
                                <=H(Y|C,Z)+h(lambda).    (3)

The first inequalities follow from the entropy chain rule applied to (Y,Z) given C. The heavy term in H(Y|C,Z) is w times the true heavy conditional risk. The light term is at least lambda H_L and at most lambda log 2, where H_L is the intrinsic entropy averaged over the actual light positions. When L=0 take all lambda-multiplied light terms as zero. Combining (1)–(3) yields, simultaneously for k=2,...,m,

    U_k>=w(V_k-h(delta))+lambda H_L,
    R(T_k)<=w(V_k+h(delta))+lambda log 2+h(lambda).      (4)

The first bound holds for the original unrestricted deterministic at-most-k objective U_k. The second bound belongs to the fixed single shadow history from §1. Thus all its submitted states obey

    R(T_k)-U_k<=E,
    E=2w h(delta)+lambda log 2+h(lambda).                (5)

Let H0 be the actual intrinsic entropy and f_k=U_k-H0, f^H_k=V_k-H_H. From

    |H0-[w H_H+lambda H_L]|<=w h(delta)

and U_k<=R(T_k), (4) gives the additional bounds

    w f^H_k-2w h(delta)<= f_k <= w f^H_k+E.             (6)

These are original full-source value inequalities. They also control the shadow's own risk at capacity m. Indeed V_m=H_H by exact pure level cells; using the second half of (4) at m and the lower bound on H0 gives

    0<=U_m-H0<=R(T_m)-H0<=E.                            (7)

This last upper bound on the actual shadow matters: a small U_m-H0 alone would not certify completing the actual T_m by pure S.

## 4. Simultaneous parameter choice and physical finish

Fix the finite skeleton, all L lights and an accuracy 0<epsilon<=1/2 selected for this skeleton. The number L can depend on m and on the skeleton. As n grows, lambda tends to zero. Choose n so that w>=1/2, m<=N-1 and

    lambda log 2+h(lambda)<epsilon H_H/8.

After picking n, choose delta positive so small that h(delta)<=H_H/2 and 2h(delta)<epsilon H_H/8. Any finite collection of further strictly positive upper bounds on delta, for instance to preserve complete-source comparison-mask gaps or strict ordering, can be met at the same time. Additional smallness requirements on lambda or lower bounds on n can also be met before delta is chosen. These are analytic existence choices for each finite m. They use no m-uniform bound below on H_H.

Now H0>=w(H_H-h(delta))>=H_H/4 and E<epsilon H_H/4<=epsilon H0. Since U_k>=H0, (5) proves R(T_k)<=(1+epsilon)U_k at every k=2,...,m, in particular at the one free T_2. Equation (7) gives R(T_m)<=(1+epsilon)H0. From this very same actual partition split any nonsingleton cell at an interior original gap once per stage until N-1 cells are reached. Concavity of h makes risk decrease under each split, so all these later outputs have R<=(1+epsilon)H0<=(1+epsilon)U_k. This supplies a complete same-source pure-S history. Its actual M=0, so mu_F=0 by nonnegativity.

In that history each S creates exactly one fresh permanent boundary token in a current cell. Prior tokens survive in order. It has m-2 splits to reach T_m and N-1-m later splits, giving N-3 in all. With q=K-1 cells at the start of a stage the S needs only the additional resident object for the split, giving W<=K within the allowed K+1. It serves its old state before commit and its refined state after commit. Initial reporting uses U2 and later entry, service and output reports use the original new-stage U_K. No E is performed and there is no merge-buffer service state on this particular comparator.

## 5. Transfer of original multiplicative chord obstruction

If the heavy construction has positive gaps

    g_k=f^H_k-2 f^H_(k+1)>0,   2<=k<=m-1,

then (6) proves for the full actual source

    G_k=U_k+H0-2U_(k+1)=f_k-2f_(k+1)
       >=w g_k-6w h(delta)-2[lambda log 2+h(lambda)].   (8)

For example, with g_min the positive minimum of the finite nonempty list above, choose w>=1/2 and the error terms in (8) strictly less than g_min/4. This can be done along with §4. Then G_k>g_min/4. Choosing epsilon below g_min/(8 log 2) at the skeleton stage ensures G_k/2>epsilon U_(k+1) for every such k. A smaller positive epsilon still allows the shadow construction because n and delta are selected later.

For every b>=k+2, without any upper restriction on b other than N-1, original U_k>=U_b>=H0 gives

    L_(k,b)(k+1)
        =U_k-(U_k-U_b)/(b-k)
        >=(U_k+H0)/2
        =U_(k+1)+G_k/2
        >(1+epsilon)U_(k+1).                            (9)

Thus no longer chord can skip that next anchor from k. An early ending at k also fails, since U_k-H0=f_k>=G_k>epsilon H0. Induction from 2 forces the unit anchors through m. This is a direct test of the frozen original multiplicative inequality, rather than a stronger ad hoc auxiliary restriction. Once the participating heavy and light exact geometry has been proved separately, these mandatory anchors allow its true physical charges to be summed over a single arbitrary complete C certificate.

Equations (8)–(9) are a general sufficient transfer mechanism. They do not force movement when the light optimum memberships do not change. To prove divergence one additionally has to certify the relevant changing cuts in every actual exact optimum and a positive mandatory fee under both extreme directions. That distinct source and movement argument belongs to the overall proof.

## 6. Provenance and costs

This author fully read the five frozen R23 inputs and checked live STOP absent before both writes. No prior scientific file was opened in this R23 author session. The inherited context contains earlier accepted results; they have not been re-reviewed here. The author contributes the actual comparator lifting and value stability above and has not performed independent formal review.

EARLY_TREE.md is the immutable first saved development (4927 bytes, SHA256 500ecd1f1ab09b1459511cbc49325ade012074fecf308b7cc82a4605f49a3db4). It records the unsuccessful direct-conversion direction and the initial shadow argument. No earlier unsaved bytes are reconstructed. This author manuscript is its actual first write and is to be archived before any necessary change.

All scientific source-instance and candidate numerical evaluations, executed enumeration, scans, sampling, simulation, training, external search, installation, payment and uploads are zero. Proofs involving finite exact competitors or positive gaps are mathematical existence arguments. Source access, reports, affine assignments, comparisons and rejected candidates, precision, route selection, refitting, token records, logs, storage and routing overhead remain separate costs. This finite partition argument entails no empirical neural-network quality, size, precision or total cost guarantee.
