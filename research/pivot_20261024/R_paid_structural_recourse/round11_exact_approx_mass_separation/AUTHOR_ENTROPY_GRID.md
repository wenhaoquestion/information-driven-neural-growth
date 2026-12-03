# R11 author contribution: finite-parameter Shannon grid rigidity

P09-R11-EXACT-APPROX-MASS-SEPARATION. Participating author contribution, not a formal independent review. Pure analytic proof; no numerical risk evaluation, candidate enumeration, scan, simulation, training, external search, installation or upload.

The live `research/continuous_20261012/STOP.json` was absent when this work began and immediately before this file was created. The frozen QUESTION, OPERATION_PROTOCOL, DISPATCH and DISPATCH_MESSAGE were read. The result below uses the accepted original-denominator interval-optimum fact in R4 THEORY §2, also used in R10 THEORY §2; R10's THEORY, FAILED and COORDINATOR_ACCEPTANCE statements do not authorize a factor-two rigidity conclusion here.

## 1. Explicit source and precise conclusion

For every integer L≥3, put

\[
N=L!,\qquad m_i=\frac1N,\qquad
\boxed{\epsilon_N=\frac{1}{100N^3}},\qquad
a_i=i-\frac{N+1}{2},\qquad
x_i=\frac12+\epsilon_N a_i.
\tag{1}
\]

This is one finite rational source for each finite N. It has positive masses, strictly increasing posteriors, and

\[
0<\epsilon_N\le\frac1{10N},\qquad
\left|x_i-\frac12\right|
\le\frac{N-1}{200N^3}<\frac1{20}.
\tag{2}
\]

In particular all posteriors lie strictly inside (0,1).

For each integer 2≤l≤L let k=N/l and let B_l be the consecutive partition into k cells of l atoms each. All these k are submitted capacities: 2≤k≤N−1. Then

\[
\boxed{R(B_l)=U_{N/l},\qquad
\{P:\ P\text{ is a continuous }(N/l)\text{-cell output},\ R(P)=U_{N/l}\}
=\{B_l\}.}
\tag{3}
\]

Uniqueness is geometric, ignoring arbitrary display labels. Here U_k is exactly the original unrestricted deterministic **at-most-k Shannon TOTAL** optimum. It is not redefined as a quadratic, excess-risk, or interval-only benchmark.

There is a uniform explicit finite gap: for every continuous k-cell P≠B_l,

\[
R(P)-R(B_l)\ge\frac{\epsilon_N^2l}{2N}
=\frac{l}{20000N^7}>0.
\tag{4}
\]

Every continuous partition with at most k cells other than B_l also has a gap at least

\[
\frac{\epsilon_N^2}{2N}=\frac1{20000N^7}>0.
\tag{5}
\]

No uniqueness claim about all noncontinuous optimizers is needed or asserted. The accepted existence of one continuous optimizer of the original U_k is sufficient for (3).

## 2. A uniform signed fourth-order entropy remainder

All logarithms are natural. Define g(t)=h(1/2+t). The exact derivatives give

\[
g(0)=\ln2,\quad g'(0)=0,\quad
g''(t)=-\frac4{1-4t^2}.
\]

Set ρ(t)=ln2−2t²−g(t). Since g and ρ are even and ρ(0)=ρ′(0)=0, for u=|t|<1/2 one has the exact integral representation

\[
\rho(t)=\int_0^u(u-s)\frac{16s^2}{1-4s^2}\,ds.
\tag{6}
\]

For |t|≤1/20 this yields, without an asymptotic limit,

\[
0\le\rho(t)
\le\frac{16}{1-1/100}\int_0^u(u-s)s^2\,ds
=\frac{400}{297}t^4
\le2t^4.
\tag{7}
\]

Consequently

\[
\boxed{h(1/2+t)=\ln2-2t^2-\rho(t),\qquad
0\le\rho(t)\le2t^4\quad(|t|\le1/20).}
\tag{8}
\]

The sign of the remainder permits a one-sided error bound when comparing partitions; no cancellation of uncontrolled errors is used.

