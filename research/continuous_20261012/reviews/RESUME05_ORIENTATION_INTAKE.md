# RESUME05 orientation intake

Review ID: `RESUME05-ORIENTATION-INTAKE`. Reviewer: coordinator child `/root/resume05_orientation_intake`. Review date: 2026-10-17 UTC. **PASS for the stated exact-real first-step coefficient results and the explicitly conditional finite-CE corollary. No blocking mathematical correction found.** This is independent manual source review, not kernel verification or numerical replication.

The frozen package is a useful elementary extension of accepted O1/O2/O3: an exact optimum for one witness, a realizable obstruction to a universal rule, and a standard finite-grid approximation bound. It establishes no new general optimization algorithm or autonomous-growth advantage. OP1–OP4 are candidate source statements for later sole-owner treatment; this intake adds zero formal proof credit and authorizes no experiment or controller adoption. Both global acceptance gates remain `not_met`.

## Authority, scope and exact evidence

Read the current AUTHORIZATION, CONTROL, collaboration protocol and RESUME05, then checked the live STOP override at intake, metadata verification and immediately before publication. CONTROL was active, STOP absent. RESUME05's restored coordination is recorded evidence; this reviewer did not message the original theory, experiment or formal chats. The sole canonical owner remains independently busy on F11/DG1 and was not interrupted. No child or new chat was created.

The scientific source is `theory_line_20261011/round4/orientation_opt_v1/`:

| Binding | Independently checked SHA-256 |
|---|---|
| MANIFEST_v1.json | `257d814b09e72559b06a6ed5c9ce227d90d8c64df729998dcb3848b721af2331` |
| Shared handoff | `9e88fd43f0da5bd20191ac09c4cd59fa6f25160174ca55f54c6d2cef4c6c08b9` |
| NOTE.md | `a4845f52c0719bc8767a8c62d6b00d616b27096cc56464817802916881bd46e5` |
| SOURCE_INTERFACE.md | `cf7b5a11b647ef72d5a6d2d910297207db994254caf09421018e7b878256e90a` |
| CLAIM_DISPOSITION.json | `770a87bebb3b970374742350b641eb9ec56b6638c0c3f67917c02382588d7f35` |
| SOURCE_BINDINGS.json | `b0ab6a8247609f99fd8375f18d8a0cff40de766819097f84ba81eded5e82bf2c` |
| INDEPENDENT_REVIEW.md | `85e9be9ab3d681521992dbe8db81b59585a911bbe5b74d97f70fca3d73a60904` |
| RESOURCE_LEDGER.json | `d412b3003bcf1ea8c50ccd6be45a096d398038d4fcdf3513db1cfd9d4dfc3393` |

All **22 manifest members, 221,385 bound bytes** match their recorded byte sizes and hashes; none is a symlink. The complete directory contains **23 files, 225,786 bytes**, with the manifest as its sole unbound member and no unlisted files. All **12 SOURCE_BINDINGS original/copy pairs** match both size and hash. The four final scientific hashes in the earlier independent review agree exactly with the actual files and manifest. The review is explicitly a root-transcribed child report, not an externally signed attestation; this intake checks its bindings and independently challenges its mathematical content rather than treating its PASS as evidence by itself.

Read NOTE, SOURCE_INTERFACE, CLAIM_DISPOSITION, ledger, intake/result/control-at-freeze records, the actual frozen gradient/Adam/grow/proposal source regions, the prior orientation assessment and formalization delta, inherited prior-art prose, and selected actual F10 Lean statements and proofs for gradient/score identities, complete-step loss reduction and remainder. Full source files were byte-checked; unrelated source routines and the complete Lean dependency closure were not independently audited. No compiler, proof checker, source program, diagnostic or model was run.

`reviews/F10_COORDINATOR_ACCEPTANCE.json` matches its frozen copy (`b5f4465312de2cb2ae6d71aa2bee1016290964d286333994b21625d1144d0999`). Its accepted baseline is 233 source records, 34 complete originals, one checked refutation and 198 unfinished. These are inherited F10 counts, not a new claim about concurrent F11's final state. Historical “kernel pending” labels in the earlier orientation delta do not revoke the later coordinator acceptance of O3.

## Independent mathematical checks

