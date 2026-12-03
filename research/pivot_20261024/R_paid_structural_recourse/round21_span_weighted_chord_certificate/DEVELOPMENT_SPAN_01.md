# R21 actual early development: explicit stability and a cheap exact-anchor span certificate

Author /root/r21_span_amortization. This is an author derivation, not a formal review. It records the first saved development of this route. No universal positive bound or genuine negative family is claimed.

## Scope and source provenance

The five frozen R21 files QUESTION.md, OPERATION_PROTOCOL.md, QUALITY_ADDENDUM.md, DISPATCH.json and DISPATCH_MESSAGE.md were read in full. The only prior scientific file actually read by this author is ../round20_uniform_full_quarter_power/AUTHOR_REAL_SOURCE_LOWER.md, read completely in bounded parts after an initially truncated read. Its plateau and approximate seam-history construction motivated the question below. No other prior scientific file or formal report was opened by this author. Parent messages supplied the accepted R20 batch lemma and the suggestion to force all exact optima onto seams by a comparison gap.

The R21 issue is stronger than the old approximate history: every endpoint used here must be an exact original optimum, and the charged object is the sum of the actual R20 chain spans, not merely a bound on actual E mass. I first considered a finite minimum gap over all non-seam partitions. The following direct analytic estimate removes the need for an implicit minimum.

## Explicit comparison gap

Let a sorted comparison list of N equally weighted atoms have m distinct values, with minimum distinct-value separation Delta>0. Let 2<=k<=m. For every continuous partition P with exactly k nonempty cells and at least one cut inside a repeated-value cluster,

    R0(P) >= U0_k + 2 Delta^2/N^4.                 (D1)

Here U0_k is the unrestricted at-most-k comparison optimum. All entropies use natural logarithms.

Choose such an interior cut. Its adjacent cells have the form A0 together with t copies of x, and n-t copies of x together with B0, where 1<=t<=n-1 is integral, all coordinates in A0 are <x, and all in B0 are >x. Only these two cells vary; their external cuts stay fixed. Set F(t) equal to their unnormalized entropy risk.

If A0 has a>=1 atoms with sum S, its contribution has second derivative

    h''((S+t x)/(a+t)) (a x-S)^2/(a+t)^3
    <= -4 Delta^2/N^3.

The corresponding formula for a nonempty B0 has the same bound. A pure-x cell contributes a linear function of its count, extended continuously to count zero. Thus if either A0 or B0 is nonempty, F''<=-lambda with lambda=4 Delta^2/N^3. Strong concavity gives

    F(t) >= ((n-t)/n)F(0)+(t/n)F(n)
            +(lambda/2)t(n-t)
         >= min(F(0),F(n)) + 2 Delta^2/N^3.

Either endpoint is a valid continuous partition with at most k cells after an empty cell is dropped. Dividing by N proves (D1).

If both A0 and B0 are empty, the two cells are pure copies of x. Merge them at zero risk. With at most k-1<m cells and m distinct levels, another cell contains distinct values. Split that cell at a seam between distinct levels. If its two parts have counts a,b and means u<v, then v-u>=Delta and the unnormalized decrease, using h''<=-4, is at least

    2ab/(a+b) (v-u)^2 >= Delta^2.

After division by N this is >=2 Delta^2/N^4. The competitor has at most k cells. This proves (D1) in every case. In particular every exact continuous comparison optimum at counts 2,...,m is a seam partition. This is a proof over arbitrary symbolic partitions, not an executed enumeration.

## A strict original uniform source with stable exact seams

Fix m>=8 and 0<epsilon<=1/2, put J=m+2, and define

    x_j=2^(-2^j), n_j=2^(2^j-j), j=3,...,J;
    N=sum_j n_j;
    Delta=x_(J-1)-x_J;
    gamma=Delta^2/N^4;
    eta=min{epsilon/2^J, Delta^2/(N^3 2^J)};
    z_(j,l)=x_j(1+eta l/(n_j+1)), 1<=l<=n_j.

