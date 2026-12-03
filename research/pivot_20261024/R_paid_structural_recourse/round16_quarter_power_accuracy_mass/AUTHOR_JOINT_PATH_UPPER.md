# R16 author: a joint quarter-power path on finite Fisher-flat sources

Participating constructive-path author; not the formal independent reviewer. This is the first stable write of this file. Live STOP was absent before work and immediately before this write. No frozen input, prior-round delivery, global control file, or other author's file was changed. Preserve the actual bytes of this first write before any later alteration.

## 1. Precise result and its limitation

The arbitrary-weight, arbitrary-posterior R16 positive endpoint is **not proved** here. The new result is a restricted, attained, complete actual path, rather than a static estimate or a terminal-count argument.

Fix any 0 < epsilon <= 1/2. Let L be the least power of two such that

    L >= epsilon^(-1/4),

and write L = 2^d, so d >= 1 and L < 2 epsilon^(-1/4). Fix any 0 < a <= 1/10. Let N be any positive integer multiple of

    L^2 (2L)!,

and use the genuine finite source

    m_i = 1/N,
    t_i = [i - (N+1)/2]/N,
    x_i = [1 + sin(2a t_i)]/2,          i = 1,...,N.       (1)

All masses are positive, their sum is one, all posteriors are strictly ordered and interior, and N >= 5. There exists one actual finite complete history in the original F_(1+epsilon)(D), with

    M < 4 epsilon^(-1/4),    S = N-3,    W <= K.          (2)

This uses the original unrestricted at-most-k TOTAL U_k and the original atomic H0 throughout. It includes the free initial P2 and every output through N-1. It imposes no transient quality bound and no restriction on allowed general histories or J. The proof selects its free P2 once.

The new mechanism is joint scheduling after capacity L. During an epoch, each birth changes only one fixed mass block. At a capacity doubling, four-way subdivision of every bookkeeping block uses already existing token sites and requires no physical action. The paid tail is a decreasing geometric series even though the terminal capacity is L^2. Thus terminal cell count is not used as a lower or upper surrogate for that tail's actual M.

The equal weights, the particular posterior curve, and the stated divisibility are explicit restrictions of this partial theorem. They have not been removed.

## 2. Accepted dependencies and finite TOTAL-risk estimates

The only prior substantive dependencies are:

1. R6, `round6_single_halving_jump/THEORY.md`, Sections 1-5: for every fixed actual exact k-cell optimum, an exact (k+1)-cell target admits an ordered injection of its old tokens costing at most (1-m_1-m_N)/2 < 1/2. Consecutive capacities need just one unmatched target cut. Its actual execution is described again below.
2. R14, `round14_inverse_sqrt_accuracy_mass/AUTHOR_LOWER_GEOMETRY.md`, Sections 2-3: for the curve in (1), its estimates hold for every 0 < a <= 1/10, not only the smaller amplitude chosen for that round's lower-bound family.

For completeness, the precise R14 estimate needed here is recorded. Put

    H_c = integral from -1/2 to 1/2 of h(x(t)) dt,
    delta_N = a^4/(4N^2).

For every contiguous partition P, with cell masses p_C,

    |R_N(P) - H_c - (a^2/6) sum_C p_C^3|
        <= a^4 sum_C p_C^5 + delta_N.                  (3)

Here R_N is the actual finite-source TOTAL risk. H_c is only an auxiliary number that cancels in comparisons. It is never a replacement denominator or the source's internal entropy.

The accepted proof of (3) is uniform over all cell lengths and positions: the continuous interval Jensen gap J(A) obeys

    |J(A) - a^2 |A|^3/6| <= a^4 |A|^5,

because -h''(x(t)) x'(t)^2 = 4a^2 exactly, with a bounded fourth-derivative remainder. The midpoint error in each cell's posterior mean is at most a^3/(12N^2); |h'| <= 3a then gives the total delta_N term. This applies to every partition of the actual midpoint atoms in (1), without a limiting or sampled-source assertion.

Original U_k has an exact k-cell contiguous representative for 1 <= k <= N. Indeed, fixed-report binary cross-entropies are affine in x; minimum-report assignment can be ordered in x and then refitted. Strict concavity makes splitting a non-singleton cell strictly beneficial. This preserves the original unrestricted at-most-k optimum and justifies using (3) for an exact original optimizer.

For any k positive cell masses p_j summing to one, put b=1/k and

    Delta = sum_j p_j^3 - b^2
          = sum_j (p_j-b)^2 (p_j+2b) >= 0.

The elementary estimate used in the accepted R14 proof is

    sum_j p_j^5 <= 4 Delta + 2/k^4.                     (4)

