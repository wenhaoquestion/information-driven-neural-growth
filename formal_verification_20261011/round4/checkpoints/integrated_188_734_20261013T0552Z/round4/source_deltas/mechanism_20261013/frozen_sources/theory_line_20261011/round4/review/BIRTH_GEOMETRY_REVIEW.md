# Independent review: first-birth-step geometry

Reviewer: `/root/prior_art`. This is a read-only audit of the protocol, source, and existing outputs. No training was rerun, no dataset or test arrays were opened, and no code was edited. Only this review was written. Active control and absent STOP were checked throughout.

## Verdict

The implemented diagnostic correctly separates the fresh new-coordinate Adam slope from the complete inherited-Adam update. Its output supports a local geometry observation and contains a useful finite-step ranking reversal. It does not support learner superiority, future-refit prediction, generalization, or a new optimizer/iteration theorem.

One cost omission was found and reported before the review: both matrix products are computed but only one was charged. The author preserved the source and original results and added `results/birth_geometry/COST_ADDENDUM.json`, charging the missing 819,200 units. The corrected declared subtotal is **161,085,280**, not a literal complete FLOP count or speedup estimate. This resolves the concrete accounting finding.

## Implementation and notation checks

Inspected `BIRTH_GEOMETRY_PROTOCOL.md`, `code/birth_geometry_diagnostic.py`, its state-loader/optimizer helper in `code/duplicate_control_diagnostic.py`, and the inherited controller optimizer/growth semantics. Source AST parsing passed without importing or running the diagnostic.

For batch residual (R=(P-Y)/N), the code uses (A=[X,\mathbf1]^TR\in\mathbb R^{(d+1)\times C}). With new outgoing vector (s d\in\mathbb R^C), zero incoming parameters, and tanh, the new incoming-plus-bias gradient is (g=sAd). The output-weight gradient is exactly zero. Shapes, transposes, and the normalization by batch size match. The no-bias baseline uses the leading left singular vector of (R^TX), as in the controller's proposal formula. The augmented baseline uses the leading right singular vector of (A). These are computed on the explicitly selected diagnostic minibatch, not asserted identical to an earlier full-fit proposal.

The three directions receive the same inherited outgoing scale. The new states have (m=v=0) and coordinate age zero. After their first Adam step the bias-corrected moments equal the clipped gradient and its square. If (c>0) is the common global clipping multiplier, then

\[
 \Delta_{\rm new}/\eta=-cg/(|cg|+\epsilon),\qquad
 g^T\Delta_{\rm new}/\eta=-\sum_i g_i^2/(|g_i|+\epsilon/c).
\]

The implementation includes the hidden-bias coordinate. It retains epsilon and uses the candidate-specific clipping multiplier. The full raw gradient, including old coordinates, determines clipping in **both** modes. In the birth-only mode, `restore_old` restores every old `p,m,v,age` entry and all output-bias state after applying Adam. The global step counter increments. Thus birth-only is a well-defined counterfactual block update, not the original full optimizer. In full-Adam mode, old nonzero moments and ages are retained and updated.

`full_first_order_slope` means the inner product of the entire pre-step gradient with the **realized** update, divided by eta. In birth-only mode the old-coordinate displacement is zero, so this equals the new-block slope; in full mode it includes inherited-coordinate motion. The nomenclature is defensible if this distinction remains explicit. Old raw gradients are unchanged at insertion, but old clipped gradients/updates can differ across directions.

The code starts each direction, threshold, eta and mode from a fresh copy of the appropriate complete state. No result-dependent direction, iteration count, scale or eta is selected. The primary output grid is 4 states × 3 directions × 2 thresholds × 2 etas × 2 modes = 96 cells. The output files have 96 unique keys matching this grid.

## Independent output consistency checks

I read the existing CSV and summary, then performed arithmetic on those saved values only:

| Check | Result |
|---|---:|
| Maximum new-gradient identity error | (5.5511\times10^{-17}) |
| Maximum fresh-Adam update identity error | (1.1102\times10^{-15}) |
| Maximum old raw-gradient difference at insertion | 0 |
| Birth-only full-slope minus birth-slope discrepancy | (1.3323\times10^{-15}) |
| Recomputed stored Taylor-residual identity discrepancy | 0 |
| Largest observed-minus-predicted fit slope error at eta (10^{-6}) | (2.3448\times10^{-5}) |
| Cells with active clipping | 48/96 |

