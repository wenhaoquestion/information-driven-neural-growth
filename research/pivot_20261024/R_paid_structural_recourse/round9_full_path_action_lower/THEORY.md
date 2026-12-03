# R9: a superlinear action lower bound for every complete factor-two path

P09-R9-FULL-PATH-ACTIONS · 2026-10-28 · pure analytic proof.

**The frozen full-path question has a complete negative answer.** For every integer L≥3, the explicit legal source below has N=L! atoms and satisfies
\[
\boxed{J_{\rm full}(\mu_N)\ge N(H_L+1/L-2)},\qquad
H_L=\sum_{j=1}^L1/j.
\tag{1}
\]
Therefore
\[
\frac{J_{\rm full}(\mu_N)}{N-3}
\ge\frac N{N-3}(H_L+1/L-2)\longrightarrow\infty.
\tag{2}
\]
This covers all choices of the one free P_2, every complete factor-two output sequence, and every legal finite E/S history and revisit. It rules out a universal linear total-E bound and any universal joint certificate containing that requirement. It does not disprove a cumulative-mass constant alone: many actions may cross extremely small masses.

The candidate multi-capacity rigidity in QUESTION.md is proved below, not assumed. One finite source forces all counted outputs, and obligations in disjoint actual stage intervals then add.

## 1. One explicit normalized source

For N≥5 choose the actual finite integer t=16N and define
\[
\Lambda_i=t^{N+1-i},\quad x_i=e^{-\Lambda_i},\quad
z_1=t^{-2N},\quad z_i=t^{-(N+2-i)}\ (2\le i\le N),
\tag{3}
\]
\[
w_i=z_ie^{\Lambda_i},\qquad T=\sum_iw_i,\qquad m_i=w_i/T.
\tag{4}
\]
All masses are finite and positive, sum to one, and 0<x_1<⋯<x_N<1. Thus H_0>0. No limiting zero mass or endpoint posterior is a source member. No parameter search defines t.

For any nonempty subset A, including a noncontiguous subset, let
\[
W_A=\sum_{i\in A}w_i,\quad Z_A=\sum_{i\in A}z_i,\quad
F(A)=W_Ah(Z_A/W_A).
\tag{5}
\]
Its actual risk is exactly r(A)=F(A)/T. Write \(\mathcal F(P)=\sum_{A\in P}F(A)=TR(P)\). The same positive T multiplies all original TOTAL risks. No singleton baseline or original denominator is replaced.

## 2. Finite entropy bounds for arbitrary subsets

For 0<u<1,
\[
u\log(1/u)\le h(u)\le u[\log(1/u)+1].
\tag{6}
\]
The z sequence grows by at least t between consecutive indices. If a=min A<b=max A, geometric summation and decreasing Λ give
\[
Z_A\le\frac t{t-1}z_b,\qquad W_A\le e^{\Lambda_a}Z_A.
\]
Consequently
\[
F(A)\le\frac t{t-1}z_b(\Lambda_a+1)
\le2z_b\Lambda_a=2t^{b-a-1}.
\tag{7}
\]
Indeed t≥3 and Λ_a≥t imply
\(\frac t{t-1}(1+1/\Lambda_a)\le(t+1)/(t-1)\le2\).
A singleton separately satisfies
\[
F(\{i\})\le z_i(\Lambda_i+1)\le2/t.
\tag{8}
\]

For every pair i<j, z_i≤z_j, z_j/z_i≤t^(2N), and Λ_i≥t². Its W and Z therefore obey
\[
\log(W/Z)\ge\Lambda_i-\log2-2N\log t\ge\Lambda_i/2.
\]
For the last bound,
\(\log2+2N\log t\le1+2Nt=1+t^2/8\le t^2/2\le\Lambda_i/2\).
Here i<j ensures i≤N−1; Λ_N≥t² is not asserted. Since Z≥z_j, (6) gives
\[
\boxed{F(\{i,j\})\ge\tfrac12z_j\Lambda_i
=\tfrac12t^{j-i-1}.}
\tag{9}
\]
For disjoint nonempty A,B, concavity also gives exactly
\[
F(A\cup B)\ge F(A)+F(B)\ge F(A).
\tag{10}
\]
Every cell containing i<j inherits (9), regardless of which other atoms are included or omitted. All these inequalities hold at the one finite t=16N, without an asymptotic threshold.

