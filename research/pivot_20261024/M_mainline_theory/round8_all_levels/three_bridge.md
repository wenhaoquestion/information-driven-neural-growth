# M8: a common-refinement bridge at the three-cell level

Analytical subtask, 2026-10-25. No numerical computation, old-certificate rerun, or M1–M7 proof re-audit. These are complete-chain upper and refinement-compatibility lemmas, not a claim that the full M8 sharp order is closed.

Subsequent resolution: the same-half triple merge and global construction are proved in [full_upper.md](full_upper.md), which establishes the universal O(sqrt L) upper bound. The intermediate obstructions below remain valid and concern strategy restrictions, not that unrestricted bound.

## 1. Model and notation

There are six distinct interior binary posterior probabilities, masses p_i>=gamma summing to one, and arbitrary noncontiguous deterministic hierarchy cells. Let R(Pi) be total Shannon risk, H0 the original Bayes baseline, and U_k the flat optimal total risk at at-most capacity k, k=2,3,4,5. All denominators retain H0. Write

\[
L=\log(1/\gamma),\qquad
A_L=1+\frac{L+1}{\log2},\qquad
r=\frac{U_2}{U_3},\qquad p=\frac{U_3}{U_5}.
\]

Thus r,p>=1. The accepted scalar Bernoulli-report argument allows selecting contiguous flat optima at any fixed capacity: report differences are affine and strictly ordered in the posterior, and optimal cells can be assigned to their nearest report. This construction fact does not restrict the allowed comparison hierarchies.

## 2. A complete chain from a common refinement of flat two and flat three

**Lemma.** There is one exact 2/3/4/5 chain with total-risk price at most

\[
\boxed{\max\{U_2/U_3,U_3/U_5\}=\max\{r,p\}.} \tag{1}
\]

**Proof.** Choose contiguous flat optima P2 and Q3. In the ordered six-point path, P2 has one cut and Q3 has two. Their common refinement W has at most four nonempty cells, because the union contains at most three cuts. W refines both and therefore

\[
R(W)\le R(Q_3)=U_3.
\]

It has at least three cells since it refines Q3. Select an exact-three partition T3 between W and P2: if W has three cells, take T3=W; if it has four, merge two W-cells lying inside one P2-cell. Such two cells exist because W has four cells while P2 has two. Then

\[
W\preceq T_3\preceq P_2,
\qquad R(T_3)\le R(P_2)=U_2.
\]

If W has four cells, take it as T4. If it has three, refine one nonsingleton W-cell to obtain exact-four T4. Finally split a nonsingleton T4-cell to obtain exact-five T5. The six atoms guarantee these splits exist. All splits decrease total entropy risk, so

\[
R(P_2)=U_2,\quad R(T_3)\le U_2,
\quad R(T_4)\le U_3,\quad R(T_5)\le U_3.
\]

These are a single nested chain. Its four ratios are bounded by

\[
1,\quad U_2/U_3,\quad U_3/U_4,\quad U_3/U_5.
\]

Since U4>=U5, (1) follows. Original masses and H0 were not changed. Exact capacities are feasible in the at-most model, and each pair of adjacent partitions is compatible by construction. \(\square\)

The improvement is that the finest-level bound is U3/U5, not the product U2/U5. Refining the common cut structure protects the four- and five-cell risks from the larger coarse U2 scale.

## 3. An alternative complete chain through the exact flat-three optimum

Any aggregate partition can be coarsened into at most two groups by whether its cell means are <=1/2 or >1/2. The accepted tail-entropy calculation, applied to the entire left group with maximum mean x*<=1/2, gives

\[
R(\text{left group})
\le\left(1+\frac{L+1}{\log(1/x_*)}\right)
\sum_{i\in\text{left group}}m_i h(x_i)
\le A_L H_{\rm left}.
\]

Reflection gives the same inequality for the right group. Aggregate masses are at least gamma and preserve their original scale. If one group is empty, split the nonempty group along whole input cells to obtain exactly two coarse cells; this only lowers risk.

Apply this grouping to a flat-three optimum Q3. Retain Q3, use the two-group coarsening at capacity two, and refine Q3 arbitrarily to four and five. This one chain has price at most

\[
\max\left\{A_L/r,p\right\}. \tag{2}
\]

