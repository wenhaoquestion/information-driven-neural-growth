# M16: the cubic order for the specified two actual witnesses

P09-M16-TWO-WITNESS-CUBIC. Local date 2026-10-25. All logarithms
are natural. This round proves an upper bound for precisely the
two-witness configuration in QUESTION.md. Together with the accepted
M15 family, it closes that subclass's normalized worst-case order.

## 1. Model, nondegenerate domain, and theorem

There are six original masses m_i>=gamma>0, summing to one, and
ordered binary posteriors 0<=x1<=...<=x6<=1. Write

\[
R(D)=m_Dh(x_D),\quad R(P)=\sum_{D\in P}R(D),\quad
H_i=m_ih(x_i),\quad H_0=\sum_iH_i,
\quad U_k=\min_{|P|\le k}R(P).
\]

Every flat minimization allows all noncontiguous deterministic
partitions. The full price tau minimizes max_{k=2,3,4,5} R(Pk)/Uk
over one nested at-most-capacity chain. Let T be the maximum of
the independently optimized adjacent prices on the same source,
and set t=2T and L=log(1/gamma).

For a pair ij, put d_ij=R(ij)-Hi-Hj and rho_ij=H0+d_ij.
Assume the following actual witnesses, without requiring exact
flat optimality:

\[
\begin{aligned}
&P_2=12\mid3456,\qquad P_3=12\mid34\mid56,
&&R(P_k)\le tU_k\quad(k=2,3),\\
&S_3=1\mid23\mid456,\qquad S_4=1\mid23\mid4\mid56,
&&R(S_k)\le tU_k\quad(k=3,4),\\
&S_{23}=1\mid23\mid4\mid5\mid6,
&&\rho_{23}\le tU_5,\quad x_2\le1/2\le x_3.
\end{aligned}
\tag{1}
\]

Work first on the domain U5>0. Then every denominator is positive
and t>=2. Equal or endpoint posteriors are allowed.

**Theorem.** Every such source satisfies

\[
\boxed{\tau\le32\,T(1+L)^{1/3}.}
\tag{2}
\]

The constant is a sufficient constant, not an optimization. The
construction may change any output layer and may use noncontiguous
at-most partitions. There is no assumption rho56<=tU5 or
C4(P3)<=2tU4, and no independent witnesses are concatenated at
incompatible middle layers.

The accepted M15 source has both actual witnesses in (1) and gives
tau/T>=cL^(1/3) for every sufficiently small gamma. Consequently
the supremum over precisely the subclass (1) is

\[
\boxed{\Theta(L^{1/3})\qquad(\gamma\downarrow0).}
\tag{3}
\]

This is not an upper bound for all seven possible fourth-layer
shapes, all matching sources, or the general six-state class.

If U5=0, then H0=0, so all original posteriors are pure endpoints.
Grouping atoms by their two labels yields an at-most full chain
with zero risk at every level, and all U2,...,U5 are zero. Without
a convention for 0/0, the normalized theorem is explicitly stated
on U5>0. With the convention that a zero-risk/zero-benchmark ratio
equals one, the zero-risk case is trivial. No positive ratio is
assigned by dividing by zero.

In fact a finite witness threshold in (1) excludes U5=0 automatically:
the positive original masses and cross-half assumption give
R23>=F(m2(1-x2),m3x3)>0, while rho23<=tU5. The zero-risk
discussion specifies the otherwise undefined normalization; it does
not add zero-denominator sources to the finite-threshold subclass.

## 2. Four actual candidate chains

For any pair e, S_e denotes the exact-five partition retaining only
that pair. Every chain below is compatible at all four levels.
The first and last two are supplied interfaces; the second is an
additional repair needed for the present proof.

| Chain | Capacity 2 | Capacity 3 | Capacity 4 | Capacity 5 |
|---|---|---|---|---|
| C12 | P2 | 12\|3\|456 | 12\|3\|4\|56 | S12 or S56 |
| C34 | P2 | P3 | 1\|2\|34\|56 | S34 or S56 |
| CL | 123\|456 | S3 | S4 | S23 |
| CR | 1\|23456 | S3 | S4 | S23 |

The four actual risk ratios of C12, in capacity order 2,3,4,5,
are bounded by

\[
t,\quad2t,\quad t+d_{12}/U_4,\quad
\min(\rho_{12},\rho_{56})/U_5.
\tag{4}
\]

Indeed its third and fourth risks differ from those of S3 and S4
by exactly d12-d23, and d12<=R(P3)<=tU3.

The additional chain C34 has ratios bounded by

\[
t,\quad t,\quad t+d_{34}/U_4,\quad
\min(\rho_{34},\rho_{56})/U_5.
\tag{5}
\]

