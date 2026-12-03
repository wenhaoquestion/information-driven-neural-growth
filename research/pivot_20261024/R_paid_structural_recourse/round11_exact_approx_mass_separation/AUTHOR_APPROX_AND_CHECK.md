# R11 participating-author note: same-source zero-movement path and entropy-grid checks

P09-R11-EXACT-APPROX-MASS-SEPARATION. This is a participating author's derivation and cross-check, not the formal independent review. The live `research/continuous_20261012/STOP.json` was absent at entry and on the later bounded check. The frozen R11 QUESTION, OPERATION_PROTOCOL, DISPATCH and DISPATCH_MESSAGE were read, together with R10 THEORY, FAILED and COORDINATOR_ACCEPTANCE and R4 THEORY sections 1–2. No prior source is modified here.

## 1. Every allowed positive epsilon admits a complete factor-two pure-S path

Let N=L!, L≥3, m_i=1/N and

\[
0<\epsilon\le\frac1{10N},\qquad
x_i=\frac12+\epsilon\left(i-\frac{N+1}{2}\right).
\]

Then

\[
\left|x_i-\frac12\right|
\le\epsilon\frac{N-1}{2}<\frac1{20}.
\]

Consequently every atom posterior and every nonempty cell's posterior mean belong to [9/20,11/20]. For every q in this interval, q≤11/20 and 1−q≤11/20, so

\[
h(q)=-q\log q-(1-q)\log(1-q)
\ge\log\frac{20}{11}>\frac12\log2.
\tag{A1}
\]

The last strict inequality follows from 400>242, without numerical approximation. In particular the same source's full internal entropy satisfies

\[
H_0=\frac1N\sum_i h(x_i)\ge\log\frac{20}{11}>\frac12\log2.
\tag{A2}
\]

For every deterministic partition P, contiguous or otherwise, entropy concavity and h≤log2 give

\[
H_0\le R(P)\le\log2.
\tag{A3}
\]

Thus the original unrestricted at-most-k optimum obeys

\[
U_k\ge H_0>0,\qquad
\frac{R(P)}{U_k}\le\frac{\log2}{\log(20/11)}<2.
\tag{A4}
\]

This retains the complete TOTAL risk, including H0, in both numerator and the original denominator. It does not replace U_k by excess entropy, quadratic loss, or an interval-only optimum. It also shows why exact rigidity below cannot be promoted to rigidity of all factor-two outputs: every interval partition of a submitted size is already factor-two admissible.

An explicit single complete history is

\[
P_k=\{\{1\},\ldots,\{k-1\},\{k,\ldots,N\}\},
\qquad 2\le k\le N-1.
\tag{A5}
\]

Choose P2 once for free. At stage k→k+1, for each 2≤k≤N−2, split its final cell {k,…,N} at site k. This is exactly one S, with no E; every old token remains at its existing site, and the new token is permanent. The final submitted partition has N−1 nonempty continuous cells. There are exactly N−3 S actions and

\[
M=J=0,\qquad M_2=0.
\tag{A6}
\]

The second conclusion follows from this attained witness and nonnegativity of every movement charge. It holds for **every** allowed positive epsilon, and therefore for the exact-grid choice in section 2 on that very same source.

The actual submitted risks, without numerical evaluation, are explicitly

\[
R(P_k)=\frac1N\left[
\sum_{i<k}h(x_i)+(N-k+1)
h\!\left(\frac12+\frac{\epsilon(k-1)}2\right)\right].
\tag{A6a}
\]

During stage k→k+1, K=k+1. The k old cell objects serve P_k until the split commits; ordinary S adds one resident cell, so W≤k+1=K≤K+1. The old and refined risks are R(P_k) and R(P_(k+1)), both reported against the new-stage original U_(k+1). Initial P2 uses U2. There is no E or E buffer in this witness, hence no unreported merge state. Formula (A4) bounds all actual serving ratios by the same finite constant below 2. This stronger transient property is a consequence of this source, not an added protocol requirement.