Combining (1) and (2) by choosing the better complete chain yields

\[
\begin{aligned}
\tau_{2345}
&\le\min\{\max(r,p),\max(A_L/r,p)\}\\
&=\max\{p,\min(r,A_L/r)\}\\
&\le\boxed{\max\{U_3/U_5,\sqrt{A_L}\}.}
\end{aligned} \tag{3}
\]

This is a finite-parameter source-sensitive bound for the full four-level objective, not a separately chosen 2/3 and 3/4/5 hierarchy. It gives the target O(sqrt L) bound whenever U3/U5=O(sqrt L). In particular, if U3/U5<=sqrt(A_L), then the explicit finite bound is tau2345<=sqrt(A_L).

The result leaves sources with U3/U5 much larger than sqrt L. Neither old flat2 refinement alone nor simply attaching a two-group coarsening to an M7 chain resolves that remaining regime: the latter would multiply the middle risk inflation by A_L.

## 4. Simultaneously optimal refinements inside a fixed 3+3 coarse partition

The following is a separate exact compatibility lemma. It concerns refinements of a fixed coarse partition; it does not assert that these refinements are globally near-optimal.

**Lemma.** Let P2 be any two-cell partition whose cell sizes are 3+3. Its individually best exact-three, exact-four, and exact-five refinements can be selected as one nested chain.

For each triple T_j, write

\[
d_j=D(T_j),\qquad r_j=\min_{a,b\in T_j}d_{ab},
\qquad j=1,2.
\]

Its best excess-risk values at local capacities 1,2,3 are d_j,r_j,0. A minimizing pair at local capacity two may be retained while splitting the rest, so these three local partitions form a chain. The accepted strict three-point Jensen inequality gives d_j>2r_j; equivalently the two successive gains

\[
g_{j,1}=d_j-r_j,\qquad g_{j,2}=r_j
\]

satisfy g_{j,1}>=g_{j,2}. The inequality holds after sorting the three posteriors within the triple; global contiguity of P2 is unnecessary.

Starting from the two unsplit triples, order the four gains in nonincreasing order, resolving ties so that each first gain precedes its second. Because each within-triple sequence is nonincreasing, the first m gains form a feasible allocation of m additional cells. No alternative feasible allocation can have larger total gain than the m largest gains. Hence after m=1,2,3 steps, the resulting partitions simultaneously minimize excess risk among all P2-refinements of total capacities 3,4,5. The local chains ensure these choices are nested, and adding the same original H0 to all costs preserves total-risk optimality.

This identifies no internal three/four/five compatibility obstruction when the fixed coarse cells each contain three original atoms. The remaining challenge is quantitative comparison of the restricted refinement risks with the global U3,U4,U5. Coarse shapes 2+4 and 1+5 can additionally contain an internal quartet or larger refinement conflict; no claim for them is made here.

## 5. A new obstruction to retaining the cheapest first merge through capacity two

The following five-aggregate statement would have extended the accepted M7 continuation lemma: after retaining a globally cheapest first merge, find a single continuation with R3=O(K)H and R2=O(L)H, where H is the original five-aggregate entropy and K=1+(L+1)/log(L+1). The R2 assertion is false, even without imposing any bound at capacity three.

This is an auxiliary five-aggregate counterexample to a proposed continuation lemma. It is not a six-state lower bound for the four-level objective, and is not substituted for one.

**Proposition.** There are five positive-mass aggregates, each mass at least gamma, with distinct interior binary means and a unique cheapest pair, such that every at-most-two coarsening retaining that pair has total risk omega(L H).

**Construction.** Let L tend to infinity and set

\[
w=e^{-L},\qquad s=\sqrt{L\log L},\qquad
\rho=\sqrt{\log L/L}=s/L,\qquad
\eta=e^{-s},\qquad \delta=2/s,
\]
\[
v=\frac{2we^s}{L},\qquad
a=\frac{1-v-2w}{2},\qquad \varepsilon=w^2.
\]

The ordered atoms A,E,C,D,B have respectively

\[
(m_A,m_E,m_C,m_D,m_B)=(a,v,w,w,a),
\]
\[
(x_A,x_E,x_C,x_D,x_B)
=(\varepsilon,\eta,\delta,1-\delta,1-\varepsilon).
\]

