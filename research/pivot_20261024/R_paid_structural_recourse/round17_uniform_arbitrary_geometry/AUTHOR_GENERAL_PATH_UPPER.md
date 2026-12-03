# R17 author: exact local allocation, nested execution, and a cut-forcing defect

Participating author for P09-R17-UNIFORM-ARBITRARY-GEOMETRY; not the formal independent reviewer. This is the first stable write. Live `research/continuous_20261012/STOP.json` was absent at intake, at the second intake check, and immediately before this write. Preserve these actual first-write bytes before any later change. Only this file is written by this author.

## 1. Result and exact scope

Neither frozen R17 endpoint is proved here. There is no new absolute accuracy exponent in this contribution. The proved partial result closes an actual-path and capacity-allocation gap for arbitrary finite ordered geometry, and supplies an exact original-risk certificate for the remaining gap.

For every source in the frozen domain, let a *region system* mean a partition of the original atom order into consecutive intervals whose interfaces are actual permanent cuts of the current output. Regions are bookkeeping unions of current physical cells, not additional resident cells. One may:

1. maintain an exact optimum subject to these interfaces at every capacity, by increasing the local cell count in exactly one region per stage;
2. continue from each actual local optimum, using the accepted fixed-current R6 injection and one actual S, with stage mass at most half the affected region's original mass;
3. subdivide regions at any subset of the current output's already existing cuts, with no physical action, without losing the current constrained optimality or the ability to continue at every later capacity;
4. certify the constrained output against the original unrestricted TOTAL optimum by a nonnegative, finite, piecewise-linear cut-forcing defect. These defects telescope over the nested region tree. Each new defect is exactly zero at the supporting price at its creation.

Thus global allocation, actual local histories, nested-region interfaces, and comparison with original U_k can be expressed in one finite construction. What remains unproved is a choice of refinements that simultaneously keeps the defect within epsilon H0 and gives the desired O(epsilon^(-1/4)) sum of affected-region masses. A bound on a Fisher coefficient, a low-cost independent local path, or a small terminal count does not establish that simultaneous assertion.

The physical theorem below is stated on the frozen uniform domain. Its local risk algebra uses original unnormalized masses and never replaces U_k by a compressed-source optimum. No entropy floor, endpoint distance, smoothness, shape, or divisibility assumption is made.

## 2. Local profiles and constrained global profiles

For a consecutive region B containing n_B original atoms, write

    w_B = n_B/N,
    V_B(q) = minimum TOTAL risk on B with exactly q interval cells,
              1 <= q <= n_B.

The contribution of a cell C remains

    r(C) = m(C) h( sum_(i in C) m_i x_i / m(C) ).

All atomic entropies are included. In particular V_B(n_B) is the sum of the original m_i h(x_i) over B.

The accepted R5 local convexity says that the positive gains

    g_B(q) = V_B(q) - V_B(q+1),      1 <= q < n_B,       (1)

are nonincreasing in q. Strict posterior order makes each gain positive. The accepted intervalization also identifies the root-region profile with the original unrestricted at-most-q optimum U_q. For completeness, with fixed reports binary cross-entropies are affine functions of x; their minimum-report assignment can be ordered in x, and refitting cannot increase risk. Splitting a nonsingleton cell strictly improves risk, so an at-most-q optimum has exactly q cells for q <= N. The root identification concerns the value of the unchanged original benchmark, not a restriction imposed on it.

Let F be a set of actual interface sites and let its B=|F|+1 regions be B_1,...,B_B. Define

    V_F(k) = min { sum_j V_(B_j)(q_j) :
                    1 <= q_j <= n_(B_j), sum_j q_j=k },
                    B <= k <= N.                       (2)

This is exactly the minimum original risk among k-cell interval partitions retaining F. It is only an auxiliary constrained value. Always U_k <= V_F(k).

The gain multiset for (2) consists of the B nonincreasing lists

    g_(B_j)(1), g_(B_j)(2), ..., g_(B_j)(n_(B_j)-1).

Choosing q_j cells selects the first q_j-1 gains from list j. An optimal allocation selects k-B largest gains, respecting this prefix condition; a consistent order within tied values makes this possible. Hence V_F is discretely convex.

