# R14: inverse-square-root accuracy remains open; new quantitative bounds and reductions

P09-R14-INVERSE-SQRT-ACCURACY-MASS. **Strict partial result; the frozen endpoint is unresolved.** This manuscript and the four bound R14 author appendices form the scientific review package. Every new result below is within the sole R14 formal review scope. None of R13's expressly uncertified precision upper/scalar claims is invoked.

## 1. Exact scope and proved results

Keep the five frozen inputs, arbitrary \(N\ge5\), positive masses summing to one, strictly increasing interior binary posteriors, and \(0<\varepsilon\le1/2\). The original TOTAL risk is \(r(A)=m_Ah(\bar x_A)\), and \(U_k\) is the minimum over all original deterministic at-most-\(k\) partitions, including noncontinuous ones. \(H_0=\sum_i m_i h(x_i)>0\) is retained. Physical outputs are nonempty continuous cells, with one freely chosen qualified \(P_2\), permanent tokens, one S per stage, real E, repeated fees, \(W\le K+1\), and original new-stage denominators for all service states.

The following statements are proved.

**A. Global constructive upper bound.** Every frozen source and accuracy has one attained finite full history with
\[
 \boxed{M<21/\varepsilon,\qquad S=N-3,\qquad W\le K.}
 \tag{1}
\]
All outputs meet \((1+\varepsilon)U_k\). This improves the direct \(O(\varepsilon^{-2})\) baseline but is not the requested square-root bound.

**B. New all-history lower family.** For every integer \(T\ge3\), put
\[
 a=10^{-3},\quad N=T^2T!,\quad m_i=1/N,\quad
 t_i=\frac{i-(N+1)/2}{N},\quad
 x_i=\frac{1+\sin(2at_i)}2,\quad
 \varepsilon=10^{-12}T^{-4}.
 \tag{2}
\]
The full allowed class is nonempty, and every qualified complete history satisfies
\[
 M(\sigma)>(T-2)/8.
 \tag{3}
\]
Thus for \(T\ge4\),
\[
 \inf_{\sigma\in\mathcal F_{1+\varepsilon}}M(\sigma)
 \ge \varepsilon^{-1/4}/16000.
 \tag{4}
\]
This uses fixed posterior amplitude and a new constant-curvature construction, not R13 width retuning. It does not show that the actual infimum times \(\sqrt\varepsilon\) diverges.

**C. Terminal capacity can be misleading.** There are explicit \(N=T\) sources with \(\varepsilon=1/T\), \(T\ge64\), whose first near-intrinsic optimum has capacity
\[
 T/32<Q_\varepsilon\le T-1,\qquad
 U_{Q_\varepsilon}\le(1+\varepsilon)H_0,
 \tag{5}
\]
yet the same source has one complete exact-output path with
\[
 M<1/(e^8-1)<1.
 \tag{6}
\]
Hence a universal \(O(\varepsilon^{-1/2})\) terminal-cell-count theorem is false, but (5) is not a movement counterexample.

**D. Static-to-path reduction.** A terminal exact optimum can be selected first and connected to a compatible exact prefix. The resulting cost is bounded by its cut potential. This removes an endpoint-selection difficulty; a precise remaining static entropy inequality is stated in Section 5 and is **unproved**.

Neither an absolute \(C\varepsilon^{-1/2}\) construction nor a family with \(\inf M\sqrt\varepsilon\to\infty\) is established. The exponents in the frozen question have not been changed.

## 2. Proof of the global \(21/\varepsilon\) bound

AUTHOR_GLOBAL_UPPER.md is the full proof appendix for this section, including every terminal branch and each elementary estimate. The main argument is recorded here.

### 2.1 A relative Jensen bound in an entropy coordinate

For posteriors in \([u,v]\subset(0,1/2]\) satisfying
\[
 \sqrt{\log(1/u)}-\sqrt{\log(1/v)}\le\delta\le1/2,
\]
their Jensen gap obeys
\[
 G(A)=r(A)-H(A)\le18\delta^2 H(A).
 \tag{7}
\]
To verify this for arbitrary weights, normalize within \(A\), let \(X\) have mean \(\bar x\), set \(t=\log(1/v)\ge\log2\ge1/2\), and \(\Delta=\log(v/u)\). Then \(H(A)/m(A)\ge\bar x t\), and
\(\Delta\le2\delta\sqrt t+\delta^2\le3\delta\sqrt t\).

