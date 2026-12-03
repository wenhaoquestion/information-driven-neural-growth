# R15 author counterexample search and a finite nonzero calibration

Participating author, not the formal reviewer. The divergent counterexample endpoint is **not established**. This note proves a finite calibration against all exact continuous optima and all pivots, records an exact potential identity, and preserves the failed counterexample directions. None of the failures is an impossibility theorem for the frozen question.

## 1. A finite family whose normalized static quantity stays positive

For every integer \(k\ge8\), set
\[
 a=\frac1{1000},\qquad N=k^2,\qquad m_i=\frac1N,\qquad
 x_i=\frac12+a\frac{i-(N+1)/2}{N}\quad(1\le i\le N).
 \tag{1}
\]
All masses are positive and normalized; the posteriors are strictly increasing and belong to \(((1-a)/2,(1+a)/2)\subset(0,1)\). Also \(N\ge5\) and \(2\le k\le N-1\). The optimum and entropy below are those of these actual finite original atoms. Write
\[
 G(P)=R(P)-H_0,\qquad G_k=U_k-H_0,
 \qquad Q_k=\frac{A_k^2G_k}{H_0}.
\]
We will prove
\[
 \boxed{\frac{a^2}{512}\le Q_k\le\frac{a^2}{3}\qquad(k\ge8).}
 \tag{2}
\]
Thus an absolute constant in the proposed positive theorem, if such a theorem is true, must be at least \(1/(512\cdot10^6)\). This family does not give divergence and does not resolve existence of a universal constant.

### 1.1. Exact finite cell-gap estimates

Throughout the posterior range in (1),
\[
 4\le-h''(x)=\frac1{x(1-x)}\le\frac4{1-a^2}.
 \tag{3}
\]
Taylor's theorem about the weighted mean, with cancellation of the linear term, therefore gives for any cell \(C\)
\[
 2\sum_{i\in C}m_i(x_i-\bar x_C)^2
 \le r(C)-\sum_{i\in C}m_ih(x_i)
 \le\frac2{1-a^2}\sum_{i\in C}m_i(x_i-\bar x_C)^2.
 \tag{4}
\]
For a continuous cell containing \(n\) consecutive atoms, the arithmetic progression (1) gives exactly
\[
 \sum_{i\in C}m_i(x_i-\bar x_C)^2
 =\frac{a^2n(n^2-1)}{12N^3}.
\]
Consequently every continuous \(k\)-cell partition with cell masses \(p_1,\ldots,p_k\) satisfies
\[
 \frac{a^2}{6}\left(\sum_{j=1}^kp_j^3-N^{-2}\right)
 \le G(P)\le
 \frac{a^2}{6(1-a^2)}\left(\sum_{j=1}^kp_j^3-N^{-2}\right).
 \tag{5}
\]
The subtracted \(N^{-2}\) is the actual finite singleton variance correction. No intrinsic entropy is discarded, and no continuous limit is used.

The frozen premise supplies continuous exact representatives of original unrestricted \(U_k\). Applying the lower bound in (5) to any such representative, and using \(\sum p_j^3\ge k^{-2}\), yields
\[
 G_k\ge\frac{a^2}{6}(k^{-2}-N^{-2})
 =\frac{a^2}{6k^2}(1-k^{-2})
 \ge\frac{a^2}{8k^2}.
 \tag{6}
\]
The equal-cell grid \(B_k\), with \(k\) atoms per cell, is feasible since \(N=k^2\). Original optimality and (5) also give
\[
 G_k\le G(B_k)\le\frac{a^2}{6(1-a^2)k^2}
 \le\frac{a^2}{3k^2}.
 \tag{7}
\]

### 1.2. Every exact optimum is sufficiently close to the equal grid

