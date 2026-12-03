# R1: positive-denominator composition of paid recourse on five atoms

P09-R1-FIVE-ATOM-RECOURSE-COMPOSITION · 2026-10-27.

The frozen question is answered affirmatively with the absolute constant \(K=2\). The proof covers all legal local paths and constructs a genuinely shared three-cell output. The positive-denominator Shannon domain is nonempty. No numerical search or training was performed.

## 1. Statement and scope

Keep exactly the source, TOTAL Shannon risk, original unrestricted at-most optima \(U_2,U_3,U_4\), quality factor 2, and operations in QUESTION.md and PROTOCOL_INTAKE.md. Let \(a=a_{23}\), \(b=a_{34}\), and \(B=B_{234}\) as frozen there.

**Theorem 1.** For every legal five-atom source with \(a+b>0\),
\[
 a+b\ \le\ B\ \le\ 2(a+b).
 \tag{1}
\]
A legal path achieving the upper bound in the sense of having cost no greater than \(2(a+b)\) can be chosen with exactly two ordinary splits, at most three nontrivial paid E transactions, and global peak resident cell count four under the frozen one-buffer implementation. Equality or sharpness of the factor 2 is not asserted.

All three outputs satisfy their original \(R(P_k)\le2U_k\) inequalities. Every merged intermediate state is retained in the risk accounting. No constant-factor transient-risk bound is asserted. This is a five-atom theorem, not an arbitrary-\(N\) theorem or a neural training claim.

The lower inequality in (1) follows by applying the two independent minima to the two portions of any shared-output path. The upper bound is proved in Sections 3–4. Its combinatorial core holds for arbitrary nonempty families of one-, two-, and three-cut outputs on four ordered cut sites; it does not require a hidden change to \(U_k\).

## 2. Original denominators and nonempty admissible families

Take a globally optimal deterministic at-most-\(k\) partition with optimal cell reports \(q\in(0,1)\). The loss of assigning an atom of posterior \(x\) to a fixed report is
\[
 \ell_q(x)=-\log(1-q)+x\log((1-q)/q).
\]
Reports ordered increasingly have slopes ordered decreasingly. Minimum-loss assignment to these affine reports therefore gives intervals, with ties resolved in order; unused reports are allowed. Reassignment and then refitting cannot increase risk. Global optimality therefore produces an at-most-\(k\) interval partition with the same unrestricted value \(U_k\).

An interval state with fewer than \(k\le4\) cells can be split to exactly \(k\) without increasing risk. Thus each frozen \(\mathcal F_k\) is nonempty and the denominator remains the optimum over all noncontiguous deterministic at-most partitions. Interior posteriors imply \(U_k>0\). This standard flat-report argument, also used in Phase10, is included for denominator completeness and is not claimed as new.

## 3. Exact local-path charges

Let \(V=\{1,2,3,4\}\) be the possible cuts, with mass coordinates
\[
 z_j=\sum_{i\le j}m_i,\qquad \delta(i,j)=|z_i-z_j|.
\]
All coordinates are distinct. A cut set of size \(k-1\) specifies a \(k\)-cell interval partition. An E transaction moves a retained boundary token and costs its actual coordinate displacement; an S transaction creates one token. Old tokens are never deleted or allowed to cross.

**Lemma 2 (one old token).** For an initial cut \(\{i\}\) and target pair \(S\),
\[
 d_{2,3}(\{i\},S)=\min_{j\in S}\delta(i,j).
 \tag{2}
\]
On every legal path, the old token ends at some \(j\in S\). Its total movement, including reversals, costs at least \(\delta(i,j)\); other tokens' motion adds nonnegative charge. To attain (2), move the old cut directly to a minimizing \(j\), if necessary, by E, and then create the other target cut by S. The E includes the real one-cell merge state. At most one E is used, with no free deletion.

**Lemma 3 (two old tokens).** For a cut pair \(S\) and target triple \(T\), the distance is zero if \(S\subset T\). Otherwise write \(S=\{e,p\}\), where \(T=V\setminus\{e\}\). Then
\[
 d_{3,4}(S,T)=\min_{q\in V\setminus S}\delta(e,q).
 \tag{3}
\]
For the lower bound, follow both old tokens to their distinct final sites in \(T\). If the token initially at \(e\) ends at \(q\ne p\), then \(q\notin S\), and that token alone pays at least \(\delta(e,q)\). If it ends at \(p\), the other old token must end at \(q\notin S\); their charges sum to at least \(\delta(e,p)+\delta(p,q)\ge\delta(e,q)\). Additional motion by either token, or by the born token, cannot reduce this bound. This covers arbitrary S timing and all backtracking.

