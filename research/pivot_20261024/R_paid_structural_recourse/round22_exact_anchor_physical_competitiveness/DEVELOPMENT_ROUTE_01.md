# R22 route geometry: actual early development original

Author role /root/r22_route_geometry only, not an independent review. All five frozen R22 inputs were read in full after checking live STOP absent. No previous scientific file was opened; accepted R20/R21 facts used below come only from the frozen task and inherited accepted context. Scientific source-instance evaluations, enumeration, scans, simulation, training, external search, installation, payment and upload are all zero.

## 1. Chain transport with a freely chosen insertion pivot

For a fixed actual exchange chain q0<p1<q1<...<pr<qr, exactly one S creates one target token and all r old permanent tokens must survive in order. At the end exactly one q_j carries the new token. Order preservation therefore forces p_i to q_(i-1) for i<=j and p_i to q_i for i>j. Every old token's total charged movement is at least its endpoint displacement, by the triangle inequality on original indices. Thus every legal one-S history connecting these endpoint states costs at least

    d_e=(1/N) min_{0<=j<=r} [sum_{i<=j}(p_i-q_(i-1))
                            +sum_{i>j}(q_i-p_i)].

There may be extra moves or movement of the new token after S, but these only add nonnegative cost; its final position still determines the omitted q_j in the ordered old-token injection. The lower bound holds even if S is done early or moves are interleaved.

For any chosen pivot j, attain the bracketed cost by first moving p_1,...,p_j left to q0,...,q_(j-1) in increasing order, then moving p_r,...,p_(j+1) right to qr,...,q_(j+1) in decreasing order, then S at q_j. Each target lies strictly between the current neighboring cuts. Every E is a true adjacent merge/resplit restoring the same old token; no token crosses. The physical lifecycle uses at most K resident cells at the stage ending in one S, so the original K+1 cap holds. The output is exactly the same target cut set as under the frozen C chain. All old/merged/resplit/buffer reports still use original new-stage U_K, with no transient cap. Singleton-Q r=0 gives d_e=0.

The frozen C directions are precisely the two extreme pivots j=r and j=0. Interior pivots are legal in F, but are not part of C's construction. This is a genuine operation-rule distinction, separate from Lambda overcharge.

## 2. Same-output rerouting of a complete C certificate

Take an actual C certificate and its actual anchor choices, exact targets, chain decomposition and current-gain order. Replace each chain's fixed extreme pivot by a pivot attaining d_e. After each chain the actual partition geometry is identical to the submitted geometry of the original certificate, hence its risk and every next current marginal are identical. At each anchor the endpoint geometry is the same exact maximum-common-cut target. The physical inherited token identities differ legitimately because the new token was born at a different target cut; they remain ordered and are never renamed or reset. Future routes are performed on these actual inherited tokens.

Every complete output therefore keeps the original chord qualification. This gives an actual complete F history with all the same output partitions and cost sum_e d_e, at most the original C cost. It does not claim the rerouted history belongs to C. For many chains this is a valid upper bound among all same-output routes; a global lower bound could allow old tokens to move across the chain boundaries unless they are constrained to remain fixed, so no equality for the unrestricted full output trajectory is claimed here.

## 3. Local geometric separation

For integer n>=2, consider a chain

    q0=n < p1=n+1 < q1=2n+1 < p2=3n+1 < q2=3n+2,

inside N=4n+2 atoms. The two frozen directions each cost (n+2)/N: the left distances are 1 and n, actually p2-q1=n, so the total is (n+1)/N; the right distances are n and 1, also (n+1)/N. The interior pivot j=1 costs 2/N. Thus the exact ratio is (n+1)/2, while each frozen cost tends to 1/4. This arithmetic is symbolic; no instance was evaluated.

The preceding sentence deliberately retains this first-written arithmetic correction within the actual first development record: the initially typed '(n+2)/N' is immediately corrected by its displayed distances to '(n+1)/N'. The polished statement must use (n+1)/N. This file will remain unchanged.

This cut template alone is not an R22 source counterexample, and even a true one-batch source would not defeat the frozen additive 1.

## 4. Proposed true-source realization, under proof at first save

Take four n-atom heavy groups at a=1/8, b=7/16, c=9/16, d=7/8, plus two bridge atoms t and 1-t. Choose t strictly between the Bernoulli affine-report thresholds tau(a,b) and tau(a,1/2). At three cells, the central heavy pair B+C should be the unique merged pair and the bridges should join the outer A,D groups; at four cells, all four heavy groups separate and the bridges should join their neighboring inner groups B,C.

The intended unique masks are exactly P3={n+1,3n+1} and Q4={n,2n+1,3n+2}, realizing the template above. The central merge is cheaper than either outer merge because its value gap is smaller and bounded entropy curvature applies. For n large, bridge costs are O(1) before normalization and cannot change the macroscopic cluster allocation. The bridge membership decisions are governed by strict cross-entropy threshold signs. All cuts inside repeated-level runs should be excluded by entropy-perspective strict concavity, with at-most competitors at an emptied endpoint. A small strictly ordered finite-gap perturbation would preserve the unique actual masks.

At this first save, the full exclusion of every seam candidate and the explicit gap/threshold choice are not yet written. This is a proposed route, not an accepted theorem. No global all-certificate lower bound, all-anchor forcing argument over unbounded capacities, or full divergence result has been proved. Parent and the other authors have been informed.

## 5. Scope and resources

The chain distance is an endpoint lemma and the rerouting result is a same-output F construction. It does not prove universal mu_C<=A(1+mu_F), and one bounded local cost cannot prove the divergent negative endpoint. No inference reverses M<=Lambda. All costs of reading the source, selecting exact optima/targets/pivots, precision, risk reporting, routing, tokens/logs/storage are separate; no computational efficiency is claimed. Only this current-round development file is written. It will be preserved as actual first bytes before any polished author manuscript.
