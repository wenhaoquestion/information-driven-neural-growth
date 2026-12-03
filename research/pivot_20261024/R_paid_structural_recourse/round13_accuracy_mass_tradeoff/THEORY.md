# R13: no logarithmic accuracy bound for full-path moved mass

P09-R13-ACCURACY-MASS-TRADEOFF. Pure analytic result. The five frozen inputs define the question; QUALITY_ADDENDUM changes only the committed-output factor to \(1+\varepsilon\), including the one free \(P_2\). All logarithms are natural.

## 1. Complete negative theorem

For every integer \(T\ge3\), define the finite source
\[
 N=200T^2,\quad m_i=\frac1N,\quad
 a=\frac1{100T^2},\quad \varepsilon=a^4=\frac1{10^8T^8},
 \qquad
 x_i=\frac12+\frac aN\left(i-\frac{N+1}{2}\right).
 \tag{1}
\]
The masses are strictly positive and sum to one, \(N\ge5\), \(T<N-1\), and the posteriors are strictly increasing interior points. Also \(0<\varepsilon\le1/2\). Keep the original TOTAL risks
\[
r(A)=m_Ah(\bar x_A),\quad R(P)=\sum_{A\in P}r(A),\quad
H_0=\sum_i m_i h(x_i)>0.
\]
In particular, \(U_k\) is the original optimum over all deterministic at-most-\(k\) partitions, including noncontinuous ones.

**Theorem.** The frozen full physical class \(\mathcal F_{1+\varepsilon}(\mu_T)\) is nonempty. Every history in that class satisfies
\[
 M(\sigma)>\frac{T-2}{8},\qquad
 \inf_{\sigma\in\mathcal F_{1+\varepsilon}(\mu_T)}M(\sigma)
 \ge\frac{T-2}{8}.
 \tag{2}
\]
Consequently
\[
 \boxed{\quad
 \frac{\inf_{\sigma\in\mathcal F_{1+\varepsilon}(\mu_T)}M(\sigma)}
      {\ln(2/\varepsilon)}
 \ge
 \frac{T-2}{8[\ln(2\cdot10^8)+8\ln T]}
 \longrightarrow\infty.\quad}
 \tag{3}
\]
There is therefore no absolute constant \(C\) in the requested guarantee, already on the uniform-mass subdomain. The lower certificate is of order \(\varepsilon^{-1/8}\) along this family; no sharp exponent or matching upper bound is claimed.

The proof controls every qualified output at capacities \(2,\ldots,T\), including every qualified free initial state. It does not demand exact optimization, unique outputs, selected tie-breaking, or a preferred path. All later capacities remain part of the same complete history.

## 2. Exact finite Shannon expansion

For \(|t|\le1/20\), define
\[
 h(1/2+t)=\ln2-2t^2-\rho(t).
\]
The signed remainder is
\[
 \rho(t)=\int_0^{|t|}(|t|-s)\frac{16s^2}{1-4s^2}\,ds,
 \qquad 0\le\rho(t)\le\frac{400}{297}t^4\le2t^4.
 \tag{4}
\]
Indeed its second derivative is \(16t^2/(1-4t^2)\), and its value and first derivative vanish at zero. This recalls the accepted R11 finite entropy tool and includes its proof, rather than replacing Shannon risk by a quadratic objective.

Let \(P\) be any continuous exactly-\(k\)-cell partition. Its cell lengths are positive integers \(n_j\), its cell masses are \(p_j=n_j/N\), and its centered index means are
\[
 c_j=\frac1{n_j}\sum_{i\text{ in cell }j}\left(i-\frac{N+1}{2}\right).
\]
All cell posterior deviations satisfy \(|ac_j/N|\le a/2<1/20\). The within-interval second moments give
\[
 \sum_jn_jc_j^2
 =\frac{N(N^2-1)}{12}
   -\sum_j\frac{n_j(n_j^2-1)}{12}
 =\frac{N^3-\sum_jn_j^3}{12}.
\]
Substitution in (4) yields the exact finite representation
\[
 \boxed{\quad
 R(P)=\ln2-\frac{a^2}{6}+\frac{a^2}{6}\sum_jp_j^3-\mathcal E(P),
 \qquad
 0\le\mathcal E(P)=\sum_jp_j\rho(ac_j/N)\le\frac{a^4}{8}.
 \quad}
 \tag{5}
\]
The internal entropy and the \(\ln2\) baseline remain in every actual risk and denominator.

## 3. Stability of every approximate output

For each \(2\le k\le T\), choose an offline balanced interval comparator \(B_k\) whose cell lengths are \(\lfloor N/k\rfloor\) or \(\lceil N/k\rceil\). Write its masses as \(1/k+v_j\). Then \(\sum_jv_j=0\), \(|v_j|\le1/N\), and
\[
 \sum_j(1/k+v_j)^3
 =\frac1{k^2}+\frac3k\sum_jv_j^2+\sum_jv_j^3
 \le\frac1{k^2}+\frac3{N^2}+\frac{k}{N^3}
 \le\frac1{k^2}+\frac4{N^2}.
 \tag{6}
\]
No divisibility or optimality of this comparator is needed.

