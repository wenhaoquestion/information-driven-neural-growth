# R12: an absolute mass bound for uniform sources with arbitrary ordered posteriors

P09-R12-UNIFORM-APPROXIMATE-MASS · RESUME13_AFTER_PAUSE.

**Complete positive endpoint in the frozen uniform domain.** For every N≥5, m_i=1/N and arbitrary 0<x_1<...<x_N<1, there is one finite actual complete path in the original factor-two class with
\[
 \boxed{M<16,\qquad S=N-3,\qquad W\le K.}
 \tag{1}
\]
Thus C=16 is an explicit sufficient absolute constant for M_2. The same uniform-domain witness also has J<16N. No posterior distance from 0 or 1 is assumed. Original unrestricted at-most-k TOTAL denominators, permanent tokens, repeated motion, true buffers and every output capacity are retained.

The construction fixes two endpoint tails once, uses their means only to restrict allowed cuts during part of the path, and later splits those same original atoms by ordinary S. This is not a change of source, a free replacement of physical cells, or an exact-at-every-original-capacity path. The proof is stated and certified only for this round's uniform domain.

## 1. Original quantities and an endpoint Jensen-gap estimate

For any original interval A, put
\[
 H(A)=\sum_{i\in A}m_i h(x_i),\qquad
 G(A)=r(A)-H(A)\ge0,\qquad H_0=H([1,N])>0.
\]
For the empty interval set H=G=r=0. Adding an adjacent atom to a prefix or suffix never decreases G, by entropy concavity.

If all posteriors in A lie in (0,z] with z≤1/2 and their mean is u, concavity with h(0)=0 gives
\[
 H(A)\ge m(A)\frac uz h(z).
\]
Using h(u)≤u[log(1/u)+1] and h(z)≥z log(1/z), one obtains
\[
 \frac{G(A)}{m(A)}
 \le u[\log(z/u)+1]\le z.
\]
The last inequality follows because v[1+log(1/v)]≤1 for 0<v≤1. Therefore
\[
 \boxed{G(A)\le m(A)z\le z.}
 \tag{2}
\]
Reflection x↦1−x gives the analogous estimate on the right. This finite bound includes arbitrarily small positive posteriors.

## 2. A fixed choice of two safe tails controls mass times risk range

Let I_L={i:x_i≤1/2} and I_R={i:x_i>1/2}, respectively a prefix and suffix. Choose the longest prefix A contained in I_L with G(A)≤H0/4; if I_L is empty choose A empty. A singleton ensures existence when I_L is nonempty. Choose the longest suffix B contained in I_R with G(B)≤H0/4, likewise allowing an empty side.

The tails are disjoint and fixed for the whole construction. Let C be the remaining central interval and define
\[
 G=G(A)+G(B)\le H_0/2,\quad
 \beta_L=m(I_L\setminus A),\quad
 \beta_R=m(I_R\setminus B),\quad
 \beta=\beta_L+\beta_R=m(C).
 \tag{3}
\]
For the uniform source beta is exactly the number of retained core atoms divided by N.

If beta_L>0, let z be the first excluded left-half posterior. The prefix obtained by adjoining that atom to A is unsafe, so (2) gives
\[
 H_0/4<G(A^+)\le z,\qquad H_0<4z.
\]
All remaining left-half core atoms have posterior between z and 1/2. Thus
\[
 H_0\ge\beta_L h(z)
 \ge\beta_L z\log(1/z),\qquad
 H_0\ge\beta_L z\log2.
\]
It follows that
\[
 \beta_L\log(1/z)<4,\qquad
 \beta_L\log\frac{\log2}{H_0}
 <4+\beta_L\log(1/\beta_L).
\]
A zero remaining-side mass contributes zero and requires no excluded atom. Reflect the argument for the right side and use t log(1/t)≤1/e on [0,1]. We obtain the new global estimate
\[
 \boxed{\beta\log\frac{\log2}{H_0}\le8+\frac2e.}
 \tag{4}
\]
A long possible logarithmic risk range therefore forces a small core on which internal boundaries can move. No uniform lower bound on H0 or on posterior endpoint distance is used.

