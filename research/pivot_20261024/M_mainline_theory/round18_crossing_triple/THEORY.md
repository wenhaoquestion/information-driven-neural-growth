# M18: a cubic upper bound for the crossing triple

P09-M18-CROSSING-TRIPLE. Local date 2026-10-25. All logarithms
are natural. The group-level coarse entropy bound retains its U4
denominator throughout. The new proof supplies the missing powers
by an actual triple repair and true flat-four competitors.

## 1. Model, domain, and theorem

There are six original masses m_i>=gamma>0 summing to one and
ordered binary means 0<=x1<=...<=x6<=1. Write

\[
R(D)=m_Dh(x_D),\quad H_i=m_ih(x_i),\quad H_0=\sum_iH_i,
\quad R(P)=\sum_{D\in P}R(D),\quad U_k=\min_{|P|\le k}R(P).
\]

Here h is binary Shannon entropy and every flat minimum allows
arbitrary noncontiguous deterministic cells. The full price tau
minimizes max_{k=2,3,4,5} R(Pk)/Uk over one nested deterministic
at-most-capacity chain. Let T be the maximum of the three separately
optimized adjacent prices on this source, t=2T, and L=log(1/gamma).

Define J(A,B)=R(A union B)-R(A)-R(B), d_ij=J(i,j), and
rho_D=H0+R(D)-sum_{i in D}Hi. In particular rho_ij is the
exact-five risk retaining pair ij, and rho_345 is the exact-four
risk of 1|2|345|6.

The actual witness assumptions are exactly

\[
\begin{aligned}
&P_2=12\mid3456,\quad P_3=12\mid34\mid56,
&&R(P_k)\le tU_k\quad(k=2,3),\\
&S_3=1\mid234\mid56,\quad S_4=1\mid234\mid5\mid6,
&&R(S_k)\le tU_k\quad(k=3,4),\\
&S_{23}=1\mid23\mid4\mid5\mid6,
&&\rho_{23}\le tU_5,\quad x_2\le1/2\le x_3.
\end{aligned}
\tag{1}
\]

**Theorem.** Every such source in the finite normalized domain has

\[
\boxed{\tau/T\le32[1+\log(1/\gamma)]^{1/3}.}
\tag{2}
\]

No exact-flat assumption on the witnesses, affordable matching
middle, rho34<=tU5, or rho56<=tU5 is required. The output may
change every layer and is allowed to be noncontiguous and at most
capacity. The constant is sufficient, not optimized.

The finite cheap cross-half witness automatically ensures U5>0.
Indeed A=m2(1-x2)>0 and B3=m3x3>0, and homogeneous binary
entropy F(a,b)=(a+b)h(b/(a+b)) gives rho23>=F(A,B3)>0.
Thus every Uk>0 and t>=2. Endpoint and repeated posteriors are
otherwise included. Sources with U5=0 have pure original labels
and a zero-risk at-most chain, but their normalized objective
requires a 0/0 convention; they cannot satisfy the finite cheap
cross-half threshold in (1).

This is an upper theorem for the specified crossing-triple class.
There is no accepted matching lower bound for this class. We do
not assume the M15 family satisfies (1), claim a Theta order,
or extend (2) to other witness shapes or general G6.

## 2. Complete candidate chains

Let S_e be the exact-five partition retaining only pair e. The
two supplied matching repairs are actual full chains:

| Candidate | Capacity 2 | Capacity 3 | Capacity 4 | Capacity 5 |
|---|---|---|---|---|
| C12 | P2 | P3 | 12\|34\|5\|6 | S12 or S34 |
| C56 | P2 | P3 | 1\|2\|34\|56 | S34 or S56 |
| CL | 1234\|56 | S3 | S4 | S23 |
| CR | 1\|23456 | S3 | S4 | S23 |

Their respective matching-repair risk ratios are bounded by

\[
\begin{array}{ll}
C12:&t,\ t,\ t+d_{12}/U_4,\
\min(\rho_{12},\rho_{34})/U_5,\\
C56:&t,\ t,\ t+d_{56}/U_4,\
\min(\rho_{34},\rho_{56})/U_5.
\end{array}
\tag{3}
\]

These follow from rho34<=rho234=R(S4)<=tU4. The fourth
risks are H0+d12+d34 and H0+d34+d56, respectively.
The final choices in (3) are evaluated against U5, not U4.

