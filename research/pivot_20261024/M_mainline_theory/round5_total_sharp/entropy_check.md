# Independent proof and attempted falsification of the four-cell entropy lemma

P09-M5-TOTAL-SHARP, 2026-10-25. Pure analysis; no numerical experiment. This note checks the coordinator's candidate in SEED_PROOF.md without using or reviewing the M4 construction, overlap reduction, or conditional upper theorem.

**Verdict:** the four-cell lemma is correct as stated. The entropy subtraction, unnormalized masses, ties, and threshold cases all preserve the claimed non-asymptotic bound. The entropy on its right-hand side is the aggregate **total** entropy, not an excess-risk quantity.

## Statement

Use natural logarithms and binary entropy

\[
h(x)=-x\log x-(1-x)\log(1-x).
\]

Let \(m_i\ge\gamma>0\), \(\sum_{i=1}^4m_i\le1\), and
\(0<x_1\le x_2\le x_3\le x_4<1\). Put

\[
H_i=m_i h(x_i),\qquad H=\sum_{i=1}^4H_i,
\]

\[
J_{ij}=(m_i+m_j)h\!\left(\frac{m_ix_i+m_jx_j}{m_i+m_j}\right)-H_i-H_j.
\]

If \(L=\log(1/\gamma)\ge1\), define

\[
t=\frac{1}{L+1},\qquad C=\frac{L+1}{\log(L+1)}.
\]

Then

\[
\boxed{\min\{J_{12},J_{23},J_{34}\}\le CH.} \tag{1}
\]

In fact, the four positive masses already imply \(\gamma\le1/4\), hence \(L\ge\log4>1\). The stated assumption \(L\ge1\) is therefore automatic whenever these four masses exist.

## Elementary entropy bounds

For \(0<q<1\),

\[
q\log(1/q)\le h(q)\le q\{\log(1/q)+1\}. \tag{2}
\]

The lower bound drops the nonnegative term \(-(1-q)\log(1-q)\). For the upper bound, the inequality \(-\log(1-q)\le q/(1-q)\) gives \(-(1-q)\log(1-q)\le q\).

Also \(0\le h(q)\le\log2\). Symmetry and concavity imply

\[
q\in[t,1-t],\quad 0<t\le\tfrac12
\quad\Longrightarrow\quad h(q)\ge h(t). \tag{3}
\]

All of these statements extend continuously to the endpoints when needed.

## Case 1: the two left centroids are in the small tail

Suppose \(x_2\le t\). Define

\[
M=m_1+m_2,\qquad z=m_1x_1+m_2x_2,
\qquad s=\log(1/x_2).
\]

Here \(M\le1\), \(z\ge m_2x_2\ge\gamma x_2\), and therefore

\[
\log(M/z)\le\log(1/z)\le L+s. \tag{4}
\]

Applying the upper entropy bound in (2) to the actual pair mass and actual label mass yields

\[
Mh(z/M)\le z\{\log(M/z)+1\}
\le z(L+s+1). \tag{5}
\]

Since both \(x_1,x_2\le x_2\), the lower bound in (2) gives

\[
H_1+H_2
\ge m_1x_1\log(1/x_1)+m_2x_2\log(1/x_2)
\ge zs. \tag{6}
\]

Subtracting (6) from the upper estimate (5) is valid because the subtracted quantity is bounded **below**. More explicitly,

\[
\begin{aligned}
J_{12}
&=Mh(z/M)-(H_1+H_2)\\
&\le z(L+s+1)-(H_1+H_2)\\
&\le z(L+1)\\
&\le\frac{L+1}{s}(H_1+H_2).
\end{aligned} \tag{7}
\]

Finally \(s\ge\log(1/t)=\log(L+1)>0\), so

\[
J_{12}\le C(H_1+H_2)\le CH. \tag{8}
\]

This is a finite-L inequality. It does not replace any original mass by a normalized mass and does not use an asymptotic approximation.

## Case 2: the two right centroids are in the large tail

Suppose \(1-x_3\le t\). Reflect the last two centroids and reverse their order:

\[
(m_4,1-x_4),\qquad(m_3,1-x_3).
\]

Their sorted values lie in \((0,t]\); their masses still exceed \(\gamma\), and their sum is at most one. Entropy and merge gaps are invariant under \(x\mapsto1-x\). Case 1 therefore gives

\[
J_{34}\le C(H_3+H_4)\le CH. \tag{9}
\]

If both tail conditions hold, either argument suffices; no disjointness of the cases is required.

## Case 3: neither tail condition holds

Now \(x_2>t\) and \(1-x_3>t\), hence

