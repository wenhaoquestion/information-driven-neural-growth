# M14: the second crossing pair closes the stated subclass

P09-M14-LOG-DEPLETION, 2026-10-25. Independent critical check of the new same-chain switch, its entropy consequence, and a finite inversion constant. The current protocol and seed were read; live controls matched CONTINUE28/RESUME10, active M14, and absent STOP files. Only this M14 directory is written. No numerical computation is used.

## 1. Hypotheses and checked conclusion

Use exactly the subclass in QUESTION.md. There is an actual interval matching witness

\[
P_3=12\mid34\mid56\preceq P_2,
\qquad P_2=1234\mid56\ \text{or}\ 12\mid3456,
\]

with R(P2)<=tU2 and R(P3)<=tU3, where t=2T. A best four-cell refinement P4 of P3 has R(P4)<=2tU4. The pair 23 satisfies rho23=H0+d23<=B0=tU5 and x2<=1/2<=x3. Original masses meet the same gamma floor, L=log(1/gamma), and every denominator is the actual flat TOTAL risk.

The new switch of atom 4 into the cells containing atom 5 is valid also when 45 crosses P2=1234|56. It does not require rho45 to be within the smaller t budget. Its r-dependent budget is carried explicitly at level five.

Together with the independently checked receiver entropy argument, the switch proves for this entire stated subclass

\[
\boxed{\tau_{2345}\le
64T\left(1+\frac{L}{\log(e+L)}\right)^{1/3}.} \tag{1}
\]

This is a conditional subclass theorem. It does not cover the costly-middle branch, same-half 23, nonmatching witnesses, or arbitrary six-state sources without the stated certificates.

## 2. A directed same-chain relabeling inequality

For disjoint cells D,C with posterior means y_D>=y_C, expressed in a chosen binary label, let z_D=m_D y_D and Z_C=m_C y_C. Evaluating the Jensen gap at y_C gives

\[
J(D,C)\le m_D d(y_D\Vert y_C)
\le z_D\log(y_D/y_C)
\le z_D\log(1/y_C)
\le\frac{z_D}{Z_C}R(C). \tag{2}
\]

The second KL term is nonpositive under y_D>=y_C. No common-half hypothesis is needed for (2); its direction must still be verified in each use.

When D is an original atom removed from its donor cell and added to C, the donor risk drops by at least H_D. The receiver's risk increases by H_D+J(D,C). Thus the TOTAL risk of that partition increases by at most J(D,C). This cancellation of H_D is needed for the multiplicative bound; one must not add H_D again.

If the same atom is reassigned to the cells of the same destination atom at every level of an existing hierarchy, nesting is preserved. Empty donor cells may reduce a count, which is legal in the at-most model. If an exact chain is desired, the accepted whole-cell exactification can be applied afterward without increasing risks. The original atom's mass and posterior have not changed.

## 3. Failure forces the matching edges to be expensive

Assume tau2345>rt with r>=16, and put k=r/2−2. If a matching pair f in {12,34,56} had rho_f<=(r−2)B0, a four-cell refinement of P3 retaining f could be selected with risk at most R(P4)+d_f. If P4 does not already retain f, keep one of its other matching pairs and replace the other by f. Every such pair lies inside P3.

With the exact-five partition retaining f, and the original P2,P3, the four ratios would be bounded by

\[
t,\quad t,\quad
2t+d_f/U_4\le rt,\quad
\rho_f/U_5\le(r-2)t.
\]

This would contradict tau2345>rt. Hence every matching pair has rho_f>(r−2)B0>rB0/2.

For i=3,4,5,6 put y_i=1−x_i and z_i=m_i y_i. They are ordered in the right half: 1/2>=y3>y4>y5>y6>0. Since H0<=B0,

\[
R(34),R(56)>(k+1)B_0.
\]

Subtracting their intrinsic entropies, each bounded by B0, and applying the accepted minority-label inequality (or (2) with a singleton report) gives

\[
z_3>kz_4,\qquad z_5>kz_6. \tag{3}
\]

