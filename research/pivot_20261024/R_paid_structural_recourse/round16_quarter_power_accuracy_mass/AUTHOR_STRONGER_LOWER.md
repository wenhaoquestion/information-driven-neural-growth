# R16 author: stronger-lower search and a finite local-surgery obstruction

Participating author contribution, not an independent formal review. This author read the five frozen R16 inputs, the accepted R14 lower-geometry author proof, and bounded R9, R4, and R6 material identified below. The live STOP file was absent at the first read and immediately before this first stable write. Only this file is written by this author.

## 1. Result and exact scope

No stronger all-history lower endpoint was proved. In particular, this note does **not** supply a family for which

\[
\varepsilon^{1/4}\inf_{\sigma\in F_{1+\varepsilon}}M(\sigma)\longrightarrow\infty.
\]

It proves a concrete limitation of one attempted extension of the R14 lower proof. There are explicit finite positive Fisher-flat sources, accuracies tending to zero, and capacities satisfying

\[
k\varepsilon^{1/4}\longrightarrow\infty,
\qquad k\varepsilon^{1/3}\longrightarrow0,
\]

with a legal stage between two qualifying outputs whose actual moved mass tends to zero. The stage can be embedded in a legal qualifying complete history with all original capacities and original denominators. Therefore the claim that **every qualifying stage must pay a fixed positive mass throughout the range up to order \(\varepsilon^{-1/3}\)** is false even for the original finite-source Shannon problem.

This is a limitation of an adjacent-stage lower mechanism, not a global upper theorem, and not a counterexample to a stronger cumulative lower theorem. The stages constructed for different parameters are not spliced into one claimed low-cost complete history.

## 2. Explicit real finite family

For every integer \(s\ge2\), put

\[
a=10^{-3},\qquad k=s^2,\qquad q=s,\qquad
N=k^2(q+1)=s^4(s+1),\qquad
\varepsilon_s=\frac{2a^2}{s^7}.
\tag{1}
\]

Use the finite source

\[
m_i=\frac1N,\qquad
t_i=\frac{i-(N+1)/2}{N},\qquad
x_i=\frac{1+\sin(2at_i)}2,
\quad 1\le i\le N.
\tag{2}
\]

All masses are positive, the posteriors are strictly increasing interior points, \(N\ge5\), and \(0<\varepsilon_s\le1/2\). Source (2) is the same analytic Fisher-flat form used in the accepted R14 lower result, but with a different finite sampling denominator and a different purpose here.

Let P be the equal-mass k-cell partition. Its cells have \(N/k=s^2(s+1)\) atoms each. Let Q keep every boundary outside the first q cells fixed, and replace those q cells, whose total mass is q/k, by q+1 equal cells. The new cells have mass

\[
\frac{q}{k(q+1)}=\frac1{s(s+1)},
\]

and exactly \(Nq/[k(q+1)]=s^3\) atoms. Thus P and Q are actual finite contiguous partitions with k and k+1 cells, respectively. No atom is divided.

## 3. Uniform finite risk estimates and the original benchmark

For completeness, the precise accepted R14 estimates used here are recorded. Define

\[
x(t)=\frac{1+\sin(2at)}2,
\qquad H_c=\int_{-1/2}^{1/2}h(x(t))\,dt,
\qquad c=\frac{a^2}{6},
\qquad \eta=\frac{a^4}{4N^2}.
\]

For any finite contiguous partition A with cell masses \(p_j\), the R14 interval Taylor estimate and uniform midpoint bound give

\[
R_N(A)=H_c+c\sum_jp_j^3+E_A+\zeta_A,
\qquad |E_A|\le a^4\sum_jp_j^5,
\qquad |\zeta_A|\le\eta.
\tag{3}
\]

The relevant uniform interval estimate is

\[
\left|p h\!\left(p^{-1}\int_Ix(t)\,dt\right)
-\int_Ih(x(t))\,dt-\frac{a^2p^3}{6}\right|
\le a^4p^5.
\]