For CL and CR, the first ratios are respectively

\[
N_L/U_2=\frac{R(1234)+R(56)}{U_2},\qquad
N_R/U_2=\frac{H_1+R(23456)}{U_2},
\]

and the remaining three ratios are each at most t. Both ancestors
really coarsen this round's S3.

The additional repair used below is

\[
C345:\quad
P_2,\quad12\mid345\mid6,\quad1\mid2\mid345\mid6,\quad S_{34}.
\tag{4}
\]

Its four ratios are bounded by

\[
t,\quad\frac{\rho_{345}+d_{12}}{U_3},\quad
\frac{\rho_{345}}{U_4},\quad\frac{\rho_{34}}{U_5}.
\tag{5}
\]

The third risk identity R12+R345+H6=rho345+d12 is exact.
This ratio is not assumed to be at most 2t a priori; it will be
proved affordable using both failed matching repairs.

## 3. The group-level coarse obstruction, with its correct denominator

Set

\[
v=U_5>0,\quad\lambda=U_4/v\ge1,\quad B_0=tv,
\quad\ell=L+1,\quad c_0=2\log2>1.
\tag{6}
\]

The supplied group-level interface is

\[
\boxed{r>1,\quad\tau>rt
\quad\Longrightarrow\quad
\ell>(\log2)(r-1)\frac{U_2}{U_4}.}
\tag{7}
\]

We recall its short proof to make the resource used explicit.
For components of masses M,m, with m>=gamma and M+m<=1,
the component-indicator entropy bounds their Jensen gap by

\[
J\le M\log(1+m/M)+m\log(1+M/m)
\le m[1+\log((M+m)/m)]\le m\ell.
\tag{8}
\]

This holds both for original atom 2 and for the aggregate 34,
whose mass m34=m3+m4 is at least gamma. The actual coarse
risk differences obey

\[
\begin{aligned}
N_L-R(P_2)&=J(12,34)-J(34,56)\le m_{34}\ell,\\
N_R-R(P_2)&=J(3456,2)-d_{12}\le m_2\ell.
\end{aligned}
\tag{9}
\]

Full-chain failure of CL and CR and R(P2)<=tU2 therefore give
(r-1)tU2<min(m2,m34)ell. Put B34=m3x3+m4x4.
Cross-half ordering implies min(m2,m34)<=2min(A,B34), while

\[
R(234)\ge F(A,B_{34})\ge c_0\min(A,B_{34}),
\qquad R(234)\le tU_4.
\]

Cancelling t proves (7). Its denominator is U4 throughout the
proof below. The cheap23 budget has not paid for group34.
The new work is to force U2/U4 to be quadratic in a failed
full-chain threshold.

## 4. Right-half entropy facts

Write z_i=m_i(1-x_i) for i=3,4,5,6 and Z_D=sum_{i in D}z_i.
All these means lie in [1/2,1], so

\[
c_0 Z_{3456}\le H_3+H_4+H_5+H_6\le H_0\le v.
\tag{10}
\]

If adding a group D to E raises the zero-label fraction and
Z_E>0, monotonicity of h(q)/q yields the TOTAL-risk bound

\[
R(D\cup E)\le(1+Z_D/Z_E)R(E).
\tag{11}
\]

For a subgroup E inside G, with Z_E>0, put a=Z_G/Z_E>=1.
The elementary entropy envelopes and M_G>=M_E give

\[
R(G)\ge aR(E)-Z_G(1+\log a).
\tag{12}
\]

Indeed R(G)>=Z_G log(M_G/Z_G) and
R(E)<=Z_E[log(M_E/Z_E)+1]. No restriction Z_G<=M_E is
needed. For G contained in 3456, (10) and 1+log a<=a imply

\[
\boxed{R(G)/v\ge a[R(E)/v-1/c_0].}
\tag{13}
\]

All applications below prove the positive denominators before
using these formulas. The entropy baseline is v=U5, while the
group-level coarse obstruction retains U4.

## 5. Small U4/U5: a new affordable three-cell repair

Assume r>=16, tau>rt, and lambda<r. Since
rho34<=R(S4)<=tU4<rtv, both matching repairs in (3) may use
the fine pair 34. Their failure forces, with q=r-1,

\[
d_{12}>qtU_4,\qquad d_{56}>qtU_4.
\tag{14}
\]

