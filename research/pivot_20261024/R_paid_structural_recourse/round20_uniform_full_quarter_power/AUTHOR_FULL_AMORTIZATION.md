# R20 author: a complete entropy-dependent bound and the unresolved joint estimate

Author /root/r20_full_amortization. Collaborating author derivation, not an independent formal review. This appendix proves a full-history bound with explicit dependence on H0, conditional only on the uncapped actual batch theorem proved by the companion exchange author. It does not establish either frozen R20 endpoint.

The actual early development file DEVELOPMENT_AMORTIZATION_01.md has been preserved separately without rewriting. Its weaker geometric-level curve calculation is not promoted as a new final counterexample; the source companion gives the stronger true-source obstruction in its own proof.

## 1. Precise result and dependencies

For every frozen uniform finite source, every 0<epsilon<=1/2, and its original positive intrinsic entropy H0, the new uncapped batch theorem implies the existence of one original complete qualifying history satisfying
\[
 \boxed{
 M_{\rm full}<
 \sqrt{\frac{5\pi}{2}}\,(\epsilon H_0)^{-1/4}
 <3(\epsilon H_0)^{-1/4}.}
 \tag{A1}
\]
All stages from one free exact P2 through N-1 are included. There is no unpaid prefix, entry, scale transition or later repeated movement. In particular, for any prescribed entropy floor H0>=h_*>0, the same construction gives
\[
 M_{\rm full}<3h_*^{-1/4}\epsilon^{-1/4}.
 \tag{A2}
\]
The coefficient in (A1) is not the required absolute coefficient multiplying epsilon^(-1/4): H0 is allowed to vanish with the source. Thus (A1)-(A2) are strict partial results for the frozen question.

The physical module used is the following new companion theorem, to be included in the same sole formal review. From any fixed actual exact a-cell optimum P and any b>a, b<=N-1, it selects an exact b-cell target Q and executes one real batch, using the old permanent tokens, with mass at most 1/2. At every completed intermediate capacity a+j its risk is at most
\[
 (1-j/(b-a))U_a+(j/(b-a))U_b.
 \tag{A3}
\]
There is one S per stage; E actions precede that S; W<=K; the same actual exact Q and token identities are inherited by the next batch. This module has no cell-size restriction. Its new proof must handle arbitrary long runs of target cuts, not invoke the accepted triple-cell module without proof.

The supporting mathematical value property is that original U_k equals the continuous exact-k optimum and is discretely convex. Both are proved below for completeness. The only prior proof excerpt actually read by this author was R17 THEORY.md, Section 2 through the beginning of Section 3, for the actual-cell Fisher bound and the already identified fixed-interface budget issue. The cell estimate needed here is reproved directly.

## 2. A true-cell Fisher estimate and an absolute original-curve envelope

Let
\[
 \theta_i=\arcsin\sqrt{x_i}\in(0,\pi/2).
\]
For a nonempty actual cell C of original mass w, posterior extrema a,b, and mean p, define its excess over its original atoms' intrinsic entropy by
\[
 G(C)=r(C)-\sum_{i\in C}m_i h(x_i).
\]
Then
\[
 0\le G(C)\le w(\theta_{\max C}-\theta_{\min C})^2.
 \tag{A4}
\]
For a singleton this is equality at zero. For a<b, take the auxiliary Bernoulli report q=(a+b)/2. The fitted mean report minimizes average KL, so
\[
 G(C)/w
 \le \mathbb E_C D_{\rm KL}({\rm Ber}(x)\Vert{\rm Ber}(q))
 \le\frac{\mathbb E_C(x-q)^2}{q(1-q)}
 \le\frac{(b-a)^2}{(a+b)(2-a-b)}.
\]
The middle inequality is KL<=chi-square, obtained directly from log t<=t-1. Also
\[
 \begin{aligned}
 &(\sqrt b-\sqrt a)^2+
   (\sqrt{1-a}-\sqrt{1-b})^2\\
 &\quad=(b-a)^2
 \left[
  \frac1{(\sqrt a+\sqrt b)^2}
  +\frac1{(\sqrt{1-a}+\sqrt{1-b})^2}
 \right]\\
 &\quad\ge
 \frac{(b-a)^2}{(a+b)(2-a-b)},
 \end{aligned}
\]
where the last step uses (sqrt u+sqrt v)^2<=2(u+v) in both terms. The displayed square-distance sum is
\[
 4\sin^2((\theta_{\max C}-\theta_{\min C})/2)
 \le(\theta_{\max C}-\theta_{\min C})^2.
\]
This proves (A4) for the exact original finite source, without splitting or replacing atoms.

