# Independent DG mathematical and paper review

Recommendation: accept the mathematical argument for conventional-paper inclusion with the exact domain and limits retained in `dg_paper.tex`. No mathematical blocker was found. This recommendation is a source and mathematical review; it does not grant machine-checked proof credit. No canonical file was edited by this reviewer.

## Integration instructions

The draft contains three independent insertion blocks; do not input the entire file at one location.

- `DG_MAIN_BEGIN` through `DG_MAIN_END`: insert immediately before the existing subsection **Initial function preservation and optimizer trajectory preservation** in the section **Structural recourse and optimizer-dependent deletion** (original line 244). This follows the finite-continuation discussion and keeps this supplied-state example apart from empirical outcomes.
- `DG_APPENDIX_BEGIN` through `DG_APPENDIX_END`: insert after the last optimizer-geometry appendix paragraph, immediately before the final `\clearpage` and `\begin{thebibliography}{999}` (original lines 9461–9462). It is a new appendix section next to the optimizer results.
- `DG_BIB_BEGIN` through `DG_BIB_END`: insert inside the existing bibliography. New keys are `dg-kunin`, `dg-ye`, and `dg-renda`. The draft reuses existing `core-adam`; no duplicate Adam entry is needed.

The inspected canonical base is `formal_verification_20261011/manuscript/unified_research_paper.tex`, 520853 bytes, 9762 lines, SHA-256 `5695176d8643b364da7dad881883e7ab17cf26a64b1dcd9165877c8bc4d3c8f4`. Existing anchors `app:contracts`, `sec:optimizer-controls`, and `app:optimizer-controls` were read. All new labels use the `dg` or `deletion-translation` namespaces. The main text retains existing notation `R_U`, `T_K`, and `D_j`; the appendix explicitly defines the same losses using an arbitrary evaluation set `E`.

## Independent mathematical findings

1. **DG1 is sound under the stated exact-real, independent-array domain.** Equality of present loss alone would be insufficient. The decisive extra calculation is `(P-Y) 1 = 0`, which removes the added term in hidden backpropagation. All four gradient blocks are therefore identical. The complete clipping norm and multiplier agree, including zero gradients and active clipping. Equal inherited moments and ages imply equal ordinary Adam increments. The proof requires neither zero inherited moments nor a zero-sum Adam update. It is an equivariance between two trajectories, not conservation of a class-common component within one trajectory.
2. **Finite-step existence and the integer boundary are explicit.** Nonnegative second moments, positive updated bias corrections, positive epsilon, and the positive clipping floor justify every division. Arbitrary finite real inputs and states remain finite over every finite natural-age horizon. The implementation-domain bridge is restricted by `initial_step + K <= 2^63 - 1`, with initial ages at most the step. This is not a floating-point refinement or overflow claim.
3. **DG2 uses the correct physical and comparison operations.** Deletion slices parameters, moments, ages, IDs, and birth fields with the same keep set, preserves output-bias state and global/next-ID counters, and preserves stable-ID alignment. Every deleted branch starts afresh from the original selected state. The reference is the common fully continued original model. Consequently each corresponding per-example loss and the complete vectors of fixed-ID immediate and recovered differences agree under translation. The conclusion never compares different IDs or immediate versus recovered endpoints. The specified 3102-row, batch-128, two-epoch contract has 50 updates; equal update counts do not assert equal arithmetic work across widths.
4. **DG3's strict witness checks algebraically.** The eight original coefficients sum to 21. With `t = tanh(1) > 0`, deleting IDs 0 and 1 gives coefficients 20 and 19. The loss `log(1+exp(-2u)+4exp(-u))` has strictly negative derivative, giving `I1 > I0 > 0`. Squared norms change exactly from `(2,8,18,...,18)` to `(26,8,18,...,18)`, so both selectors have strict minima. The supplied zero-state arrays, distinct IDs, next-ID counter, width, and event-clock eligibility are consistent. The witness remains conditional on admission; its event clock and zero update counter do not constitute a reachable controller history. Every hidden activation and centered contribution is nonzero, but the features are not claimed independent or necessary.
5. **DG4 is an algebraic invariant only.** The centered row is orthogonal to the all-ones vector, proving the norm decomposition. The draft does not turn that identity into a utility estimator or a recommended controller.

