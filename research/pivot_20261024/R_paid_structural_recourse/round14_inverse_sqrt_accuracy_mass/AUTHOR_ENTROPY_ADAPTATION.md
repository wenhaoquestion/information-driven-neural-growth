# R14 participating author: entropy stopping can require inverse accuracy while motion stays bounded

P09-R14-INVERSE-SQRT-ACCURACY-MASS. Participating author development; not a formal independent review.

The live STOP file was absent at entry and immediately before this first write. The five frozen R14 inputs were read. This note uses the original TOTAL-risk definition, including every atom's internal entropy, and the unrestricted at-most-k optimum U_k. Scientific numerical evaluations, numerical risk computations, enumeration, scans, sampling, simulation, training, external search, installation, payment and upload are all zero.

## 1. Result and its limited scope

A tempting sufficient route to the requested inverse-square-root movement bound is to follow exact optima until a capacity Q at which

\[
 U_Q\le(1+\varepsilon)H_0,
 \qquad H_0=\sum_i m_i h(x_i),
 \tag{1}
\]

then finish by ordinary splits. If Q were universally O(epsilon^(-1/2)), a constant movement bound for each exact transition would suffice.

The following finite family disproves that proposed universal bound on Q. For every integer T>=64, there is a legal N=T source and epsilon_T=1/T such that its first capacity satisfying (1) obeys

\[
 \boxed{T/32<Q_T\le T-1.}
 \tag{2}
\]

Thus Q_T is of order epsilon_T^(-1), and Q_T sqrt(epsilon_T) diverges. The lower bound below applies to **every unrestricted partition**, including noncontinuous partitions; it is not a failure of a selected quantizer.

However, the **same** source has an attained complete exact-output legal history with

\[
 \boxed{M<\frac1{e^8-1}<1,\qquad S=N-3,\qquad W\le K.}
 \tag{3}
\]

Consequently this family is explicitly not a negative answer to the R14 question. It separates terminal capacity from the mass that actually moves. In particular, its full-path infimum times sqrt(epsilon_T) tends to zero. Any successful use of entropy stopping must retain mass geometry or another source-dependent refinement; terminal capacity alone cannot prove the requested bound.

The new contribution here is the all-partition entropy lower bound and the resulting linear inverse-accuracy terminal count, paired with a full exact physical path of bounded mass. The R10 endpoint-rank path used to establish the latter is an accepted dependency. No new universal upper bound or all-history negative endpoint is proved in this note.

## 2. A finite legal source

Fix L=8 and an integer T>=64. Put

\[
 Z_T=\sum_{j=1}^T e^{Lj},\qquad N=T,
 \qquad x_i=e^{-L(T+1-i)},\qquad
 m_i=\frac{e^{L(T+1-i)}}{Z_T},
 \quad 1\le i\le T.
 \tag{4}
\]

All masses are strictly positive and sum to one. The posteriors are strictly increasing and lie in (0,1). Write j=T+1-i for an atom's exponent index. A crucial exact identity is

\[
 m_i x_i=1/Z_T.
 \tag{5}
\]

For 0<x<1 the elementary entropy inequalities are

\[
 x\log(1/x)\le h(x)\le x[\log(1/x)+1].
 \tag{6}
\]

The lower bound drops the nonnegative second entropy term. For the upper bound, -(1-x)log(1-x)<=x. Applying (6) atom by atom gives

\[
 \frac{LT(T+1)}{2Z_T}
 \le H_0
 \le\frac{LT(T+1)/2+T}{Z_T}
 \le\frac{LT(T+1)}{Z_T}.
 \tag{7}
\]

The last inequality holds for L=8 and T>=1. In particular H_0>0. None of these quantities is replaced by distortion alone in the definition of U_k.

## 3. A Jensen-gap bound for every set of atoms

Let A be any nonempty set of original atoms, not necessarily consecutive. Let J(A) be its set of exponent indices, n=|A|, and q=max J(A). Its total mass and first moment are

\[
 m(A)=Z_T^{-1}\sum_{j\in J(A)}e^{Lj},
 \qquad s(A)=n/Z_T.
\]

Its entropy risk satisfies, by the lower inequality in (6),

\[
\begin{aligned}
 r(A)&=m(A)h\bigl(s(A)/m(A)\bigr)\\
 &\ge \frac n{Z_T}
       \log\frac{\sum_{j\in J(A)}e^{Lj}}n
 \ge \frac n{Z_T}(Lq-\log n).
\end{aligned}
 \tag{8}
\]

The atomwise entropy in A is bounded above by

\[
 H(A)=\sum_{i\in A}m_i h(x_i)
 \le Z_T^{-1}\left(L\sum_{j\in J(A)}j+n\right).
 \tag{9}
\]

Because n distinct positive integer indices all lie at or below q, their sum is at most nq-n(n-1)/2. Subtracting (9) from (8) therefore gives

\[
 G(A):=r(A)-H(A)
 \ge Z_T^{-1}
       \left[\frac L2n(n-1)-n(\log n+1)\right].
 \tag{10}
\]

