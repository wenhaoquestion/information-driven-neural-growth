# R19: one actual quarter-power tail for the entire triple-cell phase

Task P09-R19-TRIPLE-CELL-PHASE. This main manuscript is the authors' complete positive proof, to be submitted with the three author appendices to the sole non-author formal review. Scientific numerical execution and external search are zero.

## 1. The theorem and the unchanged original class

Let N>=5, m_i=1/N and 0<x_1<...<x_N<1. Let h be natural-log binary entropy, H0=N^(-1) sum_i h(x_i)>0, and U_k the original minimum TOTAL risk over every deterministic, possibly noncontinuous, at-most-k partition. Put
\[
 k_0=\lceil N/3\rceil,\qquad D=N-1-k_0.
\]
Assume exactly the frozen premise: for every k0<=k<=N-1, U_k has an exact-k continuous representative whose cells contain at most three original atoms. No spatial symmetry, convexity of edge costs, entropy floor, endpoint separation, spacing, density, divisibility or fixed-boundary refinement premise is added.

For every 0<epsilon<=1/2 there exists one original complete qualifying history with
\[
 \boxed{
 M_{\rm tail}\le[1+2\sqrt{5\pi}]\,\epsilon^{-1/4}
 <9\,\epsilon^{-1/4}.}
 \tag{1}
\]
Here the actual tail begins after the completed k0 output and ends at N-1. Its actual prefix, including entry into the selected exact k0 state, satisfies
\[
 M_{\rm prefix}=0\quad(k_0=2,\ N=5,6),\qquad
 M_{\rm prefix}<\frac{(k_0-2)(k_0-1)}2\quad(k_0\ge3).
 \tag{2}
\]
There is no quarter-power claim for that prefix. All residues of N modulo three are included.

The original infimum nu retains all qualified free P2 choices, all qualified inherited k0 states and all allowed approximate outputs, including larger cells. Our proof chooses one member of this unchanged class. Thus (1) also bounds nu and excludes the frozen normalized-tail-divergence endpoint on this domain. General arbitrary-source complete-history quarter-power, square-root and static questions remain open.

The new physical ingredient is a bounded-cell exact-target exchange whose mixed-state risk is supermodular across shared old triples. Greedy CURRENT marginal gains then produce every intermediate output below an endpoint chord, while choosing each chain's cheaper legal direction bounds one whole batch by 1/2. This is not the R18 vertex-disjoint matching deletion argument.

## 2. True interval geometry and bounded-cell local convexity

Write c(u,v)=r((u,v]) for the true original risk of a nonempty interval. For s<u<v<t,
\[
 c(s,t)+c(u,v)>c(s,v)+c(u,t).
 \tag{3}
\]
A direct proof makes the source dependence explicit. Let the three consecutive nonempty blocks have means alpha<beta<gamma, with fixed middle mass b>0. For variable outer masses a,c>=0 set
\[
 \Psi(a,c)=(a+b+c)
 h\!\left(\frac{a\alpha+b\beta+c\gamma}{a+b+c}\right).
\]
With z the displayed mean,
\[
 \partial_a\partial_c\Psi
 =\frac{h''(z)}{a+b+c}(\alpha-z)(\gamma-z)>0.
\]
Integration over the actual positive outer masses gives (3). These continuous parameters prove an identity/inequality; they are not physical splitting of original atoms.

For an interval B of n original atoms, define W_B(j) as its minimum true risk over continuous exact-j partitions with cell lengths at most three. Its feasible range is ceil(n/3)<=j<=n. We need the constrained value sequence, not an unsupported transfer from unrestricted optima.

On that range,
\[
 2W_B(j)\le W_B(j-1)+W_B(j+1).
 \tag{4}
\]
To prove it, take two optimal interval paths with j-1 and j+1 edges. Whenever one edge (s,t) strictly contains an edge (u,v) of the other, replace them by (s,v),(u,t) and reconnect their suffixes. Both new edges are shorter than the old outer edge, so the at-most-three restriction is preserved. Total risk decreases by (3); the combined number of edges stays 2j, though separate counts may change. The positive integer potential
\[
 \sum_{\text{edges of both paths}}(v-u)^2
\]
decreases by 2(u-s)(t-v), so this comparison process terminates.

