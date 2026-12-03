# R13 participating-author proof: a polynomial accuracy obstruction

P09-R13-ACCURACY-MASS-TRADEOFF. Participating author, not the formal independent reviewer. This is the first stable written author baseline. No earlier version of this file was written. Any later revision requires notifying the root author first so that these actual original bytes can be preserved.

The designated live `research/continuous_20261012/STOP.json` was absent at entry and immediately before creation. The five frozen inputs were read: QUESTION, OPERATION_PROTOCOL, QUALITY_ADDENDUM, DISPATCH and DISPATCH_MESSAGE. The only write by this author is this file in the current round.

## 1. Complete negative endpoint

For every integer \(T\ge3\), define the actual finite source and the output accuracy by
\[
 N=T!,\qquad m_i=\frac1N,\qquad
 a=\frac1{100T^2},\qquad
 x_i=\frac12+\frac aN\left(i-\frac{N+1}{2}\right),\qquad
 \boxed{\varepsilon=a^4=\frac1{10^8T^8}}.
 \tag{1}
\]
The posteriors are strictly increasing and belong to \((0,1)\); all masses are positive and sum to one. Also \(N\ge6\), \(2\le T\le N-1\), and \(0<\varepsilon\le1/2\). All entropies and logarithms below use the natural base, and the original internal entropy is always retained in TOTAL risk.

For this source, every actual complete history in the frozen class satisfies
\[
 \boxed{\quad
 M(\sigma)>\frac{T-2}{8},\qquad
 \inf_{\sigma\in\mathcal F_{1+\varepsilon}(\mu_T)}M(\sigma)
 \ge\frac{T-2}{8}.
 \quad}
 \tag{2}
\]
The class is nonempty and contains a finite actual legal history, as recorded in Section 6. Consequently
\[
 \boxed{
 \frac{\inf_{\sigma\in\mathcal F_{1+\varepsilon}(\mu_T)}M(\sigma)}
 {\ln(2/\varepsilon)}
 \ge
 \frac{T-2}{8\,[\ln(2\cdot10^8)+8\ln T]}
 \longrightarrow\infty.}
 \tag{3}
\]
Thus no absolute constant in the proposed logarithmic upper bound exists, already on the allowed uniform-mass subdomain. This refutes the guarantee over arbitrary positive masses. No claim about arbitrary nonuniform action counts is needed or restored.

This is not the inherited exact-output forcing argument. The outputs below may be any \((1+\varepsilon)\)-qualified partitions. They need not equal the comparison grids, and those grids need not attain the original \(U_k\). The argument uses stable proximity to coarse mass grids at the capacities \(k=2,\ldots,T\), with an accuracy polynomial in \(T^{-1}\).

## 2. Uniform actual Shannon-risk expansion

For \(|t|\le1/20\), write
\[
 h(1/2+t)=\ln2-2t^2-\rho(t),\qquad
 0\le\rho(t)\le2t^4.
 \tag{4}
\]
For completeness, \(\rho\) is even, vanishes with its first derivative at zero, and
\[
 \rho(t)=\int_0^{|t|}(|t|-s)\frac{16s^2}{1-4s^2}\,ds
 \le\frac{400}{297}t^4\le2t^4.
\]
This is an actual finite-parameter inequality, with the same signed remainder as the accepted R11 entropy calculation. Here every atom and cell mean lies within \(a/2<1/20\) of \(1/2\).

Let \(P\) be any continuous exactly-\(k\)-cell partition. Write its positive integer cell lengths as \(n_1,\ldots,n_k\), its cell masses as \(p_j=n_j/N\), and its centered index means as
\[
 c_j=\frac1{n_j}\sum_{i\text{ in cell }j}\left(i-\frac{N+1}{2}\right).
\]
The actual cell posterior is \(1/2+ac_j/N\). The elementary within-cell second-moment identity gives
\[
 \sum_{j=1}^k n_jc_j^2
 =\frac{N(N^2-1)}{12}
  -\sum_{j=1}^k\frac{n_j(n_j^2-1)}{12}
 =\frac{N^3-\sum_jn_j^3}{12}.
\]
Therefore (4) gives the exact representation
\[
 \boxed{
 R(P)=\ln2-\frac{a^2}{6}
       +\frac{a^2}{6}\sum_{j=1}^k p_j^3-\mathcal E(P),
 \qquad0\le\mathcal E(P)\le\frac{a^4}{8}.}
 \tag{5}
\]
Indeed \(\mathcal E(P)=\sum_jp_j\rho(ac_j/N)\le2(a/2)^4\). No partition enumeration or numerical evaluation enters this uniform bound.

