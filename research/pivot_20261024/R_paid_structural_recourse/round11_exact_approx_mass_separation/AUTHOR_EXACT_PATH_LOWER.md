# R11 author note: an all-history exact-output mass lower bound

P09-R11-EXACT-APPROX-MASS-SEPARATION. Participating author contribution; this is not an independent formal review. Pure analytic work.

This note applies the already accepted R10 weighted corridor tool to the auxiliary exact-output class. It does not introduce a new lower-bound tool or claim that the original factor-two output class has rigid grids. Together with the companion entropy and approximation lemmas, it proves the actual same-source separation stated below.

## 1. Same source, same denominator, certified entropy input

Let L>=3, N=L!, and take exactly the frozen source

\[
 m_i=1/N,\qquad x_i=\tfrac12+\epsilon_N\bigl(i-(N+1)/2\bigr),
 \qquad \epsilon_N=\frac1{100N^3}\le\frac1{10N}.
\]

Its atoms have positive mass and strictly increasing interior posteriors. For every cell A retain

\[
 r(A)=m_Ah(\bar x_A),\quad R(P)=\sum_{A\in P}r(A),\quad
 H_0=\sum_i m_i h(x_i)>0.
\]

Here U_k is still the original minimum TOTAL risk over all deterministic, possibly noncontinuous partitions with at most k nonempty cells. Neither the denominator nor the source is changed anywhere below.

For 2<=l<=L, write B_l for the continuous partition into consecutive l-atom cells and

\[
 C_l=C(B_l)=\{l,2l,\ldots,N-l\}.
\]

**Certified entropy input (G), imported from AUTHOR_ENTROPY_GRID.md.** At each capacity k=N/l, B_l attains this original U_k, and every continuous exactly-k-cell partition P with R(P)=U_k equals B_l. The companion entropy proof supplies this statement simultaneously for the displayed finite positive epsilon_N, using a uniform Taylor remainder and the strict finite gap R(P)-R(B_l)>=l/(20000N^7) for every other continuous exactly-k-cell output. It reconnects the certificate to the original unrestricted at-most-k optimum. The use of (G) here depends on that actual source certificate, rather than on limiting quadratic ordering.

Let F_ex be exactly the frozen subclass of all original complete factor-two histories whose submitted outputs, including initial P_2, attain U_k at every capacity 2<=k<=N-1. It inherits all original legal histories, including arbitrary finite E counts and order, all initial exact P_2 choices, all birth sites, reversals and repeated movements, and the full W<=K+1 allowance. Define M_ex=inf_{sigma in F_ex}M(sigma).

**Theorem for the displayed finite sources.** With the certified input (G),

\[
 \boxed{
 0<\sum_{l=3}^{L}
 \frac{\lfloor(l-1)^2/4\rfloor}{l(l-1)}
 \le M_{\rm ex}
 \quad\text{and}\quad
 M_{\rm ex}\ge\frac{L-2}{6}.}
 \tag{1}
\]

Moreover F_ex is nonempty and contains a finite legal complete history. Thus (1) is an actual lower bound on a nonempty optimization problem, rather than an empty-class convention. The companion approximation result applies to the identical source and gives M_2=0, so M_ex tends to infinity while M_2 remains zero.

## 2. Physical token travel on one capacity interval

Fix an arbitrary sigma in F_ex. For l=3,...,L consider the portion of its actual history strictly after the committed output at

\[
 a_l=N/l
\]

through the committed output at

\[
 b_l=N/(l-1).
\]

Both are submitted capacities: 2<=N/L<=a_l<b_l<=N/2<=N-1. By (G), the actual endpoint geometries are B_l and B_{l-1}. There may be many intervening capacities and arbitrarily many legal E moves; no shortcut or prescribed intermediate output is assumed.

At the starting output, every c in C_l carries one distinct permanent boundary token. That particular token survives until the ending output and occupies some site d in C_{l-1}. Births add other tokens and never replace this token. If its successive nontrivial E movements in this interval are b_j->d_j, its total actual charge is

\[
 V_c=\frac1N\sum_j|d_j-b_j|
 \ge\frac{|d-c|}{N}
 \ge\frac1N\min_{e\in C_{l-1}}|e-c|.
 \tag{2}
\]

The first inequality is the triangle inequality along this token's actual trajectory. Its nonmoving times and the stage boundaries cause no reset. The E cost is exactly |d_j-b_j|/N because each crossed atom has mass 1/N. Its temporary true merge and re-split are one transaction moving this same token, rather than deleting it and creating a replacement.

Each E event moves and charges one permanent token, so the events charged in V_c for distinct starting tokens are disjoint. Consequently, with M_l the actual total charge in this capacity interval,

\[
 M_l\ge\sum_{c\in C_l}V_c
 \ge\frac1N\sum_{c\in C_l}
          \min_{e\in C_{l-1}}|e-c|.
 \tag{3}
\]

