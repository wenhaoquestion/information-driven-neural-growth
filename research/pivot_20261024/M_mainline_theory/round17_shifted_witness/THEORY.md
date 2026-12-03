# M17: a cubic upper bound for the central shifted witness

P09-M17-SHIFTED-WITNESS. Local date 2026-10-25. All logarithms
are natural. The new argument works directly in the central
configuration. It does not assume transfer to the M16 witness and
does not import M16's two-sided coarse obstruction.

## 1. Model and theorem

There are six positive original masses m_i>=gamma summing to one,
with ordered binary posterior means 0<=x1<=...<=x6<=1. For a cell D,
let R(D)=m_D h(x_D), where h is binary Shannon entropy. Set

\[
H_i=m_i h(x_i),\quad H_0=\sum_iH_i,\quad
R(P)=\sum_{D\in P}R(D),\quad U_k=\min_{|P|\le k}R(P).
\]

The flat minima allow arbitrary noncontiguous deterministic cells.
The full price tau is the minimum of max_{k=2,3,4,5} R(Pk)/Uk
over one nested deterministic at-most-capacity chain. Let T be the
maximum of the three independently optimized adjacent prices on
this same source, t=2T, and L=log(1/gamma).

Write J(A,B)=R(A union B)-R(A)-R(B), d_ij=J(i,j), and
rho_D=H0+R(D)-sum_{i in D}Hi. Thus rho_ij is the exact-five
risk retaining pair ij, and rho_345 is the exact-four risk of
1|2|345|6.

The hypotheses are precisely the actual witnesses

\[
\begin{aligned}
&P_2=12\mid3456,\quad P_3=12\mid34\mid56,
&&R(P_k)\le tU_k\quad(k=2,3),\\
&S_3=1\mid2345\mid6,\quad S_4=1\mid23\mid45\mid6,
&&R(S_k)\le tU_k\quad(k=3,4),\\
&S_{23}=1\mid23\mid4\mid5\mid6,
&&\rho_{23}\le tU_5,\quad x_2\le1/2\le x_3.
\end{aligned}
\tag{1}
\]

**Theorem.** Every source satisfying (1) on the positive-denominator
domain satisfies

\[
\boxed{\tau/T\le32[1+\log(1/\gamma)]^{1/3}.}
\tag{2}
\]

The constant is a convenient sufficient value. No condition is
imposed on rho45/U5 or rho56/U5 beyond what is proved below. The
given witnesses need not be exact flat optima; the output may change
every layer and may be noncontiguous. No affordable matching middle
is assumed.

The denominator domain requires no hidden restriction. Let
A=m2(1-x2), B=m3x3. Both are positive by (1). Homogeneous binary
entropy F(a,b)=(a+b)h(b/(a+b)) gives rho23>=R23>=F(A,B)>0.
Thus a finite threshold in (1) forces U5>0, and consequently all
Uk>0 and t>=2. Equal and endpoint posteriors are otherwise allowed.
If U5=0 outside this finite-threshold subclass, all original labels
are pure and a zero-risk at-most chain exists; normalized ratios
then need an explicit 0/0 convention. We make no division by zero.

No matching lower bound is claimed for the present central class.
In particular the accepted M15 family is not assumed to satisfy
the new S3 hypothesis. The theorem is a central-configuration upper
bound, not a closure of its worst order or a general G6 theorem.

## 2. Actual full chains and their four prices

Let S_e denote the exact-five partition retaining only pair e.
The following are compatible full chains in capacity order 2,3,4,5:

| Candidate | 2 | 3 | 4 | 5 |
|---|---|---|---|---|
| C12 | P2 | 12\|345\|6 | 12\|3\|45\|6 | S12 or S45 |
| C345(e) | P2 | 12\|345\|6 | 1\|2\|345\|6 | S_e, e=34 or 45 |
| CL | 123\|456 | 123\|45\|6 | S4 | S23 |
| CR | 1\|23456 | S3 | S4 | S23 |

The supplied C12 repair has four ratios bounded by

\[
t,\quad2t,\quad t+d_{12}/U_4,\quad
\min(\rho_{12},\rho_{45})/U_5.
\tag{3}
\]

Moving 2 from 2345 into 1 increases the third risk by at most
d12, and the fourth risk changes by exactly d12-d23.
Also d12<=R(P3)<=tU3.