## 3. Two-tail compression preserves the original capacity budget

Form a fixed mathematical compressed source whose atoms are A if nonempty, each core atom individually, and B if nonempty. Let q be its number of atoms. Each has its actual original mass and mean posterior. These means are strictly ordered and interior. Define V_k as the compressed unrestricted at-most-k TOTAL optimum for 1≤k≤q. Its intrinsic all-singletons risk is
\[
 H_c=V_q=H_0+G\le3H_0/2.
 \tag{5}
\]
A compressed interval partition has exactly the same mass, first moment and entropy risk when expanded into its original atom blocks.

For every original capacity satisfying 2≤k≤min(q,N−1),
\[
 \boxed{U_k\le V_k\le U_k+G\le\tfrac32U_k.}
 \tag{6}
\]
No original U_1 or U_N is needed. Also V_2≤log2 whenever q≥2.

The lower inequality follows because a compressed partition is an original partition. For the upper inequality, use the accepted interval-representative theorem for the original unrestricted U_k. Its proof is the fixed-report affine binary log-loss assignment, ordered by report, followed by refitting; strict concavity permits exact k cells. This establishes an interval representative without redefining U_k or changing a physical history.

Take such an original optimum. If it has no cut strictly inside A, A already belongs wholly to one cell and nothing is changed. Otherwise add A's right interface if absent, then remove every cut strictly inside A. At least one cut is removed and at most one is added, so the number of cells does not increase. To assess risk, first overlay the interface, a refinement that cannot increase risk; then merge the resulting fragments inside A. Their total risk is at least H(A), so this raises risk by at most G(A). Repeat on B. Its interface is outside A's interior, so it does not undo the first restriction. There are at most k final cells and total risk at most U_k+G(A)+G(B).

This partition respects both tails and is therefore a compressed candidate. If exact k cells are required, split at unused compressed gaps; k≤q guarantees enough gaps and refinement lowers risk. This proves (6).

These overlay/merge steps are offline comparison objects, not free S/E actions or free token deletions. Only endpoint tails have been compressed: the one-interface-versus-at-least-one-deleted-cut argument is not asserted for arbitrary interior blocks.

## 4. Actual complete path on the fixed compressed cut set

First assume q≥5, so the accepted R6 source-size hypotheses apply. Choose one exact compressed two-cell optimum as the single free physical P2. It is a continuous original two-cell state and (6) gives R(P2)≤3U2/2.

At an actual anchor a, retain its particular exact compressed output P_a with risk V_a. If there is an integer
\[
 a<b\le q-1,\qquad U_b<V_a/2,
 \tag{7}
\]
choose the first such b. This tests the original U_b against the risk of the retained state; it does not use V_b as a service denominator.

The accepted R6 theorem applies to arbitrary a<b and each fixed actual exact old state on this one compressed source. It supplies a compressed exact b-cell target with minimum ordered-injection cost at most
\[
 \frac{\beta_c}{2},\qquad
 \beta_c=1-w_1-w_q\le\beta,
 \tag{8}
\]
where w_1,w_q are the endpoint compressed masses. If both selected tails are nonempty, beta_c=beta; if only one is nonempty, the other endpoint is a retained core atom, and the inequality is even smaller.

Choose a true minimum ordered injection into the selected target. Its unmatched target cuts lie outside every old token's closed movement span: otherwise assigning that token to an unmatched site would strictly reduce its distance, and sorting the new injection cannot increase total mass-coordinate distance. This is the accepted R4/R6 avoidance fact.