To attain the bound, choose a minimizing \(q\notin S\). If \(p\) is not strictly between \(e\) and \(q\), move \(e\) directly to \(q\) by E. If \(p\) is strictly between them, first move \(p\) to \(q\), then move \(e\) to the now-vacant site \(p\). Both moves stay between neighboring retained boundaries and cost exactly \(\delta(e,q)\) in total. The resulting cut set is \(\{p,q\}\subset T\); insert the remaining cut by S. At most two E transactions are used, all before S.

These lemmas prove equality with the frozen all-path minima, not merely the cost of a proposed greedy route. They are supporting tools for composition, not by themselves the new resource conclusion.

## 4. Four-cut composition with a positive independent total

Let \(A\subset V\) be the allowed single cuts, \(\mathcal B\subset\binom V2\) the allowed pairs, and \(\mathcal C\subset\binom V3\) the allowed triples. All three families are nonempty. Put
\[
 D=\{e:V\setminus\{e\}\in\mathcal C\},\qquad
 f(S)=\min_{i\in A,j\in S}\delta(i,j),\qquad
 g(S)=\min_{T\in\mathcal C}d_{3,4}(S,T).
\]
By Lemma 3,
\[
 g(S)=
 \begin{cases}
 0,&D\not\subset S,\\
 \displaystyle\min_{e\in D,q\notin S}\delta(e,q),&D\subset S.
 \end{cases}
 \tag{4}
\]
By Lemmas 2–3, optimizing the initial and final choices with the same pair \(S\) gives
\[
 a=\min_{S\in\mathcal B}f(S),\qquad
 b=\min_{S\in\mathcal B}g(S),\qquad
 B=\min_{S\in\mathcal B}\{f(S)+g(S)\}.
 \tag{5}
\]
With the frozen Shannon families these are exactly the original quantities. The geometric descriptions do not depend on the names of tokens; a single consistent identification at \(S\) continues the same state into the second stage.

**Case I: \(b>0\).** Equation (4) forces \(D\subset S\) for every \(S\in\mathcal B\), so \(1\le|D|\le2\). If \(|D|=2\), the only possible pair is \(S=D\), and \(B=a+b\).

Otherwise \(D=\{e\}\) and every allowed pair contains \(e\). Choose \(S_a\) with \(f(S_a)=a\) and \(S_b\) with \(g(S_b)=b\). If they coincide, use that pair. Otherwise write \(S_a=\{e,p\}\), \(S_b=\{e,q\}\), \(p\ne q\), and choose \(x\notin S_b\) with \(\delta(e,x)=b\).

If \(x\ne p\), then \(x\notin S_a\), so \(g(S_a)\le b\) and \(B\le a+b\). If \(x=p\), let \(d_A(y)=\min_{i\in A}\delta(i,y)\). We have \(a=\min\{d_A(e),d_A(p)\}\). If this minimum is attained at \(e\), then \(f(S_b)\le a\). Otherwise the triangle inequality gives \(f(S_b)\le d_A(e)\le d_A(p)+\delta(p,e)=a+b\). In either event,
\[
 B\le f(S_b)+g(S_b)\le a+2b\le2(a+b).
 \tag{6}
\]
This case includes \(a=0\).

**Case II: \(b=0,\ a>0\).** Positivity and distinct coordinates imply \(A\cap S=\varnothing\) for every \(S\in\mathcal B\). If \(|A|\ge2\), nonemptiness of \(\mathcal B\) forces it to be a singleton, giving \(B=a+b=a\).

It remains that \(A=\{i\}\), and all allowed pairs lie among the other three sites. Choose \(S_a=\{j,\ell\}\) and \(j\) so that \(f(S_a)=\delta(i,j)=a\). If \(g(S_a)=0\), use \(S_a\). Otherwise \(D\subset S_a\). If \(j\in D\), the allowed terminal triple omitting \(j\) and the destination \(i\notin S_a\) give
\[
 g(S_a)\le\delta(j,i)=a,\qquad B\le2a.
 \tag{7}
\]
If \(j\notin D\), then \(D=\{\ell\}\). Since \(b=0\), some allowed pair omits \(\ell\). It also omits \(i\), so it must be \(\{j,h\}\), where \(h\) is the fourth site. This pair has \(f\le\delta(i,j)=a\) and \(g=0\), proving \(B\le a\).