The draft preserves all material exclusions: no recovered ordering, sign, numerical size, threshold crossing, fixed-seed reachability, floating-point equality, cached-tolerance equivalence, whole-controller equivariance, or superiority claim. It does not infer coupling after the norm selector chooses different IDs. It also distinguishes this unchanged-width ordinary-Adam translation from modified-optimizer duplication and from the earlier example that changes first moments to change recovery.

## Primary literature actually inspected

- [Kunin et al., Neural Mechanics, ICLR 2021](https://arxiv.org/html/2012.04728), section 3's translation symmetry and gradient constraint, plus the opening of section 4. The draft attributes the established softmax translation symmetry and proves the complete state/deletion argument itself. It does not attribute ordinary-Adam state commutation to a gradient-flow conservation theorem.
- [Ye et al., ICLR 2018](https://arxiv.org/pdf/1802.00124), section 3, including deep-linear reparameterization and the discussion of norm interpretation. The draft makes only the narrow background statement that reparameterization limits magnitude interpretation. It does not transfer the paper's architecture-specific conclusions or pruning method to this tanh model.
- [Kingma and Ba, Adam](https://arxiv.org/pdf/1412.6980), Algorithm 1 and its moment/bias-correction equations. The draft explicitly treats local ages, clipping, and fixed constants as the present continuation's specifications.
- [Renda, Frankle, and Carbin, ICLR 2020](https://arxiv.org/html/2003.02389), section 2.3's definitions of fine-tuning and rewinding. The only related claim in the draft is that these are different continuation procedures. No empirical ranking or pruning advantage is borrowed.

Dinh et al. is not cited and no changed claim depends on it. No novelty or priority assertion is made. Bibliographic author lists, titles, and venues were also checked against the primary arXiv records.

## Source identity and review scope

| Source | SHA-256 |
|---|---|
| `theory_line_20261011/round4/deletion_gauge/PROOF_NOTE.md` | `cdb695cc306bc89e3ddcf26789727ee7538e8ec0211488ef1c607cb36dd14b86` |
| `theory_line_20261011/round4/deletion_gauge/SOURCE_INTERFACE.md` | `42e27b49ec0f20c3911e6f9cac814fb6807dfd3f0ad29a969d4e472aacf8d8e3` |
| `theory_line_20261011/round4/deletion_gauge/source/numerics.py` | `1842400e32cb01fd341d08b8682bd57125fb148bd34c6df101b672f032c12512` |
| `theory_line_20261011/round4/deletion_gauge/source/engine.py` | `660c1338de620185c0b56c47dffe844aee3c0be44492261e4b5125bccf000b61` |
| `research/continuous_20261012/reviews/DELETE_GAUGE_COORDINATOR_DECISION_ZH.md` | `14ce76122552d5aa3d2b6f79c25ea9d75834a7d70b1e19edb776369fa0162b07` |
| `research/continuous_20261012/reviews/DELETE_GAUGE_INDEPENDENT_INTAKE.md` | `2615e90271aa1cfdd8e6beceb46b3d4057ce38693b2a3220bfdd065f7602bcd2` |
| `research/continuous_20261012/reviews/DELETE_GAUGE_PRIMARY_LITERATURE.md` | `f8757f14c4e4eca4fce7fb497e63ea1e9380dbf45e842b06b8c3b9c18b489ace` |
| `research/continuous_20261012/messages/coordinator/R04-F09-INTEGRATE-B3-DG01.sent_prompt.txt` | `39db7016d630c2a6fd399f5248d10070fc84fb6975ac30a884a789c20c53a47b` |

Direct source inspection covered `numerics.py` validation 76–110, deletion 242–266, forward/loss/gradients/Adam/training 282–422, and `engine.py` eligibility/selection 189–224 and endpoint construction 451–488. The full proof note and interface were read. The independent-array bridge is essential because the source validator does not establish absence of aliases.

No compiler, checker, training, experiment, or manuscript build was run. No canonical edits were made. The ledger `DG_COMMAND_LEDGER.jsonl` records source-helper monotonic wall time and the one-process execution scope; the final metadata receipt reports the measured total. All writes are inside this review directory. One textual patch attempt failed its context match and made no edits; the intended narrow insertion was then applied successfully. It was an editor operation, not execution of research code.