Both gaps occur in the same actual matching P3. Consequently

\[
tU_3\ge R(P_3)>2qtU_4,\qquad U_3>2qU_4.
\tag{15}
\]

Now test the additional complete chain C345. If rho345<=rtU4,
its capacity-three ratio in (5) satisfies

\[
\frac{\rho_{345}+d_{12}}{U_3}
\le t+\frac{rtU_4}{U_3}
<t+\frac{rt}{2q}<2t\le rt.
\tag{16}
\]

Its coarse ratio is at most t, its fourth ratio at most rt,
and its fine ratio at most t lambda<rt. Thus full failure requires

\[
\rho_{345}>rtU_4,\qquad
D=R(345)>(rt\lambda-1)v.
\tag{17}
\]

This step is new: the third-layer budget is paid using the two
matching gaps in (15), rather than assumed from the given S3.

Let W=R(56). From (14), W>qt lambda v. Necessarily z5>0:
if x5=1, ordering forces x6=1 and W=0. If z6>0, (11) gives
W<=(1+z5/z6)H6<=(1+z5/z6)v. Thus z5>(qt lambda-1)z6.
If z6=0, Z56=z5 directly. Both cases imply

\[
Z_{56}\le2z_5.
\tag{18}
\]

Adding the group 34 to atom 5 raises the zero fraction. Hence

\[
D\le(1+Z_{34}/z_5)H_5\le(1+Z_{34}/z_5)v.
\]

By (17), Z34/z5>rt lambda-2. Therefore, for G=3456,

\[
a=Z_G/Z_{56}>\frac{rt\lambda-2}{2}
\ge\frac{rt\lambda}{4}.
\tag{19}
\]

The anchor (13) at E=56 then yields

\[
\frac{R(3456)}v
\ge a(W/v-1/c_0)
>\frac{rq\,t^2\lambda^2}{8}.
\tag{20}
\]

Here qt lambda>=30, so qt lambda-1/c0>qt lambda/2.
The actual P2 budget gives

\[
\boxed{\frac{U_2}{U_4}\ge
\frac{R(3456)}{t\lambda v}>
\frac{rq\,t\lambda}{8}.}
\tag{21}
\]

Keeping the U4 denominator in (7), we obtain

\[
\ell>\frac{\log2}{8}r q^2t\lambda>r^3/128.
\tag{22}
\]

We used only q>=r/2, t>=2, lambda>=1 and log2>1/2.
There was no restriction on t in this small-lambda argument.

## 6. Large U4/U5: true flat competitors supply the other links

Assume lambda>=r and first consider t<=r/2. The unrestricted
flat-four minimization allows both 1|23|45|6 and 1|23|4|56.
They give

\[
U_4\le\rho_{23}+d_{45},\qquad
U_4\le\rho_{23}+d_{56}.
\]

The genuine cheap23 budget therefore forces

\[
\boxed{d_{45},d_{56}\ge(\lambda-t)v\ge\lambda v/2.}
\tag{23}
\]

This is where the original cheap fine pair is used to supplement
the group-level interface. Neither 45 nor 56 is called affordable.
In particular W=R56>=lambda v/2>0 forces z5>0, and then
ordering also gives z4>0.

By (11),

\[
R(45)\le(1+z_4/z_5)H_5\le(1+z_4/z_5)v,
\quad z_4\ge(\lambda/2-1)z_5\ge\lambda z_5/4.
\tag{24}
\]

If z6>0, the same argument for 56 gives
z5>=(lambda/2-1)z6>=lambda z6/4. If z6=0, handle it
directly. Thus in both cases Z56<=2z5.

### 6.1 The fine pair 34 is too expensive

Suppose rho34>rtv. The TOTAL pair risk satisfies
R34>(rt-1)v. Applying (11) to 3 and 4 gives

\[
z_3>(rt-2)z_4\ge(rt/2)z_4.
\tag{25}
\]

Combining (24), (25), and Z56<=2z5 yields

\[
a=Z_{3456}/Z_{56}>rt\lambda/16.
\tag{26}
\]

Since W/v>=lambda/2 and lambda>=16, the anchor (13) gives

\[
R(3456)/v\ge a(W/v-1/c_0)>rt\lambda^2/64.
\tag{27}
\]

The actual P2 budget then implies
U2/U4>r lambda/64>=r^2/64. Applying (7),