Its fourth risk is H0+d34+d56=R(S4)+d34-d23. Thus (5)
retains the original matching at capacity three while repairing
the other fourth-layer choice. In particular, if 56 is affordable
at a test threshold, failure of both (4) and (5) forces two large
gaps, not just d12.

For CL and CR, put

\[
N_L=R(123)+R(456),\qquad N_R=H_1+R(23456).
\]

Their four ratios are exactly N_L/U2 or N_R/U2 at capacity two,
and bounded by t,t,t at the other three capacities. Their role
will be measured through actual risk differences, rather than
the previously known variable mass-ratio estimates.

## 3. New coarse entropy obstruction

Use throughout

\[
v=U_5>0,\quad B_0=tv,\quad \lambda=U_4/v\ge1,
\quad \ell=L+1,\quad c_0=2\log2>1.
\tag{6}
\]

**Lemma 1.** For r>=2, failure tau>rt implies

\[
\boxed{\ell>(\log2)(r-1)\frac{U_2}{v}.}
\tag{7}
\]

To prove it, consider the Jensen gap J(D,i) between an aggregate
of mass M and one original atom of mass m_i. It is the mutual
information between the component indicator and its binary label,
multiplied by M+m_i, and is at most the component entropy:

\[
\begin{aligned}
J(D,i)
&\le M\log(1+m_i/M)+m_i\log(1+M/m_i)\\
&\le m_i\left[1+\log\frac{M+m_i}{m_i}\right]
\le m_i\ell.
\end{aligned}
\tag{8}
\]

Only the original atom mass m_i>=gamma and M+m_i<=1 enter
the last bound. It does not require positive label fractions.

By entropy concavity R3456>=H3+R456 and R12>=H1+H2.
Therefore

\[
N_L-R(P_2)\le J(12,3)\le m_3\ell,\qquad
N_R-R(P_2)\le J(3456,2)\le m_2\ell.
\tag{9}
\]

Full-chain failure of CL and CR means N_L,N_R>rtU2. Since
R(P2)<=tU2, (9) gives

\[
(r-1)tU_2<\min(m_2,m_3)\ell.
\tag{10}
\]

Let A=m2(1-x2) and B=m3x3. Cross-half ordering gives
m2<=2A and m3<=2B. For label entropy F(a,b)=(a+b)h(b/(a+b)),
monotonicity in both arguments implies

\[
tv\ge\rho_{23}\ge R(23)\ge F(A,B)
\ge2\log2\min(A,B).
\tag{11}
\]

Combining (10) and (11) and cancelling the actual t proves (7).
This is a risk-to-entropy obstruction with no unknown receiving
mass ratio. It will suffice to force U2/v to be quadratic in r.

## 4. Entropy comparisons used for the right side

Write z_i=m_i(1-x_i) for i=3,4,5,6, and Z_D=sum_{i in D}z_i.
These original zero-label fractions are at most 1/2. Concavity
of binary entropy on [0,1/2] gives

\[
c_0 Z_{3456}\le H_3+H_4+H_5+H_6\le H_0\le v.
\tag{12}
\]

The following two elementary facts will be applied to actual
groups, with positive denominators checked at each use.

**Adding a larger zero fraction.** If an atom or group D has zero
fraction at least that of a group E, with Z_E>0, then monotonicity
of h(q)/q gives

\[
R(D\cup E)\le\left(1+\frac{Z_D}{Z_E}\right)R(E).
\tag{13}
\]

The statement concerns total risks; the input fractions can coincide.
If Z_E=0 we will not divide by it.

**Anchored envelope.** For E contained in G, with positive zero
mass Z_E, put a=Z_G/Z_E>=1. The entropy inequalities

\[
R(G)\ge Z_G\log(M_G/Z_G),\qquad
R(E)\le Z_E[\log(M_E/Z_E)+1]
\]

and M_G>=M_E give

\[
R(G)\ge aR(E)-Z_G(1+\log a).
\tag{14}
\]

No condition Z_G<=M_E is needed. When G is contained in 3456,
(12) and 1+log a<=a yield

\[
\boxed{\frac{R(G)}v\ge
a\left(\frac{R(E)}v-\frac1{c_0}\right).}
\tag{15}
\]

These are elementary comparisons in this round's proof. Their
use neither transports a small fine-cell mass to its parent nor
treats a U4 budget as a U5 budget.

## 5. A finite cubic necessity

We prove the uniform implication

\[
\boxed{r\ge16,\quad \tau>rt
\quad\Longrightarrow\quad \ell>r^3/128.}
\tag{16}
\]