The original source consists directly of these N distinct atoms with mass 1/N, ordered by decreasing j then increasing l. All are interior and lie below 1/2. Since x_(j+1)=x_j^2 and x-x^2 increases on (0,1/2), Delta is the minimum distinct-level gap of the repeated comparison list y_(j,l)=x_j. This comparison is solely an analytic device. No actual source is replaced or atom collapsed.

For every deterministic partition P, continuous or not, all old and new cell means lie in [x_J,(17/16)x_3] subset (0,1/2), where 0<h'<=L=2^J log 2. Hence

    0<=R(P)-R0(P)<=delta,
    delta=(eta L/N)sum_(j=3)^J 2^(-j)
         < min{epsilon log2/(4N), gamma log2/4}
         < min{epsilon H0, gamma/4}.                (D2)

The entropy lower bound used here is H0>=m log2/N, valid termwise on these same original atoms.

The unrestricted comparison optimum has a continuous whole-cluster representative at every count 2<=k<=m: assign identical levels to a single minimizing affine cross-entropy report in the ordered lower envelope, refit, and if fewer than k cells remain split a mixed cell strictly. Evaluate this comparison optimizer on z. Thus

    U0_k <= U_k <= U0_k+delta.

Any actual exact continuous k-cell partition with a non-seam cut would have R(P)>=R0(P)>=U0_k+2gamma>U_k by (D1)-(D2), a contradiction. Therefore ALL exact continuous original optima at capacities 2,...,m have only cluster seams, including every permitted initial P2 and every exact target allowed by the max-overlap rule.

## Actual R21 span accounting

Choose unit anchors 2,3,...,m. Unit chords have no interior integer and automatically satisfy the original multiplicative chord test. Each stage uses an actual max-common-cut exact target for its inherited current exact partition, the accepted every-QQ R20 decomposition, maximum CURRENT gain order, the cheaper actual direction, permanent tokens, then its one S. These rules are not relaxed.

All old and target cuts are seams. The first cluster in original atom order is j=J, of size n_J, so all seam cut indices are >=n_J. The actual chain spans in a batch are disjoint and contained in [n_J,N]. Consequently, with beta_rest=(N-n_J)/N,

    Lambda_batch <= beta_rest/2;
    Lambda_full <= (m-2)beta_rest/2
                <= (m-2)(m-1)2^(-2^(m+1)).         (D3)

The sum over m-2 batches counts every repeated span. This is a direct bound on the frozen Lambda, not an inference from M<=Lambda. All maximum-overlap target choices, greatest-current-gain ties and equal-cost route ties along these unit anchors obey the bound.

At m cells the seam partition separates all clusters, has comparison risk H0^0 and actual exact risk U_m<=H0^0+delta<=(1+epsilon)H0. Only here do we take the allowed pure-S ending to N-1. Total S=(m-2)+(N-1-m)=N-3. The actual P2 and every attained endpoint are inherited, with no free forest cut or teleportation. Accepted R20 transitions supply the unchanged physical buffer lifecycle and actual merged/resplit reporting. Thus (D3) is a full certificate bound.

The previous plateau proof uses only z_(j,l) in [x_j,(17/16)x_j], so it survives the smaller eta: (U_k-H0)/H0>=1/32 for 2<=k<=floor(m/4). This family therefore has a persistent relative value plateau but exact-anchor certificate span tending to zero. For every epsilon_m down to zero, epsilon_m^(1/4) inf_certificate Lambda also tends to zero.

## Remaining gap and resource record

This resolves the exactness concern for this family only. It neither proves Lambda<=C epsilon^(-1/4) for every uniform source nor supplies a family with divergent infimum over all certificates. A scalar relative-risk envelope still fails on this family, while its spatial confinement makes the weighted certificate cheap. A universal proof needs a joint chord-and-span argument on one inherited exact history. No such argument is proved here.

Scientific numerical/source-instance/candidate evaluations, executed enumeration, parameter scans, simulation, training, external search, installation, payment and upload are all zero. Exact optimum selection here is existential; precision, reading, selection/refitting/reporting, token records and storage/routing costs remain separate. No efficient algorithm or neural-training gain is claimed.

The live STOP path was absent at intake and immediately before this write. This is the actual first saved development file; its bytes are to be preserved before any revision.
