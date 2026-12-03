# Frozen first-pass audit: stochastic comparison and all-capacity transfer

Freeze date: 2026-10-07. Assigned claims: C01, C03, C04, C07.

This is an independent mathematical first pass against the neutral claim packet and the final manuscript sources. No prior review files, author responses, or prior reviewers' positive judgments were consulted. The manuscripts' own status/provenance paragraphs are not treated as evidence. No old source was edited, no dependencies installed, and no external publication or training performed. This report is the sole deliverable written by this reviewer.

## Outcome

**No refuted claim, circular argument, or all-capacity-versus-two-capacity overclaim was found in the assigned claims.** The supplied arguments pass the adversarial checks below. The external attribution and exact wording of the Lin/Grosswendt theorem remain for the separate literature reviewer; the finite mathematical transfer needed here is independently proved below, so that bibliographic check is not an unresolved mathematical premise in this assessment.

| Claim | First-pass classification | Scope of conclusion |
|---|---|---|
| C01 | No error found | Flat stochastic optimum equals deterministic optimum; the factor-two comparison is for two prescribed levels. It extends to zero optima using the stated cost convention. |
| C03 | No error found | The v1 two-level bound is `1+128 r^2`; its separate all-capacity bound is `4Q(1+Q)`, `Q=64 r^2`. Fixed-generator constants require their stated regularity and, for monotone curvature, normalized minimum mass. |
| C04 | No error found | Both oriented comparisons and the factor `256 r^2 K_r` follow for one hierarchy at all capacities, including repeated posteriors and zero optima. Constant positive curvature is handled separately by factor 32. |
| C07 | No error found | A single degree-dependent generator and a single degree-dependent three-state source force partition-comparison condition number `Omega(r^2 log r)`; that source still has actual hierarchy price 1. |

There is no critical issue to report. None of these conclusions certifies the unassigned sharp weighted-quartet upper/lower bounds, fixed-quartet leading constants, anchor construction, finite computation provenance, or historical originality.

## C01: conditional tables, budgets, infima, and zero optima

Sources checked:

- Phase8v1 `curvature_hierarchy.tex:129–138` (flat stochastic optimum), `:585–607` (table-revelation lower comparison).
- Phase8v2 `curvature_hierarchy.tex:140–149`, and `all_capacity_bound.tex:183–195`.
- Phase9 `phase9_weighted_quartet.tex:224–271`, and `random_table_rounding.tex:1–25`.
- Phase10 `stochastic_comparison.tex:1–36`; its distinct-location scope is explicit at `:53–56` and `model.tex:4–6,29–33`.

Write an arbitrary finite degradation chain using matrices `A[i,a]` and `T[a,b]`, with alphabet sizes at most the prescribed fine and coarse budgets. Independently draw one fine-table value `F(i)` with law `A[i,.]` for every source state, and one coarse-table value `G(a)` with law `T[a,.]` for every fine label. Draw all these values independently of the source and put `U=(F,G)`. Then

`P(F(X)=a, G(F(X))=b | X=i) = A[i,a] T[a,b]`.

Thus the construction realizes the full joint degradation chain, not merely its separate marginals. For every fixed supported table, the fine partition is induced by `F` and the coarse one by `G o F`. They are nested, even when several labels are unused, and each uses at most its original output budget. Independence gives `P(X=i | U=u)=p_i`; the conditional deterministic costs therefore use the original source weights and flat denominators.

At either level, the tower identity and conditional Jensen give

`E phi(E[x_X | Z]) <= E phi(E[x_X | Z,U])`.

Subtracting from the unchanged `E phi(x_X)` proves `D(Z) >= E_U D(Z | U)`. This establishes the flat lower bound by the finite deterministic partition minimum; a deterministic minimizer supplies the reverse inequality. Nothing assumes a public seed in the admissible predictor.

For two positive denominators and a particular stochastic price `R`, let `a(U),b(U)` be the two conditional deterministic ratios. The proof uses

`E[a+b] <= 2R`,

