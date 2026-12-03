# Independent adversarial analysis of the single M3 candidate

Reviewer: `m3_adversarial`, 2026-10-25. Analytical work only; no numerical experiment, parameter variation, old-result rerun or edit outside round3_total_risk. The candidate survives the attempted escape analysis. This note proves an exact family asymptotic, not the sharp order of the entire six-state envelope.

## Result

Put u=L^(1/4), so sqrt(L)=u², and retain the prescribed parameters

\[
w=e^{-L},\quad \epsilon=w^2,\quad\eta=e^{-u^2},
\quad v=\frac{w e^{u^2}}{u^2},\quad a=\frac{1-v-2w}{2}.
\]

The states A,E,F,C,D,B have masses (a,v/2,v/2,w,w,a) and posteriors

\[
(\epsilon,\eta,\eta+\epsilon,u^{-1},1-u^{-3},1-\epsilon).
\]

Write H0=H(Y|X), F3 and F4 for the unrestricted flat **excess** costs at capacities three and four, and rho_tot for the requested same-hierarchy total-risk price. Then

\[
H_0\sim w,\qquad F_4\sim2w\log2,\qquad F_3\sim2wu,
\]

and, more strongly than the proposed order,

\[
\boxed{\rho_{\rm tot}(X_L)\sim\frac{L^{1/4}}{1+2\log2}.}
\tag{R}
\]

The denominator constant 1+2log2 is essential: the Bayes baseline is comparable to the fine excess optimum and cannot be dropped. For the global envelope this supplies only a lower bound of order L^(1/4), leaving a gap to the previously established O(sqrt(L)) upper bound.

## 1. Actual probability law and uniform entropy expansion

As L tends to infinity, v tends to zero, v/(2w)=e^(sqrt(L))/(2sqrt(L)) tends to infinity, and a tends to 1/2. Thus all six masses are at least w for sufficiently large L; the rare masses equal w. Their sum is one. Moreover

\[
0<\epsilon<\eta<\eta+\epsilon<u^{-1}<1-u^{-3}<1-\epsilon<1
\]

eventually. Hence the source is a legitimate six-state full-support binary joint law for every sufficiently small gamma=w, not merely a selected sequence.

For a cell with total mass M and positive-label mass z, its total conditional-entropy contribution is M h(z/M). Whenever z/M tends to zero, the standard expansion gives

\[
M h(z/M)=z\log(M/z)+z+O(z^2/M).
\tag{E}
\]

The remainder constant is absolute once z/M≤1/2. The expansion is equally valid when M itself tends to zero: the small quantity is z/M, not the absolute mass. The reflected formula applies to the negative-label mass near posterior one. Cell excess is this quantity minus the intrinsic entropies of its members.

We use (E) directly. In particular, no Taylor approximation at eta with a small centroid displacement is used.

## 2. Baseline and the two exceptional pairs

The identity v eta=w/u² gives

\[
v h(\eta)=v\eta\{u^2+1+O(\eta)\}=w(1+o(1)).
\]

The change from the F posterior eta to eta+epsilon contributes at most O(v epsilon u²)=O(w³ exp(u²))=o(w), by the derivative h'(t)=log((1−t)/t). The A,B contributions are O(w²L)=o(w). The C and D contributions are w h(u^(−1))+w h(u^(−3))=o(w). Consequently H0~w.

Let q=D(EF). Shannon curvature on [eta,eta+epsilon] is O(1/eta), so the second-order Jensen bound gives

\[
0\le q=O(v\epsilon^2/\eta)
=O(w^5 e^{2u^2}/u^2)=o(w).
\]

Let r=D(CD). The rare-pair mean tends to 1/2, and the two intrinsic entropies tend to zero, whence

\[
r=2w h\left(\frac{1+u^{-1}-u^{-3}}2\right)
-w h(u^{-1})-w h(u^{-3})\sim2w\log2.
\]

The exact fine candidate Q0=A|EF|CD|B therefore has total risk H0+q+r~w(1+2log2).

## 3. Complete pair table

All thirteen pairs other than EF and CD have the following costs:

| Pairs | Leading excess cost |
|---|---:|
| CE, CF, DB | w u |
| DE, DF | w u² |
| AE, AF | (1/2) w u² |
| AC | w u³ |
| AD, CB | w u⁴ |
| EB, FB | (1/2) v L |
| AB | tends to log 2 |

Here vL/(wu²)=exp(u²) tends to infinity. Thus the minimum cost m_bad of a pair outside {EF,CD} satisfies m_bad~wu. Any pair of states from {A,E,F,B} other than EF costs much more than wu; its minimum is asymptotic to wu²/2.

For clarity, the moving-medium-anchor estimates follow from (E) with their actual masses. A cell containing k medium states, k=1 or2, has medium mass approximately kv/2 and medium positive-label mass approximately kw/(2u²). If it also contains C but not D, its total positive-label mass is asymptotic to w/u; if it contains D, with or without C, it is asymptotic to w. In both cases M~kv/2 and

\[
\log(M/z)\sim u^2,\qquad
z^2/M=O(w u^2 e^{-u^2})=o(w).
\]

All intrinsic entropies in such cells sum to O(w). Hence the cell cost is asymptotic to wu in the C-only case, or wu² when D is present. This proves CE,CF,DE,DF and later the required medium-anchor triples and four-point cell. The centroid after adding C is approximately eta times u, and after adding D approximately eta times u²; its movement is not small relative to eta.