## 3. TOTAL risk expansion valid uniformly over every interval candidate

Let P consist of q nonempty consecutive cells I_j, with positive integer lengths n_j and means

\[
c_j=\frac1{n_j}\sum_{i\in I_j}a_i,
\qquad \sum_{j=1}^q n_j=N.
\]

Every cell mean obeys |ε_N c_j|≤ε_N(N−1)/2<1/20. Applying (8) to the actual entropy risk gives

\[
R(P)=\frac1N\sum_{j=1}^q n_jh(1/2+\epsilon_Nc_j)
=\ln2-\frac{2\epsilon_N^2}{N}\sum_jn_jc_j^2-E(P),
\tag{9}
\]

where

\[
E(P)=\frac1N\sum_jn_j\rho(\epsilon_Nc_j),\qquad
0\le E(P)\le\frac{2\epsilon_N^4}{N}\sum_jn_jc_j^4
\le\frac{\epsilon_N^4(N-1)^4}{8}
\le\boxed{\frac{\epsilon_N^4N^4}{8}}.
\tag{10}
\]

This bound depends only on N and ε_N, not q, the locations of the cuts, or the number of candidates. In fact (10) applies to arbitrary deterministic cells as well; only the next interval moment identity uses continuity.

For a consecutive block of n equally spaced indices,

\[
\sum_{i\in I}(a_i-c_I)^2=\frac{n(n^2-1)}{12},
\qquad
\sum_{i=1}^Na_i^2=\frac{N(N^2-1)}{12}.
\]

The exact decomposition into within-cell and between-cell second moments therefore turns (9) into

\[
\boxed{
R(P)=\ln2-\frac{\epsilon_N^2(N^2-1)}6
+\frac{\epsilon_N^2}{6N}\left(\sum_jn_j^3-N\right)-E(P).
}
\tag{11}
\]

The ln2 TOTAL baseline remains in every risk. The quadratic expression is solely a proof bridge for comparing actual Shannon risks; neither it nor R−H_0 replaces R or U_k.

For B_l, Σ_j n_j³=kl³=Nl², so in particular

\[
R(B_l)=\ln2-\frac{\epsilon_N^2(N^2-1)}6
+\frac{\epsilon_N^2(l^2-1)}6-E(B_l).
\tag{12}
\]

## 4. Integer length gaps, with no partition enumeration

Fix k=N/l and consider first q=k. If the positive integer lengths n_1,…,n_k are not all l, their mean being l implies there are entries a≥l+1 and b≤l−1. Replace these two entries by a−1 and b+1. Positivity is preserved, and the cube sum strictly decreases by

\[
a^3+b^3-(a-1)^3-(b+1)^3
=3(a+b)(a-b-1)>0.
\tag{13}
\]

The sum of squared deviations from l decreases by 2(a−b−1)>0, so this integer descent terminates at the all-l vector. Immediately before its last step the changed pair must have been l+1,l−1, with all other entries already l. That last step alone decreases the cube sum by

\[
(l+1)^3+(l-1)^3-2l^3=6l.
\]

All earlier steps strictly decrease it. Hence every nonequal k-tuple satisfies

\[
\boxed{\sum_{j=1}^kn_j^3-Nl^2\ge6l.}
\tag{14}
\]

This is a symbolic proof about arbitrary integer vectors, not an executed balancing algorithm or enumeration. A continuous ordered partition is uniquely specified by its ordered length vector, so the all-l vector specifies exactly B_l.

For completeness, if q<k, convexity of y³ on positive y gives

\[
\sum_{j=1}^qn_j^3\ge\frac{N^3}{q^2}>\frac{N^3}{k^2}=Nl^2.
\tag{15}
\]

For every integer n, n³−n is divisible by 6. Since Nl²−N=k(l³−l) is likewise divisible by 6, the positive integer difference in (15) is a multiple of 6. Thus every at-most-k interval candidate other than B_l satisfies

\[
\boxed{\sum_jn_j^3-Nl^2\ge6,}
\tag{16}
\]

with the stronger 6l bound (14) whenever q=k.

## 5. A single explicit ε works simultaneously at all selected capacities

