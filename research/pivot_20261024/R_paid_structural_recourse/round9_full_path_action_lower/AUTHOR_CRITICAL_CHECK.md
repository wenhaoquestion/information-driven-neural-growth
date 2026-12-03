# R9 participating-author critical check

P09-R9-FULL-PATH-ACTIONS · 2026-10-28 · pure analysis.

This note is a participating author's attempt to break the proposed multi-capacity construction. It is **not** the formal independent review, an acceptance record, or a claim of external originality. No fatal mathematical obstruction was found in the candidate below. Its conclusion requires the finite simultaneous separation and physical charging arguments written here; a citation to R8's local result alone would not suffice.

## 1. Bounded inputs and scope

Read R9 `QUESTION.md`, `OPERATION_PROTOCOL.md`, `DISPATCH.json`, and `DISPATCH_MESSAGE.md`; R8 `THEORY.md`, `FAILED.md`, and `COORDINATOR_ACCEPTANCE.md`; and only R4 `THEORY.md` §§1, 2's denominator paragraph, 5–6 for complete-path nonemptiness and physical execution. The prescribed live `research/continuous_20261012/STOP.json` was absent on the check during this author work. Any later live STOP or human pause takes priority.

Only this R9 author file is written. No frozen input, old deliverable, global control, or user chat is changed. Scientific numerical evaluation, scans, simulations, training, external search, installation, payment, and upload are all zero. The least-integer construction below is an analytic definition, not an executed search.

## 2. One finite parameter really can force all the anchors

Fix an integer L≥3 and N=L!. In the R8 source set every c_i=1. Thus, for finite t>1,

\[
\lambda_i=t^{N+1-i},\quad x_i=e^{-\lambda_i},\quad
z_1=\lambda_1^{-2},\quad z_i=\lambda_{i-1}^{-1}\ (i\ge2),
\]
\[
w_i=z_i e^{\lambda_i},\quad T=\sum_iw_i,\quad m_i=w_i/T.
\]

All quantities are actual finite positive reals, masses sum to one, and 0<x_1<⋯<x_N<1. No zero-mass or boundary-posterior limit is itself used as a source. Define F_t(A)=W_A h(Z_A/W_A), so actual cell risk is exactly F_t(A)/T.

The needed extension beyond the displayed R8 pair asymptotic is straightforward but must appear in the main proof: for every fixed subset A with minimum i, maximum j, and i<j,

\[
W_A\sim w_i,\qquad Z_A\sim z_j,\qquad
\log(W_A/Z_A)=\lambda_i+O(\log t),
\]
\[
F_t(A)\sim z_j\lambda_i=t^{j-i-1}.
\tag{1}
\]

Exponential separation of w gives the first relation, geometric separation of z gives the second, and the small-argument entropy expansion gives the last. This is valid for arbitrary noncontiguous subsets as well as intervals. Fixing N before t→∞ is essential. Singleton risks tend to zero but are never subtracted from TOTAL risk.

For 2≤l≤L let P_l be the partition into consecutive intervals of exactly l atoms, and let A_l(t)=∑_{A∈P_l}F_t(A). Then

\[
A_l(t)\sim (N/l)t^{l-2}.
\tag{2}
\]

For any i<j with j−i≥l,

\[
\frac{F_t(\{i,j\})}{A_l(t)}
\sim \frac lN t^{j-i-l+1}\longrightarrow\infty.
\tag{3}
\]

Therefore one can define t_L as the least integer t≥2 such that, simultaneously for every 2≤l≤L and every j−i≥l,

\[
F_t(\{i,j\})>2A_l(t).
\tag{4}
\]

There are finitely many conditions at the fixed N, and (3) makes every sufficiently large t satisfy all of them. This proves existence of one finite parameter for the whole source. Choosing a separate t for each capacity would be invalid; (4) avoids that gap. No monotonicity in t is needed for existence of the least integer.

## 3. Original unrestricted denominators and noncontiguous cells