Here is the fixed-current form needed for execution. In any optimal allocation, every selected gain is at least every unselected gain. Otherwise the last selected gain of one list can be replaced by the first unselected gain of another list, strictly improving the objective. Conversely, that condition certifies optimality. Starting from **any** optimal allocation, append a largest first-unselected gain. All previously selected gains remain selected, the list prefixes remain valid, and the resulting allocation is optimal at k+1. Ties cause no loss of this conclusion.

Only one region's cell count changes. No previously assigned cell count is reduced. This is a theorem about actual current allocation, not a choice of unrelated minimizing allocations at each capacity.

## 3. Actual one-stage implementation, including small regions

Suppose the current complete k-cell output attains V_F(k). Its restriction to every region is an exact local optimum; otherwise a same-count local replacement would improve the constrained global value. Choose the region B supplied by Section 2 and increase its local count q to q+1.

For n_B >= 5 and 2 <= q < q+1 <= n_B-1, normalize masses inside B solely for applying R6. Normalization multiplies all local risks by the same constant, so the actual current restriction is still the fixed exact optimum to which R6 applies. It supplies an exact (q+1)-cell target and an ordered injection of the current internal tokens with original-unit mass cost

    <= (w_B - 2/N)/2 < w_B/2.                          (3)

The outer interfaces of B remain fixed. Scaling back charges every original atom crossed at exactly 1/N. This is not a source replacement or free source compression.

The cases outside that R6 domain are elementary:

* q=1: choose any exact local two-cell optimum and install its one cut by S. There is no old internal token and no E fee.
* q+1=n_B: the singleton target contains every existing internal cut. Insert the one missing cut by S; the E fee is zero.
* n_B=1: no increment is available.
* n_B=2 or 3: every possible increment is covered by the two S-only cases above.
* n_B=4: the only remaining case is 2 to 3. The old token has rank b in {1,2,3}; the exact target has two of those three sites. If b belongs to the target, use S only. Otherwise move it to a nearest target site, whose rank distance is at most one, then use S at the other target. This costs at most 1/N <= w_B/2.

Thus (without extending the domain of the accepted R6 theorem) every available local increment has a fixed-current exact target with actual fee at most w_B/2.

For an injected target, move right-going tokens from right to left, then left-going tokens from left to right, and perform S at the one unmatched target only after those moves. An ordered target for each token is strictly between its then-current neighbors: obstructing neighbors moving in the same direction were processed first; an opposite-direction neighbor starts beyond the ordered target. Each move is therefore one genuine E on currently adjacent cells. Internal tokens preserve their identities and order, all exterior tokens stay fixed, and no later-born token is installed on a movement interval. Each E pays its actual mass-coordinate displacement. This is the fixed-current execution, not a lower bound used as a cost surrogate.

The resulting complete output attains V_F(k+1), and it is the actual input to the next stage. All E precede that stage's unique S. In particular, the lemma does not require any physical reallocation of capacity from one region to another.

## 4. Refining regions only at current cuts

At a completed output P_k attaining V_F(k), choose any additional interface set G contained in its actual cuts and put F'=F union G. This subdivides some bookkeeping regions but changes no physical cell, cut, token, report, route, or output.

