# R18 participating author: entropy envelope and finite chord amortization

Task: P09-R18-ARBITRARY-PAIRING-PHASE. This is a participating-author derivation, not an independent review. It is the first stable write; preserve its actual bytes before any revision. Only this file is written by this author. Live `research/continuous_20261012/STOP.json` was absent at intake and immediately before this write.

## 1. Positive result and the joint construction

Under precisely the frozen R18 source premise, one actual complete original history can be constructed with

\[
 M_{\rm tail}<7\varepsilon^{-1/4}.
 \tag{1}
\]

The prefix is executed and charged separately and has finite cost. The tail starts after the completed output at \(k_0=\lceil N/2\rceil\), not one capacity later. Odd and even \(N\) are covered. No symmetry, convexity, monotonicity, endpoint distance, or lower entropy bound is imposed on the actual edge costs. Convexity used below is convexity of the *minimum matching value as a function of cardinality*, which holds for arbitrary edge weights; it is not convexity of the edge-weight sequence.

The new analytic contribution is a pointwise envelope for the entire minimum matching curve, a finite maximal-chord counting lemma, and an actual choice of chord budgets giving (1). The combinatorial batch construction was developed jointly with the general matching author. Its short complete form is included here so the coupling used by the entropy calculation is explicit. The general matching author supplies the fuller physical/prefix treatment. This is not an optimization of the bounds for an unrelated fixed history: the chord partition below selects the very batches that are physically performed.

Write

\[
 Q=\lfloor N/2\rfloor,\qquad k_0=N-Q,\qquad
 w_i=\frac{2h((x_i+x_{i+1})/2)-h(x_i)-h(x_{i+1})}{N}.
\]

For \(0\le q\le Q\), let \(C(q)\) be the minimum total edge weight of a cardinality-\(q\) matching of the path on the original \(N\) atoms; put \(C(0)=0\). A matching represents its actual singleton/pair partition and has full TOTAL risk \(H_0+\sum_{i\in A}w_i\). Define

\[
 f_s=C(Q-s),\qquad 0\le s\le Q.
 \tag{2}
\]

The original exact-representative premise, and only that premise, gives

\[
 U_{k_0+s}=H_0+f_s\qquad(0\le s\le Q-1).
 \tag{3}
\]

The endpoint \(f_Q=0\) is a mathematical convention for proving inequalities. The physical construction stops at \(s=Q-1\), hence at the original capacity \(N-1\).

## 2. Scalar convexity and the entropy envelope

All \(w_i>0\) by strict order and strict concavity of binary entropy. Consequently \(C(q+1)>C(q)\): remove an edge from a minimum \((q+1)\)-matching and compare to the minimum \(q\)-matching.

The matching value \(C\) is discretely convex. To see this without an assumption about the arrangement of the weights, take minimum matchings of cardinalities \(q-1\) and \(q+1\). Their symmetric difference is a disjoint union of alternating path components. At least one component has one more edge of the larger matching. Exchange that component between the two matchings. Both resulting matchings have cardinality \(q\), and their costs sum to the original two costs. Thus

\[
 2C(q)\le C(q-1)+C(q+1).
 \tag{4}
\]

It follows that \(f_s\) is decreasing and discretely convex. Its deletion gains

\[
 d_s=f_s-f_{s+1}>0\qquad(0\le s<Q)
 \tag{5}
\]

are nonincreasing in \(s\).

Let \(w_{(j)}\) be the edge weights in nonincreasing order. The accepted R17 actual-source estimate is

\[
 w_{(j)}\le\frac{8\pi^2H_0}{j^3},\qquad j\ge2.
 \tag{6}
\]

There is no use of this estimate at \(j=1\). For any integer \(1\le s\le Q\), start with any cardinality-\(Q\) path matching and remove whichever of the \(s\) globally largest edges it contains. At least \(Q-s\) edges remain. Choose any \(Q-s\) of them. This is a comparison matching, not a physical initialization or transition. It has cost at most the sum of all edges outside the largest \(s\). Hence

