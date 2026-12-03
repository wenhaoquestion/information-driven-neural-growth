# R22 author: exact chain transport and a genuine local route separation

Author /root/r22_route_geometry. This is an author contribution, not a formal independent review. Neither global R22 endpoint is proved. The fixed additive 1 remains part of the frozen comparison.

The latest live STOP was read in full. Its mode is finish_current_then_pause and it expressly permits completing the already running R22 author work, the sole stable-draft review and closeout. This manuscript completes only the existing chain-transport and true-source route attempt. No new question, successor or expansion is undertaken. After this contribution the author pauses.

## 1. Exact physical distance for one exchange chain

Fix original uniform atoms and a single alternating chain

    q_0 < p_1 < q_1 < ... < p_r < q_r.

Its r old interior cuts p_i carry permanent tokens. The exterior boundaries of its containing interval stay fixed. The target has the r+1 displayed q cuts and exactly one S is to be performed. Other cuts outside this interval are fixed for the local problem. The case r=0 is permitted.

Define, in original mass units,

    D_j = (1/N) [sum_{i=1}^j (p_i-q_(i-1))
                  +sum_{i=j+1}^r (q_i-p_i)],  0<=j<=r,

and d_e=min_j D_j. Then d_e is the minimum actual M among all physical one-S routes connecting these two local endpoint states. This statement permits arbitrary finite revisits, arbitrary placement of S in time, and motion of the newly created token after S. It does not impose any transient-risk cap. It is a local endpoint statement; intermediate completed outputs at other capacities are not being discarded because this route has exactly one S.

### 1.1 Lower bound for every legal route

All r old permanent tokens must survive in their original relative order. At the target one of the q cuts, say q_j, carries the new token created by S. The old tokens therefore occupy exactly the ordered remaining q cuts. Thus p_i ends at q_(i-1) for i<=j and at q_i for i>j. Any movement and rollback of the new token only adds nonnegative charge.

Every E charges the original mass between its old and new cut, hence the total charge of an old token's path is at least its endpoint displacement divided by N, by the triangle inequality on integer cut positions. Summing the r lower bounds gives M>=D_j>=d_e. This does not assume that S was last or that the route moved each token only once.

The exterior-boundary qualification matters: this is not a claim that a globally unrestricted multichain route must keep its tokens inside each R20 chain.

### 1.2 Attaining any pivot

For a chosen j, first move p_1,...,p_j left to q_0,...,q_(j-1), in increasing order. Then move p_r,...,p_(j+1) right to q_r,...,q_(j+1), in decreasing order. Finally perform S at q_j.

Each left move ends strictly between the already moved left neighbor and the unmoved right neighbor. Each right move ends strictly between the left neighbor and the already moved right neighbor. At the division between the two groups, the targets lie on opposite sides of q_j and cannot cross. The final S is inside the remaining cell containing q_j. Every operation uses whole original atoms.

Each move is a genuine adjacent merge/resplit that restores the same old token at its new position. No cut is erased, renamed or replaced. Each old token moves once, for total cost D_j, and S costs zero. For r=0 the route is just S and d_e=0.

The frozen C construction uses precisely j=r (all left, S at q_r) or j=0 (all right, S at q_0). Its chain cost is min(D_0,D_r). It need not equal d_e. Interior pivots are allowed by the original physical protocol but are not allowed by C's specified two-direction construction.

For the resident-count ledger, let q be the complete cell count before this stage and K=q+1. Each E has resident lifecycle

    q, q+1, q+1, q, q-1, q, q,