Original vertex multiplicities are preserved. Between consecutive common vertices at termination, exclusive vertices alternate colors: consecutive same-color vertices would give another strict nesting. Each such block's two local edge counts differ by at most one. Since the total is 2j, there are an even number of odd-difference blocks. Reorient half each way by exchanging complete subpaths at common vertices. The final two bounded-cell paths each have j edges and combined risk no greater than the initial pair. This proves (4). All comparisons remain mathematical, not free actual state replacements.

The same proof without the edge-length restriction proves discrete convexity of original continuous values. Original unrestricted U_k equals the exact continuous optimum: fixed Bernoulli report losses are affine in x with ordered slopes, so a minimum-loss assignment can be chosen interval-valued; refitting cannot increase risk. If fewer than k nonempty cells remained, strict concavity and distinct posteriors would make a split strictly improve risk. U_N=H0 is attained by all singletons. Hence the original U_k is decreasing and discretely convex on its full finite range. This standard supporting interface is not counted as new R19 science.

## 3. A fixed actual small-cell optimum has a compatible small-cell target

Fix an actual exact a-cell state P, with every cell of size at most three. Let b>a be a capacity admitting such an exact optimum. Among the finite nonempty collection of exact b-cell optima with the same size restriction, choose Q maximizing the number of common cuts with this fixed P. The current P is never replaced.

Decompose into blocks B between consecutive common endpoints (including 0,N), and write p_B,q_B for the local cell counts. Each restriction realizes W_B at its count: a better bounded-cell local restriction would improve the original global optimum at the same total count.

Every block satisfies q_B>=p_B. Indeed, if B is a deficit block and C a surplus block, put
\[
 g_B(j)=W_B(j-1)-W_B(j).
\]
Optimality of P and Q under the two opposite one-cell allocation transfers, and (4), give
\[
 g_B(q_B+1)\ge g_B(p_B)\ge
 g_C(p_C+1)\ge g_C(q_C)\ge g_B(q_B+1).
 \tag{5}
\]
All counts are feasible: the transfers stay between the original feasible p and q counts of their respective intervals. Thus all gains in (5) are equal. Transfer a Q cell from a surplus block into B at zero risk cost, retaining every common endpoint and the length bound. Repeat until its count reaches p_B; sufficient surplus always remains because b-a>0. Replace its local state by the actual P restriction, adding a previously missing P cut without losing any common cut. This contradicts maximal overlap. If q_B=p_B but restrictions differ, the same direct replacement contradicts maximal overlap. Thus every unchanged block has p_B=q_B=1, and each changed block has
\[
 d_B=q_B-p_B\ge1,\qquad \sum_Bd_B=b-a.
 \tag{6}
\]

We now prove the needed interlacing inside one changed block, with local counts p<q and no common internal cuts. Denote its path vertices by v_i (P) and w_j (Q). Read the exclusive cuts from left to right, marking P or Q. A height walk adds one at Q and subtracts one at P; it begins at 0 and ends at d=q-p.

A consecutive QQ or PP is a defect; its center height is the height after its first letter. If, for example,
\[
 v_i<w_j<w_{j+1}<v_{i+1},\qquad h=j-i,
\]
one strict uncrossing plus suffix exchange gives two bounded-cell paths of counts q-h,p+h and smaller combined cost. The analogous PP nesting has the same unordered counts. If h<=0 or h>=d, these counts are at least as separated as p,q, with the same sum. Convexity (4) then forces their optimal combined value to be at least W_B(p)+W_B(q), a contradiction. Therefore every defect has
\[
 0<h<d.
 \tag{7}
\]