First suppose t<=r/2, and set q=r-1. Failure of C12 in (4)
forces at least one of the following alternatives:

\[
\begin{array}{ll}
\text{M:}&d_{12}>qtU_4,\\
\text{F:}&\rho_{12}>rtv\ \text{and}\ \rho_{56}>rtv.
\end{array}
\tag{17}
\]

The first two ratios in (4) already fit below rt. Alternatives
M and F may overlap; the proof only needs that their union is
exhaustive.

### 5.1 Expensive middle with lambda>=r

In alternative M, the original matching budget gives

\[
tU_2\ge tU_3\ge R(P_3)\ge d_{12}>qtU_4.
\]

Thus U2/v>q lambda. If lambda>=r, Lemma 1 immediately implies

\[
\ell>(\log2)q^2\lambda
\ge(\log2)q^2r>r^3/128.
\tag{18}
\]

The large ratio U4/U5 is explicitly useful here; it has not been
absorbed into an absolute constant.

### 5.2 Expensive middle with lambda<r: two repairs must fail

Since S4 retains 56,

\[
\rho_{56}\le R(S_4)\le tU_4=t\lambda v<rtv.
\]

Hence the finest choice S56 fits the test threshold in both C12
and C34. In addition to d12>qtU4, failure of (5) forces

\[
d_{34}>qtU_4.
\tag{19}
\]

Both gaps occur in the same actual P3. Therefore

\[
tU_3\ge R(P_3)=H_0+d_{12}+d_{34}+d_{56}>2qtU_4,
\qquad U_3>2qU_4.
\tag{20}
\]

Let D=R(456) and W=R(56). The true unrestricted flat minimum
also obeys U3<=R(S3)<=rho23+D. Combining this with (20) gives

\[
D>2qU_4-tv=(2q\lambda-t)v.
\tag{21}
\]

Because q=r-1, r>=16, t<=r/2 and lambda>=1, this implies

\[
D>q\lambda v,\qquad D>2tU_4\ge2W.
\tag{22}
\]

For the second inequality, the difference after dividing by v
is (2q-2t)lambda-t>=r/2-2>0.

Set Z56=z5+z6. If Z56>0, (13) applied to 4 and 56 gives
D<=(1+z4/Z56)W. Thus D>2W forces z4>Z56.
If Z56=0, then W=0; D>0 forces z4>0, so the same strict
comparison z4>Z56 holds directly. In either case

\[
Z_{456}<2z_4,\qquad z_4>0.
\tag{23}
\]

Apply (13) to 3 and 4 and use H4<=v. By (19),

\[
qt\lambda v<d_{34}\le R(34)
\le(1+z_3/z_4)H_4\le(1+z_3/z_4)v.
\]

Consequently z3/z4>qt lambda-1. For G=3456, E=456,

\[
a=Z_{3456}/Z_{456}>\frac{qt\lambda-1}{2}
\ge\frac{qt\lambda}{4},
\tag{24}
\]

using qt lambda>=30. The anchored inequality (15), (22),
and q lambda>2/c0 now give

\[
\frac{R(3456)}v
\ge a(D/v-1/c_0)
>\frac{q^2t\lambda^2}{8}.
\tag{25}
\]

The original actual P2 budget, not an assumed exact optimum,
then implies

\[
\frac{U_2}{v}\ge\frac{R(3456)}{tv}
>\frac{q^2\lambda^2}{8}.
\tag{26}
\]

By Lemma 1 and lambda>=1,

\[
\ell>\frac{\log2}{8}q^3\lambda^2>r^3/128.
\tag{27}
\]

Thus even when U4/U5 is small, the second repair supplies the
missing gap and forces a quadratic coarse benchmark.

### 5.3 Expensive fine choices, without any upper bound on lambda

In alternative F, rho56>rtv and rho56<=R(S4)<=tU4 imply
lambda>r. Use the legal flat-four competitor 1|23|45|6:

\[
U_4\le\rho_{23}+d_{45}\le tv+d_{45}.
\]

Since t<=r/2,

\[
d_{45}\ge(\lambda-t)v>(r-t)v\ge rv/2.
\tag{28}
\]

This is an independent flat comparison. It does not assert that
45 or 56 costs at most tU5. Fine failure also yields

\[
W=R(56)> (rt-1)v.
\tag{29}
\]

In particular z5>0: if x5=1, ordering would make W=0.
By (13), R45<=(1+z4/z5)H5<=(1+z4/z5)v. Equation (28)
therefore gives

\[
z_4>(r/2-1)z_5\ge(r/4)z_5.
\tag{30}
\]

