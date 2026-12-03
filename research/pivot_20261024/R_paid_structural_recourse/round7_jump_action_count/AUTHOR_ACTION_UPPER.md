# R7 participating-author assessment of the action upper route

P09-R7-JUMP-ACTION-COUNT. This is an author contribution, not the formal independent review. Only this R7 author file is written by this author.

## Scope and stop state

Read the frozen R7 QUESTION and OPERATION_PROTOCOL and R6 THEORY, FAILED, and COORDINATOR_ACCEPTANCE. The live `research/continuous_20261012/STOP.json` was absent at the first check. It was subsequently read after the parent author's message: its `finish_current_batches_then_pause` mode permits bounded completion of the running R7 batch and forbids a successor direction. The material below finishes the already running upper-route assessment and checks the counterexample induction supplied by the other participating author. No new direction, numerical run, scan, simulation, training, external search, installation, upload, or user chat was started.

## 1. The upper route's actual limitation

R6 controls the sum of distances, whereas a disjoint old and new cut set forces every old token to move, independently of how small those distances are. A first strict halving provides no positive lower bound on the amount by which the final increment crosses the half-risk threshold. Therefore a risk-weighted estimate for a changed block cannot by itself become an unweighted count estimate.

Initially I considered proving that the accepted surrounding-fine-cut geometry permits a genuinely minimum injection fixing every common cut. No proof was completed, and no such lemma is asserted here. Merely having a feasible common-fixing blockwise injection does not in general prove its cost optimality. This unfinished idea is not used for either the endpoint or an action bound. The parent author subsequently supplied the already running counterexample author's direct adjacent-capacity induction, making that matching question unnecessary for this batch.

The direct induction is stronger than the threshold-tuning obstruction above: it preserves a strict half-risk drop at **adjacent** capacities while adding one displaced old token per induction step. The following checks substantiate that mechanism.

## 2. Author check of the adjacent-capacity extension

Suppose an old strictly interior ordered normalized source has unique exact interval optima

\[
P\in\mathcal O_a,\qquad Q\in\mathcal O_{a+1},
\]

with disjoint cut sets, \(U_{a+1}<U_a/2\), and first-cell posterior means \(q_Q<q_P\). Set

\[
\kappa(q)=-\log(1-q),\qquad
\kappa(q_Q)<c<\kappa(q_P).
\]

Choose \(0<\lambda<1\), scale all old masses by \(\lambda\), and prepend two atoms of masses \(1-\lambda-v,v\) and posteriors

\[
x'_1=v^2,\qquad x'_2=t(v)=\frac{c}{\log(1/v)}.
\]

The old posterior values are unchanged. The parameter order must be **first fix sufficiently small \(\lambda\), then let \(v\downarrow0\)**. For sufficiently small positive \(v\), the new source is normalized, has positive masses, and satisfies

\[
0<v^2<t(v)<x_1<\cdots<x_N<1.
\]

The proposed new optima are:

- Capacity \(a+1\): merge the two new atoms into one first cell, then use old \(P\).
- Capacity \(a+2\): make the first new atom a singleton, attach the second new atom to the first cell of old \(Q\), and retain the remaining old \(Q\) cells.

### 2.1 The two first-order coefficients are the required ones

The paired-new-atom risk is

\[
(1-\lambda)h\!\left(
\frac{(1-\lambda-v)v^2+v t(v)}{1-\lambda}
\right)=cv+o(v).
\]

Indeed its success mass is \(cv/\log(1/v)+O(v^2)\), and the leading logarithm in the entropy is \(\log(1/v)\). The factor \(1-\lambda\) does not change the leading coefficient.

For any fixed old cell with scaled mass \(M>0\) and mean \(q\in(0,1)\), adding the second new atom gives