Subtracting (12) from (11), using E(B_l)≥0 and the uniform upper bound on E(P), gives for every continuous k-cell P≠B_l

\[
\begin{aligned}
R(P)-R(B_l)
&\ge\frac{\epsilon_N^2}{6N}\,(6l)-\frac{\epsilon_N^4N^4}{8}\\
&=\frac{\epsilon_N^2l}{N}
\left(1-\frac{\epsilon_N^2N^5}{8l}\right)\\
&=\frac{\epsilon_N^2l}{N}
\left(1-\frac{1}{80000lN}\right)
\ge\frac{\epsilon_N^2l}{2N}>0.
\end{aligned}
\tag{17}
\]

The last inequality holds for all N≥6 and l≥2. No source-dependent further selection or limit is involved. Since the bound is uniform in l, the same explicit ε_N in (1) proves simultaneous rigidity for every 2≤l≤L.

Using (16) in the identical comparison gives, for every at-most-k interval P≠B_l,

\[
R(P)-R(B_l)
\ge\frac{\epsilon_N^2}{N}
\left(1-\frac1{80000N}\right)
\ge\frac{\epsilon_N^2}{2N}>0,
\tag{18}
\]

which proves (5). This controls all interval candidates globally, including those with fewer than k cells.

## 6. Returning to the original unrestricted at-most-k denominator

The accepted flat-output fact is that, for a strictly ordered interior binary posterior source with positive masses, the original unrestricted deterministic at-most-k optimum U_k is attained by an exactly-k interval partition. R4 THEORY §2 states this fact, and R10 uses the same fact. Its mechanism is:

1. For fixed report q∈(0,1), the binary cross-entropy loss against posterior x is affine in x, with slope log((1−q)/q) decreasing in q. Ordered minimum-loss assignment followed by refitting produces an interval optimizer with at most k cells and cannot increase TOTAL risk.
2. If it had fewer than k cells, some interval would contain at least two distinct posteriors. A nontrivial consecutive split has distinct child means, so strict concavity of h strictly lowers its TOTAL risk. Thus an original at-most-k optimizer has an exactly-k interval representative.

Let P* be that interval representative. Then

\[
R(P^*)=U_k\le R(B_l).
\]

If P*≠B_l, (17) would give R(P*)>R(B_l), a contradiction. Therefore P*=B_l, establishing U_k=R(B_l). Now any continuous exact output Q at capacity k has R(Q)=U_k=R(B_l), so (17) forces Q=B_l. This proves precisely (3), without asserting that every unrestricted optimizer must itself be continuous.

For reference, the actual within-atom baseline is also kept in full:

\[
H_0=\frac1N\sum_ih(x_i)
=\ln2-\frac{\epsilon_N^2(N^2-1)}6-E_{\rm atom},
\quad
0\le E_{\rm atom}\le\frac{\epsilon_N^4N^4}{8}.
\tag{19}
\]

All original U_k satisfy U_k≥H_0>0. No entropy difference is used as a denominator.

## 7. Scope and integration obligations

This author contribution establishes finite-parameter exact continuous-output rigidity at all factorial grid capacities for the single explicit source (1). R4's accepted complete exact-output existence theorem applies because N≥6 and the source is strictly ordered with positive masses; thus the auxiliary full exact-output class is nonempty, including all intermediate capacities.

The all-history moved-mass argument and the same-source pure-S factor-two witness are separate integration steps. This file does not replace their permanent-token, real-merge-buffer, new-stage-denominator or repeated-movement accounting. In particular, (3) restricts exact outputs only. It does not assert that all factor-two outputs are B_l, does not reintroduce the excluded factor-two thick-grid route, and does not settle a general absolute M_2 bound.

The rational source description and analytic gap are existence/certification statements. Exact comparison of extremely small entropy gaps, source reading, precision, candidate evaluation, route selection, reporting, logging and storage remain separate computational costs. No low-cost implementation or neural-network advantage follows from this proof.

Author-stage scientific corrections: none. This is the first written author baseline. Formal independent review: not performed by this participating author.