Consider any actual output \(P\) satisfying \(R(P)\le(1+\varepsilon)U_k\). Feasibility for the original unrestricted optimum gives \(U_k\le R(B_k)\le\ln2\). Thus
\[
 R(P)\le R(B_k)+\varepsilon\ln2.
\]
Using (5), \(\mathcal E(B_k)\ge0\), \(\mathcal E(P)\le a^4/8\), and (6), we obtain
\[
 \Delta_k(P):=\sum_jp_j^3-\frac1{k^2}
 \le\frac4{N^2}+\frac{6\varepsilon\ln2}{a^2}+\frac34a^2
 <8a^2,
 \tag{7}
\]
because \(4/N^2=a^2\), \(\varepsilon=a^4\), and \(\ln2<1\).

Let \(e_j=p_j-1/k\). Since \(\sum_je_j=0\),
\[
 \Delta_k(P)=\sum_j(p_j-1/k)^2(p_j+2/k)
 \ge\frac2k\sum_je_j^2.
 \tag{8}
\]
If \(\alpha_j=\sum_{i\le j}p_i\) denotes the mass coordinate of actual cut \(j\), Cauchy--Schwarz gives
\[
 \begin{aligned}
 D_k(P)&:=\sum_{j=1}^{k-1}|\alpha_j-j/k|\\
 &\le k^{3/2}\Big(\sum_je_j^2\Big)^{1/2}
 \le k^2\sqrt{\Delta_k(P)/2}
 <2k^2a\le\frac1{50}.
 \end{aligned}
 \tag{9}
\]
Thus every qualified output is close in total cut displacement to the ideal equal-mass grid \(G_k=\{j/k:1\le j<k\}\). These grid points are comparison coordinates and need not be legal atom gaps. No free physical rounding or replacement is used. The original noncontinuous benchmark only made the qualifying-output condition stronger; it was never redefined.

## 4. A robust transport obligation between adjacent capacities

The nearest points in \(G_{k+1}\) to \(j/k\) are \(j/(k+1)\) and \((j+1)/(k+1)\). Consequently
\[
 \sum_{j=1}^{k-1}\min_{1\le l\le k}
       \left|\frac jk-\frac l{k+1}\right|
 =\frac{\sum_{j=1}^{k-1}\min(j,k-j)}{k(k+1)}
 =\frac{\lfloor k^2/4\rfloor}{k(k+1)}
 \ge\frac16,\qquad k\ge2.
 \tag{10}
\]
The sum follows by even/odd triangular sums. For even \(k\), the last inequality reduces to \(k(k-2)\ge0\); for odd \(k\ge3\), to \((k-3)(k+1)\ge0\). Both target candidates are interior cuts, not endpoints.

Let \(P,Q\) be any qualifying actual outputs at capacities \(k,k+1\), \(2\le k<T\), with cut coordinates \(\alpha_j,\beta_l\). For any injection \(\pi\) of the \(k-1\) old cuts into the \(k\) target cuts, the triangle inequality and (9)--(10) imply
\[
 \begin{aligned}
 \sum_{j=1}^{k-1}|\alpha_j-\beta_{\pi(j)}|
 &\ge\sum_{j=1}^{k-1}
       \left|\frac jk-\frac{\pi(j)}{k+1}\right|
       -D_k(P)-D_{k+1}(Q)\\
 &\ge\frac16-D_k(P)-D_{k+1}(Q)
 >\frac16-\frac1{25}
 =\frac{19}{150}>\frac18.
 \end{aligned}
 \tag{11}
\]
Injectivity means that the selected target perturbations form a subset of the total target error. Each target error is subtracted at most once. The argument even allows arbitrary injections; legal identities provide an order-preserving one.

## 5. From endpoint transport to every actual full history

Fix any \(\sigma\in\mathcal F_{1+\varepsilon}(\mu_T)\). During the chronological interval from the committed capacity-\(k\) output to the committed capacity-\((k+1)\) output, each of the \(k-1\) old tokens survives and ends at a distinct target site. This supplies the injection in (11).

An actual E moving a token from original gap \(b\) to \(d\) costs
\[
 \sum_{\min(b,d)<i\le\max(b,d)}m_i=\frac{|b-d|}{N},
\]
which is its mass-coordinate displacement. The sum of every such fee along one token's trajectory is at least its endpoint displacement. Different old tokens have disjoint E events. Therefore the interval's actual mass cost \(M_k\) satisfies
\[
 M_k\ge\sum_{j=1}^{k-1}|\alpha_j-\beta_{\pi(j)}|>\frac18.
 \tag{12}
\]
All reversals, repeated crossing, returns, preparatory moves and rollbacks are charged. Movements of the newly born token may be omitted from this lower certificate, but not from the actual cost. The proof does not restrict whether E occurs before or after S.

