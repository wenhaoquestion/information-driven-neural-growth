# R3 author note: ordered token transport, gluing, and the missing composition property

P09-R3-GENERAL-RECOURSE-COMPOSITION · 2026-10-27.

Author analysis only; this is not the batch's formal independent review. The only file written by this author is this note. The frozen QUESTION and OPERATION_PROTOCOL and the accepted R1 THEORY were read. No scientific numerical run, parameter scan, training, installation, upload, or external literature claim was made.

## 1. Scope of the conclusions

The exact all-path distance and actual gluing below hold for every legal source and arbitrary nonempty families of interval outputs. They also give a finite canonical implementation, its action count, residency, and exact risk accounting. These are supporting tools, not a solution of the frozen Shannon composition problem.

There is a fixed six-atom **abstract-family** example with positive independent denominator and unbounded composition ratio. It is not a Shannon source counterexample. Therefore nonemptiness, finiteness, ordered tokens, and the transport formula alone cannot prove even a universal constant for fixed N=6.

A precise additional property of the output families is identified in Section 6. For a fixed abstract family system with positive denominator on positive masses, that property is equivalent to bounded composition over all mass choices and yields the explicit sufficient bound

\[
 B_N\le D_N A_N,\qquad D_N=\left\lfloor\frac{(N-2)^2}{4}\right\rfloor.
\]

The Shannon factor-2 families have **not** been proved to satisfy this property. Thus this conditional coefficient is not asserted as a theorem about all legal Shannon sources. Even proving it for all Shannon families would only produce an N-dependent result, not the requested uniform constant.

## 2. Exact ordered-token distance for arbitrary N

Let the cut-site set be V={1,...,N-1}, with strictly increasing mass coordinates

\[
 z_j=\sum_{i=1}^j m_i.
\]

At stage k to k+1 put p=k-1. Write the old cut set as P={a_1<...<a_p} and the target cut set as Q={b_1<...<b_{p+1}}. For j in {1,...,p+1}, let

\[
 t_i^{(j)}=b_{i+\mathbf 1\{i\ge j\}},\quad 1\le i\le p.
\]

The exact all-path minimum is

\[
 \boxed{d_k(P,Q)=\min_{1\le j\le p+1}
   \sum_{i=1}^p |z_{a_i}-z_{t_i^{(j)}}|.}
 \tag{G1}
\]

The minimum can be restricted to j with b_j in Q minus P.

**Lower bound, including arbitrary transactions and S timing.** All p old tokens survive. Their order cannot change. Exactly one target token was born in S, so after deleting its final site b_j the final sites of the old tokens are t_1,...,t_p in order. The total variation of old token i is at least its displacement |z_{a_i}-z_{t_i}|. The born token's motion has nonnegative charge. Summing proves the lower bound for every finite legal sequence, including backtracking, revisits, and S before, between, or after E actions.

**Attainment with all E before S.** Fix a minimizing omission and denote the ordered target sites of the old tokens by t_i. First process all tokens with t_i>a_i from right to left, moving each directly to t_i once. Then process all tokens with t_i<a_i from left to right, moving each directly to t_i once. Do nothing to stationary tokens.

In the right-moving pass, the right neighbor is either already at its larger target or remains at a source site at least as large as its own target; in either case it lies strictly to the right of t_i. The left neighbor remains strictly left of the moving token. In the left-moving pass, the left neighbor is already at its smaller target, while the right neighbor remains strictly to the right. Consequently every destination is a vacant legal cut strictly between the adjacent external boundaries. Every move is one permitted E on the two cells sharing that token. The procedure costs exactly the chosen sum and uses at most p nontrivial E transactions. Finally S inserts b_j in the containing cell. No token is removed, relabeled, crossed, or replaced.

**Why a common target need not be the birth.** Consider any injective matching from P to Q minus {b_j}. An optimal unrestricted injective matching can be sorted without increasing absolute-distance cost: exchanging crossed pairs follows the elementary inequality |u-v|+|u'-v'| <= |u-v'|+|u'-v| for u<=u' and v<=v'. If b_j belongs to P, follow the matching's directed path starting at b_j. It must terminate at a site in Q minus P: an injective finite matching cannot enter a cycle from this indegree-zero start. Replace every arrow of this path by a self-match. This adds target b_j, removes the terminal target, and does not increase cost. Sort again. Thus a minimizing omission can be taken in Q minus P. With positive masses the original nontrivial path actually had positive cost. The nonincrease version also applies to the zero edge weights used only as abstract devices in Section 6.

