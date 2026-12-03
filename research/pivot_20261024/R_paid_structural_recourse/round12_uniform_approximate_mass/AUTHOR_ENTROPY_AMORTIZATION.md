# R12 entropy author: safe endpoint compression and a constant paid path

P09-R12-UNIFORM-APPROXIMATE-MASS. Participating author development and attack, **not a formal independent review**. This note addresses only the frozen uniform-mass domain. The final construction uses the maximal-safe-tail idea communicated by the upper author through the parent author; the proofs below independently spell out the entropy, capacity, timing, and physical-action checks.

The live `research/continuous_20261012/STOP.json` was absent at intake and again immediately before writing. Only this author file is written. Scientific numerical evaluations, enumeration, scans, simulations, training, external search, installation, and upload are all zero.

## 1. Claim and notation

Let the original source have \(N\ge5\), masses \(1/N\), and \(0<x_1<\cdots<x_N<1\). Keep natural-log binary entropy, original unrestricted deterministic at-most-\(k\) TOTAL minima \(U_k\), and
\[
H_0=\frac1N\sum_i h(x_i)>0.
\]

There is one actual complete path in the frozen original factor-two class with
\[
\boxed{M<16.}
\]
The proof retains every capacity through \(N-1\), one free initial two-cell choice, one actual S in every later stage, permanent ordered tokens, the original stage denominator \(U_K\), true E merge buffers, and every repeated mass charge. Exactness is imposed only on a fixed compressed source at selected anchors; it is not imposed on every original-capacity output.

For an interval \(A\), write \(H(A)=N^{-1}\sum_{i\in A}h(x_i)\) and
\[
G(A)=r(A)-H(A)\ge0.
\]
The empty interval has \(r=H=G=0\).

## 2. The endpoint entropy budget

Divide the atoms at \(1/2\). Among prefixes contained in \(\{x_i\le1/2\}\), choose a longest prefix \(L\) satisfying
\[
G(L)\le H_0/4.
\]
Among suffixes contained in \(\{x_i>1/2\}\), choose a longest suffix \(R\) with the same bound. A nonempty side always admits its one-atom endpoint, whose gap is zero. Empty sides have empty chosen tails. The two selected tails are disjoint. Every atom between them is retained separately as the core; let its left and right half-plane masses be \(\beta_L,\beta_R\), and put
\[
\beta=\beta_L+\beta_R,\qquad G=G(L)+G(R)\le H_0/2.
\]

The argument uses only finite maximal selection; it does not assume that a computational search is cheap. Gap monotonicity is also available: \(G(A\cup\{i\})-G(A)=r(A\cup\{i\})-r(A)-r(\{i\})\ge0\) for a contiguous endpoint extension. The unsafe one-atom extension below follows already from maximality.

### A tail bounded by \(z\le1/2\) has gap at most \(m(A)z\)

For all posteriors in \((0,z]\), write \(\mu\) for their weighted mean. Concavity and \(h(0)=0\) give \(h(x)\ge xh(z)/z\). Thus
\[
\begin{aligned}
\frac{G(A)}{m(A)}
&\le h(\mu)-\frac\mu z h(z)\\
&\le \mu\log(z/\mu)+\mu\\
&\le z.
\end{aligned}
\tag{1}
\]
For the middle inequality, use \(-(1-\mu)\log(1-\mu)\le\mu\) and drop the nonnegative term \(\mu(1-z)\log(1/(1-z))/z\). For the last inequality, \(u\mapsto u[1+\log(z/u)]\) is increasing on \(0<u\le z\). The right-tail statement follows by replacing \(x\) by \(1-x\).

### The remaining mass controls the logarithmic clock

Suppose \(\beta_L>0\), and let \(z\le1/2\) be the first excluded left-half posterior. Its addition to \(L\) is unsafe. By (1),
\[
H_0/4<G(L\cup\{z\})\le m(L\cup\{z\})z\le z,
\quad\text{so }H_0<4z.
\tag{2}
\]
All left-core atoms have posterior at least \(z\) and at most \(1/2\); therefore
\[
H_0\ge\beta_Lh(z)
\ge\beta_Lz\log(1/z),\qquad
H_0\ge\beta_Lz\log2.
\tag{3}
\]
Combining (2) and (3) yields
\[
\begin{aligned}
\beta_L\log\frac{\log2}{H_0}
&\le\beta_L\log\frac1z+\beta_L\log\frac1{\beta_L}\\
&<4+\beta_L\log\frac1{\beta_L}.
\end{aligned}
\tag{4}
\]
The same proof on \(1-x\) applies if \(\beta_R>0\). Terms for an empty remaining side are zero and need no fictitious excluded atom. Since \(t\log(1/t)\le1/e\) for \(0\le t\le1\),
\[
\boxed{\beta\log\frac{\log2}{H_0}\le8+\frac2e.}
\tag{5}
\]
This is the new weighted amortization inequality: a long possible risk clock forces the mass on which compressed internal cuts can move to be small.