If \(\Delta\le1\), the exact Bernoulli divergence identity, \(\log z\le z-1\), and the variance bound \(\operatorname{Var}X\le(v-u)^2/4\) give
\[
 \frac{G(A)}{H(A)}
 \le\frac{(e^\Delta-1)^2}{2t}
 \le\frac{2\Delta^2}{t}\le18\delta^2.
\]
Here \(e^\Delta-1\le(e-1)\Delta<2\Delta\). If \(\Delta\ge1\), \(h(\bar x)\le\bar x[\log(1/\bar x)+1]\) gives
\(G/H\le2\Delta/t\). Since \(\sqrt t\ge(1-\delta^2)/(2\delta)\ge3/(8\delta)\), this is at most \(16\delta^2\). Reflection proves the right-half version. This is an actual entropy inequality, without uniform-mass assumptions.

### 2.2 Fixed endpoint restrictions and a terminal comparison

Choose the maximal left prefix \(A\) inside \(x\le1/2\), and the maximal right suffix \(B\) inside \(x>1/2\), each with gap at most \(\varepsilon H_0/4\). Empty posterior halves are allowed. Write \(C\) for the remaining core, \(\beta=m(C)\), and \(G_*=G(A)+G(B)\le\varepsilon H_0/2\).

The endpoint estimate \(G(D)\le m(D)z\le z\) when \(x_i\le z\le1/2\) follows from
\[
 H(D)\ge m(D)(\bar x_D/z)h(z),\qquad
 \bar x_D[1+\log(z/\bar x_D)]\le z.
\]
Consequently, for \(L=\log((\log2)/H_0)\),
\[
 \beta L\le8/\varepsilon+2/e<8/\varepsilon+1.
 \tag{8}
\]
Indeed a first excluded left posterior \(z\) has \(z>\varepsilon H_0/4\), while
\(H_0\ge\beta_L z\log(1/z)\) and \(H_0\ge\beta_Lz\log2\). Thus
\(\beta_LL<4/\varepsilon+\beta_L\log(1/\beta_L)\); reflect and sum. Zero side mass contributes zero.

Compress only the two endpoint tails to their actual means, retaining every core atom. This defines one fixed alphabet of \(q\) positive, strictly ordered macroatoms, with singleton risk \(H_c=H_0+G_*\). For every relevant original capacity,
\[
 U_k\le V_k\le U_k+G_*\le(1+\varepsilon/2)U_k.
 \tag{9}
\]
This arbitrary-weight comparison is proved here, rather than treating the old uniform certification as a new theorem. An original optimum has an exact interval representative by fixed-report affine binary loss, ordered assignment and refitting; strict concavity ensures exactly \(k\) cells. If it cuts inside a tail, overlay that tail's single outer interface and remove its internal cuts. At most one cut is added while at least one is removed; the risk increases by at most that tail's gap. Repeating for both endpoint tails proves (9). These are offline comparisons, not free physical merges.

For \(\beta>0\), define
\[
 \Lambda=\log\frac4{\varepsilon H_0}
 =L+\log\frac4{\varepsilon\log2},\qquad \delta=\sqrt\varepsilon/6.
\]
Every core atom has \(x>\varepsilon H_0/4\) on the left, or \(1-x>\varepsilon H_0/4\) on the right. Partition each side of the core into occupied consecutive bins of width \(\delta\) in its reflected square-root-log coordinate. With the at most two tails this yields an offline partition \(Q_*\) with
\[
 k_*\le q,\qquad k_*\le4+12\sqrt{\Lambda/\varepsilon},\qquad
 R(Q_*)\le H_0+G_*+(\varepsilon/2)H(C)\le(1+\varepsilon)H_0.
 \tag{10}
\]
Interior bins are terminal comparison objects only. No capacity-preserving interior-bin compression is asserted.

### 2.3 One actual complete path and its cost

For \(q\ge5\), choose one exact compressed \(V_2\) state once, and follow consecutive exact compressed outputs through
\[
 r=\min\{\max(2,k_*),q-1,N-1\}.
\]
Accepted R6 supplies an exact next target from each fixed actual exact current state, with minimum ordered-injection cost at most
\((1-w_1-w_q)/2\le\beta/2\). Execute true E moves in legal order and the unique S; retain the actual target as the next state. All these outputs satisfy (9).