For AE or AF, the cell mass tends to 1/2 and its positive-label mass is asymptotic to w/(2u²). Equation (E) has log(M/z)~L=u⁴, so its raw entropy is asymptotic to wu²/2. Subtracted intrinsic entropy is O(w), negligible. The A,C and A,D pairs are identical calculations with positive-label masses w/u and w. Reflection at posterior one gives DB and CB, with negative-label masses w/u³ and w respectively. For EB or FB the negative-label mass is asymptotic to v/2, and log(1/v)~L; the intrinsic medium entropy is only O(w). The AB limit is immediate from a→1/2 and epsilon→0.

## 4. Triple and four-point estimates needed for exhaustive coarse comparison

The same direct expansion yields

\[
D(EFC)\sim wu,
\]

\[
D(EFD)\sim D(ECD)\sim D(FCD)\sim D(EFCD)\sim wu^2.
\]

For the two large-anchor triples, the positive-label mass of ACD and the negative-label mass of BCD are both asymptotic to w. Their masses tend to 1/2, so

\[
D(ACD)\sim D(BCD)\sim wL=wu^4.
\]

For AEF the positive-label mass is asymptotic to w/u² and the total mass tends to 1/2, giving

\[
D(AEF)\sim wu^2.
\]

For EFB the negative-label mass is asymptotic to v, giving D(EFB)~vL. These statements retain their leading constants after subtracting intrinsic entropy: H0 is only order w.

We also use subset monotonicity: D(U)≥D(V) for every nonempty V⊆U. It follows from the Jensen aggregation identity, which decomposes D(U) into D(V), the distortion of the complement, and a nonnegative between-group merge gap.

## 5. Exact-capacity flat partitions

Distinct posteriors and positive masses ensure a flat optimum uses every allowed cell: split the smallest posterior out of any nonsingleton cell to obtain a strict Jensen improvement. This assertion only needs the existence of such a split, not strict improvement for every possible split.

An exact four-cell partition of six states has a triple or two pairs. Every triple contains a pair outside {EF,CD}; every two-pair partition different from Q0 does also. Its cost is consequently at least m_bad~wu, much larger than q+r~2wlog2. Hence Q0 is the unique fine flat optimum eventually, and F4=q+r~2wlog2.

An exact three-cell partition has one four-point cell, one triple plus one pair, or three pairs. These are all set partitions of the indicated capacity, not only interval partitions.

- **Four-point cell.** It has at least two states from {A,E,F,B}. If any such pair differs from EF, its cost is at least a foreign-anchor pair and is much larger than wu. The sole exception EFCD costs order wu², also much larger than wu.
- **Triple plus pair.** A triple containing a foreign-anchor pair is too expensive. Every remaining triple is EFC, EFD, or one member of {A,E,F,B} together with CD. Among these, only EFC has cost of order wu. Its remaining states are A,D,B, whose cheapest pair is DB~wu; AD is order wL and AB has a positive limit. Thus the unique asymptotically competitive partition is P0=A|EFC|DB, of cost (2+o(1))wu.
- **Three pairs.** Without EF, pairing four anchor states and two rare states forces a foreign-anchor pair, already much more expensive than wu. With EF, the remaining possibilities are AC|DB, AD|CB, or AB|CD. Their costs have orders wu³, wu⁴, or one. All are much more expensive than P0.

Therefore P0 is the unique coarse flat optimum for sufficiently large L, and F3~2wu. The uniqueness claim is not needed for the hierarchy lower bound but follows because every other coarse partition has cost divided by wu tending to infinity.

## 6. Every hierarchy and an attaining hierarchy

At-most capacities may be saturated without raising either total risk. First refine the fine partition inside its coarse cells until it has four cells, then split coarse cells along unions of fine cells until there are three coarse cells. Nesting is preserved, both excess costs weakly decrease, and H0 is unchanged. Hence it suffices to control every exact-capacity hierarchy.

If its fine partition is not Q0, its fine total-risk ratio is at least

\[
\frac{H_0+m_{\rm bad}}{H_0+F_4}
\sim\frac{u}{1+2\log2}.
\tag{N}
\]

If its fine partition is Q0, the coarse level merges two of Q0's four cells. There are exactly six possibilities:

| Merged cells | Coarse excess cost |
|---|---:|
| A and EF | D(AEF)+r ~ w u² |
| A and CD | D(ACD)+q ~ w L |
| A and B | D(AB)+q+r → log 2 |
| EF and CD | D(EFCD) ~ w u² |
| EF and B | D(EFB)+r ~ v L |
| CD and B | D(BCD)+q ~ w L |

Their minimum is asymptotic to wu², so every canonical-fine hierarchy has coarse total-risk ratio at least

\[
\frac{H_0+(1-o(1))wu^2}{H_0+F_3}\sim\frac u2.
\tag{C}
\]

Since log2>1/2, 1+2log2>2 and (N) gives the smaller asymptotic branch. These two exhaustive cases give rho_tot≥(1−o(1))u/(1+2log2).

For attainment, take coarse P0=A|EFC|DB and refine it to A|EF|C|DB. Its coarse ratio is one eventually (or merely tends to one, which suffices), and its fine cost is q+D(DB)~wu. Its fine total-risk ratio is asymptotic to u/(1+2log2). This proves (R).

## 7. What the candidate decides and what it does not

The candidate proves that total-risk prices at six states and capacities 3/4 are not uniformly bounded independently of the minimum source mass. For every sufficiently small gamma, set L=log(1/gamma); all six masses are at least gamma. Thus

\[
\liminf_{\gamma\downarrow0}\frac{T_6(\gamma)}{(\log(1/\gamma))^{1/4}}
\ge\frac1{1+2\log2}.
\]

It does not prove that L^(1/4) is the sharp envelope order. The inherited M2 upper bound still gives only O(sqrt(L)). The baseline and the fixed total-risk denominator are retained throughout. No numerical diagnostic or alternative family was used.
