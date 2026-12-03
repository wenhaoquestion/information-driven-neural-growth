# R14 participating author: an entropy-metric terminal comparison

P09-R14-INVERSE-SQRT-ACCURACY-MASS. Participating author, not the formal independent reviewer.

The live STOP file was absent on both checks made before this stable write. The five frozen R14 inputs were read. The only filesystem output of this author is this file. Scientific numerical evaluation, enumeration, scans, sampling, simulation, training, external search, installation, payment and upload are all zero.

## 1. Result and limitation

For every source and accuracy in the frozen R14 domain, there is one actual finite complete history in the original class with
\[
 \boxed{M<21/\varepsilon,\qquad S=N-3,\qquad W\le K.}
 \tag{1}
\]
The exact original unrestricted at-most-capacity TOTAL denominators, all original atoms, the once-free initial output, permanent tokens and repeated-motion charges remain unchanged. This is a new global partial upper bound. It does **not** settle the requested absolute bound of order \(\varepsilon^{-1/2}\), and is not offered as a complete positive endpoint.

The new ingredient is a relative Jensen-gap estimate in the coordinate \(\sqrt{\log(1/x)}\), with its reflected coordinate on the right. It gives a small terminal comparison partition. Its interior bins are used only to bound the risk of one eventual exact compressed optimum; they are never imposed as cut restrictions on earlier capacities. Thus the proof needs no capacity-preserving interior-bin snapping claim.

The fixed endpoint tails and their original/compressed comparison are reproved below for arbitrary positive masses. The only substantial previously accepted structural theorem used in the physical construction is R6's fixed-current exact-target injection bound on one fixed source, including its executable minimum-injection schedule. R13's uncertified upper candidates are not invoked.

Write
\[
 H(A)=\sum_{i\in A}m_i h(x_i),\quad
 G(A)=r(A)-H(A),\quad H_0=H([1,N])>0,
 \qquad L=\log\frac{\log2}{H_0}\ge0.
 \tag{2}
\]

## 2. New relative Jensen-gap lemma

**Lemma.** Let a nonempty set of weighted posteriors lie in an interval \([a,b]\subset(0,1/2]\). Suppose
\[
 \sqrt{\log(1/a)}-\sqrt{\log(1/b)}\le\delta,
 \qquad 0<\delta\le1/2.
 \tag{3}
\]
Then
\[
 \boxed{G(A)\le18\delta^2 H(A).}
 \tag{4}
\]
The identical statement holds after reflecting \(x\mapsto1-x\).

**Proof.** Normalize the weights within \(A\), let \(X\) have those normalized weights, and put \(u=\mathbb E X\), \(t=\log(1/b)\ge\log2\ge1/2\), and \(\Delta=\log(b/a)\). Entropy satisfies
\[
 H(A)/m(A)\ge\mathbb E[X\log(1/X)]\ge u t.
 \tag{5}
\]
Moreover, (3) gives
\[
 \Delta\le2\delta\sqrt t+\delta^2\le3\delta\sqrt t,
 \tag{6}
\]
since \(\delta\le1/2\le\sqrt t\).

First suppose \(0\le\Delta\le1\). The exact entropy Jensen gap is the mean Bernoulli relative entropy:
\[
 G(A)/m(A)=\mathbb E D_{\rm Ber}(X\Vert u).
\]
The elementary inequality \(\log v\le v-1\) gives
\[
 D_{\rm Ber}(x\Vert u)
 \le\frac{(x-u)^2}{u(1-u)}.
\]
Also \(\operatorname{Var}(X)\le(b-a)^2/4\): expand
\(\mathbb E[(X-a)(b-X)]\ge0\) to get
\(\operatorname{Var}(X)\le(u-a)(b-u)\), then use the arithmetic-geometric mean inequality. Since \(u\le1/2\) and \(u\ge a\), (5) implies
\[
 \frac{G(A)}{H(A)}
 \le\frac{(b-a)^2}{2u^2t}
 \le\frac{(e^\Delta-1)^2}{2t}
 \le\frac{2\Delta^2}{t}
 \le18\delta^2.
 \tag{7}
\]
Here \(e^\Delta-1\le(e-1)\Delta<2\Delta\) follows from convexity on \([0,1]\) and \(e<3\). No Taylor approximation of the actual Shannon risk is used.

