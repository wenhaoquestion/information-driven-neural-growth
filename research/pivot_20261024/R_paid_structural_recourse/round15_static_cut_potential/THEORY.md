# R15: exact pivot geometry, a two-band bound, and a nonzero calibration

P09-R15-STATIC-CUT-POTENTIAL. **Strict partial result: the unrestricted static inequality remains unresolved.** This manuscript and the three R15 author appendices are the scientific package. No divergent counterexample has been proved, and no absolute constant valid for the entire frozen source class has been established.

## 1. Original quantities and exact scope

Use the frozen finite source: \(N\ge5\), positive normalized masses, and strictly increasing interior binary posteriors. Retain
\[
 H_0=\sum_i m_i h(x_i)>0,\qquad
 U_k=\min_{\text{all original at-most-}k\text{ partitions}}R(P),
\]
including noncontinuous candidates and all atomic internal entropy. Let \(\mathcal O_k\) be all exact continuous \(k\)-cell representatives, which exist under the accepted original-optimum premise. The source order and \(k<N\) imply \(U_k>H_0\).

For each original pivot atom \(p\), the frozen potential is
\[
 \phi_p(b)=
 \begin{cases}\sum_{b<i<p}m_i,&b<p,\\
 \sum_{p<i\le b}m_i,&b\ge p,\end{cases}
 \quad
 \Phi_p(P)=\sum_{b\in\operatorname{cuts}(P)}\phi_p(b),\quad
 A_k=\min_{P\in\mathcal O_k,\ p}\Phi_p(P).
\]
All minima are over the actual finite original objects. The main question is an absolute bound on \(A_k^2(U_k-H_0)/H_0\).

This round proves:

1. Exact finite formulas for minimizing over **all pivots**, and a reduction over **all exact optima**. For equal masses,
   \[
   A_k=B_k-\frac{r}{N},\qquad
   r=\left\lfloor\frac{k-1}{2}\right\rfloor,
   \]
   where \(B_k\) is the minimum cell-depth mass over all \(\mathcal O_k\).
2. If all posteriors lie in
   \[
   [a,2a]\cup[1-2b,1-b],\qquad 0<a,b\le1/4,
   \]
   with independently varying endpoint scales, then every legal capacity satisfies
   \[
   \boxed{A_k^2(U_k-H_0)\le H_0/8.}
   \tag{1}
   \]
   This includes arbitrary positive masses and arbitrarily small \(H_0\), but does not cover arbitrary multiscale sources.
3. A real finite family, with \(a=10^{-3}\), satisfies after both required minima
   \[
   \boxed{\frac{a^2}{512}
   \le\frac{A_k^2(U_k-H_0)}{H_0}\le\frac{a^2}{3}.}
   \tag{2}
   \]
   Thus the static quantity need not vanish. This family is bounded and is explicitly not a divergent counterexample.

No bound below on \(A_k\), including (2), is claimed as a lower bound on actual moved mass. The accepted physical accounting subtracts initial and birth potentials.

## 2. Exact minimization over all pivots

AUTHOR_GEOMETRY.md is the full geometry appendix. The argument uses finite identities only.

Fix any continuous \(k\)-cell partition \(P=(C_1,\ldots,C_k)\). Let \(r_i\) be the rank of the cell containing atom \(i\), and \(q_j=m(C_j)\). Reversing the sums in the original definition gives
\[
 \boxed{\Phi_p(P)=
 \sum_{i<p}(r_i-1)m_i+\sum_{i>p}(k-r_i)m_i.}
 \tag{3}
\]
The pivot atom itself is excluded. If \(t_i=\sum_{a\le i}m_a\) and a cut is at \(c_\ell\), the equivalent mass-coordinate formula is
\[
 \phi_p(c_\ell)=\operatorname{dist}
 \bigl(t_{c_\ell},[t_{p-1},t_p]\bigr).
 \tag{4}
\]
The interval in (4) cannot be replaced by a freely selected point without an atomic correction.

