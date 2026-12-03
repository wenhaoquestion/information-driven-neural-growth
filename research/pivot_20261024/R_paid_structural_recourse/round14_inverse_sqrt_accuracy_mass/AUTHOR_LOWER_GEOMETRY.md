# R14 author lower geometry: a finite Fisher-flat source

Author contribution only; not an independent formal review. The five frozen R14 inputs and the bounded accepted R13 THEORY, FAILED, and COORDINATOR_ACCEPTANCE were read. Live STOP was absent before this first write. No frozen input, old delivery, global file, or other author file was changed.

## 1. Scope and strict partial theorem

This gives a genuinely stronger all-history lower certificate of order epsilon to the power minus one quarter. It does **not** settle the frozen inverse-square-root question. In particular, it does not prove that the infimum of M times square root epsilon diverges.

For every integer T at least 3, set

\[
a=10^{-3},\qquad N=T^2T!,\qquad m_i=1/N,\qquad
t_i=\frac{i-(N+1)/2}{N},\qquad
x_i=\frac{1+\sin(2at_i)}2,\qquad
\varepsilon=\frac{a^2}{10^6T^4}=10^{-12}T^{-4}.
\tag{1}
\]

The posteriors are strictly increasing interior points, all masses are positive, and N is at least 5. The physical class in the frozen question is nonempty, and every complete history in that class satisfies

\[
M(\sigma)>\frac{T-2}{8}.
\tag{2}
\]

Thus the infimum is at least (T minus 2)/8 and, for T at least 4, at least \(\varepsilon^{-1/4}/16000\). This is a new restricted lower result. The magnitude of this certificate after multiplication by square root epsilon tends to zero; that observation concerns the certificate, not the actual infimum.

The mechanism differs from R13 width retuning. The posterior curve in (1) has exactly constant Fisher curvature in the uniform mass coordinate:

\[
-h''(x(t))\,x'(t)^2=4a^2,
\qquad x(t)=\frac{1+\sin(2at)}2.
\tag{3}
\]

Consequently each interval's exact Shannon Jensen gap has a constant cubic leading term and a fifth-order cell-length remainder. The fixed amplitude a does not tend to zero with T.

## 2. An exact interval estimate

The estimates in this section hold for every \(0<a\le1/10\). Write \(f(t)=h(x(t))\) for \(-1/2\le t\le1/2\). For an interval A of length p, midpoint c, and continuous mean \(\bar x_A=p^{-1}\int_Ax(t)\,dt\), define the auxiliary continuous Jensen gap

\[
J(A)=p h(\bar x_A)-\int_A h(x(t))\,dt.
\]

Then

\[
\left|J(A)-\frac{a^2p^3}{6}\right|\le a^4p^5.
\tag{4}
\]

This is a finite Taylor estimate, not a quantization asymptotic. Here are explicit derivative bounds proving it. All values of x and all means lie between \((1-a)/2\) and \((1+a)/2\). On this interval,

\[
|h'|\le3a,\quad |h''|\le5,\quad |h'''|\le20a,\quad |h''''|\le64.
\tag{5}
\]

For example, with s equal to \(2x-1\), the first bound follows from
\(2\operatorname{artanh}|s|\le2a/(1-a^2)<3a\); the next two follow from
\(4/(1-s^2)\) and \(16|s|/(1-s^2)^2\). The fourth follows from
\(h''''(x)=-2/x^3-2/(1-x)^3\) and \(x,1-x\ge2/5\).
Also

\[
|x'|\le a,\quad |x''|\le2a^3,\quad
|x'''|\le4a^3,\quad |x''''|\le8a^5.
\tag{6}
\]

The fourth derivative chain rule gives

\[
f''''=h''''(x)(x')^4+6h'''(x)(x')^2x''
+3h''(x)(x'')^2+4h''(x)x'x'''+h'(x)x'''',
\]

and hence

\[
|f''''|\le144a^4+324a^6<150a^4.
\tag{7}
\]

The symmetric interval Taylor formula yields

\[
\bar x_A=x(c)+\frac{x''(c)p^2}{24}+r_x,
\quad |r_x|\le\frac{a^5p^4}{240},
\quad |\bar x_A-x(c)|\le\frac{a^3p^2}{12},
\tag{8}
\]

\[
\int_A f(t)\,dt=p f(c)+\frac{p^3 f''(c)}{24}+r_f,
\quad |r_f|\le\frac{150a^4p^5}{1920}.
\tag{9}
\]

Expanding h at x(c) through its linear term gives a remaining error at most
\(5p|\bar x_A-x(c)|^2/2\). The cubic coefficient in J(A) is exactly