It follows from the exact identity \(-h''(x(t))x'(t)^2=4a^2\), symmetric Taylor expansion, and the derivative bounds in the accepted R14 `AUTHOR_LOWER_GEOMETRY.md`, Sections 2–3. That source proves these inequalities for every \(0<a\le1/10\), every interval position and length, and every finite N. No new numerical evaluation or asymptotic quantization claim is used here.

For any r-cell partition, let

\[
\Delta=\sum_jp_j^3-r^{-2}\ge0.
\]

Writing \(e_j=p_j-1/r\) gives

\[
\Delta=\sum_je_j^2(p_j+2/r),
\qquad
\sum_jp_j^5\le4\Delta+2r^{-4}.
\tag{4}
\]

For clarity, the second bound follows from

\[
p_j^2\le2/r^2+2e_j^2,\qquad
\sum_jp_j^3e_j^2\le\sum_jp_je_j^2\le\Delta,
\]

so that \(\sum p_j^5\le2r^{-2}(\Delta+r^{-2})+2\Delta\le4\Delta+2r^{-4}\).

The original unrestricted at-most-r minimum has a contiguous exact-r optimizer. Indeed, cross entropy against a fixed report is affine in the ordered posterior, with slope decreasing in the report. Assigning atoms to minimizing reports in their order and refitting produces an interval optimizer. Strict concavity allows a strictly improving split of every nonsingleton cell, so an at-most-r optimizer can be taken with exactly r cells for r<N. This argument preserves the original source and all internal entropy.

Apply (3)–(4) to such an optimizer. Since \(c-4a^4>0\),

\[
\boxed{\quad
U_r\ge H_c+\frac{a^2}{6r^2}
-\frac{2a^4}{r^4}-\eta.
\quad}
\tag{5}
\]

The continuous quantity \(H_c\) is only an analytic comparator in a bound on actual finite TOTAL risk. It never replaces the finite \(H_0\), the original \(U_r\), or any protocol denominator.

## 4. Both selected outputs qualify

Because P has equal cell masses, (3) and (5) give

\[
R_N(P)-U_k\le\frac{3a^4}{k^4}+2\eta.
\tag{6}
\]

For Q, every cell mass is at most 1/k. Therefore

\[
\sum_{A\in Q}p_A^5\le k^{-4}.
\tag{7}
\]

Its cubic sum is exact:

\[
\begin{aligned}
\sum_{A\in Q}p_A^3
&=\frac{k-q}{k^3}+\frac{q^3}{k^3(q+1)^2}\\
&=\frac1{k^2}
-\frac{2-3/(q+1)+1/(q+1)^2}{k^3}.
\end{aligned}
\tag{8}
\]

Using \(k^{-2}-(k+1)^{-2}<2k^{-3}\),

\[
0\le\sum_{A\in Q}p_A^3-\frac1{(k+1)^2}
<\frac{3}{qk^3}.
\tag{9}
\]

The lower inequality is Jensen's inequality for the k+1 positive cell masses. Equations (3), (5), (7), and (9) imply

\[
R_N(Q)-U_{k+1}
<\frac{a^2}{2qk^3}+\frac{3a^4}{k^4}+2\eta.
\tag{10}
\]

For (1), the common upper bound in (10) is

\[
\frac{a^2}{2s^7}+\frac{3a^4}{s^8}
+\frac{a^4}{2s^8(s+1)^2}
<\frac{a^2}{s^7}=\frac{\varepsilon_s}{2}.
\tag{11}
\]

The strict inequality follows, for every s≥2, from

\[
a^2\left(\frac3s+\frac1{2s(s+1)^2}\right)
\le\frac{55a^2}{36}<\frac12.
\]

The bound (6) is smaller than the bound (10). Finally \(|2x_i-1|\le a\), and concavity of binary entropy on each half of its domain gives

\[
H_0\ge(1-a)\log2\ge\frac{2(1-a)}3>\frac12.
\tag{12}
\]

Here \(\log2\ge2/3\) follows by integrating the tangent lower bound for the convex function 1/t about t=3/2 on [1,2]. Because \(U_r\ge H_0\), inequalities (6), (10), and (11) yield the actual required conditions

\[
R_N(P)<(1+\varepsilon_s)U_k,
\qquad R_N(Q)<(1+\varepsilon_s)U_{k+1}.
\tag{13}
\]

They concern original unrestricted finite TOTAL minima, including all internal entropy.

## 5. One legal cheap stage, with permanent identities

Inside the affected mass interval [0,q/k], old internal cuts have coordinates j/k, for 1≤j≤q−1. New internal cuts have coordinates \(q\ell/[k(q+1)]\), for 1≤ℓ≤q. Match old j to new ℓ=j when \(j\le\lfloor q/2\rfloor\), and to ℓ=j+1 otherwise. This is an ordered injection leaving exactly one new cut unmatched.

The matched displacement of old token j is

\[
\frac{\min(j,q-j)}{k(q+1)}.
\]

All cuts outside the affected interval stay fixed. Perform the left-going matched moves from left to right, then the right-going matched moves from right to left. Each target lies strictly between the token's then-current neighbors, so every move is one actual adjacent E transaction on the same permanent token. These targets are actual atom gaps by the divisibility checked in Section 2. Then perform exactly one S at the unmatched target.

No token is deleted, relabeled, or replaced. Each E is a true merge and resplit. The finite stage has actual charge

\[
\boxed{\quad
M_{k\to k+1}
=\frac{\lfloor q^2/4\rfloor}{k(q+1)}
<\frac{q}{4k}=\frac1{4s}.
\quad}
\tag{14}
\]

The equality uses \(\sum_{j=1}^{q-1}\min(j,q-j)=\lfloor q^2/4\rfloor\). It counts every actual E and charges its full crossed mass. There are no omitted return moves or movements of the new token. In this construction J=q−1, but no restriction on J is introduced.

All E transactions precede S, so the total complete-cell count during them is k. With stage permission K=k+1, the one-buffer resident maximum is k+1=K; the final S also ends at K. Thus W≤K, within the prescribed W≤K+1. For every E, the report contains

\[
R(A),\quad R(A^-)=R(A)-r(L)-r(R)+r(L\cup R),
\quad R(A'),
\]

with buffer creation serving A, the true merge and old-cell releases serving \(A^-\), and resplit commit serving \(A'\). Every stage entry and transient uses original \(U_{k+1}\). These reports need not obey an extra transient quality ceiling, because the frozen protocol imposes none.

## 6. Complete-history embedding and what the lemma excludes

The stage above is not an isolated sequence outside the admissible class. Choose a contiguous exact optimum at every other capacity, beginning with one free exact P2. At capacity k choose P from Section 2, and at k+1 choose Q. All selected outputs qualify by exactness or (13).

Any consecutive two selected output partitions can be joined legally: map the ordered old tokens to an ordered subset of the target cuts, move right-going tokens from right to left and then left-going tokens from left to right, and insert the unique unmatched cut by S. Ordered targets ensure each moved token remains between its neighbors. There are finitely many atom gaps and finitely many capacities; each stage is finite and closes every transaction. With E before S, W≤K. Initial P2 uses U2, and all later states use their original new-stage UK. At the special stage use exactly the construction in Section 5. This proves a complete admissible history exists and contains that cheap stage. No claim is made that the rest of this complete history has small total M.

For the parameters (1),

\[
k\varepsilon_s^{1/4}=(2a^2)^{1/4}s^{1/4}\longrightarrow\infty,
\qquad
k\varepsilon_s^{1/3}=(2a^2)^{1/3}s^{-1/3}\longrightarrow0.
\tag{15}
\]

Consequently a uniform positive lower bound on every qualifying adjacent stage in the entire intermediate range between the quarter-power and third-power scales cannot be valid. This does not exclude stronger lower bounds from accumulated obligations across many stages, special sources of a different form, or mechanisms not reducible to such a per-stage assertion.

## 7. Preserved stronger-lower attempts and failures

1. **One new-cell defect suggested a third-power scale.** A direct split of one equal cell changes the cubic risk by order k^−3. This initially suggested that ε smaller than k^−3 might force constant moved mass at every stage. That inference is invalid. Distributing the refinement across q cells leaves excess cubic risk at most 3/(qk^3), while moving mass only of order q/k. Sections 2–6 establish this obstruction for actual finite Shannon sources and actual legal stages, rather than only for a cubic proxy.

2. **Summing the local cost heuristic reproduces the quarter power.** Formally choosing q of order 1/(εk^3) gives a stage scale 1/(εk^4). Its integral after k of order ε^−1/4 is of order ε^−1/4. This is only a scaling diagnostic: the preceding lemma does not prove that all these locally constructed stages can be selected compatibly in one low-cost complete history. It nevertheless explains why the attempted third-power per-stage inference fails.

3. **Atomic balanced-length rigidity did not give the requested endpoint.** On a uniform atomic quadratic comparator, exact balanced cell lengths are q or q+1. Where sufficient neighboring cells occur in the appropriate order, q cells of length q+1 can be retiled into q+1 cells of length q. Thus integrality and a gap to unbalanced cell lengths do not by themselves force global relocation; arbitrary permutations and possible local surgeries must be controlled. No theorem that every relevant finite Shannon optimum admits these surgeries is asserted here. This route did not produce a source with a lower bound over all qualifying outputs.

4. **The R9 forced-divisor source is not a mass lower certificate.** R9's exact pair barriers force many boundary actions, but its highly unequal normalized masses are concentrated near an endpoint. Counting moved tokens does not lower-bound their crossed mass. No conversion of its action lower bound into a stronger normalized M lower bound was obtained.

5. **A heavy central atom cannot be charged merely by changing its neighbors.** Changing whether a central cell also contains left or right satellites need only move boundaries across the satellites; it need not cross the heavy atom. A proposed allocation-oscillation argument would require a genuine decrease in the number of cuts on one side and would still have to defeat favorable exact-optimum selection. The accepted R6 local discrete convexity and maximum-overlap selection are counterpressure to that proposed mechanism. No such oscillating source was proved, and no impossibility theorem for all heavy-atom mechanisms is claimed.

6. **No static or terminal proxy was substituted.** Large terminal cell count, large static cut potential, exact-optimum movement along a selected bad path, or a bad free initial P2 are not used as all-history mass lower bounds. The actual stronger-lower task remains open in this contribution.

## 8. Provenance, costs, and version boundary

Frozen inputs read: R16 QUESTION.md, OPERATION_PROTOCOL.md, QUALITY_ADDENDUM.md, DISPATCH.json, and DISPATCH_MESSAGE.md. Mathematical source reads: R14 `AUTHOR_LOWER_GEOMETRY.md` (finite Fisher-flat estimates and legal existence routing); R9 `AUTHOR_FORCED_OUTPUTS.md` (the forced-divisor construction, only as a failed candidate for mass); bounded relevant passages of R4 THEORY.md and R6 THEORY.md (exact compatibility and local discrete convexity). None was modified or re-reviewed formally.

Scientific numerical risk evaluation, example evaluation, enumeration, scanning, sampling, simulation, training, external search, installation, paid work, and uploads were all zero. The integer parameters and all inequalities above are symbolic. File listing and source reading are not scientific computation.

Source access, prefix statistics, exact optimum selection for the embedding, candidate comparison and rejection, precision, matching, routes, refitting, all actual risk reports, token records, writes, logs, and storage remain separate from M, J, and W. No efficient algorithm, finite-precision bound, free offline computation, or neural training conclusion is claimed.

This is the first stable write. Preserve these actual bytes before any later author edit. No later edit is planned; any proposed edit will first be announced to the parent author for byte preservation.
