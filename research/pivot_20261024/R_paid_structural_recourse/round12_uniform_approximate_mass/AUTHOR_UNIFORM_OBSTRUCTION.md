# R12 author development: simultaneous approximate-output escape

Participating author contribution to P09-R12-UNIFORM-APPROXIMATE-MASS. This is not an independent review. The full absolute-constant question remains open in this contribution. No uniform mass-divergent family, positive universal constant, or failure of all pure-S paths is claimed.

The substantive new result below is a simultaneous, capacity-preserving family of approximate outputs around each exact interval optimizer. Its admission test is an entropy-gradient budget, rather than a separate restriction at each moved boundary. A convenient independent box has an actual one-direction E realization of moved mass less than one. This constrains any proposed lower obstruction: the full target set contains all these outputs, even though only its exact optimizer was used to describe them. It does not supply compatible choices at different capacities.

## 1. Inputs and source use

The live path `research/continuous_20261012/STOP.json` was checked at entry and was absent. The frozen R12 QUESTION, OPERATION_PROTOCOL, DISPATCH_MESSAGE and DISPATCH were read. Bounded prior reads were R11 COORDINATOR_ACCEPTANCE, RESULT_ZH and FAILED; R10 COORDINATOR_ACCEPTANCE and THEORY sections 2 and 4; and R6 COORDINATOR_ACCEPTANCE.

The only inherited mathematical fact needed below is the accepted interval-optimizer bridge: the original unrestricted deterministic at-most-k optimum U_k has an exact-k continuous optimizer for strictly ordered interior binary posteriors. This fact is explicitly used in the accepted R10 THEORY, section 2. No continuous-class replacement of U_k occurs here. R10's single-atom escape is a comparison baseline, not a claimed new result. The simultaneous polytope, gradient budget, independently selectable box, and its physical E realization are proved here.

R11 explains why a rigid exact grid is insufficient for an all-approximate obstruction. R6 supplies only the known O(log log N) baseline, which is not improved to a global constant here. R10 section 4 excludes the already-known uniform reweighting of the R9 posteriors; no cloning or inherited rigidity assertion is used.

## 2. Coordinatewise interval-average monotonicity

Write

\[
 \bar x[l,r]=\frac1{r-l+1}\sum_{i=l}^r x_i
 \qquad(1\le l\le r\le N).
\]

If both intervals are nonempty, l'≤l and r'≤r imply

\[
 \bar x[l',r']\le\bar x[l,r]. \tag{1}
\]