\[
 \boxed{0\le f_s\le\sum_{j>s}w_{(j)}
 \le8\pi^2H_0\sum_{j=s+1}^{\infty}j^{-3}
 \le\frac{4\pi^2H_0}{s^2}.}
 \tag{7}
\]

This is the place where arbitrary actual posterior geometry enters the construction. The exceptional potentially large first edge is absent from the tail sum for every \(s\ge1\).

Put \(A=4\pi^2\). For every even integer \(a\ge2\) with \(a\le Q-1\), monotonicity of the deletion gains gives

\[
 \frac a2 d_a
 \le\sum_{s=a/2}^{a-1}d_s=f_{a/2}-f_a
 \le f_{a/2}\le\frac{4AH_0}{a^2}.
\]

Therefore

\[
 \boxed{d_a\le\frac{8AH_0}{a^3}.}
 \tag{8}
\]

This derivative bound is derived from a finite original curve and its envelope; no continuum approximation or regularity of adjacent costs is assumed.

## 3. A finite maximal-chord counting lemma

Let \(f_a,\ldots,f_b\), \(a<b\), be any convex decreasing finite sequence, and let \(\delta>0\). The chord error of an integer interval \([u,v]\) is

\[
 E(u,v)=\max_{u\le t\le v, t\in\mathbb Z}
 \left[\frac{v-t}{v-u}f_u+\frac{t-u}{v-u}f_v-f_t\right].
 \tag{9}
\]

Starting at \(u=a\), choose the largest integer \(v\le b\), \(v>u\), for which \(E(u,v)\le\delta\), then repeat from \(v\). Such a choice always exists, since an interval of length one has error zero. This produces one concrete finite partition into \(m\) accepted chords.

For an interior integer \(t\) of \([u,v]\), the chord gap is exactly

\[
 \frac{(t-u)(v-t)}{v-u}
 \left[
 \frac{f_u-f_t}{t-u}-\frac{f_t-f_v}{v-t}
 \right].
 \tag{10}
\]

The bracket is the difference of the average deletion gains on the left and right portions. All these gains lie between \(d_u\) and \(d_{v-1}\); their order gives a nonnegative difference. Consequently

\[
 0\le E(u,v)\le\frac{v-u}{4}(d_u-d_{v-1}).
 \tag{11}
\]

Consider any nonfinal accepted interval \([u,v]\). Maximality means \(E(u,v+1)>\delta\). Its accepted length \(\ell=v-u\) is at least one, so \(\ell+1\le2\ell\). Apply (11) to the rejected interval:

\[
 \delta< E(u,v+1)
 \le\frac{\ell+1}{4}(d_u-d_v)
 \le\frac\ell2(d_u-d_v).
 \tag{12}
\]

Across adjacent accepted intervals the slope drops \(d_u-d_v\) telescope. Summing over the \(m-1\) nonfinal intervals and using Cauchy--Schwarz gives, if \(m>1\),

\[
 (m-1)\sqrt{2\delta}
 <\sum_{\text{nonfinal}}\sqrt{\ell(d_u-d_v)}
 \le\sqrt{(b-a)(d_a-d_{b-1})}.
 \tag{13}
\]

For \(m=1\) the following bound is automatic. Thus in every case

\[
 \boxed{m\le1+\sqrt{\frac{(b-a)(d_a-d_{b-1})}{2\delta}}
 \le1+\sqrt{\frac{(b-a)d_a}{2\delta}}.}
 \tag{14}
\]

This proof includes integer rounding, length-one intervals, flat slope stretches, and a truncated last interval. It does not posit a smooth second derivative or equal curvature in the intervals. Greedy maximality is only used to obtain the actual rejected extension in (12).

## 4. Why each accepted chord is one actual cheap batch

Take any actual exact cardinality-\(q\) matching \(A\), and choose a minimum cardinality-\(p\) matching \(B\), \(p<q\). They can be chosen to differ only in \(q-p\) disjoint alternating deletion paths, as follows.

