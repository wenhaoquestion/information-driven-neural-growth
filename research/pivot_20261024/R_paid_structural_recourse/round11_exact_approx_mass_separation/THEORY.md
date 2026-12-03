# R11: a finite-source separation between exact and factor-two full-path mass

P09-R11-EXACT-APPROX-MASS-SEPARATION · RESUME13_AFTER_PAUSE.

**Complete separation endpoint.** On one explicitly specified source for each N=L!, every complete exact-output physical history has cumulative moved mass tending to infinity, whereas the same source admits a complete factor-two history with no E and zero moved mass. This resolves the frozen R11 question positively. It does not refute an absolute mass bound for the original factor-two class.

## 1. Source, classes and theorem

For every integer L≥3, let
\[
 N=L!,\qquad m_i=1/N,\qquad
 \boxed{\epsilon_N=\frac1{100N^3}},\qquad
 a_i=i-\frac{N+1}{2},\qquad x_i=\frac12+\epsilon_N a_i.
 \tag{1}
\]
This is a finite rational source with positive normalized masses and strictly increasing interior posteriors. It satisfies 0<epsilon_N≤1/(10N), and every x_i lies in (9/20,11/20).

Keep the original TOTAL risk r(A)=m_A h(xbar_A), H0=Σ_i m_i h(x_i), and U_k over all deterministic, possibly noncontinuous, partitions with at most k cells. Let F_2 be exactly the frozen complete factor-two physical path class. Let F_ex be its subclass requiring R(P_k)=U_k at every committed capacity, including the single freely chosen initial P2. No other path condition is changed. Write M_2 and M_ex for the respective infima of actual cumulative E mass.

**Theorem.** On the identical source (1),
\[
 \boxed{
 M_2=0,\qquad
 M_{\rm ex}\ge S_L:=
 \sum_{l=3}^L\frac{\lfloor(l-1)^2/4\rfloor}{l(l-1)}
 \ge\frac{L-2}{6}\longrightarrow\infty.}
 \tag{2}
\]
The zero bound is attained by an explicit complete pure-S history. The exact-output class is nonempty and has a finite actual witness at every N, including all nonanchor capacities; for example accepted R4 supplies
\[
 M\le\frac{(N-3)(1-2/N)}2,\quad
 J\le\left\lfloor\frac{(N-2)^2}{4}\right\rfloor,\quad S=N-3.
 \tag{3}
\]
No uniform J constraint is used in (2). The lower bound covers every exact initial choice and every allowed exact-output history with W≤K+1.

The new work is finite-parameter Shannon rigidity and its same-source separation from the factor-two class. The weighted corridor summation and exact full-path existence used below are accepted R10 and R4 tools, respectively.

## 2. Finite entropy remainder, uniformly over candidates

Put g(t)=h(1/2+t). Since g''(t)=−4/(1−4t²), the even function
\[
 \rho(t)=\ln2-2t^2-g(t)
\]
satisfies, with u=|t|<1/2,
\[
 \rho(t)=\int_0^u(u-s)\frac{16s^2}{1-4s^2}\,ds.
\]
Consequently, for |t|≤1/20,
\[
 \boxed{
 h(1/2+t)=\ln2-2t^2-\rho(t),\qquad
 0\le\rho(t)\le\frac{400}{297}t^4\le2t^4.}
 \tag{4}
\]
This is an exact integral estimate at a finite parameter, not an ordering obtained only as epsilon tends to zero.

For any nonempty-cell partition, define c_A as the mean of a_i in A. Its actual risk is
\[
 R(P)=\ln2-\frac{2\epsilon_N^2}{N}
           \sum_{A\in P}|A|c_A^2-E(P),\qquad
 E(P)=\frac1N\sum_{A\in P}|A|\rho(\epsilon_Nc_A).
\]
All cell means satisfy |c_A|≤(N−1)/2, giving the simultaneous bound
\[
 \boxed{0\le E(P)\le\epsilon_N^4N^4/8.}
 \tag{5}
\]
It is independent of the number, positions and count of candidates, and even applies to noncontinuous cells.