so some table has `max(a,b) <= a+b <= 2R`. It does **not** assert `E max(a,b) <= max(Ea,Eb)` and does not invoke a minimax interchange. The finite support of the random tables makes the selected-table assertion immediate. The resulting inequality holds for every chain, and taking its infimum proves `R_det <= 2 R_stoch` without assuming that a stochastic optimum is attained. The reverse inequality is inclusion of deterministic chains.

Attainment can also be checked independently: fix labels up to the two budgets. The two row-stochastic matrices form a compact finite-dimensional set. A channel column contributes `s phi(t/s)`, which extends continuously by zero at column mass `s=0`, since `phi` is bounded on `[0,1]` and `0<=t<=s`. Hence the distortions, and the maximum of ratios with positive fixed denominators, are continuous. A minimum exists. This extra fact is unnecessary for the stated proof and rules out an unmentioned open-boundary issue.

**Zero-optimum check.** The Phase9 factor-two lemma explicitly restricts itself to positive flat distortions; Phase10 excludes repeated locations. The stronger packet interpretation with cost inequalities is valid, but should not be described as if these lemmas explicitly state it. A finite-price chain has `D(Z_k)=0` at a zero-optimum level. Conditional distortions are nonnegative and have expectation at most zero, so every positive-probability table has zero cost there. Apply the sum argument only to positive-denominator levels. There are at most two; the same factor-two conclusion follows, and with only one positive level the rounding argument actually loses no factor. With no positive levels the cost inequalities hold at both levels for a supported deterministic table; both models have the same degenerate price under any common convention for the smallest allowed factor.

This argument does not supply a factor-two comparison for arbitrarily many levels. The manuscripts use deterministic inclusion, not that unsupported extension, for the stochastic all-capacity upper bound.

## C03: general two-level bound and fixed-generator regularity

Primary source: Phase8v1 `curvature_hierarchy.tex:147–200,207–373,388–418`. The corresponding v2 transfer statements appear at `curvature_hierarchy.tex:178–232`.

### Degree bound

For a nonnegative, nonzero polynomial on an interval of length `L`, the rescaled Markov derivative bound is `||g'|| <= 2 r^2 M/L`. A maximizer has an available one-sided segment of length `L/(4r^2)` (at least one side has length `L/2`, and `r>=1`). Curvature there is at least `M/2`. Consequently

`M <= 8 r^2 mu/L`.

An interval of radius `L/(32r^2)` about any anchor contains curvature mass at most `mu/2`, so

`integral |t-a|g(t) dt >= L mu/(64r^2)`.

For an interior anchor `a`, the sum `B(a,u)+B(a,v)` is exactly that first absolute moment. Either divergence between the endpoints is at most `L mu`, proving the oriented three-point inequality with `Q=64r^2`. For an exterior anchor, projecting onto `[u,v]` decreases both anchor divergences, since their derivative in the first argument is `phi'(a)-phi'(c)`.

The centroid-based merging argument is also correctly oriented: assign a fine-cell mean `m_C` to the target center minimizing `B(m_C,q_j)`, then apply the three-point inequality with common anchor `x_i`. After merging and refitting, it gives

`D(P') <= (1+Q) D(P) + Q D(O)`.

Taking the fine partition flat optimal and using `OPT_fine <= OPT_coarse` gives `1+2Q = 1+128r^2` at the coarse level and 1 at the fine level. If a denominator vanishes, the displayed cost inequality still applies without division. Applying the all-capacity transfer separately gives `4Q(1+Q)=O(r^4)`. The proof does not confuse these two factors or infer a single all-capacity hierarchy from independently chosen two-level pairs.

### Fixed-generator checks

