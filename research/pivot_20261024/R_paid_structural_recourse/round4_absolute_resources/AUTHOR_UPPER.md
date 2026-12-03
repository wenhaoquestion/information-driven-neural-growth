# R4 author upper bound: adjacent exact optima can be localized

P09-R4-ABSOLUTE-RESOURCE-PATH · author analysis, not formal independent review.

The frozen question and protocol and the accepted R3 geometry tools were read. STOP was absent before authoring. Scientific numerical evaluation, scans, simulation, training, external search, installations, and uploads: all zero. Only this author file is written by this author.

## 1. Partial theorem and scope

For every legal source and every N>=5, there is one complete legal path whose output at every k=2,...,N-1 is an **exact** interval optimum for the original unrestricted U_k. On that same path,

\[
\boxed{M\le {N-3\over2}(1-m_1-m_N),\qquad
J\le \left\lfloor{(N-2)^2\over4}\right\rfloor,
\qquad S=N-3.}
\tag{U1}
\]

In particular,

\[
\Theta(\mathrm{source})\le {N-3\over2}\qquad(N\ge5).
\tag{U2}
\]

The mass improvement is from the accepted quadratic general reachability bound to a linear bound. The operation count is still quadratic. Thus (U1) is a same-path, source-independent, explicitly N-dependent partial result; it does **not** establish absolute constant mass and linear operations. It uses no A_N denominator and includes A_N=0 sources.

The new ingredient is a strict Monge argument and a compatibility theorem for consecutive optimal segmentations. The accepted ordered-token implementation is only used after that new source-specific structure has been proved. No originality relative to external literature is claimed.

## 2. Strict Monge inequality for ordered Shannon interval costs

Represent a partition by a directed path through integer cut sites from 0 to N. For 0<=a<d<=N put

\[
c(a,d)=r(\{a+1,\ldots,d\}),\qquad
r(A)=m_Ah(\bar x_A).
\]

For 0<=a<b<c<d<=N,

\[
\boxed{c(a,d)+c(b,c)>c(a,c)+c(b,d).}
\tag{U3}
\]

Here every one of L=(a,b], H=(b,c], and R=(c,d] is nonempty. Write their masses as l,h,r and their posterior means as u,v,w. Strictly ordered original posteriors give u<v<w. For s,t in [0,1], define

\[
F(s,t)=(h+sl+tr)\,
h_{\rm bin}\!\left({hv+slu+trw\over h+sl+tr}\right),
\]

where h_bin is the natural-log binary entropy (the separate symbol avoids confusing the entropy function with the middle mass h). If q=(hv+slu+trw)/(h+sl+tr), direct differentiation gives

\[
\frac{\partial^2F}{\partial s\partial t}
=-\frac{lr(u-q)(w-q)}{(h+sl+tr)q(1-q)}>0.
\tag{U4}
\]

Indeed u<q<w throughout the square, since h>0 and u<v<w. Integrating (U4) over [0,1]^2 proves
F(1,1)+F(0,0)>F(1,0)+F(0,1), which is (U3). This proof retains the full TOTAL costs; no baseline entropy has been subtracted or placed in a ratio.

## 3. Consecutive optimal paths have no strictly nested edges

Let P and Q be any interval optima with respectively k and k+1 cells. By accepted flat intervalization their values are the original U_k and U_(k+1). The following argument concerns two mathematical path decompositions; its intermediate objects are **not** proposed execution states.

Suppose the two paths contain edges (a,d) and (b,c) with a<b<c<d. Replace those two edges by (a,c),(b,d), swapping their suffixes. The result is again two increasing paths from 0 to N. The multiset of internal vertices and the total number of edges, 2k+1, are preserved. The separate path edge counts need not be preserved at this intermediate step, and no such claim is used. Equation (U3) strictly lowers their total risk.

Repeat whenever a strictly nested pair remains. This terminates: the integer potential

