# M12: pair forcing, minority depletion, and a conditional quartic obstruction

P09-M12-NORMALIZED-UPPER, 2026-10-25. Pure analytic work. This note proves a new risk-valued insertion inequality and a depletion condition forced by failure of that insertion. It then combines the depletion with the new entropy product from entropy_obstruction.md to obtain a conditional fourth-power mass-floor bound. No numerical or training computation is used, and no older-round proof is re-audited.

**Scope.** The principal theorem starts from one actual interval 2/3/4 chain. It does not assume that three independent adjacent witnesses already make such a chain. The output may be noncontiguous. The general target tau2345 <= C T (1+L)^(1/4) remains open because the required shared 2/3/4 risk certificate and the specified four-atom configuration have not been extracted from every global obstruction.

## 1. Notation and an endpoint-addition inequality

The source consists of six original atoms with positive masses p_i>=gamma, total mass one, and distinct interior binary posteriors x_i, indexed in increasing posterior order. Let L=log(1/gamma). All risks are TOTAL Shannon risks and all Uk are the actual unrestricted flat minima. For an original pair e={a,b}, with xa<xb, write

\[
\rho(e)=H_0+d_e
\]

for the risk of the exact-five partition S_e retaining only e. No globally cheapest-pair assumption is made.

For a nonempty group B with mass M and zero-label mass Z, write q=Z/M. The function

\[
f(q)=h(q)/q
\]

satisfies

\[
f'(q)=\log(1-q)/q^2<0\qquad(0<q<1).
\tag{1}
\]

If an added original atom a has zero-label fraction 1-xa at least q, its addition raises the group's zero fraction. Let A=pa(1-xa). Then (1) gives the exact risk inequality

\[
\boxed{R(B\cup\{a\})
\leq\left(1+\frac A Z\right)R(B).}
\tag{2}
\]

Indeed the new zero mass is Z+A and its zero fraction q-prime is at least q; hence R(B+a)=(Z+A)f(q-prime)<=(Z+A)f(q). The reflected statement uses success-label mass: adding b with xb at least the receiving group's success fraction gives the same bound with B=pb xb and the group's success mass in the denominator.

This is a total-risk inequality with an actual minority/label-mass denominator. It does not replace Uk by excess risks. It also retains the dependence on the direction of the transfer; the two directions need not have comparable cost.

## 2. One deterministic recoding forces a pair through every level

Let

\[
\Pi_4\preceq\Pi_3\preceq\Pi_2
\tag{3}
\]

be one exact interval chain, with capacities 4,3,2. Its original risks need not be optimal. Suppose a and b lie in different Pi4-cells, denoted C_L and C_R, respectively. Define

\[
Z_L=\sum_{i\in C_L}p_i x_i,
\qquad
Z_R=\sum_{i\in C_R}p_i(1-x_i),
\]

and endpoint label masses

\[
A=p_a(1-x_a),\qquad B=p_bx_b.
\tag{4}
\]

The denominators ZL,ZR are positive. They are the success mass of the left receiving cell and the zero mass of the right receiving cell. In the cross-half application below these are the relevant tail-label quantities. The statement itself does not need a and b to be neighboring original atoms.

**Theorem 1 (simultaneous pair forcing).** There is one deterministic exact 2/3/4/5 chain retaining e at level five with

\[
\boxed{R(P_k)\leq(1+\eta)R(\Pi_k),\quad k=2,3,4,
\qquad R(P_5)=\rho(e),}
\tag{5}
\]

where

\[
\eta=\min\left\{\frac A{Z_R},\frac B{Z_L}\right\}.
\tag{6}
\]

If Pi4 already contains e, the original chain followed by S_e is feasible with no inflation and no recoding is needed.

**Proof.** Consider first moving atom a into the cell of b at every level of (3): every atom other than a keeps its old labels, and a receives the labels that b had at levels 2,3,4. This is a modification of the deterministic encoder assignments, not a modification of source probabilities or posteriors. The three resulting partitions remain nested and have at most their old capacities, even if an old cell becomes empty. Both endpoints now have the same label at all three levels.

At a level where the old labels of a and b were already equal, nothing changes. At any other level, the old receiver B_k containing b is an interval strictly to the right of the cell containing a. Thus every atom in B_k has posterior greater than xa, and its zero-label fraction is at most 1-xa. Inequality (2) applies. Its old zero mass is at least ZR because C_R is contained in B_k.

Let A_k denote the old source cell containing a. Removing a from A_k decreases its entropy by at least H_a=p_a h(x_a), by concavity and nonnegative entropy. Therefore the new level-k risk is at most

\[
\begin{aligned}
R(\Pi_k)-H_a-R(B_k)+R(B_k\cup\{a\})
&\leq R(\Pi_k)+\frac A{Z(B_k)}R(B_k)\\
&\leq\left(1+\frac A{Z_R}\right)R(\Pi_k).
\end{aligned}
\tag{7}
\]