- **Finite-order zeros** (`:207–244`): the local power model ratio is continuous and positive for every finite relative zero location `a` and tends to `1/2` as `a` tends to either infinity. Comparing numerator and squared transformed length introduces `c_z/C_z` and its inverse exactly once. A finite cover near the diagonal plus off-diagonal compactness therefore yields finite positive generator-dependent comparison constants. Minimization over centers is legitimate because `h([0,1])` is an interval containing every transformed weighted mean. No identity `h(m_C)=mean(h(x_i))` is used.
- **Analyticity across the closed interval** (`:246–254`): nonzero analytic curvature has finitely many zeros on the compact interval and finite order at each. The extension to an open neighborhood is essential and is stated; no conclusion is inferred from interior analyticity alone.
- **Adjacent equal-length interval masses** (`:261–283`): the relevant half interval contains at least `1/(A+1)` of the mass, and the longer/shorter adjacent subinterval argument gives the stated `Q=4(A+1)^2`. Exterior-anchor interval containment is sufficient. No necessary-condition claim is made.
- **Monotone curvature** (`:290–328`): the Stieltjes measure is finite because curvature is continuous on a compact interval. In a mixed hinge cell, the atom where the hinge vanishes has conditional mass at least `alpha`, since original masses are normalized and cell mass is at most 1. The two variance comparisons follow, and direct sums handle increasing-plus-decreasing curvature. A finite collection of Hilbert feature points spans a finite-dimensional affine subspace, even when the ambient space is `L^2(nu)`. The factor `32/alpha` uses normalized minimum mass, not an unnormalized weight floor. The global model supplies that normalization.
- **Eventual endpoint monotonicity** (`:347–373`): divergence forces `OPT_2 -> 0`; finite partition minima are continuous, so a limit has at most two distinct posterior values. In the two-value case, the separated two-group partition is uniquely zero-cost at the limit, while an optimal three-cell pair eventually lies within a group. In the one-value case, interior positive curvature gives a local quadratic comparison, and endpoint monotonicity gives the fixed four-mass bound. This argument is only for the four-equal-mass two-/three-capacity scope stated. The smooth necessary endpoint condition then follows from the first nonzero derivative if one existed.

No uniform bound over the whole class of analytic generators follows from the finite-order argument, and the sources expressly avoid claiming one.

## C04: weighted Hilbert transfer and polynomial coordinate comparison

Primary sources: Phase8v1 `curvature_hierarchy.tex:147–175`; Phase8v2 `curvature_hierarchy.tex:178–206`; Phase8v2 `all_capacity_bound.tex:11–200`; Phase9 `coordinate_obstructions.tex:6–102` repeats the coordinate lemma.

### Weighted augmentation is direct

For a fine cell with mass `W`, centroid `m`, and within-cell variance `V`, the weighted Hilbert centroid identity and squared triangle inequality give

`min_j sum_i p_i ||x_i-c_j||^2 <= 3V + 2 sum_i p_i ||x_i-c_a(i)||^2`.

Summing after assigning each fine cell to one target center and refitting merged centroids gives augmentation with `(gamma,delta)=(3,2)`, which is weakened to `(4,2)` in the manuscript. Every inequality is valid for arbitrary positive real weights; no rational approximation, integer replication, or limit is used. The target centers can be the centroids of a flat optimum, and reassignment to a nearest target cannot increase its cost. There are finitely many set partitions, so the needed flat optimum exists. All Hilbert vectors lie in the finite affine span of the data.

### Independent proof of the exact transfer needed here

This proof resolves mathematical concerns about applicability without relying on the external citation's wording. It applies to the finite, nonnegative, refinement-monotone costs at issue, which have `f(N)=0`, where `f(k)=OPT_k`.

Assume every partition that exceeds a smaller target budget has a coarsening of cost at most `gamma D(P)+delta f(k)`, with `gamma,delta>=1`. If it already fits that budget, retain it; nonnegativity makes the same inequality valid.

If `f(1)=0`, the one-cell partition has zero cost and all its refinements do too. Otherwise start `q_0=1` and, while `f(q_j)>0`, select

`q_(j+1) = min { k>q_j : f(k) < f(q_j)/(2 gamma) }`.