For all sufficiently large L these means are strictly ordered in (0,1), the masses sum to one, and their minimum is exactly gamma=w. In particular L is the actual log inverse minimum mass, with no renormalization or padding.

We use the elementary expansion, valid whenever z/M tends to zero,

\[
M h(z/M)=z\log(M/z)+z+O(z^2/M). \tag{4}
\]

The same formula applies to minority label mass after reflection. Since v eta=2w/L, the total original entropy satisfies

\[
\begin{aligned}
H&=2a h(\varepsilon)+v h(\eta)+2w h(\delta)\\
&=o(w\rho)+(2+o(1))w\rho
  +(2+o(1))w\rho\\
&=(4+o(1))w\rho. \tag{5}
\end{aligned}
\]

Here the last contribution follows from log s=(1/2+o(1))log L. In particular H=o(w).

Write J(X,Y) for the excess risk of merging original atoms X and Y. Applying (4) to the ten pairs gives the following exhaustive leading terms:

| Pair | Merge excess |
|---|---:|
| A,E | (2+o(1))w |
| E,C | (2+o(1))w |
| C,D | (2 log 2+o(1))w |
| A,C and D,B | (2+o(1))w/rho |
| A,D and C,B | (1+o(1))wL |
| E,D | (1+o(1))ws |
| E,B | (1+o(1))vL |
| A,B | log 2+o(1) |

For clarity, the two potentially competing small gaps can be checked directly. In AE the minority label mass is a epsilon+v eta=(2+o(1))w/L and the total mass tends to 1/2, giving merged risk (2+o(1))w. In EC the minority label mass and total mass are

\[
z=\frac{2w}{s}(1+\rho),\qquad
M=v+w=(1+o(1))v,
\]

so log(M/z)=s+log rho−log(1+rho)+o(1)=(1+o(1))s; the merged risk is again (2+o(1))w. The original entropies subtracted from both merged risks are o(w), by (5). The central pair has exactly the excess

\[
J(C,D)=2w[\log2-h(\delta)].
\]

All other table entries follow from minority label masses respectively 2w/s, w, w, v, or an exactly balanced constant-mass pair. Their original entropy subtraction is negligible on the displayed scales. Since 2 log2<2 and rho tends to zero, CD is the unique globally cheapest pair for all sufficiently large L.

**The forced two-cell risk.** Retain CD and write G=C union D; then m_G=2w and x_G=1/2. The four remaining indivisible aggregates are A,E,G,B. Among their seven unordered exact-two partitions, the only two that keep A and B separated and do not put E with B are

\[
B\mid AEG,\qquad AE\mid GB. \tag{6}
\]

Each has total risk (1+o(1))wL. For the first, AEG has total mass tending to 1/2 and label mass a epsilon+v eta+w=(1+o(1))w. For the second, GB has mass tending to 1/2 and minority label mass w+a epsilon=(1+o(1))w, whereas R(AE)=(2+o(1))w is negligible.

Every other exact-two partition puts either A and B together or E and B together. Merging cannot decrease a cell's total entropy risk when an extra atom is added: concavity gives R(S union T)>=R(S)+R(T)>=R(S). Thus such a partition has risk at least R(AB)=log2+o(1) or R(EB)=(1+o(1))vL. Both are omega(wL), since v/w tends to infinity and wL tends to zero. The one-cell partition also contains AB and obeys the former bound. Consequently the best at-most-two coarsening retaining CD is

\[
\inf_{P_2\text{ coarsens }\{A,E,CD,B\}}R(P_2)
=(1+o(1))wL. \tag{7}
\]

Combining (5) and (7),

\[
\frac{\inf R(P_2)}{L H}
=\frac{1+o(1)}{4\rho}\longrightarrow\infty.
\]

This proves the proposition. The obstruction persists irrespective of the chosen intermediate three-cell layer. It therefore rules out the stated O(L)H continuation even if a common three-cell layer were free to be selected optimally.

It does not contradict the accepted M7 continuation: the particular three-cell partition AE|CD|B has risk (2+2 log2+o(1))w, which is O(KH). Without retaining CD, the two-cell partition AEC|DB has risk (4+o(1))w/rho. Thus the difficulty is specifically the fixed central merge's survival down to capacity two. These comparisons are auxiliary total-risk calculations and do not assert values for any six-state flat denominator.

