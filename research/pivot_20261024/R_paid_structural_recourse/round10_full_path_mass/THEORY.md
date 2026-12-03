# R10: endpoint-rank amortization and an entropy barrier to weighted grid amplification

P09-R10-FULL-PATH-MASS · RESUME13_AFTER_PAUSE.

**Substantive partial result. The universal absolute bound on M_full remains unresolved.** This batch proves a new full-path weighted upper bound, a new all-approximate-output mass-concentration theorem and their constant-mass consequence, together with an all-target weighted lower certificate. It neither restores the linear-J guarantee refuted by R9 nor supplies a general mass-divergent family.

All claims use the frozen source, original unrestricted at-most-k TOTAL-entropy denominators, physical operations and complete path class. All work is analytic.

## 1. New complete-path weighted amortization

For every fixed atom p in {1,...,N}, define
\[
 F_p(m)=\sum_{i<p}(i-1)m_i+\sum_{i>p}(N-i)m_i,
 \qquad E_{\rm end}(m)=\sum_i\min\{i-1,N-i\}m_i.
\]

**Theorem 1.** For every legal source and each p there is an attained finite physical path sigma_p, with one free initial exact P2, such that
\[
 R(P_k)=U_k\quad(2\le k\le N-1),\qquad
 M(\sigma_p)\le F_p(m),\qquad
 J(\sigma_p)\le \left\lfloor (N-2)^2/4\right\rfloor,\quad S=N-3.
 \tag{1}
\]
Its resident count is W≤K, a property of this witness within the allowed W≤K+1 class. In particular,
\[
 \boxed{M_{\rm full}(\mu)\le\min_p F_p(m)\le E_{\rm end}(m).}
 \tag{2}
\]
Equation (2) is an actual same-path amortization, not a sum of favorable single-stage matchings. The right side can grow with N and is not a universal constant.

### Construction from the accepted compatibility theorem

We use only R4's already accepted adjacent-capacity geometry. For each actual exact current P_k, an exact Q in O_(k+1) maximizing its common cuts with P_k has one changed block. Its exclusive old and new sites strictly interlace:
\[
 b_1<a_1<b_2<a_2<\cdots<b_c<a_c<b_{c+1},
 \qquad c\le\min\{k-1,N-k-1\}.
 \tag{3}
\]
Outside the block every cut is common. For c=0 there is just a split.

Choose h so a_1,...,a_h<p and a_(h+1),...,a_c≥p. Keep common tokens fixed. Move old a_j to b_j for j≤h, and to b_(j+1) for j>h. The targets are distinct and leave precisely b_(h+1) unmatched. That unmatched site lies outside all closed old-token movement spans.

Execute left moves in increasing j, right moves in decreasing j, then the unique S at b_(h+1). Interlacing guarantees that every target is vacant and strictly between the moving token's current neighbors; each move is an actual adjacent merge/re-split E. No old token is replaced, crossed or relabeled. The final geometry is Q. Select Q from the actual committed output anew at each step, so this construction is inductive through one complete history.

A token initially or newly born below p always moves left or stays still; one at or above p always moves right or stays still. No token crosses atom p, and no token reverses direction.

### Inventory proof of the weighted bound

For i<p, let I_i and T_i count initial and final tokens at sites strictly below i; let B_i count all S births at sites strictly below i. Every crossing of atom i is leftward, so the exact inventory identity is
\[
 n_i=T_i-I_i-B_i\le i-1.
 \tag{4}
\]
For i>p, count sites at least i instead; every crossing is rightward, and
\[
 n_i=T_i^+-I_i^+-B_i^+\le N-i.
 \tag{5}
\]
Also n_p=0. These counts include every later-born token and every actual E, without dropping repeated crossings by different tokens. Summing m_i n_i proves (1). Summing the bound on c in (3) gives the finite J bound. Choose a central p to obtain F_p≤E_end, or minimize F_p over finitely many p and execute that whole path.

The compatibility geometry is prior science; the fixed-pivot execution and its global token-inventory amortization are the new contribution. They differ from choosing a cheap direction independently at every stage, which can reverse old tokens.

