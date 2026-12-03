# R5 author exploration: an entropy barrier for a coupled clock

P09-R5-ANCHOR-MASS-AMORTIZATION · 2026-10-27.

**Status: analytic partial structural result; no growing-source counterexample is certified.** In particular, this note does not answer whether the frozen quantity \(C_{\rm anchor}\) is universally bounded. It supplies an ordered-partition entropy envelope and an exact-optimum consequence that blocks one proposed coupled construction. Neither result is an upper bound on \(C_{\rm anchor}\).

Read: this round's frozen QUESTION and OPERATION_PROTOCOL, R4 THEORY, AUTHOR_EPOCH, AUTHOR_LOWER, and COORDINATOR_ACCEPTANCE. The accepted R4 optimal-output compatibility and injection implementation are not reproved or reviewed. STOP.json was absent at intake and immediately before this file was written. This is an author note, not a formal independent review. Only this author file is written.

## 1. Why a coupled construction was considered

Ordinary scalar quantization can rearrange a positive amount of mass as the optimal number of cells grows geometrically. For Shannon TOTAL risk, however, a fixed posterior region retains its positive intrinsic entropy, and the strict halving anchors stop when the optimum approaches that baseline. An independent copy of a small obstruction also pays in proportion to its normalized mass.

A possible escape would use two coupled regions. A heavy, very narrow posterior region supplies many displaced old boundaries, while a much smaller region supplies many distinct scales of residual risk. The latter would act as a clock: its optimal capacity allocation would make the heavy region receive progressively more cells at many global strict halving anchors, even though the heavy region's own distortion is below its own intrinsic entropy.

The concrete version considered here uses a narrow heavy block in \([t,2t]\), and unresolved two-atom cells elsewhere as the clock. Each clock cell has a prescribed small splitting gain. This note proves that this version cannot retain arbitrarily many strict halving anchors after an exact optimum first devotes at least two cells to the heavy block, under the precise separation assumptions in Section 3. The proof uses the original unrestricted \(U_k\), not a surrogate allocation objective.

The assumptions in Section 3 are genuine limits of the conclusion. They are not asserted for arbitrary coupled sources, or for cells containing three or more unresolved atoms.

## 2. An ordered-partition excess envelope

For every nonempty interval cell A, write

\[
I(A)=\sum_{i\in A}m_i h(x_i),\qquad
e(A)=r(A)-I(A)\ge0,
\]

where \(r(A)=m_Ah(\bar x_A)\), and let \(H_0=\sum_i m_i h(x_i)\). These are absolute TOTAL quantities on the normalized source.

**Lemma 1.** Let P be any continuous-cell partition of a legal ordered binary Shannon source. Suppose that, for a real \(0<d\le1/4\),

\[
e(A)\le d\quad\text{for every }A\in P.
\tag{C1}
\]

Then, with \(\mathrm e\) denoting the base of natural logarithms,

\[
\boxed{R(P)\le \mathrm e H_0+d\bigl(3\log(1/d)+4\bigr).}
\tag{C2}
\]

This statement is independent of the cell count and of exact optimality. It is a bound on an actual source partition, not an assertion about abstract masks.

**Proof.** Put \(\ell(x)=\log(x/(1-x))\). For a cell A, let \(u_A\) and \(v_A\) be its least and greatest posterior. Classify its posterior interval \([u_A,v_A]\) as follows.

* Tail cells are entirely contained in \((0,d]\) or \([1-d,1)\).
* Boundary cells are non-tail cells not entirely contained in \([d,1-d]\).
* All remaining cells are central. A central cell is narrow if \(\ell(v_A)-\ell(u_A)\le1\), and wide otherwise.

The original posteriors are strictly ordered, and P consists of consecutive, disjoint atom intervals. Their posterior intervals therefore have disjoint interiors and appear in the same order. There are at most two boundary cells: each crosses one of the two levels d and \(1-d\).

Let W be the number of wide central cells. Their disjoint logit intervals lie in \([\ell(d),\ell(1-d)]\), and each has length greater than one. Hence

\[
W<2\log\frac{1-d}{d}<2\log(1/d).
\tag{C3}
\]

For a narrow central cell and any \(x\in[u_A,v_A]\), its mean \(q=\bar x_A\) obeys

\[
\max\!\left\{\frac qx,\frac{1-q}{1-x}\right\}\le\mathrm e.
\tag{C4}
\]