The small-eta residual is reported, not silently treated as zero or used to choose a new eta. The last figure is consistent with all stress-threshold cells being clipped. Protocol and executed-script hashes match their current files.

Relative to no-bias SVD, the eight-step direction has a more negative first-order slope in all eight state × clip conditions, in either mode. At eta (10^{-6}), its actual same-batch CE is also lower in all eight conditions. At the inherited eta, it is lower in six of eight conditions. Structure CE favors it in only four of eight conditions. These are repeated conditions over **four previously exposed states**, not eight independent replications; the two clipping thresholds must not inflate a sample size.

Concrete finite-step reversal: Pendigits event 1, eta .01, clip 5. The eight-step direction has better first-order scores but its same-batch finite CE exceeds no-bias SVD by (6.7779561\times10^{-5}) in birth-only mode and (8.1832219\times10^{-5}) in full-Adam mode. This directly prevents converting the local score into a finite-step ranking guarantee. No statistical significance or held-out claim follows from these observations.

The finite-step experiment is (k=1). It does not establish that an independently selected collection of these directions improves the actual 4/8-neuron menu: shared clipping, joint matrix constraints, and later updates can interact.

## Additional primary attribution: the direction iteration is classical

The map (d\leftarrow A^T\operatorname{sign}(Ad)/\|A^T\operatorname{sign}(Ad)\|_2) is the rank-one PCA-L1 iteration of Nojun Kwak, *Principal Component Analysis Based on L1-Norm Maximization* (TPAMI 2008), with its data matrix (X=A^T). I inspected the author-uploaded full May 2008 draft, §III.A, Eq. (6), Algorithm PCA-L1 and Theorem 1 via [the primary manuscript](https://www.researchgate.net/publication/5234383_Principal_Component_Analysis_Based_on_L1-Norm_Maximization); the [publisher DOI](https://doi.org/10.1109/TPAMI.2008.114) was inaccessible through the browsing tool.

Eight fixed steps constitute a truncated established method. The code uses `np.sign(0)=0` and retains the previous direction if normalization is zero; the original convergence/local-maximum argument includes additional zero-projection handling. Do not transfer its full convergence claim to this truncated implementation. Its monotonic L1 history does not imply monotonicity or optimality of the epsilon- and clipping-dependent exact Adam score.

For other attribution, the inspected GradMax paper motivates squared gradients using ordinary GD and uses GD/SGD in the relevant training experiments. Adam's fresh-state sign-like update and L1 geometry are established in Kingma–Ba and Balles et al.; see the detailed source audit in `research/PRIOR_ART_OPTIMIZER_CONJUGACY.md`. The diagnostic is an application of those facts. The unrelated duplication control must credit μpscaling for exact Adam trajectory preservation.

## Independent symbolic check of the proposed finite-eta CE witness

This subsection checks the explicit construction supplied by the author in the task message; the forthcoming written proof is separately audited below when available. It does not execute any optimizer.

Let (q_1=(1,-1,0)^T/\sqrt2), (q_2=(1,1,-2)^T/\sqrt6), (X=[-6q_1,-3q_2]\in\mathbb R^{3\times2}), and labels (0,1,2). An old zero-input tanh neuron with output vector (mathbf1/\sqrt3), zero output bias and zero moments produces zero logits. Every old raw gradient is zero: residuals sum to zero across both samples and classes, and the outgoing vector is class-constant. Consequently a full-Adam first step leaves the old parameters fixed.

At uniform predictions (R=(\mathbf1\mathbf1^T/3-I)/3), so

\[
 A=[X,\mathbf1]^TR=
 \begin{bmatrix}2q_1^T\\q_2^T\\0\end{bmatrix}.
\]

The unique leading SVD direction up to sign is (d_0=q_1). At inherited scale one, its new gradient is ((2,0,0)^T). The competitor (d_*=(2q_1+q_2)/\sqrt5) has gradient ((4/\sqrt5,1/\sqrt5,0)^T). Their norms are 2 and (\sqrt{17/5}\), so clip 5 is inactive. Their L1 norms are 2 and (\sqrt5), respectively, while the squared L2 gradient norm is larger for SVD (4 versus 17/5). The new outgoing gradient is zero, so the outgoing direction stays fixed during this first step. Both choices of the SVD sign produce the same function after the corresponding Adam update, by tanh oddness.

Here is a complete independent remainder bound. For fixed unit outgoing (d), define mean CE (F_d(w)) at logits (d\tanh(x_i^Tw)). The softmax CE Hessian in logits has operator norm at most (1/2); its directional derivative along (d) has magnitude at most (\sqrt2). Also (|\tanh'|\le1), (|\tanh''|<1), and

\[
 \frac13X^TX=\operatorname{diag}(12,3).
\]

Thus the incoming-parameter Hessian has operator norm at most (12(1/2+\sqrt2)<24), globally for either direction. Bias remains zero in the first step. Adam gives (\|\Delta w_0\|\le\eta) and (\|\Delta w_*\|\le\sqrt2\eta). The two Taylor remainders together are therefore at most (36\eta^2). For nonnegative (u), (u^2/(u+\epsilon)\ge u-\epsilon), and the SVD contribution is at most 2. Hence

\[
 F_{d_0}(\Delta w_0)-F_{d_*}(\Delta w_*)
 \ge \eta(\sqrt5-2-2\epsilon)-36\eta^2.
\]

For eta .003 and epsilon (10^{-8}), the right side exceeds **0.0003842**, so the proposed strict (>0.000384) gap is valid. This proves an actual one-step CE counterexample, not just different surrogate rankings. The proof includes finite nonzero epsilon, inactive clipping, the exact fresh bias corrections, and all old gradients.

The witness uses a deliberately specified admissible initialized state and signed synthetic features. It is not claimed drawn from the project's random seed, reached by its earlier fixed-data history, or contained in either normalized UCI dataset. It refutes universal optimality of the SVD proposal under one-step Adam. It does not establish statistical frequency, usefulness on inherited states, later-refit superiority, or necessity of adding a neuron.

### Final written-proof resolution

After the independent derivation above, I read `research/BIRTH_STEP_GEOMETRY.md` in full (SHA-256 `f9a6f39c586259681092b7ec18ac80eda61c149e29a01cc2b5b16b9e65ac90d3`). Claims R04-B1, B2 and B3 are valid as scoped. B1 retains finite epsilon and explicit clipping conventions. B2's global Hessian bound follows from the class-range variance bound and the exact tanh second-derivative maximum. B3 correctly has augmented input moment 16, class ranges (\sqrt2\) and (2\sqrt{2/5}\), and Hessian bounds strictly below 26 and 23. With update squared norms at most 1 and 2, these yield the stated combined (36\eta^2) remainder and strict CE gap (>0.000384) at eta .003. My tighter path-specific bound above uses that the bias displacement is zero; it does not conflict with the author's augmented-space bound.

The written proof expressly limits full-Adam equivalence to the synthetic state with zero old updates and denies stored-history reachability or a default-block performance conclusion. No mathematical correction is required for these three claims. This is a paper/algebra audit, not a Lean verification or independent numerical training run.

## Reproducibility fingerprints

| File | SHA-256 |
|---|---|
| Protocol | `df9ab979aa3606676a91d9c75d20ac4bd811dd4add51d9e462f5417e424f8d7e` |
| Executed birth script | `fd353ca4a95f21f8635621f00785130ac36b7305a50f012c996eff25df9f6954` |
| Existing summary | `d4e9635693407bf0462607d61478766648b863adace083dbbdd31d16e0155d80` |
| Existing CSV | `b47567c364d756165d13e3077e634f8e0b4235d33778b79a47775a25c491254f` |
| Cost addendum | `8075474db16f4e01d4f464a5d25deb7cc36552b502cdf59f129c67bb3f8d4eea` |
| Written birth proof | `f9a6f39c586259681092b7ec18ac80eda61c149e29a01cc2b5b16b9e65ac90d3` |

These fingerprint the inspected original run. The cost supplement is explicitly separate. The review's own hash is returned separately rather than embedded self-referentially.