In the symmetric difference, a component has cardinality imbalance zero, one edge in favor of \(A\), or one edge in favor of \(B\). Exchanging a zero-imbalance component from \(A\) into \(B\) preserves both cardinalities. Optimality at both endpoints forces its cost difference to be zero, so it may be removed from the difference. Pair an \(A\)-surplus component with a \(B\)-surplus component. Exchanging their union also preserves both endpoint cardinalities, and both endpoint optimalities again force total cost difference zero. Remove this union from the difference by replacing its \(B\) edges with its \(A\) edges. Repeating leaves exactly \(q-p\) components with one more \(A\) edge and no other components. The resulting \(B\) remains a minimum \(p\)-matching. This construction starts from the fixed actual \(A\); it does not replace \(A\).

On deletion path \(j\), let the cost decrease be \(g_j\). Perform the paths in nonincreasing order of \(g_j\). The paths have disjoint vertex supports, so any subset can be exchanged and remains a matching. After \(r\) path exchanges, the sum of the \(r\) largest gains is at least \(r/(q-p)\) times the total gain. Therefore the matching cost at every intermediate cardinality lies at most on the chord between the two exact endpoint costs. It lies at least on the minimum matching curve by its definition.

Each deletion path has \(r_j\) old pair edges, \(r_j-1\) new pair edges, and \(2r_j\) consecutive original atoms. In local coordinates its old pairs are

\[
 (1,2),(3,4),\ldots,(2r_j-1,2r_j),
\]

and its new pairs are

\[
 (2,3),(4,5),\ldots,(2r_j-2,2r_j-1),
\]

with singleton endpoints. Move the \(r_j-1\) old internal boundary tokens from sites \(2,4,\ldots,2r_j-2\) to \(1,3,\ldots,2r_j-3\), in increasing order, by actual adjacent E operations. Each crosses exactly one atom and costs \(1/N\). Then perform the stage's unique S at site \(2r_j-1\). For \(r_j=1\), only S is required. Exterior boundaries do not move. This is a physical route of cost \((r_j-1)/N\), not a transport lower bound.

There are \(q-p\) successive capacity stages in this batch, one path per stage. Vertex disjointness gives \(2\sum_jr_j\le N\), hence its total actual movement satisfies

\[
 \boxed{M_{\rm batch}=\frac1N\sum_j(r_j-1)\le\frac12.}
 \tag{15}
\]

Different batches need not have disjoint supports. Their fees are summed again. Each batch ends at its actual exact lower-cardinality endpoint, which is the fixed initial matching used by the next batch.

Apply this to a chord \([u,v]\) of the curve (2), with \(q=Q-u\), \(p=Q-v\). If its chord error is at most \(\delta=\varepsilon H_0\), every actual output inside the batch satisfies, by (3),

\[
 R(P_{k_0+s})\le H_0+f_s+\delta
 =U_{k_0+s}+\varepsilon H_0
 \le(1+\varepsilon)U_{k_0+s}.
 \tag{16}
\]

Thus an entire accepted chord, including all intermediate original capacities, has one inherited physical realization and one original-risk certificate.

## 5. The chosen budgets, chronology, and explicit constant

Set

\[
 \alpha=\varepsilon^{-1/4}>1,\quad
 \delta=\varepsilon H_0,\quad
 T=2\left\lceil\sqrt{2\pi}\,\alpha\right\rceil,\quad
 B=2\pi\alpha^2.
 \tag{17}
\]

Starting at an exact completed \(k_0\) output, perform exact one-stage batches for the first \(\min(T,Q-1)\) tail stages. Their total fee is at most \(T/2\). If this reaches \(Q-1\), the tail is complete.

Otherwise the current state is exact at \(s=T\). For each successive dyadic start \(a=T,2T,4T,\ldots\) with \(a<B\) and \(a<Q-1\), partition the integer band