## 3. Original denominators and forced approximate outputs

Let l≥2 divide N, with k_l=N/l≥2, and define
\[
B_l=[1,l]\mid[l+1,2l]\mid\cdots\mid[N-l+1,N].
\tag{11}
\]
Its raw risk satisfies \(\mathcal F(B_l)\le2k_l t^{l-2}\).

Consider any original deterministic partition Q into at most k_l nonempty cells, with no interval restriction, satisfying \(\mathcal F(Q)\le2\mathcal F(B_l)\). A cell containing i<j with j−i≥l would imply
\[
\mathcal F(Q)\ge\tfrac12t^{l-1}
=8Nt^{l-2}>4k_l t^{l-2}\ge2\mathcal F(B_l),
\tag{12}
\]
a contradiction. Every cell has inclusive index diameter and cardinality at most l.

Covering N=k_l l atoms with at most k_l such cells forces exactly k_l cells of cardinality l. Each is then a consecutive l-block. The only disjoint cover is B_l: the block containing atom 1 must be [1,l], and induction fixes the rest. Thus
\[
|Q|\le k_l,\ R(Q)\le2R(B_l)\quad\Longrightarrow\quad Q=B_l
\tag{13}
\]
up to irrelevant labels. The finite original at-most optimizer costs no more than the witness, so
\[
\boxed{U_{N/l}=R(B_l),\quad
|Q|\le N/l,\ R(Q)\le2U_{N/l}\Longrightarrow Q=B_l.}
\tag{14}
\]
These claims cover all original noncontiguous deterministic partitions. In particular every physical output at this capacity is forced; no exact-output condition or favorable tie-break is imposed.

For completeness, all original capacities also admit certified bounds. For 2≤k≤N−1 set q=ceil(N/k)≥2. A balanced interval partition with k blocks of lengths q or q−1 gives an upper bound by (7)–(8). Any at-most-k partition has a cell with at least q atoms and endpoint gap at least q−1. Hence
\[
\tfrac12t^{q-2}\le TU_k\le2k t^{q-2}.
\tag{15}
\]
Every factor-two competitor then has inclusive cell diameter at most q: a longer cell costs at least \(\tfrac12t^{q-1}=8Nt^{q-2}>4kt^{q-2}\ge2TU_k\).
No unique geometry or exact value at nondivisor capacities is claimed or needed.

## 4. All anchors lie on the same source and every full path

Take L≥3, N=L!, and the single source (3)–(4). Every l∈{2,…,L} divides N, and
\[
2\le k_L=N/L<k_{L-1}<\cdots<k_2=N/2\le N-1.
\tag{16}
\]
The finite estimates hold simultaneously at all these capacities. No parameter, mass or posterior is reselected by capacity, output or path.

Every complete path in F(μ_N), regardless of its free initial P_2 or prior history, commits an output at each capacity in (16). Equation (14) forces its actual geometry to be B_l, with cut sites
\[
C_l=\{l,2l,\ldots,N-l\}.
\tag{17}
\]
Tokens occupying those sites are the actual tokens present then, whether initial or born at earlier S actions. Observing them is not choosing new identities or resetting a state.

## 5. Obligations on disjoint actual stage intervals

For l=3,…,L, let I_l be the path portion after committed capacity N/l through committed capacity N/(l−1). It contains precisely the stages whose old capacities satisfy
\[
N/l\le k<N/(l-1).
\tag{18}
\]
These stage intervals are pairwise disjoint. Their endpoint outputs can coincide, but no E or S event belongs to two intervals.

At the start of I_l, every site in C_l\C_(l−1) has a permanent token which cannot remain there at the end. It must undergo a nontrivial E inside I_l. S only creates a token and cannot move, delete or rename the token already present; each E moves one selected token. Assign each such start token its first E inside I_l. Distinct tokens receive distinct events, so
\[
J(I_l)\ge|C_l\setminus C_{l-1}|.
\tag{19}
\]
This allows preparatory moves before the interval, all token correspondences, S-first schedules, new-token motions, revisits and returns. Whichever token actually occupies a forced starting site has the obligation. If the same identity is charged in a later interval, its later required E is a different event and is charged again.

