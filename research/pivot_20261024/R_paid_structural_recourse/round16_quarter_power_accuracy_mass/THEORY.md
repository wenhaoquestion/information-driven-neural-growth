# R16: a matched quarter-power finite family; the all-source endpoint remains open

P09-R16-QUARTER-POWER-ACCURACY-MASS. **Strict partial result.** Neither the universal positive endpoint nor the divergent normalized all-history negative endpoint is established. The scientific package comprises this manuscript and the three R16 author appendices. Their development notes distinguish proved statements from unclosed routes; none is an independent review.

## 1. What is new, and the precise quantifiers

Keep all five frozen inputs. The original source has positive normalized masses, strictly ordered interior binary posteriors, natural-log entropy, original intrinsic risk \(H_0\), and original unrestricted deterministic at-most-\(k\) TOTAL optimum \(U_k\). The physical path has all outputs \(2,\ldots,N-1\), one free qualified \(P_2\), permanent tokens, exactly one S per stage, true E transactions, repeated fees, and \(W\le K+1\). This round changes no protocol.

**Theorem A — one full quarter-power path on an explicit finite class.**
Fix \(0<\varepsilon\le1/2\), let \(L=2^d\) be the least power of two at least \(\varepsilon^{-1/4}\), and fix \(0<a\le1/10\). For any positive integer multiple \(N\) of \(L^2(2L)!\), take
\[
 m_i=1/N,\qquad t_i=\frac{i-(N+1)/2}{N},\qquad
 x_i=\frac{1+\sin(2at_i)}2.
 \tag{1}
\]
There exists one attained finite complete original history with
\[
 \boxed{M<4\varepsilon^{-1/4},\qquad S=N-3,\qquad W\le K,}
 \tag{2}
\]
and \(R(P_k)\le(1+\varepsilon)U_k\) for every required output, including \(P_2\).

This is a new actual path construction, not an improvement of the old lower-bound constant. Its restrictions — equal masses, the Fisher-flat posterior curve, and the finite divisibility — are essential to the present proof and have not been removed.

**Corollary B — the same finite family has matching order.**
For \(T\ge4\), choose
\[
 a=10^{-3},\quad \varepsilon_T=10^{-12}T^{-4},\quad
 L_T=\min\{2^d:2^d\ge1000T\},\quad
 N_T=T^2T!\,L_T^2(2L_T)!,
 \tag{3}
\]
and use (1) with this same \(N_T\). Then the full allowed class is nonempty and
\[
 \boxed{\frac{\varepsilon_T^{-1/4}}{16000}
 \le \inf_{\sigma\in F_{1+\varepsilon_T}(D_T)}M(\sigma)
 <4\varepsilon_T^{-1/4}.}
 \tag{4}
\]
The lower half is a direct enlargement-of-\(N\) consequence of accepted R14, proved in Section 5. It is not a new stronger lower bound. The upper half is Theorem A. Thus the normalized infimum on this particular common family stays bounded above and away from zero; it does not diverge.

**Proposition C — a proposed stronger stagewise rigidity fails.**
There are actual finite sources and accuracies \(\varepsilon_s\downarrow0\), with
\(k_s\varepsilon_s^{1/4}\to\infty\) and
\(k_s\varepsilon_s^{1/3}\to0\), for which two qualifying consecutive outputs can be joined by a legal stage of cost \(<1/(4s)\to0\). That stage can be embedded in a complete qualifying history. This excludes a uniform positive cost for *every* stage throughout that intermediate capacity range. It says nothing about the total cost of the embedding.

No statement here bounds all-source mass by the quarter power, produces normalized all-history divergence, or settles the previously open general square-root or static-potential questions. The accepted general \(21/\varepsilon\) upper remains prior context.

## 2. Finite Shannon estimates for Theorem A

AUTHOR_JOINT_PATH_UPPER.md gives the detailed constructive proof. The substantive accepted inputs are R6's fixed-current exact-next injection bound and R14's uniform finite Fisher-flat Taylor estimate. They are read-only dependencies, not a new formal review of old work.

