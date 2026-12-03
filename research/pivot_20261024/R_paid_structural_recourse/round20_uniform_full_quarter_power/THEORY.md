# R20: uncapped actual chord batches and the remaining full quarter-power gap

Task P09-R20-UNIFORM-FULL-QUARTER-POWER. Strict partial scientific result. Neither frozen endpoint is established.

All N>=5, original uniform masses 1/N, strictly ordered interior posteriors, original unrestricted noncontinuous at-most-k TOTAL minima U_k, H0>0 and 0<epsilon<=1/2 retain their frozen meanings. Every claimed history below is physically complete from one free qualified P2 through N-1. No small-cell, entropy-floor or geometric premise is imposed on the unconditional statements.

## 1. Results and precise limitation

We prove three new combined results.

**Uncapped actual batch.** From every fixed actual exact a-cell optimum P, 2<=a<b<=N-1, there is an exact target Q and one actual batch with
\[
 R(P_{a+j})\le(1-j/(b-a))U_a+(j/(b-a))U_b,
\quad
 M_{\rm batch}\le\frac1{2N}\sum_e(q_{e,r_e}-q_{e,0})\le\frac12.
 \tag{1}
\]
Every intermediate capacity is output by the same route; arbitrary cell lengths and arbitrarily long runs of target cuts are allowed. The actual endpoint and permanent token identities are inherited by later batches.

**Complete entropy-dependent bound.** For every source in the full frozen domain there exists one complete qualifying history with
\[
 \boxed{M_{\rm full}<\sqrt{5\pi/2}\,(\epsilon H_0)^{-1/4}
 <3(\epsilon H_0)^{-1/4}.}
 \tag{2}
\]
All prefix, entry, transition, ending and repeated movement are included. It gives a quarter-power bound on any prescribed entropy-floor class, but H0 is not bounded below in the frozen question. Thus (2) is not its positive endpoint.

**Risk-curve/physical-cost separation.** An explicit strict uniform family D_(m,epsilon), m>=8, simultaneously has
\[
 (U_k-H_0)/H_0\ge1/32
 \quad(2\le k\le\lfloor m/4\rfloor)
 \tag{3}
\]
and a complete actual qualified history with
\[
 M_{\rm full}\le(m-2)(m-1)^2\,2^{-2^{m+1}}
 <m^3\,2^{-2^{m+1}}\longrightarrow0.
 \tag{4}
\]
Hence no source-uniform vanishing relative value envelope exists. Yet this very obstruction family has vanishing full movement, so it is not a negative endpoint. For any epsilon_m down to zero, its normalized all-history infimum tends to zero.

The remaining problem is an entropy-sensitive bound on the sum of actual local chain spans across a complete qualified history, or a genuinely different all-history divergent source. No such bound or source is claimed. The R17 full target remains open after these results; this round is not its first formulation.

## 2. Supporting original geometry and fixed-current endpoints

For c(u,v)=r((u,v]), strictly ordered means and entropy concavity give
\[
 c(s,t)+c(u,v)>c(s,v)+c(u,t),\qquad s<u<v<t.
 \tag{5}
\]
For a direct proof, keep the positive middle block mass fixed and vary the two outer masses. If their means are alpha<beta<gamma and z is the pooled mean, the mixed derivative of the entropy perspective is
\[
 h''(z)(\alpha-z)(\gamma-z)/m_{\rm total}>0.
\]
Integrating over the two actual positive outer masses proves (5). These parameters are an analytic comparison, not physical atom splitting.

Original U_k equals an exact continuous value: fixing any optimal Bernoulli reports makes their assignment losses affine in x with ordered slopes. The minimum-loss assignment can be chosen interval-valued; refitting cannot increase risk. If fewer than k cells remain, strict concavity allows an improving split of a nonsingleton cell, a contradiction. Every local exact interval value V_B(j) is discretely convex. One proof uncrosses nested edges from optimal paths with j-1,j+1 edges using (5); the sum of squared integer edge lengths decreases, so the process terminates. Exclusive vertices then alternate between common vertices. Reorient half the odd-difference blocks each way to obtain two j-edge paths without larger combined risk. Thus
\[
 2V_B(j)\le V_B(j-1)+V_B(j+1).
 \tag{6}
\]

