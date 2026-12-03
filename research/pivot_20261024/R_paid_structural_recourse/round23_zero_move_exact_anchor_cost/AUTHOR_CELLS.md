# R23 cells author — the ordered heavy leaves and forced unit anchors

For each depth d>=3, the construction below gives a nested unique exact frontier on m=2^d ordered equal-mass leaves. Its original risk values force all anchors 2 through m on every sufficiently close transferred source. At every interior-node split, both adjacent entropy decision thresholds change strictly within the gaps between adjacent heavy leaves. These three facts make it possible to put light atoms into those gaps and recover a large mandatory physical charge over many levels.

This appendix proves the heavy-leaf statements, an explicit perturbative anchor criterion, and the physical count once the light-atom construction realizes the specified masks. The actual simultaneous assignment of the lights, strict-source perturbation and complete pure-S witness are supplied by the other author contributions and assembled in the central proof.

## 1. Heavy coordinates

The m heavy leaves are ordered 1 through m. The root of the balanced binary tree on these leaves is the interval [1,m]. Recursively split each nonsingleton interval into equal left and right consecutive halves. Each internal node has one seam between its two children. Each of the m-1 seams between successive leaves occurs once, because it is the midpoint seam of the least tree interval containing those two leaves.

Give the nodes ranks 1,...,m-1 in breadth-first order, left to right at each depth. Set

    rho = 1/(16m),     g_j = rho^j,       1<=j<=m.

Use g_m only for comparisons. There are m-1 actual seam ranks. For the seam between positions i and i+1 let r(i) be its rank. Put

    x_1=1/3,       x_(i+1)=x_i+g_(r(i)).

The sum of all gaps is <=rho/(1-rho)<1/6. Consequently these are strictly ordered points in [1/3,1/2), each in [1/4,3/4]. The heavy reference assigns each leaf mass 1/m. Let H^0=(1/m)sum_i h(x_i), where h is the natural-log binary entropy. For a partition T write R^0(T) for its normalized TOTAL entropy risk. Let u_k denote the minimum R^0 over continuous at-most-k partitions on this reference. The accepted exact continuous representation identifies this value with its unrestricted at-most-k optimum. The actual transferred source always has its own original H0 and unrestricted U_k.

For 1<=k<=m let T_k cut the first k-1 seams. Its cells are disjoint tree intervals. For k<m it progresses to T_(k+1) by splitting the node of rank k. This node is a current cell because every proper ancestor has earlier rank and every descendant has later rank. Each T_k therefore has exactly k nonempty cells, and all T_k belong to one nested sequence.

## 2. Uniform residual bound and uniqueness

On [1/4,3/4] the curvature satisfies 4<=-h''(x)<=16/3. In any T_k cell the range of x is at most

    sum_(j>=k) g_j <= g_k/(1-rho).

This follows by summing the lengths of its interior interleaf gaps. Put w_C=|C|/m and let V_C be the variance of the posteriors in C under their normalized within-cell masses. Taylor's theorem around the cell mean gives

    0<=R^0(T_k)-H^0 <=(8/3)sum_C w_C V_C
                     <=(2/3)[g_k/(1-rho)]^2 < g_k^2.          (1)

For a variable in [A,B], its variance is at most (B-A)^2/4, since E[(X-A)(B-X)]>=0 implies Var(X)<=(E X-A)(B-E X). The final strict bound in (1) follows from rho<=1/8. At k=m all cells are singleton, and the residual is exactly zero.

For any two values x,y in this interval, strong concavity gives

    2h((x+y)/2)-h(x)-h(y) >= (x-y)^2.                        (2)

The full unnormalized Jensen excess of a cell containing this pair is at least the pair excess, since partition into the pair and remaining singletons can only decrease risk. Thus any continuous heavy partition leaving seam j uncut has normalized excess over H^0 at least g_j^2/m.

Fix k in 2,...,m. Any continuous at-most-k partition differing from T_k omits one of the first k-1 seams, since there are at most k-1 cuts. It follows that its excess is at least g_(k-1)^2/m. Our choice rho^2<1/m then makes this strictly greater than g_k^2. Combining with (1) proves that T_k is the unique continuous heavy optimum, even against all continuous at-most-k competitors. It also gives the explicit gap

    R^0(T)-u_k >= g_(k-1)^2/m-g_k^2
                 >= g_(k-1)^2/(2m)               for T different from T_k. (3)

At k=1 the full interval is the only mask.