For each mathematical capacity 1<=k<=N, divide [0,pi/2] into k equal angular intervals, choose a fixed convention at their endpoints, and group the original atoms according to their interval. Empty groups are omitted. This is a continuous original partition with at most k cells, each angular span at most pi/(2k). If necessary, add original cuts to reach exactly k cells; refinement cannot increase entropy risk. Original optimality and (A4) give
\[
 f_k:=U_k-H_0\le\frac{A}{k^2},\qquad A=\frac{\pi^2}{4}.
 \tag{A5}
\]
Also f_k>=0 and f_N=0.

The angular bins are mathematical competitors only. The actual history does not install these boundaries for free or retain a fixed angular grid. All its physical exact anchors are supplied from the current state by the companion batch theorem.

## 3. Supporting original value convexity

The original unrestricted at-most-k optimum has an exact continuous representative. Fix the reports of any original optimum. Each report's cross-entropy loss is affine in the posterior x, with slope strictly ordered by the report. A minimizing assignment can therefore be selected interval-valued along the ordered source. Refitting cannot increase risk. If the number of nonempty cells were less than k<=N, some nonsingleton cell with distinct posteriors could be split with strictly smaller risk, contradicting optimality. Hence the resulting optimum has exactly k cells.

For three consecutive nonempty blocks, the true interval risks satisfy the strict Monge inequality
\[
 c(s,t)+c(u,v)>c(s,v)+c(u,t),
 \qquad s<u<v<t,
 \tag{A6}
\]
where c(u,v) is the original risk of atoms (u,v]. One proof writes the three ordered block means as alpha<beta<gamma and varies the two positive outer masses with middle mass fixed. For their entropy perspective, the mixed derivative is
\[
 \frac{h''(z)}{m_{\rm total}}(\alpha-z)(\gamma-z)>0.
\]
Integrating over the outer masses gives (A6). These real variables prove the inequality and do not create a physical atom-splitting operation.

Take exact continuous optima with k-1 and k+1 cells, with cut lists
\[
 0=A_0<\cdots<A_{k-1}=N,\qquad
 0=B_0<\cdots<B_{k+1}=N.
\]
For 0<=i<=k-1 the sequence e_i=B_(i+1)-A_i starts positive and ends negative. If an internal e_i is zero, exchange the suffixes at that common vertex; the two resulting paths each have k edges and the same combined cost. Otherwise some adjacent e_i>0>e_(i+1), so
\[
 A_i<B_{i+1}<B_{i+2}<A_{i+1}.
\]
Uncross these two nested edges into (A_i,B_(i+2)) and (B_(i+1),A_(i+1)), and exchange the suffixes. Each resulting partition has exactly k cells; (A6) lowers their combined cost. Therefore
\[
 2U_k\le U_{k-1}+U_{k+1}.
 \tag{A7}
\]
The comparison paths are not executed for free.

Thus f_k is decreasing and discretely convex. Put
\[
 d_k=f_k-f_{k+1}\ge0,
\]
which is nonincreasing in k. For every even a>=2 in range, (A5) implies
\[
 \frac a2d_a
 \le\sum_{j=a/2}^{a-1}d_j=f_{a/2}-f_a
 \le f_{a/2}\le\frac{4A}{a^2},
\]
and hence
\[
 d_a\le\frac{8A}{a^3}.
 \tag{A8}
\]
When a=2, the mathematical value f_1 is used in this inequality only. The actual free initial state is P2, and no physical output or service denominator at capacity one is introduced.

## 4. A finite chord count

For a convex decreasing finite integer sequence f, let E(u,v) be the largest chord error over integer t in [u,v]. Its exact interior formula is
\[
 \frac{(t-u)(v-t)}{v-u}
 \left[
 \frac{f_u-f_t}{t-u}
 -\frac{f_t-f_v}{v-t}
 \right].
\]
The bracket is nonnegative and no larger than d_u-d_(v-1), giving
\[
 E(u,v)\le\frac{v-u}{4}(d_u-d_{v-1}).
 \tag{A9}
\]