### 1. Exact O3 coefficient optimum and equality cases

For positive finite tau, with t = sqrt(u), differentiating `phi_tau(u) = u/(sqrt(u)+tau)` gives

`phi'_tau(u) = (t+2 tau)/(2(t+tau)^2)` and `phi''_tau(u) = -(t+3 tau)/(4 t (t+tau)^3)` for u > 0.

The second derivative is strictly negative; the finite right derivative at zero is 1/tau. This extends strict concavity to the closed nonnegative half-line. At tau = 0 the defined score limit is sqrt(u), also strictly concave. Thus a row of norm r has score at most `r^2/(r/sqrt(2)+tau)`, with equality for nonzero rows exactly when its two squared coordinates are equal. Zero rows contribute zero, including at the score limit. No epsilon-zero Adam execution is implied.

For O3's rows `(2,0),(0,1),(0,0)`, both positive row bounds are attained simultaneously exactly when `|cos(theta)| = |sin(theta)|`. Therefore the complete argmax is `theta = pi/4 + k pi/2`, and the maximum is

`4/(sqrt(2)+tau) + 1/(1/sqrt(2)+tau)`.

This remains strict against all other angles for each finite tau >= 0; no uniqueness claim at an infinite-tau limiting objective is made. The quarter-turn symmetry is a signed column permutation. Any reflection in O(2) is a rotation followed by a column sign change, so optimizing rotations suffices for the score. For general nonzero G, simultaneous equality in every row bound is possible precisely when all nonzero rows lie in the union of two perpendicular lines. A single occupied line is allowed; its perpendicular complement need not contain a row. If G = 0, every angle is optimal. These checks establish OP1 without assuming the desired optimizing angle.

### 2. Strict all-finite-tau counterexample, SVD and actual residual realization

For `G_c = [(2,1);(-2,1);(0,0)]`, right multiplication by the stated 45-degree rotation gives `[(3,-1);(-1,3);(0,0)]/sqrt(2)`. Each original nonzero row has squared coordinates (4,1), versus (9/2,1/2) after rotation. With `h(t) = phi_tau(t)+phi_tau(5-t)`, strict concavity implies `h'(t) < 0` on (5/2,5), including the square-root limit. In particular `h(4)>h(9/2)`, yielding

`8/(2+tau)+2/(1+tau) > 9/(3/sqrt(2)+tau)+1/(1/sqrt(2)+tau)`.

At tau = 0 the values are 6 and 4 sqrt(2). Thus a universal 45-degree coefficient improvement/global-optimum rule is false for every finite tau >= 0. This does not establish that the original angle globally optimizes this counterexample for positive tau.

The stated three-class construction is consistent with the actual tanh/softmax source. The class directions q1,q2 are orthonormal and perpendicular to the all-ones vector. At zero logits and one example per class, `R = 11^T/3 - I` and R acts as minus the identity on their span. Consequently the two input columns `-3(2q1+q2)` and `-3(-2q1+q2)` give the stated feature rows of M, and the augmented bias row is zero. With s = 1 and D = [q1,q2], this is exactly G_c.

The initialized old hidden activation is zero, its outgoing row is class-constant, and the mean residual vanishes. Hence all old gradients vanish; fresh zero moments make all actual old parameter updates zero. The outgoing row norm is one, so the source clipped mean-norm scale is exactly one. The full newborn squared gradient norm is 10 and all other gradient blocks are zero; sqrt(10) < 5 makes clipping inactive. The source's actual effective tau is therefore 1e-8. The algebraic reversal holds for all finite tau; the single constructed fixed-source initialization instantiates it at this actual tau, not at every tau simultaneously.

For the feature-only source SVD matrix `A = R^T X/3`, `A A^T = 8 q1 q1^T + 2 q2 q2^T`. The two positive singular values sqrt(8), sqrt(2) are distinct, so q1,q2 are the source directions up to signs; the starting basis is not chosen from a degenerate singular space. Sign changes or exchanging the columns leave the same original squared pairs and permute/sign the rotated pairs. The example therefore survives those SVD conventions. Its two active rows and two columns are minimal for rank two; the report appropriately does not assert globally minimal model/sample dimensions or specified-seed reachability. The two feature columns each have squared norm 45, so `A_X = (45+45)/3 + 1 = 31`. No scientific scalar script was used for these checks.

