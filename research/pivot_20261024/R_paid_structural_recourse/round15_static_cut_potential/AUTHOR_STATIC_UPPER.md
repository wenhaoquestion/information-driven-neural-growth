# R15 static upper author: a uniform two-band partial theorem

Participating author, not the formal independent reviewer. The unrestricted R15 positive endpoint is **not proved here**. This note proves a uniform absolute-constant statement on a specified source subclass, including arbitrarily small original entropy and independently different scales at the two endpoints. It preserves the original unrestricted at-most-capacity optimum throughout. No numerical experiment, enumeration, scan, simulation, external search, installation, training, paid action, or upload is used.

## 1. Definitions and result

Use precisely the frozen R15 source, entropy, original unrestricted at-most-capacity values \(U_k\), exact continuous optimizer sets \(\mathcal O_k\), original \(H_0\), and potential minimum \(A_k\). In particular, no internal entropy is dropped and no compressed source is substituted.

**Two-band theorem.** Suppose, in addition to all frozen hypotheses, that there exist independently chosen
\[
0<a,b\le\frac14
\]
such that every original posterior lies in
\[
[a,2a]\ \cup\ [1-2b,1-b].                                      \tag{1}
\]
Either band may be empty. Then, for every original legal capacity \(2\le k\le N-1\),
\[
\boxed{A_k^2(U_k-H_0)\le\frac18 H_0.}                           \tag{2}
\]
The constant is independent of \(N,k,a,b\), and every original positive mass. In particular, this is not merely a theorem requiring an absolute positive entropy floor. Both endpoint scales may tend to zero at unrelated rates.

This subclass does not cover sources occupying arbitrarily many multiplicative scales near an endpoint. Equation (2) does not settle either complete endpoint of the frozen question.

## 2. An elementary cut-potential bound for every partition

Let \(P=(C_1,\ldots,C_k)\) be any continuous partition, with cells listed from left to right. For an atom \(i\in C_j\), the number of cuts strictly before \(i\) is \(j-1\), and the number of cuts at or after \(i\) is \(k-j\). Interchanging the finite sums in the frozen potential gives, for every pivot atom \(p\),
\[
\Phi_p(P)
=\sum_{i<p}m_i\,[\operatorname{cell}(i)-1]
 +\sum_{i>p}m_i\,[k-\operatorname{cell}(i)].                    \tag{3}
\]
The pivot atom itself is omitted exactly as required by the frozen definition.

Write
\[
d_k=\left\lfloor\frac{k-1}{2}\right\rfloor.
\]
If \(k=2q+1\), choose any atom of \(C_{q+1}\) as pivot. Every coefficient on the right of (3) is at most \(q=d_k\).

If \(k=2q\), choose the last atom of \(C_q\) as pivot. All atoms below it lie in cells with index at most \(q\), and all atoms above it lie in cells with index at least \(q+1\). Every coefficient is consequently at most \(q-1=d_k\). This includes \(k=2\), for which the sole cut has zero potential at an adjacent pivot.

Thus every continuous \(k\)-cell partition has a pivot satisfying
\[
\min_p\Phi_p(P)\le d_k(1-m_p)\le d_k.                          \tag{4}
\]
In particular, since \(\mathcal O_k\) is nonempty under the frozen hypotheses,
\[
A_k\le d_k\le\left\lfloor\frac k2\right\rfloor.               \tag{5}
\]
The geometric bound needs no choice among favorable exact optimizers; it holds for every one. It also clarifies that the potential weights mass by its cell-rank depth from the two outer edges. Describing it as the mass-weighted distance of cells from a middle rank would reverse the geometry.

## 3. A curvature comparator on the original atoms

Assign original atoms in the left band to \(L\), and those in the right band to \(R\). The bands are ordered and disjoint except possibly at \(1/2\); in that case assign the unique possible atom at \(1/2\) to either band. Write
\[
M_L=\sum_{i\in L}m_i,\qquad M_R=\sum_{i\in R}m_i,
\qquad B=M_La+M_Rb.
\]
An empty band has zero mass. We retain every atom and every original entropy term.

On \([a,2a]\subset(0,1/2]\),
\[
-h''(x)=\frac1{x(1-x)}
\le\frac1{a(1-a)}\le\frac4{3a}.                              \tag{6}
\]
The reflected band has the same bound with \(b\) in place of \(a\).

For any distribution supported on an interval of length \(\Delta\), if \(-h''\le L\) there, Taylor's inequality around the mean and the elementary variance bound give
\[
h(\mathbb E X)-\mathbb E h(X)
\le\frac L2\operatorname{Var}(X)
\le\frac{L\Delta^2}{8}.                                     \tag{7}
\]
For completeness, the variance bound follows from
\(\operatorname{Var}(X)\le\mathbb E(X-c)^2\le\Delta^2/4\), where \(c\) is the interval midpoint. Applying (7) to a cell multiplies its bound by the cell's original mass.

Set \(n=\lfloor k/2\rfloor\ge1\). Divide each band into \(n\) equal posterior-coordinate intervals, assigning boundary atoms consistently and discarding empty intervals. Each nonempty bin is a continuous cell of original atoms. The resulting comparator \(Q\) has at most \(2n\le k\) nonempty cells, so it is feasible for the **original** definition of \(U_k\). Equations (6)--(7), summed over original cells, give
\[
R(Q)-H_0
\le\frac{M_La}{6n^2}+\frac{M_Rb}{6n^2}
=\frac{B}{6n^2}.                                            \tag{8}
\]
Only an upper comparator is used:
\[
0<U_k-H_0\le R(Q)-H_0\le\frac{B}{6n^2}.                      \tag{9}
\]
We neither assert that \(Q\) is exact optimal nor use its cuts to define \(A_k\). Empty bins and fewer than \(k\) comparator cells are permitted by the original at-most definition.