The same reasoning, reflected and applied to moving b into the old cell of a at every level, gives a second deterministic nested family with risks at most

\[
\left(1+\frac B{Z_L}\right)R(\Pi_k),\qquad k=2,3,4.
\tag{8}
\]

Choose the one direction with the smaller multiplier. This is one common direction at all levels, not a separately chosen move at each capacity and not a random mixture of hierarchies.

The exact-five partition S_e refines the recoded fourth layer, because e is retained and all other original atoms are singleton at that fifth level. Apply the accepted whole-chain exactification with S_e kept as its finest level. It supplies exact 2,3,4 layers refining the recoded at-most layers, without increasing their risks. This proves (5). The resulting cells can be noncontiguous; that is allowed by the original model. QED.

The interval hypothesis is used only for the original certificate (3), to compare the added endpoint's label fraction to every receiver cell. This theorem does not assert interval optimality of a full hierarchy. The absence of a shared low-price interval chain cannot be repaired by citing separate adjacent interval witnesses.

## 3. Failure forces a quantified depleted receiving cell

Assume now that (3) is an actual risk certificate with

\[
R(\Pi_k)\leq tU_k,\qquad k=2,3,4,
\quad t\geq1,
\tag{9}
\]

and that the fine pair is affordable at the same base budget:

\[
\rho(e)\leq tU_5.
\tag{10}
\]

Theorem 1 yields the source-risk inequality

\[
\boxed{\tau_{2345}
\leq t\left(1+\min\{A/Z_R,B/Z_L\}\right).}
\tag{11}
\]

Consequently, if for some r>1 the unrestricted full price satisfies tau2345>rt, then e cannot already lie in a Pi4-cell and both strict inequalities hold:

\[
\boxed{Z_R<\frac A{r-1},\qquad Z_L<\frac B{r-1}.}
\tag{12}
\]

These are necessary numerical risk/mass conditions on the actual certificate and the affordable pair. They are stronger than a list of crossing shapes and allow changes to every output layer.

For the cross-half case xa<=1/2<=xb, both endpoints are boundaries of a potential same-half guard on their respective sides. Put c0=2 log2. The entropy chord gives

\[
R(e)\geq c_0\min\{\text{success mass of }e,
\text{zero mass of }e\}.
\]

Since A is at most the zero mass of e and B is at most its success mass,

\[
\min(A,B)\leq R(e)/c_0\leq\rho(e)/c_0.
\tag{13}
\]

Thus at least one of the two directions in (12) gives a certified receiving cell with

\[
\boxed{Z_{\rm rec}
<\frac{\rho(e)}{c_0(r-1)}
\leq\frac{tU_5}{c_0(r-1)}.}
\tag{14}
\]

If A<=rho(e)/c0, the certified receiving cell may be taken on the right and contains b; if B<=rho(e)/c0, it may be taken on the left and contains a. At least one choice is available, and both may be. A subsequent guard must lie on that same certified side; it is not legitimate to transfer depletion to the opposite side just because a convenient configuration occurs there.

## 4. Exact interface with a 2/3-extendable three-cell partition

Let Pi2,Pi3 be an actual exact interval 2/3 witness with risks at most tUk. For any interval exact-four refinement Pi4 of Pi3, set

\[
t_* =\max\{t,R(\Pi_4)/U_4\}.
\tag{15}
\]

Theorem 1 and the depletion consequence apply with this actual t-star, provided rho(e)<=t-star U5. One may choose Pi4 minimizing risk among refinements of Pi3. This minimizer can be chosen interval: only one Pi3-cell is split into two, and the accepted scalar binary quantization argument gives a contiguous minimizing split within that fixed parent cell.

In particular, for an affordable e with rho(e)<=tU5 and r>2, a failure tau2345>rt implies the following concrete alternative for that witness:

- its best four-cell refinement has risk greater than 2tU4; or
- after taking that best refinement, both receiving-label bounds in (12) hold with the smaller failure ratio r/2, hence at least one receiving cell has
  \[
  Z_{\rm rec}<\frac{tU_5}{c_0(r/2-1)}.
  \tag{16}
  \]

In the second case, use t-star<=2t and (11): if either transfer ratio were at most r/2-1, the full chain would have price at most rt. The fine-pair mass bound still uses the original rho(e)<=tU5, which gives (16).

This is a proved risk-valued obstruction starting from a 2/3-extendable partition. The first branch is a genuine unresolved middle-refinement cost; it cannot be dismissed by substituting an unrelated independent 3/4 witness. No claim that this alternative already implies the universal quarter-power bound is made.

## 5. A four-atom guard converts the depletion to a quartic mass-floor bound

