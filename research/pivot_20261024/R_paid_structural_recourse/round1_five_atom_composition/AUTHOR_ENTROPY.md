# R1 author note: the positive-denominator Shannon domain is nonempty

2026-10-27. Author work, not independent review. Pure analytic argument; no numerical evaluation, search, scan, or training.

This note discharges the nonemptiness obligation in the frozen R1 question. Its source is an explicit five-atom extension of the accepted Phase4 four-atom example, checked against every required original flat denominator. It is not presented as a new four-atom obstruction or as the main composition theorem.

## 1. An admissible five-atom family

For \(L\to\infty\), put
\[
w=e^{-L},\qquad \delta=\sqrt{\frac{\log2}{L}},\qquad c=\frac{1-2w}{2}.
\]
Take the original five indivisible atoms, in their fixed order, to have
\[
(m_1,m_2,m_3,m_4,m_5)=(c/2,c/2,w,w,c),
\]
\[
(x_1,x_2,x_3,x_4,x_5)=(w^2,2w^2,\delta,1-\delta,1-w^2).
\tag{1}
\]
For every sufficiently large \(L\), masses are positive and sum to one, and posteriors are distinct interior points in the stated order. The two left anchor atoms are part of the definition of this source, not a free split of an indivisible atom during execution.

Write \(R_A=m_Ah(\bar x_A)\), with natural logarithms and the actual masses. Set \(A_L=w\delta L\) and \(H_L=\sum_i m_ih(x_i)\). Then
\[
H_L=2wh(\delta)+O(w^2L),\qquad h(\delta)\sim\delta\log(1/\delta),
\]
\[
H_L=o(w),\qquad A_L/w=\delta L\to\infty,\qquad wL/A_L=1/\delta\to\infty.
\tag{2}
\]
All risks below are TOTAL risks; the Bayes baseline is not removed.

## 2. Original noncontiguous flat benchmarks

The accepted flat interval-optimality fact from Phase10 and M1 applies. A short proof: fixing the posterior reports of any globally optimal deterministic at-most-\(k\) partition gives affine losses
\[
\ell_q(x)=-\log(1-q)+x\log\frac{1-q}{q}.
\]
Sort reports by \(q\); their slopes decrease. Minimum-loss reassignment with ordered tie breaking therefore gives interval cells without increasing loss. Refit the reports; global optimality preserves the optimum. Empty cells may be removed. For distinct posteriors, a nonsingleton cell can be split with strictly smaller entropy, so an optimum uses exactly \(k<5\) cells.

Consequently the exhaustive interval tables below determine the minima over **all** noncontiguous deterministic at-most-\(k\) partitions. This fact concerns flat optima, not whole paths.

## 3. Complete output tables

An interval partition is denoted by its cut set in \(\{1,2,3,4\}\). Every asymptotic is for \(L\to\infty\), retaining all baseline terms.

### Two cells

| Cut set | Partition | TOTAL risk |
|---|---|---|
| \(\{1\}\) | \(1\mid2345\) | tends to \(\frac34h(2/3)>0\) |
| \(\{2\}\) | \(12\mid345\) | \(\sim wL\) |
| \(\{3\}\) | \(123\mid45\) | \(\sim2A_L\) |
| \(\{4\}\) | \(1234\mid5\) | \(\sim wL\) |

Thus \(U_2\sim2A_L\), and for every sufficiently large \(L\),
\[
\mathcal F_2=\big\{\{3\}\big\}.
\tag{3}
\]
Each excluded risk divided by \(U_2\) tends to infinity, whereas cut 3 is eventually the unique optimum.

### Three cells

| Cut set | Partition | TOTAL risk |
|---|---|---|
| \(\{1,2\}\) | \(1\mid2\mid345\) | \(\sim wL\) |
| \(\{1,3\}\) | \(1\mid23\mid45\) | \(\sim2A_L\) |
| \(\{1,4\}\) | \(1\mid234\mid5\) | \(\sim wL\) |
| \(\{2,3\}\) | \(12\mid3\mid45\) | \(\sim A_L\) |
| \(\{2,4\}\) | \(12\mid34\mid5\) | \(2w\log2+O(w^2L)\) |
| \(\{3,4\}\) | \(123\mid4\mid5\) | \(\sim A_L\) |

Hence \(U_3\sim2w\log2\) and, with the frozen factor still exactly 2,
\[
\mathcal F_3=\big\{\{2,4\}\big\}\quad\text{eventually}.
\tag{4}
\]

### Four cells

| Omitted cut | Partition | TOTAL risk |
|---|---|---|
| 1 | \(12\mid3\mid4\mid5\) | \(2wh(\delta)+O(w^2L)\) |
| 2 | \(1\mid23\mid4\mid5\) | \(\sim A_L\) |
| 3 | \(1\mid2\mid34\mid5\) | \(2w\log2+O(w^2L)\) |
| 4 | \(1\mid2\mid3\mid45\) | \(\sim A_L\) |

Therefore
\[
U_4\sim2wh(\delta),\qquad \mathcal F_4=\big\{\{2,3,4\}\big\}\quad\text{eventually}.
\tag{5}
\]
In particular the omitted-cut-3 risk divided by \(U_4\) is asymptotic to \(\log2/h(\delta)\to\infty\).

### Analytic verification of all entries

