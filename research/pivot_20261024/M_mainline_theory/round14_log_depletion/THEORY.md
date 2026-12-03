# M14: the logarithmic cubic rate is sharp in the specified matching subclass

P09-M14-LOG-DEPLETION, local date 2026-10-25. All logarithms are
natural. The seed's expensive-45 branch is verified below. The new
ingredient handles its missing inexpensive-45 branch by one simultaneous
relabeling through all three coarse layers. It closes the stated
subclass, not the general six-state problem.

## 1. Model and precise theorem

There are six original masses m_i>=gamma summing to one, and strictly
ordered interior binary posterior means x1<...<x6. Write

\[
R(A)=m_Ah(x_A),\quad R(P)=\sum_{A\in P}R(A),\quad
H_0=\sum_i m_i h(x_i),\quad U_k=\min_{|P|\le k}R(P).
\]

All flat minima and the full-chain optimum allow arbitrary noncontiguous
deterministic partitions. Let tau be the minimum of max_k R(P_k)/U_k
over one at-most 2/3/4/5 chain. Let T be the maximum of the three
independently optimized adjacent prices, t=2T, and L=log(1/gamma).
For an original pair e, let rho(e)=H0+d_e be the exact-five total
risk retaining only that pair.

Assume the specified subclass hypotheses:

1. There is an actual exact interval witness
   \[
   P_3=12\mid34\mid56\preceq P_2,\qquad
   P_2\in\{12\mid3456,\ 1234\mid56\},
   \]
   with R(P2)<=tU2 and R(P3)<=tU3.
2. The best four-cell refinement of this matching satisfies
   \[
   C_4(P_3)=H_0+\min(d_{12}+d_{34},
   d_{12}+d_{56},d_{34}+d_{56})\le2tU_4.
   \]
3. The crossing pair 23 satisfies
   \[
   \rho(23)\le tU_5,\qquad x_2\le1/2\le x_3.
   \]

**Theorem.** Every source satisfying these hypotheses admits a complete
chain with

\[
\boxed{\tau\le64\,T
\left[1+\frac{L}{\log(e+L)}\right]^{1/3}.}
\tag{1}
\]

The constant is a convenient sufficient constant, not an optimization.
The construction may change all four output layers. No common ancestry
of independent adjacent optima or full-hierarchy intervalization is
assumed.

The accepted M13 source family belongs to this subclass for all
sufficiently small gamma and gives a lower bound of order
(L/log L)^(1/3). Therefore the supremum of tau/T over precisely this
subclass is

\[
\boxed{\Theta((L/\log L)^{1/3})\quad(L\longrightarrow\infty).}
\tag{2}
\]

This is not an upper bound for all six-state sources. In particular,
the costly-middle, same-half fine-pair, and nonmatching-witness cases
remain outside (1).

## 2. Work with one actual three-level certificate

Choose a minimizing exact-four refinement Q4 of the matching P3.
It splits one of the three original matching pairs, so it is interval.
The single fixed chain

\[
Q_4\preceq P_3\preceq P_2
\]

has actual ratios at most t,t,2t at capacities 2,3,4 respectively.
Put

\[
B_0=tU_5,\qquad c_0=2\log2,\qquad
z_i=m_i(1-x_i)\quad(i=3,4,5,6).
\tag{3}
\]

All four right-side means are at least 1/2. Hence their intrinsic
entropy H_G, for G={3,4,5,6}, satisfies

\[
c_0 Z_G\le H_G\le H_0\le U_5\le B_0,\qquad
Z_G=z_3+z_4+z_5+z_6.
\tag{4}
\]

All z_i are positive. The task's original masses are retained throughout.

We prove the following finite obstruction:

\[
\boxed{\tau>rt,\quad r\ge16
\quad\Longrightarrow\quad
L+1\ge\frac{r^3\log r}{2048}.}
\tag{5}
\]

Each inexpensive alternative below is a whole compatible chain. Under
the hypothesis tau>rt, none can work, so their failure inequalities
may be combined. This is not a concatenation of separately selected
adjacent witnesses.

## 3. Failure makes every original matching pair expensive

If e is any of 12,34,56, one can choose an exact-four refinement Q4(e)
of P3 retaining e with

\[
R(Q_4(e))\le R(Q_4)+d_e.
\tag{6}
\]