For n>=2, log n<=n-1 implies log n+1<=n<=2(n-1). Since L=8, (10) yields

\[
 \boxed{G(A)\ge\frac L{4Z_T}n(n-1).}
 \tag{11}
\]

For n=1 the same inequality holds because both sides are zero. Thus (11) is valid for all nonempty sets. It uses neither continuity of cells nor an optimal-assignment theorem.

Now take any partition P into ell<=k nonempty cells, with atom counts n_1,...,n_ell. Then sum n_a=T, and Cauchy's inequality gives sum n_a^2>=T^2/ell>=T^2/k. Summing (11),

\[
 R(P)-H_0\ge\frac L{4Z_T}
                    \left(\frac{T^2}{k}-T\right).
 \tag{12}
\]

There are finitely many original set partitions, so the minimum U_k is attained. Taking that minimum in (12), and then using the upper bound for H_0 in (7), shows that for every integer 1<=k<=T/2,

\[
\begin{aligned}
 \frac{U_k-H_0}{H_0}
 &\ge\frac{T^2/k-T}{4T(T+1)}\\
 &\ge\frac{T}{8k(T+1)}
 \ge\boxed{\frac1{16k}}.
\end{aligned}
 \tag{13}
\]

In particular (13) is a lower bound for the original noncontinuous at-most-k optimum, with all internal entropy retained.

## 4. The first near-intrinsic capacity is linear in inverse accuracy

Set epsilon_T=1/T and define

\[
 Q_T=\min\{k\in\{2,\ldots,T\}: U_k\le(1+1/T)H_0\}.
 \tag{14}
\]

This set is nonempty because U_T=H_0. For k<=floor(T/32), (13) gives

\[
 U_k-H_0\ge\frac{H_0}{16k}
             \ge\frac{2H_0}{T}>\varepsilon_T H_0.
\]

Hence Q_T>floor(T/32), and since Q_T is an integer, Q_T>T/32.

To ensure that this stopping capacity is already within the required output range, consider the continuous (T-1)-cell partition that groups only the two atoms of exponent indices 1 and 2 and leaves all others singleton. For that pair B,

\[
\begin{aligned}
 G(B)&\le r(B)\\
 &\le\frac2{Z_T}
       \left[\log\frac{e^L+e^{2L}}2+1\right]
 \le\frac{4L+2}{Z_T}.
\end{aligned}
 \tag{15}
\]

The first bound is H(B)>=0, the second is (6), and the third uses e^L+e^(2L)<=2e^(2L). Combining this admissible partition with the lower bound in (7),

\[
 \frac{U_{T-1}-H_0}{H_0}
 \le\frac{8+4/L}{T(T+1)}
 <\frac9{T(T+1)}\le\frac1T
 \quad(T\ge64).
 \tag{16}
\]

Thus Q_T<=T-1, proving (2). Since epsilon_T=1/T,

\[
 Q_T\sqrt{\varepsilon_T}>\frac{\sqrt T}{32}\longrightarrow\infty.
 \tag{17}
\]

This is a terminal-cardinality obstruction, not a movement lower bound.

## 5. The same family has an actual full exact path with bounded motion

The accepted R10 Theorem 1 supplies, for every fixed pivot atom p, one attained full exact-output path with

\[
 M\le F_p(m):=
 \sum_{i<p}(i-1)m_i+\sum_{i>p}(N-i)m_i.
 \tag{18}
\]

Its dependency is the fixed-current adjacent-capacity compatibility theorem: from each actual exact P_k, select an exact (k+1)-cell target whose changed old/new cuts strictly interlace. Mapping old cuts below p leftward and old cuts at or above p rightward leaves one unmatched target cut. Execute those legal E moves in order, then the stage's unique S. This choice is repeated from the actual committed state, yielding one history, with one initial free exact P_2. All cut tokens are permanent. A token never crosses p or reverses direction. For i<p the number of charged crossings is at most i-1; for i>p it is at most N-i. The inventory includes all later-born tokens and every actual crossing, which proves (18).

Choose p=N=T in (18). Put r=e^(-L), so (4) can also be written

\[
 m_i=\frac{r^{i-1}}{\sum_{a=0}^{T-1}r^a}.
\]

Including the final nonnegative term bounds F_T by the mean of a truncated geometric distribution. The exact finite-sum identity gives

\[
\begin{aligned}
 F_T(m)&\le
   \frac{\sum_{a=0}^{T-1}a r^a}
        {\sum_{a=0}^{T-1}r^a}\\
 &=\frac r{1-r}-\frac{T r^T}{1-r^T}
 <\frac r{1-r}
 =\frac1{e^8-1}<1.
\end{aligned}
 \tag{19}
\]

Therefore the same complete physical history satisfies R(P_k)=U_k for every k=2,...,T-1 and belongs to F_(1+epsilon_T). Indeed it belongs to F_(1+epsilon) for every positive epsilon. Equations (18)-(19) concern that one actual path, rather than separately optimized choices for different capacities.