For clarity, p_j^2 <= 2b^2 + 2(p_j-b)^2 gives

    sum p_j^5 <= 2b^2(Delta+b^2)
                   + 2 sum p_j^3(p_j-b)^2
               <= 2b^2(Delta+b^2) + 2 Delta
               <= 4 Delta + 2b^4.

The middle inequality uses p_j^3 <= p_j and the displayed formula for Delta. Since a^2/6 - 4a^4 >= 0 for a <= 1/10, (3)-(4) imply the following lower comparison for the actual original optimum:

    U_k >= H_c + a^2/(6k^2) - 2a^4/k^4 - delta_N.       (5)

Also all actual x_i lie in [2/5,3/5]. From -log u >= 1-u,

    h(x) >= 2x(1-x) >= 12/25 > 2/5,

so

    U_k >= H0 >= 2/5.                                  (6)

This coarse positive lower bound is used only on the restricted source (1).

## 3. Balanced partitions inside fixed equal-mass blocks

Fix integers B,k with B <= k. Divide the atom order into B equal-mass consecutive blocks. Suppose all the divisions below are actual atom gaps. Write

    k = Bq + r,       q >= 1,       0 <= r < B.

Give r blocks q+1 equal-mass cells and the other B-r blocks q equal-mass cells. Call the resulting actual k-cell partition P(B,k). Which blocks receive the extra cell is immaterial for its cell-mass estimates.

Let n_b in {q,q+1} be the cell count of block b. Every cell in that block has mass 1/(B n_b). Consequently

    sum_C p_C^3 = B^(-3) sum_b n_b^(-2).

Put s=k/B. Taylor's inequality for f(z)=z^(-2), using f''(z) <= 6/q^4 on [q,q+1], and cancellation of the linear term after averaging, gives

    B^(-1) sum_b n_b^(-2)
        <= s^(-2) + (3/q^4) B^(-1) sum_b(n_b-s)^2
        <= s^(-2) + 3/(4q^4).

The variance bound is r(B-r)/B^2 <= 1/4. Since s < q+1 <= 2q,

    0 <= sum_C p_C^3 - 1/k^2 <= 12 B^2/k^4.            (7)

Every cell mass is at most 1/(Bq) <= 2/k. Hence

    sum_C p_C^5 <= 16/k^4.                             (8)

Combining (3), (5), (7), and (8), for every such balanced partition of the actual finite atoms,

    R_N(P(B,k)) - U_k
        <= 2a^2 B^2/k^4 + 18a^4/k^4 + 2 delta_N.       (9)

No assertion that these partitions are exact optima is made. This is a direct approximate-output certificate against the original U_k.

## 4. One nested schedule for all capacities L through L^2

For j=0,...,d, set

    k_j = L 2^j,       B_j = 4^j.

During epoch j=0,...,d-1, capacities run from k_j to k_(j+1). The B_j equal-mass blocks are fixed throughout that epoch. At every capacity k in it, the actual output is a balanced P(B_j,k). To pass from k to k+1, pick any block with the smallest present cell count q and change its q-cell equal grid to its (q+1)-cell equal grid. The other blocks are unchanged. This maintains counts q or q+1 for every intermediate integer k.

At the start of epoch j, each block has exactly L/2^j cells. At its end k_(j+1), each old block has exactly 2L/2^j cells, which is a multiple of four for j <= d-1. Subdivide every bookkeeping block into four equal consecutive subblocks at the three already present grid cuts. No token moves, appears, disappears, or changes identity; the physical partition is unchanged. Each new subblock has exactly L/2^(j+1) cells, so it is precisely the required starting partition for epoch j+1. For j=d-1 this reaches the terminal equal grid with L^2 cells.

This subdivision is solely a change of an offline grouping of already present cells. It does not create resident cell objects, call S, move a permanent boundary, merge cells, or submit a new output.

All required grids are genuine finite-source grids. During every epoch,

    B_j divides L^2,       1 <= n_b <= 2L,

and n_b divides (2L)!. Therefore B_j n_b divides N. Each macroblock boundary and each cell endpoint is an actual original atom gap. No atom has been split or approximated.

At k >= k_j within epoch j,

    B_j^2/k^4 <= 1/L^4,       1/k^4 <= 1/L^4,
    N >= L^2.

Using a <= 1/10 in (9) gives the explicit uniform bound

    R_N(P(B_j,k)) - U_k
       <= [2/100 + 18/10000 + 1/20000]/L^4
       = 437/(20000 L^4)
       < epsilon/40
       <= epsilon U_k.                                (10)