### 3. Gradient, clipping and storage correspondence

The frozen sources normalize R by batch size exactly once in the gradients. Their hidden incoming gradient includes both weights and hidden biases, whereas proposal SVD uses features only. The birth routine appends zero incoming parameters and zero newborn moments/ages, uses the supplied outgoing rows unchanged, and retains inherited state. It rotates a two-row outgoing block as Q-transpose times that block, consistent with the mathematical column convention.

The complete clipping norm sums all four gradient blocks. Orthogonal right multiplication preserves the newborn Frobenius norm; the old raw gradient and zero newborn outgoing gradient agree. Therefore alpha is common, including active clipping, and the normalized first newborn update is `-eta GQ/(|GQ|+epsilon/alpha)` entrywise. There is no missing alpha factor. The source uses local ages incremented before ordinary Adam bias correction. Independent storage and valid ID/age/step headroom are explicit premises; exact-real algebra is not a float64 execution certificate.

The common first old update permits full first-derivative comparison via inherited O1. It does not justify treating the old logits as fixed at a nonzero step. The source numerical primitives accept the three-class/two-birth state at primitive level (`k <= min(c,d)` here), but that is not admission into the frozen six-class experiment or its 4/5-birth menu.

### 4. Angular grid and conditional finite-CE bound

The scalar score `f_tau(x) = x^2/(|x|+tau)` is 1-Lipschitz: away from zero its derivative magnitude is `1 - tau^2/(|x|+tau)^2 <= 1`, at zero it is differentiable for positive tau, and the tau-zero score is absolute value. A rotating row's Euclidean angular speed is its fixed norm r, and its L1 speed is at most sqrt(2) r. Summing gives `L_G = sqrt(2) sum_a ||G_a||_2`, with no extra factor from the two coordinates.

For a positive integer m, quarter-turn periodicity and continuity give a global maximizer on a circle of length pi/2. Its nearest fixed grid point `j pi/(2m)`, j = 0,...,m-1, is at circular distance at most pi/(4m). Exact maximization over that grid therefore loses at most

`delta_m = pi sqrt(2) sum_a ||G_a||_2 /(4m)`.

The original angle is in the grid, so the coefficient cannot be worse than the original basis, although ties and no improvement are possible. For O3, even m includes the exact optimum. For G = 0 the bound and score are zero. This proof is a standard Lipschitz covering argument, not a new optimizer or a numerical-error bound.

For **eta >= 0 and positive source tau**, O2's domain gives `L_Q_after = L_initial - eta F_Q + e_Q` and `|e_Q| <= H eta^2 S_Q/2`. Applying the bound separately to two orientations yields the pairwise threshold in NOTE equation (8). If q is the number of nonzero rows of G, rotation preserves that count and each normalized entry has magnitude at most one; hence `S_Q <= 2q`. Grid selection consequently satisfies

`L_grid_after - min_theta L_theta_after <= eta delta_m + 2 q H eta^2`.

The nonnegative learning rate and positive-epsilon O2 domain are necessary explicit premises in future formal statements. Tau = 0 is only the OP1–OP3 score extension; the current sources do not grant an epsilon-zero optimizer corollary. The old logits and newborn outgoing block must be fixed for O2, or the actual old update must be zero so that this is the full step. Equal nonzero old updates are insufficient: they change the point and old logits around which the fitting loss was differentiated. The package states this restriction correctly.

The accepted O3 two-angle CE gap at rate .003 remains inherited evidence. Neither the global coefficient optimum nor the grid bound proves a global finite-rate CE optimum, because the remainder persists as the coefficient gap to nearby angles tends to zero. The counterexample's coefficient reversal and A_X = 31 do not certify a reversal at .003. No such stronger inference is made in the reviewed scientific files or handoff.

## Information, cost, novelty and integration disposition

The exact scheduled fitting minibatch must determine G, the full old gradient and alpha. D can be proposed from a different, larger fitting population; silently substituting that proposal matrix for the actual update matrix would optimize a different objective. The displayed evaluation-batch derivative correctly pairs the evaluation gradient with the fitting-derived update instead of replacing it by F. Evaluation/gate/holdout access is therefore not free fitting information.