We use the accepted unrestricted fixed-current compatibility geometry, also reproved completely in AUTHOR_UNCAPPED_EXCHANGE.md Sections 2-3. Here is its count-preserving content. Choose an exact b-cell Q maximizing common cuts with the given actual P. Between consecutive common endpoints, local counts satisfy q_B>=p_B; equality means the restrictions coincide and both have one cell. A deficit B and surplus C would satisfy
\[
 g_B(q_B+1)\ge g_B(p_B)\ge g_C(p_C+1)
 \ge g_C(q_C)\ge g_B(q_B+1),
\]
where g(j)=V(j-1)-V(j). Optimality forces equality. Zero-cost transfers fill the deficit, then restoring the actual P restriction adds a common cut, contradicting maximum overlap. All original common endpoints are retained.

Each changed block has d=q-p>0. In its exclusive-cut word, write P for old and Q for target cuts. A QQ or PP defect at height h (Q counts minus P counts after its first letter) can be uncrossed into counts q-h,p+h with lower combined risk. Convexity (6) excludes h<=0 and h>=d. A QQ followed by PP at equal height permits a double uncrossing that retains exactly p,q counts and lowers risk, also impossible. The walk's last visit to h-1 before its first arrival at h+1 would supply such an earlier QQ for any PP. The same argument at heights 0,d excludes starting or ending P. Thus the word starts Q, ends Q and has no PP.

QQQ is permitted here. Split between EVERY QQ, including inside arbitrarily long Q runs. There are exactly b-a chains globally, each
\[
 q_0<p_1<q_1<\cdots<p_r<q_r,\quad r\ge0.
 \tag{7}
\]
Zero-P chains are single target cuts and still represent one required stage. Their spans are mutually disjoint. This endpoint selection fixes P throughout; no comparison transfer is a free execution.

## 3. The new uncapped risk identity and actual batch

For a set S of processed chains, let P(S) retain all common cuts, all old cuts in unprocessed chains, and all target cuts in processed chains. It is a genuine a+|S|-cell partition, regardless of cell length.

Introduce the mathematical common-refinement cut set
\[
 A(S)=P_{\rm cuts}\cup\bigcup_{e\in S}Q_e,\qquad H(S)=R(A(S)).
\]
This is an offline scalar risk comparison only. It is never installed, copied or counted as a free resident model.

