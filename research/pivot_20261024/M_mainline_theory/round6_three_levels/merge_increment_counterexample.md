# A fixed counterexample to a strengthened flat-four coarsening lemma

M6 analytical falsification, 2026-10-25. No numerical calculation or parameter search. This is one fixed family chosen to test the proposed inequality, not a search for a larger three-level hierarchy lower bound.

The proposed strengthening was: some flat-four optimum Q admits a three-cell coarsening with merge increment

\[
\Delta(Q)\le c\,C_L U_5,\qquad
C_L=\frac{L+1}{\log(L+1)},\quad L=\log(1/\gamma), \tag{1}
\]

for a universal constant c. The family below disproves (1), even though its full three-level hierarchy price stays bounded. Thus the failure isolates the requirement of retaining an exactly flat-optimal middle partition.

## 1. The fixed six-state family

Let L tend to infinity, set

\[
w=e^{-L},\quad s=\sqrt L,\quad v=w e^s,\quad
\eta=e^{-s}/s,\quad \varepsilon=w^2,\quad
\delta=1/4,\quad a=(1-2v-2w)/2.
\]

The ordered states are

\[
\begin{array}{c|cccccc}
\text{state}&A&E&C&D&F&B\\
\text{mass}&a&v&w&w&v&a\\
\text{posterior}&\varepsilon&\eta&\delta&1-\delta&1-\eta&1-\varepsilon.
\end{array} \tag{2}
\]

For sufficiently large L the six posteriors are distinct and interior, masses sum to one, and their minimum is exactly \(\gamma=w\). In particular the parameter L is the actual logarithmic mass-floor parameter. The useful identity is

\[
v\eta=w/s. \tag{3}
\]

Write h for binary entropy with natural logarithms, R for total partition risk, and d for original pair Jensen gaps. Use throughout

\[
\Phi(M,z)=Mh(z/M)=z\log(M/z)+z+O(z^2/M) \tag{4}
\]

when \(z/M\to0\). Its remainder is uniform for \(z/M\le1/2\), including when M tends to zero.

## 2. Baseline and all original pair scales

The original Bayes baseline is

\[
\begin{aligned}
H_0&=2a h(\varepsilon)+2v h(\eta)+2w h(\delta)\\
&=(2+2h(\delta)+o(1))w. \tag{5}
\end{aligned}
\]

Indeed the endpoint term is \(O(w^2L)=o(w)\), while
\(v h(\eta)=(w/s)(s+\log s+1+o(1))\sim w\).

Reflection exchanges A with B, E with F, C with D. The complete fifteen-pair table is:

| Pair | Reflected pair | Jensen gap asymptotic |
| --- | --- | --- |
| AE | FB | \(ws\) |
| AC | DB | \(\delta wL\) |
| AD | CB | \((1-\delta)wL\) |
| AF | EB | \(vL\) |
| AB | itself | \(\log2\) |
| EC | DF | \(\delta ws\) |
| ED | CF | \((1-\delta)ws\) |
| EF | itself | \(2v\log2\) |
| CD | itself | exactly \(2w\{\log2-h(\delta)\}\) |

Every asymptotic entry means quotient tending to one. Here are derivations sufficient for all rows.

For AE, the pair mass tends to one half and the small-label mass is \(a\varepsilon+w/s\sim w/s\). Equation (4) gives merged risk \((w/s)L=ws\); the subtracted singleton entropies are \(O(w)\). The remainder is \(O(w^2/s^2)=o(ws)\). For AC and AD, the label masses are respectively \(\delta w\) and \((1-\delta)w\), and the logarithm is asymptotic to L. For AF it is asymptotic to v and the logarithm is \(L-s+O(1)\sim L\), giving vL. Their subtracted entropies are lower order. AB, EF, and CD have mean exactly one half, giving their exact symmetric entropy formulas and the displayed scales.

For EC, its total mass is \(v+w\sim v\) and positive-label mass is \(w(\delta+1/s)\sim\delta w\). The logarithm in (4) is

\[
\log\frac{v+w}{w(\delta+1/s)}
=s-\log\delta+o(1)\sim s.
\]

Thus its merged risk is \(\delta ws(1+o(1))\). Both singleton terms are \(O(w)\), and the remainder \(O(w^2/v)=O(w e^{-s})\) is \(o(ws)\). The ED calculation replaces delta by \(1-\delta\) and is identical. These calculations retain the actual mass v+w and therefore do not assume that the buffer mass is bounded away from zero.

CD is eventually the unique cheapest original pair: its cost is a positive constant times w, whereas every other row grows relative to w. Hence