If \(\Delta\ge1\), use \(h(u)\le u[\log(1/u)+1]\) and (5) to get
\[
 G(A)/m(A)\le u[\log(b/u)+1]\le u(\Delta+1)\le2u\Delta.
 \tag{8}
\]
The first inequality in (6) and \(\Delta\ge1\) imply
\[
 \sqrt t\ge\frac{1-\delta^2}{2\delta}\ge\frac3{8\delta}.
\]
Consequently
\[
 \frac{G(A)}{H(A)}\le\frac{2\Delta}{t}
 \le\frac{6\delta}{\sqrt t}\le16\delta^2\le18\delta^2.
 \tag{9}
\]
This proves the lemma, including a singleton or a zero-width interval, for which the gap is zero.

The separate small- and large-log-width estimates are necessary. A quadratic bound in ordinary posterior width alone becomes useless near zero; a pure log-ratio bound loses the square-root mesh in the central regime.

## 3. Fixed safe endpoint tails, with arbitrary masses

For any interval whose posteriors belong to \((0,z]\), \(z\le1/2\), let its mean be \(u\). Entropy concavity on \([0,z]\) gives
\[
 H(A)\ge m(A)(u/z)h(z).
\]
Together with \(h(z)\ge z\log(1/z)\) and
\(h(u)\le u[\log(1/u)+1]\), this yields
\[
 G(A)\le m(A)u[1+\log(z/u)]\le m(A)z\le z.
 \tag{10}
\]
The middle inequality is \(v[1+\log(1/v)]\le1\) for \(0<v\le1\). Reflection gives the suffix version. Adding an adjacent atom cannot reduce a Jensen gap, by entropy concavity.

Choose the longest prefix \(A\) contained in \(\{x_i\le1/2\}\) for which
\(G(A)\le\varepsilon H_0/4\), taking it empty if that half is empty. Choose the longest suffix \(B\) contained in \(\{x_i>1/2\}\) with the same bound. A singleton ensures existence on every nonempty half. They are disjoint. Let \(C\) be the remaining core interval and put
\[
 G_*=G(A)+G(B)\le\varepsilon H_0/2,
 \qquad \beta=m(C)=\beta_L+\beta_R.
 \tag{11}
\]

If \(\beta_L>0\), let \(z\) be the first excluded left-half posterior. Maximality and (10) give
\[
 \varepsilon H_0/4<G(A^+)\le z,
 \qquad H_0\ge\beta_L h(z)\ge\beta_L z\log(1/z).
 \tag{12}
\]
In particular \(\beta_L\log(1/z)<4/\varepsilon\). Also
\(H_0\ge\beta_L z\log2\), so
\[
 \beta_L L<4/\varepsilon+\beta_L\log(1/\beta_L).
\]
Zero side mass contributes zero without division. Apply the reflected argument to the right and use \(v\log(1/v)\le1/e\). Hence
\[
 \boxed{\beta L\le8/\varepsilon+2/e<8/\varepsilon+1.}
 \tag{13}
\]
Every retained core posterior on the left satisfies \(x_i>\varepsilon H_0/4\); every retained core posterior on the right satisfies \(1-x_i>\varepsilon H_0/4\).

Make one fixed mathematical compressed alphabet: the block \(A\) if nonempty, every core atom separately, and the block \(B\) if nonempty, each with its original mass and its mean posterior. Let its size be \(q\), its exact at-most-\(k\) optimum be \(V_k\), and its singleton risk be
\[
 H_c=H_0+G_*\le(1+\varepsilon/2)H_0.
 \tag{14}
\]
All compressed means are strictly ordered and interior. Any compressed interval partition expands to an original interval partition with exactly the same TOTAL risk.