\[
\ell>(\log2)q r^2/64>r^3/256.
\tag{28}
\]

The comparison used rho34 as an actually expensive fine risk,
not as a group34 risk incorrectly paid by U5.

### 6.2 The fine pair 34 is affordable at the test threshold

Suppose instead rho34<=rtv. In C56 its fine layer is now
affordable, so failure of (3) forces

\[
d_{56}>qtU_4=qt\lambda v,
\qquad W>qt\lambda v.
\tag{29}
\]

Equation (24) still holds. With E=56 and G=456,
a=Z456/Z56>=lambda/8. Applying (13) gives

\[
R(456)/v\ge a(W/v-1/c_0)>qt\lambda^2/16.
\tag{30}
\]

Since R456<=R3456<=tU2,
U2/U4>q lambda/16. Inserting this into (7) yields

\[
\ell>(\log2)q^2\lambda/16>r^3/128.
\tag{31}
\]

Both large-lambda fine-price alternatives are therefore covered.
The effect of U4/U5 is explicit in every displayed comparison.

## 7. Large t and finite inversion

It remains, in the large-lambda case, to consider t>r/2.
The accepted M8 general whole-chain theorem states

\[
\tau\le\frac{1+\sqrt{L+1}}{\log2}\le4\sqrt\ell.
\tag{32}
\]

The source is [round8_all_levels/THEORY.md, §1, equations (2)–(3)](../round8_all_levels/THEORY.md).
Only this accepted statement is used, without re-auditing its proof.
Its strict-interior/distinct formulation extends to the present
U5>0 domain by fixing masses and approximating xi by
(1-epsilon)xi+epsilon i/7. There are finitely many partitions
and full chains, so positive-denominator normalized minima converge.
The approximants need not preserve (1), because (32) is general.

If tau>rt and t>r/2, (32) gives

\[
\ell>r^4/64\ge r^3/4\qquad(r\ge16).
\tag{33}
\]

Together with (22), (28), and (31), the uniform obstruction is

\[
\boxed{r\ge16,\quad\tau>rt
\quad\Longrightarrow\quad\ell>r^3/256.}
\tag{34}
\]

Take r=16 ell^(1/3). Failure would imply
ell>r^3/256=16 ell, impossible. Hence

\[
\tau\le16t\ell^{1/3}=32T(1+L)^{1/3},
\]

proving (2). In the cases handled by the new inequalities,
simultaneous failure of the explicitly listed complete candidates
already gives the contradiction. In the remaining large-t range,
the accepted general whole-chain theorem supplies a valid chain.
The proof never concatenates independently chosen middle layers.

## 8. Boundaries, scope, and records

Posterior ties cause no issue for concavity or the label-fraction
inequalities. Every division by z5 is preceded by a strictly
positive R56, which excludes x5=x6=1 and proves z5>0.
If z6=0, Z56=z5 is used directly. In the large-lambda case,
z4>0 follows from x4<=x5<1. All anchor denominators are therefore
positive. No strict-flat uniqueness or hidden contiguity restriction
enters the argument.

The main new ingredient in the small-lambda branch is the complete
triple345 repair whose third-layer risk is controlled by the two
failed matching gaps. The large-lambda branch uses the true flat-four
competitors with cheap23 to force 45 and 56, closing the fine
budget alternatives without replacing U4 by U5 in (7).

Parallel branch proofs are in [middle_branch.md](middle_branch.md)
and [fine_branch.md](fine_branch.md). An additional internal-34
risk bound is preserved in [independent_route.md](independent_route.md);
it is auxiliary and not required by this proof. Failed routes and
costs are in [FAILED_ROUTES.md](FAILED_ROUTES.md), and the bounded
independent integrated review is [final_check.md](final_check.md).

This result does not imply a matching lower bound for this class,
cover the right-side old parent, settle other independent witnesses,
or close general G6. No accepted old family was recalculated.

One next question: keeping the same matching P2/P3 and cheap23,
does the cubic upper rate hold with S3=1|2345|6 and
S4=1|234|5|6? This different third-layer interface has not
been started in this round.

Numerical/training runs: zero; numerical runtime: zero seconds.
Only this round is written. Historical results, failures and costs
are preserved. No external originality or neural-network quality,
scale or training-cost benefit is certified; older final obligations
remain in force.
