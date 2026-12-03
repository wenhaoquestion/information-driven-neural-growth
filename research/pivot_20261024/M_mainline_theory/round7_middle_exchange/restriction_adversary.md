# M7 independent check: retaining a globally cheapest pair can lose a square-root logarithm

2026-10-25. This is an independent analytic check of the fixed family supplied by the fixed-pair task through the parent. No numerical work, parameter sweep, or rerun of the M6 counterexample was performed. The result refutes a restricted proof strategy, not the unrestricted three-level target.

## 1. Statement and admissibility

Let L tend to infinity and set

\[
w=e^{-L},\quad s=\sqrt L,\quad v=w e^s,\quad
\eta=e^{-s}/s,\quad\delta=2/s,\quad\varepsilon=w^2,
\quad a=(1-2v-2w)/2.
\]

Use ordered original states A,E,C,D,F,B with masses
\((a,v,w,w,v,a)\) and posteriors

\[
(\varepsilon,\eta,\delta,1-\delta,1-\eta,1-\varepsilon).
\]

For sufficiently large L these are six distinct interior posteriors in the displayed order. The masses sum to one and their minimum is exactly gamma=w. Thus L is the actual logarithmic minimum-mass parameter, not a substitute scale.

Write R for total Shannon risk, H0 for the original Bayes baseline, d_ij for an original pair Jensen gap, and U_k for the unrestricted at-most-k flat total optimum. The results below show:

\[
\begin{aligned}
&\text{CD is the unique globally cheapest original pair},\\
&U_5\sim(2+2\log2)w,\qquad U_4\sim6w,\\
&\tau_{345}^{\mathrm{keep\ CD}}\sim\frac{\sqrt L}{6},
\qquad \tau_{345}\le3+o(1).
\end{aligned} \tag{1}
\]

Here the restricted price requires the finest level to retain CD, and all three levels must still be nested. Since CD is unique, allowing a choice among globally cheapest pairs does not remove the restriction. With K=1+(L+1)/log(L+1),

\[
\frac{\tau_{345}^{\mathrm{keep\ CD}}}{\sqrt K}
\sim\frac{\sqrt{\log L}}6\longrightarrow\infty.
\tag{2}
\]

Thus no universal O(sqrt K) construction can require an exactly flat-optimal five-cell partition in every source. The unrestricted objective does not have that requirement.

## 2. Entropy and original-pair calculations

All calculations use natural logarithms and

\[
\Phi(M,z)=Mh(z/M)=z\log(M/z)+z+O(z^2/M),
\tag{3}
\]

uniformly when z/M tends to zero. Actual cell mass M is retained, including for masses tending to zero.

The identity v eta=w/s gives

\[
v h(\eta)=\frac ws(s+\log s+1+o(1))\sim w.
\]

The anchor entropy is O(w²L)=o(w), while
\(w h(\delta)=O(w\log s/s)=o(w)\). Therefore

\[
H_0=2a h(\varepsilon)+2v h(\eta)+2w h(\delta)\sim2w.
\tag{4}
\]

Reflection exchanges A/B, E/F and C/D. The following table covers all fifteen original pairs:

| Pair | Reflected pair | Jensen gap asymptotic |
| --- | --- | --- |
| AE | FB | ws |
| AC | DB | 2ws |
| AD | CB | wL |
| AF | EB | vL |
| AB | itself | log 2 |
| EC | DF | 2w |
| ED | CF | ws |
| EF | itself | 2v log 2 |
| CD | itself | 2w log 2 |

An entry means quotient tending to one. For AE the merged label mass is a epsilon+w/s~w/s, the cell mass tends to 1/2, and its logarithmic factor is asymptotic to L. Its merged risk is therefore ws; the original entropy is O(w), and its Taylor remainder O(w²/s²) is negligible. For AC the label mass is 2w/s(1+o(1)), giving 2ws. For AD it is w(1+o(1)), giving wL. For AF it is v(1+o(1)), with logarithm L-s+O(1)~L, giving vL. Subtracted entropies are smaller in each case.

For EC, the mass is M=v+w and positive-label mass is exactly

\[
z=v\eta+w\delta=3w/s.
\]

Thus log(M/z)=s+log s-log 3+o(1), and

\[
R(EC)=\Phi(v+w,3w/s)\sim3w.
\tag{5}
\]

The remainder is O(w e^(-s)/s²)=o(w). Subtracting the E entropy asymptotic to w and the negligible C entropy gives d_EC~2w. For ED the label mass is w(1-1/s), the cell mass is again v+w, and the logarithm is asymptotic to s, giving gap ws. The symmetric rows AB, EF and CD follow directly from mean 1/2; in particular

\[
d_{CD}=2w[\log2-h(\delta)]\sim2w\log2.
\tag{6}
\]

Since 2 log 2<2, CD is eventually the unique smallest pair. Therefore

\[
U_5=H_0+d_{CD}\sim c_0w,\qquad c_0=2+2\log2.
\tag{7}
\]

## 3. The fine-four flat optimum and a sufficient coarse denominator bound

Set Q=A|EC|DF|B. By (5),

\[
R(Q)=2a h(\varepsilon)+2R(EC)\sim6w.
\tag{8}
\]