These two cases exhaust \(a+b>0\) and prove (1). Case II uses the four-cut universe and cannot be extended by merely changing \(N\).

If \(a=b=0\), neither case applies. Arbitrary abstract families can fail zero-cost composition: \(A=\{1\}\), \(\mathcal B=\{\{1,2\},\{3,4\}\}\), and \(\mathcal C=\{\{1,3,4\}\}\) have independent minima zero but strictly positive shared cost. This is only a set-family example; Shannon realizability is not asserted. The excluded zero-denominator Shannon problem is not resolved here.

## 5. A strictly interior Shannon family in the positive domain

This verifies nonvacuity using an explicit extension of Phase4's rare-mass family, not a new independent hierarchy obstruction. Let \(\ell=\log2\), \(w=e^{-L}\), \(\eta=\sqrt{\ell/L}\), \(c=(1-2w)/2\), and set
\[
 (m_1,m_2,m_3,m_4,m_5)=(c/2,c/2,w,w,c),
\]
\[
 (x_1,x_2,x_3,x_4,x_5)=(w^2,2w^2,\eta,1-\eta,1-w^2).
 \tag{8}
\]
For sufficiently large \(L\), the five original atoms have positive masses and distinct ordered interior posteriors. The two left anchors are part of the source definition, not a permitted execution-time split of an indivisible atom. Write \(Q_L=w\eta L=w\sqrt{\ell L}\). The Bayes risk is
\[
 H_0=2wh(\eta)+O(w^2L)=o(w).
 \tag{9}
\]
All exact interval outputs have the following TOTAL-risk asymptotics. Cut sets refer to the original five atoms.

| Cells | Cuts | TOTAL risk |
|---|---|---|
| 2 | \(1\) | \(\frac34h(2/3)+o(1)\) |
| 2 | \(2\) | \((1+o(1))wL\) |
| 2 | \(3\) | \((2+o(1))Q_L\) |
| 2 | \(4\) | \((1+o(1))wL\) |
| 3 | \(12\) | \((1+o(1))wL\) |
| 3 | \(13\) | \((2+o(1))Q_L\) |
| 3 | \(14\) | \((1+o(1))wL\) |
| 3 | \(23\) | \((1+o(1))Q_L\) |
| 3 | \(24\) | \(2w\ell+O(w^2L)\) |
| 3 | \(34\) | \((1+o(1))Q_L\) |
| 4 | \(123\) | \((1+o(1))Q_L\) |
| 4 | \(124\) | \(2w\ell+O(w^2L)\) |
| 4 | \(134\) | \((1+o(1))Q_L\) |
| 4 | \(234\) | \(2wh(\eta)+O(w^2L)\) |

These are symbolic asymptotics, not evaluated samples. For a cell mass \(m\) bounded above and below and small class mass \(y\),
\[
 mh(y/m)=y[\log(m/y)+1]+O(y^2).
 \tag{10}
\]
Cells \(123,23\), and the complementary class in \(45\), have small-class mass \(w\eta+O(w^2)\), yielding \((1+o(1))Q_L\). Cells \(345,234,1234\) have small-class mass \(w+O(w^2)\), yielding \((1+o(1))wL\). Cell \(34\) has mass \(2w\) and mean \(1/2\), hence exactly \(2w\ell\). Cell \(12\) and the heavy singletons contribute \(O(w^2L)\). The rare singletons each contribute \(wh(\eta)\). Cell \(2345\) has limiting mass \(3/4\) and posterior \(2/3\). This proves every table entry.

Now \(Q_L/w\to\infty\), \(wL/Q_L\to\infty\), \(h(\eta)\to0\), and \(w^2L=o(wh(\eta))\). Every nonminimal entry at each cell count has ratio tending to infinity relative to its minimum. Section 2 identifies those minima with the original unrestricted \(U_k\). Thus for all sufficiently large finite \(L\), the factor-2 families are exactly
\[
 A=\{3\},\qquad \mathcal B=\{\{2,4\}\},\qquad
 \mathcal C=\{\{2,3,4\}\}.
 \tag{11}
\]
Equations (2)–(3) give
\[
 a_{23}=\min\{\delta(3,2),\delta(3,4)\}=w>0,\quad
 a_{34}=0,\quad B_{234}=w.
 \tag{12}
\]
Each such member lies in the positive domain; no zero-mass limit or division by zero is used.