Put
\[
 w_j=\min(j-1,k-j),\qquad r=\lfloor(k-1)/2\rfloor,\qquad
 B(P)=\sum_jw_jq_j.
\]
For cut coordinates \(z_\ell=t_{c_\ell}\), the point-median identity is
\[
 B(P)=\min_{u\in[0,1]}\sum_{\ell=1}^{k-1}|z_\ell-u|
 =\sum_{\ell=1}^r m(C_{\ell+1}\cup\cdots\cup C_{k-\ell}).
 \tag{5}
\]
To verify the first equality, use a median of the ordered cuts and collect each gap \(q_j\); its coefficient is \(w_j\). For the second, cell \(j\) belongs to exactly \(w_j\) nested central blocks. The two outer cell masses have zero coefficient.

Define
\[
 \alpha_j=(k+1-2j)_+,\quad \beta_j=(2j-k-1)_+,
\]
\[
 E_p(P)=\sum_{i>p}\alpha_{r_i}m_i+
        \sum_{i<p}\beta_{r_i}m_i,\qquad
 S_p(P)=w_{r_p}m_p-E_p(P).
\]
Subtract \(B(P)\) from (3). On the left of \(p\), the coefficient difference is \(\beta_{r_i}\); on the right, it is \(\alpha_{r_i}\); the pivot contribution is omitted. Hence
\[
 \boxed{\Phi_p(P)=B(P)-S_p(P),\qquad
 \min_p\Phi_p(P)=B(P)-\max_p S_p(P).}
 \tag{6}
\]
Every minimizing pivot is exactly a score maximizer. In general a pivot outside the central cells may win; no restriction of the minimizing set is imposed.

These scores have an exact prefix expression. If
\[
 F_p=\sum_{i\le p}\alpha_{r_i}m_i,\qquad
 G_p=\sum_{i\le p}\beta_{r_i}m_i,\qquad F_0=G_0=0,
\]
then \(S_p=w_{r_p}m_p-(F_N-F_p)-G_{p-1}\). This is a finite formula, not a performed candidate enumeration.

Let \(m_{\min}\) and \(m_{\max}\) be the original atom extrema. Since \(E_p\ge0\) and \(w_j\le r\), every score is at most \(r m_{\max}\). Central candidates attain \(E_p=0\), \(w_{r_p}=r\): for odd \(k\), any atom in the central cell; for even \(k\), the two atoms adjacent to the central cut. Therefore
\[
 \max(0,B(P)-r m_{\max})
 \le\min_p\Phi_p(P)\le B(P)-r m_{\min}.
 \tag{7}
\]
When all masses equal \(1/N\), both bounds coincide:
\[
 \min_p\Phi_p(P)=B(P)-r/N.
 \tag{8}
\]
All minimizing pivots in this equal-mass case are precisely the central-cell atoms for odd \(k\), and the two central-cut neighbors for even \(k\). This follows because maximal score requires both \(w=r\) and \(E_p=0\). It includes \(k=2\), where \(A_2=0\).

Now take
\[
 B_k=\min_{P\in\mathcal O_k}B(P).
\]
Applying (7) before taking the finite minimum yields
\[
 \boxed{\max(0,B_k-rm_{\max})\le A_k\le B_k-rm_{\min},}
 \qquad
 \boxed{A_k=B_k-r/N\text{ for equal masses}.}
 \tag{9}
\]
The minimization in \(B_k\) remains over all exact original optimizers; displaying one large-\(B\) optimizer would not establish a lower bound.

A valid sufficient certificate for a future finite static counterexample is: every exact optimizer has \(B(P)\ge b>0\), and \(r m_{\max}\le\theta b\) for a fixed \(\theta<1\). Then
\[
 \frac{A_k^2(U_k-H_0)}{H_0}
 \ge(1-\theta)^2 b^2\frac{U_k-H_0}{H_0}.
 \tag{10}
\]
For example, a proof that every exact optimizer has \(L\) nested central blocks of mass at least \(\eta\) would supply \(b=L\eta\). Equation (10) is conditional; no divergent family satisfying it has been supplied.

## 3. Uniform bound on two independently scaled endpoint bands

AUTHOR_STATIC_UPPER.md contains the self-contained restricted proof. Assume the support condition preceding (1). Assign atoms to the two ordered bands, allowing either to be empty and assigning a possible shared \(x=1/2\) atom exactly once. Let their masses be \(M_L,M_R\), and set
\[
 W=M_La+M_Rb>0,\qquad n=\lfloor k/2\rfloor.
\]

