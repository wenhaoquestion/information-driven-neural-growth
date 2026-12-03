# R8 geometric author verification: all approximate targets force many old-token actions

Participating analytic author, not the independent formal reviewer. The source construction below was communicated by the lower-bound author through the parent author; this note checks its unrestricted-denominator certification and supplies the physical all-path lower bound. Scientific numerical runs, scans, simulations, training, installation, external search and user-chat messages: zero. Only this author file is written by this worker. Live STOP checks before work and before this write found no live STOP at the checked workspace/pivot/route locations.

## 1. The physical invariant needed for every legal path

Let the given old partition have permanent boundary tokens at sites \(b_1,\ldots,b_{k-1}\), and let \(B(Q)\) be the set of final boundary sites. Every token whose original site is absent from \(B(Q)\) must have participated in at least one nontrivial E. Indeed, S only introduces a new permanent token; it cannot remove, rename, or move any old token. An old token participating in no E therefore remains forever at its original site, which would still be a final boundary.

Consequently every finite legal path to every final target obeys
\[
 J(\sigma)\ \ge\ \#\{i:b_i\notin B(Q)\}.
 \tag{G1}
\]
This statement covers S first, S last, arbitrary interleavings, repeated E, and all visits to intermediate states. A repeated move only increases J. Moving the new token cannot discharge the obligation of an unmoved old token. No minimum injection, mass bound, or exact-target assumption enters (G1).

The invariant becomes a genuine all-target obstruction only after proving that **every** qualified approximate target omits many old sites. The next sections supply precisely that proof for the proposed source.

## 2. Source and raw entropy calculations

Fix an integer \(a\ge3\), set \(N=2a\), and let \(t>1\). For \(1\le i\le N\) and \(1\le i<N\), define
\[
 L_i=t^{N+1-i},\qquad x_i=e^{-L_i},\qquad
 c_i=\begin{cases}4&i\text{ odd},\\1&i\text{ even},\end{cases}
\]
\[
 z_1=L_1^{-2},\qquad z_{i+1}=c_i/L_i,
 \qquad w_i=z_i e^{L_i},\qquad T=\sum_i w_i,
 \qquad m_i=w_i/T.
 \tag{G2}
\]
For every finite t all masses are positive and normalized, and
\(0<x_1<\cdots<x_N<1\). In particular \(H_0>0\). Put
\[
 F(A)=\Bigl(\sum_{i\in A}w_i\Bigr)
 h\!\left(\frac{\sum_{i\in A}z_i}{\sum_{i\in A}w_i}\right).
 \tag{G3}
\]
The actual normalized risk is exactly \(R(P)=T^{-1}\sum_{A\in P}F(A)\). All comparisons below are multiplied by this same positive T; the original objective and denominators are unchanged.

For a singleton, using \(h(u)=u\log(1/u)+u+O(u^2)\),
\[
 F(\{i\})=z_i(L_i+1)+O(z_i e^{-L_i})\longrightarrow0.
 \tag{G4}
\]
For \(i\ge2\), the leading quantity is \(z_iL_i=c_{i-1}/t\); for \(i=1\), it is \(1/L_1\).

For arbitrary indices \(i<j\), write \(W=w_i+w_j\) and \(Z=z_i+z_j\). At fixed N, as t tends to infinity,
\[
 W/w_i\to1,\qquad Z/z_j\to1,\qquad
 \log(W/Z)=L_i+O(\log t).
\]
Here \(z_i/z_j\to0\), whereas \(w_j/w_i=(z_j/z_i)e^{L_j-L_i}\to0\). Therefore
\[
 F(\{i,j\})
 =Z\{\log(W/Z)+1\}+O(Z^2/W)
 =(c_{j-1}+o(1))t^{j-i-1}.
 \tag{G5}
\]
Thus adjacent-pair risks converge to c_i, while every nonadjacent-pair risk diverges. The exponent in (G5) also directly checks the potentially problematic final atoms, whose L values are only powers \(t^2,t\): the same expansion applies.

Concavity of h gives superadditivity on disjoint nonempty atom sets:
\[
 F(A\cup B)\ge F(A)+F(B)\ge F(A).
 \tag{G6}
\]
Every cell containing a nonadjacent pair therefore inherits its divergent lower bound. This includes every cell of at least three atoms and every noncontiguous cell of at least two atoms. The argument consequently certifies the original unrestricted deterministic denominators directly; intervalization need not be cited.

## 3. One finite parameter choice certifies all unrestricted partitions

Take \(\varepsilon=1/(100a)\). For each fixed a, the finitely many limits (G4)–(G5) give a finite threshold after which all of the following hold simultaneously:

* \(0<F(\{i\})<\varepsilon\) for every i;
* \(|F(\{i,i+1\})-c_i|<\varepsilon\) for every adjacent pair;
* \(F(\{i,j\})>8a\) for every nonadjacent pair.

Choose any finite t beyond that threshold. This is an analytic existence choice, not an executed search. Every deterministic partition containing a nonadjacent pair in one cell then has raw risk greater than \(8a\).