In particular, each exact frontier is derived from a strict original-space comparison against every other continuous mask. The balanced heavy structure is compatible with the original scalar benchmark.

## 3. One criterion excludes every jump past an intermediate anchor

Every continuous partition with at most k-1 cells omits a seam among the first k-1 seams. By (2),

    u_(k-1)-H^0 >= g_(k-1)^2/m,               2<=k<=m.       (4)

Define the positive margin and allowed accuracy

    sigma=g_(m-1)^2/(2m),     epsilon=sigma/8.

This epsilon is <=1/2 and tends to zero as d tends to infinity. Equations (1) and (4) imply

    u_(k-1)+H^0-2u_k
       >= g_(k-1)^2/m-2g_k^2
       >= g_(k-1)^2/(2m) >= sigma,             2<=k<=m.      (5)

Here 2rho^2<=1/(2m). For 2<=a<m, (4) with k=a+1 also gives u_a-H^0>=2sigma.

Consider any transferred actual strict uniform source with N-1>=m and quantities satisfying

    |H0-H^0|<=sigma/16,
    |U_k-u_k|<=sigma/16,                      2<=k<=m.      (6)

The functions U_k in (6) are the original unrestricted at-most-k TOTAL risks of that actual source. For 3<=k<=m, (5) survives on it as

    U_(k-1)+H0-2U_k >= sigma-4(sigma/16)=3sigma/4.           (7)

Also U_a-H0>=2sigma-2(sigma/16)>epsilon H0 for every 2<=a<m, because H0<=log 2<1. Hence a last exact anchor below m cannot qualify for the pure-S termination.

Take an attained anchor a with 2<=a<m. Every hypothetical next anchor b>=a+2, up to the actual N-1, has its first internal integer at a+1. The original value curve is nonincreasing with b, and each U_b>=H0 by Jensen. Consequently

    L_ab(a+1) = U_a-(U_a-U_b)/(b-a)
               >= (U_a+H0)/2
               >= U_(a+1)+3sigma/8
               > (1+epsilon)U_(a+1).                        (8)

The last step uses U_(a+1)<=log 2<1 and epsilon=sigma/8. This directly tests the frozen multiplicative chord at an actual integer. The proof uses no regularity or approximation for U_b when b>m. The start is the exact anchor 2, every next anchor exists until m, and (8) forces it to be the next unit anchor. Induction shows every complete certificate visits all anchors 2,3,...,m, covering all exact-start ties, all choices of legal later targets and all proposed early finishes. The true-mask transfer is still needed to identify what physical fee these forced units incur.

## 4. Space for boundary sentinels

Let an already cut seam have rank j, with neighboring heavy values x_i<x_(i+1), and consider an arbitrary later frontier in which the seam is an interface. A left frontier cell ending at i lies in the immediate left child of the node that created seam j. Its interior gap ranks are >j. Thus the heavy mean v of that cell satisfies

    x_i-s_j <= v <= x_i,     s_j=rho*g_j/(1-rho).

Likewise the heavy mean w of the right cell satisfies x_(i+1)<=w<=x_(i+1)+s_j. In particular w-v>=g_j.

For F=-h the Bernoulli cross-entropy risk at report v for an atom z is ell_v(z)=h(v)+(z-v)h'(v). The threshold tau(v,w) is the unique z where ell_v(z)=ell_w(z). Integrating the derivative of y F'(y)-F(y), or subtracting the two affine functions directly, gives

    tau(v,w) = [integral_v^w y F''(y) dy]/[integral_v^w F''(y) dy].

Since 4<=F''<=16/3 and w>v, both tau-v and w-tau are at least (3/8)(w-v). For instance, the numerator in tau-v is at least 4(w-v)^2/2 and the denominator is at most (16/3)(w-v). As s_j<(3/8)g_j, both inequalities locate the threshold strictly inside the empty heavy gap (x_i,x_(i+1)).

The weighted-mean expression also proves strict increase in each argument when the other is held fixed. Increasing the upper endpoint adds positive weight at levels above the old mean; increasing the lower endpoint removes positive weight below it. Now split one interior frontier cell, with heavy parent mean y, left-child mean y_L<y and right-child mean y_R>y. For the fixed neighbor means v on the left and w on the right,

    tau(v,y_L)<tau(v,y),          tau(y_R,w)>tau(y,w).        (9)