First, every \(k\)-cell partition has a pivot with potential at most \(r=\lfloor(k-1)/2\rfloor\). For odd \(k=2q+1\), choose a pivot in cell \(q+1\); all coefficients in (3) are at most \(q\). For even \(k=2q\), choose the last atom of cell \(q\); atoms to its right start in cell \(q+1\), so all coefficients are at most \(q-1\). Thus
\[
 A_k\le r\le n.
 \tag{11}
\]
This holds for every exact optimizer and does not use a nonoptimal comparator's potential.

On \([a,2a]\subset(0,1/2]\),
\[
 -h''(x)\le\frac1{a(1-a)}\le\frac4{3a}.
\]
For any weighted distribution on an interval of width \(d\) with curvature at most \(L\), Taylor expansion about its mean and \(\operatorname{Var}X\le d^2/4\) give a Jensen gap at most \(Ld^2/8\) per unit mass. Divide each band into \(n\) equal posterior bins, assign boundary atoms consistently, and discard empty bins. They form an original continuous partition with at most \(2n\le k\) cells. Its left gap is at most \(M_La/(6n^2)\), and its reflected right gap is at most \(M_Rb/(6n^2)\). Consequently the original unrestricted optimum satisfies
\[
 U_k-H_0\le\frac{W}{6n^2}.
 \tag{12}
\]
Only comparator feasibility is used; it need not be exact optimal and its cuts never define \(A_k\).

Entropy is monotone on the left half and symmetric on the right. Since
\[
 h(a)\ge a\log(1/a)\ge a\log4\ge4a/3,
\]
and similarly for \(b\), the original intrinsic entropy obeys
\[
 H_0\ge4W/3.
 \tag{13}
\]
The logarithmic estimate follows analytically from
\(\log t\ge2(t-1)/(t+1)\) at \(t=2\), without numerical evaluation. Combining (11)--(13) proves
\[
 A_k^2(U_k-H_0)\le W/6\le H_0/8.
\]
Empty bands, unused bins, unequal masses, independent endpoint scales, and \(k=2\) are all covered. No positive entropy floor is assumed.

As an application of the already accepted R14 reduction, this restricted source class has an actual complete \((1+\varepsilon)\)-qualified path with
\[
 M\le(1+1/\sqrt8)\varepsilon^{-1/2},\qquad0<\varepsilon\le1/2.
\]
The reduction itself is not a new R15 result; this application does not enlarge the support class in (1).

## 4. A finite calibration after both exact minima

AUTHOR_COUNTEREXAMPLE.md proves the following without high-rate asymptotics or continuum substitution. For \(k\ge8\), let
\[
 a=1/1000,\quad N=k^2,\quad m_i=1/N,\quad
 x_i=\frac12+a\frac{i-(N+1)/2}{N}.
 \tag{14}
\]
All frozen source and capacity hypotheses hold.

On the actual posterior range,
\(4\le-h''(x)\le4/(1-a^2)\). For any continuous \(k\)-cell partition with cell masses \(p_j\), the exact arithmetic-progression variance yields
\[
 \frac{a^2}{6}\Bigl(\sum_jp_j^3-N^{-2}\Bigr)
 \le R(P)-H_0
 \le\frac{a^2}{6(1-a^2)}
      \Bigl(\sum_jp_j^3-N^{-2}\Bigr).
 \tag{15}
\]
The \(N^{-2}\) term is the finite singleton correction. The original internal entropy has not been reset or replaced.

Every original \(U_k\) has a continuous exact representative. Jensen's inequality for the cube and the feasible equal \(k\)-grid therefore imply
\[
 \frac{a^2}{8k^2}\le U_k-H_0\le\frac{a^2}{3k^2}.
 \tag{16}
\]
Here \(N=k^2\), and the grid consists of \(k\) atoms per cell.

Fix **any** \(P\in\mathcal O_k\). Comparing its lower bound in (15) with the grid upper bound gives
\[
 \Delta=\sum_jp_j^3-k^{-2}
 \le\frac{a^2}{1-a^2}(k^{-2}-N^{-2})
 \le2a^2/k^2.
\]
The exact identity
\(\Delta=\sum_j(p_j-1/k)^2(p_j+2/k)\)
implies \(\sum_j(p_j-1/k)^2\le a^2/k\). If \(\alpha_j\) are the actual cut mass coordinates, Cauchy--Schwarz gives
\[
 D(P)=\sum_{j<k}|\alpha_j-j/k|\le ak.
 \tag{17}
\]
No uniqueness or preferred exact optimizer is assumed.