\[
 [a,\min(2a,Q-1)]
 \tag{18}
\]

using the actual greedy \(\delta\)-chords of Section 3, and perform their physical batches in that order. These starts are even. By (8), (14), \(b-a\le a\), and \(A=4\pi^2\), the number of batches in this band is at most

\[
 m_a\le1+\sqrt{\frac{a(8AH_0/a^3)}{2\varepsilon H_0}}
 =1+\frac{4\pi}{a\sqrt\varepsilon}.
 \tag{19}
\]

Stop upon reaching \(Q-1\), or upon reaching the first dyadic endpoint \(s\ge B\). In the second case the current matching is exact and (7) gives \(f_s\le\delta\). Finish through \(Q-1\) by S alone, splitting any remaining pair one per stage. Refinement keeps every subsequent risk at most \(H_0+\delta\), which is at most \((1+\varepsilon)U_k\). If already \(T\ge B\), this S-only rule applies immediately after the initial exact stages.

Let \(L\) be the number of nonempty dyadic bands actually used. With \(R=B/T\),

\[
 L\le\max(0,\lceil\log_2R\rceil)\le R.
 \tag{20}
\]

For \(R>1\), the last inequality follows from \(\lceil\log_2R\rceil\le R\); for \(R\le1\), \(L=0\). Truncation by the endpoint \(Q-1\) can only reduce the number of bands. Also

\[
 \sum_{\text{used }a}\frac1a\le\frac2T.
\]

Combining the initial exact cost, (15), and (19) proves for this same history

\[
 M_{\rm tail}\le\frac T2+\frac L2+\frac{4\pi}{T\sqrt\varepsilon}.
 \tag{21}
\]

Since \(T\ge2\sqrt{2\pi}\alpha\), \(T/2\le\sqrt{2\pi}\alpha+1\), and \(1\le\alpha\),

\[
 \begin{aligned}
 M_{\rm tail}
 &\le\left(2\sqrt{2\pi}+\sqrt{\pi/8}\right)\alpha+1\\
 &\le\left(\frac94\sqrt{2\pi}+1\right)\alpha
 <7\alpha.
 \end{aligned}
 \tag{22}
\]

The last numerical constant comparison is the elementary analytic inequality \(\pi<32/9\); no numerical source or candidate evaluation is involved. The same bound also holds when the initial exact part already finishes the tail.

All thresholds and chord error allowances in (17)--(19) are used by the actual construction. No infimum over incompatible certificates, independent starting states, or unrelated budget vectors is taken.

## 6. Complete-history embedding and physical accounting

Choose one exact original continuous \(P_2\) as the permitted free initial state. Exact continuous representatives at earlier capacities exist by the accepted binary intervalization argument: with fixed reports, binary cross-entropy is affine in the posterior, an optimal assignment to ordered reports is interval-valued, and refitting cannot increase risk; strict order permits exact cell count by improving splits. Continue through the prefix with arbitrary exact representatives, choosing at capacity \(k_0\) the minimum cardinality-\(Q\) matching used in Section 5.

A finite paid route reaches each prescribed next exact representative from the actual current one. Inject the old ordered tokens into any order-preserving subset of the target cuts, move right-moving tokens from right to left and left-moving tokens from left to right, then insert the one unmatched target cut by S. At each move the target site is strictly between the current neighboring tokens, so it is a legal adjacent E. Every token keeps its identity and order. Each moved token crosses at most total mass one; thus each prefix stage has finite fee, even without the stronger accepted R6 bound. This suffices for the required prefix and entry certificate and does not assert a prefix fourth-root bound. Every completed prefix output is exact for the original \(U_k\).

For all prefix and tail stages, the existing complete state with \(K-1\) cells remains the input. E uses one real merge buffer, performs the prescribed merge and re-split, and releases the buffer. S is performed exactly once after the E operations of that stage. The peak number of resident cell objects is at most \(K\), hence within the allowed \(K+1\). All intermediate outputs close their transactions and pass the same physical token state to the next stage. Full-history S count is