For a continuous q-cell partition with lengths n_1,...,n_q, the exact finite moment identities are
\[
 \sum_{i=1}^N a_i^2=\frac{N(N^2-1)}{12},\qquad
 \sum_{i\in A}(a_i-c_A)^2=\frac{n_A(n_A^2-1)}{12}.
\]
Thus its complete TOTAL risk is
\[
 \boxed{
 R(P)=\ln2-\frac{\epsilon_N^2(N^2-1)}6
 +\frac{\epsilon_N^2}{6N}\left(\sum_jn_j^3-N\right)-E(P).}
 \tag{6}
\]
The ln2 baseline is retained. Cancellation of common terms in comparing two actual risks never replaces the risk or denominator by a quadratic surrogate or excess entropy.

## 3. Strict finite gap for every interval candidate

Fix 2≤l≤L and k=N/l. Let B_l consist of the k consecutive l-atom blocks.

For q=k, any other continuous partition has positive integer lengths of mean l, not all equal. Choose a≥l+1 and b≤l−1 and transfer one length unit from a to b. The cube sum decreases by
\[
 a^3+b^3-(a-1)^3-(b+1)^3
 =3(a+b)(a-b-1)>0.
\]
The positive deviation from l decreases by one, so repeated balancing terminates. Immediately before the final step, its pair is (l+1,l−1), with all other lengths already l. That last decrease is 6l; all preceding decreases were positive. Therefore
\[
 \sum_{j=1}^k n_j^3-Nl^2\ge6l\quad(P\ne B_l).
 \tag{7}
\]
This is a proof about arbitrary integer vectors, not an executed enumeration.

For q<k, convexity gives Σ_j n_j³≥N³/q²>Nl². Since n³−n is divisible by 6 for every integer n, and Nl²−N=k(l³−l), the positive difference is a multiple of 6. Hence every other at-most-k interval candidate satisfies
\[
 \sum_jn_j^3-Nl^2\ge6,
 \tag{8}
\]
with (7) giving the stronger exact-k value.

By (5)–(7), every continuous exact-k P≠B_l obeys
\[
 \begin{aligned}
 R(P)-R(B_l)
 &\ge\frac{\epsilon_N^2l}{N}-\frac{\epsilon_N^4N^4}{8}\\
 &=\frac{\epsilon_N^2l}{N}
       \left(1-\frac1{80000lN}\right)
 \ge\boxed{\frac{l}{20000N^7}}>0.
 \end{aligned}
 \tag{9}
\]
The signed remainders need only one error bound: E(B_l)−E(P)≥−epsilon_N^4N^4/8. Applying (8) similarly gives at least 1/(20000N^7) for every other at-most-k interval candidate. The same explicit epsilon_N proves all these gaps simultaneously for every selected l; no further threshold, limit or search is required.

In particular,
\[
 R(B_l)=\ln2-\frac{\epsilon_N^2(N^2-l^2)}6-E(B_l).
 \tag{10}
\]
The within-atom entropy is also the full quantity
\[
 H_0=\ln2-\frac{\epsilon_N^2(N^2-1)}6-E_{\rm atom},
 \qquad 0\le E_{\rm atom}\le\epsilon_N^4N^4/8.
\]

## 4. The original unrestricted at-most benchmark

We recall the accepted interval-optimum fact and spell out the bridge required here. Among finitely many deterministic at-most-k partitions, choose an original optimum and its cell mean reports q. Fixed-report Bernoulli cross-entropy is
\[
 \ell(x,q)=-\ln(1-q)+x\ln\frac{1-q}{q}.
\]
This is affine in x, with slope decreasing in q. Pointwise minimum-loss assignment can therefore be chosen in nondecreasing report order along the strictly increasing x_i. Merge duplicate reports, break ties in order and omit empty reports. The resulting cells are intervals with at most k cells and no greater fixed-report loss. Refitting their means cannot increase risk. Global optimality then forces the new risk to remain U_k.