The \(T-2\) consecutive intervals \(2\to3,\ldots,T-1\to T\) are disjoint segments of the same actual history. Every committed output closes its transactions. Hence no E fee is double-counted across intervals, and all remaining fees are nonnegative. Summing (12) proves the pointwise strict bound (2); taking an infimum gives the stated non-strict bound. Equation (3) follows since \(T/\ln T\to\infty\).

This proves the negative endpoint over all allowed free initial choices, all qualified output sequences, and all legal full histories. It is independent of J and does not narrow the allowed \(W\le K+1\) class or impose a transient quality ceiling.

## 6. Nonempty complete class and the original physical rules

The following recalled interval-optimum argument supplies an exact output for every original \(U_k\). Select any original optimum and its cell-mean reports \(q\). Fixed-report cross-entropy
\[
 \ell(x,q)=-\ln(1-q)+x\ln\frac{1-q}{q}
\]
is affine in \(x\), with slope decreasing in \(q\). Its pointwise minimum can be assigned in nondecreasing report order along the ordered atoms. Merge duplicate reports, resolve ties in order, omit empty reports, and refit means. The resulting interval partition has at most \(k\) cells and risk at most \(U_k\), hence equal to it. If it had fewer than \(k\), an interval with two distinct posteriors could be split with strictly smaller TOTAL risk by strict concavity. This contradicts optimality for \(k\le N-1\). Therefore an exactly-\(k\) interval optimum exists.

Choose one such exact \(P_2\) once, then an exact interval target at every next capacity. Any ordered current token list can be moved to an order-preserving subset of the next target list: move right-going tokens from right to left, then left-going tokens from left to right. Every target remains strictly between its current neighbors. For example, a right-going token's right neighbor either has already moved right to a larger target, remains stationary at a larger target, or moves left toward a larger target from an even larger current position. Its left neighbor cannot obstruct a rightward move. The symmetric argument applies in the left-going pass. Thus each nontrivial move is a genuine adjacent merge/re-split E with the same permanent token. Add the one unmatched target cut by S only after these moves. The attained output becomes the actual next state.

This constructs a finite exact-output path through every capacity \(2,\ldots,N-1\), and hence an actual member of \(\mathcal F_{1+\varepsilon}\). It uses one S per stage, exactly \(N-3\) in total, and no deletion, reset, copying or relabeling. This elementary nonemptiness argument requires no mass upper theorem. It agrees with the accepted R4/R6 exact-path constructions; no new R12 scope extension is needed for the negative proof.

In the nonempty witness E acts before S on \(q=K-1\) complete cells. Its resident sequence is
\[
 q,\ q+1,\ q+1,\ q,\ q-1,\ q,\ q.
\]
The last S reaches \(K\) cells, so this witness has \(W\le K\), inside the frozen \(W\le K+1\) class. The lower bound still covers every other legal schedule, including E after S.

For every E record the actual TOTAL values
\[
 R(P),\qquad
 R(P^-)=R(P)-r(A)-r(B)+r(A\cup B),\qquad
 R(P')=R(P)-r(A)-r(B)+r(A')+r(B').
 \tag{13}
\]
Buffer creation serves \(P\); merged-route commit, release of old cells and report preparation serve the real \(P^-\); re-split commits \(P'\). S serves its old state until refinement commits. Initial \(P_2\) uses original \(U_2\). Every later stage entry and every old, merged, buffered, refined and final state uses the original new-stage \(U_K>0\), even when its temporary cell count is lower. There is no additional transient-risk limit. All outputs close transactions.

## 7. Novelty, proof development and resource scope

The new content is the quantitative stability of every approximate coarse-capacity output, its robust injected-token transport bound, and their sum on one actual complete history. R11 supplies the signed Shannon remainder and interval representation, both reproduced above. Permanent-token total variation is a prior proof tool. Merely forcing exact R11 grids below a finite atom-scale gap would not prove (3), and is not used.

Two author routes independently produced the same coarse-grid obstruction. AUTHOR_ACCURACY_LOWER gives a factorial divisibility version \(N=T!\). AUTHOR_LOG_UPPER gives the polynomial-size balanced-comparator version used here. Its conservative displayed bound \((T-2)/10\) is strengthened in (11)--(12) by the already proved rational inequality \(19/150>1/8\); no changed construction is required.

AUTHOR_PRECISION_GEOMETRY records supplementary upper-route development. Those candidates are not dependencies or additional accepted endpoints of this theorem. R12's fixed-factor mass theorem and the dispatch's direct \(O(\varepsilon^{-2})\) baseline remain compatible with this negative logarithmic result. General linear J remains refuted in its established domain; no J conclusion, efficient algorithm, or neural-network benefit is asserted here.

Scientific numerical evaluations, candidate enumeration, scans, simulations, training, external search, installations, paid work and uploads are zero. Symbolic arguments cover every integer \(T\), without running even a sample source. Administrative byte/hash validation is not scientific numerical experimentation. Source access, prefix statistics, exact optimum and target selection for the existence witness, precision, rejected proposals, route writes, refitting, reports, token records, logs and storage remain separate from M/J/W. Actual first-write author bytes and all formal-review baseline bytes are preserved before any respective revision.

