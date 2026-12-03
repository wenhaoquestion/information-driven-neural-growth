# M4: a polarized six-state counterexample to the fourth-root total-risk bound

P09-M4-BASELINE-SENSITIVE-UPPER, 2026-10-25. All logarithms are natural.

## 1. Result and exact scope

The proposed uniform bound

\[
T_6(\gamma)=O\!\left(\log^{1/4}(1/\gamma)\right)
\]

is false in the exact M3/M4 model. We construct six distinct interior binary posteriors with minimum source mass exactly \(\gamma\), and prove that their optimal unrestricted deterministic nested total-risk price is

\[
\boxed{\quad
\tau(X_L)\sim \frac{1}{2+2\log2}\sqrt{\frac{L}{\log L}},
\qquad L=\log(1/\gamma)\longrightarrow\infty.
\quad} \tag{1}
\]

This covers all noncontiguous partitions and at-most capacities three and four. It is an exact asymptotic for one fixed analytic family, not a sharp asymptotic for the supremum over all sources. Combining (1) with the accepted M2 upper bound gives

\[
\boxed{\quad
\Omega\!\left(\sqrt{\frac{\log(1/\gamma)}{\log\log(1/\gamma)}}\right)
\ \le T_6(\gamma)\ \le
O\!\left(\sqrt{\log(1/\gamma)}\right).
\quad} \tag{2}
\]

The upper bound in (2) is inherited, not newly proved here. The general sharp order remains open. No numerical experiment, training, or parameter sweep was used.

## 2. Objective and two elementary facts

For a cell \(S\), write

\[
m_S=\sum_{i\in S}p_i,\quad z_S=\sum_{i\in S}p_it_i,
\quad R(S)=m_Sh(z_S/m_S),
\quad h(t)=-t\log t-(1-t)\log(1-t).
\]

The source baseline and excess cell cost are

\[
H_0=\sum_i p_i h(t_i),\qquad
D(S)=R(S)-\sum_{i\in S}p_i h(t_i).
\]

For a partition \(\Pi\), its total risk is
\(R(\Pi)=\sum_{S\in\Pi}R(S)=H_0+D(\Pi)\).
Let \(V=\min_{|\Pi|\le4}R(\Pi)=H_0+F_4\) and
\(U=\min_{|\Pi|\le3}R(\Pi)=H_0+F_3\). The price is

\[
\tau=\min_{\Pi_4\preceq\Pi_3,\ |\Pi_k|\le k}
\max\left\{\frac{R(\Pi_4)}{V},\frac{R(\Pi_3)}{U}\right\}, \tag{3}
\]

where \(\Pi_4\preceq\Pi_3\) means every fine cell is contained in a coarse cell. The two levels can be extended to a deterministic hierarchy by further splitting or merging; no interval restriction is imposed.

First, for any nonempty \(T\subseteq S\),

\[
D(S)=\min_q\sum_{i\in S}p_i d(t_i\Vert q)\ge
\min_q\sum_{i\in T}p_i d(t_i\Vert q)=D(T), \tag{4}
\]

because binary KL terms are nonnegative. In particular, a cell containing a forbidden pair costs at least that pair's Jensen gap. This applies to arbitrary, including noncontiguous, cells. It also applies when the atoms are aggregate cells of another partition.

Second, whenever \(z/M\to0\), the entropy expansion in the **actual** mass and label mass is

\[
\Phi(M,z):=Mh(z/M)
=z\log(M/z)+z+O(z^2/M). \tag{5}
\]

The constant is uniform once \(z/M\le1/2\). This follows directly from
\(-(1-t)\log(1-t)=t+O(t^2)\). In particular, no positive lower bound on \(M\) is assumed.

## 3. A fixed symmetric family

For all sufficiently large real \(L\), define