For **every** pivot atom \(q\), uniform masses give
\[
 \Phi_q(P)\ge\sum_{j<k}|j/k-q/N|-ak-(k-1)/N.
\]
The ideal grid's point-median sum is
\(\lfloor(k-1)^2/4\rfloor/k\ge(k-2)/4\).
Consequently
\[
 \Phi_q(P)\ge(k-2)/4-ak-1/k\ge k/8,\qquad k\ge8.
 \tag{18}
\]
For the last inequality, \(k(1/8-a)\ge1-8/1000>5/8\), while \(1/2+1/k\le5/8\). Thus (18) survives the minimum over every exact optimum and every pivot: \(A_k\ge k/8\). Since \(H_0\le\log2<1\), (16) proves the lower half of (2).

For the upper half, every partition has
\(\Phi_1(P)+\Phi_N(P)=(k-1)(N-2)/N\), so \(A_k<k/2\).
All posteriors lie in \([1/4,3/4]\); the entropy chord bound gives \(H_0\ge1/4\). Together with (16) this yields the upper half of (2).

The normalized quantity therefore remains bounded away from zero on actual finite sources, but also remains bounded above. This is a calibration, not a negative answer. It provides no actual movement lower bound.

## 5. What remains unproved and what the path relation means

The exact formulas in Section 2 do not control \(B_k^2(U_k-H_0)/H_0\) on arbitrary sources. The two-band proof controls an original feasible quantizer's risk through its band scales; dividing a general source into an unbounded number of such bands spends an unbounded capacity factor. No exact-optimality argument removing that factor was proved.

Attempts using one adjacent merge versus one split did not yield a bound on the full residual \(U_k-H_0\). High-rate endpoint coefficients were not converted into finite all-optimizer certificates: many cuts can concentrate at nearly one cumulative-mass location, and a pivot can remove one atom's entire contribution. Formal continuum heuristics are not used as proof. All failed routes and the pre-write correction of a cell-rank interpretation are retained in the author appendices and FAILED.md.

The accepted R14 identity remains
\[
 M_{\rm prefix}
 =\Phi_p(P_k)-\Phi_p(P_2)-\sum_{\rm births}\phi_p(b_{\rm birth})
 \le\Phi_p(P_k).
\]
Thus a positive universal static theorem would imply the desired complete square-root path upper bound. Conversely, even a future static divergence would only defeat this static certificate. Neither (18) nor a hypothetical large \(A_k\) reverses this inequality or removes the initial/birth deductions. The unrestricted R14 actual-path square-root question remains open.

The frozen base protocol and quality addendum are unchanged. Any application through R14 uses one free qualified \(P_2\), original TOTAL \(U_k\) at all outputs, real adjacent E and one S per stage, permanent token identities, repeated-crossing fees, closed transactions and the stipulated buffer residence. Stage entry and every old/merged/resplit/S/buffer service state use original new-stage \(U_K\); initial \(P_2\) uses \(U_2\). No transient quality ceiling or J bound is added. This static round performs no physical trajectory and does not claim a new protocol theorem.

## 6. Resources and integrity

Scientific numerical evaluations, source-instance calculations, candidate enumeration, scans, sampling, simulations, training, external search, installations, payments and uploads are zero. Every source and inequality is specified analytically for its entire parameter range. Administrative file/hash checks are separate.

Source access, original prefixes, exact \(U_k\) and \(\mathcal O_k\), candidate comparison/rejection, precision, all-pivot minimization, selection of an exact optimizer, route selection, refitting, reports, token records, actual routing writes, logs and storage remain separate costs. The score formula does not make any of these free or establish optimizer complexity or neural-training gains.

All three author first-write files were archived by actual bytes and hashes before any later revision. Stable review inputs will likewise be preserved before the sole non-author formal review; originals and any correction will remain traceable. No prior delivery, frozen input or global control file is changed, and no successor is opened.