This section combines the new depletion with the current-round budgeted product and amplification inequalities proved in entropy_obstruction.md. State the added structural hypothesis explicitly.

Assume (9)–(10), xa<=1/2<=xb, tau2345>rt, and r>=4. Select a certified depleted side from (14). Suppose that side has four distinct original atoms G in the same posterior half, with the corresponding pair endpoint at the inner end:

- on the left, G is ordered increasingly and its largest posterior is xa; or
- on the right, G is ordered increasingly and its smallest posterior is xb.

Suppose each of the three successive pairs in this ordered four-atom list is absent from the cheap-pair graph E_(rt), meaning

\[
\rho(i,j)>rtU_5
\tag{17}
\]

for those three pairs. The pairs in this selected list need not be neighboring atoms in the full source; the required condition concerns their actual original-pair risks.

Set the common entropy budget A0=tU5. The guard's intrinsic entropy H_G is at most H0, hence at most A0. For any of its pairs,

\[
R(ij)=\rho(ij)-H_0+H_i+H_j
>rA_0-H_0\geq(r-1)A_0.
\tag{18}
\]

The distinction between merged pair TOTAL risk and rho, which additionally includes all outside baseline terms, is retained in (18).

Order the four guard means in increasing minority fraction: this is the original order on the left and its reflection on the right. Let zi be their minority masses. The endpoint a or b is then the fourth guard atom. The current-round pair minority inequality used in entropy_obstruction.md gives

\[
R(i,i+1)\leq A_0\left(1+\frac{z_{i+1}}{z_i}\right).
\]

Combining with (18),

\[
z_{i+1}>(r-2)z_i.
\]

Because r>=4, summing the resulting geometric bound gives

\[
Z_G=\sum_{i=1}^4z_i
<2z_{\rm endpoint}
\leq2Z_{\rm rec}
<\frac{2A_0}{c_0(r-1)}
\leq\frac{K A_0}{r-2},
\qquad K=2/c_0.
\tag{19}
\]

The endpoint is in the certified Pi4 receiving cell, so its minority mass is at most that cell's corresponding label mass. The other guard atoms need not lie in that cell; their masses are controlled by the three expensive links, not by an unsupported containment assertion.

The budgeted four-cell product from entropy_obstruction.md, applied to (18), gives

\[
R(G)/A_0\geq\tfrac12(r-2)^3.
\]

Its minority-sensitive mass-floor bound gives

\[
R(G)\leq H_G+(L+1)Z_G.
\]

Using H_G<=A0 and (19), and writing x=r-2>=2, yields

\[
L+1\geq\frac{x}{K}\left(\tfrac12x^3-1\right)
\geq\frac{x^4}{4K}.
\]

Therefore this fully specified obstruction satisfies the finite inequality

\[
\boxed{L+1\geq\frac{c_0}{8}(r-2)^4
=\frac{\log2}{4}(r-2)^4.}
\tag{20}
\]

No asymptotic error or source-dependent constant is used in (20). The extra inverse-r minority depletion is supplied by the new pair-forcing theorem, while the three expensive guard links supply the cubic product. This is a conditional normalized quartic obstruction, not an assumed universal alternating-path classification.

## 6. Exact remaining gap and a failed inference

The new proved assertions are (5), the necessary two-sided depletion (12), its normalized version (14), the 2/3-witness alternative in Section 4, and the conditional fourth-power bound (20). They use actual Uk and original masses, and their constructions preserve one deterministic full chain.

Two missing implications prevent a universal theorem at present:

1. Separate low-price 2/3 and 3/4 witnesses do not yet supply the actual common 2/3/4 certificate (9) with t=O(T). Section 4 records the best-four-refinement alternative rather than silently discarding it.
2. Even with such a certificate, failure to insert a cheap cross-half pair does not yet imply that the certified depleted side contains four same-half atoms with all three required expensive pairs. The opposite side may contain more atoms, and a cheap pair inside a prospective guard invalidates the product hypothesis.

The failed shortcut would be to infer either of these statements from separate adjacent intervalization or from the shape of the M11 example. Neither is justified. Original intervality is used only for the explicitly supplied chain; arbitrary noncontiguous output recodings remain admissible and are included in the risk bound.

The combined main proof proposes one next step: specialize to an actual matching 2+2+2 coarse witness and use the other adjacent witnesses to repair an inexpensive crossing pair or force the four-atom depleted configuration at controlled budgets. The restricted-four branch in Section 4 is one concrete risk obstruction that this step must handle. Until the required risk-preserving implication is proved, this note does not claim tau2345 <= C T (1+L)^(1/4), nor a counterexample to that target.

Numerical/training usage: zero. No installation, upload, external source, old-certificate rerun, other-line write, or new/contacted user chat was used. These are internal analytic results and do not certify external originality or neural-network benefits.