This proves reachability and attainment; an infimum is unnecessary. Equation (G1) generalizes R1 Lemmas 2 and 3, but does not generalize their composition theorem by itself.

## 3. Prefix transport and actual gluing

Index the edges between consecutive cut sites by e=1,...,N-2, and put

\[
 w_e=m_{e+1},\qquad C_S(e)=|S\cap\{1,...,e\}|.
\]

For equal-size ordered sets P,T, the elementary one-dimensional matching identity is

\[
 \sum_i |z_{a_i}-z_{t_i}|
 =\sum_{e=1}^{N-2} w_e |C_P(e)-C_T(e)|.
 \tag{G2}
\]

To see this, at each edge the sorted matching has exactly the absolute count imbalance many crossings, all in the same direction; multiply by that edge's mass and sum. In particular,

\[
 d_k(P,Q)=\min_{b\in Q\setminus P}
 \sum_{e=1}^{N-2}w_e\left|C_P(e)-C_Q(e)+\mathbf1\{b\le e\}\right|.
 \tag{G3}
\]

With strictly positive masses, d_k(P,Q)=0 if and only if P is a subset of Q. End masses m_1 and m_N never enter a cut-displacement charge, although they still enter all Shannon risks and admissibility decisions.

For any selected sequence P_k in F_k, perform the attaining construction in Section 2 at each stage. At the end of each stage all E transactions have committed, the one S has committed, and its buffer has been released. The actual model has exactly the next selected cut set. The old tokens retain their actual left-to-right identities; the new token keeps its birth identity. At the next stage the formula uses those existing tokens in their actual order and never requires an independent relabeling. Therefore the local constructions really concatenate, and

\[
 \boxed{B_N=\min_{P_k\in F_k}\sum_{k=2}^{N-2}d_k(P_k,P_{k+1}).}
 \tag{G4}
\]

Conversely, cutting any legal full path at its actual outputs gives an admissible local path at each stage, so its charge is at least the right side. All families and choices in (G4) are finite. This proves equality and attainment, rather than only a shortest-path analogy. Repeated crossing of the same mass in different stages remains charged in the sum. Always A_N<=B_N.

## 4. Actions, residency, and all serving risks

For the canonical complete path, independently of which outputs minimize (G4),

\[
 S=N-3,\qquad J\le\sum_{k=2}^{N-2}(k-1)
 =\frac{(N-3)(N-2)}2.
 \tag{G5}
\]

All E actions in stage k to k+1 occur while there are k complete cells. Its one-buffer implementation therefore has at most k+1 resident cell objects. Its final S also has k+1. The stage permission is K=k+1, so the construction satisfies the slightly stronger bound W<=K, hence certainly the frozen W<=K+1. Globally W<=N-1. The E merged serving state has k-1 cells, but it retains the original stage denominator U_{k+1}.

For any interval A put r(A)=m_A h(xbar_A). Each actual E on adjacent A_e,B_e has the full serving-state list

\[
 P_e,\qquad P_e^-=(P_e\setminus\{A_e,B_e\})\cup\{A_e\cup B_e\},\qquad P'_e,
\]

and its exact risks are