At each intermediate capacity t=a+1,...,b−1, create one unmatched target boundary by S. These real outputs refine the same actual P_a, so the first-event rule implies
\[
 R(P_t)\le V_a\le2U_t.
 \tag{9}
\]
At stage b−1→b, move the old anchor tokens to their injection targets, right movers from right to left and then left movers from left to right. The early-born tokens stay fixed. Ordered targets and avoidance make each E a legal merge/re-split with the same permanent token, without crossing a neighbor. Finish with the stage's one S at the remaining unmatched cut.

The resulting actual state is the chosen compressed exact target, now retained as the next anchor. Its risk obeys
\[
 V_b\le U_b+G\le\tfrac32U_b<\tfrac34V_a.
 \tag{10}
\]
Its original quality follows from (6). The epoch pays at most beta/2 and uses one S per intervening stage. These charges include every repeat by the same token in later epochs.

If there is no next event (7), add unused compressed cuts by S through capacity q−1. Their risks remain bounded by (9). If q≤N−1, one S at capacity q adds the sole missing compressed boundary and reaches all compressed atoms as cells, of risk H_c≤3H0/2. At every later original capacity, split any remaining original nonsingleton cell once. Such refinements have risk at most H_c≤2U_k. If q=N, the already reached q−1=N−1 is the requested endpoint, and no capacity-q output or action is invented.

The same actual outputs and token identities are retained throughout; no initial state is chosen again and no favorable pieces from different histories are combined.

## 5. Count the paid epochs and close the constant

Let L_* be the actual number of reconstruction epochs. All anchor risks are at least H_c, while every paid transition strictly multiplies them by less than 3/4. Hence
\[
 L_*\le\frac{\log(V_2/H_c)}{\log(4/3)}.
\]
This includes the zero-epoch case. By (4), (5), (8) and V_2≤log2,
\[
 \begin{aligned}
 M
 &\le\frac{\beta L_*}{2}\\
 &\le\frac{\beta\log(V_2/H_c)}{2\log(4/3)}
 \le\frac{\beta\log((\log2)/H_0)}{2\log(4/3)}\\
 &\le C_*:=\frac{8+2/e}{2\log(4/3)}<16.
 \end{aligned}
 \tag{11}
\]
This is the cost of the one constructed finite history, not merely an infimum or an incompatible sum of endpoint costs.

For the last purely analytic comparison, e>2 and
\[
 \log x\ge\frac{2(x-1)}{x+1}\quad(x\ge1)
\]
give C_*<9/(4/7)=63/4<16. The logarithmic inequality follows by differentiating the difference: its derivative is (x−1)²/[x(x+1)²]≥0 and the difference vanishes at 1. No numerical evaluation is used.

## 6. Small compressed sources

The R6 theorem is not invoked outside q≥5.

- If q=1, the whole source is one safe block with risk H_c≤3H0/2. Choose any original two-cell refinement once for free and use S only thereafter.
- If q=2, start with the two compressed blocks and refine only by S.
- If q=3, start with an exact compressed V_2 state, then the capacity-3 S supplies its missing compressed boundary; afterward refine the original atoms by S.
- If q=4, start with an exact compressed V_2 state, whose one cut is c in {1,2,3}, and choose an exact compressed V_3 target with two cuts. If c is among them, just split at the other. Otherwise move the old token to a nearest target with one E, then add the other cut with S. The unmatched cut is outside the movement span. In this three-site universe the move crosses one compressed atom and costs at most 1. At capacity 4, add the last compressed boundary; then use S only.

For q=1,2 all states refine a risk-H_c partition. For q=3,4 the early exact compressed outputs satisfy (6), and subsequent states have risk at most H_c. Since N≥5, every described small-q stage lies in the original required range. These histories have M≤1<16. Together with (11), they prove (1) for every source.

There are exactly N−3 S actions, one at every stage from 2 to N−1. In the uniform source every nontrivial E crosses at least one original atom and pays at least 1/N, so the same actual history satisfies
\[
 J\le NM<16N.
 \tag{12}
\]
This uniform-domain corollary does not restore the false general-source linear-J claim.

## 7. Original physical states and full cost accounting