All original pairs except EC,CD,DF have gap at least (1+o(1))ws. A cell containing one of those forbidden pairs has excess at least its pair gap, by merging that pair first and then adding other members with nonnegative Jensen increments.

If a partition contains no forbidden pair, its nonsingleton cells can only be edges of the path E–C–D–F. There is no allowed triple because this path has no three-vertex clique. The states A and B remain singleton. Reaching at most four cells then requires the unique two-edge matching EC,DF, giving exactly Q. Every other at-most-four partition costs at least (1+o(1))ws, much more than 6w. Thus Q is the unique flat-four optimum over all partitions, including noncontiguous and larger cells, and

\[
U_4\sim6w.
\tag{9}
\]

The same allowed-pair graph cannot cover six atoms with at most three cells. Hence every at-most-three partition contains a forbidden pair, so

\[
U_3\ge(1+o(1))ws.
\tag{10}
\]

The explicit partition AE|CD|FB has risk asymptotic to 2ws, giving U3<= (2+o(1))ws. These two bounds suffice; no exact coarse asymptotic or uniqueness claim is needed.

## 4. All four-cell coarsenings that retain the cheapest pair

Contract G=CD. The exact flat-five partition is

\[
S=A\mid E\mid G\mid F\mid B,
\]

with masses (a,v,2w,v,a), means (epsilon,eta,1/2,1-eta,1-epsilon), and risk U5. Its ten pair increments have the complete table:

| Aggregate pairs | Number | Increment asymptotic |
| --- | ---: | --- |
| AE, EG, GF, FB | 4 | ws |
| AG, GB | 2 | wL |
| AF, EB | 2 | vL |
| EF | 1 | 2v log 2 |
| AB | 1 | log 2 |

Only EG needs a new calculation beyond Section 2. Its mass is v+2w and positive-label mass v eta+w=w(1+1/s). Hence its merged risk is asymptotic to ws by (3); the original E and G entropies are O(w). Reflection gives GF. AG has small-label mass a epsilon+w~w in mass tending to 1/2, giving wL. The remaining rows were already computed.

Every at-most-four coarsening of S merges at least one aggregate pair. Jensen-gap monotonicity therefore gives a risk of at least

\[
U_5+(1+o(1))ws\sim ws.
\]

Merging any minimizing pair attains this scale. By (9), every restricted three-level chain has middle ratio at least

\[
\frac{1+o(1)}6s.
\tag{11}
\]

This conclusion covers an at-most-five finest partition that merely contains C,D in a common cell as well: refining it to S improves its finest risk and preserves its refinement relation to the other levels. Thus restricting to the exact S loses nothing within the keep-CD class.

For a matching restricted upper bound, take

\[
S\preceq AE\mid CD\mid F\mid B
\preceq AE\mid CD\mid FB.
\]

The fine ratio is one; the middle risk is asymptotic to ws, giving ratio s/6; and the coarse risk is asymptotic to 2ws, giving ratio at most 2+o(1) by (10). Since s diverges, the restricted price is asymptotic to s/6. This proves the restricted part of (1), including all noncontiguous and at-most alternatives.

## 5. A constant-loss replacement of the finest pair removes the obstruction

Replace CD at the fifth level by EC, and use

\[
S'=A\mid EC\mid D\mid F\mid B
\preceq Q=A\mid EC\mid DF\mid B
\preceq P'=AEC\mid DF\mid B.
\]

This is one deterministic nested chain. Its finest risk is

\[
R(S')=H_0+d_{EC}\sim4w,
\qquad R(S')/U_5\longrightarrow4/c_0.
\tag{12}
\]

The middle level is exactly flat optimal, so its ratio is one. The cell AEC has mass tending to 1/2 and label mass a epsilon+3w/s~3w/s. Formula (3) gives

\[
R(AEC)\sim3ws,
\quad R(P')\sim3ws,
\quad R(P')/U_3\le3+o(1).
\tag{13}
\]

Thus the unrestricted three-level price is at most 3+o(1). The counterexample supplies no growing lower bound for that unrestricted price and does not refute an O(sqrt K) general theorem.

The lesson is an explicit finite-interface exchange: increasing the finest risk by only the fixed factor 4/(2+2log2) permits an exactly optimal middle partition and a bounded coarse ratio, while keeping the globally optimal finest pair causes an unbounded restricted middle ratio. Therefore both the fourth and, when necessary, the fifth level must be allowed to be controlled approximations.

## 6. Location in the remaining M6 regime

For the unique flat-five S, the two left means epsilon,eta are eventually below t=1/(L+1), G has mean 1/2, and the two right means lie above 1-t. Its threshold counts are exactly (2,1,2).

The original entropy outside e=CD is

\[
B_e=2a h(\varepsilon)+2v h(\eta)\sim2w,
\qquad \frac{B_e}{U_5}\longrightarrow\frac1{1+\log2}>0.
\]

Thus the example lies in the threshold-count and non-small outside-baseline regime that M7 was assigned to study. It is not an example already handled by either M6 sufficient condition.

The family was checked symbolically using complete pair classes and explicit compatible chains. Numerical/training runs and runtime: zero. Internal agreement does not certify external originality or a neural-network interpretation.