For completeness, at stage k->K=k+1 this witness makes its E moves while k complete cells are present, then performs its unique S. Each E uses the original one-buffer residency sequence k,k+1,k+1,k,k-1,k,k before S reaches k+1; thus W<=K. For actual adjacent cells A and B, the reports are

\[
 R(P),\quad
 R(P^-)=R(P)-r(A)-r(B)+r(A\cup B),\quad R(P').
\]

Buffer creation serves P; merged routing, release of the two old cells and preparation of the reports serve P^-; the re-split commit serves P'. An S serves its old state until its split commits. Every stage-entry and transient report uses the original new-stage U_K. The initial P_2 alone uses U_2. No transient risk ceiling is imposed. Every output has its transactions closed and buffers released. There are exactly N-3 S actions, all repeated crossing fees are counted, and no boundary is deleted, replaced, reset or allowed to cross a neighboring token. A finite E count is inherited from the exact-path construction; no J bound is used to answer the R14 question.

In particular,

\[
 0\le\sqrt{\varepsilon_T}
       \inf_{\sigma\in F_{1+\varepsilon_T}(\mu_T)}M(\sigma)
 <\frac1{(e^8-1)\sqrt T}\longrightarrow0.
 \tag{20}
\]

The allowed class is nonempty by the displayed actual witness. This explicitly rules out interpreting (17) as a negative full-path certificate.

## 6. Failed routes and open leads retained

1. **Uniform terminal count.** The hoped-for implication that every binary source has a near-intrinsic Q=O(epsilon^(-1/2)) is false by (2). The family even has all posteriors below e^(-8); interior-valued posteriors alone do not give an absolute bound independent of their distance from zero.

2. **Relative Fisher-metric bins without mass adaptation.** The natural small-cell length element is proportional to sqrt((-h''(x))/h(x)) dx. Since -h''(x)=1/[x(1-x)] and h(x) is asymptotic to x log(1/x) near zero, this element is asymptotic to dx/[x sqrt(log(1/x))], whose endpoint integral diverges. This observation alone was only an obstruction to a particular source-independent binning argument. The finite proof in Sections 2-4 replaces that heuristic with a precise all-partition terminal-count obstruction. No lower bound on actual movement follows from the metric divergence.

3. **Fixed endpoint tails times terminal capacity.** R12's two-tail compression preserves capacity in its offline comparison because each endpoint restriction adds at most one interface while removing at least one old internal cut. That argument does not extend automatically to arbitrary interior bins. No universal bound on beta times the near-intrinsic terminal count after those safe-tail restrictions has been proved here. The present source family is not claimed to disprove such a refined bound.

4. **A cut-potential stopping conjecture.** A more promising static quantity is the mass-coordinate spread of the cuts of an exact optimal partition, rather than their number. One possible lead is to bound such a spread using its distortion relative to H_0, then combine the bound with a fixed-pivot outward path. No inequality of the form cut-spread-squared times distortion <= an absolute constant times H_0 has been proved here. The dependence of the final exact optimum on the chosen fixed pivot, and the first stopping transition, also require an actual proof; no such claim is used in (2)-(20).

5. **The R13 scalar-clock candidate.** The R13 AUTHOR_PRECISION_GEOMETRY.md was read as an explicitly uncertified lead. Neither its upper theorem nor its scalar sharpness family is invoked as an accepted result. This note makes no claim to certify that old draft. The R12 direct epsilon retuning baseline is not presented as a new result.

## 7. Provenance, costs and handoff

The new static argument is self-contained in (4)-(17), including the lower bound for noncontinuous at-most-k partitions. Its original-input definitions are exactly those of the five frozen R14 files. Section 5 invokes only accepted R10 Theorem 1 and recounts its relevant compatibility, inventory and physical scheduling content. Read sources were the five frozen R14 inputs, R12 THEORY.md, the uncertified R13 AUTHOR_PRECISION_GEOMETRY.md, and a bounded read of R10 THEORY.md whose Theorem 1 is the sole scientific dependency used here. No R13 result is silently promoted to accepted status.

Source access and normalization, exact symbolic prefix quantities, optimum selection, candidate evaluation and rejection, exact comparisons and precision, the compatibility-target search, token selection, refitting, routing writes, every service report, token records, logs and storage remain separate from M, J and W. Equation (19) does not make these costs free or prove an efficient neural-training algorithm. The proof is analytic existence with finite targets and a finite actual schedule. No source instances were numerically evaluated or enumerated.

This author note is a strict partial contribution: it settles a tempting universal terminal-cardinality lemma negatively and explains why that lemma is stronger than the desired movement theorem. It leaves the frozen universal inverse-square-root mass question unresolved. Only this R14 author file was created; prior deliveries, frozen inputs and global control files were not modified. The first-write bytes are to be preserved by the coordinator before any later edit, and this note consumes no independent-review slot.