The set is nonempty because `f(N)=0`; the increasing finite sequence terminates at some zero-optimum budget `q_J`. Begin with a zero-cost flat partition at `q_J`, then apply augmentation backwards to create nested partitions `H_(q_j)`. Inductively,

`D(H_(q_j)) <= gamma * 2 delta f(q_(j+1)) + delta f(q_j) <= 2 delta f(q_j)`.

For `q_j <= k < q_(j+1)`, retain `H_k=H_(q_j)`. The minimal choice of the next landmark gives `f(k)>=f(q_j)/(2gamma)`, so

`D(H_k) <= 4 gamma delta f(k)`.

At and beyond `q_J`, retain or refine the zero-cost partition. This gives one nested hierarchy and every capacity inequality. If exact cardinalities were required, partitions between successive landmarks can be split along unions of cells from the finer landmark partition; refinements reduce cost. The stated at-most budgets require no such filling.

Thus `(gamma,delta)=(4,2)` proves factor 32 with positive real weights and repeated points. This is an existence proof, not an efficient algorithm claim. It also proves the required `4Q(1+Q)` transfer in C03. The literature agent should still check attribution and the exact source theorem, independently of this derivation.

### Both oriented coordinate estimates

Let `A=integral sqrt(g)`, `mu=integral g`, and `M=max g` on an interval of length `L`. For either orientation, let `s` be distance from the endpoint where its linear kernel vanishes, so `B=integral s g_tilde(s) ds`. The source's orientation assignments are correct. The Markov mass bounds give

`B >= L mu/(64r^2)` and `M <= 512r^4 B/L^2`.

With `delta=L/(64r^2)`, the short contribution obeys `A_0^2 <= delta^2 M <= B/8`; weighted Cauchy–Schwarz gives `A_1^2 <= B log(64r^2)`. Therefore

`A^2 <= 2A_0^2+2A_1^2 <= [2 log(64r^2)+1/4] B = K_r B`.

Conversely, `sqrt(g)>=g/sqrt(M)` implies `A^2>=mu^2/M>=L mu/(8r^2)`, while `B<=L mu`. This proves `B<=8r^2 A^2`. All constants and powers check. Nonzero polynomial curvature has positive mass on every nondegenerate interval even when it has zeros; hence `M,mu>0` and `h` is strictly increasing. At coincident endpoints both sides vanish. Restriction/rescaling preserves the degree bound, so the estimates are uniform over small or boundary intervals.

### Partition minimization, repeated points, and constant curvature

The centroid identity expresses a cell's Jensen cost as the minimum over reports of its Bregman cost. The image of `h` is an interval containing the transformed centroid, so the minimum of the squared transformed cost is the transformed variance. Pointwise comparison followed by minimization gives

`V_h(P)/K_r <= D_phi(P) <= 8r^2 V_h(P)`

for every partition, including noncontiguous ones. Consequently `OPT_h,k <= K_r OPT_phi,k`, and a **single** factor-32 transformed hierarchy satisfies

`D_phi(H_k) <= 256r^2 K_r OPT_phi,k`

for every `k`. Zero optima impose zero hierarchical cost directly through this inequality. Equivalently, repeated locations can be collapsed to equal-location groups; since `h` is injective, equality groups agree in both coordinates. At their number of groups, zero cost is attained, and later refinements remain zero. No small positive denominator or limiting hierarchy argument is required.

For constant `g=a>0`, every cost is exactly `a/2` times ordinary squared-distance variance, giving factor 32 without substituting `r=0` into a formula containing `r` in a denominator. The deterministic hierarchy is a valid stochastic degradation chain, and C01 supplies the same flat benchmarks.

## C07: one generator, one source, and price 1

Source: Phase9 `coordinate_obstructions.tex:126–208,211–313`.

The construction uses `F_m(t)=[1-T_m(1-2t)]/(2m^2 t)`, polynomial degree `m-1`, and `q_m(t)=sum_(j=0)^(m-1)(1-t)^j`. On `[0,1]`, `F_m>=0` and `F_m<=min(1,1/(m^2t))`; the trigonometric identity and the elementary sine estimates establish these bounds. The resulting estimates `integral F_m^2<=2/m^2` and `F_m>=1/4` on `[0,1/(16m^2)]` are valid.