For \(2\le k\le\min(q,N-1)\),
\[
 \boxed{U_k\le V_k\le U_k+G_*\le(1+\varepsilon/2)U_k.}
 \tag{15}
\]
For completeness, the original unrestricted optimum has an exactly-\(k\) interval representative: with fixed cell reports the binary cross-entropies are affine in \(x\), with ordered slopes, so assign each atom to a minimum report in ordered fashion and refit; strict entropy concavity rules out fewer than \(k\) cells. From such an original optimum, if there is a cut inside the prefix \(A\), first overlay its right interface and then remove every internal cut of \(A\). At most one cut is added and at least one removed. Refinement lowers risk, and merging its fragments increases risk by at most \(G(A)\), since their total entropy risk is at least \(H(A)\). Perform the corresponding operation for the suffix \(B\). There are at most \(k\) cells, no internal tail cut, and risk at most \(U_k+G_*\). Refine at unused compressed gaps if exact \(k\) cells are needed. This proves (15). These are offline comparison operations, not physical free merges or deletions.

Only the two endpoint tails are cut restrictions. No corresponding assertion for interior blocks is used.

## 4. A terminal comparison of controlled cell count

Assume \(\beta>0\), and set
\[
 T=\log\frac4{\varepsilon H_0}
   =L+\log\frac4{\varepsilon\log2},
 \qquad \delta=\frac{\sqrt\varepsilon}{6}\le\frac12.
 \tag{16}
\]
On the left core, group consecutive atoms according to bins of width \(\delta\) in \(y=\sqrt{\log(1/x)}\), beginning at \(\sqrt{\log2}\). On the right use \(y=\sqrt{\log(1/(1-x))}\). Endpoints can be assigned consistently to either adjacent bin. Discard empty bins. Every occupied bin spans at most \(\delta\) in its coordinate and is an original consecutive interval. By (12) and its reflection, all these coordinates lie between \(\sqrt{\log2}\) and \(\sqrt T\).

On each side there are at most \(1+\sqrt T/\delta\) occupied bins. Together with the at most two nonempty tails, this defines a partition \(Q_*\) of the compressed alphabet into \(k_*\) nonempty consecutive cells, with
\[
 k_*\le q,\qquad
 \boxed{k_*\le4+12\sqrt{T/\varepsilon}.}
 \tag{17}
\]
The Jensen lemma gives each core bin gap at most
\(18\delta^2H(\text{bin})=(\varepsilon/2)H(\text{bin})\). Summing over all core bins and using (11),
\[
 \boxed{R(Q_*)\le H_0+G_*+(\varepsilon/2)H(C)
 \le(1+\varepsilon)H_0.}
 \tag{18}
\]
This is an exact entropy statement on the original source, including every internal atomic entropy. The bins need not be optimal and are not actually committed as cells by the construction below.

If \(\beta=0\), the tails already form the whole compressed alphabet, so \(q\le2\) and the small-source construction in Section 6 applies.

## 5. Actual global history when \(q\ge5\)

Let \(s=\max\{2,k_*\}\le q\). The same fixed compressed alphabet is used for every paid transition. Choose one exact compressed \(V_2\) partition once as the free physical initial output. Let
\[
 r=\min\{s,q-1,N-1\}.
\]
For each \(k=2,\ldots,r-1\), retain the actual exact \(V_k\) output and apply the accepted R6 fixed-current theorem to the pair \(k,k+1\). It supplies an exact compressed \(V_{k+1}\) target and a minimum ordered injection of old tokens costing at most
\[
 \frac{1-w_1-w_q}{2}\le\frac\beta2,
 \tag{19}
\]
where \(w_1,w_q\) are the two endpoint compressed masses. The inequality holds because each nonempty endpoint tail is an endpoint compressed atom; if one tail is absent, excluding the other endpoint core atom only makes the left side smaller.

Execute that true minimum injection by moving right-going old tokens from right to left, then left-going tokens from left to right, and finally insert the sole unmatched target cut by the stage's one S. Ordered targets make every E a legal adjacent merge/re-split without crossing a neighboring token. At every output, the obtained actual exact target, including all persistent identities, is retained as the next state. There are no early unmatched cuts in a consecutive-capacity transition. Every output through \(r\) obeys (15).