A QQ defect followed later by a PP defect cannot have equal center height. Write the latter indices k,ell, so ell-k=j-i=h. Uncross both simultaneously and exchange the middle path portions. The resulting counts are
\[
 p+(\ell-k)-(j-i)=p,\qquad
 q+(j-i)-(\ell-k)=q.
\]
Both replaced nested edge pairs strictly reduce combined risk by (3), impossible at these exact counts. Every new edge is shorter than an old bounded outer edge. Adjacent affected edges cause only a zero-length middle path, which remains valid.

If a PP defect existed at height h, the walk must have reached h+1 earlier. Its last visit to h-1 before its first arrival at h+1 is followed by QQ centered at h, contradicting the preceding argument. Hence there is no PP. A word beginning P would force a QQ centered at 0 before first reaching height 1; a word ending P would force a QQ centered at d before first reaching d+1. Both contradict (7). Therefore the word begins Q, ends Q, and has no PP.

Since every old cell contains at most three atoms, it contains at most two exclusive Q cuts. There is no QQQ. Each QQ lies at the two interior gaps of an actual old triple. Splitting the word between every QQ yields exactly d alternating chains
\[
 q_0<p_1<q_1<\cdots<p_r<q_r,
 \tag{8}
\]
each with r old cuts and r+1 target cuts; r=0 is permitted. No cut belongs to two chains. The spans [q_0,q_r] are disjoint, separated by the old-triple QQ interfaces. Across blocks they are likewise disjoint.

This proves the bounded-cell fixed-current selection required for R19. Unrestricted R5/R6 geometry alone would not have guaranteed the needed bounded-cell endpoint; the feasible-range and length-preservation steps above are essential.

## 4. One batch: all mixed outputs, real token routes and chord risk

For any subset S of the chains, define the mixed partition P(S): retain all common cuts; on each unprocessed chain retain its old P cuts; on each processed chain replace them by all its Q cuts. It has a+|S| cells. Every cell is an old or target cell, except at a QQ interface inside an old triple, where its residual cell is a triple, a pair or a singleton. Thus all these mixed outputs are valid and have cell size at most three.

Any unprocessed chain can be implemented in one stage, regardless of which other chains are already processed. There are two actual routes for (8):

- Left route: move p_i to q_(i-1) in increasing i, then S at q_r.
- Right route: move p_i to q_i in decreasing i, then S at q_0.

Each moved token remains strictly between its current neighboring tokens. Outside-chain cuts stay outside the chain span whether they are still old or already target cuts. Inside, the stated move order keeps every target available. Each move is exactly one real adjacent E; the old permanent token is restored at its target. The final S creates the one missing target cut. For r=0, only S is needed. No token is deleted, relabeled, crossed or reset.

Under uniform masses the route charges obey
\[
 L=\frac1N\sum_i(p_i-q_{i-1}),\qquad
 R=\frac1N\sum_i(q_i-p_i),\qquad
 L+R=\frac{q_r-q_0}{N}.
\]
Choose the less expensive route separately for each chain. Its resulting P(S) is independent of that choice. Disjoint chain spans give the actual total batch mass
\[
 M_{\rm batch}\le \frac1{2N}\sum_{\rm chains}(q_r-q_0)
 \le\frac12.
 \tag{9}
\]
Each old token moves at most once in this batch; crossings in later batches are charged again.

It remains to select a chain order giving all intermediate quality certificates. Set F=-h and, for posterior values a<=b<=c, let J2,J3 be the unnormalized pair and triple Jensen excesses. The true-source inequality
\[
 J_3(a,b,c)\ge J_2(a,b)+J_2(b,c)
 \tag{10}
\]
holds for every convex F. Indeed, u=(a+b)/2, v=(b+c)/2 and m=(a+b+c)/3 satisfy b,m in [u,v] and b+3m=2u+2v. The affine chord of F over [u,v] dominates F, giving F(b)+3F(m)<=2F(u)+2F(v), which rearranges to (10).