Since the new feasible class is contained in the old one,

    V_(F')(k) >= V_F(k).

The actual P_k is in the new feasible class and attains V_F(k), so equality holds. Its restrictions to the new regions are locally exact. Therefore its induced local allocation is an optimum in (2) for F', and Sections 2-3 apply immediately from this very state.

This proves a continuation theorem for arbitrary nested region refinements. It does not authorize placing a desired geometrical interface where no current cut exists. It does not authorize changing the current output to one that happens to contain that interface. Either change would need a separate actual path and fee, with its quality verified.

Beginning with one exact original P2 chosen once for free and the one-region system, repeatedly applying Sections 2-4 produces one finite sequence of actual outputs through N-1. Denote by B_k the region whose count is increased at stage k to k+1. Its actual movement satisfies

    M <= (1/2) sum_(k=2)^(N-2) w_(B_k).               (4)

Repeated use of the same region, or repeated movement of a token within it, is charged anew in this sum. Region refinements have no physical fee because the physical state is unchanged. For epochs with t_j stages and every affected region of mass at most omega_j, (4) gives

    M <= (1/2) sum_j t_j omega_j.                     (5)

Neither (4) nor (5) is asserted to be uniformly quarter-power bounded. Without region refinements the construction is the accepted consecutive exact path, with M <= (N-3)/2 and exact output quality. This also gives nonemptiness of the allowed class independently of any proposed refinement certificate.

## 5. Exact Lagrangian defect against original U_k

For any region B and scalar lambda >= 0, define the finite minimum

    A_B(lambda) = min_(1<=q<=n_B) [V_B(q)+lambda q].    (6)

This is continuous, concave, and piecewise linear. For a region frontier F, put

    A_F(lambda) = sum_(B in frontier F) A_B(lambda),
    D_F(lambda) = A_F(lambda)-A_root(lambda).          (7)

Any union of locally chosen region partitions is a legal root-region partition, with cell counts and risks adding. Consequently

    D_F(lambda) >= 0.                                 (8)

Discrete convexity gives a supporting lambda at every admissible k: writing d_F(k)=V_F(k-1)-V_F(k), an interior choice is

    d_F(k+1) <= lambda <= d_F(k).

At the minimal feasible count the upper endpoint can be infinity; at N the lower endpoint is zero. All prices used below can be chosen finite and nonnegative. At such a supporting price,

    V_F(k)+lambda k = A_F(lambda).                    (9)

For the unchanged original root value, (6) always gives

    A_root(lambda) <= U_k+lambda k.

Subtracting yields the exact finite comparison

    0 <= V_F(k)-U_k <= D_F(lambda).                   (10)

No equality of the supporting prices of V_F and U is assumed. No cell count has been changed in the original benchmark. The lower bound for U_k is the ordinary Lagrangian lower bound derived from all its original exact capacities.

In particular, for the actual path in Section 4, the sufficient condition

    D_(F_k)(lambda_k) <= epsilon H0                    (11)

at each completed capacity gives

    R(P_k) <= U_k+epsilon H0 <= (1+epsilon)U_k.

The same original H0 is used at every capacity. This is a sufficient certificate, not a new quality definition. A history may qualify even when this particular certificate is larger than its true regret.

There is also a crude value-only certificate. With b=|F| and k>b, take an original exact (k-b)-cell optimum, insert the b interface sites that are absent, and, if necessary, add arbitrary unused cuts until there are exactly k cells. These are comparison partitions, not an execution or a reset. Refinement reduces risk, giving

    V_F(k) <= U_(k-b).                                (12)

Thus U_(k-b) <= (1+epsilon)U_k is another sufficient output test. Its generally first-order capacity shift is precisely why it is inadequate by itself for the desired quarter-power claim.

## 6. A refinement's defect is born at zero, and tree defects telescope

Suppose an active region B is subdivided at existing current output cuts into consecutive children C_1,...,C_s. Define its local split defect

    phi_B(lambda) = sum_i A_(C_i)(lambda)-A_B(lambda).
                                                               (13)

It is always nonnegative by the same feasible-union comparison as (8). It also satisfies phi_B(0)=0: at zero price all local minima are their actual atomic internal entropies, which add exactly.

Let lambda_birth be any supporting price for the current constrained output P_k immediately before this refinement. The current count in each active region minimizes V_B(q)+lambda_birth q. Indeed, the sum of those terms equals A_F(lambda_birth), so each summand must attain its own minimum. In region B, the actual current partition already contains the proposed child interfaces. Its child restrictions are exact at their inherited counts, and their Lagrangian contributions sum to A_B(lambda_birth). The constrained children minimum is at least the unrestricted parent minimum, but this actual candidate attains the parent minimum. Therefore

    phi_B(lambda_birth)=0.                            (14)

Moreover, the same lambda_birth supports the whole new frontier at capacity k: its Lagrangian minimum and the actual current value are unchanged. This is a stronger continuation statement than mere fixed-k feasibility.

Choose a supporting initial price for the exact P2. At each later stage let the new price be the selected largest unused local gain g. It supports the new frontier's value at the new capacity, since it is the previous-to-current global constrained marginal and the next marginal is no larger. Any region refinements at this completed output retain that price as a supporting price. The next selected gain is at most the current supporting price. Hence these choices supply one nonincreasing sequence of nonnegative supporting prices along the entire actual path. Each node's birth price is at least every later price at which its defect is used.

The nested region refinements form a finite rooted interval tree. For any current frontier, every split used to obtain it remains represented by an internal tree node. Cancellation of intermediate A_B terms gives the exact identity

    D_F(lambda) = sum_(B already split) phi_B(lambda).  (15)

There is no cost-free removal of a constraint in this identity: all previous interfaces remain in the frontier. Equations (10), (14), and (15) give a finite certificate for their combined quality effect on the original U_k.

For an optional scalar representation, choose any minimizing cardinality n_B(lambda) in (6). Away from its finitely many breakpoints, A'_B(lambda)=n_B(lambda). For 0 <= lambda <= lambda_birth, (14) yields

    phi_B(lambda)
      = integral_(lambda)^(lambda_birth)
          [ n_B(t) - sum_i n_(C_i)(t) ] dt.            (16)

Values chosen at breakpoints do not affect this integral. The integral is nonnegative as a whole because of (13); its integrand need not be pointwise nonnegative. No monotonicity of phi_B between its two zero endpoints is claimed. Formula (16) identifies the exact finite capacity-response quantity requiring a geometric bound; it does not bound that quantity automatically.

## 7. Full original physical and resource protocol

The history in Sections 3-4 has exactly one S in every stage k to k+1, so S=N-3. An E is carried out while there are q=K-1 complete cells globally. Its resident counts are

    q, q+1, q+1, q, q-1, q, q,

followed eventually by the stage's S, which reaches K. The actual merge buffer is allocated while serving the old state; the merged route is committed; the two old cell objects are released one at a time; one additional child is allocated and both reports prepared; then the re-split commits. Thus W<=K, which satisfies the original W<=K+1. All buffers are released at completed outputs. Every local action is also an action on globally adjacent current cells, since its region's exterior cuts are fixed.

For every actual E on current adjacent cells C,D with replacement children C',D', report

    R(P),
    R(P^-) = R(P)-r(C)-r(D)+r(C union D),
    R(P')  = R(P)-r(C)-r(D)+r(C')+r(D').

Buffer creation serves P. Merged-route commitment, releases, and child report preparation serve P^-. Re-split commitment serves P'. Ordinary S serves its old state until the true refinement commits. The initial output is normalized by original U2. Every later stage entry and every old, merged, buffer, re-split, S, and output serving state uses the original new-stage U_K, irrespective of its temporary number of serving cells. There is no added transient quality ceiling.

All token identities persist; no token crosses another, is replaced, or is deleted. Source atoms remain indivisible. The finite gain lists and finite local injections give a finite J, but no general small-J bound is claimed. The region tree, local profiles, scalar prices, and cut records are bookkeeping objects, not alternate resident cell objects or background model copies.

Source reads, prefix statistics, original and local optimum selection, candidate evaluation and rejection, tie resolution, supporting-price determination, defect evaluation, exact comparison precision, path and refinement selection, refitting, routing writes, risk reports, token records, logs, and storage remain separately charged obligations. The theorem supplies an existence/compilation interface, not a cheap optimizer or a neural-training algorithm.

## 8. Failed routes and unproved claims retained

1. A fixed boundary set gives the easy certificate (12), but replacing its capacity shift by a quadratic error without proof is invalid. I considered a second-order bound in terms of local second differences of U. No such inequality was established, and it is not a claim of this manuscript.
2. The strict-Monge structure and R6 alone bound the fee of a local exact increment. They do not control the approximation loss of requiring a particular region frontier. The new defect formula isolates, rather than solves, that loss.
3. I considered patching a small window from two interleaving consecutive exact optima. Their combined cut geometry does not make the patched output the exact current grid for the next step, and the two window-end penalties need not have a proved small bound. No local-window error estimate or compatible full path was obtained from that route.
4. Replacing arbitrary profiles by a smooth cubic cost would supply the familiar rounding scale, but abrupt finite geometries and endpoint behavior are not covered by that replacement. No continuous expansion or Fisher coordinate change is used in the present theorem.
5. Inserting desired mass-balanced or angular-band interfaces immediately would consume physical cuts, and those interfaces need not occur in the current optimum. Section 4 is deliberately restricted to existing physical cut sites. This is a real unresolved feasibility constraint, not bookkeeping.
6. Independent local error-budget algebra does not schedule global capacities. Sections 2-4 now solve that scheduling issue for exact local profiles with existing region interfaces. They do not thereby prove the independent local quarter-power cost assumption from R16.
7. A priori choosing fine region masses and using (5) would give a small movement sum only if a qualifying nested sequence of such regions had first been proved. Neither an entropy coefficient bound nor (15) by itself proves the needed joint sequence.
8. Root messages described separate finite-entropy and forced-central-cut work. Those messages are author communications, not accepted dependencies or review evidence. None of their new estimates is assumed in this manuscript. In particular, no general rule requiring an exact optimum to retain an arbitrary central cut is used.

The result is a new finite physical module with an exact regret certificate. It is not the requested absolute quarter-power theorem, not a stronger all-history lower bound, and not a statement that the quarter-power endpoint is impossible.

## 9. Read inventory and first-write boundary

Frozen files read in full:

* `research/pivot_20261024/R_paid_structural_recourse/round17_uniform_arbitrary_geometry/QUESTION.md`
* `research/pivot_20261024/R_paid_structural_recourse/round17_uniform_arbitrary_geometry/OPERATION_PROTOCOL.md`
* `research/pivot_20261024/R_paid_structural_recourse/round17_uniform_arbitrary_geometry/QUALITY_ADDENDUM.md`
* `research/pivot_20261024/R_paid_structural_recourse/round17_uniform_arbitrary_geometry/DISPATCH.json`
* `research/pivot_20261024/R_paid_structural_recourse/round17_uniform_arbitrary_geometry/DISPATCH_MESSAGE.md`

Prior content reads:

* `research/pivot_20261024/R_paid_structural_recourse/round16_quarter_power_accuracy_mass/COORDINATOR_ACCEPTANCE.md` — full acceptance and scope.
* `research/pivot_20261024/R_paid_structural_recourse/round16_quarter_power_accuracy_mass/AUTHOR_JOINT_PATH_UPPER.md` — restricted path mechanism and unresolved general transfer.
* `research/pivot_20261024/R_paid_structural_recourse/round16_quarter_power_accuracy_mass/AUTHOR_MULTISCALE_DYNAMICS.md` — full conditional allocation, finite local transport, and transfer-gap record.
* `research/pivot_20261024/R_paid_structural_recourse/round14_inverse_sqrt_accuracy_mass/AUTHOR_GLOBAL_UPPER.md` — bounded displayed content from a combined read, including physical interface and scope; no new dependency on its analytic comparison.
* `research/pivot_20261024/R_paid_structural_recourse/round6_single_halving_jump/AUTHOR_UPPER.md` — fixed-current injection and execution.
* `research/pivot_20261024/R_paid_structural_recourse/round6_single_halving_jump/THEORY.md` — displayed lines 1-240, particularly Sections 1-7; the accepted substantive fixed-current dependency.
* `research/pivot_20261024/R_paid_structural_recourse/round5_anchor_mass/THEORY.md` — displayed lines 1-240, with Section 1's accepted local convexity as the other substantive dependency.

Filename inventories were administrative only. The live STOP path was checked and absent; no historical STOP was treated as live. No old source, frozen input, global control, or other author file was changed. No messages to other user chats were sent; author coordination stayed within this team's parent-child channel. M67 was not read, changed, or coordinated.

Scientific/source/candidate numerical evaluation, source or candidate enumeration/scans, sampling, simulation, training, external search, installation, paid work, and uploads are all zero. The finite minima, gain sorting, integrations of piecewise-linear analytic profiles, and token schedules above are symbolic existence arguments; none was evaluated on a source. Administrative filesystem reads and the forthcoming first-write hash are separate. This author has performed no formal independent review and makes no acceptance claim. The original first-write preimage must be archived before any requested later revision.