## 6. A compatible repair for the large coarse-ratio regime

The root agent supplied the following repair; this subtask checked its common-three-cell and exact-capacity details. Write b=U3/U4, retaining r=U2/U3, p=U3/U5 and A_L from Section 1. Then one complete four-level chain satisfies

\[
\boxed{\tau_{2345}\le
\max\{A_L/r,\ 1+A_L/p,\ b,\ 1\}.} \tag{8}
\]

To construct it, fix a globally cheapest original pair e and select a contiguous flat-three optimum P. If P contains e, choose a four-cell refinement of P still retaining e and then the five-cell partition consisting of e and four singletons. Half-grouping the three P-cells supplies capacity two. This gives the stronger bound max(A_L/r,b,1).

Otherwise use the accepted endpoint-peeling exchange: if an endpoint of e is a singleton P-cell, a flat-three optimum containing e can be obtained, returning to the preceding case. We may therefore assume that e crosses two nonsingleton P-cells. Six original atoms and three cells leave only shapes 222 and 321. In shape 222 choose the third P-pair f, disjoint from e. In shape 321 choose the two atoms in the triple remaining after its endpoint belonging to e is removed. These are disjoint from e. In the first case cheapestness and the two other pair costs imply

\[
H_0+d_f+d_e\le U_3.
\]

In the second case the accepted endpoint-removal inequality gives D(triple)−d_f>=d_e, and yields the same bound. Let g,h be the two remaining singleton atoms. Thus

\[
Q_4=\{f,e,g,h\},\qquad R(Q_4)=H_0+d_f+d_e\le U_3,
\]

and its five-cell refinement S5 retaining only e has risk U5.

Keep f as one cell, and half-group the remaining three aggregate cells e,g,h into at most two cells. If necessary split a group along whole Q4-cells to obtain exactly three cells overall. The resulting P3 satisfies

\[
\begin{aligned}
R(P_3)&\le R(f)+A_L[U_5-H_f]\\
&=d_f+H_f+A_L[U_5-H_f]\\
&\le d_f+A_L U_5\le U_3+A_L U_5,
\end{aligned}
\]

where H_f is the sum of the two original entropy contributions in f.

This P3 has a compatible two-cell coarsening of risk at most A_L R(Q4). If e,g,h occupy both halves, merge f into the half-group matching its centroid. This is exactly the full half-grouping of Q4. If e,g,h occupy only one half and f the other, merge the two split residual groups, leaving f separate. If all four Q4-cells occupy one half, any two-cell coarsening of P3 has risk at most the risk of their single merged cell, and the same half-group estimate bounds that by A_L R(Q4). Every case gives exactly two cells and retains the same P3.

Hence R2<=A_L U3, R3<=U3+A_L U5, R4<=U3 and R5=U5, proving (8). In particular, when r,p>=sqrt(A_L) and b<=sqrt(A_L), this chain has price at most 1+sqrt(A_L). No independent coarse/fine chains have been joined.

## 7. Exact flat-three retention can cost more than sqrt L at capacity five

A stronger candidate would ask whether some contiguous flat-three optimum P always satisfies H0+q(P)<=c sqrt(L) U5, where q(P) is its cheapest contained original pair. This is false, even when the bottom flat-four and flat-five optima are compatible. The following analytic family is a counterexample to that exact-retention requirement; it does not rule out a nearby three-cell partition.

Let

\[
w=e^{-L},\quad s=(\log L)^2,\quad
\eta=e^{-s},\quad\delta=3/L,\quad
v=we^s/L,\quad\varepsilon=w^2,\quad
a=(1-2v-2w)/2.
\]

The six ordered atoms A,E,C,D,F,B have masses (a,v,w,w,v,a) and means

\[
(\varepsilon,\eta,\delta,1-\delta,1-\eta,1-\varepsilon).
\]

For sufficiently large L their minimum mass is exactly gamma=w, and all means are distinct and interior. Since v eta=w/L and log L=o(s)=o(L), the original total entropy is

\[
H_0=(2+o(1))ws/L. \tag{9}
\]

Applying (4), with reflection where appropriate, gives all fifteen original pair excesses:

| Pair(s) | Merge excess |
|---|---:|
| EC, DF | (3+o(1))ws/L |
| AE, FB | (1+o(1))w |
| AC, DB | (3+o(1))w |
| AD, CB | (1+o(1))wL |
| AF, EB | (1+o(1))vL |
| ED, CF | (1+o(1))ws |
| EF | (2 log2+o(1))v |
| CD | (2 log2+o(1))w |
| AB | log2+o(1) |

For the leading small gap EC, merged label mass is 4w/L and merged mass is (1+o(1))v. The merged risk is (4+o(1))ws/L; subtracting E's entropy (1+o(1))ws/L and C's smaller entropy gives the displayed gap. Reflection gives the exactly equal gap DF. All other displayed gaps exceed them by divergent factors, so these are the only cheapest original pairs.

Consequently

\[
U_5=(5+o(1))ws/L.
\]

The unique flat-four optimum is A|EC|DF|B and has

\[
U_4=(8+o(1))ws/L. \tag{10}
\]

Indeed every other two-pair partition contains a pair of gap at least (1+o(1))w, and every triple contains a nonminimal pair of at least that scale. A triple's excess is at least any pair excess contained in it. Thus no competing exact-four shape can match the o(w) excess of EC plus DF. Either finest optimum, retaining EC or DF, refines this flat-four optimum. This is specifically the compatible-bottom class.

It remains to identify flat three without relying on numerical optimization. The accepted one-dimensional report argument makes every flat optimum contiguous. There are ten contiguous exact-three partitions, indexed by their two cut positions in the six-atom order. Their total risks have the following exhaustive leading terms:

| Cut positions | Partition(s) | Total risk |
|---|---|---:|
| (1,2), (4,5) | A / E / CDFB; AECD / F / B | (1+o(1))wL |
| (1,3), (3,5) | A / EC / DFB; AEC / DF / B | (4+o(1))w |
| (1,4), (2,5) | A / ECD / FB; AE / CDF / B | (1+o(1))ws |
| (1,5) | A / ECDF / B | (2 log2+o(1))v |
| (2,3), (3,4) | AE / C / DFB; AEC / D / FB | (5+o(1))w |
| (2,4) | AE / CD / FB | (2+2 log2+o(1))w |

For example R(AEC)=(4+o(1))w, because its minority label mass is (4+o(1))w/L and its total mass tends to 1/2. For ECD, the minority label mass is (1+o(1))w and total mass is (1+o(1))v, giving risk (1+o(1))ws. ECDF is exactly balanced with mass 2(v+w). These observations and reflection verify every row from (4).

Since 2+2 log2<4, the unique flat-three optimum for all sufficiently large L is

\[
P=AE\mid CD\mid FB,\qquad
U_3=(2+2\log2+o(1))w.
\]

Its only contained original pairs are AE, CD and FB. Thus q(P)=(1+o(1))w, and the accepted exact-five refinement formula yields

\[
\frac{H_0+q(P)}{U_5}
\sim\frac{L}{5(\log L)^2},\qquad
\frac{H_0+q(P)}{\sqrt L\,U_5}
\longrightarrow\infty. \tag{11}
\]

Therefore no universal constant c can validate the proposed exact-flat-three retention lemma. Its failure is not a full-hierarchy lower bound: the alternative AEC|DF|B has total risk (4+o(1))w, only a constant factor above U3, and retains a globally cheapest pair. The near-optimal common-three exchange remains the relevant possibility. The chosen scales are fixed analytically; no parameter scan or numerical optimization was used.

## 8. Scope and cost

Equations (1)–(3) are new explicit four-level chains and a common-three-cell upper comparison. Section 4 gives exact fixed-coarse refinement compatibility. Section 5 disproves a precise proposed strengthening of the five-aggregate fixed-first-merge interface. Section 6 checks the root agent's common-three repair and closes a large-ratio regime. Section 7 disproves exact flat-three retention even in the compatible-bottom class. The upper bounds retain all four original total-risk denominators. No argument uses randomization, padding, re-normalization or numerical evidence.

The global large-U3/U5 regime is resolved by the later same-half construction in [full_upper.md](full_upper.md). This exploration note does not itself prove the matching lower bound or a sharp constant. Numerical/training runs and runtime are zero. Only the authorized M8 files three_bridge.md and full_upper.md were written by this subtask. Internal proof verification is not external originality certification or a claim about trainable neural networks.