Thus every one of these actual outputs, including P_L and P_(L^2), meets the frozen 1+epsilon requirement. The estimate holds for every intermediate capacity; there is no interpolation between unverified anchor outputs.

## 5. Actual token transport inside one block

Consider the transition from q to q+1 equally spaced cells in a mass interval of length w=1/B. Relative to its left endpoint, the old internal tokens are at j w/q, j=1,...,q-1; the target internal cuts are at ell w/(q+1), ell=1,...,q.

Map old cut j to the nearest of target j and target j+1, choosing one consistent direction in the single possible midpoint tie. This is an order-preserving injection: the selected target index is initially j and then j+1, with one omitted target. Its total actual endpoint displacement is

    w sum_(j=1)^(q-1) min(j,q-j)/[q(q+1)]
       = w floor(q^2/4)/[q(q+1)]
       <= w/4.                                        (11)

For q=1 the sum is empty and the transition is a single S at zero paid cost. The finite divisibility proved above makes all other movements between actual gaps.

Execute right-going tokens from right to left and then left-going tokens from left to right. An ordered target lies strictly between the current neighboring tokens when it is moved: a same-direction obstructing neighbor has already moved, while an opposite-direction neighbor begins beyond its ordered target. Each move is therefore one genuine adjacent E, with its original token, and has exactly its mass-coordinate displacement as fee. The unchanged outer block boundaries remain fixed. After these moves, insert the one unmatched target cut by the stage's sole S.

Consequently the physical stage cost is at most 1/(4B), not just an abstract transport lower bound. It creates the exact balanced output used as the next current state. No target cut is installed early and then crossed; every E is before S. Any token that moves again in a later stage is charged again.

Epoch j contains k_(j+1)-k_j = L 2^j stages. Its actual cost is at most

    L 2^j/(4 B_j) = (L/4) 2^(-j).

Hence the one joined tail from L to L^2 satisfies

    M_tail <= (L/4) sum_(j=0)^(d-1) 2^(-j) < L/2.      (12)

The macroblock reinterpretations at epoch interfaces have zero physical movement. Equations (10)-(12) refer to the same actual outputs, tokens, and chronological history.

## 6. The early exact prefix and the terminal S-only suffix

If L=2, choose P2 to be the two-cell equal grid once for free. It qualifies by (10), and Sections 4-5 supply the history through L^2.

If L>=4, choose one exact original P2 for the free initial state. For each consecutive capacity through L-1, apply the accepted R6 fixed-current theorem to the actual previous exact output. Select its supplied exact next output and execute an ordered injection before the sole S. The actual prefix cost is at most

    (L-3)/2.

At stage L-1 -> L, use the already selected equal L-grid as the target. Map the L-2 current tokens in order to, for example, its first L-2 target cuts, move them by the legal direction-ordered E schedule, and insert the remaining target cut by one S. Each old token crosses less than the full unit mass, so this landing stage costs less than L-2. This landing changes one actual prefix into the actual initial state of Section 4; it is not a free reset or a replacement of the chosen initial state. Its output qualifies by (10); its entry and transients are reported, with no new quality cap.

At capacity L^2, the actual cells all have mass p=1/L^2. On each such cell, the true posterior range is at most a p because |x'| <= a. On [2/5,3/5], -h'' <= 5, so the finite Jensen gap of that cell is at most

    (5/2) m(C) Var_C(x) <= (5a^2/8) p^3.

This uses the actual weighted variance and the elementary range bound Var <= range^2/4. Summing over the actual terminal cells gives

    R_N(P_(L^2)) - H0 <= 5a^2/(8L^4)
                              <= epsilon/160
                              <= epsilon H0.           (13)

The finite N is at least 24L^2, so L^2 <= N-1. At every remaining stage through N-1, use one S at any unused original gap. Every resulting output refines this same terminal state and has risk at most (1+epsilon)H0 <= (1+epsilon)U_k. No further E is used.

For L>=4, (12) and the early bounds give

    M < (L-3)/2 + (L-2) + L/2 < 2L
                                               < 4 epsilon^(-1/4).

For L=2 the paid cost is just M_tail < L/2 and obeys the same bound. This proves (2) by an attained finite history. No infimum is substituted for a constructed witness.

## 7. Full physical protocol and separate costs

Every stage increases the complete cell count from K-1 to K using exactly one S. Across the entire history this is exactly N-3 S operations. All E actions precede that stage's S. For q=K-1 complete cells, an E has the resident-count sequence

    q, q+1, q+1, q, q-1, q, q,

followed eventually by S reaching K. The one additional merged buffer is created while serving the old state; merged routing is committed; the two old cell objects are released in succession; one additional child is allocated, reports are prepared, and the re-split is committed. Therefore W<=K, which meets W<=K+1. Every output closes its transaction and releases the temporary buffer.