At k_l=N/l, the witness P_l gives TU_(k_l)≤A_l. Let Q be **any** unrestricted deterministic partition into at most k_l nonempty cells with R(Q)≤2U_(k_l). Then its raw TOTAL risk is ≤2A_l.

If a cell contains endpoints i<j with j−i≥l, entropy concavity and positive masses give

\[
F_t(A)\ge F_t(\{i,j\})>2A_l,
\]

contradicting that total risk bound. Thus every cell has diameter at most l−1 and hence at most l atoms. Covering N atoms with at most N/l cells forces exactly N/l cells, each with exactly l atoms. A subset of l distinct integer indices with diameter at most l−1 is the whole interval between its endpoints. Disjoint such intervals covering {1,…,N} necessarily form P_l.

An unrestricted optimum exists because there are only finitely many deterministic partitions. Applying the preceding argument to it proves

\[
TU_{N/l}=A_l,
\qquad
R(Q)\le2U_{N/l},\ |Q|\le N/l
\ \Longrightarrow\ Q=P_l
\tag{5}
\]

up to irrelevant display labels. This certifies the original at-most denominator directly. It neither replaces it with a continuous restricted optimum nor assumes intervalization of noncontiguous competitors. Formula (5) is stronger than needed for the actual exact-cell-count outputs.

## 4. Permanent tokens give an additive lower bound

Write B_l={l,2l,…,N−l} for the cuts of P_l. For 3≤l≤L, gcd(l,l−1)=1 and N is divisible by l(l−1), so

\[
|B_l\setminus B_{l-1}|
=(N/l-1)-(N/[l(l-1)]-1)
=\frac{N(l-2)}{l(l-1)}.
\tag{6}
\]

Take any complete protocol-valid history. At the completed output of capacity N/l, (5) forces the geometric cut set to be B_l. Every site in B_l\B_(l−1) is occupied by a particular existing permanent token at that time. At capacity N/(l−1), (5) forces that site to be absent. That particular token must therefore participate in a nontrivial E **after the first anchor output and before the second**. An S cannot move or delete it, a newly born token cannot replace its identity, and an E acts on only one selected boundary token.

The interval contains exactly the stages whose old capacities k satisfy N/l≤k<N/(l−1). These sets of stages are disjoint as l runs from L down to 3. An E cannot straddle an anchor output because outputs require completed transactions and released buffers. Thus no single E is charged to two intervals. The same token can be charged in several intervals only by performing a new E in each such interval, and J explicitly counts those repeated movements. Revisits, rollbacks, arbitrary S/E order, and extra movements only add to J.

Consequently every complete valid history satisfies

\[
J\ge\sum_{l=3}^L\frac{N(l-2)}{l(l-1)}
=N\left(H_L+\frac1L-2\right).
\tag{7}
\]

The initial P_2 is free and arbitrary. Counting begins only at k_L=N/L=(L−1)!≥2, where quality itself forces the anchor. No cost or geometry before that anchor is assumed. No specific old state, token matching, minimum-mass injection, or chosen algorithm is imposed.

Since N=L!→∞ and H_L→∞,

\[
\frac{J_{\rm full}(\mu_L)}{N-3}
\ge\frac N{N-3}\left(H_L+\frac1L-2\right)
\longrightarrow\infty.
\tag{8}
\]

The proved scale here is expressed by H_L along N=L!. It should not be silently restated as an Ω(N log N) bound.

## 5. Intermediate capacities, nonvacuity, and physical costs

Anchor constraints alone do not supply a complete feasible path. This gap is closed by the already accepted R4 exact-output construction: for every legal source it chooses one P_2 and extends the actual state through all capacities 2,…,N−1, with R(P_k)=U_k, exactly one S per stage, permanent token continuity, finite J≤⌊(N−2)^2/4⌋, and W≤K. The present sources satisfy all its hypotheses. This proves the complete path set is nonempty, including every nonanchor output requirement. No R4 mass bound is combined with an independently selected low-action path.