\[
\Phi=\sum_{\text{both paths' edges }(u,v)}(v-u)^2
\]

decreases at each replacement by

\[
(d-a)^2+(c-b)^2-(c-a)^2-(d-b)^2
=2(b-a)(d-c)>0.
\tag{U5}
\]

At termination, consider a block between consecutive common vertices of the two paths, including the endpoints 0,N. All internal vertices of this block are exclusive to one path. Their colors must alternate: two consecutive exclusive vertices of the same path would form an edge strictly inside an edge of the other path. Therefore the two local cell counts differ by at most one.

At a common vertex the two paths may be reconnected in either way. Equivalently, independently exchange the entire two subpaths on each such block. These exchanges preserve total risk and total cell count. Blocks with an even number of exclusive vertices contribute local cell-count difference zero; blocks with an odd number contribute either +1 or -1, chosen by their orientation. Since the total number of cells is odd, 2k+1, the number of odd blocks is odd. Orient their signs to sum to +1. The final two paths then have exactly k and k+1 cells.

If the starting optimal pair contained any strict nesting, the final feasible pair would have total risk strictly less than U_k+U_(k+1), which is impossible. Consequently:

> Every pair of exact interval optima at consecutive cell counts has no strictly nested edges. Within every block between successive common cuts, their exclusive cuts alternate.

This cardinality-recovery step is essential. A single tail swap alone can change both cardinalities by more than one; the proof does not ignore that issue.

## 4. Compatibility with any already chosen optimal output

Fix any exact optimum P with k cells. Among all exact (k+1)-cell optima choose Q maximizing the number of common internal cuts with P; this maximum exists because the source is finite.

Decompose [0,N] at their common cuts. For each resulting block B let p_B and q_B be its numbers of cells under P and Q. Section 3 gives

\[
d_B=q_B-p_B\in\{-1,0,1\},\qquad \sum_Bd_B=1.
\tag{U6}
\]

First, a d_B=0 block cannot contain different internal cuts. The two restrictions have the same cardinality. Replacing either restriction by the other is a globally cardinality-preserving comparison, so separate global optimality forces equal risks on the block. Replacing Q by P there would preserve Q's optimality and add at least one common cut, contradicting the choice of Q. Thus any zero-difference block is the same in both partitions. As it is bounded by successive common cuts, it has no internal cuts at all.

Second, there cannot be both a +1 block B and a -1 block C. Replacing Q's restrictions on B and C by P's restrictions preserves Q's total cardinality; replacing P's restrictions on these two blocks by Q's preserves P's total cardinality. The two risk changes are opposites. Global optimality of both partitions makes both changes nonnegative, so both equal zero. Thus the former replacement preserves Q's optimality. The -1 block contains at least one P internal cut and none of those internal cuts were common before replacement. No existing common cut is removed, since the block endpoints are kept. The replacement strictly increases common cuts, again a contradiction.

Together with sum d_B=1, this proves that there is exactly one nontrivial block, with d_B=+1. Outside it P and Q coincide. Inside it, for some c>=0, P has c internal cuts a_1<...<a_c and Q has c+1 internal cuts b_1<...<b_(c+1). They are exclusive and alternate:

\[
b_1<a_1<b_2<a_2<\cdots<b_c<a_c<b_{c+1}.
\tag{U7}
\]

For c=0, Q is simply P with one new cut. In all cases the total cut-site universe has N-1 sites, while the union of P and Q has k+c sites. Therefore

\[
0\le c\le\min(k-1,N-k-1).
\tag{U8}
\]

This is a compatibility theorem for **every fixed current optimum** P. It is stronger than merely finding some compatible pair at each stage, and permits genuine induction through one shared sequence.

## 5. One actual legal stage and its two budgets

Put z_j=sum_(i<=j)m_i. Keep all common cut tokens fixed. For the one block in (U7) there are two possible matchings of its c old tokens:

* Left matching: a_i goes to b_i for each i, and S births b_(c+1).
* Right matching: a_i goes to b_(i+1) for each i, and S births b_1.

Their respective charges are

\[
L=\sum_{i=1}^c(z_{a_i}-z_{b_i}),\qquad
T=\sum_{i=1}^c(z_{b_{i+1}}-z_{a_i}).
\]

For c>=1,

\[
L+T=z_{b_{c+1}}-z_{b_1}\le1-m_1-m_N.
\tag{U9}
\]

Choose the less expensive matching; it costs at most (1-m_1-m_N)/2. For c=0 the cost is zero.

In the left matching process the c old tokens from left to right, each by one E directly to its target. In the right matching process them from right to left. Alternation and the unmoved external common cuts make every target vacant and strictly between the moving token's current neighbor tokens. Thus every motion is an allowed true merge followed by resplit on the two adjacent current cells. The old token survives, its mass charge is exactly its displacement in z, and no crossing or renaming occurs. Finish with the one S at the omitted new cut. There are precisely c E transactions when c>0, zero otherwise, and one S. All E precede S.

The same geometry is also an instance of the accepted R3 attaining construction, but here the source-specific interlacing and the one-block theorem prove the improved budgets. In particular (U8) is a bound on actual E transactions for this construction, not only an abstract edge-crossing coefficient.

## 6. Same-path induction, counts, and all serving risks

Choose any exact optimum P_2 for free once. Apply Sections 4-5 inductively to the actual current optimal P_k, choose the next optimum Q, execute the selected matching and S, and set P_(k+1)=Q. No output or token state is independently reset. All outputs have R(P_k)=U_k<=2U_k for the fixed original benchmark.

For the actual block sizes c_k and selected charges e_k,

\[
J=\sum_{k=2}^{N-2}c_k
\le\sum_{k=2}^{N-2}\min(k-1,N-k-1)
=\left\lfloor{(N-2)^2\over4}\right\rfloor,
\]

\[
M=\sum_{k=2}^{N-2}e_k
\le\frac{N-3}{2}(1-m_1-m_N),\qquad S=N-3.
\tag{U10}
\]

This is one path satisfying both inequalities, including repeated movement charges in different stages. The initial optimum and each successive overlap-maximizing optimum exist among finite sets, so these are attained path budgets, not an unsupported assertion that an unrelated infimum is attained.

During stage k to k+1 all E operate on k complete cells. Their single buffer gives peak residence k+1=K, and the final S has k+1 cells. Hence W<=K<=K+1; all stage outputs are committed with no residual buffer. The global residence bound is N-1.

For each actual E on adjacent current cells A,B, record exactly

\[
R(P),\qquad
R(P^-)=R(P)-r(A)-r(B)+r(A\cup B),\qquad R(P').
\tag{U11}
\]

Buffer creation serves P. Merged-route submission, release of the old cells, and report preparation serve P^-. Resplit commit serves P'. The final S serves its old partition until the refined partition commits. At entry and throughout this stage, including P_k, P^-, and all buffer repetitions, the denominator is the original U_(k+1). Initial P_2 is normalized by U_2. Thus the exact normalized reported values are the corresponding quantities in (U11) divided by U_(k+1), plus the entry and S values with that same denominator. No bound on normalized transient risk is claimed. Absolute serving risks remain at most H(Y), by concavity, but their original-denominator ratios can be large.

Finally, floor((N-2)^2/4)/(N-3) <= (N-3)/2 for N>=5: at N=5 both sides are 1; for N>=6 it follows from (N-2)^2<=2(N-3)^2. Together with (U10) this proves (U2).

## 7. Limits and remaining work

The construction deliberately uses exact optima, so it has not exploited the slack between U_k and 2U_k. Exact optima may repeatedly move many small cuts. The proof above does not imply that the active blocks have summable total mass, that their sizes have a linear sum, or that factor-2 admissible choices can be substituted while preserving the same compatibility argument.

The desired absolute mass/linear-operation statement remains open in this note. No counterexample to that statement is supplied. In particular neither R3's vanishing-mass fixed-seven-atom example nor an arbitrary-family obstruction is being repurposed as an absolute-resource lower bound.

All source reads, exact entropy computations, optimum selection, overlap maximization, prefix masses, report preparation, candidate comparisons, token records, routing, and log storage remain separate offline costs. Finite existence does not establish low computational cost or a trained neural implementation. This note starts no formal review and claims no external originality.