Indeed Q4 retains two matching pairs. If it already retains e, do
nothing. Otherwise retain e and one of those two pairs, splitting the
other. This changes the gap sum by at most d_e.

Add the exact-five partition S_e retaining e and keep P3,P2.
If rho(e)<=(r-2)B0, the four true ratios of this same chain are

\[
\begin{array}{c|cccc}
\text{capacity}&2&3&4&5\\ \hline
\text{bound}&t&t&
2t+d_e/U_4\le rt&(r-2)t .
\end{array}
\tag{7}
\]

Here d_e<=rho(e), U5<=U4, and all denominators are the original
unrestricted U_k. Thus tau>rt forces

\[
\rho(12),\rho(34),\rho(56)>(r-2)B_0>\frac r2 B_0.
\tag{8}
\]

Let

\[
\ell=r/2-1,\qquad k=r/2-2=\ell-1.
\tag{9}
\]

Converting exact-five totals to pair totals gives
R(34),R(56)>ell B0, since
R(ij)=rho(ij)-H0+H_i+H_j and H0<=B0.

The accepted ordered minority-mass merge inequality, or its direct
cross-entropy proof, gives

\[
R(i,i+1)\le H_i+H_{i+1}
+(z_i/z_{i+1})H_{i+1}
\le B_0(1+z_i/z_{i+1})
\tag{10}
\]

for i=3,4,5. Consequently (8) forces

\[
z_3>kz_4,\qquad z_5>kz_6.
\tag{11}
\]

The missing relation concerns z4/z5. Its proof is the new part.

## 4. New bridge: an inexpensive 45 either completes a chain or supplies the missing mass ratio

If rho(45)>rB0/2, equation (10) directly gives z4>kz5.
This is the seed's original expensive-edge branch.

Now allow the genuinely different case

\[
\rho(45)\le rB_0/2.
\tag{12}
\]

It is not assumed that 45 is inexpensive at the constant-t fine
budget. Its fifth-level ratio is only bounded by rt/2.

**Lemma 1 (same-side simultaneous relabeling).** There exists one
at-most full chain whose ratios at capacities 2,3,4,5 are bounded by

\[
\boxed{
t(1+z_4/z_5),\quad
t(1+z_4/z_5),\quad
2t(1+z_4/z_5),\quad
\rho(45)/U_5.}
\tag{13}
\]

**Proof.** At every one of the three fixed coarse levels assign original
atom 4 the label that original atom 5 has at that level. All other
assignments remain unchanged. Composition with this one fixed map
preserves nesting and cannot increase the number of cells.

At a level where 4,5 already share a cell, nothing changes. Otherwise
the receiver is to the right of atom 4 in posterior order, and its
zero-label proportion is no larger than 1-x4. Its zero-label mass
is at least z5. For any receiver with zero fraction q, the function
h(q)/q has derivative log(1-q)/q²<0. Adding atom 4 therefore
increases that receiver's risk by a factor at most
1+z4/Z_receiver<=1+z4/z5. Removing atom 4 from its old cell
decreases risk. Applying this argument to the whole partition proves
the first three bounds simultaneously.

The recoded fourth layer keeps 4 and 5 together. Hence the exact-five
partition S45 refines it and has total risk rho(45). This proves (13).
If recoding leaves fewer than the nominal cells, at-most capacities
are already admissible; accepted whole-chain exactification also
supplies an exact chain without raising any risk.

For concreteness, the recoded three-cell layer is 12|3|456.
The new two-cell layer is 12|3456 when the old parent is 12|3456,
and 123|456 when the old parent is 1234|56. At level four, splitting
12 originally gives 1|2|3|456; the other cases may use
12|3|45|6 after refinement. Thus both parent possibilities are
covered by one actual-chain argument. This lemma uses ordered
zero-label masses, not a false cross-half hypothesis for pair 45. QED.

If z4/z5<=ell, equations (12)--(13) give the four ratios

\[
rt/2,\quad rt/2,\quad rt,\quad rt/2,
\tag{14}
\]

contradicting tau>rt. Therefore this branch forces

\[
z_4>\ell z_5>kz_5.
\tag{15}
\]

Combining both possible 45 branches with (11), every failure above rt
has the complete cascade