## 4. Original entropy pays for the comparator scale

Entropy is increasing on \((0,1/2]\), and \(h(x)=h(1-x)\). Hence each original left-band atom has entropy at least \(h(a)\), and each original right-band atom has entropy at least \(h(b)\). Also,
\[
h(a)\ge a\log(1/a)\ge a\log4\ge\frac43a,                    \tag{10}
\]
and similarly for \(b\). The last inequality follows from the exact elementary bound
\(\log t\ge2(t-1)/(t+1)\) for \(t\ge1\), applied at \(t=2\) and then doubled. It requires no numerical logarithm evaluation. Therefore
\[
H_0\ge\frac43 B.                                             \tag{11}
\]
Combining (5), (9), and (11) proves
\[
A_k^2(U_k-H_0)
\le n^2\frac{B}{6n^2}
=\frac B6\le\frac18H_0,
\]
as claimed. For \(k=2\), one also has the sharper identity \(A_2=0\).

All minima and comparisons refer to finite original atom sets. No limiting distribution, approximate optimizer, selected nonoptimal cut set, or current-cell entropy reset enters the argument.

## 5. Development record and unsuccessful unrestricted routes

The following are research directions, **not additional theorems**.

1. **Mass-rank geometry was initially described incorrectly.** The first thought described \(A_k\) as mass-weighted distance from a central cell rank. Directly interchanging the finite sums instead gives (3): its relevant coefficients are the depths from the outer edges. The erroneous interpretation was withdrawn before this first stable write and the correction was sent to the coordinator. No argument relies on the erroneous description.

2. **A universal \(k^{-2}\) relative-entropy comparator is unavailable.** Uniform posterior or Fisher-coordinate grids give useful absolute distortion estimates, but an absolute bound does not supply the required factor \(H_0\) as \(H_0\to0\). The earlier accepted exponential-scale obstruction also prevents treating a blanket \((U_k-H_0)/H_0=O(k^{-2})\) estimate as an available fact. The theorem above pays its scale through (11), and cannot silently extend this step to arbitrary endpoint scale chains.

3. **Single merge/split exchange was not closed.** Exact optimality compares the loss of deleting an adjacent boundary with the gain of splitting elsewhere. A proof would still need to control the sum of all within-cell Jensen gaps by such exchange quantities. A constant-fraction best-single-split claim was considered, but no such lemma was established. Rare posterior deviations at many scales are an obstruction to assuming that lemma without proof. No exchange inequality is used in Sections 2--4.

4. **A pointwise cut-depth entropy charge was not established.** A candidate route would bound depth at each atom by a function of its entropy and total residual. Variational quantization considerations show that the allocations on the two sides interact, so an atomwise inequality cannot simply be inferred from a one-sided range bound. Neither the candidate nor its negation is asserted here.

5. **Adjacent-merge square-root summation was not established.** Bounding the sum of square roots of neighboring merge losses by \(\sqrt{H_0}\) looked sufficient for certain nearly singleton capacities, but scale-dependent masses make an unrestricted summation assertion suspect. It was not used, and no claimed scientific counterexample was evaluated or certified.

6. **Adding arbitrary bands loses the missing uniformity.** Applying (8) to many independently resolved endpoint bands spends capacity per band. The number of bands can be unbounded in the frozen source class. The exact-optimal potential might compensate for that expenditure, but Sections 2--4 do not establish such compensation. Replacing that missing argument by the generic \(A_k\le d_k\) would leave a band-count factor and would not prove the frozen endpoint.

7. **No path conclusion is inferred from an upper certificate's failure.** This note does not construct a static negative example. Were one constructed elsewhere, it would still not itself lower-bound actual movement, because the accepted accounting subtracts initial and birth potentials. The R14 reverse-prefix reduction is an accepted dependency and is not claimed as an R15 contribution.

## 6. Scope, sources, and resources

The only new certified claim in this author note is the two-band restricted theorem, with the elementary general geometric lemma (3)--(5) as part of its proof. The theorem does not use an unreviewed author assertion as a dependency. Its argument is self-contained after the frozen definitions and accepted nonemptiness of \(\mathcal O_k\).

Read record: the five frozen R15 files; R14 COORDINATOR_ACCEPTANCE.md; R14 AUTHOR_REVERSE_REDUCTION.md; R14 THEORY.md Section 5; and an additional bounded read of R14 THEORY.md Sections 3--4 while checking the existing exponential-scale obstruction. The last read is recorded explicitly rather than treated as a new source proof. No old file was edited, and no old whole-history review was attempted.

The live STOP file was absent at the start and immediately before this first write. Only this author file is written by this author. The coordinator must be notified before any later edit so that the actual first-write bytes can be preserved. This is the first stable author version, with development failures retained in Section 5.

Scientific numerical evaluation, enumeration, scanning, sampling, simulation, training, external search, installation, paid actions, uploads, other-user-chat messages, and physical execution are all zero. File reading and proof development are nonzero. Computing source prefixes, exact original optimizers, all candidate comparisons and rejections, the minimizing pivot, precision, route selection, refitting, reports, token records, route writes, logs, and storage remain separately chargeable if the existence result is used. The comparator is a mathematical feasibility argument, not a free optimization or training algorithm. No new bound on \(J\), transient risk, implementation time, or training quality is claimed.