## 3. Exact transfer from the original source to the fixed compressed source

Replace each nonempty selected endpoint tail by one indivisible macro-atom, with its original total mass and mean posterior. Keep each core atom as its own macro-atom. Let \(q\) be the resulting number of macro-atoms. Their masses are positive and means remain strictly increasing. Write \(V_k\) for their unrestricted at-most-\(k\) minimum TOTAL entropy, \(1\le k\le q\). Their intrinsic entropy is
\[
H_c=V_q=H_0+G\le\tfrac32H_0.
\tag{6}
\]

The same exact interval-representative fact used in the accepted earlier rounds applies to either source. For completeness: with fixed reports \(p_j\), binary log loss \(-x\log p_j-(1-x)\log(1-p_j)\) is affine in \(x\). Assigning each atom to the least-loss report produces consecutive report regions on the ordered line; refitting each region cannot increase risk. Empty regions are discarded. Refinement to exactly \(k\) nonempty intervals is possible for \(k\) no greater than the source size, and cannot increase risk. Hence a continuous exact representative exists for the original unrestricted denominator, without redefining it.

For every \(2\le k\le\min\{q,N-1\}\), so that the original denominator is within the frozen output range,
\[
\boxed{U_k\le V_k\le U_k+G\le\tfrac32U_k.}
\tag{7}
\]
The first inequality follows because a macro partition is an original partition. To prove the upper inequality, begin with an exact continuous original \(k\)-partition. Consider one selected endpoint tail \(A\).

* If there is no cut strictly inside \(A\), it is already wholly within one cell; nothing is changed.
* Otherwise, first overlay the tail/core interface if that interface is not already a cut. This is a refinement, so it does not increase risk. Then merge all resulting fragments contained in \(A\). If \(c\ge1\) original cuts were internal to \(A\), this removes \(c\) cuts and adds at most one interface, so the total number of cuts does not increase. The risk increase from this merge is
  \[
  r(A)-\sum_{F\subset A}r(F)\le r(A)-H(A)=G(A).
  \]

Do this at the disjoint prefix and suffix. The resulting continuous partition respects both macro-atoms, has at most \(k\) cells, and has risk at most \(U_k+G\). If necessary, refine at available macro boundaries until there are exactly \(k\) cells; \(k\le q\) ensures feasibility. The last inequality in (7) uses \(G\le H_0/2\le U_k/2\).

The overlay and fragment merging in this paragraph are an **offline comparison proof**, not additional free physical operations. The actual path below uses only permitted S and E actions. In particular, this comparison does not delete an actual token.

## 4. The single physical path when \(q\ge5\)

Choose one exact compressed two-cell optimum as the free original initial state. By (7), its original risk is at most \(3U_2/2\).

At an actual compressed exact anchor of capacity \(a\), whose risk is \(V_a\), let \(b\) be the first integer
\[
a<b\le q-1\quad\text{with}\quad U_b<V_a/2.
\tag{8}
\]
If no such integer exists, there is no further rebuild. This is an original-risk clock, not a clock using a changed denominator.

For a selected \(b\), invoke the accepted R6 arbitrary-capacity fixed-current optimum theorem on this **one fixed compressed source**. From the actual exact optimum at \(a\), it selects an exact compressed optimum at \(b\) with minimum ordered-injection cost at most
\[
\frac{1-w_1-w_q}{2}\le\frac\beta2.
\tag{9}
\]
Here \(w_1,w_q\) are the two endpoint macro masses. Their complement is at most the retained core mass, including cases in which one selected tail is empty.

