# M10 five-atom modes: local repairs and a definitive negative result

2026-10-25. Pure analytic work in the six-state binary Shannon TOTAL-risk model. The two five-atom residuals have a shared two-cell ancestor S|O, with O a singleton and |S|=5. All original masses and all four unrestricted flat denominators are unchanged. No numerical or training run is used.

**Outcome.** A universal constant composition theorem for these modes is false. The two-pair mode

\[
P_3=12\mid345\mid O,\qquad
Q_4=1\mid23\mid45\mid O
\]

admits a lawful family with the stated shared-ancestor witnesses, with T tending to 2 but tau2345/T tending to infinity. The complete independent derivation is in [candidate_flat_check.md](candidate_flat_check.md). Sections 1–4 below retain the valid new local repairs; Section 5 states exactly where the counterexample lies and why those repairs cannot be promoted to a universal theorem.

## 1. A singleton outside atom extends every controlled three-cell layer

Let the original shared two-cell witness be P2=S|O, where O is one original atom and R(P2)<=tU2. For any exact-three partition A3, at most one A3-cell meets O. The other two whole A3-cells lie in S. Merging those two gives an exact-two A2 coarser than A3 and

\[
R(A_2)\leq R(A_3)+R(S)
\leq R(A_3)+R(P_2).
\tag{1}
\]

This is valid even if A3 crosses the old ancestor boundary and even if its cells are noncontiguous. Thus if R(A3)<=a tU3, then

\[
R(A_2)\leq(1+a)tU_2.
\tag{2}
\]

In particular the supplied independent low-price S3 can be extended to two cells with risk at most 2tU2. More generally, any successful three/four/five repair with R3<=2tU3 gives a full chain with R2<=3tU2. The precise work remaining is therefore at the three/four/five interface, not an unsupported requirement to retain the original two-cell partition.

## 2. Containment of the fine pair includes the 4+1+1 exception

Let S4 refine S3 with risks at most tU4 and tU3. Let the original Q5 retain its unique pair e, so H0+d_e<=tU5. If e is contained in an S3-cell, the accepted M9 pair-insertion/containment theorem supplies one chain A3,A4,Q5 with

\[
R(A_3)\leq2tU_3,\qquad R(A_4)\leq2tU_4,
\qquad R(Q_5)\leq tU_5.
\tag{3}
\]

This includes the double-pair collision in an S3-cell of size four. In that case the original Q4 has at least two whole cells inside that four-atom S3-cell; merging them gives the controlled new A3 and retains the original Q4,Q5. It is not necessary to assume that insertion into the particular S4 succeeds.

Apply (1) to this A3. The resulting one complete chain has normalized risks bounded by

\[
(3t,2t,2t,t).
\tag{4}
\]

Thus all contained-fine-pair branches of the five-atom modes have full price at most 3t=6T, including the four-atom middle-cell exception.

## 3. New repair when a fine-pair endpoint is singleton at level three

**Lemma.** Suppose e={b,c} crosses S3, one endpoint b is a singleton S3-cell, and S4 refines S3. There are nested exact-three/four partitions A3,A4 containing e with

\[
R(A_3)\leq R(S_3)+d_e,
\qquad R(A_4)\leq R(S_4)+d_e.
\tag{5}
\]

The exact-five partition retaining e refines A4. This operation does not require e to be globally cheapest or require any output partition to be contiguous.

First suppose c belongs to a nonsingleton S3-cell C. Replace the two cells {b},C by e,C minus {c}. The third S3-cell is retained. Extracting c from C lowers entropy by a nonnegative amount; forming e adds precisely d_e beyond the separate entropies of b and c. This proves the three-cell inequality.

At level four, if the S4-cell containing c has another atom, extract c from that cell and form e with the singleton b. This keeps exactly four cells, refines the new A3, and raises risk by at most d_e. If c was also singleton at level four, merging b,c initially gives exactly three cells. Those three cells are the new A3; split a nonsingleton cell other than e to reach four. Such a cell exists, since the four remaining original atoms occupy two cells. The split preserves e, refines A3, and does not raise risk.

If both b and c are singleton S3-cells, the third S3-cell has four atoms. The S4 refinement splits that cell into two. Merge b,c into e and take the resulting three cells as A3; split one of the two remaining nonsingleton cells to obtain A4. Again (5) holds, because R(S4)<=R(S3).

Under the M10 bounds, d_e<=tU5 and U5<=U4<=U3. Thus (5), followed by (1), produces a single full chain with risk bounds

\[
R_2\leq3tU_2,\quad R_3\leq2tU_3,
\quad R_4\leq2tU_4,\quad R_5\leq tU_5.
\tag{6}
\]

The singleton condition is at S3, not merely at S4. The family in Section 5 shows that weakening it to a fine-layer singleton would be invalid.

## 4. Further safe cases using the actual independent four-cell budget

These sufficient conditions are useful partial results but are not a substitute for resolving every crossing.