\[
(M+v)h\!\left(\frac{Mq+v t(v)}{M+v}\right)
-Mh(q)
=v\{h(q)+(t(v)-q)h'(q)\}+o(v)
=\kappa(q)v+o(v).
\]

The first new singleton has risk \((1-\lambda-v)h(v^2)=o(v)\). Thus, at a capacity whose surviving old optimum has first mean \(q\), the two competing leading risks are

\[
\lambda U+cv+o(v)
\quad\text{and}\quad
\lambda U+\kappa(q)v+o(v).
\]

The strict inequalities defining \(c\) select paired new atoms at the coarse capacity and attached second atom at the fine capacity.

### 2.2 All other interval partitions fall into excluded classes

Every exact interval partition is in one of four classes:

1. The first cell consists of the two new atoms; the remainder is an old partition.
2. The first new atom is a singleton and the second new atom joins a nonempty old prefix; deleting that second new atom leaves an old partition with one fewer cell than the new partition.
3. Both new atoms are singleton cells; the remaining old partition has two fewer cells.
4. The first cell contains the first new atom and at least one old atom; by contiguity it contains both new atoms.

For classes 1 and 2, the finite old partition family and the strict old uniqueness gaps ensure that, for each fixed \(\lambda\), the old partition remains respectively \(P\) or \(Q\) when \(v\) is small. This is not a comparison only between the two displayed candidate partitions.

Class 3 loses one old cell relative to classes 1 and 2. Its risk converges to \(\lambda U_{a-1}\) at new capacity \(a+1\), and to \(\lambda U_a\) at new capacity \(a+2\). The strict gaps

\[
U_{a-1}>U_a>U_{a+1}
\]

exclude this class for sufficiently small \(v\). Strict decrease follows from strict concavity of Shannon entropy and strictly distinct posteriors: an optimum below capacity \(N\) has a nonsingleton cell which can be split with a strict risk decrease.

For class 4, first pass to \(v=0\) with \(\lambda\) fixed. If its first cell includes old prefix \(1,\ldots,j\), write \(M_j=\sum_{i\le j}m_i\) and \(S_j=\sum_{i\le j}m_i x_i>0\). Its first-cell risk is

\[
(1-\lambda+\lambda M_j)
h\!\left(\frac{\lambda S_j}{1-\lambda+\lambda M_j}\right)
=\lambda S_j\log(1/\lambda)+O(\lambda).
\]

There are finitely many prefixes and \(S_j\ge m_1x_1>0\). Consequently \(\lambda\) can first be chosen small enough that every such first cell alone costs more than both desired limiting risks \(\lambda U_a,\lambda U_{a+1}\), with a positive margin. Continuity then preserves this exclusion for all sufficiently small \(v\). This is why choosing \(\lambda\) before \(v\) is essential.

These four classes establish unique exact interval optima of the displayed forms, subject to the old uniqueness assumptions. The accepted original unrestricted optimum/interval-optimum equality then identifies their risks with the original \(U'_k\); no restricted denominator is introduced.

### 2.3 Halving, geometry, and the inductive first-mean condition

The selected risks satisfy

\[
U'_{a+1}=\lambda U_a+cv+o(v),\qquad
U'_{a+2}=\lambda U_{a+1}+\kappa(q_Q)v+o(v).
\]

The old strict half gap therefore persists for sufficiently small \(v\). Since the capacities are adjacent, the new fine capacity is automatically the first strict-half capacity after the new coarse capacity.

If old cut coordinates are counted from 1, the new cuts are

\[
P'_{\rm cut}=\{2\}\cup\{p+2:p\in P_{\rm cut}\},
\qquad
Q'_{\rm cut}=\{1\}\cup\{q+2:q\in Q_{\rm cut}\}.
\]

They remain disjoint. The new fine first-cell mean is \(v^2\); the new coarse first-cell mean is

\[
\frac{(1-\lambda-v)v^2+v t(v)}{1-\lambda}>v^2
\]

because \(t(v)>v^2\). Hence the strict first-mean condition is preserved exactly, without an asymptotic sign ambiguity.

## 3. Base-source and action-quantifier checks

The proposed symmetric four-atom auxiliary base has masses

\[
(1/2-w,w,w,1/2-w)
\]

and posteriors \((w^2,1/4,3/4,1-w^2)\). For \(w\downarrow0\), cut 2 has two-cell risk

\[
R(12\mid34)\sim \frac w2\log(1/w),
\]

whereas cuts 1 and 3 each have risk asymptotic to \(w\log(1/w)\). The three-cell partition \(1\mid23\mid4\) has risk asymptotic to \(2w\log2\), while either alternative three-cell partition merges a heavy endpoint atom with its adjacent light atom and has leading risk \((w/4)\log(1/w)\). Thus both displayed optima are unique for sufficiently small \(w\), their risk ratio tends to zero, and the first means obey \(q_Q=w^2<q_P\). The four-atom source is only the auxiliary base; after one extension, \(N=6\), so every reported family member can obey frozen \(N\ge5\).

After \(n\ge1\) extensions, \(N_n=4+2n\), \(a_n=2+n\), and \(b_n=a_n+1\). Unique exact target and disjoint cut sets imply, for **every** ordered injection, hence every truly minimum ordered injection,

\[
j(\pi)=a_n-1=n+1.
\]

R6 ensures that the unique target has \(D(P_n,Q_n)\le\beta_n/2\): its existential target must be that unique target. Thus the cost-constrained outer minimization is nonempty and has the same unique target. No cheap nonminimum matching is substituted for the required minimum injection, and there is no target tie left uncovered.

Consequently the induction, once consolidated with its supplying author's proof, gives

\[
\frac{J_{\rm jump}(P_n;a_n,b_n)}{b_n-a_n}=n+1\longrightarrow\infty.
\]

This check supports a negative answer to the frozen action-count interface. It does not exclude other factor-2 paths, alternative nonminimum injections, larger single-jump mass allowances, or the ability to choose a different old endpoint in a different problem. The present author contribution is not the unique formal review, and does not claim external originality, historical finality, or practical network benefits.

## 4. Preserved correction and resource record

Preformal drafting correction: “continuity” was changed to “contiguity” in the case containing old atoms, to express inclusion forced by interval order. This author-stage typo correction does not change the proof and is not a formal-review correction.

The common-cut-fixing minimum-injection idea in Section 1 was tentative and remained unproved; it was abandoned without being used. A risk-weighted block bound was recognized as insufficient for an unweighted action conclusion. The endpoint assessment changed only after receipt of the other author's direct adjacent-capacity construction, whose first-order coefficients and all partition classes are checked above.

This author used analytic reasoning and bounded text reads/writes only. Scientific numerical evaluation, scans, simulation, training, external search, installations, payments, uploads, and user-chat creation/messages: all zero. Exact optimum selection, finite-gap certification, source/prefix access, routing, reporting, and storage remain separate costs. No further work is initiated after this bounded contribution.