and the final S produces K cells. Thus W<=K, within the original K+1 allowance. At each E the actual reports are

    R(P),
    R(P^-)=R(P)-r(A)-r(B)+r(A union B),
    R(P')=R(P)-r(A)-r(B)+r(A')+r(B').

Buffer creation serves the old state, merge routing/releases/report preparation serve the merged state, and the resplit commit serves the new state. S serves its old state until refinement commits. Every such report uses the original new-stage U_K; no transient cell-count denominator or new quality ceiling is introduced.

## 2. Same-output rerouting of an entire C certificate

Let Gamma be any complete frozen C certificate, including its actual initial P2, anchors, exact targets, maximum-common-cut selections, chain decomposition, maximum CURRENT marginal order, and pure-S ending if used.

There exists a complete H in F with precisely the same submitted partition geometry at every capacity 2,...,N-1, and

    M(H)=sum_{actual chains e of Gamma} d_e
         <=sum_e min(D_(e,0),D_(e,r_e))=M(Gamma).             (1)

Construct H by induction over the chains in their original chosen order. Before a chain, the actual partition geometry equals Gamma's geometry. Replace that chain's prescribed extreme pivot by any minimizing pivot from §1, using the current actual tokens at its p cuts. Its exterior current boundaries lie outside its span and stay fixed. After the E moves and one S, the actual output geometry is exactly the same as Gamma's output.

Consequently its output risk, the next unprocessed chains' current gains, and the original maximum-current-gain choice are unchanged. At every anchor the attained geometry is the same exact target, and the next maximum-common-cut selection remains the same geometric choice. The actual token identities may occupy different target cuts because S was born at a different pivot. This is a legitimate difference between the two histories: no token is renamed or reset, and every history retains its own real ordered tokens for the subsequent operations.

The induction therefore continues through all batches. For a pure-S tail, perform the same splits at the same geometric positions. All complete output risks are identical to those of Gamma, so all original multiplicative quality requirements hold. There are still exactly N-3 S operations. The physical report and resident ledger from §1 applies to every replacement. Repeated movement is charged afresh; no unions of spans or cancellations are used.

Equation (1) is a feasible F upper bound associated with each C certificate. It is not an equality with the unrestricted minimum over all F histories, which may use different approximate outputs or move across local chain boundaries. It does not bound mu_C by mu_F. It also does not redefine C: the new history generally violates C's requirement to choose one of the two extreme pivots.

## 3. A true source with unbounded local ratio

For all sufficiently large integers n, there is a genuine strictly increasing interior uniform source of N=4n+2 atoms with unique exact continuous P3 and Q4 cut masks

    P3: {n+1, 3n+1},
    Q4: {n, 2n+1, 3n+2}.                                (2)

For this actual fixed unit batch, the unique exact target is necessarily maximum-common-cut, the cutword is one QPQPQ chain, and C's two permitted directions both cost

    M_C,stage=(n+1)/N.

The least physical cost among all routes with the same exact endpoints is

    M_free,stage=2/N.

Therefore

    M_C,stage / M_free,stage = (n+1)/2 -> infinity,        (3)

while M_C,stage tends to 1/4. The result is about a real exact-optimum batch, not an arbitrary cut template. It disproves a universal purely multiplicative comparison between C's prescribed unit-batch route and the cheapest physical route for those same endpoints.

This is NOT the frozen global comparison with additive 1. The single-stage C cost stays bounded. Other complete certificates may choose different anchors. Neither a lower bound on all complete C certificates nor a divergent mu_C/(1+mu_F) is inferred.

### 3.1 Fixed levels, thresholds and constants

Let h be natural-log binary entropy and define

    ell_u(x)=-x log u-(1-x)log(1-u).

For u<w, the cross-entropy equality threshold is

    tau(u,w)=log((1-u)/(1-w))
             / [log(w/u)+log((1-u)/(1-w))].

It lies strictly between u and w and increases strictly in w for fixed u. Indeed ell_u-ell_w has positive x derivative logit(w)-logit(u), while its w derivative at the root is -(w-tau)/(w(1-w)); implicit differentiation gives a strictly positive threshold derivative.

Put

    a=1/8, b=7/16, c=9/16, d=7/8,
    t=(tau(a,b)+tau(a,1/2))/2, u=1-t.

Then a<t<b<c<u<d. To check the only additional ordering issue, note

    tau(a,1/2)=log(7/4)/log 7 < 7/16.

The last inequality is equivalent to 9 log 7 < 16 log 4, and follows from 9 log 7 < 27 log 2 < 32 log 2. Define the positive gaps

    gamma_o=ell_(1/2)(t)-ell_a(t)>0,
    gamma_i=ell_a(t)-ell_b(t)>0.                          (4)

The subscript o denotes preference for the outer report when the middle pair is merged, and i preference for the inner report when it is separated.

Write B=log 8 and L=64/7. For reports and values in [1/8,7/8], 4<=-h''<=L. If s atoms have common report v and one atom of value z is inserted, set

    I_s(v,z)=(s+1)h((sv+z)/(s+1))-s h(v).

Taylor's formula gives

    ell_v(z)-L(z-v)^2/[2(s+1)] <= I_s(v,z) <= ell_v(z),
    0 <= I_s(v,z) <= B.                                 (5)

The lower nonnegativity follows also from I_s(v,z)>=h(z) by concavity.

For the unnormalized equal-weight pair Jensen excess

    J(v,w)=2h((v+w)/2)-h(v)-h(w),

the curvature bounds give

    J(a,b)=J(c,d)>=25/256,
    1/64<=J(b,c)<=1/63.                                 (6)

For the upper bound, -h''<=256/63 on [b,c] and c-b=1/8. Let Delta=25/256-1/63>0. Choose any integer n0 strictly greater than

    max{2, 2B/Delta, 128B, L/gamma_o, L/gamma_i}.          (7)

Every n>=n0 will satisfy the strict comparisons below. These constants and choices are analytical expressions; no numerical instance or parameter search is executed.

### 3.2 Comparison source and exclusion of interior cuts

For comparison only, take n copies each of a,b,c,d, with singleton t between a,b and singleton u between c,d. This has six distinct levels. The final original source will be a strict perturbation.

Every continuous at-most-k optimum, k=3 or 4, uses exactly k cells and cuts only at distinct-level seams. Here is the full argument. A cell-count deficit admits a strictly improving split because six distinct levels remain. If a cut lies inside one repeated level, vary the allocation of the shared equal copies between its two adjacent cells. A side with other values has entropy-perspective second derivative

    h''((T+sv)/(A+s)) (vA-T)^2/(A+s)^3 < 0,

since contiguity puts all its other values strictly on one side of v. If at least one side is nonpure, strict concavity gives a strictly better endpoint allocation. A zero-mass endpoint cell may be dropped because the comparison is at most k. If both sides are pure, merge them at no risk cost; with fewer than six cells another mixed cell exists and has a strictly improving seam split. Thus an interior repeated-level cut cannot minimize. These are scalar comparisons, not free physical operations.

After removing t,u from any seam partition, the remaining nonempty cells form a continuous coarsening of the four heavy groups. Removing a bridge cannot increase unnormalized risk, by the nonnegative insertion inequality in (5). Any cell made empty is omitted.

### 3.3 Unique three-cell optimum

Let R3_base be the unnormalized risk of A | (B+C) | D, where A,B,C,D are the heavy groups. Its excess over the sum of all heavy atom entropies is n J(b,c).

Every heavy coarsening with at most three cells other than this one puts A,B together or C,D together. Indeed, if both outer adjacent pairs are separated, three cells can only be A | (B+C) | D; fewer cells are impossible without joining an outer pair. The Jensen excess of a group containing a designated pair is at least that pair's Jensen excess, by the grouped Jensen identity. Therefore every wrong heavy allocation has excess at least 25n/256, while the desired one has excess at most n/63.

The desired full partition can insert the two bridges at additional total risk at most 2B. Thus n Delta>2B excludes every wrong heavy allocation, including any full partition with a bridge-only cell. Every minimizing three-cell partition consequently has one heavy allocation A | (B+C) | D, and each bridge must attach to one of its adjacent cells.

The desired attachment is

    (A+t) | (B+C) | (u+D).                              (8)

If exactly one bridge is attached to the middle cell instead, the difference between the desired and changed unnormalized risks is, by reflection, always

    I_n(a,t)-I_(2n)(1/2,t)
      <=-gamma_o+L/[2(2n+1)]<0.

If both bridges are attached to the middle, their sum equals 1, so the middle mean remains 1/2. Its two-bridge insertion risk is exactly 2 log 2, while the desired attachment adds

    2 I_n(a,t)<=2 ell_a(t)<2 ell_(1/2)(t)=2 log 2.

Thus (8) is the unique exact continuous three-cell comparison optimum. Its cuts are n+1 and 3n+1.

### 3.4 Unique four-cell optimum

The proposed full partition is

    A | (t+B) | (C+u) | D.                              (9)

The four separated heavy groups have their intrinsic entropy risk; adding the two bridges costs at most 2B. Any heavy coarsening other than four separated groups contains some adjacent heavy pair. Its excess is at least n/64 by (6) and the strong curvature bound for the outer pairs. The inequality n/64>2B therefore excludes every such coarsening, including any bridge-only cell that would leave fewer than four heavy cells.

The four heavy groups must be in their own cells. The left bridge then chooses between A and B, and the right one independently between C and D. For the left bridge, the desired minus undesired insertion difference obeys

    I_n(b,t)-I_n(a,t)
      <=-gamma_i+L/[2(n+1)]<0.

Reflection gives the same strict comparison for the right bridge. Therefore (9) is the unique exact continuous four-cell comparison optimum, with cuts n,2n+1,3n+2.

### 3.5 Strict original source, with preserved unique masks

Let g_n>0 be the smallest normalized risk gap between either unique comparison mask in (2) and every other exact continuous mask at the same capacity, for capacities 3 and 4. The set is finite and the uniqueness proof makes the minimum positive. This is a definition of a real number, not an executed enumeration or scientific evaluation.

Let C_h=log 16 and choose

    eta_n=min{(t-a)/4,(b-t)/4,(u-c)/4,(d-u)/4,
               1/32, g_n/(8 C_h)} > 0.

For j=1,...,n, replace the four heavy runs by

    a+eta_n j/(n+1), b+eta_n j/(n+1),
    c+eta_n j/(n+1), d+eta_n j/(n+1),

and keep t and u fixed in their original positions. These are exactly N=4n+2 indivisible original uniform atoms, strictly increasing and interior. No unequal original mass was replicated or split. All points and reports lie in [1/16,15/16], where |h'|<=log 15<C_h.

Every fixed partition risk, including every noncontinuous partition, changes by at most C_h eta_n. In particular the gap between each desired mask and every other continuous exact mask decreases by at most 2 C_h eta_n<=g_n/4. The masks (2) remain unique continuous exact minimizers.

The accepted exact-continuous-representative theorem identifies these strict-source exact minima with the original unrestricted at-most U3 and U4. The benchmark has not been replaced by a compressed or seam-constrained optimum. The comparison list is no longer used in the actual physical construction.

### 3.6 Exact actual stage and its scope inside complete histories

For the actual inherited P3 and target Q4, all old cuts are exclusive and the cutword is one chain

    n < n+1 < 2n+1 < 3n+1 < 3n+2.

There is no target tie or marginal-order choice. The unique target is automatically maximum-common. Both allowed C directions have distance sum n+1: left distances 1,n and right distances n,1. Thus both direction ties give actual charge (n+1)/N.

The interior pivot q_1=2n+1 sends p_1=n+1 to q_0=n and p_2=3n+1 to q_2=3n+2, then S inserts q_1. The two original bridge atoms each cross one cut, giving exactly 2/N. The endpoint lower bound in §1 proves no route with the same full P3,Q4 endpoints can do better: the three pivots have costs (n+1)/N, 2/N, (n+1)/N. Here the chain contains all old cuts, so the local exterior-boundary condition is just the fixed domain endpoints 0,N.

The unit interval [3,4] passes the original chord condition for every allowed epsilon, because it has no internal integer capacities. Its final output is exact Q4. The hybrid route is therefore a legal qualified single-stage F replacement from exactly the same inherited state.

The stage can occur in a complete C certificate: take exact unit anchors from 2 through N-1, using the accepted nonempty unit-batch construction. At capacities three and four the exact geometry is uniquely the one proved above. Replacing this one stage by the hybrid preserves all complete output geometries and qualifications, as in §2. This establishes actual compatibility with a complete physical history without asserting that this particular anchor schedule minimizes either class's total fee.

No proof forces every complete C certificate to pass through both anchors three and four. Even if such a single stage were forced, its C fee tends only to 1/4. The frozen additive 1 therefore prevents (3) from being a global negative answer.

## 4. What is and is not closed

The exact-pivot construction isolates a real source of cost in the specified two-direction rule, independently of the half-span proxy. Unlike a Lambda-versus-M comparison, both fees in (3) are actual physical E charges. The true source and exact optima rule out the possibility that the discrepancy is merely an unrealizable index template.

It closes only a purely multiplicative local comparison for the same actual exact unit endpoints. It does not close the positive endpoint mu_C<=A(1+mu_F), the negative endpoint mu_C/(1+mu_F)->infinity, the original full quarter-power or square-root question, or C's own quarter-power bound. Equation (1) supplies a same-output feasible F rerouting, not a conversion in the needed opposite direction.

To turn this local effect into the frozen negative endpoint would require unbounded cumulative actual C cost after every permissible anchor, chord, target and finish choice, together with a same-source complete F upper bound. No such repeated construction or all-anchor exclusion is claimed here. Under the latest human finish-current-then-pause instruction, this existing attempt ends with the proved local theorem and does not expand into a new scientific question.

## 5. Actual provenance, protocol and costs

Actual files scientifically read by this author: the five frozen R22 inputs only. The live STOP file was read for operational authorization. No older scientific manuscript or formal report was opened. R20's exact representation and complete batch existence are accepted frozen premises, not re-reviewed. Parent messages supplied the task and the initial interior-pivot template; the upper author was informed that this author owns the chain formula and rerouting result.

DEVELOPMENT_ROUTE_01.md is the actual first development original, 6572 bytes with SHA256 820d23cf20c06ce6795b1fe447876155ef23bbdca6eaaac94ae0dc5477123c39. It was reported for archival immediately after creation and remains unchanged. Its early local-cost paragraph contains an immediately identified and corrected within-first-write arithmetic slip; its displayed distances and corrected value are (n+1)/N. No scientific claim relies on the discarded (n+2)/N text. The true-source construction was expressly still under proof in that development original and is completed here; the old bytes were not reconstructed.

This manuscript is its actual first saved version. No author file has been revised after its first-byte notification. Root should preserve these bytes before any later correction. The author has not performed independent formal review.

All scientific numerical/source-instance/candidate evaluations, executed enumerations, sampling, scans, simulations, training, external searches, installations, payments and uploads are zero. The finite gaps and optimal pivot choices are existence definitions. Source reading, exact optimum and candidate/rejection evaluation, comparison/selection, needed precision, refitting, actual risk reports, routing, token records, logs and storage remain separate computational costs. No efficiency, universal precision or neural-training benefit is claimed.

Every actual route retains original TOTAL risk, original H0 and unrestricted U_k, permanent ordered tokens, true merge/resplit/buffer states and original new-stage denominators. Repeated E movements are individually paid, the complete rerouting has S=N-3 and W<=K, and neither J nor transient risks receive a new bound. No prior delivery, global control, M72 material or user chat was accessed or changed. Only the two authorized current-round author files were written. Current work is complete and the author remains paused pending a newer direct human resume or necessary same-current-review correction expressly allowed by the live STOP.
