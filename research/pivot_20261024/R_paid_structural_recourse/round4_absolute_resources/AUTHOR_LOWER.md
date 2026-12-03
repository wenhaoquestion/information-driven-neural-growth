# R4 lower-bound exploration: certified limits of R3 amplification

P09-R4-ABSOLUTE-RESOURCE-PATH · 2026-10-27. Author exploration only; not a formal independent review.

## 1. Outcome and scope

No strictly interior normalized Shannon family with unbounded
\(\inf_\pi\max\{M(\pi),J(\pi)/(N-3)\}\) is certified here. In particular, this note does **not** give a negative answer to R4.

Two tempting ways of amplifying the accepted R3 obstruction can be settled analytically:

1. A controlled, source-certified increase of its atom count preserves exactly one necessary E. For fixed sufficiently large R3 parameter \(b\), it gives genuine sources for every \(N\ge7\) with
   \[
   \Theta_N=\max\{w,1/(N-3)\},\qquad w=e^{-b^3}>0.
   \]
   This is a **direct controlled lift of R3 and anti-amplification evidence**, not a new absolute obstruction. Its resource remains bounded as \(N\to\infty\).
2. Every fixed proper increasing affine embedding of the asymptotic R3 source into a posterior subinterval admits an S-only complete path for sufficiently large \(b\). Thus that particular gadget cannot simply be placed in many disjoint fixed posterior intervals with its obstruction intact.

The proofs retain TOTAL risk, original unrestricted minima, all-path token lower bounds, indivisible positive original masses, and strict posterior order. No arbitrary-family mask is asserted to be a source. The simple suffix and normalization observations in Section 2 are barriers rather than proposed new principal resource bounds.

Read: this round's QUESTION.md and OPERATION_PROTOCOL.md, and the accepted R3 THEORY.md and AUTHOR_GEOMETRY.md. STOP.json was absent at the initial check and before writing. Only this author file is written. Scientific numerical evaluations, scans, simulations, training, installations, uploads, and external searches: all zero.

## 2. Two general barriers to a repeated-gadget argument

Write \(H_0=\sum_i m_i h(x_i)>0\). If a current output \(P_k\) has
\[
R(P_k)\le2H_0,
\tag{L1}
\]
every refinement of it is an accepted output at its own cardinality: refinement decreases risk and the original \(U_j\) is at least \(H_0\). Ordinary S operations can therefore finish the path from that output with zero further M and J. A growing lower construction must force its repeated paid motion before the path can reach such an output, or otherwise exclude all such accessible prefixes. A large number of atoms alone does not provide that exclusion.

Probability normalization also prevents a direct mass-cost multiplication. Suppose a proposed decomposition really supplies component paths whose charges are at most \(c s_g\), where \(s_g\) is component g's total source mass, and whose E counts are at most \(d n_g\). If the proposed global proof genuinely certifies that these paths can be interleaved as accepted global outputs, then their combined charges satisfy
\[
M\le c\sum_gs_g=c,\qquad J\le d\sum_gn_g=dN.
\tag{L2}
\]
This is a conditional accounting statement, **not** an assertion that arbitrary independent Shannon gadgets can be concatenated or that their optimal denominators separate. Without the missing global certification, neither a positive bound nor a negative construction follows. With it, merely making more disjoint copies cannot force unbounded normalized resources. A negative proof needs repeated use of the same probability mass, superlinear action requirements, or a genuine joint tradeoff.

## 3. Exact cloning and a uniform continuity lemma

The following facts justify the controlled lift; equal posteriors occur only in an auxiliary limit, not in its final legal sources.

**Cloning lemma.** Replace an original atom of mass m and posterior x by finitely many positive-mass children with the same posterior x and masses summing to m. For every k, the unrestricted deterministic at-most-k minimum is unchanged.

One direction follows by assigning all children to their original parent's cell. Conversely, take any partition of the cloned source and its cell reports. Each child's per-unit cross-entropy against each report is identical. Assign all children to a single report minimizing that cross-entropy. This cannot increase loss, and leaves a deterministic at-most-k assignment of the original atom. Keep the other original atom assignments and refit the remaining nonempty reports. Refit cannot increase loss. Thus the original unrestricted minimum is no larger than the cloned minimum. No deterministic fractional assignment is being granted to an original atom.