Every \(k\in\{2,\ldots,T\}\) divides \(N=T!\). Let \(B_k\) denote the feasible interval partition into \(k\) blocks each of length \(N/k\). Its cuts have mass coordinates
\[
 G_k=\{1/k,2/k,\ldots,(k-1)/k\}.
\]
The original unrestricted at-most-\(k\) optimum always satisfies
\[
 U_k\le R(B_k)\le\ln2<1.
 \tag{6}
\]
The first inequality is just feasibility. No exact-optimality or uniqueness assertion for \(B_k\), and no change to the original denominator, is involved.

## 3. Every qualified output is close to the coarse grid

Take any continuous \(k\)-cell output satisfying \(R(P)\le(1+\varepsilon)U_k\), with \(2\le k\le T\). By (6),
\[
 R(P)-R(B_k)\le\varepsilon R(B_k)\le\varepsilon.
\]
Subtracting (5) for \(P\) and \(B_k\), and retaining the sign of the remainder, yields
\[
 \Delta_k:=\sum_jp_j^3-\frac1{k^2}
 \le\frac{6\varepsilon}{a^2}+\frac{3a^2}{4}.
 \tag{7}
\]
Set \(e_j=p_j-1/k\), so \(\sum_je_j=0\). The exact identity
\[
 \Delta_k
 =\sum_j(p_j-1/k)^2(p_j+2/k)
 \ge\frac2k\sum_je_j^2
 \tag{8}
\]
in particular confirms that \(\Delta_k\ge0\).

Let \(\alpha_j=\sum_{i=1}^jp_i\), \(j=1,\ldots,k-1\), be the actual cut mass coordinates, and define their total displacement from the grid by
\[
 D_k(P)=\sum_{j=1}^{k-1}|\alpha_j-j/k|.
\]
Cauchy--Schwarz followed by (7)--(8) gives
\[
 \begin{aligned}
 D_k(P)
 &=\sum_{j=1}^{k-1}\left|\sum_{i=1}^je_i\right|
 \le k^{3/2}\left(\sum_i e_i^2\right)^{1/2}\\
 &\le k^2\sqrt{\Delta_k/2}
 \le k^2\sqrt{\frac{3\varepsilon}{a^2}+\frac{3a^2}{8}}.
 \end{aligned}
 \tag{9}
\]
Since \(\varepsilon=a^4\) and \(k\le T\), (1) implies
\[
 \boxed{
 D_k(P)\le\sqrt{\frac{27}{80000}}<\frac1{48}.}
 \tag{10}
\]
The final comparison is the integer inequality \(27\cdot48^2=62208<80000\), not a numerical risk computation. The estimate covers every qualified output, including every possible free initial \(P_2\).

## 4. Permanent-token transport and a stable grid obstruction

Fix one arbitrary history in the full allowed class. Let its actual output cut coordinates at capacities \(k\) and \(k+1\) be
\[
 \alpha_1<\cdots<\alpha_{k-1},\qquad
 \beta_1<\cdots<\beta_k.
\]
Every token present at the first output survives at the second output and occupies a distinct target site. Order cannot change, so its actual target assignment has the form
\[
 j\mapsto\pi(j),\qquad
 \pi:\{1,\ldots,k-1\}\hookrightarrow\{1,\ldots,k\}
 \text{ strictly increasing}.
\]
For uniform masses, moving a token from original gap \(b\) to gap \(d\) costs exactly \(|d/N-b/N|\). The triangle inequality along each starting token's entire actual trajectory, and disjointness of the E events attached to distinct tokens, imply that the actual stage cost \(M_k\) satisfies
\[
 M_k\ge\sum_{j=1}^{k-1}|\alpha_j-\beta_{\pi(j)}|.
 \tag{11}
\]
All repeat movement, reversals and returns are included in the left side. E moves of the newly born token can be omitted from this lower bound but remain charged in the actual cost. No E-before-S or monotonicity restriction is imposed on the history.