If rho45>rB0/2, the same argument gives z4>kz5. The only new case is rho45<=rB0/2.

## 4. The affordable-at-scale-r pair 45: both parents, all four ratios

Suppose rho45<=rB0/2. Reassign original atom 4 to atom 5's cell at every level of the actual P2/P3/P4 chain. At level three, 12|34|56 becomes 12|3|456. At level two:

- 1234|56 becomes 123|456;
- 12|3456 is unchanged because 4 and 5 were already together.

At level four the old receiver is either {5} or {56}. The possible exact partitions become respectively 1|2|3|456, 12|3|456, or 12|3|45|6, depending on which matching pair was split. The middle case has only three cells at capacity four, which is permitted. These changes all belong to one hierarchy because they are the same atom reassignment at every level.

Whenever a receiver changes, its zero-label mean is at most y5<=y4, and its zero-label mass is at least z5. Equation (2) and the donor entropy cancellation therefore give, simultaneously at levels 2,3,4,

\[
R(P_j')\le(1+z_4/z_5)R(P_j).
\]

The exact-five partition retaining only pair 45 refines P4', since 4 and 5 are now in the same fine cell. This single full chain has its four ratios bounded by

\[
t(1+z_4/z_5),\quad
t(1+z_4/z_5),\quad
2t(1+z_4/z_5),\quad
\rho_{45}/U_5\le rt/2. \tag{4}
\]

Thus tau2345>rt forces

\[
z_4/z_5>r/2-1=k+1>k. \tag{5}
\]

This is the missing finite exchange. The fifth-level r-budget has not been treated as a t-budget, and the crossed parent 1234|56 is handled by explicitly changing it to 123|456. No lower bound on one fine cell's mass is used to upper-bound an ancestor's mass.

Combining (3), (5), and the expensive-45 alternative, both branches yield the same cascade

\[
z_3>kz_4,\qquad z_4>kz_5,\qquad z_5>kz_6. \tag{6}
\]

## 5. The original cheap pair 23 forces logarithmic depletion on the right

Let C_R be atom 3's receiver cell at the actual P4 level, before any switch. It is {3} or {34}; write its zero-label mass as Z_R. From (6),

\[
z_3\le Z_R\le z_3+z_4<2z_3,
\qquad Z_G:=z_3+z_4+z_5+z_6\le2z_3\le2Z_R. \tag{7}
\]

Set A=m2(1−x2), the zero-label mass of atom 2. Reassign atom 2 to atom 3's cells at every level of the original actual P2/P3/P4 chain, and use the fifth-level partition retaining 23. The P4 receiver is C_R. Every changed coarser receiver has at least its zero-label mass; if the coarse parent is 1234|56, that level is unchanged. Receiver means are on the right, so their zero-label probabilities are at most 1−x3<=1/2<=1−x2. Thus (2) applies in the required direction.

This full chain has ratios at most t(1+A/Z_R), t(1+A/Z_R), 2t(1+A/Z_R), and t. Failure at rt therefore forces

\[
A/Z_R>r/2-1\ge r/4. \tag{8}
\]

Let B=m3 x3. Since x3>=1/2, B>=z3>=Z_R/2. The full pair entropy is a function of its two label masses,

\[
F(a,b)=(a+b)h\bigl(b/(a+b)\bigr),
\]

which is nondecreasing in each argument. The pair 23 has zero and one masses at least A and B. Therefore

\[
\begin{aligned}
B_0&\ge\rho_{23}\ge R(23)\ge F(A,B)\\
&\ge F(rZ_R/4,Z_R/2)
\ge\frac{Z_R}{2}\log(1+r/2).
\end{aligned}
\]

Together with (7), this gives

\[
\boxed{Z_G/B_0\le\frac4{\log(1+r/2)}.} \tag{9}
\]

This check uses the specific right receiver and a directed reassignment. It does not replace a certificate on the two-atom side by one on the four-atom side.

## 6. An anchored entropy lower bound supplies the cubic factor

Let z=z5+z6, M56=m5+m6, MG=sum_{i=3}^6 m_i, and a=Z_G/z. From (6), z3>k²z5 and z4>k²z6, so

\[
a>1+k^2>k^2. \tag{10}
\]

The entropy envelope and elementary lower bound imply

\[
\frac{R(G)}{Z_G}
\ge\log(M_G/Z_G)
\ge\log(M_{56}/z)-\log a
\ge\frac{R(56)}z-1-\log a.
\]

This argument is valid even if Z_G exceeds M56; no invalid entropy evaluation with label mass larger than its total mass is made. The middle logarithmic lower bound is allowed to be negative.

All four original means lie in the right half. Thus H_G>=c0 Z_G with c0=2 log2, while H_G<=H0<=B0. Multiplying the previous display by Z_G/B0 and using 1+log a<=a gives

\[
\begin{aligned}
\frac{R(G)}{B_0}
&\ge a\frac{R(56)}{B_0}-\frac{1+\log a}{c_0}\\
&\ge a\left[\frac{R(56)}{B_0}-\frac1{c_0}\right]
>k^3.
\end{aligned} \tag{11}
\]

Here R56/B0>k+1, 1/c0<1, and (10) were used. This lower bound works in both branches for pair 45.

The original mass floor provides the opposite inequality

\[
R(G)\le H_G+(L+1)Z_G.
\]

For completeness, let y3 be the largest zero-label mean in G. Then Z_G>=m3 y3>=gamma y3, M_G<=1, and H_G>=Z_G log(1/y3). Applying the entropy upper envelope yields the stated inequality without normalizing G's mass. With (9), it follows that

\[
k^3<1+\frac{4(L+1)}{\log(1+r/2)}.
\]

Consequently

\[
\boxed{L+1>
\frac{(k^3-1)\log(1+r/2)}4
\ge\frac{r^3\log r}{2048},\qquad r\ge16.} \tag{12}
\]

The final constant is conservative: k>=r/4, k³−1>=k³/2 for r>=16, and log(1+r/2)>=log(r)/2 already give a stronger bound. No constant optimization is needed.

## 7. A clean finite inversion constant

Put

\[
s=\tau_{2345}/t,\qquad Y=L+1,\qquad
D=1+\frac L{\log(e+L)}.
\]

If s<=16, then s<=32 D^(1/3) because D>=1. If s>16, apply (12) for every 16<=r<s and let r increase to s. Continuity gives

\[
s^3\log s\le2048Y. \tag{13}
\]

In this case Y>=16³ log16/2048=8 log2>e, so log Y>1. Also

\[
\log(e+L)\le1+\log Y\le2\log Y,
\qquad D\ge\frac Y{\log(e+L)}.
\]

If s<=Y^(1/6), then s³<=sqrt Y. Since log(e+L)<=1+log Y<=2sqrt Y,

\[
s^3\le\frac{2Y}{\log(e+L)}\le2D.
\]

If instead s>Y^(1/6), then log s>(log Y)/6, and (13) gives

\[
s^3\le\frac{12288Y}{\log Y}
\le\frac{24576Y}{\log(e+L)}
\le24576D<32^3D.
\]

Both cases imply s<=32 D^(1/3). Finally t=2T gives exactly (1). This inversion is valid for the actual minimum-mass parameter L and for all sources in the stated subclass, without an asymptotic large-L restriction.

## 8. Scope and cost

The formerly missing rho45<=rB0/2 branch is resolved by an explicit hierarchy whose parent may change. The complete argument covers both permitted coarse parents and uses the actual t-budget 2/3/4 certificate. Every switch includes its fifth level and all four true ratios. General sources without the specified matching, affordable middle layer, and cross-half 23 certificate remain outside this theorem.

The proof neither assumes a common half for 45 without checking it nor infers a t-budget from its r-budget. It preserves original masses and posteriors and allows noncontiguous at-most output cells. Numerical/training runs: zero. No old proof rerun, parameter change, or write outside the authorized M14 directory.