The terminal cases are explicit:

1. If \(s\le q-1\), the actual state at \(s\) is exact compressed. Since \(Q_*\) is feasible at capacity \(s\),
   \(V_s\le R(Q_*)\le(1+\varepsilon)H_0\). Thereafter use one S at any unused original gap per stage through \(N-1\). All these actual outputs refine that same state, and therefore have risk at most \((1+\varepsilon)H_0\le(1+\varepsilon)U_k\). Releasing original atoms inside a tail now uses only these ordinary S actions.
2. If \(s=q\le N-1\), the actual exact state at \(q-1\) has precisely one missing compressed cut. The next S adds it and reaches all compressed atoms, of risk \(H_c\). Continue with original S refinements through \(N-1\). R6 is never invoked at target capacity \(q\).
3. If \(s=q=N\), the required endpoint is the already attained exact output \(N-1\). No capacity-\(N\) output is added, and no terminal condition beyond the requested range is required.

These cases also cover a comparison with fewer than two cells by the definition of \(s\); whenever needed it can be refined to two compressed cells without increasing risk. Every prescribed selection is finite. No infimum is substituted for an attained history.

There are at most \(r-2\le\max\{k_*-2,0\}\) paid consecutive transitions, each bounded by (19). Thus the cost of this same complete history satisfies
\[
 M\le\frac\beta2\max\{k_*-2,0\}
 \le\frac\beta2 k_*
 \le2\beta+6\beta\sqrt{T/\varepsilon}.
 \tag{20}
\]
Repeated movement by a token at different stages is included again in this sum. There is no concatenation of endpoint guarantees from incompatible histories.

To close the source-independent bound, (13), (16), \(\beta\le1\), and \(\log2\ge1/2\) imply
\[
 \beta^2T
 \le\beta L+\log(8/\varepsilon)
 <8/\varepsilon+1+\log(8/\varepsilon)
 <\frac{21}{2\varepsilon}.
 \tag{21}
\]
For the last inequality, \(1\le1/(2\varepsilon)\), and
\(\varepsilon\log(8/\varepsilon)\le\tfrac12\log16=2\log2<2\): the function on the left is increasing on \((0,1/2]\), as its derivative is \(\log(8/\varepsilon)-1>0\). Since \(\sqrt{21/2}<10/3\), (20) gives
\[
 M<2+20/\varepsilon\le21/\varepsilon.
 \tag{22}
\]
All comparisons are analytic inequalities; none was estimated by testing sources or parameter values.

## 6. Small compressed sources

R6 is not applied outside \(q\ge5\).

- For \(q=1\), choose any original two-cell refinement of the single block once, then use only S. All outputs refine a partition of risk \(H_c\).
- For \(q=2\), start at the two compressed atoms and use S only.
- For \(q=3\), start at an exact compressed \(V_2\) partition; one S supplies its missing compressed cut, after which use original S refinements.
- For \(q=4\), choose exact compressed two- and three-cell optima. If the old cut is one of the two target cuts, insert the other by S. Otherwise move the old token to a nearest target cut by one true E, then insert the other by S. The E crosses at most the whole unit mass and hence costs at most one; the unmatched cut is outside the movement interval. Next add the last compressed cut by S and continue with original S refinements.

The early exact compressed outputs satisfy (15); the later refinements have risk at most \(H_c\le(1+\varepsilon/2)H_0\). Since \(N\ge5\), every mentioned small-source stage is in the original range. These histories have \(M\le1<21/\varepsilon\). No small-source terminal comparison or source-size exception is suppressed.

## 7. Physical protocol and separate costs

Every E is performed before its stage's S, on \(p=K-1\) complete cells. Its actual resident sequence is
\[
 p,\quad p+1,\quad p+1,\quad p,\quad p-1,\quad p,\quad p,
\]
followed by S reaching \(K\). This is the stipulated one-buffer implementation: create the merged buffer while serving the old state; commit the merged route; release the two old cells one at a time; create the additional child and prepare both reports; commit the re-split. Thus \(W\le K\), within \(K+1\), and every output closes all transactions and releases the buffer. Ordinary S increases the complete cell count by one. There are exactly \(N-3\) S actions in the entire history.