\[
 (k_0-2)+(Q-1)=N-3.
\]

For each actual E on cells \(A,B\), with final children \(A',B'\), the actual reported risks are

\[
 R(P),\quad
 R(P^-)=R(P)-r(A)-r(B)+r(A\cup B),\quad
 R(P')=R(P)-r(A)-r(B)+r(A')+r(B').
\]

Buffer creation serves the old state; merge commitment, releases, and child report preparation serve \(P^-\); the re-split commitment serves \(P'\). Ordinary S serves its old state until refinement commits. Every state from entry to completion of a new stage uses the original new-stage denominator \(U_K\); only the initial \(P_2\) uses \(U_2\). No transient quality ceiling is added. Temporary cells larger than pairs are allowed and reported. Every repeated crossing is charged; no J bound is assumed.

The tail is a restriction of this very complete history. Consequently (22) proves the requested positive upper endpoint, and in particular the same upper bound for \(\nu(D,\varepsilon)\). It does not constrain the infimum to exact initial tail states or pair outputs; it merely supplies one eligible history in the original larger class.

## 7. Failed routes retained and limits of the conclusion

1. Directly freezing a matching after a threshold and charging its entire residual edge cost gives only a much weaker scale. The successful construction uses the *error from the exact cardinality curve*, not the whole residual risk, until the final S-only regime.
2. A fixed-block estimate based on boundary count and a maximum remaining edge weight led to a possible one-third-power balance. No universal fourth-root conclusion followed from that route, and it is not a lower-bound argument.
3. A crude bound using only total edge energy, or only the largest deletion gain on the whole tail, loses the scale of the cardinality axis. The dyadic slope bound (8) and finite chord counting (14) are both needed here.
4. Initially considered local recourse versus individual deletion-gain inequalities were not proved or used. The successful batch fee is charged to vertex-disjoint symmetric-difference components of two actual exact endpoints.
5. The result closes the frozen high-capacity singleton/pair-representative phase. It gives no uniform same-order bound on the earlier prefix, and therefore does not prove the general complete-history fourth-root conjecture. No source family is newly claimed to satisfy the representative premise; that is the frozen domain assumption.
6. The use of \(f_Q\) and \(C(0)\) is mathematical only. No physical stage beyond \(N-1\) is executed.

## 8. Read sources, costs, and write status

Read in full:

- R18 `QUESTION.md`.
- R18 `OPERATION_PROTOCOL.md`.
- R18 `QUALITY_ADDENDUM.md`.
- R18 `DISPATCH.json`.
- R18 `DISPATCH_MESSAGE.md`.
- R17 `COORDINATOR_ACCEPTANCE.md`.
- R17 `COORDINATOR_ACCEPTANCE.json`.

Also read the returned portions of R17 `AUTHOR_GENERAL_PATH_UPPER.md` and `THEORY.md` concerning actual exact continuation, original-risk/physical accounting, the entropy pair-tail estimate, and the conditional symmetric-convex suffix. The combined tool output was truncated, so this record does not claim a full read of those two files. The accepted pair-tail result (6) is independently specified in the fully read coordinator acceptance. Participating-author collaboration exchanged the deletion-path, batching, and chord ideas; there has been no formal independent review by this author.

Scientific numerical/source/candidate evaluation, instance enumeration, scans, sampling, simulation, training, external search, installations, payments, and uploads are all zero. Finite minima and the maximal-chord selection above are an analytic existence/construction, not an evaluated experiment. Source reads, exact optimum/candidate selection and rejection, comparison precision, sorting, chord construction, routing, re-fitting, risk reports, token records, logs, and storage are separate resource obligations; none is declared free by the mass bound.

This first stable file is frozen by its author after its hash is reported, until the coordinator confirms the actual-byte archive. Frozen R18 inputs, prior rounds, global controls, M68, and other chats are unchanged.
