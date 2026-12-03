# Independent adversarial review: equal-mass smooth-generator theorem

Reviewed on 2026-10-07. Source: `../research/finite/equal_mass_counterexample.tex`, final reviewed SHA-256 `2487855dc4668e2506b91cb3a3f21c98e515fbc0b3243eb48283a66a40c110b3`. The reviewer kept the proof source read only. The owner subsequently clarified the nested-partition completion and closed a missing display delimiter; both changes were verified before recording this final hash. This is a separate review of the stronger construction; the earlier Shannon-copy review is in `finite_independent_review.md`.

**Verdict: passes; no substantive mathematical gap found.** The theorem provides one fixed symmetric `C^infinity([0,1])` generator with `0<=phi''<=1`, strictly positive interior curvature, finite endpoint slopes, and smooth bounded strictly proper losses. With all four source probabilities exactly `1/4`, its deterministic excess price equals `(j^2-j+8)/(2j+4)` for every integer `j>=16`, and its stochastic excess price is asymptotic to `j/4`. Both claims are proved for the same fixed generator. The sharp stochastic assertion now has an explicit feasible upper bound as well as a converse; it is not inferred solely from randomized deterministic hierarchies.

## Local smooth gadget and all deterministic hierarchies

The even compactly supported density has zero mean, so the smoothed hinge agrees exactly with the raw hinge outside its smoothing band. Its second derivative is the smooth density. Thus the gadget in (9) is smooth, symmetric about `1/2`, and has second derivative at least `8 epsilon^2` everywhere.

All possible nonempty subset means of the four equally weighted locations are correctly listed in lines 110–114. With `eta=epsilon/4` and `epsilon<=1/16`, their distances from the two hinge centers are greater than the smoothing radius. Hence every deterministic partition cost can be computed with the raw hinge, without approximating the generator or taking a smoothing limit.

Independently recomputed the six exact costs:

\[
\begin{aligned}
a&=\varepsilon/4+\varepsilon^2/2,&r&=\varepsilon^2/2,\\
b=t&=(1-\varepsilon)/4+2\varepsilon^2,&
q&=(1-\varepsilon)/2+(9/2)\varepsilon^2,\\
u&=(1-\varepsilon)/2+(14/3)\varepsilon^2.
\end{aligned}
\]

The seven two-cell costs and six three-cell costs are exhaustive. Their strict comparisons hold over the entire claimed range, identify the two unique flat partitions, and make both flat denominators positive. The Pareto statement covers every hierarchy: the middle-pair fine merger forces coarse cost at least `t`, whereas every other fine merger costs at least `a` and every coarse partition costs at least `2a`. Both endpoint vectors are attained. Also `alpha-beta=(5 epsilon-4 epsilon^2)/(2 epsilon+4 epsilon^2)>0`, so the exact deterministic value is `beta`, not just its leading asymptotic. Substituting `epsilon=1/j` gives the stated rational expression and polynomial division.

## Stochastic converse and matching feasible upper bound

The random-function-table converse is valid for every channel chain. The tables can be independent of the source and of one another. Revealing them refines the conditional mean, and convexity gives

\[
D_{F_\varepsilon}(Z_k)\ge
\mathbb E_U D_{F_\varepsilon}(Z_k\mid U).
\]

For each table, refine fine cells until exactly three remain. If there are already two coarse cells, keep them; if there is only one, split it by grouping the refined fine cells into two nonempty groups. This preserves nesting and decreases both distortions. The stochastic chain consequently dominates the expected distortion vector of a distribution on exact deterministic hierarchies. The two-point Pareto frontier yields the claimed mixture lower bound. This argument also ensures the deterministic flat denominators remain valid for stochastic encoders.

The matching upper construction has an ordinary private coin in the encoder row for input `D`, followed by a deterministic coarsener. No public randomization variable or extra output symbol is supplied to the predictor. Its fine masses and location means are

\[
(1/4,-1),\quad(3/8,1/3),\quad(3/8,5/3),
\]

and its coarse masses and means are `(5/8,-1/5)` and `(3/8,5/3)`. All these locations avoid the smoothing bands throughout the stated epsilon range. Direct independent evaluation gives

\[
D_3=\varepsilon/8+(2/3)\varepsilon^2,\qquad
D_2=1/8+\varepsilon/2+(26/15)\varepsilon^2.
\]