For example, if \(q\ge x\), then
\(q/x\le q(1-x)/(x(1-q))=\exp(\ell(q)-\ell(x))\le\mathrm e\);
the other case follows by reflection. Concavity of h and \(h(0)=h(1)=0\) give, for all interior x,q,

\[
h(q)\le
\max\!\left\{\frac qx,\frac{1-q}{1-x}\right\}h(x).
\tag{C5}
\]

Indeed, when \(q\ge x\), write \(x=(x/q)q+(1-x/q)0\); when \(q\le x\), use the analogous convex combination with endpoint 1. Averaging (C5) over A and using (C4) yields

\[
r(A)\le\mathrm e I(A)
\quad\text{for each narrow central cell.}
\tag{C6}
\]

Every tail cell has \(h(\bar x_A)\le h(d)\). The total mass of all tail cells, including both ends, is at most one, so their combined risk is at most \(h(d)\). Every wide central or boundary cell has risk \(I(A)+e(A)\le I(A)+d\). Summing these inequalities, and harmlessly enlarging the intrinsic-entropy contribution to \(\mathrm e H_0\), gives

\[
R(P)\le\mathrm e H_0+
d\bigl(2\log(1/d)+2\bigr)+h(d).
\tag{C7}
\]

Finally,

\[
h(d)\le d\log(1/d)+d,
\]

because \(-(1-d)\log(1-d)\le d\). This proves even the version of (C2) with 3 in place of its final 4, and therefore proves the displayed conservative bound. ∎

The order assumption is essential to this proof: it limits the number of disjoint cells with a large central logit range. Probability normalization is also used explicitly in the combined tail bound. Condition (C1) is about each cell's full Jensen excess; a bound on one chosen split gain is not the same condition.

## 3. Exact-optimum application to a narrow heavy block and pair clock

The following proposition is conditional on a precise, source-level geometry. It does not assume a globally independent allocation model, uniqueness, or a tie-breaking rule.

**Proposition 2.** Let B be a consecutive block of original atoms satisfying

\[
m_B=w\ge\tfrac12,
\qquad t\le x_i\le2t\quad(i\in B),
\qquad 0<t\le\tfrac18.
\tag{C8}
\]

Suppose that at some capacity k an exact interval optimum \(P\in\mathcal O_k\) has all the following properties:

1. No cell of P crosses either outer boundary of B.
2. The restriction of P to B has q nonempty cells, with \(q\ge2\).
3. Every cell of P outside B consists of either one original atom or two consecutive original atoms.

Then

\[
\boxed{U_k=R(P)<6H_0.}
\tag{C9}
\]

Consequently, if k is an actual frozen strict-halving anchor, there can be at most two further anchors. The conclusion concerns the unique value \(U_k\); it does not depend on which exact optimum is later selected in the definition of \(C_{\rm anchor}\).

**Proof.** On \([t,2t]\),

\[
-h''(x)=\frac1{x(1-x)}\le\frac4{3t}.
\tag{C10}
\]

For any cell A contained in B, Taylor's inequality around its weighted posterior mean, followed by the elementary variance bound for an interval of width t, gives

\[
e(A)\le\frac{m_A}{2}\frac4{3t}\,
\operatorname{Var}_A(x)
\le\frac{m_A}{2}\frac4{3t}\frac{t^2}{4}
=\frac{m_A t}{6}.
\tag{C11}
\]

In particular the one-cell partition of B has Jensen excess at most \(wt/6\).

Let \(V_j\) be the minimum TOTAL risk of an exact-j interval partition of B, using the original, unrenormalized masses in B. The restriction of P to B must attain \(V_q\), since otherwise replacing just that restriction would strictly improve a k-cell interval candidate and contradict \(R(P)=U_k\). Refinement and concavity give

\[
0\le V_{q-1}-V_q
\le V_1-I(B)
\le\frac{wt}{6}.
\tag{C12}
\]

Now let A be any two-atom cell of P outside B. Splitting it into its two original singleton atoms decreases risk by exactly e(A). Simultaneously replacing the q-cell partition of B by an exact \((q-1)\)-cell minimizer increases risk by \(V_{q-1}-V_q\). The resulting partition is a genuine interval partition with exactly k cells: it uses one fewer cell in B and one more outside B. Its risk cannot be below the original unrestricted at-most-k minimum \(U_k\). Therefore

\[
e(A)\le V_{q-1}-V_q\le\frac{wt}{6}\le\frac t6.
\tag{C13}
\]