If there were fewer than k intervals, one would contain at least two distinct posteriors because k≤N−1. Splitting it consecutively gives distinct child means and strictly lowers TOTAL entropy by strict concavity, contradicting optimality. Thus an exact-k interval optimum attains the original U_k.

Apply (9) to that representative. Since B_l is a feasible original candidate, the representative can only be B_l. Therefore
\[
 \boxed{U_{N/l}=R(B_l),\qquad
  \{P:\ P\text{ continuous with }N/l\text{ cells},\
            R(P)=U_{N/l}\}=\{B_l\}.}
 \tag{11}
\]
The all-interval finite gap plus this original-optimum bridge excludes every noncontinuous candidate from improving B_l. No uniqueness claim about all noncontinuous optimizers is needed. F_ex submits continuous states, so (11) is precisely its required rigidity. It says nothing about uniqueness of factor-two outputs.

## 5. Every exact-output history pays the weighted corridors

Fix an arbitrary sigma in F_ex. At the committed capacity N/l, (11) forces cut set
\[
 C_l=\{l,2l,\ldots,N-l\}.
\]
Consider the actual interval of its history after that output through the committed output at N/(l−1), for each l=3,...,L. All these capacities lie between 2 and N−1.

The permanent token occupying a starting cut c in C_l must survive to some d in C_(l−1). Its successive E movements pay their full variation in cut coordinates divided by N. Thus its cost in this interval is at least
\[
 \frac1N\min_{d\in C_{l-1}}|d-c|.
 \tag{12}
\]
Arbitrary earlier prepositioning does not alter its starting position at the forced output. Births cannot replace it; reversals and repeated motions only add cost. Every E event belongs to one token. Summing over these distinct starting tokens does not double-count an event, even when atom ranges overlap. Newly born tokens' in-interval fees may safely be omitted.

Put p=l−1 and q=N/[l(l−1)]. Since consecutive integers are coprime and each divides L!, q is an integer. Among the starting cuts c=jl, 1≤j≤pq−1, every nonzero residue r modulo p occurs exactly q times. Its neighboring target cuts are
\[
 u=p\lfloor c/p\rfloor,\qquad v=u+p,
\]
both actual target sites, because p+1≤c≤N−p−1. Therefore its distance is min(r,p−r), and the whole interval pays at least
\[
 \frac{q}{N}\sum_{r=1}^{p-1}\min(r,p-r)
 =\frac{\lfloor p^2/4\rfloor}{p(p+1)}
 =\frac{\lfloor(l-1)^2/4\rfloor}{l(l-1)}.
 \tag{13}
\]
The finite residue identity follows by separating even and odd p; no enumeration is run.

In chronological order l=L,L−1,...,3, the intervals have consecutive committed endpoints. Their actual E events are disjoint because each output closes all transactions. A token charged in several intervals pays again only for its different actual moves there. Summing (13), and omitting only nonnegative costs outside N/L through N/2, proves M(sigma)≥S_L.

For every integer p≥2,
\[
 \lfloor p^2/4\rfloor-\frac{p(p+1)}6
 =\begin{cases}
  p(p-2)/12,&p\text{ even},\\
  (p-3)(p+1)/12,&p\text{ odd},
 \end{cases}
 \quad\ge0.
\]
Hence S_L≥(L−2)/6. The arbitrary sigma included all admissible exact P2 choices, all exact outputs at other capacities, and all finite token birth/movement histories, so taking the infimum proves the lower half of (2).

The class is nonempty by the accepted R4 actual exact-output path on every legal source. It reaches every capacity, not only the grid capacities, and gives (3). Its W≤K is merely one witness inside the full permitted W≤K+1 class; the lower bound does not restrict other histories to that witness's schedule.

## 6. Same-source factor-two mass is attained at zero