The fine hinge loss is `epsilon/8` and its weighted variance is `1/6`; the coarse hinge loss is `1/8+epsilon/2` and its weighted variance is `13/30`. Dividing by the flat costs, the fine ratio equals `1/(4 epsilon)+4/3`. The coarse distortion minus this ratio times `2a` is exactly `-5 epsilon/12+(2/5)epsilon^2<0`. Thus the explicit upper and random-table lower have the same leading constant, proving `rho_stoch ~ 1/(4 epsilon)`.

This argument correctly distinguishes two types of exactness: raw and smoothed hinges agree at the finitely many means used to calculate the explicit costs; arbitrary channel means need not avoid the smoothing bands. The later global transfer copies the **smooth gadget itself**, so it applies to every channel without any smoothing-band assumption.

## One fixed global generator and the risk quantifiers

The patch curvature contains the factor `16 lambda_j/l_j^2`, exactly the second-derivative scaling associated with `z=4(x-a_j)/l_j-3/2`. The four transformed posteriors lie in the plateau of the fixed cutoff and map to `-1,0,1,2` as asserted. Their entire convex hull is in that plateau.

For derivative order `m`, kernel scaling gives a uniform `O_m(j^{m+1})` bound for the gadget derivative of order `m+2`, with the constant quadratic curvature included when `m=0`. Rescaling and differentiating the cutoff therefore give `C_m exp(-j^2+C_m j)`. This vanishes faster than every power of the patch location `a_j`. The baseline term has the still stronger bound `C_m exp(-c 2^j+C_m j)`. The source includes the required difference-quotient induction at the accumulation endpoints, so the endpoint smoothness and flat jets follow rigorously.

All patches are defined simultaneously. The normalization by the global maximum of `g` is performed once. Subsequent selection of instance `j` changes only the four posteriors; it does not change `phi`, its normalization, its proper loss or the source masses. This gives the strong quantifier: there exists one generator with unbounded prices over these equal-mass instances.

On each plateau, twice integrating the matching curvature yields the smooth gadget plus an affine remainder. For every channel, the encoded posterior is an affine transformation of the conditional mean of the gadget location and stays in the same plateau. The tower property cancels the affine remainder. Hence equation (18) holds exactly and simultaneously for all partitions and all channel chains, transferring flat optima and the entire achievable distortion set by one positive factor.

The proper-loss argument and its `[0,1]` bound are valid, including endpoint reports and truths. For the displayed normalization the total-risk baseline is at least `c a_j/2` eventually, while every excess cost is at most `2 lambda_j/M`. The latter follows from convexity, nonnegativity and the endpoint bound for the gadget on `[-1,2]`. Since `lambda_j/a_j -> 0`, the uniform total-ratio upper bound tends to one. Thus source-mass control fails for **excess** prices for this fixed loss; an unbounded total-risk price is not implied.

## Independent finite check and presentation note

Ran a separate exact-rational Python enumeration using restricted-growth labels for partitions, with `fractions.Fraction` throughout. For each `j` in `{16,17,32,100,1024}`, it enumerated all 7 two-cell partitions, 6 three-cell partitions and 18 nested hierarchies, checked the flat costs, checked domination by one of the two Pareto endpoints, verified the deterministic rational formula, and independently evaluated the explicit stochastic channel from its joint masses. Every assertion passed.

| j | Deterministic price | Stochastic lower bound | Explicit stochastic upper |
|---:|---:|---:|---:|
| 16 | 6.8888888889 | 4.3920000000 | 5.3333333333 |
| 17 | 7.3684210526 | 4.6407079646 | 5.5833333333 |
| 32 | 14.7058823529 | 8.3821782178 | 9.3333333333 |
| 100 | 48.5686274510 | 25.3770096463 | 26.3333333333 |
| 1024 | 510.5068226121 | 256.3751843872 | 257.3333333333 |

The finite computation supports algebra and enumeration; endpoint gluing, fixed-generator quantifiers and asymptotic claims were checked analytically above.

The owner implemented the suggested wording clarification in the final reviewed source: existing two coarse cells are retained, and grouping refined fine cells is needed only when the original coarse representation has one cell. No mathematical repair is required. Priority and the completeness of related-work coverage remain outside this mathematical review.