This is only an optimum comparison; no free merge, token deletion, physical execution, or extra resident candidate model is asserted. It preserves the original denominator because P itself attains the unrestricted \(U_k\), and the comparison partition is one of its permitted deterministic candidates.

Outside singleton cells have zero Jensen excess. Equation (C11) bounds every cell inside B by t/6. Thus **every actual cell of P** satisfies (C1) with \(d=t/6\). Lemma 1 yields

\[
U_k\le\mathrm e H_0+
\frac t6\left(3\log(6/t)+4\right).
\tag{C14}
\]

Writing \(L_t=\log(1/t)\), the restriction \(t\le1/8\) gives
\(\log6<L_t\) and \(4<2L_t\). Hence the second term of (C14) is at most
\(\tfrac43tL_t\). On the other hand, h is increasing on \([t,2t]\subset(0,1/2)\), so

\[
H_0\ge I(B)\ge w h(t)
\ge\tfrac12t\log(1/t)=\tfrac12tL_t.
\tag{C15}
\]

It follows that

\[
U_k\le\left(\mathrm e+\tfrac83\right)H_0<6H_0.
\tag{C16}
\]

If \(k=a_s\) is an actual anchor and there were three further anchors, their fixed strict-halving rule would give

\[
U_{a_{s+3}}<U_{a_s}/8<\tfrac34H_0,
\]

contrary to \(U_j\ge H_0\). Therefore at most two further anchors exist. No replacement of the actual anchor capacities has been made. ∎

By reflection, the same proposition holds for a heavy block in \([1-2t,1-t]\).

## 4. What this resolves, and what remains unproved

The proposed pair-clock amplification cannot assume that an arbitrary number of low-gain two-atom cells supply an arbitrary amount of TOTAL residual risk above the heavy block's baseline. Their posterior intervals must be ordered and disjoint. Lemma 1 combines that geometric restriction with normalization, and Proposition 2 translates exact optimal allocation into its per-cell hypothesis. Once an exact optimum uses two cells in the heavy block, that particular clock can have at most two later strict risk halvings from an anchor at that capacity.

This also explains a scale problem in a direct endpoint construction. A proposed near-1 atom with mass m and minority mass n has intrinsic entropy involving \(n\log(m/n)\), while an adjacent merge with a much larger mass M may have a gain involving \(n\log(M/m)\). Making many such gains small while increasing the mass ratios consumes a long posterior/logit range. Treating the final narrow-block scale t as independently arbitrarily small misses its own \(t\log(1/t)\) intrinsic baseline. These observations motivated the proved envelope; the heuristic approximations in this paragraph are not used as a separate theorem or as a source certification.

Several points remain open here:

* Lemma 1 does not show that arbitrary exact optima at an anchor satisfy its small per-cell excess hypothesis.
* Proposition 2 allows only singleton or two-atom cells outside the heavy block. An unresolved larger cell may have full Jensen excess much larger than a single splitting gain. The proof does not silently replace one by the other.
* No general source is asserted to have the component boundaries required by Proposition 2. In a proposed application they must be proved for an actual exact optimum of the original source.
* Bounding the number of later anchors in this class does not itself bound an individual injection cost D. In particular, this note provides neither a constant bound on \(C_{\rm anchor}\) nor an all-choice lower bound.
* No actual normalized strict-interior N-growing family with \(C_{\rm anchor}\to\infty\) is certified. No prescribed costly partition chain, independent stage minimization, arbitrary mask, or changed anchor rule is substituted for that missing result.

Thus the general R5 constant-mass question and the earlier joint R4 objective both remain open in this author note. The result closes a specific possible clock mechanism under explicit conditions, and supplies a general ordered-partition inequality that may be useful beyond that mechanism.

## 5. Resource and scope ledger

Scientific numerical evaluations: 0. Parameter scans: 0. Simulations: 0. Training: 0. External searches: 0. Installations, paid calls, uploads: 0. Formal independent reviews performed by this author: 0.

Only text reading, analytic derivation, and this author-file write were used. Exact source access, entropy evaluation, unrestricted optimum computation, anchor certification, shared-output selection, injection optimization, route writes, and storage remain separate costs. The structural inequalities establish no computational complexity or neural-training advantage. No new legal physical path is proposed, so no E transaction, S schedule, transient-risk ratio, or resident-cell calculation is claimed to have been executed or certified here.