Fix delta>0 and a finite integer interval [a,b]. At each current u choose the farthest v<=b with E(u,v)<=delta, then restart at v. A unit interval always qualifies. If the chosen v is nonfinal and ell=v-u, maximality makes [u,v+1] inadmissible, so
\[
 \delta<\frac{\ell+1}{4}(d_u-d_v)
 \le\frac{\ell}{2}(d_u-d_v).
\]
The nonfinal lengths sum to at most b-a, and their slope drops telescope to at most d_a-d_(b-1). Cauchy-Schwarz yields
\[
 m_{[a,b]}\le
 1+\sqrt{\frac{(b-a)(d_a-d_{b-1})}{2\delta}}.
 \tag{A10}
\]
The final-interval, unit-interval and flat-slope cases are included. In particular, no monotonicity of all possible chord errors is assumed.

With delta=epsilon H0, an even a>=2 and b=min(2a,N-1)>a, equation (A8) gives
\[
 m_{[a,b]}\le1+\frac{2\sqrt A}{a\sqrt\delta}.
 \tag{A11}
\]
Every selected chord is physically implemented from its actual exact starting state by (A3). For every completed intermediate capacity k, its actual risk is at most
\[
 U_k+\delta\le(1+\epsilon)U_k,
 \tag{A12}
\]
since U_k>=H0. Each next anchor is exact, so the same fixed allowance does not accumulate across batches.

## 5. One complete paid schedule and its constant

Set
\[
 \delta=\epsilon H_0,\quad
 \alpha=\delta^{-1/4},\quad
 A=\pi^2/4,\quad
 c=\frac{\sqrt5\,A^{1/4}}2,\quad
 B=\sqrt A\,\alpha^2,\quad
 T=2\lceil c\alpha\rceil.
 \tag{A13}
\]
T is even and at least two. Because H0<=log2 and epsilon<=1/2, delta<1; the construction does not need any positive lower bound on H0.

Choose one free exact P2. Execute exact one-stage batches at every stage from capacity 2 through min(T,N-1). There are max(0,min(T,N-1)-2) such paid stages, and their total mass is at most that number divided by two. No earlier stage has been omitted. If N-1<=T, stop.

Otherwise the actual exact current anchor is a=T<N-1. If a>=B, go directly to the S-only ending below. While a<B and a<N-1, partition [a,min(2a,N-1)] by the finite chord rule and physically execute its batches. Retain each actual exact endpoint, including its token identities. If the band ends at N-1, stop. Otherwise it ends at 2a; double the next starting index. Every nonempty band starts at an even index.

If an actual exact anchor a>=B is reached before N-1, (A5) gives f_a<=delta. Thereafter use one S refinement per stage and no E. Risk cannot increase under refinement, so every remaining output has risk at most H0+delta<=(1+epsilon)U_k. Stop at N-1. The mathematical singleton value U_N=H0 is never output. This branch also covers T>=B immediately after the exact initial stages.

Let L be the number of bands actually used. If B/T<=1, L=0. Otherwise
\[
 L\le\lceil\log_2(B/T)\rceil\le B/T.
\]
The last inequality follows from m<=2^(m-1) for positive integers m. The reciprocal starting indices sum to at most 2/T.

Each implemented chord costs at most 1/2 by the companion physical module. From (A11),
\[
 \begin{aligned}
 M_{\rm full}
 &\le\frac{T-2}{2}+\frac L2+
       \frac{\sqrt A}{\sqrt\delta}\sum_{\rm bands}\frac1a\\
 &\le\frac{T-2}{2}
       +\frac{5\sqrt A}{2T}\alpha^2.
 \end{aligned}
 \tag{A14}
\]
If the initial stages stop early at N-1, the same expression only overestimates the fee; if no bands are used it likewise overestimates it. Thus all finite-N and threshold-order branches obey (A14).

Finally, T>=2c alpha and
\[
 \frac{T-2}{2}=\lceil c\alpha\rceil-1<c\alpha.
\]
The second term of (A14) is at most
\[
 \frac{5\sqrt A}{4c}\alpha=c\alpha.
\]
Consequently
\[
 M_{\rm full}<2c\alpha
 =\sqrt5\,A^{1/4}(\epsilon H_0)^{-1/4}
 =\sqrt{\frac{5\pi}{2}}(\epsilon H_0)^{-1/4}.
\]
The further bound by 3 uses pi<22/7<18/5. This proves (A1), including N=5,6 and arbitrary residue classes without a separate N-dependent prefix.

## 6. Same-history and physical accounting

Every exact unit-capacity step and every longer chord batch begins at the actual exact state reached previously. The one free P2 is selected once. The S-only ending refines that actual state. The risk bounds, token movement and mass charges therefore belong to the same complete history.