For each E on the actual adjacent cells \(D,E\) and its actual replacement children \(D',E'\), report
\[
 R(P),\quad
 R(P^-)=R(P)-r(D)-r(E)+r(D\cup E),\quad
 R(P')=R(P)-r(D)-r(E)+r(D')+r(E').
 \tag{23}
\]
Buffer creation serves \(P\); merged-route commitment, old-cell release and report preparation serve \(P^-\); re-split commitment serves \(P'\). S serves its old state until its refinement commits. Initial \(P_2\) is normalized by original \(U_2\). Every later stage entry and every E, merged, buffer and S service state is normalized by original new-stage \(U_K\), even if fewer cells are temporarily serving. No transient risk ceiling is added or claimed.

The compressed alphabet is a restriction on allowed cuts during the exact-prefix construction, not a copied source or a collection of additional physical cell objects. Crossing a compressed block pays the sum of all its original atomic masses. The interior bins of \(Q_*\) are an offline comparison only. No token is deleted, renamed, replaced, reset or moved across a neighbor; no original atom is divided; no free merge, boundary deletion or model copy occurs. Source-reading and scalar comparison objects do not evade the resident-cell rule.

Source access and normalization, prefix masses and moments, the exact safe-tail predicates, original \(U_k\), compressed \(V_k\), exact optimum and injection selection, rejected candidates, comparison-bin construction, numerical precision required for exact comparisons, refitting, routing writes, every risk report, permanent-token records, logs and storage all remain separate costs. The construction proves existence of a finite history with (1); it neither implements a cheap optimizer nor proves a general linear bound on J or an advantage for neural training.

## 8. Failed routes, new scope, and provenance

1. A universal terminal partition with only \(O(\varepsilon^{-1/2})\) cells would make the desired bound immediate via R6, but this author established no such theorem. The entropy-metric span diverges as a posterior approaches an endpoint. Retaining that source dependence and multiplying by the safe-core mass gives (22), which has exponent one, not one half.
2. A direct extension of the endpoint comparison \(V_k\le U_k+\sum G(\text{bin})\) to arbitrary interior bins was considered and rejected as unsupported. With a symmetric interior pair at \(1/2\pm d\) and external clusters on either side, rounding the single internal cut can lose a term linear in \(d\), whereas that pair's own Jensen gap is quadratic in \(d\). No such interior-bin snapping inequality is used. The exact source-dependent statement needed here is instead the terminal comparison (18).
3. A risk-drop epoch clock alone continues to cost an inverse-accuracy factor. No second-order estimate for the quality of all intermediate refinements was proved, so a proposed square-root spacing of risk anchors was not retained.
4. The new estimate (4) and the terminal switch avoid a risk-range clock entirely. Equations (17)--(22) are not a reparameterization of the prior fixed-safe-tail epoch method. The source-specific bound (20) is stronger than its universal simplification, but it does not furnish an absolute square-root coefficient because \(\beta\sqrt T\) is not bounded uniformly in \(\varepsilon\) by this proof.
5. The author read R13 COORDINATOR_ACCEPTANCE.md, THEORY.md and FAILED.md, the explicitly uncertified AUTHOR_PRECISION_GEOMETRY.md as a lead, R12 THEORY.md, and R6 THEORY.md. R13's accepted logarithmic lower obstruction remains untouched. Its uncertified upper-clock statements are neither accepted dependencies nor proof steps here. R12's endpoint-tail algebra is reproduced in Sections 3--4 rather than silently enlarged in scope.
6. The R14 requested \(C\varepsilon^{-1/2}\) upper endpoint and the stated all-history negative endpoint remain unresolved by this author. This is an author-stage contribution and consumes no formal independent review. Any later alteration of this stable file must first be reported to the root so its actual preimage bytes and hash are preserved.