Use the accepted R4/R6 minimum-injection execution: early unmatched target cuts are inserted by one S at each intervening capacity, old tokens are moved by legal E actions at the final rebuild stage, and the remaining unmatched target cut is inserted by that stage's unique S. Unmatched target cuts avoid every old token's closed movement span; right-moving tokens execute from right to left, and left-moving tokens from left to right. Thus all permanent tokens remain in order and every actual E is a merge followed by a resplit with the same token.

For every intervening \(a<t<b\), the actual partition refines the actual anchor, so
\[
R(P_t)\le V_a\le2U_t
\tag{10}
\]
by the first-drop definition. At \(b\), the exact compressed endpoint obeys (7), and
\[
V_b\le U_b+G\le\tfrac32U_b<\tfrac34V_a.
\tag{11}
\]
This retains the chosen endpoint as the next actual anchor. It is not a concatenation of independently optimized path segments.

After the final rebuild, add unused macro cuts by S only through capacity \(q-1\). The absence of a further event in (8) supplies (10). If \(q\le N-1\), the capacity-\(q\) S adds the unique missing macro boundary, reaching risk \(H_c\le3H_0/2\le2U_q\). At every remaining original capacity, split any original nonsingleton cell once; refinement keeps risk at most \(H_c\le2U_k\). If \(q=N\), the original endpoint is already \(q-1=N-1\); no capacity-\(q\) output or action is invented.

Let \(L\) count actual rebuilds. Equations (6) and (11) give
\[
L\le\frac{\log(V_2/H_c)}{\log(4/3)}.
\tag{12}
\]
For positive \(L\), the inequality obtained directly is strict, but the weak form includes \(L=0\) and \(V_2=H_c\). Combining (9), (12), \(V_2\le\log2\), \(H_c\ge H_0\), and (5),
\[
\boxed{
M\le\frac{\beta}{2\log(4/3)}\log\frac{V_2}{H_c}
\le\frac{8+2/e}{2\log(4/3)}<16.
}
\tag{13}
\]
No numerical evaluation is needed for the final constant: \(2/e<1\), and
\(\log(4/3)>2/7\). The latter follows from
\[
f(x)=\log x-\frac{2(x-1)}{x+1},\qquad
f'(x)=\frac{(x-1)^2}{x(x+1)^2}>0\quad(x>1).
\]
Consequently the right side of (13) is less than \(9/(4/7)=63/4<16\).

## 5. Small compressed sources are handled directly

These cases do not call an earlier theorem outside its stated source-size range.

* \(q=1\): the one-cell risk is \(H_c\le3H_0/2\). Choose any original two-cell refinement for free, and then use S alone through \(N-1\). Thus \(M=0\).
* \(q=2\): choose the two macro cells for free, then refine by S alone. Again \(M=0\).
* \(q=3\): start at an exact compressed \(V_2\) partition, then the capacity-three S adds its missing macro boundary. Continue by original S refinements. Both the initial output and all later outputs are legal by (6)–(7), with \(M=0\).
* \(q=4\): start at an exact compressed \(V_2\) partition, with old cut \(c\in\{1,2,3\}\). Choose an exact compressed \(V_3\) target with two cuts \(T\). If \(c\in T\), one S suffices. Otherwise move the old token to a closest cut in \(T\), then add the other target cut by S. In a three-site cut set the chosen move crosses exactly one macro-atom, so its actual charge is at most one. This is a legal E on the two current cells, followed by the stage-three S. At stage four, add the remaining macro boundary, then continue by original S. Here \(N\ge5\) guarantees that stage four is present. Therefore \(M\le1<16\).

## 6. Physical risk and resource audit

Macro endpoints are original gaps. Each macro interval is a real contiguous original cell, not an additional resident copy. The entropy of a macro partition equals the entropy of its expanded original partition because the first moment and mass of each cell are identical. Moving a cut across macro-atoms has exactly the original fee equal to the sum of their original masses. No route crosses an endpoint macro-atom, and all repeated interior crossings are charged again by the sum of actual E costs.