For C345(e), the four ratios are bounded by

\[
t,\quad2t,\quad \rho_{345}/U_4,\quad \rho_e/U_5.
\tag{4}
\]

Both pairs 34 and 45 are contained in the same actual triple, so
each gives a legal fifth layer. Moreover, because 1|2|345|6
refines the actual central S3,

\[
\rho_{345}\le R(S_3)\le tU_3.
\tag{5}
\]

The new CL chain explicitly changes the third layer. Put
V=R(123), D=R(456). Its four ratios are

\[
\frac{V+D}{U_2},\qquad
\frac{V+R(45)+H_6}{U_3},\qquad\le t,\qquad\le t.
\tag{6}
\]

For CR the ratios are

\[
\frac{H_1+R(23456)}{U_2},\qquad\le t,\qquad\le t,
\qquad\le t.
\tag{7}
\]

Thus CL is not the invalid assertion that 123|456 coarsens the
original central S3. Its changed third layer is shown in the table
and in (6), including its actual risk.

## 3. A new coarse entropy obstruction at the U3 scale

Set

\[
v=U_5>0,\quad B_0=tv,\quad\lambda=U_4/v\ge1,
\quad\ell=L+1,\quad c_0=2\log2>1.
\tag{8}
\]

**Lemma 1.** For r>2, full-chain failure tau>rt implies

\[
\boxed{\ell>(\log2)(r-2)\frac{U_3}{v}.}
\tag{9}
\]

For an original atom i of mass m_i and a disjoint group of mass M,
the component-indicator entropy bounds their Jensen gap:

\[
\begin{aligned}
J(D,i)&\le M\log(1+m_i/M)+m_i\log(1+M/m_i)\\
&\le m_i[1+\log((M+m_i)/m_i)]\le m_i\ell.
\end{aligned}
\tag{10}
\]

This uses m_i>=gamma and M+m_i<=1. It is valid for endpoint
posteriors and uses original mass, not label mass.

If V=R123 were at most (r-1)tU3, the CL ratios in (6) would
all be at most rt: indeed R45+H6<=R(S4)<=tU4<=tU3, while
D<=R3456<=tU2 and U3<=U2. Therefore tau>rt forces

\[
R(123)>(r-1)tU_3.
\]

Since R12+H3<=R(P3)<=tU3, this yields

\[
m_3\ell\ge J(12,3)>(r-2)tU_3.
\tag{11}
\]

Failure of CR gives H1+R23456>rtU2. Subtracting the actual
old P2 risk, which is at most tU2, and using

\[
H_1+R(23456)-R(P_2)=J(3456,2)-d_{12}\le m_2\ell,
\]

gives m2 ell>(r-1)tU2>=(r-1)tU3. Together with (11),

\[
\min(m_2,m_3)\ell>(r-2)tU_3.
\tag{12}
\]

Cross-half ordering gives m2<=2A and m3<=2B. Since F is
increasing in both arguments,

\[
B_0\ge\rho_{23}\ge F(A,B)\ge c_0\min(A,B).
\tag{13}
\]

Thus min(m2,m3)<=B0/log2. Substitution in (12) proves (9).
The scale is U3, not M16's U2. The new changed-third-layer
construction is what restores the second atom-mass bound.

## 4. Entropy comparisons and a cross-half amplification lemma

For i=3,4,5,6, put z_i=m_i(1-x_i), and write Z_D for their
sum over a right-side set D. These atoms all have zero fractions
at most 1/2, so

\[
c_0Z_D\le\sum_{i\in D}H_i\le H_0\le v.
\tag{14}
\]

If a group E has positive zero mass and adding D raises its zero
fraction, monotonicity of h(q)/q gives

\[
R(D\cup E)\le(1+Z_D/Z_E)R(E).
\tag{15}
\]

For any subgroup E of G, with positive zero mass Z_E, let
a=Z_G/Z_E>=1. The elementary entropy envelope is

\[
R(G)\ge aR(E)-Z_G(1+\log a).
\tag{16}
\]

Indeed R(G)>=Z_G log(M_G/Z_G),
R(E)<=Z_E[log(M_E/Z_E)+1], and M_G>=M_E.
This comparison is valid even if G crosses the half interval.
Only the later substitution (14), when used, requires a right-side
set. No requirement Z_G<=M_E is imposed.