Perturbing both endpoints in (11) gives
\[
 \begin{aligned}
 M_k
 &\ge\sum_{j=1}^{k-1}\left|\frac jk-\frac{\pi(j)}{k+1}\right|
      -D_k(P_k)-D_{k+1}(P_{k+1})\\
 &\ge\sum_{j=1}^{k-1}\min_{1\le s\le k}
         \left|\frac jk-\frac{s}{k+1}\right|
      -D_k(P_k)-D_{k+1}(P_{k+1}).
 \end{aligned}
 \tag{12}
\]
For the target perturbations, only the subset indexed by \(\pi\) is used; its sum is at most the full \(D_{k+1}\). Thus extra target cuts cannot bypass the estimate.

For every \(j=1,\ldots,k-1\), the two nearest target sites are the actual cuts \(j/(k+1)\) and \((j+1)/(k+1)\). Neither a virtual endpoint nor a free deletion is used. Hence
\[
 \sum_{j=1}^{k-1}\min_{1\le s\le k}
       \left|\frac jk-\frac{s}{k+1}\right|
 =\frac1{k(k+1)}\sum_{j=1}^{k-1}\min\{j,k-j\}
 =\frac{\lfloor k^2/4\rfloor}{k(k+1)}
 \ge\frac16\qquad(k\ge2).
 \tag{13}
\]
The finite sum is the elementary even/odd triangular-sum identity. For even \(k\ge2\), the last inequality is equivalent to \(k(k-2)\ge0\); for odd \(k\ge3\), it is equivalent to \((k-3)(k+1)\ge0\).

Apply (10) at both capacities in (12). For every \(k=2,\ldots,T-1\),
\[
 \boxed{\quad M_k>\frac16-\frac1{48}-\frac1{48}=\frac18.\quad}
 \tag{14}
\]
This is an all-output, all-history lower bound with a genuine nonzero accuracy tolerance.

## 5. Summing costs on the same complete history

The stages \(2\to3,3\to4,\ldots,T-1\to T\) are disjoint chronological intervals of this same history. Output transactions are complete, so an E cannot straddle two such stage intervals. Summing (14), with all later costs nonnegative, gives
\[
 M(\sigma)\ge\sum_{k=2}^{T-1}M_k>\frac{T-2}{8}.
\]
Because \(\sigma\) was arbitrary, this proves (2). The lower bound includes every once-chosen qualified free initial state, every qualified output sequence, every legal birth site, every finite E/S order and every allowed return or rollback. It does not splice favorable pieces of different histories.

Taking the infimum turns the strict pointwise bound into the non-strict bound stated in (2). Equation (3) follows from the explicit \(\varepsilon\) in (1) and the elementary fact \(T/\ln T\to\infty\). Along this source family the certificate is equivalently of order \(\varepsilon^{-1/8}\), which is strictly stronger than the requested logarithmic obstruction. No claim of a matching lower exponent is made.

## 6. Nonemptiness, complete paths and the unchanged physical protocol

The accepted original-denominator interval-optimum fact and complete exact-path existence are already recorded in R11 AUTHOR_EXACT_PATH_LOWER §§4--5 and R12 THEORY §§3--4. They apply to every finite positive-mass strictly ordered interior source, including (1). In particular, a continuous exactly-\(k\) original optimum exists for each required \(k\), and one finite complete history of such exact outputs exists with exactly one S per stage and \(W\le K\). It belongs to the present class because exact outputs satisfy \(R(P_k)=U_k\le(1+\varepsilon)U_k\).