\[
w=e^{-L},\quad \varepsilon=w^2,\quad
\eta=L^{-2},\quad v=wL,\quad
\delta=(L\log L)^{-1/2},\quad
a=\frac{1-2v-2w}{2},\quad
r=\sqrt{\frac{\log L}{L}}. \tag{6}
\]

Use the following six states, listed in increasing posterior order:

| State | A | E | C | D | F | B |
| --- | ---: | ---: | ---: | ---: | ---: | ---: |
| Mass | \(a\) | \(v\) | \(w\) | \(w\) | \(v\) | \(a\) |
| Posterior | \(\varepsilon\) | \(\eta\) | \(\delta\) | \(1-\delta\) | \(1-\eta\) | \(1-\varepsilon\) |

The masses sum to one, are positive, and their minimum is \(w\). The posteriors are distinct and strictly interior, since
\(0<\varepsilon<\eta<\delta<1/2\) eventually. Thus \(\gamma=w\) is exactly legitimate. Useful identities are

\[
\delta\log L=r,\qquad \delta L=1/r,\qquad
\frac{1/L}{\delta}=r\longrightarrow0. \tag{7}
\]

The two candidate flat partitions are

\[
Q=A\mid EC\mid DF\mid B,
\qquad P=AE\mid CD\mid FB. \tag{8}
\]

They have the alternating overlap geometry; no edge is shared.

## 4. Baseline and the candidate fine risk

The baseline is

\[
H_0=2a h(\varepsilon)+2v h(\eta)+2w h(\delta).
\]

Its three terms have orders

\[
2a h(\varepsilon)=O(w^2L),\qquad
2v h(\eta)\sim\frac{4w\log L}{L},\qquad
2w h(\delta)\sim wr.
\]

The first two are \(o(wr)\), hence

\[
\boxed{H_0\sim wr.} \tag{9}
\]

For cell \(EC\), set

\[
s=v+w=w(L+1),\quad k=v\eta+w\delta=w(1/L+\delta),
\quad q=k/s.
\]

Then \(q\sim\delta/L\), and

\[
\log(1/q)=\frac32\log L+\frac12\log\log L+o(1).
\]

Using (5),

\[
R(EC)=\Phi(s,k)\sim\frac32 wr.
\]

Here the error is \(O(k^2/s)=O(w\delta^2/L)=O(w/(L^2\log L))=o(wr)\), despite the cell mass tending to zero. Reflection gives the same risk for \(DF\). Therefore

\[
R(Q)=2a h(\varepsilon)+2\Phi(s,k)\sim3wr. \tag{10}
\]

The singleton entropies of \(E,C\) sum to \((1/2+o(1))wr\), so their pair gap is
\(D(EC)\sim wr\), as is \(D(DF)\).

## 5. Complete original-pair certificate

Write \(d_{XY}=D(\{X,Y\})\). Reflection exchanges \(A\leftrightarrow B\), \(E\leftrightarrow F\), and \(C\leftrightarrow D\). The following nine rows cover all fifteen pairs:

| Pair | Reflected pair | Jensen gap asymptotic |
| --- | --- | --- |
| AE | FB | \(w\) |
| AC | DB | \(w/r\) |
| AD | CB | \(wL\) |
| AF | EB | \(wL^2\) |
| AB | itself | \(\log2\) |
| EC | DF | \(wr\) |
| ED | CF | \(w\log L\) |
| EF | itself | \(2wL\log2\) |
| CD | itself | \(2w\log2\) |

Every entry means that the quotient of the gap and the displayed expression tends to one. Here is a direct derivation covering the entire table.

For pairs involving A, their merged masses tend to \(1/2\). The label masses for AE, AC, AD, AF are respectively asymptotic to
\(w/L,w\delta,w,wL\). For each, \(\log(M/z)\sim L\). Formula (5) gives merged risks
\(w,w\delta L,wL,wL^2\); all original singleton contributions are negligible relative to these. The remainders are respectively
\(O(w^2/L^2),O(w^2\delta^2),O(w^2),O(w^2L^2)\), also negligible.