For right-side G, (14) and 1+log a<=a give

\[
R(G)/v\ge a[R(E)/v-1/c_0].
\tag{17}
\]

The next lemma is the new central step.

**Lemma 2 (cross-half anchor).** Suppose r>=16, tau>rt, and

\[
\rho_{345}>rtU_4.
\tag{18}
\]

Then

\[
\boxed{\frac{U_3}{v}>\frac{r^2\lambda}{2}.}
\tag{19}
\]

Let Z=Z345 and Z45=z4+z5. From (18),

\[
R(345)=\rho_{345}-H_1-H_2-H_6
>r\lambda B_0-v>0,
\tag{20}
\]

so Z>0. The actual S4 budget gives rho45<=tU4.
If Z45>0, (15) and the nonnegative outside entropies imply

\[
\rho_{345}\le(1+z_3/Z_{45})\rho_{45}.
\]

Thus z3>(r-1)Z45 and Z<=2z3. If Z45=0, Z=z3>0
directly. In both cases, since x3>=1/2,

\[
Z\le2z_3\le2B,\qquad Z\le v/c_0.
\tag{21}
\]

Failure of CR additionally forces

\[
A>(r-1)Z_{3456}\ge(r-1)Z.
\tag{22}
\]

To see this without importing a two-sided obstruction, note that
Z3456>=Z>0. Adding atom 2 raises that group's zero fraction,
so (15) gives
R23456<=(1+A/Z3456)R3456. Hence
H1+R23456<=(1+A/Z3456)R(P2)<=(1+A/Z3456)tU2.
The actual coarse failure gives (22).

Set a=(A+Z)/Z>r. Apply (16) to E=345 inside G=2345:

\[
R(2345)\ge a\{R(345)-Z(1+\log a)\}.
\tag{23}
\]

The central G is not a right-side group, so (14) must not be
applied to its zero mass A+Z. Instead the full cheap-pair entropy
budget pays for the logarithmic error. For fixed A>0 the function
f(z)=z log(1+A/z) is increasing on z>0. By Z<=2B and (13),

\[
\begin{aligned}
Z\log a
&\le2B\log(1+A/(2B))\\
&\le2B\log(1+A/B)\le2F(A,B)\le2B_0.
\end{aligned}
\tag{24}
\]

Thus Z(1+log a)<=v/c0+2B0. Combining (20), (23), and
(24), and using t>=2 and c0>1, gives

\[
\begin{aligned}
R(2345)
&>a[r\lambda-2-(1+1/c_0)/t]B_0\\
&>r(r\lambda-3)B_0
\ge\frac{r^2\lambda}{2}B_0.
\end{aligned}
\tag{25}
\]

Finally R2345<=R(S3)<=tU3 proves (19).
This is an actual risk amplification across the half interval;
it does not infer a parent mass bound from a small fine cell.

## 5. Every failure forces a cubic mass floor

We prove

\[
\boxed{r\ge16,\quad\tau>rt
\quad\Longrightarrow\quad\ell>r^3/128.}
\tag{26}
\]

No upper bound on t is needed. Failure of C12 in (3) forces
at least one of

\[
\text{M: }d_{12}>(r-1)tU_4,
\qquad
\text{F: }\rho_{12}>rtv\ \hbox{and}\ \rho_{45}>rtv.
\tag{27}
\]

These alternatives may overlap. Their union is exhaustive because
the first two ratios in (3) already fit the threshold rt.

### 5.1 Expensive middle

If lambda>=r, the actual matching budget gives
tU3>=R(P3)>=d12>(r-1)tU4, so U3/v>(r-1)lambda.
Lemma 1 then gives

\[
\ell>(\log2)(r-2)(r-1)\lambda>r^3/128.
\tag{28}
\]

If lambda<r, then rho45<=R(S4)<=tU4<rtv. In C345(45),
the budgets at capacities two, three, and five therefore fit;
only the fourth-capacity risk rho345 may fail. More explicitly its
ratios are bounded by t,2t,rho345/U4,rho45/v. Its failure
forces rho345>rtU4. Lemma 2 supplies U3/v>r^2 lambda/2.
Using lambda>=1 in Lemma 1,

\[
\ell>(\log2)(r-2)r^2\lambda/2>r^3/128.
\tag{29}
\]

