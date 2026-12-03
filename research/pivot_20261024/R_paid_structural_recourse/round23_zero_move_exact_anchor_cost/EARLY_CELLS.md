# R23 cells author — first actual development record

I read all five frozen R23 inputs and checked that live STOP was absent. No prior scientific manuscript or acceptance file was opened in this author session. Current author messages supplied the request for a quantitative heavy-leaf construction and the other authors' complementary light-atom transfer. This is an author development, not an independent review. No scientific source evaluation, scan, enumeration, simulation, training, external search, install, payment or upload has been executed.

## Construction currently under proof

Fix m=2^d with d>=3 heavy leaves of equal mass. Name all m-1 interleaf seams by the breadth-first internal nodes of the balanced ordered binary tree, breaking ties from left to right within a depth. Put rho=1/(16m) and assign gap g_r=rho^r to the seam of rank r. Start the ordered coordinates at x_1=1/3 and add these positive gap lengths between consecutive leaves. Each comparison posterior stays in [1/4,3/4]. The intended k-cell frontier cuts the first k-1 seams. It is nested through every k, so it provides a template for a full pure-split witness on a later strict source.

In one frontier cell all remaining seams have rank at least k, so its width is <=g_k/(1-rho). Entropy curvature <=16/3 and variance <=width^2/4 give total normalized excess <=(2/3)[g_k/(1-rho)]^2<g_k^2. At k=m its excess is zero. If a continuous mask of at most k cells differs from the frontier, it must omit some rank j<=k-1. The cell containing the two adjacent leaves of that seam has excess >=g_j^2/m by the grouped Jensen inequality and curvature >=4. This exceeds the frontier residual for every k<=m; consequently every frontier is the unique heavy continuous optimum.

Write u^0_k for these original heavy continuous minima and H^0 for heavy intrinsic entropy. Any (k-1)-cell mask omits one of the first k-1 seams, yielding u^0_(k-1)-H^0>=g_(k-1)^2/m. Therefore

    u^0_(k-1)+H^0-2u^0_k >= g_(k-1)^2/m - 2g_k^2
                                  >= g_(k-1)^2/(2m)
                                  >= sigma := g_(m-1)^2/(2m)>0.

Use g_m=rho^m only to express an upper residual even when no rank-m seam exists. The same missing-seam bound gives u^0_a-H^0>=2sigma for a<m. If original strict-source U_2,...,U_m and H0 are within sigma/16 of these scalar reference values, the gap U_(k-1)+H0-2U_k is at least 3sigma/4. Taking epsilon=sigma/8 works since U_k<=log 2<1. For any current anchor a<m and any b>=a+2, even b>m, the chord at a+1 is >=(U_a+H0)/2 and exceeds (1+epsilon)U_(a+1). No early finish below m is possible either, from U_a-H0>=2sigma-2sigma/16>epsilon H0. Thus all complete certificates must visit each unit anchor up to m. This proof only uses actual multiplicative chords; no choice among possible larger b is omitted.

## Why many frontier splits can cost actual mass

Every rank-r split on an interior frontier cell has two existing adjacent seam boundaries. As its report becomes a lower report on the left child and a higher report on the right child, its two adjacent Bernoulli assignment thresholds both move outward. Each seam boundary's old and new thresholds lie in its original empty interleaf gap: the neighbor cell on either side is a descendant of an immediate child of the node that created the seam. Its within-child width is at most rho*g_j/(1-rho) for seam rank j. Threshold tau(v,w) is the weighted mean of y over [v,w] with weight (-h)''(y), so it stays at least (3/8)(w-v) from both reports. Thus it lies strictly between the two leaves adjacent to the seam. There is room to place a light sentinel strictly between the two thresholds, avoiding every other frontier threshold. The lower author develops the true-source transfer providing exact threshold assignments, perturbation/small mass, and complete actual pure-S shadow.

When both external exact cuts move outward and no other old cut changes, the local word is Q P Q P Q. Each of the two permitted routes pays at least the number of heavy atoms in one child divided by the full original N. At depth ell every internal node contains 2^(-ell) heavy mass (in the heavy normalization); a child contains 2^(-ell-1). In breadth-first order all 2^ell-2 nonextreme nodes have both neighbors, independent of whether the neighbor was itself split earlier in this depth. The sum over ell=1,...,d-1 of (2^ell-2)2^(-ell-1) is (d-1)/2 minus a bounded term. This diverges. The physical lower bound requires the actual source transfer, all-unit forcing and exact cut-order proof. The mere heavy skeleton has a pure nested exact frontier of zero cost and does not by itself prove a negative endpoint.

## Remaining work at the time of first saving

I will write a full quantitative proof of the heavy skeleton and all-anchor forcing lemma, including threshold location and the interior-node count. Parent and lower author own the complementary true-source transfer and global assembly. No complete endpoint is asserted by this development alone. I will preserve these actual bytes unchanged; any later correction to a saved manuscript requires the actual preimage and an exact difference. This attempt is confined to R23.