Fix any \(P\in\mathcal O_k\), not a specially selected optimizer. Put
\[
 b=1/k,\quad e_j=p_j-b,\quad
 \Delta=\sum_jp_j^3-b^2.
\]
Comparing the lower estimate for \(G(P)\) with the upper estimate for the feasible grid, through the original equality \(G(P)=G_k\), gives
\[
 \Delta\le\frac{a^2}{1-a^2}(k^{-2}-N^{-2})
 \le\frac{2a^2}{k^2}.
 \tag{8}
\]
Since \(\sum e_j=0\), direct expansion gives the identity
\[
 \Delta=\sum_je_j^2(p_j+2/k)\ge\frac2k\sum_je_j^2.
\]
Thus \(\sum e_j^2\le a^2/k\). If \(c_j\) is its \(j\)-th cut and \(\alpha_j=c_j/N\), then
\[
 \alpha_j-j/k=\sum_{\ell\le j}e_\ell,
\]
and Cauchy--Schwarz implies
\[
 D(P):=\sum_{j=1}^{k-1}|\alpha_j-j/k|
 \le(k-1)\sqrt{k\sum_\ell e_\ell^2}\le ak.
 \tag{9}
\]
This is an exact optimality argument covering every member of \(\mathcal O_k\). It neither asserts uniqueness nor assumes the equal grid itself is exact optimal.

### 1.3. Every pivot retains a large static potential

For any pivot atom \(q\) and any cut \(c_j\), equal masses give
\[
 \phi_q(c_j)=
 \begin{cases}(q-c_j-1)/N,&c_j<q,\\(c_j-q)/N,&c_j\ge q.
 \end{cases}
\]
In particular \(\phi_q(c_j)\ge|\alpha_j-q/N|-1/N\). The triangle inequality and (9) imply
\[
 \Phi_q(P)\ge
 \sum_{j=1}^{k-1}|j/k-q/N|-ak-(k-1)/N.
 \tag{10}
\]
For the equally spaced real points \(j/k\), their median minimizes total absolute distance, and direct summation gives
\[
 \min_{z\in\mathbb R}\sum_{j=1}^{k-1}|j/k-z|
 =\frac{\lfloor(k-1)^2/4\rfloor}{k}\ge\frac{k-2}{4}.
 \tag{11}
\]
Since \(N=k^2\), (10)--(11) yield
\[
 \Phi_q(P)\ge\frac{k-2}{4}-ak-\frac1k\ge\frac k8
 \qquad(k\ge8).
 \tag{12}
\]
For the last inequality it suffices that
\(k(1/8-a)\ge1/2+1/k\): its left side is at least \(1-8/1000>5/8\), while its right side is at most \(5/8\).

Both \(P\in\mathcal O_k\) and \(q\in\{1,\ldots,N\}\) were arbitrary. Taking both finite minima therefore proves \(A_k\ge k/8\), with no bad-optimum or bad-pivot substitution.

Since \(H_0\le\log2<1\), (6) and (12) prove the lower bound in (2). For completeness, the two endpoint pivots satisfy, for every partition,
\[
 \Phi_1(P)+\Phi_N(P)=(k-1)(N-2)/N,
\]
so \(A_k<k/2\). The posterior range lies in \([1/4,3/4]\), where entropy concavity gives
\(h(x)\ge2\min(x,1-x)\log2\ge1/4\); hence \(H_0\ge1/4\). Together with (7) this proves the upper bound in (2).

## 2. Exact potential geometry used to reject a misleading template

For any continuous \(k\)-cell partition, let \(r_i\in\{1,\ldots,k\}\) be the rank of the cell containing atom \(i\). Reversing the finite sums in the frozen definition gives the exact identity
\[
 \boxed{\Phi_p(P)=
 \sum_{i<p}(r_i-1)m_i+
 \sum_{i>p}(k-r_i)m_i.}
 \tag{13}
\]
Indeed, for \(i<p\), precisely the \(r_i-1\) cuts strictly before \(i\) contribute its mass; for \(i>p\), precisely the \(k-r_i\) cuts at or after \(i\) contribute. The pivot atom never contributes.

For example, attempting to separate two cut groups by only one overwhelmingly heavy central atom does not by itself force a large minimized potential: that atom can be chosen as pivot and its mass disappears from (13). Other atoms and their cell ranks still matter. This observation is not an upper bound for arbitrary exact optima.

## 3. Preserved unsuccessful counterexample directions

The following exploratory statements are not used in the proof of (2). They record why no claimed divergent finite family was produced.