All four thresholds lie strictly within their respective interleaf gaps from the preceding location proof. Thus for each external boundary there is a nonempty open interval between its old and new threshold. All finitely many such intervals over all interior-node splits can receive distinct light atoms avoiding every finitely many frontier thresholds and all previously chosen light positions. This is a finite mathematical existence choice, not a numerical search. In particular, one physical bridge need not simultaneously satisfy disjoint threshold demands at multiple depths; the number of light positions is finite at each fixed d, and their combined mass can be made arbitrarily small compared with the heavy groups. The forcing transfer must preserve all their strict assignment signs in the same actual finite source.

## 5. Actual fee once the assignments are transferred

Suppose the transferred source provides n original atoms in each of the m heavy groups, positive integer n, plus s light atoms. Its mass is 1/N at each original position, N=nm+s. Suppose the actual unique exact masks at capacities 2,...,m have the heavy frontier geometry, each old exterior interface in an unchanged gap follows the same light-threshold assignment, and the switch intervals in (9) contain switching light atoms. These properties are the true-source transfer proved separately.

An interior-node split is one forced unit batch by §3. When both neighboring interfaces move outward while all other old interfaces are fixed, the exclusive cutword is

    q_0 < p_1 < q_1 < p_2 < q_2,

where q_1 is the new central heavy seam. The left target cut q_0 precedes the old left cut p_1 because the new left threshold is lower; q_2 follows the old right cut p_2 because the new right threshold is higher. A switching light atom at each side gives strict inequalities. The locations of the middle cut and both old exterior cuts lie in different heavy gaps.

For the all-left direction, the old right boundary p_2 moves to q_1. The distance in indices includes all heavy atoms of the right child. For the all-right direction, the old left boundary p_1 moves to q_1 and crosses every heavy atom of the left child. At depth ell, each child has m/2^(ell+1) heavy groups. Whichever direction is cheaper, including a tie, its ACTUAL E movement in that stage is at least

    (nm/N) 2^(-ell-1).                                    (10)

No lower bound on Lambda is used here. Since the increment in capacity is one, there is only one chain in this batch, eliminating any margin-order alternative. A unique actual mask at the two endpoints likewise settles the maximum-common target choice. Bound (10) holds on the actual stage of *every* complete certificate simultaneously forced through the sequence, so these fees can be summed on one arbitrary such history.

There are 2^ell nodes at depth ell. For ell>=1 all but the two outermost nodes have two actual neighbor cells when split, even though some nodes at the same depth may already have split. Such previous splits preserve heavy order and still leave a neighboring frontier cell on either side. Summing (10) over these interior nodes for ell=1,...,d-1 gives

    M(Gamma) >= (nm/N) sum_(ell=1)^(d-1) (2^ell-2)2^(-ell-1)
             = (nm/N)[(d-3)/2+2^(1-d)].                  (11)

Other stages have nonnegative fees. In a transfer with nm>=s the heavy fraction is at least 1/2, giving growth at least (d-3)/4. These charges count revisits to descendants of the same positive-mass intervals across levels. Each single level contributes at most a constant from these stages, while their number grows with the depth.

## 6. Scope, provenance and separate costs

Equations (1)–(9) hold for the defined scalar heavy construction and for any actual value transfer satisfying (6) as specified. The fee (11) additionally uses the unique heavy/light assignment transfer and is joined with the same-source pure-S construction in the main result. The heavy tree alone has a nested exact frontier and does not by itself give a physical lower bound.

Neither the scalar mask comparisons nor the choices of thresholds/gaps install any free state. Actual inherited targets, legal E/S/buffer operations, new-stage original denominators, S=N-3 and the single complete tree witness are obligations of the full construction. The existence proof allows tiny accuracy and high precision; it assigns source access, exact optima, mask comparisons, precision, reporting, token bookkeeping, logs, storage and routing their separate costs.

All five frozen R23 files were fully read. No prior scientific file, old formal review, other worker content or external source was opened as an input in this author session. The parent and other R23 authors exchanged current construction ideas. Scientific source-instance/candidate evaluation, numerical enumeration, parameter scans, sampling, simulation, training, external search, install, payment and upload are all zero. Administrative file reads, writes and hashing do not evaluate a scientific instance.

EARLY_CELLS.md is the actual immutable early record, 5183 bytes with SHA256 c455a1ca3b3ac949519047a130e567076bbbb7abfa65701da343bdb776fa0711. It was saved and reported before this polished manuscript. No earlier file bytes have been reconstructed or overwritten. The live STOP was absent at intake and checked before each actual write. Only these two authorized R23 files were created by this author. No successor or formal review is initiated by this author.