One concrete witness path is
\[
123\mid45\ \xrightarrow{S_4}\ 123\mid4\mid5\
\xrightarrow{E_{3\to2}}\ 12\mid34\mid5\
\xrightarrow{S_3}\ 12\mid3\mid4\mid5.
\tag{13}
\]
It has the true intermediate merge \(1234\mid5\) inside E, charges mass \(m_3=w\), and uses one E, two S, and peak residence four. Its active risks, including the merge, are
\[
r(123)+r(45),\quad r(123)+r(4)+r(5),\quad
r(1234)+r(5),\quad r(12)+r(34)+r(5),\quad
r(12)+r(3)+r(4)+r(5).
\tag{14}
\]
The eventual absolute peak is \(r(1234)+r(5)\sim wL\), and its original stage denominator is \(U_3\sim2w\ell\), giving normalized peak asymptotic to \(L/(2\ell)\). This describes this witness path; it is not a lower bound on the transient risk of every possible path. The canonical E-before-S construction of Lemma 2 is another cost-\(w\) path, with a different, larger transient merge risk.

## 6. Complete path and separate resources

Choose the shared pair \(S\) from Section 4, a cut \(i\in A\) attaining \(f(S)\), and a triple \(T\in\mathcal C\) attaining \(g(S)\). Execute Lemmas 2–3, with all their E moves before the corresponding S. Tokens continue from the same actual pair \(S\). Total charge is exactly \(f(S)+g(S)\le2(a+b)\), including every same-atom recrossing. At most \(1+2=3\) E transactions and exactly two S transactions are used.

For each E on adjacent cells \(A_e,B_e\) in pre-state \(P_e\), the active states are
\[
P_e,\quad P_e^-=(P_e\setminus\{A_e,B_e\})\cup\{A_e\cup B_e\},\quad P'_e,
\]
with exact risks
\[
R(P_e),\quad R(P_e^-)=R(P_e)-r(A_e)-r(B_e)+r(A_e\cup B_e),\quad R(P'_e).
\tag{15}
\]
Buffer creation serves \(P_e\); merged routing, retirement of the two old cells, and preparation of new reports serve \(P_e^-\); only the final commit serves \(P'_e\). These are precisely all activity states in the frozen protocol. S serves the old state until committing its finer state; both risks are recorded.

First-stage E acts on two cells and uses at most three resident cell objects. Second-stage E acts on three cells and uses at most four. S increases residence from two to three or from three to four. Thus global peak residence is four, respecting frozen stage ceilings \(4,5\); the buffer and inactive old cells count until freed. Report scalars and source metadata are separate storage.

Both E endpoints refine its merged state, and S cannot increase entropy. The exact absolute peak of the canonical constructed path is consequently
\[
 R_{\rm peak}=\max\{R(P_2),\ \max_{\text{executed }e}R(P_e^-)\},
\tag{16}
\]
with the second maximum omitted if there is no E. The elementary ceiling is \(H(Y)\). Every normalized intermediate risk uses its actual original stage denominator \(U_3\) or \(U_4\), while the initial output uses \(U_2\). An output carried into the next stage is evaluated against the new stage denominator as required by the frozen capacity clock; no merge uses a substituted \(U_{q-1}\).

An offline selector can evaluate the four single-cut, six double-cut, and four triple-cut masks and apply the fixed thresholds. Section 2 justifies computing the original benchmark values from those lists. Full source access, prefix class masses, scalar risk tables/masks, rejected candidate evaluations, selection, report computations and token records remain separately counted resources. Candidate masks and risks can be processed as scalar data without allocating a second serving model; actual candidate cell objects would still count toward residence.

This is an exact-real population selection argument. It does not certify finite-precision comparison complexity, elapsed runtime, sample efficiency, neural parameter cost, or training FLOPs. Nothing equates \(\mathcal M\) with physical writes or all computation.

## 7. Increment and inherited material

The batch result is the positive-total four-cut composition inequality and its application to the frozen all-path quantities with a shared middle output. The distance formulas, flat interval-optimality proof and entropy identities are tools, not separate scientific milestones.

Phase4's specified rare-atom repair motivates the nonvacuity family, not the universal shared-middle bound. The fixed-dictionary structural_recourse manuscript distinguishes residency and transient risk in a different model. N4–N13 concern a final stochastic encoder relative to a fixed old law rather than the sum of serial boundary-token movement. Phase7/9/10 do not provide (1). This is finite internal scope comparison, not external originality certification.

The factor 2 is not claimed optimal. The excluded zero-denominator Shannon domain and larger-source questions are left unresolved, and no new question is opened in this batch.