Let the left/right chain indicators at one old triple be y,z. Contributions involving only one chain enter an affine function. The residual triple contribution has the four values
\[
 \phi(0,0)=r(abc),\quad
 \phi(1,0)=r(bc),\quad
 \phi(0,1)=r(ab),\quad
 \phi(1,1)=r(b).
\]
The omitted a or c atoms belong to selected target cells determined only by the corresponding one chain, explaining their affine contributions. The cross coefficient is
\[
 r(abc)+r(b)-r(ab)-r(bc)
 =\frac{J_3-J_2(a,b)-J_2(b,c)}N\ge0.
 \tag{11}
\]
There are no other interactions: every old cell not at such an interface depends on only one chain, and every target cell belongs to one chain. Thus S -> R(P(S)) is supermodular. Its gain
\[
 G(S)=R(P)-R(P(S))
\]
is submodular, with G(empty)=0 and G(all)=U_a-U_b.

For an unprocessed set of d-l chains, submodularity yields
\[
 \sum_{j\notin S}[G(S\cup\{j\})-G(S)]
 \ge G(all)-G(S).
 \tag{12}
\]
Choose a remaining chain with largest CURRENT marginal gain. Equation (12) shows that its gain is at least the remaining total gain divided by the remaining count. Induction gives
\[
 G(S_l)\ge\frac l d\,G(all),\qquad 0\le l\le d=b-a,
\]
even without assuming each possible marginal is nonnegative. Therefore every actually completed output of this batch satisfies
\[
 R(P(S_l))\le
 \left(1-\frac l d\right)U_a+\frac l d U_b.
 \tag{13}
\]
The endpoint is the chosen exact small-cell Q, with its actual inherited token identities. Equations (9),(13) are one simultaneous physical witness, not independent risk and movement certificates.

## 5. An entropy envelope for the original triple-cell value curve

For every adjacent original pair define
\[
 w_i=\frac{J_2(x_i,x_{i+1})}{N}.
\]
The only imported quantitative scientific inequality is the accepted R17 rank bound
\[
 w_{(t)}\le8\pi^2H_0/t^3,\qquad t\ge2,
 \tag{14}
\]
where ranks are nonincreasing. No bound for t=1 is asserted.

We prove the needed new triple comparison rather than treating a triple as two independent edges:
\[
 J_3(a,b,c)\le4[J_2(a,b)+J_2(b,c)].
 \tag{15}
\]
The scalar function sum_j z_j log z_j - S log(S/3) has Hessian diag(1/z_j)-11^T/S, positive semidefinite by Cauchy-Schwarz. Applying it to success and failure coordinates proves joint convexity of J3. Holding a,c fixed, its maximum over b in [a,c] is bounded by the larger repeated-endpoint value. With m=(2a+c)/3 and z=(a+c)/2=(3m+c)/4, convexity gives 4F(z)<=3F(m)+F(c), hence J3(a,a,c)<=2J2(a,c); the other endpoint is symmetric.

For completeness, for u,v>0,
\[
 \phi(u,v)=u\log u+v\log v-(u+v)\log((u+v)/2)
 =\int_0^\infty\frac{(e^{-ut/2}-e^{-vt/2})^2}{t^2}\,dt.
\]
The integral converges; its second u derivative is 1/u-1/(u+v), and value and first derivative vanish at u=v, proving the identity. Apply (A+B)^2<=2(A^2+B^2) to both Bernoulli coordinates to obtain J2(a,c)<=2[J2(a,b)+J2(b,c)]. This proves (15).