If \(\max(2,k_*)\le q-1\), the attained exact state there has risk at most \(R(Q_*)\); all remaining original capacities are obtained by ordinary S, preserving risk at most \((1+\varepsilon)H_0\le(1+\varepsilon)U_k\). If \(k_*=q\le N-1\), follow exact outputs only through \(q-1\), then one S adds the sole missing compressed cut and reaches risk \(H_c\), after which use original S only. If \(k_*=q=N\), simply stop at the required exact output \(N-1\); no capacity-\(N\) output is introduced. If \(\beta=0\), then \(q\le2\).

For \(q=1,2\), choose a suitable original two-cell refinement and use S only. For \(q=3\), start at exact \(V_2\), add the missing compressed cut, then refine. For \(q=4\), exact \(V_2\) reaches exact \(V_3\) with at most one E to a nearest target and one S, at cost at most one; add the last compressed cut and refine. R6 is not used outside its source-size domain.

The same path has
\[
 M\le2\beta+6\beta\sqrt{\Lambda/\varepsilon}
 \tag{11}
\]
in the large-\(q\) branch. By (8), \(\beta\le1\), and \(\log2\ge1/2\),
\[
 \beta^2\Lambda
 \le\beta L+\log(8/\varepsilon)
 <\frac{21}{2\varepsilon}.
\]
The last step uses \(1\le1/(2\varepsilon)\) and
\(\varepsilon\log(8/\varepsilon)\le\frac12\log16=2\log2<2\).
Since \(\sqrt{21/2}<10/3\), (11) gives
\(M<2+20/\varepsilon\le21/\varepsilon\).
Small \(q\) costs at most one. This proves (1) with all capacities and repeated movements accounted for. It uses a terminal entropy comparison, not a risk-drop clock.

## 3. Proof of the new quarter-power lower family

AUTHOR_LOWER_GEOMETRY.md gives every derivative estimate and finite-source comparison. All of its lower-bound claims are included in this round's formal scope.