Let \(R_N\) denote actual finite TOTAL risk, \(H_c=\int_{-1/2}^{1/2}h(x(t))\,dt\), and \(\eta=a^4/(4N^2)\). For any actual contiguous partition with cell masses \(p_j\), accepted R14 gives
\[
 \left|R_N(P)-H_c-\frac{a^2}{6}\sum_jp_j^3\right|
 \le a^4\sum_jp_j^5+\eta.
 \tag{5}
\]
Indeed \(-h''(x(t))x'(t)^2=4a^2\); the interval Jensen gap differs from \(a^2p^3/6\) by at most \(a^4p^5\), and midpoint posterior-mean error contributes at most \(\eta\). These bounds are uniform in position, cell length, finite \(N\), and \(0<a\le1/10\). \(H_c\) cancels in comparisons; it never replaces \(H_0\) or a protocol denominator.

Original \(U_k\) has an exact-\(k\) interval representative: fixed-report Bernoulli loss is affine in the posterior, minimizing assignments can be ordered by report, and refitting cannot increase risk; strict concavity gives exactly \(k\) nonempty cells. Therefore the lower part of (5) applies to an optimizer of the original unrestricted problem.

For any positive cell masses summing to one, define
\[
 \Delta=\sum_jp_j^3-k^{-2}
 =\sum_j(p_j-k^{-1})^2(p_j+2/k)\ge0.
\]
The elementary bound \(\sum_jp_j^5\le4\Delta+2k^{-4}\), and
\(a^2/6-4a^4\ge0\), yield
\[
 U_k\ge H_c+\frac{a^2}{6k^2}-\frac{2a^4}{k^4}-\eta.
 \tag{6}
\]
All posteriors in (1) lie in \([2/5,3/5]\), so
\[
 U_k\ge H_0\ge2/5.
 \tag{7}
\]

Partition the source into \(B\) equal-mass consecutive bookkeeping blocks. Write \(k=Bq+r\), \(0\le r<B\). Give each block either \(q\) or \(q+1\) equal-mass cells, with precisely \(r\) of the latter. Assume the required cuts are actual atom gaps, as will be verified below. For the resulting partition \(P(B,k)\),
\[
 \sum p_j^3=B^{-3}\sum_{b=1}^B n_b^{-2},\qquad n_b\in\{q,q+1\}.
\]
Taylor's bound for \(z^{-2}\), cancellation of the centered linear term, and variance at most \(1/4\), give
\[
 0\le\Delta\le12 B^2/k^4,\qquad \sum p_j^5\le16/k^4.
\]
Hence the actual original comparison is
\[
 R_N(P(B,k))-U_k
 \le 2a^2B^2/k^4+18a^4/k^4+2\eta.
 \tag{8}
\]
No constrained optimum is used in place of \(U_k\), and these equal grids need not be exact optima.

## 3. One nested schedule, with actual charges

Set \(k_j=L2^j\), \(B_j=4^j\). For each \(j=0,\ldots,d-1\), keep \(B_j\) equal-mass blocks fixed while the output capacity runs through **every integer** from \(k_j\) to \(k_{j+1}\). At each stage, choose one block with minimal current cell count and change its equal \(q\)-grid to an equal \((q+1)\)-grid. The other blocks retain their actual cells and token identities. Counts remain balanced throughout.

At the epoch's end every old block has \(2L/2^j\) cells, a multiple of four. Its three quarter-block boundaries are therefore already present tokens. Reinterpret the old block as four bookkeeping subblocks; the actual physical partition does not change. There is no S, E, merge, allocation of alternative cells, boundary deletion, or token reset at this reinterpretation. The new blocks are exactly the starting blocks of the next epoch. The end of the last epoch is the equal \(L^2\)-cell grid.

Every required gap is an original atom gap:
\(B_j\mid L^2\), every local count \(n_b\le2L\) divides \((2L)!\), and thus \(B_jn_b\mid N\). This is an exact finite construction.

For any capacity in epoch \(j\),
\(B_j^2/k^4\le L^{-4}\), \(k^{-4}\le L^{-4}\), and \(N^{-2}\le L^{-4}\). Equation (8) gives
\[
 R_N(P(B_j,k))-U_k
 \le \frac{437}{20000L^4}
 <\frac{\varepsilon}{40}\le\varepsilon U_k.
 \tag{9}
\]
This certifies all the intermediate outputs on the same path.

Inside a block of mass \(w=1/B_j\), map old equal-grid cut \(r w/q\) to its nearer target \(r w/(q+1)\) or \((r+1)w/(q+1)\). The target index is \(r\) before the midpoint and \(r+1\) after it, with a consistent tie choice. This is an ordered injection leaving one unmatched target. Its cost is
\[
 w\frac{\lfloor q^2/4\rfloor}{q(q+1)}\le w/4.
 \tag{10}
\]
Execute right movers from right to left, then left movers from left to right, with unchanged outer block tokens. Ordered targets guarantee each lies between the moving token's current neighbors. Every nontrivial movement is one real adjacent E with that same token, and its actual crossed atomic mass equals its mass-coordinate displacement. Finish with the sole S at the unmatched target. For \(q=1\), only S is needed.

Each epoch contains \(L2^j\) such stages, so the actual sum on the joined body of the path is
\[
 M_{L\to L^2}\le\frac L4\sum_{j=0}^{d-1}2^{-j}<L/2.
 \tag{11}
\]
Every repeated movement is charged again. Equation (11) is not a sum of separately chosen incompatible histories.

## 4. Start, landing, completion, and resources

If \(L=2\), choose the equal \(P_2\) once for free; it qualifies by (9). If \(L\ge4\), choose an exact \(P_2\) and use accepted R6 at successive actual exact outputs through \(L-1\), for cost at most \((L-3)/2\). At stage \(L-1\to L\), map the \(L-2\) old tokens to an ordered subset of the equal \(L\)-grid, move by the direction-ordered E schedule, and add the remaining cut with S. Every token moves by less than unit mass, so this landing costs less than \(L-2\). R6 is not asserted for this approximate target. Its output is exactly the starting state of Section 3 and satisfies (9).

At capacity \(L^2\), each cell has mass \(p=L^{-2}\) and posterior range at most \(ap\). Since \(-h''\le5\), the finite variance bound gives
\[
 R_N(P_{L^2})-H_0\le5a^2/(8L^4)\le\varepsilon/160
 \le\varepsilon H_0.
 \tag{12}
\]
Here \(N\ge24L^2\), so this output is below \(N\). At every remaining capacity through \(N-1\), insert one unused original cut with S. These actual refinements have risk at most \((1+\varepsilon)H_0\le(1+\varepsilon)U_k\). They cost no additional M.

For \(L\ge4\), the cost on this single completed history is
\[
 M<(L-3)/2+(L-2)+L/2<2L<4\varepsilon^{-1/4}.
\]
For \(L=2\) the same final inequality holds by (11). This proves Theorem A.

All witnesses and embeddings used in this manuscript perform E before S. If a stage's new capacity is \(K\), E acts on \(q=K-1\) complete cells with resident sequence
\[
 q,\ q+1,\ q+1,\ q,\ q-1,\ q,\ q.
\]
The final S reaches \(K\), so \(W\le K\). There are exactly \(N-3\) S actions. The body blocks are scalar bookkeeping over current cells, not resident candidate cells. All outputs close transactions, preserve actual geometry, and retain every permanent token. Finite schedules imply finite J; no general bound on J is claimed.

For every E on adjacent cells \(A,B\), report the actual TOTAL values
\[
 R(P),\quad R(P^-)=R(P)-r(A)-r(B)+r(A\cup B),\quad
 R(P')=R(P)-r(A)-r(B)+r(A')+r(B').
 \tag{13}
\]
Buffer creation serves the old state. Merged routing, old-cell releases, and report preparation serve the true merged state. Resplit commits the new state; S serves the old state until refinement commits. Initial \(P_2\) uses \(U_2\). Every later stage entry and every old, merged, buffer, resplit, S, and output state uses the **original new-stage \(U_K\)**, including states with temporarily fewer serving cells. No additional transient quality ceiling is introduced.

## 5. Matching order on exactly the same finite sources

The accepted R14 lower proof applies with \(a=10^{-3}\), \(\varepsilon_T=10^{-12}T^{-4}\), whenever each \(2\le k\le T\) divides \(N\) and \(N\ge T^2T!\). Indeed its feasible equal-grid comparators use only that divisibility. Its uniform estimate for every qualified output is
\[
 D_k(P)<3k^2\sqrt{\varepsilon_T}/a+2ak^2/N+5a
 \le1/120<1/100.
 \tag{14}
\]
Enlarging \(N\) decreases the second term and the finite remainder; no lower-bound step requires equality \(N=T^2T!\).

The ideal consecutive-grid injection cost is at least \(1/6\). Subtracting the two cut errors in (14) once per matched token gives stage cost \(>1/6-1/50>1/8\) for **all** qualified output pairs with \(2\le k<T\). Permanent identities and the triangle inequality make this a lower bound for every actual stage history, including reversals and actions after S. Thus every complete allowed history on (3) pays \(M>(T-2)/8\), and for \(T\ge4\)
\[
 \inf M\ge T/16=\varepsilon_T^{-1/4}/16000.
\]
This includes every free qualified \(P_2\). The same \(N_T\) is a multiple of \(L_T^2(2L_T)!\), so Theorem A supplies a nonempty complete history and the upper half of (4) on those identical actual atoms. No exact-output restriction is imposed on the infimum. No giant integer or source instance was numerically evaluated.

## 6. An actual finite cheap stage beyond the lower rigidity scale

AUTHOR_STRONGER_LOWER.md gives the complete proof. Fix \(s\ge2\), set
\[
 a=10^{-3},\quad k=s^2,\quad q=s,\quad N=s^4(s+1),\quad
 \varepsilon_s=2a^2/s^7,
 \tag{15}
\]
and use source (1) with these \(a,N\). Let \(P\) be the equal \(k\)-grid. Replace its first \(q\) cells by \(q+1\) equal cells inside that same interval; keep every other cut fixed, giving \(Q\). These cuts are actual gaps: each old cell has \(s^2(s+1)\) atoms and each new cell has \(s^3\) atoms.

The cubic excess over the equal \((k+1)\)-grid benchmark satisfies
\[
 0\le \sum_{C\in Q}m_C^3-(k+1)^{-2}<3/(qk^3),
\]
while every \(Q\) cell has mass at most \(1/k\). Equations (5)-(6) imply
\[
 R_N(P)-U_k\le3a^4/k^4+2\eta,\qquad
 R_N(Q)-U_{k+1}<a^2/(2qk^3)+3a^4/k^4+2\eta
 <\varepsilon_s/2.
\]
Here \(H_0\ge(1-a)\log2>1/2\). Thus both outputs qualify against their original unrestricted TOTAL minima.

The equal-grid injection inside that interval, followed by the sole S, has **actual** cost
\[
 M_{k\to k+1}=
 \frac{\lfloor q^2/4\rfloor}{k(q+1)}
 <\frac{q}{4k}=\frac1{4s}.
 \tag{16}
\]
Every E retains its old token and has a real merge buffer. All other capacities can use exact interval optimizers, connected to the two chosen outputs by the generic ordered-injection E-before-S route. This embeds (16) in a complete qualifying history with the protocol in Section 4. Its remaining movement is finite but is not bounded by (16).

Finally
\[
 k\varepsilon_s^{1/4}=(2a^2)^{1/4}s^{1/4}\to\infty,\qquad
 k\varepsilon_s^{1/3}=(2a^2)^{1/3}s^{-1/3}\to0.
\]
This proves Proposition C. An argument charging a positive constant to every stage up to the third-power capacity scale cannot hold in this form. Other cumulative lower mechanisms are not excluded.

## 7. Unresolved transfer and bounded conclusion

The main obstacle for the universal positive endpoint is a finite-source, original-risk comparison for a **common nested block schedule** with arbitrary atom masses and posterior geometry. Exact equal-mass cuts may not be available. Interior block restrictions can consume capacity. The constant leading cubic coefficient, fifth-order remainder, and positive fixed lower bound on \(H_0\) used above do not cover all sources. Local approximation or density diagnostics alone do not supply permanent-token scheduling, all intermediate outputs, and charged transitions.

The stronger negative route also remains open. The direct split defect can be spread among neighboring cells; Proposition C makes this failure concrete. Action counts, large terminal capacities, static potentials, selected exact paths, or a bad initial state cannot substitute for a lower bound over all complete allowed histories. FAILED.md and the participating author notes retain the discarded routes without elevating their limitations to impossibility theorems.

Scientific numerical risk evaluations, source-instance evaluation, enumeration, scans, sampling, simulations, training, external searches, installations, payments, and uploads are all zero. Only analytic inequalities and administrative byte/hash/JSON checks are used. Source reading, prefixes, original optima, candidate comparisons and rejection, precision, matching and routes, refitting, actual reports, token records, routing writes, logs and storage remain separate from M/J/W. No efficient implementation or neural-training benefit is certified.

The work is submitted as a **strict partial result**, with actual author first-write bytes and actual stable review inputs preserved before the sole non-author formal review. No frozen file, previous delivery, or global control is changed; no successor is opened.