For each actual E on adjacent cells A,B, with replacement children A',B', record

    R(P),
    R(P^-) = R(P)-r(A)-r(B)+r(A union B),
    R(P') = R(P)-r(A)-r(B)+r(A')+r(B').

Buffer creation serves P. Merged-route commitment, releases, and report preparation serve P^-. Re-split commitment serves P'. For ordinary S, the old state serves until its actual refinement commits. Initial P2 is reported against original U2. Every later stage entry, old, merged, buffer, re-split, S, and output service state is reported against the new stage's original U_K, even when its temporary cell count is smaller. All internal atomic entropies are present. There is no extra transient ceiling.

Tokens persist in their spatial order. No boundary is deleted, renamed, replaced, or moved across a neighbor. Macroblock labels are scalar bookkeeping over existing contiguous unions, not alternative physical cells, copies, or source compressions. The original atoms are never divided. Every actual E, including movement of the same token at another stage, is included again in M. All stage schedules have finite token lists, so J is finite; no general J bound is claimed.

Source access and normalization, prefix statistics, original U_k, exact prefix optimum and injection selection, rejected candidates, accuracy of comparisons, grid divisibility checks, schedule selection, refitting, scalar risk reports, permanent-token records, routing writes, logs and storage are separate from M, J, and W. The proof supplies existence, not a low-cost optimizer or a neural-training algorithm. None of these costs has been called free because of the mass estimate.

## 8. Failed routes and the unresolved arbitrary-source step

1. Following exact optima all the way to a near-H0 terminal capacity would retain a charge per capacity; it does not exploit the approximate slack and does not yield this quarter-power estimate. The new proof stops that consecutive exact tracking near epsilon^(-1/4), then pays decreasing local block costs.
2. A single local insertion calculation suggested balancing roughly B~sqrt(epsilon) k^2 blocks: a cube-deficit rounding error is of order B^2/k^4, and the insertion cost is of order 1/B. That isolated calculation did not ensure a common path or legal epoch changes. It was not retained as a theorem. The four-way block reinterpretation at capacity doublings supplies the missing common schedule here.
3. Arbitrarily changing the block count at every stage could require transporting or deleting block boundaries. No zero-cost claim was made for that route. The retained schedule changes block grouping only at already present boundaries and never changes a physical token at an interface.
4. A naive fixed block count does not simultaneously give the rounding-error guarantee and the summable transport tail. The increasing nested block count is essential to the current proof.
5. Ordinary uniform-posterior quantization has a position-dependent leading cubic coefficient. Treating it as constant would leave an unproved error at the required scale. The retained curve is exactly Fisher-flat, and (3) is an accepted finite, uniform remainder estimate; no high-resolution asymptotic is used.
6. An informal factorial-size proposal did not by itself certify every product of block count and local cell count. The final N is a multiple of L^2(2L)!, which explicitly makes B_j n_b divide N. This is a restriction, not a rounding lemma for arbitrary atom masses.
7. For arbitrary positive masses and posteriors there is no proved counterpart here of (9) for one nested block system. Forcing interior block boundaries can consume useful capacity, and simple endpoint-tail snapping does not justify such an interior constraint. The R15 static potential results are not a substitute for this missing joint approximation estimate.
8. The sum-of-cubes control, H0 bounded below, exact equal-mass grid availability, and four-way inheritance are all source-specific ingredients. This file has no theorem converting them to the unrestricted source class. It therefore proves neither R16 endpoint and does not suggest that arbitrary-source failure follows from limitations of this construction.

## 9. Reads, resources, and version boundary

The five frozen R16 inputs were read. Bounded prior reads were the R14 global upper author file (for its accepted exact-prefix physical interface), the R14 lower geometry author file (the needed Fisher-flat finite estimate), the R15 geometry author file (to avoid substituting a static potential for actual movement), and Sections 1-5 plus the immediate execution interface of R6 THEORY (the actual fixed-current dependency). No old or frozen file was written.

Scientific numerical source evaluation, exact-source enumeration, scans, sampling, simulations, training, external search, installation, paid work, and uploads are all zero. The factorial, dyadic schedule, finite sums, inequalities, and symbolic family in this file are analytic specifications; no family member or candidate partition was numerically evaluated.

This author contribution consumes no formal independent review. Its status is **partial: a new full physical quarter-power path for a restricted explicit finite family**. The all-source target with arbitrary positive masses remains open in this file. Notify the coordinator and archive the actual preimage bytes before any later scientific or editorial edit.