Let \(x(t)=(1+\sin(2at))/2\) on \([-1/2,1/2]\). Exactly
\[
 -h''(x(t))x'(t)^2=4a^2.
 \tag{12}
\]
For any interval of length \(p\), its continuous Jensen gap satisfies, for \(0<a\le1/10\),
\[
 \left|p h(\bar x)-\int h(x(t))\,dt-\frac{a^2p^3}{6}\right|
 \le a^4p^5.
 \tag{13}
\]
This is a finite Taylor estimate. On the relevant range,
\[
 |h'|\le3a,\ |h''|\le5,\ |h'''|\le20a,\ |h''''|\le64,
\]
\[
 |x'|\le a,\ |x''|\le2a^3,\ |x'''|\le4a^3,\ |x''''|\le8a^5.
\]
The fourth chain derivative of \(h\circ x\) is bounded by
\(144a^4+324a^6<150a^4\). Symmetric midpoint Taylor expansion cancels the odd terms; the cubic coefficient is exactly (12) divided by 24. The remaining terms are bounded by
\[
 a^6p^5/80+5a^6p^5/288+150a^4p^5/1920\le a^4p^5,
\]
proving (13).

For the finite midpoint atoms (2), every actual interval partition \(P\) has
\[
 |R_N(P)-R_c(P)|\le a^4/(4N^2),
 \tag{14}
\]
because each cell's discrete and integral means differ by at most \(a^3/(12N^2)\), and \(|h'|\le3a\). The integral is only an analytic comparison; the actual risk and original denominator are always those of the finite atoms.

For \(2\le k\le T\), an equal-mass \(k\)-grid \(B_k\) is feasible since \(k\mid N\). Any qualified output \(P\) satisfies
\(R_N(P)\le R_N(B_k)+\varepsilon\log2\), solely because \(U_k\le R_N(B_k)\).
Writing \(b=1/k\), \(e_j=p_j-b\), and
\[
 \Delta=\sum_jp_j^3-b^2=\sum_je_j^2(p_j+2b)\ge(2/k)\sum_je_j^2,
\]
one has \(\sum p_j^5\le4\Delta+2b^4\). Equations (13)--(14), including their remainder signs, imply
\[
 \frac{a^2}{6}\Delta
 \le\varepsilon+\frac{a^4}{2N^2}+4a^4\Delta+3a^4/k^4.
\]
Since \(a^2<1/48\), absorption gives
\[
 \Delta\le12\varepsilon/a^2+6a^2/N^2+36a^2/k^4.
 \tag{15}
\]
Thus the total cut displacement from the ideal \(k\)-grid obeys
\[
 D_k(P)\le k^2\sqrt{\Delta/2}
 <3k^2\sqrt\varepsilon/a+2ak^2/N+5a
 \le1/120<1/100
 \tag{16}
\]
for (2). This applies to every qualified output, including every free \(P_2\).

For any injection of the old ideal cuts into the next ideal grid,
\[
 \sum_{j<k}\left|\frac jk-\frac{\pi(j)}{k+1}\right|
 \ge\frac{\lfloor k^2/4\rfloor}{k(k+1)}\ge1/6.
\]
Perturb both endpoint grids by (16). The target errors are subtracted only once because the assignment is injective, giving actual endpoint transport
\[
 \sum_{j<k}|\alpha_j-\beta_{\pi(j)}|
 >1/6-1/50>1/8.
\]
Every physical stage supplies such an injection through surviving permanent identities. Each token's sum of actual E fees is at least its endpoint displacement; distinct tokens have disjoint E events. Summing the \(T-2\) disjoint chronological stages \(2\to3,\ldots,T-1\to T\) proves (3). Reversals, preparatory moves, new-token moves and all later fees cannot reduce this lower bound.

The full class is nonempty: choose exact interval optimizers of original \(U_k\) and connect each ordered current token list to an ordered subset of the next target list by right movers right-to-left and then left movers left-to-right, followed by the one S. Every target lies between the token's current neighbors, so this is a finite legal exact path through all capacities. No approximate history is restricted to that witness. The lower argument does not require exact-grid rigidity or a particular free initial choice.

## 4. A large terminal capacity with bounded actual mass

AUTHOR_ENTROPY_ADAPTATION.md proves the following for \(T\ge64\), \(L_0=8\):
\[
 Z=\sum_{j=1}^T e^{L_0j},\quad
 x_i=e^{-L_0(T+1-i)},\quad
 m_i=e^{L_0(T+1-i)}/Z,\quad \varepsilon=1/T.
 \tag{17}
\]
All data are finite, positive and strictly ordered. Each atom satisfies \(m_ix_i=1/Z\), and
\[
 \frac{L_0T(T+1)}{2Z}\le H_0\le\frac{L_0T(T+1)}{Z}.
\]
For any set \(A\) of \(n\ge2\) atoms with maximum exponent index \(q\), the elementary entropy sandwich \(x\log(1/x)\le h(x)\le x[\log(1/x)+1]\) gives
\[
 G(A)\ge Z^{-1}\{L_0[nq-\sum_{j\in A}j]-n(\log n+1)\}
 \ge \frac{L_0}{4Z}n(n-1).
\]
Here distinct integer indices imply \(nq-\sum j\ge n(n-1)/2\), and
\(\log n+1\le2(n-1)\) for \(n\ge2\); singleton gaps are zero. Therefore every partition into at most \(k\) cells, even noncontinuous, has
\[
 R(P)-H_0\ge\frac{L_0}{4Z}(T^2/k-T),
 \qquad
 (U_k-H_0)/H_0\ge1/(16k)\quad(k\le T/2).
 \tag{18}
\]
This forces \(Q_\varepsilon>T/32\). Grouping only exponent atoms 1 and 2 gives a continuous \(T-1\)-cell comparator with
\[
 (U_{T-1}-H_0)/H_0
 \le(8+4/L_0)/[T(T+1)]<1/T,
\]
so the first near-intrinsic capacity is in the required range and (5) holds. Defining the offline singleton value \(U_T=H_0\) in that argument creates no physical capacity-\(T\) output.

Accepted R10's fixed-pivot exact path with pivot \(p=T\) has
\[
 M\le\sum_{i<T}(i-1)m_i
 \le \frac{\sum_{j=0}^{T-1}jr^j}{\sum_{j=0}^{T-1}r^j}
 =\frac r{1-r}-\frac{Tr^T}{1-r^T}
 <\frac1{e^8-1},\qquad r=e^{-8}.
\]
It is one full exact-output history, with all later-born crossings included by token inventory, and obeys the same physical protocol. This proves (6). In particular its full-path infimum times \(\sqrt\varepsilon\) tends to zero. Large terminal capacity cannot be used as a negative mass certificate.

## 5. A chosen terminal optimum and its actual prefix

AUTHOR_REVERSE_REDUCTION.md contains the proof and all boundary cases.

Fix a larger exact interval optimum \(Q\in\mathcal O_{j+1}\), and choose an exact predecessor \(P\in\mathcal O_j\) with maximal common cuts. Accepted R4 no-nesting holds for every consecutive exact pair. Local count differences between common endpoints are \(-1,0,1\). A nonidentical zero-difference block can be replaced in \(P\) by \(Q\)'s restriction without changing count or cost, adding common cuts. A \(+1\) and a \(-1\) block can similarly be replaced together. Optimality in both directions forces zero cost change; both contradict maximality. Thus only one \(+1\) block remains, with strict alternation
\(b_1<a_1<\cdots<b_c<a_c<b_{c+1}\).

Consequently any desired exact terminal \(P_k\) may be selected first, then its compatible exact predecessors selected backwards. This is offline selection, not physical merging. For a pivot atom \(p\), execute the list forwards by sending old cuts below \(p\) to their left interlaced targets, and cuts at least \(p\) to their right targets, then adding the unique missing cut with S. Every token moves only away from the pivot.

Define
\[
 \phi_p(b)=
 \begin{cases}
 \sum_{b<i<p}m_i,&b<p,\\
 \sum_{p<i\le b}m_i,&b\ge p,
 \end{cases}
 \quad \Phi_p(P)=\sum_{b\in\operatorname{cuts}(P)}\phi_p(b),\quad
 A_k=\min_{P\in\mathcal O_k,\ p}\Phi_p(P).
\]
Every E increases its token potential by exactly its fee; each S contributes its birth potential. The executed prefix satisfies
\[
 M_{2\to k}
 =\Phi_p(P_k)-\Phi_p(P_2)-\sum_{\rm births}\phi_p(b_{\rm birth})
 \le\Phi_p(P_k).
 \tag{19}
\]
The terminal minimizer and pivot may therefore be chosen together before constructing the whole prefix, yielding \(M_{2\to k}\le A_k\).

If \(U_2\le(1+\varepsilon)H_0\), exact \(P_2\) followed by S only gives \(M=0\). Otherwise let
\[
 k_*=\max\{k\in\{2,\ldots,N-1\}:U_k>(1+\varepsilon)H_0\}.
\]
Use (19) up to an exact minimizer for \(A_{k_*}\). If \(k_*=N-1\), this is complete. Otherwise one accepted R6 adjacent transition from that actual state costs at most \(1/2\) and reaches an exact state of risk at most \((1+\varepsilon)H_0\); finish by S only. Thus, on one full actual path,
\[
 \boxed{M\le A_{k_*}+1/2.}
 \tag{20}
\]
No favorable prefixes from different histories are added.

A sufficient remaining static statement would be an absolute \(C_0\) with
\[
 A_k^2(U_k-H_0)\le C_0H_0.
 \tag{21}
\]
If true, (20) would prove the frozen bound with \(C=\sqrt{C_0}+1\). **Equation (21) has not been proved or refuted.** It is a precise open condition, not a premise of results (1)--(20). The older author note's concern about choosing a pivot after a forward path is resolved by reverse selection; the entropy estimate itself remains missing.

## 6. One physical model and resource accounting

All upper/existence witnesses perform E before S on \(q=K-1\) complete cells, with resident sequence
\[
 q,\ q+1,\ q+1,\ q,\ q-1,\ q,\ q,
\]
then one S reaches \(K\). Hence \(W\le K\), inside the frozen \(K+1\) allowance. All outputs close transactions. Exactly \(N-3\) S actions occur, and no token is deleted, copied, renamed or reset. The lower bound covers the entire allowed \(W\le K+1\) class, including E after S.

For every actual E report
\[
 R(P),\quad R(P^-)=R(P)-r(A)-r(B)+r(A\cup B),\quad
 R(P')=R(P)-r(A)-r(B)+r(A')+r(B').
\]
Buffer creation serves the old state; merged-route commit, old-cell releases and report preparation serve the true merged state; re-split commits the new state. S serves its old state until refinement commits. Every later stage entry and service state uses original new-stage \(U_K>0\), even with fewer temporarily serving cells; initial \(P_2\) uses \(U_2\). No additional transient quality ceiling is imposed, and J is not bounded.

Scientific numerical risk evaluations, enumeration, scans, sampling, simulation, training, external search, installation, payment and upload are all zero. Continuous integrals and finite Taylor estimates in Section 3 are analytic proof devices for a finite real source, not experiments. Administrative hashes and byte checks are separate.

Source access, prefixes, original and compressed optima, comparisons and precision, rejected candidates, matching/route selection, refitting, actual routing writes, risk reports, token records, logs and storage remain separate from M/J/W. These results do not establish an efficient optimizer or neural-network benefit. Actual first-write author bytes are preserved, and actual stable review bytes will be preserved before the one non-author formal review. No frozen input, prior delivery or global control is changed, and no successor is opened.