Let
\[
 P=(12)|(34)|\cdots|(2a-1,2a),
 \qquad
 Q_*=(1)|(23)|(45)|\cdots|(2a-2,2a-1)|(2a).
 \tag{G7}
\]
The raw risk of P lies within \(a\varepsilon\) of \(4a\), hence is less than \(8a\). A partition with at most a cells and no forbidden cell can contain only singletons and adjacent pairs. Covering 2a atoms using at most a such cells requires exactly a pairs, hence precisely P. Consequently the original unrestricted \(U_a\) is attained uniquely by P. In particular the required old-state condition holds, even in its stronger exact form \(R(P)=U_a\).

Set \(d=a-1\). The raw risk of \(Q_*\) differs from d by less than \((a+1)\varepsilon\). Any unrestricted partition with at most a+1 cells that avoids forbidden cells has either:

1. a cells, in which case it is P; or
2. a+1 cells, in which case it has d adjacent pairs and exactly two singletons.

In the second case, if p of its pairs have odd starting index, its raw risk differs from \(d+3p\) by less than \((a+1)\varepsilon\). When p=0, atom 1 and atom 2a must be the two singleton cells, and the intervening even-start pairs are forced; this is exactly \(Q_*\). Every p≥1 alternative exceeds \(Q_*\) by at least
\[
 3-2(a+1)\varepsilon>0.
\]
P is also strictly more expensive than \(Q_*\), and every forbidden-cell candidate is more expensive than both. Thus the original unrestricted \(U_{a+1}\) is attained uniquely by \(Q_*\).

These are certificates for every deterministic at-most-capacity candidate, including noncontinuous partitions, not newly restricted denominators.

## 4. Every factor-2 target omits linearly many old boundaries

Consider any legal final exact-(a+1)-cell target Q with \(R(Q)\le2U_{a+1}\). Its raw risk is less than
\(2d+2(a+1)\varepsilon<8a\), so it cannot contain any forbidden cell. It therefore has exactly d adjacent pairs and two singletons. Let p again count its odd-start pairs.

If \(p\ge\lfloor d/3\rfloor+1\), then
\[
 \sum_{A\in Q}F(A)-2\sum_{A\in Q_*}F(A)
 >3p-d-3(a+1)\varepsilon
 \ge1-3(a+1)\varepsilon>0,
 \tag{G8}
\]
contradicting the target condition. Hence every qualified Q has
\[
 p\le\lfloor d/3\rfloor,
 \qquad
 e:=d-p\ge\left\lceil\frac{2d}{3}\right\rceil
 \tag{G9}
\]
even-start pairs.

Every even-start pair \((2i,2i+1)\) places those two atoms in one final cell and therefore omits the old boundary at site \(2i\). Different even-start pairs omit different old boundaries. Apply (G1):
\[
 \boxed{\quad
 J_{\rm step}(P,a)\ge
 \left\lceil\frac{2(a-1)}{3}\right\rceil
 \longrightarrow\infty.
 \quad}
 \tag{G10}
\]
The weaker exclusion p≥d/2 proposed initially by the parent author is also correct, but the finite integer margin in (G8) yields the stronger displayed bound without a new construction.

This is an all-approximate-target and all-legal-path lower bound. It does not assert that every exact optimum of every source requires this many actions, nor that the old P must arise on every path initialized at capacity 2.

## 5. Feasibility and resource interpretation

The exact fine target \(Q_*\) is reachable with a−1 E actions and one S. Move old tokens \(2i\mapsto2i+1\) in decreasing i order, then insert the unmatched boundary at site 1. At each move the next old token, if present, has already moved farther right, so the new cut lies strictly between its current neighboring boundaries. This is a real adjacent merge and resplit preserving the same token. The explicit path therefore gives
\[
 \left\lceil\frac{2(a-1)}{3}\right\rceil
 \le J_{\rm step}(P,a)\le a-1.
\]
It uses exactly one S and retains actual token identity. Its E actions occur with a complete cells, so a single merge buffer has W≤a+1=K; this is only the accounting of this designated feasibility path. The lower bound permits S-first paths, whose E buffer may require W=K+1, exactly as the protocol permits.

For this explicit path the actual mass charge is
\(M=\sum_{i=1}^{a-1}m_{2i+1}\), with no assertion that it is a minimum or relevant to the lower bound. Every other path retains its own full repeated-move charges. For every E, the actual pre-state, merged state and post-state risks are those prescribed in OPERATION_PROTOCOL, and all stage reports use original \(U_{a+1}>0\), including merge states. No additional transient-risk condition is used.

Raw-risk asymptotics are proof devices, not a change of physical risk or its denominator. Source access, normalization, precise tiny parameters, report computation, target certification, routing and logs remain separate offline costs. The construction proves no practical training or total-computation advantage.

## 6. R7 contrast and scope

The earlier R7 exact-endpoint argument alone could not settle this question: moving every token to its unique exact fine optimum leaves open approximate targets. In particular, a strengthened version of its recursive family can retain all prepended coarse pairs and repair only its four-atom seed in one E and one S, provided each newly chosen perturbation is made small relative to the inherited strict factor-2 slack. This is an extra-margin observation, not a claim about every parameter selection allowed by R7, and it is not used in (G10).

The new construction avoids that gap by proving the finite uniform inequality (G8) for every qualified approximate target. It negates only the frozen universal local constant-repair statement. It does not establish a superlinear lower bound for every freely selected full sequence from capacity 2; no mechanism has been shown to force that sequence to enter P.

No unresolved source or physical-path gap was found in this participating-author check. Independent formal verification remains the parent author's single designated review step; this note is not such a review.