\[
t<x_2\le x_3<1-t.
\]

Both middle centroids belong to \([t,1-t]\). By (3),

\[
H_2+H_3\ge(m_2+m_3)h(t). \tag{10}
\]

Dropping the nonnegative original entropy from the merge gap and using the maximum of binary entropy gives

\[
J_{23}\le(m_2+m_3)\log2
\le\frac{\log2}{h(t)}(H_2+H_3). \tag{11}
\]

The lower bound in (2) at t implies

\[
h(t)\ge t\log(1/t)
=\frac{\log(L+1)}{L+1}=\frac1C.
\]

Thus

\[
J_{23}\le(\log2)C(H_2+H_3)\le CH, \tag{12}
\]

where the last step uses \(\log2<1\) and \(H_2+H_3\le H\). These three exhaustive cases prove (1).

## Boundary and scope checks

1. **Tied centroids.** Strict ordering is unnecessary. All comparisons above are weak where needed. If adjacent centroids coincide, that merge has gap zero and the conclusion also follows immediately.
2. **Threshold equality.** \(x_2=t\) is included in Case 1; \(x_3=1-t\) is included in Case 2. The residual case really contains two middle centroids in the entropy-controlled interval.
3. **Extremely small probabilities.** The proof remains valid with arbitrarily large \(s\). Neither \(x_i\) nor a cell mass is assumed bounded away from zero independently of \(\gamma\). For the original statement all centroids are interior, so the divisions and logarithms used in Case 1 are well-defined. If the lemma were needed at endpoints, its conclusion follows by continuity; if \(x_2=0\), then \(J_{12}=0\) directly.
4. **Unnormalized four-cell collections.** The sum may be strictly below one. The only total-mass bound used is \(M\le1\) in (4). There is no need to renormalize a collection, and doing so would unnecessarily change the numerical mass floor.
5. **Aggregate mass floor.** A nonempty aggregate of source atoms each of mass at least \(\gamma\) has mass at least \(\gamma\). Aggregation does not require a new or smaller floor. Its posterior mean may coincide with another aggregate's mean; item 1 covers that possibility.
6. **Entropy quantity.** For aggregate cells of a partition, \(H=\sum m_i h(x_i)\) is that partition's total conditional entropy. It includes the source Bayes baseline and the partition's excess loss. Replacing H by the excess alone is unsupported by the proof.
7. **No geometric assumption.** Sorting the four aggregate means is merely a relabeling. It imposes no continuity restriction on the original cells. The chosen pair may always be merged as whole cells, regardless of their original memberships.
8. **No constant optimality claim.** The proof retains the coordinator's stated C. It does not claim that C, or the induced hierarchy leading constant, is optimal.

## Why four cells cannot be replaced by three

The residual case is the crucial count: ruling out a left-tail pair and a right-tail pair among four ordered centroids leaves **two** middle centroids with entropy at least h(t). Among three centroids there would only be one middle centroid, so the same argument supplies no pair to merge.

Indeed, the analogous three-cell merge statement of order \(L/\log L\) is false. This can be seen without invoking or rederiving any earlier hierarchy result. Take

\[
w=e^{-L},\quad a=(1-w)/2,
\qquad (m_1,m_2,m_3)=(a,w,a),
\qquad(x_1,x_2,x_3)=(w^2,1/2,1-w^2).
\]

The minimum mass is \(\gamma=w\), and its total entropy is

\[
H=2a h(w^2)+w\log2\sim w\log2.
\]

For the left pair, \(M=a+w\to1/2\) and \(z=aw^2+w/2\sim w/2\). The elementary expansion
\(Mh(z/M)=z\log(M/z)+z+O(z^2/M)\) gives merged risk \(\sim wL/2\). The original entropy subtracted is \(O(w)=o(wL)\), so \(J_{12}\sim wL/2\). Reflection gives \(J_{23}\sim wL/2\); the two outer cells have gap \(J_{13}=2a\{\log2-h(w^2)\}\to\log2\). Hence even the cheapest of all three pair merges satisfies

\[
\frac{\min J_{ij}}{H}\sim\frac{L}{2\log2},
\]

which exceeds every fixed multiple of \(L/\log L\). This only demonstrates the four-cell lemma's cell-count boundary; it makes no new claim about the sharp hierarchy price at another capacity.

## Attribution and completion

The candidate inequality and threshold choice came from the coordinator's SEED_PROOF.md. This note independently checked the proof and attempted the listed failure modes. The proof uses only elementary binary entropy bounds. Internal agreement does not establish external originality. No old lower bound or numerical certificate was rerun, and no numerical budget was consumed.