For the single polynomial

`G_m(t)=m^4 F_m(t)^4 + q_m(1-t)^2`,

the second summand is at least 1 on `[0,1]`, so curvature is strictly positive. The first term has degree `4m-4` with positive leading coefficient and the other has degree `2m-2`; no leading cancellation occurs for any `m>=2`.

The left coordinate length satisfies `A_L<=2+log 2<3`. On the needle interval, `(1/2-t)>=1/4`, so

`B_phi(1/2,0) >= m^2/16384`,

and hence `B_phi(1/2,0)/A_L^2 >= m^2/147456`. The orientation is deliberate and correct.

On the right, `A_R>=H_m-log 2`. The needle summand is at most `16/m^4` on `[1/2,1]`, and the right divergence's kernel is `1-t`. Its contribution integrates to at most `2/m^4`. Substitution `s=1-t` turns the second contribution into an integral bounded by `integral_0^1 s q_m(s)^2 ds = 2H_m-H_(2m)`. Thus

`A_R^2 / B_phi(1,1/2) >= (H_m-log 2)^2/(H_m+2/m^4) ~ log m`.

Both losses therefore occur for the **same** generator with the two indicated orientations.

For the **same** three locations `(0,1/2,1)` with weights proportional to `(1,eta,eta^2)`, the pair Jensen cost for masses `(a,a eta)` divided by `a eta` tends to `B_phi(y,x)`, whereas its transformed variance divided by `a eta` tends to `(h(y)-h(x))^2`. In the right cell `a` also tends to zero with `eta`, but it factors out exactly; this does not invalidate the limit. Normalizing all three masses also cancels exactly from each quotient.

For each fixed `m`, both limiting ratios are strictly positive and finite. Continuity permits a common `eta_m>0` making both at least half their limits. This is an existence statement allowing masses to depend on degree; it does not require a uniform minimum mass or interchange limits in `m` and `eta`. Every pair of constants valid for all partitions of that source must dominate the two selected ratios, yielding `C/c=Omega(m^2 log m)=Omega(r^2 log r)`. Since the source has finitely many partitions and strictly positive costs on nontrivial cells, best finite comparison constants themselves exist; the zero-cost singleton partition presents no restriction.

Finally, for three distinct states the only nontrivial flat choice is capacity two. Its optimum is automatically nested between the one-cell and singleton partitions, giving deterministic price 1. Flat stochastic equality forces stochastic price at least 1, and deterministic inclusion attains it. Thus the claimed coordinate-comparison condition number is not an actual hierarchy lower bound. The text explicitly makes this distinction at `:303–313`; no circularity or all-capacity lower-bound overclaim was found.

## Remaining unchecked items and precise limits

1. The original Lin article and Grosswendt thesis have not been inspected by this reviewer. Their exact assumptions, constants, page citations, and attribution remain with the separate literature audit. The direct transfer proof above independently covers the mathematical version required here.
2. This report audits mathematical arguments, not execution logs or the correctness of code implementing them. No new numerical experiment was necessary to resolve these assigned finite-conditioning and transfer questions, and no numerical evidence is offered as an asymptotic proof.
3. The sharp quartet lower constructions and leading constants in C02/C05, the weighted-quartet upper proof in C06, and the Phase10 restriction/anchor/normalization results in C08/C09/C11 are not certified here. Relevant Phase10 text was read only to confirm the inherited stochastic comparison and its scope.
4. No all-capacity sharp asymptotic order is inferred. C04 leaves a gap between its upper bound and the separate quartet-based lower bound. C07 obstructs one global two-sided comparison method; it does not close that price gap.
5. No historical priority conclusion follows from this audit or from the absence of an identified matching earlier theorem.

First-pass findings are frozen at this file. Any later author response or literature result should be adjudicated separately rather than silently replacing this record.