**Continuity lemma.** For fixed positive masses, change every posterior by at most \(\delta\le1/2\). Then, for every deterministic partition P,
\[
|R_\delta(P)-R_0(P)|\le h(\delta),\qquad
|U_{k,\delta}-U_{k,0}|\le h(\delta),\qquad
|H_{0,\delta}-H_{0,0}|\le h(\delta).
\tag{L3}
\]
Indeed each cell mean changes by at most \(\delta\), and the elementary binary entropy modulus is \(|h(u)-h(v)|\le h(|u-v|)\le h(\delta)\). For completeness, at a fixed difference d, \(h(u+d)-h(u)\) is decreasing in u because \(h'\) is decreasing; its largest value is \(h(d)-h(0)=h(d)\), and reflection bounds the negative difference. Weight the cell bounds by their masses and sum. Taking minima over the same finite partition set proves the middle inequality.

Consequently a strict source-level gap \(R_0(P)-2U_{k,0}\ge\gamma>0\) survives whenever \(3h(\delta)<\gamma\), uniformly over every P to which the same lower bound applies. The analogous accepted-output and \(2H_0-R(P)\) gaps survive by the same calculation. The bound does not depend on the number of clones.

## 4. Controlled N-growing lift with exactly one necessary E

Fix one sufficiently large b in the accepted R3 family. Use its original masses and posteriors \((m_i,x_i)_{i=1}^7\), with \(m_4=w=e^{-b^3}\), \(m_2=w\), \(m_3=16w/b\), and \(x_7=1-w^2\). The parameter b is now fixed while N grows. All quantities in the following strict-gap choices are exact risks and minima of that seven-atom source; asymptotics only certify that a sufficiently large fixed b exists.

For \(N\ge7\), let \(L=N-6\). Retain atoms 1 through 6, and replace atom 7 by L original indivisible atoms with masses \(m_7/L\). First give all of them posterior \(x_7\), to define an auxiliary equal-posterior source. Its at-most-k minima are the original ones by Section 3. Any original interval output lifts by keeping all the children in the cell that contained atom 7, with exactly the original risk.

We need only two exclusions, not a full classification of the larger output families.

**Two-cell exclusion.** Every cut other than 3 has risk bounded below by the minimum of the excluded original two-cell risks. Cuts at 1 through 6 are the original cuts. For a cut inside the clone block, let t be the amount of clone mass included in its left cell. Concavity gives
\[
r(\{1,\ldots,6\}\cup\text{clone mass }t)
\ge r(\{1,\ldots,6\})+t h(x_7).
\]
The right cell contributes \((m_7-t)h(x_7)\), so this candidate's total risk is at least the original cut-6 risk. R3 certifies a positive gap
\[
\gamma_2=\min_{j\in\{1,2,4,5,6\}}
R^{\mathrm{R3}}(\text{cut }j)-2U^{\mathrm{R3}}_2>0.
\tag{L4}
\]
Thus cut 3 remains the only accepted two-cell output in the equal-clone source.

**Four-cell exclusion near cut 3.** Set
\[
B_4=\min\{r^{\mathrm{R3}}(12),r^{\mathrm{R3}}(45),r^{\mathrm{R3}}(567)\}.
\]
R3's estimates give \(B_4\asymp wb\), while \(U^{\mathrm{R3}}_4\asymp w\), hence
\[
\gamma_4=B_4-2U^{\mathrm{R3}}_4>0
\tag{L5}
\]
for the fixed b chosen sufficiently large. Any four-cell interval partition containing cut 2 or cut 3 has risk at least \(B_4\). To see this, if cut 1 is missing, its first cell contains atoms 1 and 2, giving the first term. If cut 1 is present, a second cut at 2 or 3 leaves just one further cut. If cut 4 is absent, atoms 4 and 5 share a cell, giving the second term. If cut 4 is present, the last cell contains atom 5, atom 6, and every clone, giving exactly the original \(r(567)\). This covers every location of the third cut, including cuts inside the clone block.

The five lifted R3 outputs
\[
P_2=\{3\},\quad P_3=\{1,4\},\quad P_4=\{1,4,5\},\quad
P_5=\{1,2,4,5\},\quad P_6=\{1,2,3,4,5\}
\tag{L6}
\]
all have strictly positive factor-2 margins for sufficiently large b. Also \(R^{\mathrm{R3}}(P_6)\sim H_0^{\mathrm{R3}}\sim w\), so \(2H_0^{\mathrm{R3}}-R^{\mathrm{R3}}(P_6)>0\).

Choose a single \(\delta>0\), independent of N, with \(\delta<w^2/2\), and with \(3h(\delta)\) smaller than the minimum of \(\gamma_2\), \(\gamma_4\), all five margins \(2U_k^{\mathrm{R3}}-R^{\mathrm{R3}}(P_k)\), and \(2H_0^{\mathrm{R3}}-R^{\mathrm{R3}}(P_6)\). Existence follows from positivity and \(h(\delta)\to0\); no parameter scan is used. Now give child \(\ell\), \(1\le\ell\le L\), the posterior
\[
y_{6+\ell}=x_7+\delta\frac{\ell}{L+1}.
\tag{L7}
\]
The final source has exactly N positive indivisible masses summing to one and strictly increasing posteriors in \((0,1)\). All exclusions and accepted outputs above survive by (L3). In particular \(\mathcal F_2=\{\{3\}\}\), and no member of \(\mathcal F_4\) contains cut 2 or cut 3.

**Every-path lower bound.** The one original boundary token starts at cut 3. At the actual four-cell output it survives and occupies a cut outside \(\{2,3\}\). Its mass-coordinate distance to cut 1 is \(m_2+m_3=w+16w/b>w\), and its distance to any cut at least 4 is at least \(m_4=w\). Total variation therefore charges this token at least w on every legal complete path. Since its final position differs, at least one E is necessary. This allows arbitrary S timing, repeated E, reversals, later outputs, and any number of intermediate transactions:
\[
M(\pi)\ge w,\qquad J(\pi)\ge1.
\tag{L8}
\]

**One shared attaining path.** Use the same initial operations as R3,
\[
3\xrightarrow{S_1}13\xrightarrow{E_{3\to4}}14
\xrightarrow{S_5}145\xrightarrow{S_2}1245
\xrightarrow{S_3}12345.
\tag{L9}
\]
All five output memberships were certified for this actual perturbed source. The E crosses only original atom 4 and costs exactly w. At \(P_6\), inequality (L1) holds by the chosen continuity margin. If \(N>7\), perform S at cuts \(6,7,\ldots,N-2\) in successive stages. These are refinements of \(P_6\), so every later output is accepted. For \(N=7\), this added list is empty. The final output has \(N-1\) cells; the total number of S is exactly \(4+(N-7)=N-3\). Old tokens never change identity; the sole E moves the original cut-3 token to cut 4. Thus
\[
M=w,\qquad J=1,
\qquad
\boxed{\Theta_N=\max\{w,1/(N-3)\}.}
\tag{L10}
\]
Both lower bounds in (L8) hold on the same arbitrary path, and the witness achieves both, so (L10) is about the joint objective, not separately optimized resources. The infimum is attained here by the displayed path. The family tends to the finite positive value w, not to infinity.

**Actual transient and residency accounting.** In this paragraph r and U denote the actual perturbed N-atom source. The initial risk is \(r(123)+r(4\ldots N)\); the first S serves that state and then
\(r(1)+r(23)+r(4\ldots N)\). The unique E's exact before/true-merge/after risks are
\[
\begin{split}
&r(1)+r(23)+r(4\ldots N),\\
&r(1)+r(2\ldots N),\\
&r(1)+r(234)+r(5\ldots N).
\end{split}
\tag{L11}
\]
Initial output uses \(U_2\). On entering stage \(2\to3\), its carried state and every state in (L11) use \(U_3\). The buffer repeats the pre-E state while created; merge routing, release of both old cells, and preparation serve the middle state; the resplit commits the final state. The first stage peaks at four resident cell objects. Subsequent S-only stages serve the old state until the exact refined state \(\sum_A r(A)\) commits, and both use the original new-stage \(U_{k+1}\). Their cell count is at most \(k+1\); global peak is \(N-1\). Thus every stage obeys \(W\le K+1\), with no buffer at outputs. No uniform normalized transient bound is inferred.

This lift is included to close a tempting but invalid amplification argument. It does not satisfy the R4 negative endpoint and should not be counted as a new R3-style main obstruction.

## 5. Fixed proper affine copies of R3 lose the obstruction

Return to the seven-atom R3 source with \(b\to\infty\), \(w=e^{-b^3}\), and retain all its masses. Fix constants
\[
0\le a<c\le1,\qquad (a,c)\ne(0,1),
\]
and map every posterior to \(y_i=a+(c-a)x_i\). They remain strictly ordered and interior, including when an endpoint of the embedding interval is 0 or 1, since the original posteriors are strictly interior.

**Case \(c<1\).** The seventh atom has mass tending to one and its transformed posterior tends to \(c\in(0,1)\). Consequently
\[
H'_0\longrightarrow h(c)>0,\qquad
H'(Y)=h\!\left(\sum_i m_i y_i\right)\longrightarrow h(c).
\]
For every deterministic partition P,
\(H'_0\le R'(P)\le H'(Y)\). Therefore \(H'(Y)<2H'_0\) eventually, and every interval partition at every cardinality is accepted. Any S-only complete path has \(M=J=0\).

**Case \(c=1\), necessarily \(a>0\).** Isolate atom 1 using the two-cell cut 1. Its singleton entropy is
\[
H'_1=m_1h(y_1)\sim\sqrt w\,h(a).
\]
The remaining cell has total mass \(1-\sqrt w\) and negative-class mass
\[
d=(1-a)\sum_{i=2}^7m_i(1-x_i)\sim(1-a)w.
\]
The first-order contribution is original atom 2; the other contributions are \(O(w/b)\), \(O(w/b^2)\), or smaller. The elementary tail entropy expansion gives
\[
r'(2\ldots7)\sim(1-a)wb^3=o(\sqrt w).
\]
Since the sum of singleton entropies in that tail is at most its merged entropy,
\[
H'_0\sim\sqrt w\,h(a),\qquad
R'(\text{cut }1)\sim\sqrt w\,h(a).
\]
Thus \(R'(\text{cut }1)<2H'_0\) eventually. Cut 1 is accepted at capacity 2, and every successive refinement is accepted by (L1); again an S-only path has \(M=J=0\).

Hence **every fixed proper affine interval copy of this asymptotic gadget has zero recourse eventually**. The only fixed increasing affine map whose target interval is the whole \([0,1]\) is the identity. This rules out preserving the accepted R3 mechanism by placing fixed affine copies in disjoint posterior intervals.

The qualifications matter: this does not cover embeddings that themselves depend on b, differently designed gadgets, arbitrary nonlinear transformations, or globally coupled constructions. It is failure evidence for a specific amplification mechanism, not a theorem that Shannon sources never have larger recourse.

## 6. Remaining lower-bound obligation and cost ledger

An absolute negative answer still needs a genuinely new growing source mechanism, with all \(\mathcal F_k\) certified against the original \(U_k\), for which **every** full legal path repeatedly pays enough mass or requires superlinear E count. The exact controlled lift and affine-copy calculation above supply neither. Abstract masks, a prescribed optimum sequence, and a bad greedy tree would not fill this gap.

Only text reading, analytic derivation, and this file write were used. Source evaluation, exact comparisons, report calculation, candidate selection, route writes, and their storage are separate resources; no unit-cost computational algorithm or neural training advantage is claimed. Scientific numerical evaluations: 0. Scans: 0. Simulations: 0. Training: 0. External originality check: not performed. Formal independent reviews performed by this author: 0.