If r'<l, every atom in the first interval precedes every atom in the second. Otherwise, remove the suffix [r'+1,r] from [l,r], which cannot increase the average, and then add the prefix [l',l−1], which also cannot increase it. The reversed-endpoint version gives the reverse inequality. This proof explicitly allows the two intervals to have different lengths. No assertion that a left shift preserves cell size is used.

## 3. An entire simultaneous-shift polytope

Fix 2≤k≤N−1 and an exact continuous optimizer P of the original U_k. Its cuts, lengths, means and mean entropies are

\[
 0=b_0<b_1<\cdots<b_{k-1}<b_k=N,\quad
 a_j=b_j-b_{j-1},\quad
 q_j=\bar x[b_{j-1}+1,b_j],\quad h_j=h(q_j).
\]

Thus R(P)=N^{-1}Σ_j a_jh_j=U_k. The q_j are strictly increasing. Let s be the number of means q_j≤1/2; s can be 0 or k.

Choose integers t_j≥0 for every internal edge except the edge s when 0<s<k. Set t_0=t_k=0 and, if it is internal, t_s=0. Define

\[
 b'_j=\begin{cases}
 b_j-t_j,&j<s,\\
 b_j,&j=s,\\
 b_j+t_j,&j>s.
 \end{cases} \tag{2}
\]

The middle case exists only for an internal s. Require only the genuine geometry constraint 0=b'_0<b'_1<⋯<b'_k=N. Let P' be the resulting exact-k partition. Every low-mean cell has both endpoints weakly shifted left, so (1) gives q'_j≤q_j≤1/2 for j≤s. Every high-mean cell has both endpoints weakly shifted right, so q'_j≥q_j>1/2 for j>s. Consequently h(q'_j)≤h_j on either side.

The new lengths are a_j+t_{j-1}−t_j for j≤s and a_j+t_j−t_{j-1} for j>s. Multiplying these lengths by the bounds h_j and telescoping yields

\[
\boxed{
 R(P')-U_k\le B_P(t):=
 \frac1N\left[
 \sum_{j=1}^{s-1}t_j(h_{j+1}-h_j)
 +\sum_{j=s+1}^{k-1}t_j(h_j-h_{j+1})
 \right].} \tag{3}
\]

All coefficients are nonnegative. Empty sums are zero. In particular,

\[
 B_P(t)\le\eta U_k
 \quad\Longrightarrow\quad R(P')\le(1+\eta)U_k. \tag{4}
\]

Taking η=1 gives genuine original factor-two outputs. Equation (3) is valid for all feasible simultaneous shifts in (2), including shifts outside the independent box below. A small entropy difference can therefore permit a large displacement without violating this sufficient risk budget. There is no claim that (3) is a necessary condition for admissibility.

The central edge is frozen because entropy changes direction at 1/2. The proof neither assigns an entropy-gradient coefficient to that edge nor silently moves it.

## 4. An independent box and exact actual repair cost

For any η≥0, the following separate integer ranges guarantee feasibility and the desired approximation:

\[
\begin{aligned}
0\le t_j&\le\min\{a_j-1,\lfloor\eta a_{j+1}\rfloor\},&&j<s,\\
0\le t_j&\le\min\{\lfloor\eta a_j\rfloor,a_{j+1}-1\},&&j>s.
\end{aligned} \tag{5}
\]

These choices are independent. On the low side, the original donor j retains at least one of its own atoms because t_j≤a_j−1, and cell j receives t_{j-1}≤ηa_j atoms. Thus its final length is positive and at most (1+η)a_j. On the high side the original donor j+1 retains at least one atom, and recipient j receives t_j≤ηa_j atoms. This proves simultaneously that every cell remains nonempty and

\[
 r(P'_j)\le(1+\eta)\frac{a_j}{N}h(q_j),
 \qquad R(P')\le(1+\eta)U_k. \tag{6}
\]

No conditional selection of one boundary after another is hidden in (5): every point of the Cartesian product is valid. In particular, for η=1 its cardinality is exactly

\[
 \prod_{j<s}\bigl(1+\min\{a_j-1,a_{j+1}\}\bigr)
 \prod_{j>s}\bigl(1+\min\{a_j,a_{j+1}-1\}\bigr). \tag{7}
\]

Distinct parameter vectors give distinct cut sets, so (7) counts different accepted outputs, without enumeration or any numerical risk evaluation.

Every output in the larger feasible polytope (2) has an actual monotone E realization from P: execute the nonzero left moves in increasing edge order, then the nonzero right moves in decreasing edge order. During a left move, its left neighbor is already at its final location and its right neighbor remains strictly to its right; target feasibility supplies the first strict inequality, and b'_j≤b_j supplies the second. The right-moving argument is the reflection. The middle edge is never moved. Every operation is therefore a real adjacent merge/re-split of the existing permanent token. No token crosses, is replaced, or is relabeled.

Each token moves once or not at all, and the exact moved mass is

\[
 M(P\rightsquigarrow P')=\frac1N\sum_{j\ne s}t_j,
 \qquad J(P\rightsquigarrow P')=\#\{j:t_j>0\}. \tag{8}
\]

For the box (5), the donors on the low side are cells 1,…,s−1 and those on the high side are cells s+2,…,k, with the evident endpoint modifications when s=0 or k. They are pairwise distinct; each donor retains an atom. Hence M<1. The recipients used by the η constraints are also pairwise distinct, giving M≤η. Therefore

\[
 \boxed{M(P\rightsquigarrow P')\le\eta\quad\hbox{and}\quad
 M(P\rightsquigarrow P')<1.} \tag{9}
\]

Any intermediate completed geometry is another feasible partial vector of the same signs, with coordinatewise smaller t. Thus the budget in (3) cannot exceed that of the final vector. Under (4), all completed geometries in this repair are themselves (1+η)-approximate relative to the same original U_k. This observation does not impose a bound on the transient true merge state.

## 5. Exact protocol scope

The repair is capacity preserving and uses no S. It can be appended within a stage that has already performed its unique S and reached the reference P, or used as a local structural path in its own right. It does not by itself justify obtaining the reference optimizer cheaply or selecting reference optimizers compatibly over capacities.

With k complete cells and stage capacity K≥k, each E uses the protocol's sole merge buffer, so W≤k+1≤K+1. At every E, if its adjacent cells are A,B, the reports are the actual R(Q), R(Q^-)=R(Q)−r(A)−r(B)+r(A∪B), and R(Q'). Buffer creation still serves Q; merge routing and releases serve Q^-; final commit serves Q'. All are normalized by the actual new-stage original U_K. A completed repair carried out at capacity k uses U_k throughout. The transient merge risk is finite and is not asserted to satisfy a factor-two ceiling. The fixed protocol has no such ceiling.

The E cost in (8) includes every crossed uniform atom. There are no reverse moves, rollbacks, or uncharged token births in this local repair. If an earlier or later portion of a full history moves the same atoms again, those later fees remain chargeable; (9) cannot be reused as a global amortization argument.

## 6. Consequences for attempted obstructions and remaining gap

Any lower-bound argument that starts from a selected exact optimizer must allow the full family (2)–(4), and in particular every independent-box target (5) with η=1. The single-atom escape of R10 is recovered as a special case; the new content is simultaneous freedom and its shared entropy-gradient budget. The conclusion is not restricted to unique exact optimizers: each exact optimizer separately supplies such a family inside the original all-approximate target set.

The box can degenerate when donors are singletons, and the central edge is exempt. No claim that every exact grid has broad freedom is made. Nor does broad local freedom prove a compatible nested path: the means, entropy gradients, center index s and boxes all change with capacity. Summing (9) across stages would give only a linear bound, so this author does not present it as progress to a global constant by itself.

An elementary attempted C=0 obstruction with many near-zero atoms, two central soft atoms and many near-one atoms is not accepted: a centered exact P2 can be incompatible with isolating the two central atoms together, but the initial P2 in F_2 is free to be a biased factor-two output. One can often keep the two soft atoms on the same side and then isolate them by S. Thus a calculation based only on the centered exact initializer does not quantify over the required class. This diagnosis is retained as a failed route, without claiming a theorem for all parameter choices of that construction.

No clone of a nonuniform source has been used. In particular, changing masses into multiplicities would introduce new capacities and new cuts inside each block; none of their all-approximate obligations may be assumed from an old source.

## 7. Resource and status declaration

This contribution is purely analytic. Scientific numerical risk evaluations, candidate enumeration, scans, sampling, simulation, training, external search, installation and upload are all zero. Formula (7) is an analytic product, not an enumeration run. Source-file reads and writing this author note are administrative operations.

Finding an exact reference optimizer, obtaining prefix data, certifying comparisons, choosing shifts, evaluating and reporting risks, routing atoms, refitting reports, and storing tokens/logs are separate costs. No cheap-search or neural-training conclusion is drawn. The complete uniform full-path constant, a uniform all-history divergent family, and a genuine positive lower bound on M_2 remain unresolved by this author contribution.