\[
 R(P_e),\quad R(P_e^-)=R(P_e)-r(A_e)-r(B_e)+r(A_e\cup B_e),\quad R(P'_e).
 \tag{G6}
\]

Buffer creation serves P_e; merged-routing submission, retirement of the two old cells, and preparation of replacement reports serve P_e^-; only final resplit submission serves P'_e. This includes every repeated serving state in the protocol. S serves the old state until its refined state commits. Its two risks are also recorded. No transient state has been silently discarded.

Concavity gives R(P_e),R(P'_e)<=R(P_e^-) and makes S nonincreasing. Hence the exact absolute peak of this constructed path is

\[
 \max\{R(P_2),\max_{e\text{ executed}}R(P_e^-)\}\le H(Y).
 \tag{G7}
\]

Every stage entry, E state, and S state is normalized by U_{k+1}; initial P_2 is normalized by U_2. The carried P_k is re-evaluated against U_{k+1} immediately on entering that stage. No constant bound on these normalized transients follows here.

For completeness the flat-report intervalization proof used in R1 is valid for any finite N: cross-entropy against a fixed report q is affine in x with slope log((1-q)/q), decreasing in q. Minimum-loss assignment to increasing reports therefore yields intervals, resolving ties in order. Refitting cannot increase risk. Starting from a globally optimal unrestricted deterministic at-most-k partition gives an interval partition attaining the same original U_k. Split to exactly k if necessary. Thus F_k is finite and nonempty for every k<=N, and U_k>=sum_i m_i h(x_i)>0. This is an output-optimum argument; it does not intervalize an arbitrary legal path.

All source access, prefix sums, threshold comparisons, candidate masks, risk evaluations, selection, report computation, and route logging are separately charged computational/storage tasks. The path existence and cell-residency bound do not make these costs free or certify a finite-precision algorithm.

## 5. A positive-denominator abstract obstruction at N=6

Let 0<epsilon<1/6 and choose cut coordinates

\[
 (z_1,z_2,z_3,z_4,z_5)=(1/6,1/3,1/2,2/3,2/3+\epsilon).
\]

These correspond to positive masses

\[
 (m_1,...,m_6)=(1/6,1/6,1/6,1/6,\epsilon,1/3-\epsilon).
\]

Specify arbitrary output families, writing cut sets without braces inside the table:

| Stage | Abstract family |
|---|---|
| F_2 | {1} |
| F_3 | {12,34} |
| F_4 | {134} |
| F_5 | {1235} |

The first two independent stage minima vanish: 1 is a subset of 12, and 34 is a subset of 134. For the last stage, matching old sites 1,3,4 to 1,3,5 and birthing 2 gives cost epsilon. This is minimal because old site 4 must disappear and reaching the closest available target 5 costs epsilon. Thus

\[
 A_6=\epsilon>0.
\]

If the shared F_3 output is 12, the first stage is free and the next stage has minimum 1/6, attained by moving 2 to 3 and birthing 4. If it is 34, the first stage costs 1/3 and the next is free. F_4 and F_5 are fixed, so

\[
 B_6=1/6+\epsilon,\qquad B_6/A_6=1+1/(6\epsilon)\longrightarrow\infty.
 \tag{G8}
\]

The exact formula covers every local operation sequence, and actual gluing covers every full path, so this is not a failure of a particular greedy route. It is a genuine positive-denominator failure for arbitrary families.

**It is not a counterexample to the frozen question.** No ordered posteriors have been provided, no original unrestricted U_k have been computed, and these abstract families have not been proved equal to the Shannon factor-2 families. Arbitrary positive atom masses do not certify those omitted facts. In particular the example cannot be used as a legal Shannon source by merely attaching arbitrary x_i or padding an older source.

## 6. An exact additional family property and a conditional C_N

This section fixes arbitrary nonempty families once and for all and varies only abstract edge weights w_e>=0. Zero weights are an algebraic device; they are not legal zero-mass sources. Define A(w),B(w) by (G3)-(G4) on these same fixed families.

For a stage with p=k-1 old sites, choose a minimizing birth in Q minus P as above. Then T=Q minus {birth} contains P intersect Q, and

\[
 |C_P(e)-C_T(e)|\le |P\setminus Q|
 \le\min(k-1,N-k-1).
\]

Consequently A and B are each the minimum of finitely many nonnegative integer linear forms, with every coefficient bounded by

\[
 D_N=\sum_{k=2}^{N-2}\min(k-1,N-k-1)
 =\left\lfloor\frac{(N-2)^2}{4}\right\rfloor.
 \tag{G9}
\]

For A, take the product of all independent stage choices; for B, take all shared output sequences and birth choices. This bound is on total crossings of any one mass edge, not on the number of E transactions. They are different resources.

Consider the following property of the fixed families:

> For every w>=0, if each adjacent pair of families admits zero-cost transport independently, then all families admit a single shared zero-cost complete path. Equivalently, A(w)=0 implies B(w)=0.

Call this the **zero-cost composition property under edge contraction**. Contracting each zero-weight edge partitions the cut sites into consecutive coordinate classes. A local zero-cost transition exists exactly when its number of old cuts in each class is at most its number of target cuts in that class. The property says independently available such transitions can be chosen as one shared componentwise nondecreasing chain of class-count vectors.

**Conditional bound.** If the property holds, then for every w>=0,

\[
 B(w)\le D_N A(w).
 \tag{G10}
\]

Proof: choose an integer coefficient vector u with A(w)=u dot w, and let S={e:u_e>0}. Set auxiliary weights t_e=0 on S and t_e=1 elsewhere. Then A(t)=0. The property gives a complete-path vector v with v dot t=0, so v is supported on S. Since v_e<=D_N and u_e>=1 on S,

\[
 B(w)\le v\mathbin{\cdot}w
 \le D_N\sum_{e\in S}w_e
 \le D_N u\mathbin{\cdot}w.
\]

No auxiliary weight assignment is used as a physical operation or Shannon denominator. It only finds a possible shared path on the original family system; that path is then executed with the original positive masses.

**Necessity for arbitrary mass choices of a fixed family system.** Suppose A is positive for at least one strictly positive weight vector. Because its finitely many coefficient vectors are nonnegative, this means A is positive for every strictly positive weight vector. If the property fails at t>=0, then A(t)=0<B(t). Along w(epsilon)=t+epsilon times the all-ones vector, continuity gives A(w(epsilon))>0 tending to zero and B(w(epsilon)) tending to B(t)>0. Hence no finite mass-independent composition constant exists for those fixed families. If desired, a common positive rescaling and positive endpoint masses turn these abstract internal weights into normalized strictly positive atom masses; the ratio is homogeneous. The families are still abstract.

Thus, for a fixed family system whose positive domain is nonempty, this zero-cost composition property is equivalent to a finite composition bound for all positive weights, with the explicit bound (G10) in the affirmative case. The six-atom example fails the property after contracting the edge between cut sites 4 and 5.

**Limit of the criterion for this batch.** Applying (G10) to Shannon families requires proving the property for every family mask actually realized by the fixed factor-2 TOTAL-risk constraints. That has not been done here. Alternatively a weaker argument could exploit exactly which weight degenerations preserve each Shannon mask. Replacing a mask by arbitrary families, or holding it fixed while changing masses without checking the Shannon inequalities, does not settle the original problem. The accepted R1 positive-domain theorem only controls a four-site universe and does not establish this general property. A uniform constant would further need an argument avoiding the growth of D_N, or a legal counterexample must exhibit the requisite Shannon masks along an actual source family.

## 7. Failure record and remaining endpoint

- Extending R1's constant 2 using only finiteness and ordered transport fails: (G8) gives a positive abstract obstruction already with five cut sites.
- Exact matching and real gluing are complete supporting lemmas, but alone do not control independent endpoint mismatch.
- The coefficient D_N in (G10) is conditional on an unproved property of actual Shannon families. It is not a claimed unconditional partial Shannon theorem.
- No actual N>=6 positive-domain source is certified by this author note. The abstract masses in Section 5 must not be reported as such evidence.
- The parent author must still either prove a general Shannon composition bound or construct a strictly interior Shannon source family with certified admissibility, positive A_N, and unbounded ratio. This author does not open a new question or commence formal review.

Scientific numerical runs: 0. Parameter scans: 0. Training runs: 0. The arguments, the example, and all limits above are symbolic. Only read-only text/metadata inspection and this author-note write were performed.

## 8. Requested seven-atom candidate: independent operation check

After Sections 1-7 were drafted, the parent supplied a seven-atom Shannon candidate for separate source certification and asked this author to freeze the general-family investigation and check its path and universal token lower bound. This section checks only those operation facts; it does not certify the entropy asymptotics or the exact family masks.

Assume the source analysis certifies, for sufficiently large b,

\[
 m_2=w,\quad m_3=16w/b,\quad m_4=w,\quad m_i>0,
\]

\[
 F_2=\{3\},\quad F_3=\{14,24\},\quad F_4=\{145,146\},
\]

and also certifies that cut sets 1245 and 12345 belong to F_5 and F_6 respectively. The statements below need no other numerical property of the source.

**All-path lower bound.** The single token present at P_2 starts at cut 3. It survives until the actual four-cell output, regardless of the timing of births or the number of paid moves. That output is either 145 or 146. The initial token must therefore finish at one of {1,4,5,6}. Its distances from cut 3 satisfy

\[
 \delta(3,1)=m_2+m_3=w+16w/b>w,
 \quad \delta(3,4)=m_4=w,
 \quad \delta(3,5)>w,\quad\delta(3,6)>w.
\]

The cumulative charge of this token alone through that output is at least w by total variation. Other tokens and later transactions have nonnegative charges. Consequently **every** full legal path has M>=w. This proof covers S before or after E, reversals, repeated crossings, and arbitrary finite revisits. It does not compare only prescribed local shortest paths.

**Attaining legal path.** The proposed sequence is

\[
 3\xrightarrow{S_1}13\xrightarrow{E_{3\to4}}14
 \xrightarrow{S_5}145\xrightarrow{S_2}1245
 \xrightarrow{S_3}12345.
 \tag{G11}
\]

In cell notation it is

\[
123\mid4567\ 
\xrightarrow{S_1}\ 1\mid23\mid4567\ 
\xrightarrow{E_{3\to4}}\ 1\mid234\mid567\ 
\xrightarrow{S_5}\ 1\mid234\mid5\mid67\ 
\xrightarrow{S_2}\ 1\mid2\mid34\mid5\mid67\ 
\xrightarrow{S_3}\ 1\mid2\mid3\mid4\mid5\mid67.
\]

The unique E acts on adjacent nonempty cells 23 and 4567, truly merges them into 234567, and then resplits at cut 4 into 234 and 567. External cut 1 is fixed. The old cut-3 token becomes cut 4 and cannot be mistaken for the token born at cut 1. The exact charge is m_4=w. Every later action is an ordinary split, the stage commits have no buffer, and token identities extend unchanged. Thus, subject to the assumed output certification, B_7=w exactly.

For b>16 the exact first independent fee from (G1) is

\[
 a_{23}=\min\{\delta(3,1),\delta(3,2),\delta(3,4)\}=16w/b.
\]

The other independent fees are zero using 14 subset 145, 145 subset 1245, and 1245 subset 12345. Hence the same assumptions give A_7=16w/b and B_7/A_7=b/16. The independence of the first minimum's chosen output 24 from the next stage's chosen output 14 is exactly the mismatch the frozen question tests.

**Resources.** The path has four S actions and one E. The first stage sets K=3. Its S creates three cells, then its E temporarily uses four resident objects, satisfying W=4=K+1. Its successive counts through buffer handling are 3,4,4,3,2,3,3; the merged serving state has two cells even where old objects still reside. The first-stage E commits three cells and frees its buffer. The later stages contain only one S each and reach 4,5,6 resident cells. Global peak residence is six. This particular path uses S before E and therefore uses one more first-stage resident object than the all-E-before-S canonical construction; it is nevertheless exactly within the frozen ceiling.

**All serving risks.** Apart from repeated buffer states already assigned in Section 4, the successive risks are exactly

\[
\begin{aligned}
R_0&=r(123)+r(4567),\\
R_1&=r(1)+r(23)+r(4567),\\
R_-&=r(1)+r(234567),\\
R_3&=r(1)+r(234)+r(567),\\
R_4&=r(1)+r(234)+r(5)+r(67),\\
R_5&=r(1)+r(2)+r(34)+r(5)+r(67),\\
R_6&=r(1)+r(2)+r(3)+r(4)+r(5)+r(67).
\end{aligned}
\tag{G12}
\]

Initially R_0 uses U_2. At the first-stage entrance R_0 is immediately re-evaluated against U_3; R_1, R_-, and R_3 also use U_3. Then the second-stage entrance R_3 and output R_4 use U_4; third-stage entrance R_4 and output R_5 use U_5; fourth-stage entrance R_5 and output R_6 use U_6. Buffer creation serves R_1; merged routing, release of old cells, and report preparation serve R_-; E resplit commit serves R_3. Each S serves its pre-state until its post-state commits. The exact absolute peak is max{R_0,R_-}; no claim of a uniform normalized transient bound is made.

No numerical source evaluation was performed for this check. Certification of the source, every omitted candidate mask, and the original unrestricted U_k remains with the source authors and eventual single formal independent review.