In the triple mode Q4=1|234|5|O, suppose the independent interval S3 does not isolate O. The S3-cell containing O contains the adjacent endpoint 1 or 5 of S. Both that endpoint and O are whole singleton Q4-cells. Merge them, obtaining a new three-cell ancestor of Q4 of risk at most R(S3)+R(Q4)<=2tU3. Retaining Q4,Q5 and applying (1) gives a full price at most 3t. This holds for either permitted interval pair e=23 or e=34 inside the triple.

Likewise, in the two-pair mode, if the S3-cell containing O includes an entire Q4 pair and O itself, those two whole Q4-cells can be merged with the same risk bounds. For example, when O=6 is to the right, a cell containing 456 contains the Q4 pair 45 and singleton 6. The reflected configuration is treated identically.

There is also a direct use of the independent S4 entropy budget. Suppose P3=12|345|O and the desired fine pair is e=34 in the triple mode, or e=45 in the two-pair mode. If an S4-cell contains pair 12, then d12<=R(S4)-H0. The exact-four partition retaining pairs 12 and e, with other atoms singleton, refines the original P3 and has

\[
R(A_4)=H_0+d_{12}+d_e
\leq R(S_4)+d_e\leq2tU_4.
\tag{7}
\]

Retain P2,P3 and refine A4 to the exact-five partition keeping e. This gives the four normalized bounds (t,t,2t,t). Unlike a risk-free cut census, (7) uses the actual additional tU4 certificate furnished by the independent witness.

For example, with O=6 and e=45, the difficult interval S3=12|34|56 is resolved whenever S4 is either 12|3|4|56 or 12|34|5|6, since both certify pair 12. In the triple mode with e=34 and S3=123|45|6, the same argument resolves S4=12|3|45|6 and S4=123|4|5|6. These are conditional mode results; the remaining case cannot be removed by assuming the independent S4 contains a chosen pair.

## 5. The two-pair mode is a genuine unrestricted counterexample

For reference, the independent check uses b tending to infinity, L=e^{b^5}, w=e^{-L}, with original masses

\[
\left(
w e^{b^4},\ w,\ w,\ \frac{w e^{b^2}}{b^2},\
\frac{w e^{b^3}}{b^2},\
1-w e^{b^4}-2w-\frac{w e^{b^2}}{b^2}-\frac{w e^{b^3}}{b^2}
\right)
\]

and means

\[
\left(
w^2,\ b^{-3},\ 1-b^{-1},\ 1-e^{-b^2},\
1-e^{-b^3}/b,\ 1-w^2
\right).
\]

All masses are at least gamma=w, the means are distinct interior values, and all six states are original. The actual unrestricted flat optima are eventually unique and equal to

\[
P_2=12345\mid6,quad P_3=12\mid345\mid6,
\quad Q_4=1\mid23\mid45\mid6,
\quad Q_5=1\mid23\mid4\mid5\mid6.
\tag{8}
\]

Their TOTAL-risk scales are

\[
U_2\sim w e^{b^3}b^2,\quad U_3\sim wb^2,
\quad U_4\sim wb,\quad U_5\sim(2+2\log2)w.
\]

The independent adjacent witness is S3=P3 and S4=12|3|45|6, with its two prices tending to 1 and 2. In fact tau23=tau45=1 and tau34 tends to 2. Therefore T tends to 2 and the literal t=2T tends to 4. The four shared witnesses in (8) have price exactly one, and the independent S3/S4 witness also lies within t for all sufficiently large b.

The pair e=23 crosses S3 between its cells 12 and 345; neither endpoint is singleton at S3. Atom 3 is singleton only at S4, so the repair in Section 3 does not apply. Every exact-three ancestor retaining e costs at least (1+o(1))wb^3, while any different finest pair costs at least (1+o(1))wb. These are lower bounds over all noncontiguous partitions and all complete chains, not only over the named witnesses. Consequently

\[
\tau_{2345}\sim\frac b{2+2\log2},\qquad
\frac{\tau_{2345}}T\sim\frac b{4+4\log2}\longrightarrow\infty.
\tag{9}
\]

The complete pair table, unrestricted flat comparisons, at-most/exact argument, and every full-chain ratio are proved in candidate_flat_check.md. They also show why this family satisfies the strong original ancestor budget: any partition merging atom 6 with another atom costs at least order wL/b^3, much more than R(12345). Thus P2 really is flat optimal; its budget is not inferred from an uncontrolled informal mass comparison.

## 6. Scope and retained failure record

The valid singleton-outside, contained-pair, singleton-endpoint, and pair-certificate repairs above do not cover all five-atom modes. The counterexample lies in the explicit remaining two-pair branch and rules out the hoped-for universal positive composition theorem even when the original two-cell ancestor and all four shared witnesses are flat optimal.

A preliminary informal diagnostic with a macroscopic left anchor was suspected to fail the P2/U2 condition; that diagnostic was not proved or used as evidence. The final family instead makes the entire first five-atom block rare and takes L=e^{b^5}, and its exact ancestor comparison is independently established. No numerical candidate or omitted failed run is involved.

The single-triple mode is not separately classified here. That remaining positive-subclass question is unnecessary for the negative answer to the common-ancestor theorem, since the two-pair mode already supplies a legal counterexample to it. No claim of external novelty or neural-network training advantage is made.