In the first inequality, E events of tokens born inside this interval are simply omitted from a lower bound; their actual charges remain in M_l. Such tokens are included as starting tokens in any later interval in which they are already present. A token present at several starting outputs can be charged again only for its actual travel during a different, disjoint time interval. Likewise, overlapping crossed atom ranges for distinct tokens are legitimate repeated fees, not double counting of one E event.

This is the R10 all-target weighted escape argument with the allowed endpoint output family replaced explicitly by the exact-output family. Relaxing injectivity or order of the eventual target sites in (2) only weakens the lower bound. The argument makes no use of a J bound, of E-before-S ordering, of monotone trajectories, or of residence below the full permitted W<=K+1.

## 3. Exact corridor sum for uniform masses

Put p=l-1 and q=N/[l(l-1)], an integer since l(l-1) divides L!. There are pq-1 starting cut sites c=jl, j=1,...,pq-1. Since l=p+1, their residues modulo p equal j modulo p. Each nonzero residue r=1,...,p-1 therefore occurs exactly q times; residue zero contributes zero to (3).

For a nonzero residue, put

\[
 u=p\lfloor c/p\rfloor,\qquad v=u+p.
\]

These are actual neighboring target cut sites in C_{l-1}. Indeed the starting cuts range from l=p+1 to N-l=N-p-1, so u>=p and v<=N-p. No virtual endpoint or free target at 0 or N is used. All target sites avoid the open corridor (u,v), whence

\[
 \min_{e\in C_{l-1}}|e-c|
   =\min\{c-u,v-c\}=\min\{r,p-r\}.
\]

Substitution into (3) gives

\[
 M_l\ge\frac{q}{N}\sum_{r=1}^{p-1}\min\{r,p-r\}
 =\frac{\lfloor p^2/4\rfloor}{p(p+1)}
 =\frac{\lfloor(l-1)^2/4\rfloor}{l(l-1)}.
 \tag{4}
\]

The finite sum is floor(p^2/4): for p=2t it equals t^2, and for p=2t+1 it equals t(t+1). These are symbolic identities, not enumeration or numerical risk evaluation.

In chronological order the intervals are l=L,L-1,...,3. The end capacity of one is exactly the start capacity of the next. Since transactions are complete at every submitted output, their E events are disjoint. Costs before N/L and after N/2 are nonnegative. Hence

\[
 M(\sigma)\ge\sum_{l=3}^{L}M_l
 \ge S_L:=\sum_{l=3}^{L}
 \frac{\lfloor(l-1)^2/4\rfloor}{l(l-1)}.
 \tag{5}
\]

This holds for the arbitrary sigma fixed above, and therefore also for the infimum over every exact initial choice and every complete exact-output history.

For p>=2,

\[
 \lfloor p^2/4\rfloor-\frac{p(p+1)}6
 =\begin{cases}
 p(p-2)/12,&p\text{ even},\\
 (p-3)(p+1)/12,&p\text{ odd},
 \end{cases}
\]

which is nonnegative. Each summand in (5) is at least 1/6, proving (1) and divergence as L tends to infinity.

An optional sharper description of the same old-tool certificate follows directly from parity:

\[
 S_L=\frac{L-2}{4}-\frac14\sum_{l=3}^{L}\frac1l
       -\frac14\sum_{\substack{4\le l\le L\\ l\text{ even}}}
                  \frac1{l(l-1)}
     =\frac L4-\frac14\log L+O(1).
 \tag{6}
\]

The final equality uses only the integral bounds for harmonic sums and the telescoping boundedness of the last sum. It is a sharper asymptotic for the lower certificate, not a matching asymptotic for M_ex and not necessary for the separation endpoint.

## 4. Nonempty exact histories at every intermediate capacity

Accepted R4 THEORY, Sections 1-6, supplies for every legal source with N>=5 an actual complete exact-output history. Here N=L!>=6, so it applies to the identical finite source, regardless of whether intermediate capacities are of the form N/l. It selects one free initial exact P_2 and, from each actual committed exact P_k, chooses a compatible exact P_{k+1}; legal adjacent E actions preserve all old tokens, and one final S adds the required new token. The construction reaches every capacity through N-1.

In particular, its attained witness satisfies

\[
 F_{\rm ex}\ne\varnothing,\qquad
 M\le\frac{N-3}{2}\left(1-\frac2N\right)<\infty,\qquad
 J\le\left\lfloor\frac{(N-2)^2}{4}\right\rfloor,
 \qquad S=N-3.
 \tag{7}
\]

Its W<=K property is merely an existence witness inside the original W<=K+1 class. We have not imposed this stronger property on sigma or the infimum in (1). R4 applies from an actual current exact optimum and thus does not glue incompatible favorable endpoint choices. There is no requirement in the lower-bound proof to choose this witness, its tie-breaking rule, a pivot, a matching, a minimal injection or a halving anchor.