This part holds for every allowed 0<epsilon≤1/(10N), including exactly (1). Every atom posterior and every cell mean belongs to [9/20,11/20]. Since both q and 1−q are at most 11/20,
\[
 h(q)\ge\ln(20/11)>\tfrac12\ln2,
\]
where the strict inequality follows from 400>242. Hence
\[
 H_0\ge\ln(20/11),\qquad
 H_0\le R(P)\le\ln2,\qquad U_k\ge H_0>0.
\]
For every deterministic partition P,
\[
 \boxed{\frac{R(P)}{U_k}
 \le\frac{\ln2}{\ln(20/11)}<2.}
 \tag{14}
\]
In particular every exact-size interval geometry is factor-two admissible. This expressly prevents confusing (11) with the factor-two grid rigidity excluded in R10.

Choose once
\[
 P_k=1|2|\cdots|k-1|[k,N],\qquad 2\le k\le N-1.
\]
Starting from P2 with cut 1, stage k→k+1 splits the last cell at site k. No token moves, every old token persists, and exactly one S is used at each stage. The actual risks are specified by
\[
 R(P_k)=\frac1N\left[
 \sum_{i<k}h(x_i)+(N-k+1)
 h\!\left(\frac12+\epsilon_N\frac{k-1}{2}\right)\right].
 \tag{15}
\]
This attained complete path has M=J=0 and S=N−3. Nonnegativity of movement charges therefore gives M_2=0, completing (2). These are two different path classes on the same source and original U_k, not conflicting claims about one history.

All U_k lie between ln(20/11) and ln2; no strict factor-two risk drop is possible. The separation is consequently not a result about first-halving exact anchors.

## 7. Physical risks, buffers and costs

For any E in any history, the actual current adjacent A,B and actual re-split A',B' have risks
\[
 R(P),\quad R(P^-)=R(P)-r(A)-r(B)+r(A\cup B),\quad
 R(P')=R(P)-r(A)-r(B)+r(A')+r(B').
\]
Buffer creation serves P. True merged routing, old-cell releases and report preparation serve P^-. Re-split commits P'. S serves its old state until the refinement commits. These are actual TOTAL risks, including the internal atom entropy and outside-cell risk.

Every stage entry and E/S/buffer service state in stage k→k+1 uses the original U_(k+1)>0, including the true temporary lower-cell-count merge. Initial P2 alone uses U2. Every such service state is an actual deterministic partition, so this particular source satisfies (14) even during merges; this is a consequence, not a newly imposed transient ceiling.

The lower proof includes arbitrary legal E/S order and the whole W≤K+1 class. If E acts on q complete cells, its actual resident sequence remains q,q+1,q+1,q,q−1,q,q. The accepted exact-path witness uses q=K−1 before S and W≤K. The pure-S witness has k resident cells until its split commits and then K=k+1; it uses no E buffer. Both close transactions at every output, preserve permanent ordered identities and use exactly N−3 total splits. There is no free reset, copied model, old-token deletion or uncharged replacement.

The explicit rational epsilon is not a numerical experiment. Certification of tiny Shannon differences, all candidate comparisons, source access and normalization, prefix computation, precision, route selection and writes, refitting, reports, token records, logging and storage remain separate costs. Neither M_2=0 nor the exact-path existence theorem establishes low total computation or a neural-network implementation.

## 8. Consequences and limits

The finite-parameter source (1), its uniform signed remainder and global strict interval gaps, the original-U_k bridge, and the same-source path comparison establish the full requested separation. The accepted corridor tool is used with F_ex only.

This disproves a universal constant-mass guarantee for mechanisms that insist on exact optimality at every submitted capacity, even on these uniform affine near-half sources. It does not decide the universal absolute M_2 problem, refute the R5 first-halving strategy, reopen R10's excluded factor-two thick-grid route, or restore universal linear J. No matching asymptotic for M_ex or practical efficiency is asserted.

Scientific numerical evaluations, risk enumeration, scans, sampling, simulations, training, external searches, installations, paid actions and uploads are all zero. External originality, full historical final review and final practical quality/scale/total-cost obligations remain open. No successor or global-control/chat action is taken in this batch.