\[
U_5=H_0+d_{CD}=(2+2\log2+o(1))w. \tag{6}
\]

## 3. The unique flat-four optimum

Let

\[
Q=A\mid EC\mid DF\mid B.
\]

Its total risk is

\[
R(Q)=2a h(\varepsilon)+2R(EC)
\sim 2\delta ws=\tfrac12 ws. \tag{7}
\]

Consider the three allowed original pairs EC,CD,DF. All other pairs have gap at least

\[
(1-\delta+o(1))ws=(3/4+o(1))ws, \tag{8}
\]

as seen from the complete table. A cell containing a pair has Jensen excess at least that pair's gap: merge the pair first and then add the other members, with all additional Jensen increments nonnegative. Thus every partition containing a forbidden pair has total risk strictly larger than (7) for all sufficiently large L.

If no cell contains a forbidden pair, cells can only be singletons or the edges EC,CD,DF of the path E–C–D–F. No triple is allowed because that path has no three-vertex clique. The states A,B are singleton cells. Reaching at most four cells requires two disjoint allowed edges, whose unique choice is EC and DF. The partition is therefore exactly Q.

This proves uniqueness of Q over **all** at-most-four partitions, including noncontiguous and larger-cell partitions, and

\[
U_4=R(Q)\sim\tfrac12 w\sqrt L. \tag{9}
\]

## 4. All coarsenings of Q

Treat Q's four cells as aggregate atoms. Their six pair merge increments are:

| Aggregate pair | Multiplicity | Merge increment asymptotic |
| --- | ---: | --- |
| A with EC; DF with B | 2 | \(\delta wL\) |
| A with DF; EC with B | 2 | \(vL\) |
| EC with DF | 1 | \(2v\log2\) |
| A with B | 1 | \(\log2\) |

For AEC the total mass is exactly one half and the positive-label mass is
\(a\varepsilon+w/s+\delta w\sim\delta w\). Formula (4) gives merged risk \(\delta wL\), while its old cell risks are \(O(ws)=o(wL)\). For ADF the positive-label mass is asymptotic to v, giving risk vL. Reflection gives their mates. ECDF is symmetric with mass \(2(v+w)\), so its merged risk is \(2(v+w)\log2\); its old risk is \(O(ws)=o(v)\). The remaining endpoint pair is immediate.

Every coarsening of Q to at most three cells contains at least one merged aggregate pair, and its excess over R(Q) is at least that pair's gap. Merging a cheapest pair attains this minimum. Therefore

\[
\Delta(Q):=\min_{P\succeq Q,\ |P|\le3}\{R(P)-R(Q)\}
\sim\delta wL. \tag{10}
\]

By (6) and \(C_L\sim L/\log L\),

\[
\boxed{\quad
\frac{\Delta(Q)}{C_L U_5}
\sim\frac{\delta}{2+2\log2}\log L\longrightarrow\infty.
\quad} \tag{11}
\]

Since Q is the unique flat-four optimum, (11) refutes even an existential choice of a flat-optimal Q in (1). No universal constant c can satisfy that proposed bound.

## 5. Why this is not a three-level large-price example

The same source has an explicit bounded-price chain:

\[
S=A\mid E\mid CD\mid F\mid B
\preceq Q'=AE\mid CD\mid F\mid B
\preceq P=AE\mid CD\mid FB.
\]

The fine level S is flat optimal by the unique-cheapest-pair result. The other two total risks are

\[
R(Q')\sim ws,\qquad R(P)\sim2ws. \tag{12}
\]

Every at-most-three partition must contain a forbidden pair from (8): using only singleton cells and the path edges EC,CD,DF cannot cover all six atoms with fewer than four cells. Hence

\[
U_3\ge(1-\delta+o(1))ws. \tag{13}
\]

Together with (6), (9), and (12), this chain has price at most

\[
\max\left\{1,\frac1{2\delta}+o(1),\frac2{1-\delta}+o(1)\right\}
=\frac83+o(1). \tag{14}
\]

Thus a modestly suboptimal four-cell partition repairs the compatibility at bounded cost, whereas the unique exact flat-four optimum has the much larger forced coarsening increment in (10). The lesson is precise: a successful general upper argument cannot insist on retaining a globally exact middle optimum while bounding its merge increment solely by \(C_LU_5\). It must permit changing that middle partition or use a different comparison.

This note does not claim the exact optimal price of this family, nor a new lower bound for the three-level objective. All original model assumptions and total-risk baselines were retained. The construction and all checks are analytic; no numerical budget was consumed.