The source table, reading costs, cell initialization, refitting/report computation, N−3 splits, routing, token records and logs remain separate from M and J. Zero moved mass does not mean zero computation or zero total cost.

## 2. Finite entropy-grid cross-check at the common chosen epsilon

Use the common author choice

\[
\epsilon_N=\frac1{100N^3}.
\tag{A7}
\]

It is a positive finite rational and satisfies epsilon_N≤1/(10N). Put t_i=i−(N+1)/2. For |z|≤1/20,

\[
h(\tfrac12+z)=\log2-2z^2-\rho(z),
\quad
\rho(z)=\sum_{r=2}^{\infty}
\frac{(2z)^{2r}}{(2r)(2r-1)}.
\]

This identity follows by integrating the convergent geometric-series expression for log((1−2z)/(1+2z)); the expansion is even, so it applies to both signs of z. Its tail satisfies

\[
0\le\rho(z)
\le\frac{1}{12}\sum_{r=2}^{\infty}(2z)^{2r}
=\frac{4z^4}{3(1-4z^2)}
\le\frac{400}{297}z^4<2z^4.
\tag{A8}
\]

For any nonempty-cell partition P, let tbar_A be the average of t_i in A and define

\[
E(P)=\frac1N\sum_{A\in P}|A|\rho(\epsilon_N\bar t_A).
\]

Because |tbar_A|≤(N−1)/2<N/2, the bound is simultaneous over all partitions:

\[
0\le E(P)\le\frac{\epsilon_N^4N^4}{8}.
\tag{A9}
\]

For a continuous partition into k cells of lengths n_1,…,n_k, the within-cell squared deviation of t_i is n_j(n_j²−1)/12, and the overall squared deviation is N(N²−1)/12. These finite arithmetic identities give the exact risk representation

\[
R(P)=\log2-
\frac{\epsilon_N^2(N^2-1)}6+
\frac{\epsilon_N^2}{6N}\left(\sum_{j=1}^k n_j^3-N\right)-E(P).
\tag{A10}
\]

The common constant term is retained in (A10); it is cancelled only when comparing two actual TOTAL risks. No quadratic expression is used as U_k.

Fix 2≤l≤L and k=N/l. Let B_l have k consecutive cells of length l. If another continuous k-cell partition P is not B_l, its positive integer length vector is not all l. Its cubic sum satisfies

\[
\sum_j n_j^3-kl^3\ge6l.
\tag{A11}
\]

For completeness, repeatedly transfer one length unit from a cell longer than l to a cell shorter than l. Positivity is preserved, the sum stays kl, and each transfer strictly reduces the cubic sum: for a≥l+1 and b≤l−1,

\[
a^3+b^3-(a-1)^3-(b+1)^3
=3(a+b)(a-b-1)>0.
\]

The finite procedure reduces the total positive deviation from l by one each time. Its last transfer is (l+1,l−1)→(l,l), whose cubic decrease is 6l. Summing these positive decreases proves (A11) without enumerating partitions. Given the fixed ordered atom line, the all-l length vector defines precisely B_l.

Subtracting (A10) for P and B_l, using (A9) in the correct direction, gives

\[
R(P)-R(B_l)
\ge\frac{\epsilon_N^2l}{N}
-\frac{\epsilon_N^4N^4}{8}
=\frac{\epsilon_N^2}{N}
\left(l-\frac1{80000N}\right)>0.
\tag{A12}
\]

Only one copy of the tail bound is needed: E(B_l)−E(P)≥−epsilon_N⁴N⁴/8 because both tails are nonnegative. A doubled tail bound would also be harmless but weaker. The single chosen epsilon_N proves a strictly positive finite risk gap simultaneously for every special l and every competing continuous partition, without epsilon-limit sorting, numerical risk evaluation, scanning or enumeration.

## 3. Bridge to the original unrestricted at-most-k benchmark

The bounded R4 source already accepts that an exact-k interval optimizer attains the original U_k. The following argument checks precisely the needed scope.

Start with an optimizer among all deterministic at-most-k partitions; existence follows from finiteness of the partitions of N atoms. Assign each cell its posterior mean q. Its Bernoulli cross-entropy for an atom with posterior x is