The EC entry was proved above. For ED, the merged mass is \(w(L+1)\) and label mass is \(w(1-\delta+1/L)\sim w\). Thus \(\log(M/z)\sim\log L\), and its merged risk is \(w\log L(1+o(1))\); the error \(O(w/L)\) and both singleton terms are smaller. Finally, the symmetric pairs AB, EF, CD have mean exactly \(1/2\). Their gaps are exactly

\[
2a\{\log2-h(\varepsilon)\},\quad
2v\{\log2-h(\eta)\},\quad
2w\{\log2-h(\delta)\},
\]

which give the remaining three entries.

Two consequences will exhaust all unrestricted flat partitions:

1. Outside the two disjoint pairs \(EC,DF\), the smallest pair gap is \((1+o(1))w\).
2. Every nonadjacent pair in the ordered path A–E–C–D–F–B has gap \(\gg w\).

## 6. The flat optima are uniquely Q and P

Consider any partition with at most four cells other than Q. If none of its cells contained a pair outside \(\{EC,DF\}\), its cells could only be singletons, EC, or DF. Reaching at most four cells from six vertices would require using both disjoint pairs, giving exactly Q. Thus any other partition contains a forbidden pair. By (4),

\[
R(\Pi_4)\ge H_0+\min_{XY\notin\{EC,DF\}}d_{XY}
=(1+o(1))w. \tag{11}
\]

As \(R(Q)\sim3wr=o(w)\), Q is the unique four-cell flat optimum for sufficiently large L, and

\[
\boxed{V\sim3wr,\qquad F_4\sim2wr.} \tag{12}
\]

Now consider any partition with at most three cells. If it avoids all nonadjacent pairs, each cell has at most two vertices and every two-vertex cell is an edge of the six-vertex path. It must have exactly three disjoint edges covering the path. Its unique perfect matching is AE, CD, FB, giving P. Every other such partition contains a nonadjacent pair and has excess \(\gg w\).

But

\[
R(P)=R(AE)+R(CD)+R(FB)
\sim (2+2\log2)w.
\]

Consequently P is the unique coarse flat optimum eventually. With \(c=2+2\log2\),

\[
\boxed{U\sim cw,\qquad F_3\sim cw.} \tag{13}
\]

These arguments directly cover triple cells, larger cells, fewer-than-capacity partitions, and noncontiguous cells. No interval-optimality theorem or exhaustive numerical enumeration is needed.

## 7. All coarsenings of the fine optimum

Treat Q's four cells as atoms. Let \(J(S,T)=R(S\cup T)-R(S)-R(T)\) be the aggregate pair merge gap. Its six values have the following complete table:

| Aggregate pair | Multiplicity | Merge gap asymptotic |
| --- | ---: | --- |
| A with EC; DF with B | 2 | \(w/r\) |
| A with DF; EC with B | 2 | \(wL^2\) |
| EC with DF | 1 | \(2wL\log2\) |
| A with B | 1 | \(\log2\) |

For AEC the label mass is \(a\varepsilon+w/L+w\delta\sim w\delta\), while the mass tends to \(1/2\). Equation (5) yields risk \(w\delta L=w/r\); the old risks, of order \(wr\), are negligible. Its remainder is \(O(w^2\delta^2)\).

For ADF the label mass is \(a\varepsilon+v(1-\eta)+w(1-\delta)\sim wL\), giving risk \(wL^2\); its remainder is \(O(w^2L^2)\). Reflection gives the other pair of each type. ECDF is exactly symmetric and has mass \(2w(L+1)\), hence risk \(2w(L+1)\log2\); subtracting its original \(O(wr)\) risk gives the central entry. AB was already computed.

Every coarsening of Q with at most three cells merges at least two Q cells. By (4) applied to aggregate atoms, its risk is at least \(V+\min J\). Merging a minimizing pair attains this value at exactly three cells. Therefore the optimal coarse risk compatible with Q is