The lower bound constrains a larger class using only forced anchor outputs, so it applies to all paths that also meet the stronger requirements at intermediate capacities. It does not remove those requirements or claim that arbitrary interpolation is admissible. Since a nonempty set of finite nonnegative integer action counts has a least element, J_full is well-defined as a minimum.

No new transient-risk ceiling is imposed. Every physical E retains its actual before, merge, and after states with

\[
R(P^-)=R(P)-r(A)-r(B)+r(A\cup B),
\]
\[
R(P')=R(P)-r(A)-r(B)+r(A')+r(B').
\]

Every stage entry and all its repeated buffering/service states use original U_K, even during a true merge. The lower bound includes the full allowed W≤K+1 path class; R4's smaller W≤K applies only to the nonemptiness witness. Real moved mass is charged on every E as ∑_(min(b,d)<i≤max(b,d))m_i, including repeated crossings. The action divergence does not imply a constant cumulative-mass bound is impossible.

Parameter certification and precision, source access, risk and target certification, proposal/rejection work, routing, reports, token records, logs, and storage remain separate costs. The construction permits extremely small masses and posteriors and proves no efficient finite-precision algorithm or practical network advantage.

## 6. Author finding

The attempted breaks—unrestricted noncontiguous denominator, a common finite parameter, free initialization, repeated token identity, nonanchor capacity requirements, and the original transient/residency protocol—do not defeat this candidate once (1)–(7) are included. The candidate therefore supports a complete negative answer to the frozen universal linear total-action question, subject to consolidation and the separately permitted formal independent review. This author note does not perform or substitute for that review.

## 7. Subsequent explicit finite-parameter author refinement

After the preceding check, the parent author supplied the forced-output author's proposed explicit choice **t=16N**. The check below validates that strengthening. It replaces the least-integer definition in §2 for the final source; the earlier analytic route is retained above as an author derivation record, not a second source required by the proof. No formal review has been performed by this participating author.

All consecutive z ratios are at least t, including z_2/z_1=t^N. For any subset A with minimum i and maximum j, i<j,

\[
Z_A\le\frac{t}{t-1}z_j,\qquad
W_A\le e^{\lambda_i}Z_A.
\]

The exact entropy bound h(u)≤u[log(1/u)+1] therefore gives

\[
F_t(A)\le Z_A[\log(W_A/Z_A)+1]
\le\frac{t}{t-1}z_j(\lambda_i+1)
\le2z_j\lambda_i
=2t^{j-i-1}.
\tag{9}
\]

The last inequality uses t≥3 and λ_i≥t². The latter is justified specifically by i<j, which implies i≤N−1; it must not be asserted for i=N, since λ_N=t.

For a pair i<j, W≥z_i e^(λ_i), Z≤2z_j, and z_j/z_i≤t^(2N). Hence

\[
\log(W/Z)\ge\lambda_i-\log2-2N\log t.
\]

There is a simple entirely finite certificate for the claimed lower bound. Since log t≤t−1 and log2≤2N,

\[
\log2+2N\log t\le2Nt=t^2/8\le\lambda_i/8
\qquad(t=16N).
\]

In particular log(W/Z)≥λ_i/2. Using the exact h(u)≥u log(1/u), and Z≥z_j, gives

\[
F_t(\{i,j\})\ge\tfrac12z_j\lambda_i
=\tfrac12t^{j-i-1}.
\tag{10}
\]

For every 2≤l≤L, (9) yields A_l≤2(N/l)t^(l−2). Any pair with j−i≥l satisfies

\[
F_t(\{i,j\})\ge\tfrac12t^{l-1}
>4(N/l)t^{l-2}\ge2A_l,
\tag{11}
\]

because t=16N>8N/l. Thus the simultaneous strict separation (4), and consequently every argument in §§3–5, hold on this **single explicit finite source** without invoking a limiting source or searching for a threshold. The explicit refinement removes a parameter-selection obligation while preserving normalization, the unrestricted denominator, all-path quantifiers, and the action lower bound.