A direct reachability description also suffices here. Choose one actual exact interval optimum as the free \(P_2\), and choose an exact interval target at each succeeding capacity. Map the current ordered tokens to any order-preserving subset of the target cuts, move right-going tokens from right to left and then left-going tokens from left to right, and finally add the one unmatched target cut by S. A token target remains strictly between its current neighboring tokens when that move occurs, so every nontrivial move is a legal adjacent merge/re-split E. The right-moving pass cannot be obstructed by a left-moving right neighbor: that neighbor's ordered target is larger than the mover's target and smaller than its own current site. The analogous ordered-target argument justifies the left-moving pass after the right pass. The unmatched cut is inserted after the transport, so it presents no obstacle. All intermediate costs are finite because there are finitely many atoms and tokens. This is an existence specification; the lower bound never assumes that its arbitrary input history follows it.

Before the stage's S there are \(K-1\) complete cells. The ordinary one-buffer E implementation has maximum residence \(K\), within \(K+1\); after transport the S reaches \(K\) complete cells. All outputs release their temporary buffers. There are exactly \(N-3\) S actions, and the history proceeds through every capacity to \(N-1\), including those outside the lower-bound anchor range.

For every actual E, retain the mandatory original TOTAL reports
\[
 R(P),\qquad
 R(P^-)=R(P)-r(A)-r(B)+r(A\cup B),\qquad
 R(P')=R(P)-r(A)-r(B)+r(A')+r(B').
\]
Buffer creation serves the old state; true merged routing, retiring the old cells and report preparation serve the merged state; re-split submission serves the new state. S serves its old state until the refinement commits. Initial \(P_2\) uses original \(U_2\), and immediately on entering every stage all inherited, merged, buffered and final states use the original new-stage \(U_K\). No compressed denominator or smaller-cell denominator is substituted. Since \(H_0=\sum_im_i h(x_i)>0\), all these original denominators are positive.

The lower-bound argument imposes no transient risk ceiling, no stricter residence rule on arbitrary histories, and no constraint on J. The exact witness merely certifies a nonempty finite feasible class. No token is deleted, replaced, copied or renamed, and repeated physical crossing remains charged.

## 7. Difference from the older unsuccessful lower routes

The inherited R11 fine-grid source forces exact outputs at capacities \(N/l\) and has a finite atom-scale gap. Choosing an output accuracy below that gap directly inherits its exact lower bound, but its logarithmic inverse accuracy can grow at least as fast as that lower certificate. That direct inheritance alone does not settle this round and is not used for (2).

The present source has posterior width depending polynomially on the number of coarse capacities, rather than the R11 width determined by a high power of \(N\). It only compares qualified outputs to feasible equal-mass grids, uses the cubic stability bound (8)--(10), and transfers a positive grid transport cost through a quantitative perturbation estimate. The factorial \(N\) supplies divisibility; it does not enter \(\varepsilon\). Consequently the cost certificate grows linearly in \(T\), while \(\ln(2/\varepsilon)\) grows only as \(\ln T\).

R9's nonuniform factor-two forcing construction primarily gives action obligations and has highly concentrated mass. It does not provide the thick weighted transport needed here and is not invoked as a mass lower bound. R12's factor-two mass theorem and the stated direct \(O(\varepsilon^{-2})\) retuning remain compatible with this negative logarithmic result.

## 8. Provenance and cost ledger

Read scope: the five frozen R13 inputs; R12 COORDINATOR_ACCEPTANCE and THEORY; R11 AUTHOR_EXACT_PATH_LOWER and the relevant finite entropy calculation in AUTHOR_ENTROPY_GRID; R9 AUTHOR_GLOBAL_TOKENS. No old delivery was modified. The signed entropy remainder and permanent-token triangle principle are established proof tools; the new content here is the coarse-output stability lower bound at polynomial accuracy and its full-path implication (2)--(3).

The source description, prefix statistics, exact original optima, precision, candidate evaluation and rejection, chosen target assignments, refitting, route writes, reports, permanent-token records, logs and storage remain separate computational costs. The choice \(N=T!\) may be computationally large and is used solely for an analytic finite counterexample. Nothing here establishes an efficient optimizer, low total computation or a neural-network benefit.

Scientific numerical runs, risk evaluations, candidate enumeration, scans, sampling, simulation, training, external search, installation, payment, upload, global-control changes and messages to other user chats: all zero. Internal author coordination messages only were sent. Formal independent review by this author: zero. No later round was opened.