Define the mathematical curve
\[
 f_s=U_{k_0+s}-H_0,\quad 0\le s\le D+1;
 \qquad f_{D+1}=0.
\]
The last index is not a physical output. From one exact small-cell k0 representative, add the s globally largest pair-weight gaps if absent, and supplement arbitrary absent gaps to exactly s new cuts. For 1<=s<=D+1 this is feasible. Each remaining internal edge has rank greater than s. Equation (15) and the pair/singleton cases show that this comparison refinement has excess at most 4 sum_(t>s) w_(t). Original optimality and (14) give
\[
 0\le f_s\le\frac{16\pi^2H_0}{s^2},\qquad s\ge1.
 \tag{16}
\]
Only ranks t>=2 are used. This comparison partition is not a free actual state change.

The f_s are decreasing and discretely convex by Section 2. Put d_s=f_s-f_(s+1), nonincreasing. For even a>=2 in range,
\[
 (a/2)d_a\le f_{a/2}-f_a\le f_{a/2},
 \qquad
 d_a\le\frac{128\pi^2H_0}{a^3}.
 \tag{17}
\]

## 6. Finite chord selection and the actual C=9 schedule

Set delta=epsilon H0. For a convex decreasing integer sequence on [a,b], define E(u,v) as its maximal chord error over integer u<=t<=v. Starting at u, choose the farthest v<=b with E(u,v)<=delta and repeat. Unit intervals always qualify. For any chord,
\[
 E(u,v)\le\frac{v-u}{4}(d_u-d_{v-1}).
\]
Indeed the gap at interior t is
\[
 \frac{(t-u)(v-t)}{v-u}
 \left[\frac{f_u-f_t}{t-u}
       -\frac{f_t-f_v}{v-t}\right],
\]
whose bracket lies between 0 and d_u-d_(v-1). If a nonfinal accepted interval has length ell, its extension by one is rejected, so
\[
 \delta<\frac{\ell+1}{4}(d_u-d_v)
 \le\frac{\ell}{2}(d_u-d_v).
\]
The nonfinal lengths sum to at most b-a and their slope drops telescope to at most d_a-d_(b-1). Cauchy-Schwarz gives the finite count
\[
 m\le1+
 \sqrt{\frac{(b-a)(d_a-d_{b-1})}{2\delta}}.
 \tag{18}
\]
The one-interval, unit-length, flat-slope and truncated cases are included. No unproved monotonicity of all possible chord errors is assumed.

For even a>=2, b=min(2a,D)>a, equations (17),(18) give
\[
 m_a\le1+\frac{8\pi}{a\sqrt\epsilon}.
 \tag{19}
\]
Implement every selected chord by the fixed-current batch of Sections 3-4. Every intermediate output then has
\[
 R(P_k)\le U_k+\epsilon H_0\le(1+\epsilon)U_k.
 \tag{20}
\]
The endpoints are exact, physically inherited and of size at most three. Approximation errors therefore do not accumulate across batches.

Put
\[
 \alpha=\epsilon^{-1/4}>1,\quad
 B=4\pi\alpha^2,\quad
 T=2\lceil\sqrt{5\pi}\,\alpha\rceil.
 \tag{21}
\]
Use exact one-stage batches for the first min(T,D) tail stages. If D<=T, stop. Otherwise the actual exact anchor is a=T<D. While a<B and a<D, use (19) on [a,min(2a,D)], then inherit its exact endpoint and double a after a full band. Stop if D is reached. If a>=B before D (including T>=B), equation (16) gives f_a<=delta; use S-only refinement for all remaining stages through N-1. Its risk never increases and is at most (1+epsilon)H0<=(1+epsilon)U_k.

All active starts are even. If L bands are used, L<=max(0,ceil(log_2(B/T)))<=B/T and sum 1/a<=2/T. The elementary ceiling inequality follows from m<=2^(m-1) for m>=1. By (9),(19),
\[
 \begin{aligned}
 M_{\rm tail}
 &\le T/2+L/2+4\pi\alpha^2\sum_{\rm bands}1/a\\
 &\le T/2+10\pi\alpha^2/T\\
 &\le[1+2\sqrt{5\pi}]\,\alpha<9\alpha.
 \end{aligned}
 \tag{22}
\]
The last comparison uses pi<22/7<16/5. Early-stop branches only reduce the actual fee. This proves (1). The schedule selects and executes its own explicit tolerance and anchors; it does not minimize an unrelated fixed-history certificate.