\[
\ell(x,q)=-\log(1-q)+x\log\frac{1-q}{q}.
\]

For fixed q this is affine in x, and its slope strictly decreases as q increases. Therefore one can choose pointwise minimizing reports in nondecreasing q order as x increases. Duplicate q reports may be merged, ties resolved monotonically, and empty reports dropped. This produces at most k nonempty intervals with no greater frozen-report loss. Refitting each interval to its own mean can only decrease loss. The result must still have risk U_k by original global optimality.

If it has fewer than k cells, some cell contains at least two atoms whenever k≤N. A continuous split there has distinct child means, because the posteriors strictly increase. Strict entropy concavity then strictly lowers TOTAL risk, contradicting optimality for the original at-most-k class. Thus there is an exact-k interval optimizer, and

\[
U_k=\min_{P\text{ continuous with exactly }k\text{ cells}}R(P).
\tag{A13}
\]

Combining (A12) and (A13), B_l attains the original U_(N/l) and is the unique **continuous** exact output at that capacity. That is sufficient because every F_ex submitted state is continuous. This argument neither needs nor asserts uniqueness of every noncontiguous optimizer, nor does it intervalize whole histories.

For all other capacities, (A13) supplies exact interval outputs and the accepted R4 complete-path theorem supplies one physical history through all capacities. Since N=L!≥6, its N≥5 hypothesis is satisfied. Thus F_ex is nonempty and its mass infimum is finite at each N; its lower bound cannot arise from an empty path class. R4's finite witness has M≤(N−3)(1−2/N)/2 and finite J≤floor((N−2)²/4). This is an existence upper bound that may grow; it is not a linear-J claim.

## 4. Scope, all-history inference, and risk/cost obligations

The R10 weighted-corridor argument is a previously accepted all-target tool. Its proof can be applied with the explicitly smaller allowed output family of F_ex: at each selected capacity N/l, section 3 forces its actual submitted geometry to B_l. With uniform masses, the old argument then gives

\[
M(\sigma)\ge\frac{L-2}{6}
\quad\text{for every }\sigma\in F_{\rm ex},
\qquad
M_{\rm ex}\ge\frac{L-2}{6}.
\tag{A14}
\]

This step keeps all initial exact P2 choices, finite E counts, legal S/E orders, revisits, prepositioning and later-born tokens. Each token already present at the earlier endpoint of a disjoint capacity interval survives and must pay at least its mass-coordinate distance to the later exact target cuts. No prescribed pivot, minimum injection or one chosen expensive history is substituted for this all-history obligation. The corridor formula itself is prior science.

Equations (A6) and (A14) compare two different classes on the **same** finite source (A7), with the same H0 and original U_k. They imply divergent M_ex as L grows while M_2=0. They do not give a contradiction within one history, do not force all factor-two outputs to be grids, do not recover the refuted linear-J guarantee, and do not decide the universal factor-two mass-constant problem.

For any E used by an exact-path existence witness, the protocol still reports the actual old, true merged and re-split risks

\[
R(P),\quad R(P^-)=R(P)-r(A)-r(B)+r(A\cup B),\quad
R(P')=R(P)-r(A)-r(B)+r(A')+r(B').
\]

Buffer preparation serves P; committed merged routing and retirement/preparation serve P^-; final re-split submission serves P'. The inherited state and every service state use the current new-stage denominator U_K, even when a true merge leaves fewer cells. Here every such state is an actual partition, so (A3)–(A4) guarantee finite risks and denominators without changing the allowed operation class or adding a transient ceiling. Residency, permanently identified tokens and every repeated crossing charge remain exactly as frozen.

Choosing epsilon_N is explicit; exact comparison/certification of possibly small entropy differences, source reads, refits, candidate evaluation and rejected proposals, route selection/writes, real precision, reports, storage and logs remain separate costs. No efficient finite-precision implementation, low total computation, neural-network advantage, external originality or full historical review is claimed. Scientific numerical evaluations, scans, sampling, simulations, training, external searches, installations, paid actions and uploads for this author task are all zero.