The quantity U4/U5 has not been hidden in a constant: when it
is large it already supplies a factor; when small it makes S45
affordable at the test threshold and enables Lemma 2.

### 5.2 Both fine choices are expensive

Alternative F and rho45<=R(S4)<=tU4 imply lambda>r.
Put beta=U3/U4. If beta>r, then U3/v=beta lambda>r^2,
and Lemma 1 immediately proves (26).

Otherwise beta<=r. In C345(34), (5) gives
rho345/U4<=t beta<=rt. The first two ratios are at most
t and 2t. Thus full-chain failure forces

\[
\rho_{34}>rtv,\qquad\rho_{45}>rtv.
\tag{30}
\]

These imply R34,R45>(rt-1)v. Necessarily z4>0: if z4=0,
ordering forces x4=x5=1 and R45=0. Apply (15) to 3 and 4:

\[
R(34)\le(1+z_3/z_4)H_4\le(1+z_3/z_4)v,
\quad z_3>(rt-2)z_4.
\tag{31}
\]

If z5>0, the same comparison for 4 and 5 gives
z4>(rt-2)z5. If z5=0, Z45=z4 directly. In either case
Z45<=2z4, and

\[
a=Z_{345}/Z_{45}>\frac{rt-2}{2}\ge\frac{rt}{4}.
\tag{32}
\]

The right-side anchored comparison (17), with E=45 and G=345,
now gives, since rt>=32,

\[
\frac{R(345)}v
\ge a[R(45)/v-1/c_0]
>\frac{r^2t^2}{8}.
\tag{33}
\]

The actual central witness bounds R345<=R2345<=tU3, so

\[
U_3/v>r^2t/8\ge r^2/4.
\tag{34}
\]

Lemma 1 again proves ell>(log2)(r-2)r^2/4>r^3/128.
This uses a proved elementary anchor, not an unverified auxiliary
product theorem. It never treats the large rho45 as a tU5 budget.
Together the cases establish (26).

## 6. Finite inversion, actual output, and boundaries

Choose r=16 ell^(1/3)>=16. Failure would imply
ell>r^3/128=32 ell, impossible. Therefore

\[
\tau\le16t\ell^{1/3}=32T(1+L)^{1/3},
\]

which proves (2). In fact the proof needs only simultaneous failure
of the finite candidates C12, C345(34), C345(45), CL and CR.
Thus at least one of those actual complete chains meets all four
budgets. This is stronger than piecing together different optimized
layers, and each candidate's ratios are listed in §2.

All posterior endpoints and ties on the finite-threshold domain
are covered directly. In Lemma 2, Z>0 is proved before division,
and Z45=0 is handled separately. In the fine branch, z4>0 is
forced by R45>0, while z5=0 is permitted and treated directly.
No quantity involving atom 6's zero mass is divided by. Entropy
and Jensen inequalities remain valid at pure labels.

This proof does not need the M16 transfer or the M8 general bound.
It covers the affordable-middle part as well without re-auditing
M14; it supplies the required new argument for the costly cases.
Neither the right-side old parent 1234|56 nor other independent
witness shapes have been addressed. No lower construction for this
central subclass is asserted.

## 7. Records and one next question

The new scientific steps are the changed-third-layer coarse chain
yielding the U3-scale obstruction (9), the cross-half logarithmic
error budget (24), and the alternative fine pair 34 in the legal
triple repair. They close the actual failure branches for this
central configuration.

Parallel derivations are in [central_entropy.md](central_entropy.md),
[independent_central.md](independent_central.md), and
[transfer_bridge.md](transfer_bridge.md). The last note preserves
the fixed-threshold transfer interface as auxiliary work; it is not
a premise of this direct proof. Failed implications and resource
use are in [FAILED_ROUTES.md](FAILED_ROUTES.md); the bounded
independent integrated check is [final_check.md](final_check.md).

One next question: with the same matching P2/P3 and cheap cross-half
23, does the cubic upper rate hold for the actual witness
S3=1|234|56, S4=1|234|5|6? This is proposed only and has not
been started.

Numerical/training runs: zero; numerical runtime: zero seconds.
Only this round is written. Historical results, failures, costs and
older final obligations remain unchanged. No external originality
or neural-network quality, scale or training-cost gain is certified.