Risk as a function of inserted cuts is supermodular. An absent cut t with current neighbors l<t<r has split gain
\[
 \Delta(l,r;t)=c(l,r)-c(l,t)-c(t,r).
\]
Moving l to l' inside (l,t) changes this gain by
\[
 \Delta(l,r;t)-\Delta(l',r;t)
 =c(l,r)+c(l',t)-c(l,t)-c(l',r)\ge0
\]
by (5); moving r inward has the same sign. Adding cuts therefore decreases split gains. Grouping the disjoint Q_e sets preserves the corresponding supermodular risk inequality: insert each chain's cuts in the same order into the two nested comparison sets.

For a processed chain, each p_i is the sole old cut between its consecutive target cuts q_(i-1),q_i. Both endpoints are in A(S), and no other chain has any cut inside that interval. Omitting this old cut in the scalar comparison therefore adds the constant
\[
 \tau_e=\sum_{i=1}^r
 [c(q_{i-1},q_i)-c(q_{i-1},p_i)-c(p_i,q_i)].
\]
It is independent of other chains and zero for r=0. Exactly,
\[
 \boxed{R(P(S))=H(S)+\sum_{e\in S}\tau_e.}
 \tag{8}
\]
Thus mixed risk is supermodular with no bound on interaction order. The old cut omission in this identity is not a physical deletion. This is the new step needed beyond R19's shared-triple expansion.

The gain G(S)=R(P)-R(P(S)) is submodular. Its remaining CURRENT marginals satisfy
\[
 \sum_{e\notin S}[G(S\cup\{e\})-G(S)]
 \ge G(all)-G(S).
\]
Choose the largest current marginal at each stage. If d=b-a, induction yields G(S_j)>=jG(all)/d. The induction coefficient on the previous G is (d-j-1)/(d-j)>=0, so no assumption on every candidate marginal's sign is needed. This gives the risk part of (1).

The real route for a chosen chain is either:
- Move p_i to q_(i-1) in increasing i, then one S at q_r.
- Move p_i to q_i in decreasing i, then one S at q_0.

All other chains' current cuts remain strictly outside this span. The alternating order makes every E destination lie strictly between current neighbors; the final S gap is available. A zero-P chain uses only S. Each E restores the SAME permanent token after a true adjacent merge/resplit. No token is actually deleted.

The two route charges are L=N^(-1)sum(p_i-q_(i-1)) and R=N^(-1)sum(q_i-p_i), with L+R=(q_r-q_0)/N. Choose the cheaper direction; both have the same risk-certified mixed endpoint. Disjoint spans prove (1), more locally
\[
 M_{\rm batch}\le\tfrac12\sum_{\text{changed }B}(|B|-2)/N.
\]
Every actual repeat in a later batch is paid again. Exact endpoints and actual identities are inherited. Taking unit batches from free exact P2 proves nonemptiness of the original complete class, but its elementary (N-3)/2 bound does not answer the frozen question.

## 4. Absolute Fisher envelope and the fully paid schedule

For theta=arcsin(sqrt x), an actual cell C of mass w and extrema a,b has Jensen excess
\[
 G(C)\le w(\theta_{\max}-\theta_{\min})^2.
 \tag{9}
\]
Here is a direct finite-source proof. Use auxiliary report q=(a+b)/2. The fitted report minimizes average KL, and log t<=t-1 gives KL<=chi-square, so
\[
 G(C)/w\le\frac{(b-a)^2}{(a+b)(2-a-b)}.
\]
This is at most
\[
 (\sqrt b-\sqrt a)^2+(\sqrt{1-a}-\sqrt{1-b})^2
 =4\sin^2((\theta_{\max}-\theta_{\min})/2)
 \le(\theta_{\max}-\theta_{\min})^2,
\]
using (sqrt u+sqrt v)^2<=2(u+v). A singleton has zero excess.

Equal angular bins, with empty bins omitted and original cuts added if necessary, are a mathematical exact-k competitor. Hence for 1<=k<=N,
\[
 f_k=U_k-H_0\le A/k^2,\qquad A=\pi^2/4.
 \tag{10}
\]
These bins are not installed physically. By (6), f_k is convex decreasing. Let d_k=f_k-f_(k+1). For even a>=2,
\[
 (a/2)d_a\le f_{a/2}-f_a\le f_{a/2},
 \qquad d_a\le8A/a^3.
\]

Fix delta=epsilon H0. On [a,b], successively choose the farthest integer chord endpoint whose maximum error above f is <=delta. Unit intervals qualify. The chord error is bounded by (v-u)(d_u-d_(v-1))/4. A nonfinal accepted interval of length ell rejects its one-step extension, so
\[
 \delta<\ell(d_u-d_v)/2.
\]
Lengths sum to at most b-a and these nonfinal slope drops telescope to at most d_a-d_(b-1). Cauchy-Schwarz gives
\[
 m_{[a,b]}\le1+
 \sqrt{\frac{(b-a)(d_a-d_{b-1})}{2\delta}}.
\]
For even a and b=min(2a,N-1)>a this is <=1+2sqrt(A)/(a sqrt(delta)). Flat, unit and truncated cases are included; monotonicity of all possible chord errors is not assumed.

Each selected chord is implemented by (1) from the actual inherited exact anchor. Its outputs obey R(P_k)<=U_k+delta<=(1+epsilon)U_k. Errors do not accumulate at exact endpoints.

Put
\[
 \alpha=(\epsilon H_0)^{-1/4},\quad
 c=\sqrt5 A^{1/4}/2,\quad
 T=2\lceil c\alpha\rceil,\quad B=\sqrt A\,\alpha^2.
\]
Choose one free exact P2 and pay all exact unit stages through min(T,N-1). If N-1 is reached, stop. Otherwise, while the exact current even anchor a<B, implement the chord bands [a,min(2a,N-1)], doubling after full bands. Stop if N-1 is reached. At an exact anchor a>=B, (10) makes f_a<=delta, so S-only refinement qualifies through N-1. The mathematical capacity N and f_1 used in a slope comparison are not physical outputs.

There are at most L<=B/T bands and sum 1/a<=2/T; if B/T<=1 there are none. Since every batch costs at most 1/2, the TOTAL actual fee, including all stages from capacity 2, is
\[
 M_{\rm full}\le (T-2)/2+\frac{5\sqrt A}{2T}\alpha^2.
\]
Early exits only reduce it. Now (T-2)/2=ceil(c alpha)-1<c alpha and T>=2c alpha, making the second term <=c alpha. Therefore M_full<2c alpha=sqrt(5pi/2)(epsilon H0)^(-1/4), proving (2). Since pi<22/7<18/5, its coefficient is <3. There is no unpaid N-dependent prefix, including for N=5,6.

## 5. A true strict uniform plateau and a vanishing-cost complete witness

Fix m>=8, 0<epsilon<=1/2, J=m+2 and
\[
 x_j=2^{-2^j},\quad n_j=2^{2^j-j},\quad
 \eta=\epsilon/2^J,\quad
 z_{j,l}=x_j(1+\eta l/(n_j+1)),
 \quad j=3,\ldots,J,\ 1\le l\le n_j.
 \tag{11}
\]
Let N=sum n_j and give every original z atom mass 1/N. Order by decreasing j then increasing l. Since eta<1/16 and x_(j+1)=x_j^2, all coordinates are distinct, strictly ordered and in (0,1/2). This directly specifies a uniform atomic source; it is not a claimed free replication of another model.

Put beta=17/16. Every cluster lies in [x_j,beta x_j]. Elementary entropy estimates give
\[
 m\log2/N\le H_0\le2m/N.
 \tag{12}
\]
For the upper bound, sum h(z)<=z(log(1/z)+1) over a cluster to obtain at most beta(log2+2^(-j))<2. For the lower bound, h increases on the source range and n_j x_j log(1/x_j)=log2.

Let F=-h. The Jensen excess of any cell dominates the sum of excesses of disjoint subsets in it, because each subset's Bregman sum at the cell mean is at least its own minimum. A whole adjacent-cluster union has unnormalized Jensen excess >1/4. To verify this, its between-means contribution increases with the larger mean and decreases with the smaller. Bound it below by means a=x_j,b=beta x_(j+1), counts A=n_j,B=n_(j+1). The failure-coordinate excess is nonnegative. With S=Aa+Bb=(1+beta/2)2^(-j)<1/4, the success-coordinate excess is at least
\[
 \log2-S\log(2+\beta)+\beta2^{-(j+1)}\log\beta
 >(1-2S)\log2>1/4.
\]
The first inequality uses A+B>=B; 2+beta=49/16<4 gives the strict bound.

In any continuous k-cell partition, its k-1 cuts spoil at most 2(k-1) adjacent-cluster edges: a cut inside one cluster touches at most two, a seam cut only one. At least m-2k+1 edges therefore have both entire clusters in one actual cell. An alternating edge-color class supplies a matching of at least half those edges. Their disjoint Jensen costs give
\[
 R-H_0\ge(m-2k+1)/(8N).
\]
Use an exact continuous representative of the original U_k and (12). For 2<=k<=floor(m/4), this proves (3). Thus no uniform b(k)->0 can bound relative excess.

Now prove that the SAME family is cheap physically. Let y be the mathematical comparison list replacing each z_(j,l) by x_j at the same index and mass. Write R^0,U_k^0,H0^0 only for scalar comparisons. No actual atom, state, report denominator or token is changed to this list.

All cell means remain in [x_J,beta x_3], where 0<h'(u)<=L=2^J log2. For EVERY partition, including noncontinuous ones,
\[
 0\le R(P)-R^0(P)\le
 \delta_*=\frac{\eta L}{N}\sum_{j=3}^J2^{-j}
 <\frac{\epsilon\log2}{4N}\le\epsilon H_0.
 \tag{13}
\]
Thus U_k>=U_k^0 and H0>=H0^0. For 2<=k<=m, the comparison optimum has a continuous exact whole-cluster representative Q_k: the affine-report assignment can assign all equal x_j to one minimizing report; if fewer than k groups remain, an intervening distinct-level seam can be split with strict improvement. On the ACTUAL source these same cuts satisfy
\[
 R(Q_k)\le U_k^0+\delta_*\le U_k+\epsilon H_0
 \le(1+\epsilon)U_k.
\]

Choose actual Q_2 as the one free initial state. At each k->k+1 through k=m-1, map the k-1 old ordered tokens to the first k-1 target seams: left movers in increasing rank, right movers in decreasing rank, then S at the last seam. Ordered targets keep each E legal. Every old and target seam index is at least n_J, the size of the first, dominant cluster. Hence no E crosses its atoms, and each moved token costs at most beta_rest=(N-n_J)/N. Repeats are included at every stage. The actual fee through Q_m is <=(m-2)(m-1)beta_rest/2.

At Q_m all clusters are separate, so R(Q_m)<=H0^0+delta_*<=(1+epsilon)H0. S-only refinement then qualifies through N-1. Since
\[
 \beta_{\rm rest}\le(m-1)n_{J-1}/n_J
 =(m-1)2^{1-2^{m+1}},
\]
the complete fee is (4). Every approximation output and actual transition uses the original strict source, and this is one whole history. For any epsilon_m down to zero, epsilon_m^(1/4)mu is bounded above by a quantity tending to zero. The plateau is consequently a method obstruction, not a negative endpoint.

## 6. Physical accounting for both complete witnesses

For the generic history in (2) and the explicit family history in (4), every E precedes its stage's single S. At new capacity K, q=K-1 complete cells follow the true one-buffer lifecycle
\[
 q,\ q+1,\ q+1,\ q,\ q-1,\ q,\ q,
\]
then S reaches K. Thus W<=K inside the original allowance K+1. Each E is an actual adjacent merge/resplit and restores the same permanent token. Every original mass crossed, including later repeats, is charged.

The actual risk reports are
\[
 R,\quad R^-=R-r(A)-r(B)+r(A\cup B),\quad
 R'=R-r(A)-r(B)+r(A')+r(B').
\]
Buffer creation serves the old state; merge routing, releases and report preparation serve the true merged state; resplit commitment serves the new state. S serves its old state until refinement and then the refined state. Every output completes transactions and releases the buffer. Initial P2 uses U2; all later entries and transients use original new-stage U_K, regardless of temporary cell count. No transient ceiling or J restriction is introduced.

Both histories output every k=2,...,N-1 with exactly N-3 S actions. J is finite, with no new global linear claim. The original infimum includes all qualified P2 and all allowed approximate large-cell outputs; selecting these witnesses does not restrict it. Common refinements, angular bins and collapsed comparison coordinates are scalar proof objects, never free physical models or source changes.

## 7. What remains unproved and actual development provenance

The unconditional batch eliminates the arbitrary-cell interaction obstruction. It does not make every batch cost 1/2, nor imply that counting scalar risk epochs counts paid mass. Result (3)-(4) makes that distinction explicit.

The uncapped route has a genuine local chain-span fee, but no proof here bounds its sum by C epsilon^(-1/4) independent of H0 over a complete qualified history. The R17 forest coefficient and budget optimization remain conditional: if a single actual construction at its chosen allocation obeyed
\[
 M_B\le C_1 w_B\left(\frac{\ell_B^2}{w_B\delta_B}\right)^{1/4},
 \quad
 \delta_B=\epsilon H_0
 \frac{w_B^{3/5}\ell_B^{2/5}}{\sum_Cw_C^{3/5}\ell_C^{2/5}},
\]
with correct original-risk comparisons, then the known coefficient bound would yield the desired scale. The actual interfaces, their later constraint defect, and the complete chronological fee are still missing. No arbitrary fixed angular, median or central cuts are installed, and no certificate for one unrelated path is minimized to claim another.

Three early development files and three actual appendix first writes are preserved. The amortization author identified a conditional-certificate mass-factor error before formal review; its actual first bytes were archived and correction A0 records the exact old/new bytes, hashes, offset and diff. It aligns the displayed historical conditional formula with R17; the new bound (2) is unchanged. This is an author-stage correction, not a formal-review correction.

Science execution, source-instance evaluation, enumeration, parameter scans, simulation, training and external search/install/payment/upload are all zero. Source reads, optimum and candidate selection/rejection, comparison precision, current-gain and chord evaluation, refits, risk reports, route choice, token records, routing writes, logs and storage remain separate costs. No efficiency, external originality or neural-training result follows.

This is a strictly partial delivery. The frozen absolute full quarter-power upper bound and the frozen all-history divergent lower family are BOTH unresolved. Only this R20 directory is written; old deliveries, frozen inputs, global controls and M70 remain untouched. No successor is opened.