The mass author also supplies a stronger exact potential statement. Put phi_p(b)=sum_(b<i<p)m_i for b<p, and phi_p(b)=sum_(p<i≤b)m_i for b≥p. Every actual E increases this token potential by exactly its cost; each S contributes its birth potential separately. If c is the initial cut, g the one cut missing at final capacity N−1, and s_j the actual birth sites, then
\[
 M=F_p-\phi_p(g)-\phi_p(c)-\sum_j\phi_p(s_j).
\]
All deductions are nonnegative. This identity follows along the constructed history and does not assert that separately optimized initial, birth and final sites can be combined.

## 2. A mass barrier forced by uniqueness of every approximate output

Let A_k be all exact continuous k-cell partitions with R(P)≤2U_k, where U_k remains the original unrestricted optimum.

**Theorem 2.** Suppose at some k≥2, A_k={P}, and every cell of P contains between 2 and B atoms. Then
\[
 \boxed{E_{\rm end}(m)\le3B-1,\qquad M_{\rm full}(\mu)\le3B-1.}
 \tag{6}
\]
The second bound is realized by Theorem 1's complete exact-output physical path, including every capacity before and after k. In particular, a source with a unique admissible all-pair output B2 at capacity N/2 always has M_full≤5.

This is a restricted positive theorem. Uniqueness, the absence of singleton cells, and the bound B are hypotheses, not properties asserted for arbitrary sources.

### One-atom approximate escape and factorial mass concentration

The accepted interval-optimum fact provides an exact-k interval optimizer of the original U_k. Uniqueness therefore implies R(P)=U_k. Write its ordered cells as A_1,...,A_k, with mass w_j, mean q_j and
\[
 \alpha_j=r(A_j)/U_k>0,\qquad \sum_j\alpha_j=1.
\]
The means strictly increase.

