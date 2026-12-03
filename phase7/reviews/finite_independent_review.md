# Independent adversarial review: finite smooth-generator construction

Reviewed on 2026-10-07. Source: `../research/finite/smooth_generator_counterexample.tex`, SHA-256 `c7eb82591872ec33ee25f288126bec015488a2bc8c385f8e31f2f8b50d06dfee`. The proof source and original project were read only. This review addresses mathematical validity, not priority or completeness of the literature search.

**Verdict: passes; no mathematical blocker found.** The candidate proves the existence of one fixed symmetric generator, smooth on the closed interval, strictly convex with bounded curvature and finite endpoint slopes, whose deterministic and stochastic **excess-risk** hierarchy prices diverge. The stated sequence does not create a total-risk obstruction: for the specified bounded proper loss its total-risk prices tend to one. This distinction is proved, not merely caveated.

## Fixed generator and endpoint gluing

The intervals in lines 65–68 are disjoint: writing their left endpoint as `a_j`, their right endpoint is `3 a_j/2`, whereas the next interval ends at `3 a_j/4`. Their only left-end accumulation point is zero; reflected intervals remain disjoint on the right.

The cutoff is identically zero near each individual patch boundary and lies in `[0,1]`. Thus every individual patch glues smoothly to the positive baseline, and its convex-combination formula gives `g(x)>0` at every interior point, including transition regions. Monotonicity of the chosen cutoff is unnecessary.

For any fixed derivative order `m`, the potentially dangerous target-curvature term has the bound

\[
C_m\lambda_j l_j^{-m-2}e_j^{-m-1}
\le C_m\exp(-4^j+C_mj).
\]

The power of `e_j` is correct: allocating `k` derivatives to the cutoff and `m-k` to `1/[t(1-t)]` gives `e_j^{-k}e_j^{-(m-k)-1}`. Rescaling contributes `l_j^{-m}` in addition to the existing `l_j^{-2}`. The baseline term is bounded by `C_m exp(-c 2^j+C_mj)`, since baseline derivatives add only polynomial factors in `2^j`, and cutoff derivatives add `exp(O_m(j))`.

Both bounds are `o(a_j^N)` for every fixed `m,N`, uniformly on the patch. Since `x/a_j` remains in `[1,3/2]`, this implies the stated flatness in `x`. Outside the patches the same conclusion follows from the baseline. The difference-quotient induction therefore proves the endpoint derivatives really exist and vanish; mere continuity of formal derivative expressions is not being substituted for differentiability. Zero extension of `g` and affine extension of the twice-integrated generator also give a smooth extension to a neighborhood if that convention for `C^infinity([0,1])` is intended.

The global maximum `M` exists, is positive, and is selected once. Integrating `g/M` with the two midpoint conditions gives symmetry, strict convexity and `0<=phi''<=1`. All patch parameters for every `j` are incorporated simultaneously into this one function. Neither `phi`, the normalization `M`, nor the proper loss is reselected for the subsequent source instances. There is no hidden instance-dependent generator.

## Exact transfer for every stochastic channel

On `J_j`, the second derivative of `(lambda_j/M) psi((x-a_j)/l_j)` is exactly the prescribed curvature, including the `l_j^{-2}` factor. Hence the affine remainder in equation (5) is valid throughout the closed interval.

Fix any channel kernel from the four inputs and use the same input masses and kernel for the reference and transformed laws. Pointwise, outside zero-probability outputs,

\[
\mathbb E[\eta_X\mid Z]
=a_j+l_j\mathbb E[q_X\mid Z]\in J_j.
\]

Every source posterior and every output posterior therefore uses the same exact local expression for `phi`. The tower property cancels the affine terms and proves equation (7) with the same strictly positive multiplier for **every** channel. This includes both levels of every admissible `Y-X-Z_3-Z_2` chain. The space of channel pairs is identical under the two label laws; the construction changes neither output budgets nor degradation kernels. Thus whole attainable distortion sets, all flat optima and the minimax hierarchy prices transfer, not just a selected algorithm or selected hierarchy.

Strict convexity and four distinct posteriors make every deterministic partition with fewer than four cells have positive distortion. Since the number of such partitions is finite, both flat denominators are strictly positive. Randomized flat encoders cannot reduce those denominators: reveal a random function table independent of the source, use concavity of Bayes risk, and apply the deterministic optimum to each realized function. Realizations with fewer than `k` nonempty outputs can be refined to `k` cells without increasing distortion.

## Imported asymptotics and the excess/total distinction

The referenced family was cross-checked against the original project's `phase4/publication/finite/manuscript/main.tex`: parameters and deterministic excess assertion at lines 246–280, deterministic calculation at 430–438, and stochastic lower and upper arguments at 455–568. They match `L=j`, `epsilon=e^{-2j}`, `w=e^{-j}` and `delta=sqrt(log(2)/j)`. The stochastic upper bound uses an admissible channel with three and two outputs, without a free public mixing label.

For the reference Shannon family,

\[
B_{0,j}=(1-2w_j)h(e^{-2j})+2w_jh(\delta_j)=o(w_j),
\]

while the two positive flat excess costs have the asymptotics quoted in the candidate. Consequently `b_j -> 0`. More explicitly, eventually its maximum is attained at budget three and

\[
b_j\sim\frac{\log j}{2\sqrt{j\log2}}.
\]

The pointwise ratio sandwich in lines 192–194 is uniform over all chains. Its right inequality uses each excess ratio being at least one, established by the flat random-function argument. Infimizing preserves both inequalities, so it legitimately proves multiplicative equivalence of stochastic total and excess prices even though the prices themselves diverge. No unproved interchange of a pointwise asymptotic and an infimum occurs.

The displayed proper losses have nonnegative values, endpoint maxima at most `1/2`, and strictly positive Bregman regret whenever report differs from truth, including endpoint reports/truths. Thus the stated smooth `[0,1]` loss conclusion is valid.

For the transformed laws, `h(q)=cq+o(q)` with fixed `c=-phi'(0)>0` and all posteriors at scale `a_j`. Therefore the full-information risk is at least `c a_j/2` eventually. In contrast, every encoder's excess cost is at most `(lambda_j/M) log 2`. The asserted uniform upper bound `1+2 lambda_j log(2)/(M c a_j)` follows for total ratios and tends to one. This rules out transferring the Shannon **total** risk conclusion to the transformed proper loss and supports exactly the stated excess-only quantifiers.

## Supporting computation and minor presentation suggestions

Ran `python3 phase7_work/research/finite/check_four_state_transfer.py`; it exited successfully. At each `j` in `{8,16,32,64,128,256}` it checked all 7 two-cell partitions, 6 three-cell partitions and 18 compatible deterministic hierarchies. The last excess-price/asymptotic ratio was approximately `1.0022112`. This finite check supports the imported cost identities; it is not evidence for smooth gluing or an infinite limit. Its baseline-to-budget-three ratio is still approximately `0.4184` at `j=256`, consistent with the slow analytic convergence above.

Two nonblocking changes would make a standalone version easier to audit:

1. State explicitly at equation (7) that `D_psi` on the right is evaluated at the original posteriors `q_x`, whereas `D_phi` uses transformed `eta_x`, with identical masses and channel kernels. This is already the intended and correct reading.
2. Replace the prose references to the “already established four-state theorem” and “existing random-function argument” with exact theorem/lemma references when assembling a manuscript. The necessary results do exist in the checked source.

No source edits were made, and no mathematical repair is required for the reviewed version. The newer equal-mass construction is a separate proof obligation; its completed independent review appears in `equal_mass_independent_review.md` and is not part of this verdict.