\[
\frac{h'(x(c))x''(c)-f''(c)}{24}
=-\frac{h''(x(c))(x'(c))^2}{24}
=\frac{a^2}{6}.
\]

The sum of the three remainder bounds is

\[
\frac{a^6p^5}{80}+\frac{5a^6p^5}{288}
+\frac{150a^4p^5}{1920}\le a^4p^5,
\]

proving (4). All these inequalities hold uniformly for every position and every positive interval length at most one.

## 3. Finite atoms and the original TOTAL risk

Let P be any contiguous partition of the N atoms in (1), and identify each block with the union of its midpoint sampling intervals of length 1/N in the t coordinate. Its mass p is exactly that union's length. Define

\[
R_N(P)=\sum_{A\in P}p_A h\left(\frac1{|A|}\sum_{i\in A}x_i\right),
\qquad
R_c(P)=\sum_{A\in P}p_A h(\bar x_A).
\]

Here R_N is the actual finite-source TOTAL risk. The continuous expression is only an analytic comparator. The midpoint quadrature bound on each sampling interval, using (6), gives

\[
\left|\frac1{|A|}\sum_{i\in A}x_i-\bar x_A\right|
\le\frac{a^3}{12N^2}.
\]

Together with (5) and total mass one, this proves the uniform finite estimate

\[
|R_N(P)-R_c(P)|\le\frac{a^4}{4N^2}.
\tag{10}
\]

Let \(H_c=\int_{-1/2}^{1/2}h(x(t))\,dt\). Summing (4) gives the exact decomposition with bounded remainder

\[
R_c(P)-H_c=\frac{a^2}{6}\sum_Ap_A^3+E(P),
\qquad |E(P)|\le a^4\sum_Ap_A^5.
\tag{11}
\]

Subtracting H_c here is an algebraic comparison of actual risks through (10). It does not discard the finite internal entropy
\(H_0=N^{-1}\sum_i h(x_i)>0\), redefine the objective, or replace any original denominator U_k.

## 4. Stability of every qualifying finite output

For every \(2\le k\le T\), k divides N. Therefore the equal-mass grid B_k is an actual contiguous k-cell comparator on the finite source. Its cell masses equal \(b=1/k\). It is not assumed optimal.

Let P be any actual k-cell output satisfying the frozen condition
\(R_N(P)\le(1+\varepsilon)U_k\), with original unrestricted at-most-k U_k. Because B_k is feasible for that original optimization and its TOTAL risk is at most ln 2,

\[
R_N(P)\le R_N(B_k)+\varepsilon\ln2.
\tag{12}
\]

Write the masses of P as p_j, put \(e_j=p_j-b\), and define

\[
\Delta=\sum_jp_j^3-b^2
=\sum_je_j^2(p_j+2b)\ge\frac2k\sum_je_j^2.
\tag{13}
\]

The elementary bound

\[
\begin{aligned}
\sum_jp_j^5
&\le2b^2\sum_jp_j^3+2\sum_jp_j^3e_j^2\\
&\le2b^2(\Delta+b^2)+2\Delta
\le4\Delta+2b^4
\end{aligned}
\tag{14}
\]

uses \(p_j^3\le p_j\) and \(\sum_jp_je_j^2\le\Delta\). Combining (10)--(12) and (14) yields

\[
\frac{a^2}{6}\Delta
\le\varepsilon\ln2+\frac{a^4}{2N^2}
+a^4\left(\sum_jp_j^5+b^4\right)
\le\varepsilon+\frac{a^4}{2N^2}+4a^4\Delta+3a^4b^4.
\]

Since \(a^2\le1/100<1/48\), absorption gives

\[
\boxed{\quad
\Delta\le\frac{12\varepsilon}{a^2}
+\frac{6a^2}{N^2}+\frac{36a^2}{k^4}.
\quad}
\tag{15}
\]

For actual cut mass coordinates \(\alpha_j=\sum_{i\le j}p_i\), define
\(D_k(P)=\sum_{j=1}^{k-1}|\alpha_j-j/k|\). Cauchy--Schwarz and (13) give

\[
D_k(P)\le k^{3/2}\left(\sum_je_j^2\right)^{1/2}
\le\frac{k^2\sqrt\Delta}{\sqrt2}
<3\frac{k^2\sqrt\varepsilon}{a}+2\frac{ak^2}{N}+5a.
\tag{16}
\]

For the parameters (1), \(k\le T\) and \(T!\ge6\), so

\[
D_k(P)<\frac3{1000}+\frac1{3000}+\frac5{1000}
=\frac1{120}<\frac1{100}.
\tag{17}
\]

Thus (17) controls every qualifying output, including every qualifying free initial P_2. It does not select a preferred approximate optimizer or impose exact output quality.

## 5. Every physical history pays the transport obligation

The retained R13 grid calculation, reproduced here, is

\[
\sum_{j=1}^{k-1}\min_{1\le l\le k}
\left|\frac jk-\frac l{k+1}\right|
=\frac{\lfloor k^2/4\rfloor}{k(k+1)}\ge\frac16.
\tag{18}
\]

The nearest target indices are j and j+1; summing their distances gives the displayed triangular sum. Its final inequality follows directly for even k and for odd k at least 3.

For any qualifying capacity-k and capacity-(k+1) outputs P,Q, and any injection pi from old cut indices into the new cut indices, (17)--(18) imply

\[
\sum_{j=1}^{k-1}|\alpha_j-\beta_{\pi(j)}|
\ge\frac16-D_k(P)-D_{k+1}(Q)
>\frac16-\frac1{50}>\frac18,
\qquad 2\le k<T.
\tag{19}
\]

Each target error is subtracted at most once because pi is injective. An actual legal stage supplies just such an injection through the surviving permanent tokens. An E from atom gap b to gap d costs precisely \(|b-d|/N\), which is that token's mass-coordinate displacement. Summing its chronological moves bounds its endpoint displacement from below. Distinct old tokens have disjoint E events. Hence the actual stage cost is greater than 1/8.

The T minus 2 completed stage intervals are disjoint portions of the same complete history. All other costs are nonnegative, so they sum to (2). Preparatory moves, E before or after S, repeated crossings, returns, and rollbacks are included. The new token's movements may be omitted from this lower certificate, but remain charged in actual M. No action-count bound, transient risk cap, token replacement, or free reset has been introduced.

## 6. Nonemptiness and the complete physical requirements

For completeness, the accepted R13 existence argument applies to this strictly ordered finite source. A fixed-report Bernoulli cross entropy is affine in the posterior, with slope decreasing in its report. Assigning each atom to a minimizing report can therefore be done in report order; omitting empty reports and refitting gives a contiguous optimum for original U_k. Strict concavity makes splitting any nontrivial interval strictly beneficial, so an optimum has exactly k cells for k less than N. This preserves the original unrestricted at-most-k benchmark.

Choose an exact optimum for the single free P_2 and at every subsequent capacity through N minus 1. Map the ordered current token list to any ordered subset of the next target list. Move right-going tokens from right to left and then left-going tokens from left to right. A target remains strictly between its current neighbors: a potentially obstructing neighbor in the same direction has already moved, and a neighbor moving the opposite direction starts beyond its larger or smaller ordered target. Each nontrivial move is one actual adjacent E with the same permanent token. Then add the unique unmatched target cut by exactly one S. There are finitely many moves at each of finitely many stages, all atom gaps are actual gaps, and no token is deleted.

E is performed before S in this existence witness, with q equal to K minus 1 complete cells. The one-buffer resident sequence is
\(q,q+1,q+1,q,q-1,q,q\); the final S reaches K. Thus W is at most K, within the allowed K plus 1. This witness proves nonemptiness and does not constrain the histories covered by the lower bound.

For every E its report records the actual values

\[
R(P),\quad R(P^-)=R(P)-r(A)-r(B)+r(A\cup B),\quad
R(P')=R(P)-r(A)-r(B)+r(A')+r(B').
\]

Buffer creation serves P; the merged route, release of old cells, and preparation serve the true merged state P-minus; resplitting commits P-prime. Initial P_2 uses U_2. Each later stage entry and every buffered, merged, resplit, split, and output state uses original new-stage U_K, even when the temporary cell count is lower. All outputs close transactions. No extra transient ceiling is required or claimed.

## 7. Development, failures, and resource accounting

1. The original R13 uniform-posterior remainder leaves an additive a-squared error in the cube deficit. Retuning it remains only the old one-eighth-power certificate and was not counted as new.
2. A first new observation used exact Jensen gaps to improve that defect to order a-squared divided by k-squared. It suggested a one-sixth-power result, still insufficient.
3. A sharper uniform-posterior kernel comparison suggested a one-fifth-power result. Its residual curvature perturbation has an unavoidable cumulative grid drift of order a-squared times k in that comparison. This intermediate calculation was not used as a theorem in the present proof.
4. The final source (1) eliminates that varying leading curvature exactly. The new finite estimates (4), (10), and (15) replace the earlier width-shrinking routes. No unproved high-resolution quantization formula is used.
5. Replication and multiscale ideas did not supply a valid family with divergent infimum M times square root epsilon. No claim that those routes are impossible is made. A heuristic about adjacent exact interlacing was identified as an already accepted R4/R6 tool, not a new result, and is not needed for the lower certificate.
6. The stability-plus-adjacent-grid argument here only supplies one-quarter power. For fixed a, the allowance in (16) includes k-squared times square root epsilon. Therefore this proof does not maintain constant cut error through capacities proportional to inverse square root epsilon. It must not be relabeled as the requested negative endpoint.

Scientific numerical risk evaluations, enumeration, scans, sampling, simulation, training, external search, installation, paid work, and uploads were all zero. The source is specified symbolically for all integer T. The continuous integral and Taylor estimates are analytic devices, not a numerical experiment or a replacement source used in the physical history.

Source reading, prefix statistics, exact optimum selection for nonemptiness, comparisons and precision, rejected proposals, matching and routing, refitting, real risk reports, permanent-token records, route writes, logs, and storage remain separate from M, J, and W. No efficient algorithm or neural training benefit is asserted. This is the first stable write of this author file; preserve its actual bytes before any later edit.