Every exact output also satisfies the original factor-two requirement because U_k>=H_0>0. Thus this R4 witness truly lies in F_ex as the frozen subclass of F_2, rather than in a different operation model.

## 5. Original transient risks and resource clocks

The lower bound only restricts submitted endpoint outputs through (G). It adds no transient risk ceiling. For every actual E with current adjacent cells A,B and actual re-split children A',B', the mandatory risks remain

\[
 R(P),\qquad
 R(P^-)=R(P)-r(A)-r(B)+r(A\cup B),\qquad
 R(P')=R(P)-r(A)-r(B)+r(A')+r(B').
\]

Buffer creation still serves P; merged routing, old-cell retirement and report preparation serve the actual P^-; re-split submission serves P'. The ordinary S serves its old state until its refinement commits. All these quantities retain the original internal entropy contribution in TOTAL risk. Initial P_2 uses U_2. Immediately upon entering stage k->k+1, the inherited output and every serving state, including the true merge, are divided by the original U_{k+1}. The actual reduced cell count in a merge never changes that denominator.

The R4 witness in Section 4 already gives these reports for its full history and respects the permitted one-buffer resident implementation. Equations (2)-(5) do not discard the buffer from residence accounting or require arbitrary histories to use the witness's E-before-S schedule. All original finite legal histories with W<=K+1 remain covered.

Source access, the finite epsilon selection and its precision, exact risk comparisons and certification, candidate search, route selection, refitting, reports, token metadata, routing writes and log/storage costs remain separate. Neither the lower bound nor R4's existence theorem asserts low computation cost, a numerical implementation or neural-network benefit.

## 6. Same-source separation, dependencies and scope

The entropy author's finite certificate in AUTHOR_ENTROPY_GRID.md is an essential dependency: it establishes a single actual epsilon_N per N, simultaneous strict exact-grid optimality, and attainment of the original unrestricted at-most U_{N/l}. This note proves the all-history implication of that certificate. Unique optimality only within a surrogate square-error problem, a limiting problem or a continuous-only denominator would not be sufficient.

The companion AUTHOR_APPROX_AND_CHECK.md proves, for every allowed epsilon and hence this exact same epsilon_N, that every partition has R(P)<=ln 2<2H_0<=2U_k. Its explicit complete witness is

\[
 P_k=\{\{1\},\ldots,\{k-1\},[k,N]\},\qquad 2\le k\le N-1,
\]

with one free initial cut at 1 and one S adding cut k in stage k->k+1. There is no E, so its actual M=J=0, and nonnegativity implies M_2=0. Its risk is exactly

\[
 R(P_k)=\frac{\displaystyle\sum_{i<k}h(x_i)
       +(N-k+1)h\!\left(\frac12+\frac{\epsilon_N(k-1)}2\right)}{N}.
\]

All old/new serving states use the original new-stage U_{k+1}; every born token stays fixed. Combining this attained zero-movement witness with (1) yields the requested same-source separation. The two conclusions concern different optimization classes; no single history is claimed to have both zero and divergent movement.

R10's 3B-1 theorem requires uniqueness of **all factor-two admissible outputs** at a capacity. It cannot be invoked from (G), which forces exact outputs only. The accepted R10 exclusion of thick simultaneously forced factor-two grids is therefore respected. The new science is the actual same-source exact/approximate separation; the corridor estimate and R4 existence are accepted inputs. The general absolute M_2 question, R5's specific anchor problem, external originality and practical total-cost questions are not resolved by this note.

Read sources: the four frozen R11 inputs; R10 THEORY.md, FAILED.md and COORDINATOR_ACCEPTANCE.md; R4 THEORY.md and COORDINATOR_ACCEPTANCE.md; the companion AUTHOR_ENTROPY_GRID.md and the approximation statement in AUTHOR_APPROX_AND_CHECK.md. Author-stage integration replaced the initial conditional grid input with the companion's completed finite certificate; the corridor proof did not change. The requested live research/continuous_20261012/STOP.json was checked and absent; historical STOP files were not substituted for a live stop. Scientific numerical evaluations, risk enumeration, scans, sampling, simulation, training and external search: all zero. Only this author note was written; no frozen, old-round or global control file was changed.

Administrative author history: the root participating author observed SHA-256 `c2c368094131bad5380183ab525dd9f516486199dc15335e19481b356b4eaff0` during the conditional/integration stage, and its earliest full conditional text remains in the root participating author's tool receipt. The original conditional corridor lemma and its proof body remain in Sections 2-5; this integration discharges its input through the actual companion author files. An inverse-edit attempt produced candidate digest `ceec64ace9d2de201ef0e310ec672c9259639907795427fcd494acd90f6aab22`, which did not match the observed digest; no byte-for-byte snapshot was recovered or saved, and that candidate is not represented as the original file. This bookkeeping mismatch is administrative history, not a scientific failure or a correction to the lower-bound proof. The root participating author will bind the stable formal-review input set separately. This use of root author does not refer to the separate global coordinator chat.