\[
\boxed{z_3>kz_4,\qquad z_4>kz_5,\qquad z_5>kz_6.}
\tag{16}
\]

Crucially, the middle relation in (16) need not come from an expensive
middle pair. It may instead come from failure of a legitimate full-chain
relabeling with its actual r-dependent fifth budget.

## 5. The inexpensive cross-half pair forces logarithmic depletion

Because k>=6 when r>=16, (16) implies

\[
Z_G<2z_3.
\tag{17}
\]

In the fixed fourth layer Q4, the cell containing atom 3 is either
{3} or {34}. Let Z_R be its zero-label mass. Then

\[
z_3\le Z_R\le z_3+z_4<2z_3,\qquad Z_G<2Z_R.
\tag{18}
\]

Set A=m2(1-x2), B=m3 x3. The same simultaneous relabeling argument,
now assigning atom 2 all of atom 3's labels and using the actual
receiver mass Z_R, gives a complete chain retaining fine pair 23
with four ratios bounded by

\[
t(1+A/Z_R),\quad t(1+A/Z_R),\quad
2t(1+A/Z_R),\quad t.
\tag{19}
\]

This uses rho23<=B0. At each layer where the endpoints differ,
the receiver is an interval to the right and contains the fine
receiver, so the zero-label mass is at least Z_R. If they already
share a coarse cell, that cell is unchanged. Both allowed P2
choices therefore satisfy (19).

Failure tau>rt forces

\[
A/Z_R>\ell\ge r/4.
\tag{20}
\]

Moreover x3>=1/2 gives B>=z3>=Z_R/2. For binary mass entropy

\[
F(a,b)=(a+b)h\!\left(\frac b{a+b}\right),
\]

both partial derivatives are positive:
F_a=log(1+b/a), F_b=log(1+a/b).
The original pair 23 has zero mass at least A and positive mass
at least B. Consequently

\[
\begin{aligned}
B_0&\ge\rho(23)\ge R(23)\ge F(A,B)\\
&\ge F(rZ_R/4,Z_R/2)
\ge (Z_R/2)\log(1+r/2).
\end{aligned}
\tag{21}
\]

With (18), this proves the finite logarithmic depletion bound

\[
\boxed{\frac{Z_G}{B_0}\le
\frac4{\log(1+r/2)}.}
\tag{22}
\]

No small certificate from the left two-atom side has been transferred
to the right. Equation (22) follows from the full binary entropy
budget of 23 together with the right-side mass cascade.

## 6. One expensive pair plus the mass cascade gives cubic risk

Let R_G=R(3456), R56=R(56), Z56=z5+z6 and a=Z_G/Z56>=1.
The three inequalities (16) imply

\[
z_3>k^2z_5,\qquad z_4>k^2z_6,\qquad
a>1+k^2.
\tag{23}
\]

For masses M_G>=M56, elementary entropy envelopes give

\[
R_G\ge Z_G\log(M_G/Z_G),\qquad
R56\le Z56[\log(M56/Z56)+1].
\]

It follows without any restriction such as Z_G<=M56 that

\[
R_G\ge aR56-Z_G(1+\log a).
\tag{24}
\]

Using (4), 1+log a<=a, and R56/B0>ell=k+1,

\[
\frac{R_G}{B_0}
\ge a\left(\frac{R56}{B_0}-\frac1{c_0}\right)
>(1+k^2)(k+1-1/c_0)>k^3.
\tag{25}
\]

Here c0>1. Thus the argument needs only the expensive pair 56 and
the three mass ratios. It does not falsely substitute an expensive
45 into the old three-edge product hypothesis.

The accepted mass-sensitive entropy bound, also obtained by weighting
log(M_G/Z_G)<=log(M_G/m_min)+log(1/(1-x_i)) by z_i,
is

\[
R_G\le H_G+[1+\log(M_G/m_{\min})]Z_G
\le H_G+(L+1)Z_G.
\tag{26}
\]

The last inequality uses the original masses m_min>=gamma and
M_G<=1. Combining (22), (25), (26) yields

\[
L+1>
\frac{[k^3-1]\log(1+r/2)}4.
\tag{27}
\]

In particular, for r>=16,
k=r/2-2>=r/4,
k³-1>=r³/256, and log(1+r/2)>=log r/2. Therefore