## 7. The real prefix, resources and all physical service states

Choose the desired exact small-cell k0 state used to begin the tail. If k0=2, it is the one free initial P2, so the prefix is empty with exactly zero fee. This includes both N=5 and N=6. Otherwise choose one free exact P2 and exact continuous targets at every intermediate prefix capacity, ending at that chosen k0 state.

At each prefix step k->k+1 map the k-1 existing ordered tokens to the first k-1 target cuts. Move left-going tokens in increasing rank and right-going tokens in decreasing rank, omitting zero moves. A target remains strictly between its current neighbors because the target list is ordered. Then execute S at the last target gap. Each old token moves less than unit mass, so summing the actual fees gives the strict positive-prefix bound (2). Entry into k0 is included. The exact k0 state and all its actual tokens are inherited by the tail.

Every tail chain similarly has its real E actions before its one S. At a stage with new capacity K, q=K-1 complete cells precede each E. The one-buffer resident-count lifecycle is
\[
 q,\ q+1,\ q+1,\ q,\ q-1,\ q,\ q,
\]
followed eventually by S to K. Hence W<=K, within the unchanged W<=K+1 allowance. E is a real adjacent merge/resplit; every crossed original atom is charged, including later repeats.

For every such E report
\[
 R,\quad R^-=R-r(A)-r(B)+r(A\cup B),\quad
 R'=R-r(A)-r(B)+r(A')+r(B').
\]
Buffer creation serves the old state. Merge routing, old-cell releases and new-report preparation serve the actual merged state. Resplit commitment serves the new state. S serves the old state until refinement commits, then the refined state. Every output ends with transactions completed and buffers released. Every later stage entry and every transient uses the original new-stage U_K, regardless of its temporary number of cells; initial P2 alone uses U2. No transient risk ceiling or J bound is added.

There are k0-2 prefix S actions and D=N-1-k0 tail S actions, exactly N-3 in total. J is finite but not bounded separately. Source access, actual optimum and local/candidate selection, rejected chord endpoints, exact comparisons and precision, sorting and route choice, refits and risk reports, token records, routing writes, logs and storage remain separate costs. The existence proof does not assert efficient computation or neural-training performance.

## 8. Genuine scope expansion and auxiliary results

The source appendix proves a concrete obstruction to reducing R19 to R18. For N=6 and 0<t<=1/32, take
\[
 (1/4-t,\ 1/4,\ 1/4+t,\ 3/4-t,\ 3/4,\ 3/4+t).
\]
The two natural triples have total Jensen excess at most 64t^2/21<=1/336, using F''<=64/7 on [1/8,7/8]. Every continuous cell crossing the central gap has excess at least (1/2-2t)^2/6>=49/1536, using F''>=4 and Jensen-excess subset monotonicity. Since 49/1536>1/336, every original continuous optimum at capacities 2 through 5 respects that gap and therefore has cell size at most three. At capacity 3 the only all-pair tiling crosses the gap, so no pair representative is exact.

This is a real finite-source separation of the two premises, not a negative recourse example. Its fixed two-triple base admits an exact S-only history. More generally, if all original optima refine one fixed small-cell base (an additional assumption), inequality (10) makes each triple's local two gains nonincreasing; sorting all within-cell gains with predecessor ties gives an exact zero-E tail. The full theorem does not impose that additional fixed-boundary hypothesis.

The three author appendices give expanded proofs of the exchange, entropy schedule and these auxiliary source facts. All are included in the one stable review package. The proof never assigns arbitrary independent triple weights, changes the original benchmark, restricts the infimum to exact states, or outputs the auxiliary N-cell endpoint. Only the current R19 directory is written; old deliveries and frozen inputs remain unchanged, M69 is not touched, and no successor is opened.