After G and alpha exist, O(mp) score work and O(C) outgoing rotation are appropriate. The illustrative 16 scalar operations per row/angle and 6C rotation arithmetic are consistent with the stated counting convention. This convention excludes trigonometric generation, comparisons, norm/certificate work, allocations, state copies and any missing forward/backward/SVD work, which the note explicitly requires charging. It is neither measured wall time nor enrollment in the existing formal cost contract. Source random QR work remains present unless a separately reviewed implementation changes it. Fixed span/width does not make orientation discovery free or preserve an existing experiment protocol.

No new literature search was warranted because this package explicitly claims an elementary specialization and obstruction rather than novelty. I read the frozen prior-art discussion; I did **not** independently reopen the primary papers or authenticate the worker's reported new literature reads. The nearest-literature assertions are therefore inherited, and this intake grants no independent novelty clearance. The derivative/concavity, symmetry and covering arguments stand on the displayed elementary mathematics.

For future sole-owner integration, retain these scoped candidates:

1. **OP1:** finite tau >= 0 continuous score; exact O3 argmax modulo pi/2, plus the general row-bound equality criterion and separate G = 0 case. No finite-CE optimum.
2. **OP2:** explicit rank-two matrix and strict all-finite-tau 0-versus-45 score reversal; actual exact-real residual/SVD/scale/clipping realization at source tau = 1e-8. No actual-rate CE reversal or occurrence claim.
3. **OP3:** finite real p-by-2 G, positive integer m, exact fixed-grid scoring/tie rule, additive coefficient bound and baseline inclusion. Elementary corollary, no float64 certificate.
4. **OP4:** O2 assumptions, positive tau, eta >= 0, same fitting batch and fixed-old/zero-old-update domain; the displayed pairwise threshold and finite-CE grid regret. No moving-old, later-refit or global finite-rate conclusion.

These labels are proposed source entries, not four new completed original proofs or canonical registrations. The sole formal owner can deduplicate/group them after its active DG1 work. Do not interrupt that work or expand the manuscript on novelty grounds. The package is eligible for that later scoped integration decision; it is not an execution lease or a completed research gate.

## Resource and retention audit

The task ledger's aggregate charge recomputes exactly as `2 * (341.1713001728058 + 60 + 90) = 982.3426003456116` seconds, below its 1,800-second envelope. The two agents are conservatively charged the same entire interval plus reserves. This is an analysis envelope, not CPU/FLOP measurement. Package/status/handoff filesystem publication times are within the stated 90-second tail; this is consistency evidence, not independent observation of every worker action. The ledger reports zero scientific scalar scripts, no target/NumPy imports, and zero model/data/training/test/compiler calls. The source and directory inventory are consistent with that report; this intake does not claim to reconstruct hidden runtime history.

All 19 prior cumulative ledger entries in STATUS_AT_START are structurally unchanged in the current theory status; the only added key is R04-T-ORIENTATION-OPT01. No prior budget reset was detected. Conservatively counting the entire current theory status (60,028 bytes), handoff (2,100 bytes) and package (225,786 bytes) gives 287,914 retained bytes, well below 20 MiB. This intentionally counts the whole existing status rather than only its newly added bytes.

This intake used source text, JSON metadata, file enumeration and SHA-256 only. The two timed read-only stdlib metadata helpers before publication took approximately 0.013265 seconds combined; other brief shell reads, startup and report serialization are covered by a conservative 30-second helper allowance within the assigned 60-second cap, not asserted to be zero. Python helpers are single-threaded. One batch overlapped two lightweight shell text reads; no numerical or scientific computation ran. There were no scientific scalar scripts, tests, target/NumPy imports, model/data payload reads, training, compiler runs or persistent processes. Some broad text/metadata output was truncated and followed by focused inspection; no scientific attempt failed or was suppressed. Manual reasoning and orchestration time are not represented as helper CPU time.

Writes are limited to this Markdown file and `RESUME05_ORIENTATION_INTAKE.json`, together below 60 KiB. No original owner file, source, manuscript, registry, CONTROL or status was edited. The existing package stays immutable. **Decision: PASS, narrowly scoped; research = not_met; full_formal_coverage = not_met.**