\[
W=V+\min J\sim w/r. \tag{14}
\]

An explicit attaining hierarchy at these two levels is

\[
Q=A\mid EC\mid DF\mid B
\quad\longrightarrow\quad AEC\mid DF\mid B,
\]

or its reflection.

## 8. Exact optimal hierarchy asymptotic

Any hierarchy whose fine partition is not Q has, by (11)–(12), fine-level ratio at least

\[
\frac{1+o(1)}{3r}. \tag{15}
\]

Every hierarchy whose fine partition is Q has best possible price

\[
\max\{1,W/U\}\sim\frac{1}{cr}. \tag{16}
\]

Since \(c=2+2\log2>3\), (16) is strictly smaller than the lower bound (15) for all sufficiently large L. Thus the optimal hierarchy uses Q, and (16) proves (1). The estimates are simultaneous: only finitely many pair types and partitions are involved.

Finally,

\[
\frac{\sqrt{L/\log L}}{L^{1/4}}
=\frac{L^{1/4}}{\sqrt{\log L}}\longrightarrow\infty,
\]

so no uniform constant can rescue the proposed fourth-root upper order.

## 9. Why the baseline does not eliminate this conflict

The two buffer states E,F have mass \(wL\), posterior distance \(L^{-2}\) from their respective endpoints, and singleton entropy only \(O(w\log L/L)\). Absorbing either buffer into its heavy endpoint nevertheless costs about \(w\). The rare states C,D have mass w and posterior distance \(\delta\); joining each to its neighboring buffer costs only \(wr\), while joining the resulting fine cell to the heavy endpoint costs \(w/r\).

Hence the relevant **total** risk scales are

\[
H_0\sim wr,\qquad V\sim3wr,\qquad U\sim cw,\qquad W\sim w/r.
\]

The baseline changes the fine denominator's constant from two to three but does not remove the growing ratio. This is a polarized alternating-pair construction, different from M3's shared-pair/light-anchor construction. All absolute risks still vanish; no positive limiting absolute-risk gap or trainable-network benefit is claimed.

## 10. Other proved results and the remaining question

The exploratory analysis produced two valid supplementary results:

- [adversarial_draft.md](adversarial_draft.md) proves a uniform \(O_b(L^{1/4})\) bound when some fine optimum's four sorted centroids satisfy \(x_3\le b\) or \(x_2\ge1-b\), for fixed \(b<1\). It also gives an explicit four-aggregate counterexample to a generic cheap-merge inequality. The present family has fine centroids \(\varepsilon,q,1-q,1-\varepsilon\), with q tending to zero, and lies outside that conditional upper theorem.
- [overlap_draft.md](overlap_draft.md) proves that a connected six-state flat overlay with disjoint deleted-edge sets reduces to compatible flats, a shared-edge replacement, or the alternating pattern used here. Its structural proof remains valid; the former hope of a universal fourth-root bound does not.

The sole proposed next step is to determine whether the polarized alternating geometry admits a uniform \(O(\sqrt{L/\log L})\) total-risk bound, using the exact best refinement of the coarse optimum as well as coarsenings of the fine optimum. This is a next question, not an asserted bound. No tuning of the current counterexample family is included in this batch.

## 11. Provenance and limitations

The new counterexample proof uses only elementary binary entropy expansion, KL nonnegativity, and finite combinatorial arguments, all explicitly supplied above. M1–M3 and prior certificates were read-only and not rerun. M2 supplies only the inherited general upper bound in (2); M3 supplies the previous weaker lower bound for comparison. The additional overlap note uses previously accepted scalar contiguous-flat and chain inequalities with their original scope.

Independent derivations and attempted falsification are preserved in the draft and review files. Internal agreement does not certify external novelty. No literature-priority claim is made, and the result concerns only the stated finite deterministic Shannon model.