All original token identities persist. Each E is a genuine adjacent merge/resplit, with all original mass crossed in that movement charged. A token moved again in a later batch is charged again. Each stage performs its E actions before its single S. At new capacity K it starts each E with q=K-1 complete cells; the permitted true one-buffer lifecycle has resident counts q,q+1,q+1,q,q-1,q,q. The subsequent S gives K cells. Thus W<=K is within the original allowed K+1.

For each E on old cells A,B and new cells A',B', its actual service risks are
\[
 R,\qquad
 R^-=R-r(A)-r(B)+r(A\cup B),\qquad
 R'=R-r(A)-r(B)+r(A')+r(B').
\]
Buffer creation serves the old state. Merge commitment, releases and report preparation serve the merged state. Resplit commitment serves the new state. S serves the old state until refinement commits, and the refined state thereafter. Initial P2 uses U2; every later stage entry and every transient uses the original new-stage U_K. No extra instantaneous quality ceiling or J restriction is introduced.

There are exactly N-3 S actions over all paid stages. J is finite but no independent bound is asserted. The original all-history infimum is unchanged: the construction chooses exact anchors for this upper witness but does not forbid other qualified initial states, nonexact outputs or large cells.

## 7. Why the universal quarter-power target remains unresolved

Equation (A5) is absolute. It cannot simply be divided by H0 and declared a source-independent relative envelope. The same original source may have H0 arbitrarily small. The companion's strict finite-source plateau shows more strongly that no source-uniform vanishing function b(k) can bound (U_k-H0)/H0 at all capacities. That result concerns the value curve, not the mass cost of an actual complete history, and it does not supply the frozen negative endpoint.

A mass-sensitive argument would need to exploit the fact that expensive changes of the risk curve can occur in regions carrying very small original mass. The uncapped batch's global upper bound 1/2 ignores that information. Its more local chain-span charge is real, but a summable relation between those executed spans and the entropy budget has not been proved here.

The R17 analytic finite-forest coefficient
\[
 \sum_B w_B^{3/5}\ell_B^{2/5}\le C_0H_0^{1/5}
\]
suggests why a regional quarter-power budget could cancel H0. If ONE actual compatible region construction were available at a chosen allowance vector delta_B with sum delta_B<=epsilon H0, with real mass bounds of the form
\[
 M_B\le C_1w_B(\ell_B^2/(w_B\delta_B))^{1/4},
\]
then optimizing that same realized construction at
\[
 \delta_B\propto w_B^{3/5}\ell_B^{2/5}
\]
would yield the desired scale. This is the previously stated conditional algebraic interface, not a new theorem establishing its physical premises.

In particular, convenient angular bands, median cuts, a fixed P2 boundary or a forest frontier cannot be installed as free permanent interfaces. Freezing those cuts may lose the original Uk guarantee. The new batch moves exact anchors but does not automatically control the dual defect of retaining chosen barriers in later outputs. Repeating separate frontier certificates does not pay a chronological history, and optimizing budgets for a different fixed path would repeat the forbidden C1 quantifier error.

The unresolved obligation is therefore a jointly valid rule selecting actual interfaces, allowance vectors and subsequent original-risk comparisons while making the sum of actual repeated movement bounded by an absolute multiple of epsilon^(-1/4). No such rule or all-history divergent counterexample is claimed in this appendix.

## 8. Provenance and zero-execution boundary

Read all five frozen R20 inputs in full. The only prior scientific file opened by this author was research/pivot_20261024/R_paid_structural_recourse/round17_uniform_arbitrary_geometry/THEORY.md, via a targeted search and the bounded excerpt covering lines 18-110. That excerpt supplies context for the actual-cell bound and existing forest-budget gap; all analytic inequalities used for (A1) are proved above, except the new uncapped physical batch explicitly delegated to the current companion proof.

The author's geometric-scale thoughts were preserved in DEVELOPMENT_AMORTIZATION_01.md before this polished appendix. No prior-round file or frozen input was edited. No M70 or global control material was accessed.

Scientific numerical/source-instance/candidate evaluations, executed enumeration, parameter scans, simulation, training, external search, installation, payment and upload are all zero. Finite optimum, chord endpoint choice, rejection and route selection are mathematical constructions, not executed numerical experiments. Source reads, actual optimum/candidate evaluation and rejection, exact comparisons and precision, sorting, refits, risk reports, token records, route writes, logs and storage remain separate costs; existence is not an efficiency claim.

Live STOP was checked absent at intake and immediately before writing. This is the actual first write of this appendix. It remains unchanged pending the parent's byte archive and any explicitly recorded author revision. This author has neither commissioned nor conducted a formal independent review.