If z6>0, (13) and (29) give
W<=(1+z5/z6)H6<=(1+z5/z6)v and hence z5>(rt-2)z6.
If z6=0, z5/(z5+z6)=1 directly. Both cases imply

\[
\frac{z_5}{z_5+z_6}\ge\frac12,\qquad
a=\frac{Z_{456}}{Z_{56}}>r/8.
\tag{31}
\]

Apply (15) anchored at E=56 inside G=456. Since rt>=32,

\[
\frac{D}{v}\ge a(W/v-1/c_0)
>\frac r8\,(rt-1-1/c_0)
>\frac{r^2t}{16}.
\tag{32}
\]

The actual S3 budget gives D<=tU3<=tU2. Thus

\[
\frac{U_2}{v}>r^2/16,
\qquad
\ell>(\log2)q\frac{r^2}{16}>r^3/128
\tag{33}
\]

by Lemma 1. This closes the fine branch even when lambda is
arbitrarily large. Its role is to force d45 in (28), while all
baseline estimates continue to use v=U5.

### 5.4 Large t uses an accepted general bound

It remains to consider t>r/2. The already accepted M8 theorem,
[round8_all_levels/THEORY.md, §1, equation (3)](../round8_all_levels/THEORY.md),
provides for every source in its strict interior distinct model

\[
\tau\le\frac{1+\sqrt{L+1}}{\log2}\le4\sqrt\ell.
\tag{34}
\]

This is a read-only use of the earlier theorem, not a rerun of its
proof. It extends to equal or endpoint posteriors with U5>0 by
continuity: keep original masses fixed and approximate xi by
(1-epsilon)xi+epsilon i/7. There are finitely many partitions and
full chains, and all normalized minima converge while U5 stays
positive. The approximants need not preserve (1), since (34) is
a general bound that does not require those witnesses.

Then tau>rt>r^2/2 and (34) imply

\[
\ell>r^4/64\ge r^3/4>r^3/128
\tag{35}
\]

for r>=16. Together (18), (27), (33), and (35) prove (16).

## 6. Finite inversion and sharp order within this subclass

For a fixed source take r=16 ell^(1/3)>=16. If tau>rt,
(16) would imply ell>r^3/128=32 ell, impossible. Hence

\[
\tau\le16t\ell^{1/3}=32T(1+L)^{1/3},
\]

proving (2). Equivalently, when t<=r/2 at the selected threshold,
at least one of the explicit chains C12,C34,CL,CR must meet all
four normalized budgets rt. If t>r/2, the earlier general complete
chain supplies the bound. This is an existence proof for a whole
compatible chain, not a collection of separately cheap layers.

The accepted [M15 main result](../round15_costly_middle/THEORY.md)
constructs sources satisfying exactly (1), with actual
gamma=exp(-b^3), T tending to 3/2, and tau/T=Theta(b).
Its continuous parameter covers every sufficiently small gamma.
This is cited as the accepted lower-bound interface, without
recalculating its source, flat minima, or full-chain certificate.
Together with (2), it proves the subclass statement (3).

The general normalized six-state problem still has only the known
range cL^(1/3)<=G6(gamma)<=C sqrt L. Nor is a cubic upper bound
proved here for the larger matching/cross-half subclass lacking
the particular actual S3/S4 witness in (1).

## 7. New ingredients, records, and scope

The new ingredients are the second compatible repair C34, the
mass-floor coarse entropy obstruction (7), and the conversion of
full-chain failure to a quadratic U2/U5 benchmark in every branch.
For the expensive-middle/small-lambda case, both large gaps enter
the actual matching risk, forcing a large R456 and a genuine
minority-mass comparison before the anchor is used. For the
expensive-fine case, the true flat-four comparison forces 45 and
the U5 entropy budget controls the anchor. No variable mass-ratio
bound is itself treated as the answer.

Parallel derivations are retained in [middle_branch.md](middle_branch.md),
[fine_branch.md](fine_branch.md), and
[independent_route.md](independent_route.md). The additional
conditional flat-two rigidity route is auxiliary; this main proof
does not require exact flatness of P2 or an older product theorem.
Failed routes and resource use are recorded in
[FAILED_ROUTES.md](FAILED_ROUTES.md). The bounded independent
integration review is [final_check.md](final_check.md).

One next question: can the same cubic upper rate be extended to the
actual shifted witness S3=1|2345|6, S4=1|23|45|6 while retaining
the original matching P2/P3 and cheap cross-half pair 23? This
configuration is outside the present proof and has not been started.

Numerical/training runs and numerical runtime: zero. Only this round
is written; accepted old results and historical costs are preserved.
No external originality, global subclass extension, neural-network
quality gain, or training-cost advantage is certified.