Compressed blocks are offline restrictions on allowed cut sites, not additional live cell objects or changes to the original indivisible atoms. Before tail release, every serving cell is a union of whole compressed blocks and hence a real original interval. An E crossing a block pays exactly the sum of its constituent original masses. After release, those original atoms are separated solely by ordinary S actions.

At a rebuild stage K=b there are b−1 complete cells before S. Each E has the resident sequence
\[
 b-1,\ b,\ b,\ b-1,\ b-2,\ b-1,\ b-1,
\]
then the final S reaches b cells. The small-q actions and all ordinary split stages also satisfy W≤K, within the permitted W≤K+1. No output leaves a transaction or buffer open.

For the actual adjacent A,B and actual re-split A',B' at each E, report
\[
 R(P),\quad R(P^-)=R(P)-r(A)-r(B)+r(A\cup B),\quad
 R(P')=R(P)-r(A)-r(B)+r(A')+r(B').
\]
Buffer creation serves P; merged routing, old-cell release and report preparation serve P^-; re-split submission serves P'. S serves its old state until refinement commits. Every stage-entry and E/S/buffer service state uses the original new-stage U_K>0, including true merges of fewer cells; initial P2 alone uses U2. Neither V_K nor a smaller-cell-count original optimum is substituted. No transient risk ceiling is proved or imposed.

All chosen targets and injections are finite selections. The model retains its original atoms and permanent ordered tokens, including early-born tokens and any subsequently moved identities. There is no free global replacement, token deletion, restart, neighbor crossing, or uncharged reverse movement.

Source reading, normalization, prefix statistics, exact maximal-tail predicates, original/compressed optimum comparisons, rejected candidates, precision, injection choice, routing writes, refitting, reporting, token records, logs and storage are separate costs. A finite existence specification and small M/J do not establish a cheap optimizer or neural-network training advantage.

## 8. An auxiliary simultaneous approximate-output lemma

The third participating author supplies an additional, nonessential local result. Around any exact original interval optimizer with cell means q_j, freeze the boundary separating means at most 1/2 from means above 1/2. Simultaneously shift low-side boundaries left and high-side boundaries right, preserving nonempty ordered cells. Coordinatewise monotonicity of interval means gives the risk-increase certificate
\[
 R(P')-U_k\le\frac1N\sum_j t_j
      |h(q_{j+1})-h(q_j)|,
 \tag{13}
\]
where the midpoint boundary is omitted and t_j are the directed integer displacements. A budget at most eta U_k supplies a (1+eta)-approximate output.

Independent bounds on each displacement—retaining at least one atom in its donor and receiving at most eta times the recipient's original size—give a Cartesian family of these outputs with an actual monotone repair of cost M=Σ_j t_j/N≤eta and M<1. The author note proves the nonempty geometry and actual E schedule, including all service states. This is a same-capacity result and is not summed to obtain (1); the global theorem instead uses the fixed safe-tail construction.

## 9. Scope and provenance

The positive endpoint is uniform masses with arbitrary strictly ordered interior posteriors, exactly as frozen. Near-half pure-S examples, fixed interior ranges, the previous O(log log N) clock and the full-exact endpoint-rank bound are not presented as this result.

R6 supplies its accepted arbitrary-capacity exact-target transport and physical minimum-injection schedule on the one fixed compressed source. The new pieces are the endpoint entropy budget, the no-extra-cells comparison (6), the core-mass times risk-range estimate (4), and their original-U_k 3/4 anchor clock. The actual outputs are original-factor-two; exactness is required only at selected restricted-source anchors. R11's exact-at-every-original-capacity obstruction is therefore respected.

No separate conclusion for nonuniform sources, external originality, full historical final review or practical quality/scale/total-cost is declared in this frozen uniform batch. Scientific numerical evaluation, enumeration, scans, sampling, simulation, training, external search, installation, payment and upload are all zero. Old deliveries and global control/chat files are unchanged, and no successor is opened.