\[
L+1\ge r^3\log r/2048,
\]

which proves (5) in both 45 branches. These constants are deliberately
conservative.

## 7. Inversion gives the stated finite upper bound

Put s=tau/t and Y=L+1. If s>16, apply (5) to r<s and let r
increase to s. Finiteness of the source partition set and positivity
of its U_k ensure finite s; continuity gives

\[
s^3\log s\le2048Y.
\tag{28}
\]

In this case Y>8 log2>e. Let

\[
D=1+\frac{L}{\log(e+L)}.
\]

If s<=Y^(1/6), then
s³<=sqrt(Y)<=2Y/log(e+L)<=2D.
The middle inequality follows from
log(e+L)<=1+log Y<=2sqrt(Y).

Otherwise log s>(log Y)/6, so

\[
s^3\le12288\,Y/\log Y
\le24576\,Y/\log(e+L)
\le24576D<32^3D.
\]

Here log(e+L)<=1+log Y<=2log Y uses Y>e, and
Y/log(e+L)<=D because log(e+L)>=1. If s<=16 initially,
the same final bound s<=32D^(1/3) is immediate.

Since t=2T, in every case
tau/T=2s<=64D^(1/3), proving (1).
Equivalently, a finite implicit upper bound is obtained by inverting
r³ log r=2048(L+1) and taking the maximum with 16; no asymptotic
mass-floor substitution is required.

## 8. Actual chains and why the proof covers every allowed output

At a test threshold r, only three kinds of complete candidate are
needed:

| Candidate condition | Capacity 2 | Capacity 3 | Capacity 4 | Capacity 5 |
|---|---:|---:|---:|---:|
| A matching pair e has rho(e)<=(r-2)B0 | t | t | rt | (r-2)t |
| rho45<=rB0/2 and z4/z5<=ell | rt/2 | rt/2 | rt | rt/2 |
| A/Z_R<=ell for pair 23 | rt/2 | rt/2 | rt | t |

Each row bounds the four true normalized risks of its own single
chain, as constructed in Sections 3--5. Rows are alternatives, not
layers to concatenate. If none succeeds, the mass cascade, logarithmic
depletion and cubic entropy comparison imply (5). At any threshold
violating (5), at least one of these actual candidates succeeds.

The argument includes both specified P2 parents. The synchronized
encoder map preserves nesting before exactification. At-most chains
are allowed directly, and accepted compatible exactification may
refine the output without increasing its risks. The proof does not
restrict the full optimum to continuous partitions or force it to
retain flat four/five layers.

The independent 3/4 and 4/5 witnesses are not needed beyond the
definition of T and the given subclass assumptions. The stronger
direct statement is in terms of any t>=1 supplying the same actual
matching 2/3 certificate, its C4 bound, and the fine-pair budget.
Setting t=2T gives the requested result.

## 9. Accepted lower bound, exact scope, and one next question

The M13 unequal-mass family is already accepted and is not rerun here.
It has the required matching witness, affordable C4, and rho23<=tU5
with x2<1/2=x3. Its normalized full price is bounded below by
c(L/log L)^(1/3) for every sufficiently small gamma. Combining
that input with (1) proves the subclass's matching order in (2).

For the unrestricted general six-state model the established range
is still

\[
c(L/\log L)^{1/3}\le G_6(\gamma)\le C\sqrt L.
\]

The theorem does not remove the actual matching-witness assumption,
the affordable-middle condition, or the cross-half fine-pair budget.
The old fourth-root candidate remains refuted.

One next question is whether the affordable-middle hypothesis
C4(P3)<=2tU4 can be removed while retaining the matching 2/3 witness
and the inexpensive cross-half pair 23. That isolates the costly-middle
case; no next batch is started here.

The seed was independently checked, and the new 45 bridge was derived
and checked independently in the parallel notes. A bounded review of
the combined proof is recorded in final_check.md. FAILED_ROUTES.md
retains the rejected ways of treating the r-budget edge as a t-budget
edge or applying a product theorem without its middle-edge hypothesis.

Numerical/training runs and runtime: zero. Only this round directory
was written. No installation, payment, upload, old-proof rerun,
new/contacted user chat, other-line work, external originality claim,
or neural-network gain claim. Older final mathematical and actual
quality/scale/total-cost obligations remain unchanged.