1. **An unweighted endpoint high-rate coefficient.** A formal density proportional to \(x^{-2}[\log(1/x)]^{-3/2}\) on a truncated small-posterior interval suggests a large ratio between the usual unweighted high-rate coefficient and intrinsic entropy. The formal integral behind that suggestion contains \(\int dx/[x\sqrt{\log(1/x)}]\). However, most mass lies near the extreme endpoint while the formal cut density is farther inward. Most cut locations then approach a common cumulative-mass coordinate, and a pivot there suppresses the potential. No finite discretization with a divergent minimized quantity was certified; the high-rate approximation itself is not invoked as a theorem.

2. **Mirrored endpoint components.** Mirroring the preceding template near \(1\) puts both sets of formal inward cuts near the same cumulative-mass coordinate between the two endpoint bulk masses. Two visually separated posterior components therefore do not ensure separated cut positions in the mass metric. This was a failed construction heuristic, not a proof that all mirrored families obey a universal bound.

3. **Two ordered chains near the same endpoint.** Two heavy-first-atom components could separate their formal cut mass coordinates. But their posterior order forces the farther-out chain to occupy a much smaller absolute posterior scale. In the attempted equal-complexity parameter choices, its entropy and quantization scale became exponentially smaller; reducing the inner chain's mass to compensate also reduced the potential separation. No parameters were found that certify divergence after exact global allocation of cells. No general no-go claim follows.

4. **Inserting a central heavy atom.** A central mass might appear to separate many cuts. Equation (13) shows that a single such atom can be removed from the potential by pivot choice. With multiple separating masses, the entropy cost of their interior posteriors also entered the attempted normalization and defeated the proposed parameter balances. Only the exact single-atom exclusion in (13) is a proved statement; the multi-mass balancing discussion remains exploratory.

5. **Unequal high-rate component allocations.** Formally writing \(w=(f/[x(1-x)])^{1/3}\), \(W=\int w\), and \(B\) for \(\int w\) times distance to a pivot in cumulative mass suggests the expression \(WB^2/H_0\), rather than \(W^3/H_0\). A large contribution to \(W\) alone need not force a large \(B\). Attempts to combine one hard endpoint component with one outward-cut component encountered an entropy cost for the latter. There is no proved finite comparison between these formal integrals and all exact discrete optima in this note.

6. **Near-full capacity and many forced singleton cuts.** Making a chosen \((N-1)\)-cell partition have many cuts on both sides of bulk mass is easy, but original exact optimality would merge whichever available adjacent pair has the smallest gap. Fine endpoint clusters introduce very cheap competing mergers. No all-candidate optimum certificate was obtained. A chosen bad partition cannot establish the frozen negative endpoint.

An intermediate plan was to reuse the accepted R14 Fisher-flat family and its exact-output cut-displacement comparison. Before any author file was written, this was replaced by the linear finite family (1): the simpler curvature sandwich proves exactly the weaker static calibration needed here, without importing the R14 Taylor or midpoint estimates. The Fisher-flat route was not claimed as a second result or tested numerically.

## 4. Scope, sources, and costs

The proved result is the bounded nonzero calibration (2), not divergence and not a universal upper bound. It certifies all exact continuous optima and all pivots on the actual finite family (1). Original unrestricted \(U_k\), original \(H_0\), and all intrinsic entropies are retained. It gives no lower bound for actual physical movement, because the accepted reverse-prefix accounting subtracts initial and birth potentials from the final potential. The R14 inverse-square-root actual-path endpoint remains open.

Read scope: the five frozen R15 files; the accepted R14 AUTHOR_REVERSE_REDUCTION.md; and bounded portions of R14 THEORY.md containing the static reduction and the Fisher-flat estimates considered during development. The proof in Section 1 relies only on the definitions and the continuous exact-representative premise of the frozen R15 question, elementary Taylor/variance identities, and finite sums. It has no scientific dependence on the exploratory high-rate discussion.

Scientific numerical evaluations, enumeration, scans, sampling, simulations, training, external search, installation, paid actions, and uploads: all zero. Reads and this author-file write are the only resource actions. Source access, original exact optimizer selection, candidate comparisons, exact precision, and pivot evaluation remain separate algorithmic costs; the all-candidate proof is not a computational complexity claim. No old delivery, frozen input, global control, or other user chat was changed. This stable first-write draft must be archived by its actual bytes before any later modification or formal review.