At any actual E, if the current partition is \(P\), the two adjacent cells are \(A,B\), and the resplit children are \(A',B'\), report
\[
R(P),\qquad
R(P^-)=R(P)-r(A)-r(B)+r(A\cup B),\qquad
R(P')=R(P)-r(A)-r(B)+r(A')+r(B').
\]
The buffer is created while serving \(P\); merged routing, both old-cell releases, and report preparation serve the true \(P^-\); resplit submission serves \(P'\). Every repetition of a serving state retains this same actual risk. At the start of every stage, the inherited state and every subsequent transient are divided by the **original new-stage \(U_K\)**. An E merge never switches to a smaller-capacity denominator. Each S serves its old state until refinement commits.

There is no asserted transient-risk ceiling. The R4/R6 one-buffer execution gives \(W\le K\) at its rebuild stages, within the required \(W\le K+1\). The direct small-\(q\) execution has the same property. Every output has no pending buffer, every stage has exactly one S, and the whole original path has \(S=N-3\).

For the frozen uniform masses only, every nontrivial E costs at least \(1/N\); hence this very same finite path also has \(J<16N\). This is merely the permitted uniform-domain corollary, and does not reopen the false general-source linear-\(J\) assertion.

Maximal-tail choice, exact original-risk predicates, compressed optimal solutions, exact minimum injections, prefix moments, tiny entropy-gap comparisons, routing writes, refitting, reports, logs, and storage remain separate costs. The proof does not claim a low-cost optimizer, numerical stability, a training advantage, external originality, or resolution of the unasked nonuniform domain.

## 7. Author development, rejected shortcuts, and source use

1. The initial attempted route was a new exact-original-anchor estimate of the form \(D\le C H_0/U_a\). This note does not prove that estimate. Entropy-small tails alone do not establish that exact original optima move only on a small mass set.
2. A coarse threshold core \(\{h(x_i)>t\}\) gives an additive endpoint compression bound, but changing that threshold between anchors changes the feasible cut alphabet. The fixed-current R6 theorem cannot be invoked between those different compressed sources without another proof. The final argument avoids this unproved transition by selecting its two tails once.
3. The stronger endpoint gap comparison in (7), rather than the rough addition of \(r(L)+r(R)\), is essential to the stated \(3/2\) endpoint approximation and the \(3/4\) contraction. The proof is specific to endpoint compression; no analogous arbitrary multi-block compression inequality is asserted.
4. The maximal-safe-tail and compressed original-clock mechanism was proposed by the upper author. This author's contribution independently verified and expanded its entropy envelope, exact transfer, original-denominator timing, action lift, and terminal cases. The parent's author check identified the need to handle \(q<5\) directly rather than applying an earlier source-size hypothesis silently; Section 5 does so. These are participating-author derivations, not the round's independent formal review.
5. Before formal freezing, inline LaTeX delimiters were normalized after the initial write, and the parent author requested the explicit range \(2\le k\le\min\{q,N-1\}\) in (7). The compressed \(V_k\) remains defined for \(1\le k\le q\), whereas the comparison uses only original denominators in the frozen range; the \(q=1\) case never uses \(V_2\). These are prefreeze notation and presentation clarifications, with no change to the scientific mechanism or constant. The author hash before the explicit range clarification was 846f407479d47573ef2164833f7650f6e59c1ec807757b06cedb211963818c41. No formal review or formal correction has occurred in this author note.

Bounded prior reads and uses:

* R12 `QUESTION.md`, `OPERATION_PROTOCOL.md`, `DISPATCH.json`, `DISPATCH_MESSAGE.md`: frozen endpoint, all original quantifiers, actual-action rules, and stopping restrictions.
* R11 `COORDINATOR_ACCEPTANCE.md`, `RESULT_ZH.md`, `FAILED.md`: exclude exact-at-every-original-capacity and previously solved near-half routes; no R11 lower bound is used as a new result.
* R10 `COORDINATOR_ACCEPTANCE.md` and the named endpoint-rank formulas in `THEORY.md`: contextual inspection only; its endpoint-rank bound is not used in (13).
* R6 `COORDINATOR_ACCEPTANCE.md` and `THEORY.md`, Sections 6–8: accepted arbitrary-endpoint fixed-current cost statement, minimum-injection execution, full-path clocks and exact physical accounting. The old \(O(\log\log N)\) conclusion is not presented as new.
* R4 `AUTHOR_EPOCH.md`: accepted minimum-injection avoidance proof and the actual early-S/final-E/final-S schedule. Its original clock is replaced here only through the explicit new inequalities (8)–(11).

The accepted exact bridge and execution are old tools. The new substantive content is the fixed safe endpoint compression, its additive intrinsic-gap transfer, the mass-times-clock inequality (5), and their combination on one original complete factor-two path.