Consecutive l and l−1 are coprime. Their common cut sites are the positive multiples of l(l−1) below N, and l(l−1) divides N=L!. Thus
\[
|C_l|=N/l-1,\quad |C_l\cap C_{l-1}|=N/[l(l-1)]-1,
\]
\[
|C_l\setminus C_{l-1}|=\frac{N(l-2)}{l(l-1)}.
\tag{20}
\]
Summing over the disjoint physical intervals gives, for every admissible full σ,
\[
\begin{aligned}
J(\sigma)&\ge N\sum_{l=3}^{L}\frac{l-2}{l(l-1)}\\
&=N\sum_{l=3}^{L}\left(\frac2l-\frac1{l-1}\right)
=N(H_L+1/L-2).
\end{aligned}
\tag{21}
\]
Actions before the first counted anchor and after the last are only omitted from the lower bound; they cannot cancel charged events. Taking the minimum over all free initial states and full histories proves (1). Harmonic divergence proves (2). This is a growing-N family, not a fixed-N parameter limit.

## 6. Nonempty path class and unchanged physical accounting

The accepted R4 full exact-output construction gives F(μ_N)≠∅ for every legal finite source. It chooses P_2 once and carries actual tokens through every intermediate capacity, with exact-optimal outputs, one S per stage, finite E, and W≤K for that designated construction. Its previously proved coarse action ceiling is floor((N−2)²/4). This is used only for nonvacuity and finite reachability, not as new R9 science.

The lower bound applies to the entire original W≤K+1 class. At stage K=k+1, an E before S starts with q=k complete cells; an E after S can start with q=k+1. The one-buffer resident sequence
\[
q,\ q+1,\ q+1,\ q,\ q-1,\ q,\ q
\tag{22}
\]
is within K+1 in either case. The R4 witness's smaller occupancy is not imposed on other schedules. Every output has released temporary buffers and completed its transactions.

For every actual E of any path, with current adjacent A,B and resplit children A′,B′, exact risk reporting uses (5):
\[
R(P)=T^{-1}\mathcal F(P),\quad
R(P^-)=R(P)+[F(A\cup B)-F(A)-F(B)]/T,
\]
\[
R(P')=R(P)+[F(A')+F(B')-F(A)-F(B)]/T.
\tag{23}
\]
Buffer creation serves P; merged-route commit, releases and report preparation serve P^-; resplit commits P′. S serves its old state until the refinement commits. Initial P_2 uses U_2. Stage entry and every E/S/buffer state use original new-stage U_K>0, never the temporary merged-cell count's denominator. No transient risk ceiling is added.

A move of any token from site b to d is charged
\[
\sum_{\min(b,d)<i\le\max(b,d)}m_i.
\tag{24}
\]
Repeated moves, reversals, and motions of later-born tokens remain in M. The proof imposes no mass ceiling and selects no minimum-mass injection. Large J is not a lower bound on M because the crossed positive masses can be extremely small.

Source access and normalization, prefixes, real-number precision, risk/approximate-output certification, proposals and rejected candidates, route selection/writes, reports, token records, logs and storage remain separate offline costs. Comparison partitions and forced-output certificates are not free physical copies or resets.

## 7. What is settled

A universal general linear-J requirement is false under the frozen model and factor-two outputs. Any universal simultaneous certificate containing that requirement is therefore impossible. A universal cumulative-mass constant alone remains unresolved. External originality, practical neural-network quality/scale, finite-precision feasibility and total computation are not certified.

R8's bad local states have not been added across incompatible paths. Here every counted endpoint is forced on the same source for every path, and the charge intervals are disjoint portions of that same actual history. This is the new global step.

All science was analytic; numerical runs, scans, simulations, training and external search were zero. The initial asymptotic finite-threshold route was strengthened before formal review to the explicit t=16N inequalities and remains recorded. This batch ends at its frozen negative endpoint, with one formal independent review after stable consolidation; it starts no successor question.