For cell mass \(m\) bounded above and below by positive constants and positive-label mass \(y=o(1)\),
\[
mh(y/m)=y[\log(m/y)+1]+O(y^2).
\tag{6}
\]
Use the complementary-label mass near posterior one.

- Cells \(23\) and \(123\) have positive-label mass \(w\delta+O(w^2)\), so their risks are \(A_L(1+o(1))\). Cell \(45\) has this complementary-label mass and the same risk.
- Cells \(234,1234\) have positive-label mass \(w+O(w^2)\), so their risks are \(wL(1+o(1))\). Cell \(345\) has this complementary-label mass and the same risk.
- Cell \(34\) has mass \(2w\), posterior exactly \(1/2\), and risk exactly \(2w\log2\).
- Cell \(12\) has mass \(c\), posterior \(3w^2/2\), and risk \(O(w^2L)\). All anchor singleton risks have this same negligible order.
- Singleton 3 or 4 contributes \(wh(\delta)=o(w)\), negligible relative to \(A_L\) but retained in \(U_4\).
- Cell \(2345\) tends to mass \(3/4\) and positive-label mass \(1/2\), yielding its nonvanishing table entry.

This proves every row. One sufficiently large lower threshold for \(L\) makes all uniqueness and factor-two exclusions simultaneous. No parameter is selected by a numerical test.

## 4. Exact positive denominator and cumulative cost

Equations (3)–(5) force every admissible output:
\[
P_2=123\mid45,\qquad P_3=12\mid34\mid5,\qquad P_4=12\mid3\mid4\mid5.
\tag{7}
\]
On every legal \(2\to3\) path the initial boundary token survives from cut 3 to either cut 2 or cut 4. Its charged total variation in cumulative-mass coordinates is at least
\[
\min\{|M(3)-M(2)|,\ |M(4)-M(3)|\}=\min\{m_3,m_4\}=w.
\tag{8}
\]
This covers arbitrary finite sequences, including moves before/after the one split and backtracking. The old token cannot be deleted or replaced by a newborn token. All other moves have nonnegative charge.

The bound is attained by this legal path:
\[
123\mid45
\xrightarrow{S\text{ at }4}123\mid4\mid5
\xrightarrow{E:\,3\to2}12\mid34\mid5
\xrightarrow{S\text{ at }3}12\mid3\mid4\mid5.
\tag{9}
\]
The E transaction first truly merges \(123\) with \(4\), keeping \(5\) outside, and then splits \(1234\) at cut 2. Atom 3 of mass \(w\) changes side. The initial token moves from 3 to 2; the first S creates the token at 4, and the final S creates a new token at 3.

The second stage is a zero-recourse refinement. Hence, for every sufficiently large \(L\),
\[
\boxed{a_{23}=w>0,\qquad a_{34}=0,\qquad B_{234}=w.}
\tag{10}
\]
The frozen positive-denominator source domain is nonempty, including a family with denominator tending to zero. Its composition ratio is 1; it does not refute or sharpen a uniform composition constant.

## 5. All intermediate states and resources

There are two ordinary splits and one nontrivial E, with total migration mass exactly \(w\). Active states, including the real merge, are
\[
123\mid45,\quad123\mid4\mid5,\quad1234\mid5,\quad12\mid34\mid5,\quad12\mid3\mid4\mid5.
\tag{11}
\]
Their respective risks are
\[
R_{123}+R_{45},\quad
R_{123}+h_4+h_5,\quad
R_{1234}+h_5,\quad
R_{12}+R_{34}+h_5,\quad
R_{12}+h_3+h_4+h_5,
\tag{12}
\]
where \(h_i=m_ih(x_i)\). Buffer creation/release preserves the active state and repeats the appropriate risk, as required by the protocol.

The first S raises residence from 2 to 3. E allocates its merged buffer to reach 4, releases the two old cells to resident counts 3 and 2, then allocates the new split cell to return to 3. The final S raises residence from 3 to 4. Thus peak residence is 4, within first-stage \(K+1=4\) and second-stage \(K+1=5\).

The eventual absolute transient peak is \(R_{1234}+h_5\sim wL\). Its first-stage denominator is the original \(U_3\):
\[
\frac{R_{1234}+h_5}{U_3}\sim\frac{L}{2\log2}.
\tag{13}
\]
No constant transient-quality claim is made. Other active risks do not exceed this eventual normalized peak with their assigned capacity denominators; the pre-split second-stage ratio \(U_3/U_4\sim\log2/h(\delta)=o(L)\).

This is an offline mathematical witness. Full source storage, cell sums, boundary metadata, report scalars, the finite symbolic flat-optimum comparison, and report refits remain separate costs. There is no runtime, sample-efficiency, training-cost or general neural-network claim.

## 6. Provenance and scope

The rare-atom mechanism and its scale are inherited from Phase4, finite manuscript sections containing equations parameters and cost-asymptotics, and the exact reassignment proposition (main.tex, approximately lines 243–349 and 598–631). The extra left anchor is checked against all required true flat denominators; arbitrary tiny-atom padding would not suffice.

The general composition inequality is not proved here. The parent authors' independent finite-cut argument is a separate proof object. Cite this note for (1)–(13), especially the nonempty positive domain (10), not as a second main scientific advance or independent review.