If q_(j+1)≤1/2, move the last atom b of A_j into A_(j+1). The old donor remains nonempty. This is a distinct continuous k-cell partition P'. Since all other factor-two outputs are forbidden, R(P')−R(P)>U_k. On the other hand, concavity gives r(A_j\setminus{b})≤r(A_j)−m_b h(x_b). The recipient's new mean is below q_(j+1), so monotonicity of h on the left half gives
\[
 R(P')-R(P)
 \le m_b\bigl[h(q_{j+1})-h(x_b)\bigr]
 \le m_b h(q_{j+1}).
\]
Consequently
\[
 w_{j+1}<\alpha_{j+1}m_b\le\alpha_{j+1}w_j.
 \tag{7}
\]
This is an all-approximate-target barrier: if this inequality fails at such an exact output, the explicit one-atom move is another allowed factor-two output.

Reflecting the argument, if q_j≥1/2 then moving the first atom of A_(j+1) into A_j gives
\[
 w_j<\alpha_j w_{j+1}.
 \tag{8}
\]
The donor-size hypothesis is essential. No edge across the posterior midpoint is used.

For a left-half cell q_j≤1/2 with r=j−1≥1, chaining (7) and using arithmetic-geometric mean gives
\[
 w_j<w_1\prod_{t=2}^j\alpha_t\le w_1 r^{-r}.
 \tag{9}
\]
For a right-half cell q_j>1/2 with r=k−j≥1, (8) similarly gives w_j<w_k r^(-r).

Put s_j=min{j−1,k−j}. Each cell belongs to one of these two half-mean chains, and s_j is at most its distance r from the corresponding endpoint. Cells with r=0 contribute zero. Thus
\[
 \sum_j s_j w_j
 \le(w_1+w_k)\sum_{r\ge1}r^{1-r}\le2,
 \tag{10}
\]
because w_1+w_k≤1 and, for r≥2, r^(1−r)≤2^(1−r), whose tail sum is 1; the r=1 term is 1.

For an atom in A_j, bounded cell sizes imply
\[
 \min\{i-1,N-i\}\le B s_j+(B-1).
\]
Multiplying by m_i, summing and applying (10) proves E_end≤3B−1. This proves (6) without first-halving anchors, a J restriction, or a minimum-mass injection.

## 3. Weighted lower bounds over all approximate targets

Let z_b=Σ_(i≤b)m_i and C(P) be a cut set. For every capacity b define
\[
 D_b=\bigcup_{Q\in\mathcal A_b}C(Q),\qquad
 \mathfrak B_m(a,b)=
 \min_{P\in\mathcal A_a}\sum_{c\in C(P)}\min_{d\in D_b}|z_c-z_d|.
 \tag{11}
\]
These finite sets range over all admissible approximate outputs.

**Theorem 3.** For any increasing capacities a_0<...<a_q and every full legal history,
\[
 \boxed{M(\sigma)\ge\sum_{r=0}^{q-1}\mathfrak B_m(a_r,a_{r+1}).}
 \tag{12}
\]
Indeed, each actual token present at a_r survives to a_(r+1), where its site belongs to D_(a_(r+1)). Its accumulated actual travel is at least the mass-coordinate distance to that set. Distinct initial tokens have distinct E events; stages between successive committed outputs are disjoint. Births, prepositioning before an interval, reversals, repeated crossings and all S/E orders cannot evade the inequality. Independent minima only weaken a bound valid for every actual starting output.

This relaxes target injectivity and order, so it may be weak or zero; it is not an exact formula for optimal movement. If all allowed target sites avoid (u,v) and a current token lies at c inside it, its unavoidable charge is at least
\[
 \min\left\{\sum_{u<i\le c}m_i,\ \sum_{c<i\le v}m_i\right\}.
 \tag{13}
\]
Virtual endpoint sites 0,N may be included only to weaken an outer corridor bound. Overlapping atom ranges from different tokens are charged legitimately because different actual E events pay for them separately.

### Forced equal-size grids and the obstruction to making them heavy

Suppose N=L!, and A_(N/l)={B_l} for every 2≤l≤L, where B_l is the partition into consecutive l-atom cells. For c in C_l\C_(l−1), let u=(l−1)floor(c/(l−1)), v=u+l−1. Formula (13), summed over the disjoint actual intervals N/l through N/(l−1), gives
\[
 M(\sigma)\ge\mathcal W_L(m)
 :=\sum_{l=3}^L\sum_{c\in C_l\setminus C_{l-1}}
 \min\left\{\sum_{u<i\le c}m_i,\sum_{c<i\le v}m_i\right\}.
 \tag{14}
\]
For m_i≥rho/N,
\[
 \mathcal W_L(m)\ge
 \rho\sum_{l=3}^L\frac{\lfloor(l-1)^2/4\rfloor}{l(l-1)}
 \ge\rho(L-2)/6.
 \tag{15}
\]
For p=l−1 every nonzero residue among the starting cuts occurs N/[l(l−1)] times, and Σ_(r=1)^(p−1)min(r,p−r)=floor(p²/4)≥p(p+1)/6, proving the claim.

However the same hypotheses include unique B2. Theorem 2 then supplies an actual full path with M≤5. Therefore
\[
 \mathcal W_L(m)\le M_{\rm full}(\mu)\le5,\qquad
 \rho(L-2)\le30.
 \tag{16}
\]
In particular, a fixed positive comparable-mass fraction, or even rho_L L→infinity, cannot realize this simultaneous entropy rigidity as L grows. This closes that particular weighted-grid amplification route. It does not close all weighted lower-bound approaches or the general R10 question.

An independent prefix-count relaxation misses the corridor obligation altogether: here A_i=floor((i−1)/l), D_i=floor((i−1)/(l−1)) and s=N/[l(l−1)] satisfy 0≤D_i−A_i≤s. Hence max{A_i−D_i,D_i−A_i−s,0}=0 at every atom, even while (14) is positive. A named token's requirement to pay on one of two sides must be retained.

## 4. R9 has vanishing mass on the same paths that require large J

Keep the exact R9 source:
\[
 t=16N,\quad\Lambda_i=t^{N+1-i},\quad x_i=e^{-\Lambda_i},\quad
 \zeta_1=t^{-2N},\quad\zeta_i=t^{-(N+2-i)}\ (i\ge2),
 \quad w_i=\zeta_i e^{\Lambda_i},\quad m_i=w_i/\sum_jw_j.
\]
For 2≤i≤N−1,
\[
 w_i/w_1=t^{N-2+i}e^{t^{N+1-i}-t^N}
 \le t^{2N-3}e^{-(t-1)t^{N-1}}.
\]
Thus beta≤(N−2)t^(2N−3) exp[−(t−1)t^(N−1)]. The already accepted R4 full exact-output witness sigma_N gives the new source-specific control
\[
 0\le M_{\rm full}(\mu_N)\le M(\sigma_N)
 \le\frac{(N-3)(N-2)}2\,t^{2N-3}e^{-(t-1)t^{N-1}}
 \le e^{-(t-2)t^{N-1}}\longrightarrow0.
 \tag{17}
\]
For the last inequality, the polynomial prefactor is at most N²t^(2N), whose logarithm is at most 2N+2Nt≤t²≤t^(N−1) for N≥5.

For N=L!, R9 simultaneously forces this same sigma_N to satisfy
\[
 J(\sigma_N)\ge N(H_L+1/L-2),\qquad J(\sigma_N)/(N-3)\to\infty.
 \tag{18}
\]
Both inequalities hold for one actual full physical path on the same source. Large required J therefore coexists with vanishing M; this conclusion uses an attained upper witness, not a vanishing lower estimate m_min J.

### A general zero-movement control and uniform reweighting

Let tau=log(1/x_N), and suppose log(1/m_N)+1≤tau. Writing xbar=Σm_i x_i,
\[
 H_0\ge\tau\,\bar x,\qquad
 h(\bar x)\le\bar x[\log(1/\bar x)+1]
 \le\bar x[\tau+\log(1/m_N)+1]\le2H_0.
\]
Every partition has risk at most h(xbar). Therefore any initial interval P2 followed by arbitrary single splits gives admissible outputs at every capacity, with M=J=0.

If the R9 posteriors are retained but masses are changed to 1/N, the condition holds because tau=16N≥log N+1. Thus this attempted mass-flattening destroys the output rigidity and yields a complete S-only path. This is a separate source, clearly distinguished from (17).

## 5. Complete physical and resource accounting

For Theorem 1, every E precedes the stage's S and acts on k complete cells. The resident sequence is
\[
 k,\ k+1,\ k+1,\ k,\ k-1,\ k,\ k,
\]
followed eventually by the final S reaching K=k+1. This witnesses W≤K; none of the lower bounds restricts the full permissible W≤K+1 class.

For each actual E on its then-adjacent A,B and actual re-split A',B', record
\[
 R(P),\quad R(P^-)=R(P)-r(A)-r(B)+r(A\cup B),\quad
 R(P')=R(P)-r(A)-r(B)+r(A')+r(B').
\]
Buffer creation serves P; merged routing, old-cell retirement and report preparation serve P^-; re-split submission serves P'. S serves its old state until its refinement commits. Outputs close every transaction and release temporary buffers. Formulas refer to the actual current cells after preceding actions, not independently optimized comparison cells.

Initial P2 is divided by U2. On entering stage k→k+1, the inherited output and every E/S/buffer serving state use the original U_(k+1)>0, including the true temporary (k−1)-cell merge. No transient risk ceiling or denominator substitution is imposed. Permanent identities, exact one S per stage and all later-born-token charges are retained.

Selecting exact optima and their maximum overlap is a finite offline combinatorial specification. It does not prove a low-cost computation or numerical implementation. Source access and normalization, prefix mass/class sums, candidate risk evaluation and rejection, exact/approximate certification, route choice and writes, refitting, real precision, reports, token records, logs and storage remain separate. The new zero-movement criterion still needs N−3 split operations and its ordinary initialization/reporting costs.

## 6. Scope and handoff

The new global upper control (2), all-approximate entropy rigidity barrier (7)–(10), bounded-cell constant theorem (6), and all-target weighted lower certificate (12) meet the permitted partial endpoint. They do not establish a source-independent constant for every source: E_end may grow, and arbitrary sources need not have a uniquely forced bounded-cell output or satisfy the zero-movement criterion.

No actual family with M_full→infinity is supplied. R9 remains a valid refutation of universal linear J and any joint certificate containing that demand. Its family and the broader simultaneously forced B_l route cannot refute an absolute M bound by the results above.

There were zero scientific numerical evaluations, scans, simulations, training runs, external searches, installations, paid actions or uploads. External originality, final practical quality/scale/total-cost claims and neural-network applicability are not established. This is one bounded R10 partial delivery; no successor is opened and no global control or other user chat is edited.

