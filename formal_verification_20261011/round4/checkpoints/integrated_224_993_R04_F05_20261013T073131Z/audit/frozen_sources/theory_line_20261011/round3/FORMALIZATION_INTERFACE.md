# Round 3 formalization interface

Date: 2026-10-11. This file supplies mathematical declarations and a stable proof-source snapshot to the separate formal-verification conversation. **The results are proved on paper, not Lean-verified.** No file under `formal_verification_20261011/` is modified. Historical manuscripts, proofs, and hash locks remain unchanged.

The central source is `research/COUPLED_PROOF.md` in this directory. IDs R3-C0 through R3-C5 are stable. Exact hypotheses are part of each result: an unverified future-gradient or future-curvature assumption must not be discharged by an observed prefix estimate or by a successful numerical test.

## 1. Common finite-dimensional definitions

All theorem arithmetic is over the reals. All index sets and sums below are finite. Minibatches and gate data are fixed; no independence or population claim is made.

- `Clip_G(g) = g * min(1,G/||g||_2)` for nonzero g, and zero otherwise, with G>0.
- Candidate network: `Z_theta(X)=tanh(XW+1 b^T)V+1 c^T`, with W of shape D by H, hidden bias b of length H, V of shape H by C, output bias c of length C. Tanh acts coordinatewise. H is fixed during the remaining refit of a given candidate; candidates may have different H.
- Gate rows: `(x_i,y_i)`, with i=1,...,N and y_i in {1,...,C}. `CE(z,y)=log(sum_k exp(z_k))-z_y = log(1+sum_{k!=y}exp(z_k-z_y))`.
- Final continuation losses `l_0 in R^N` are observed after the already-paid full continuation. Candidate j has actual final losses `l_j`, paired gain `g_j=l_0-l_j`, fixed integer width H_j, and score `Q_j=mean(l_j)+lambda_width H_j`. The implemented value is `lambda_width=.001`.
- For N>=2, `P=I-11^T/N` and `SE(g)=||P g||_2/sqrt(N(N-1))`. This equals the implementation's sample standard deviation with denominator N-1, divided by sqrt(N).
- Continuation is always eligible. Growth is eligible iff `mean(g_j)-alpha SE(g_j)>gamma`, with alpha=.5 and gamma=.002. Deletion is eligible iff `mean(l_j-l_0)<=tau`, with tau=.002.
- Local regret is `Q_selected - min{Q_j: j is eligible after the complete original refit}`. The set includes continuation and is nonempty. This is a same-checkpoint, same-menu, same-stream quantity, not eventual policy or test regret.

Available paid information: complete candidate midpoint states `(theta,m,v,age)`, common remaining batch schedule, executed continuation and its saved clipped gradients/losses. A coordinate map retaining shared persistent neuron IDs and zero-filling new units maps continuation gradients to a candidate. This map is a projection/zero-extension for the implemented separate growth/deletion operations and has operator norm at most one.

## 2. Claim register and exact statements

### R3-C0 — Common-shift invariance

**Status:** unconditional finite-array identity, proved on paper. No empirical assumption.

**Inputs:** arbitrary midpoint candidate loss vectors `l_j,mid`, continuation vectors `l_0,mid` and `l_0,end`, and fixed widths. Define

    lhat_j,end = l_j,mid + (l_0,end - l_0,mid).

**Conclusion:** every estimated endpoint score equals its midpoint score plus the same scalar `mean(l_0,end-l_0,mid)`. Candidate score ranking, including ties, is unchanged. Also

    l_0,end - lhat_j,end = l_0,mid - l_j,mid,

so the entire paired-gain vector, its mean/SE, and growth/deletion eligibility remain those at the midpoint.

**Dependencies:** vector addition and mean linearity. The statement concerns this particular common-shift predictor; it does not assert that completed continuation can never provide useful information in another construction.

### R3-C1 — Coupled finite-Adam perturbation

**Status:** conditional theorem, proved on paper. Its residual hypothesis is not an established property of the trained learner.

For one coordinate, let two trajectories start with exactly the same real `theta_0,m_0,v_0` with v_0>=0 and integer local age A>=0. Let K>=1, 0<beta1,beta2<1, epsilon_adam>0, and finite positive learning rates eta_t. Let actual and surrogate gradient streams be g_t and gtilde_t, t=1,...,K. Both obey

    m_t=beta1*m_(t-1)+(1-beta1)*g_t,
    v_t=beta2*v_(t-1)+(1-beta2)*g_t^2,
    D_t=sqrt(v_t/(1-beta2^(A+t)))+epsilon_adam,
    theta_t=theta_(t-1)-eta_t*m_t/[(1-beta1^(A+t))*D_t],

and analogous tilded recurrences with the same age. The deployed constants are beta1=.9, beta2=.999, epsilon_adam=1e-8. No condition `beta1^2<beta2` is needed for this theorem.

**Hypothesis A:** given finite rho_t>=0, `|g_t-gtilde_t|<=rho_t` for every t. Define

    M_t=(1-beta1) sum_(s=1)^t beta1^(t-s) rho_s,
    B_t=sqrt((1-beta2) sum_(s=1)^t beta2^(t-s) rho_s^2),
    b_t=B_t/sqrt(1-beta2^(A+t)),
    Dtilde_t=sqrt(vtilde_t/(1-beta2^(A+t)))+epsilon_adam,
    d_t=max(sqrt(beta2^t*v_0/(1-beta2^(A+t)))+epsilon_adam,
            Dtilde_t-b_t).

**Conclusion:** d_t>0, `|m_t-mtilde_t|<=M_t`, `|sqrt(v_t)-sqrt(vtilde_t)|<=B_t`, `D_t>=d_t`, and

    |theta_K-thetatilde_K| <=
      sum_(t=1)^K eta_t/(1-beta1^(A+t)) *
        [M_t/d_t + |mtilde_t|*b_t/(d_t*Dtilde_t)].

Apply this separately to each coordinate using that candidate coordinate's actual midpoint age. Candidate/surrogate initial equality is essential; continuation/candidate initial equality is not assumed.

**Dependencies:** solution of the first-moment linear recurrence; second-moment weighted-history vector identity; Euclidean reverse triangle inequality; triangle inequality; positivity of Adam denominators; telescoping parameter updates. No network gradient smoothness or frozen-feature hypothesis is used.

**Surrogate instantiation:** let h_t be mapped, clipped continuation gradients. Pay for the actual clipped candidate gradient g_1 at its midpoint on remaining batch one. Let a=g_1-h_1 and `gtilde_t=Clip_G(h_t+a)`. In real arithmetic gtilde_1=g_1, so rho_1=0 and the first updates agree. For t>=2, `rho_(t,r)=G+|gtilde_(t,r)|` is a valid universal coordinate envelope because every actual clipped coordinate has magnitude at most G. An implementation should use the saved g_1 explicitly for its first update to avoid subtraction/addition/re-clipping roundoff; that numerical detail does not change the real-arithmetic theorem.

**Unproved operational choices:** smaller future residual bounds inferred only from the first defect. Taking rho from realized future residuals satisfies the mathematical hypothesis retrospectively but requires executing the candidate; it is an oracle diagnostic, not an unexecuted-refit certificate.

### R3-C2 — Nonlinear endpoint CE enclosure

**Status:** conditional theorem, proved on paper. It is valid for any endpoint parameter-error bounds, including those from R3-C1.

**Inputs/hypotheses:** a true and surrogate tanh network with the same dimensions, finite parameters, and nonnegative coordinate bounds

    |W-Wtilde|<=E_W, |b-btilde|<=E_b,
    |V-Vtilde|<=E_V, |c-ctilde|<=E_c.

For each gate row define

    atilde_ij=(x_i Wtilde+btilde)_j,
    Htilde_ij=tanh(atilde_ij),
    q_ij=sum_d |x_id| E_W,dj + E_b,j,
    eH_ij=min(q_ij,2),
    hmax_ij=min(1,|Htilde_ij|+eH_ij).

For each incorrect class k!=y_i define

    R_ik=sum_j [eH_ij*|Vtilde_jk-Vtilde_j,y_i|
               +hmax_ij*(E_V,jk+E_V,j,y_i)]
         +E_c,k+E_c,y_i,
    ztilde_i=Htilde_i Vtilde+ctilde,
    L_i=log(1+sum_(k!=y_i) exp(ztilde_ik-ztilde_i,y_i-R_ik)),
    U_i=log(1+sum_(k!=y_i) exp(ztilde_ik-ztilde_i,y_i+R_ik)).

**Conclusion:** actual endpoint `CE(Z_theta(x_i),y_i)` belongs to [L_i,U_i] for every i. All hidden-feature changes are included.

**Dependencies:** triangle inequality; tanh 1-Lipschitz property and range [-1,1]; product-difference decomposition; monotonicity of exp, finite sums, and log. R3-C1 is one way to supply the E arrays, not an intrinsic requirement of this lemma.

**Implementation corollary R3-C2a (same proof, not a change to the hashed source):** the root diagnostic uses the tighter exact tanh endpoints

    Hlo_ij=tanh(atilde_ij-q_ij), Hhi_ij=tanh(atilde_ij+q_ij),
    eH_ij=max(|Hlo_ij-Htilde_ij|,|Hhi_ij-Htilde_ij|),
    hmax_ij=max(|Hlo_ij|,|Hhi_ij|).

These may replace the looser eH/hmax formulas above. Proof: the preactivation bound and tanh monotonicity place the true hidden value in [Hlo,Hhi]; absolute distance to Htilde and absolute value attain their maxima at interval endpoints. The same contrast decomposition then gives exactly the same conclusion. R3-C2a is a paper-proved corollary for matching implementation, not a claim of interval-arithmetic certification in floating point.

### R3-C3 — Sharp discrete paired-loss secant remainder

**Status:** conditional theorem with a sharp coefficient, proved on paper. The future-curvature condition is unproved for the learner.

**Inputs:** integers T>=h>=1 and K>=1, finite real sequences d_(t,i) for times t=T-h,...,T+K, and C_i>=0. Interpret d_(t,i) as candidate CE minus continuation CE on a fixed gate row at matching update counts; the mathematical result does not depend on that interpretation. Define

    v_i=(d_(T,i)-d_(T-h,i))/h,
    dhat_i=d_(T,i)+K*v_i.

**Hypothesis B:** for every i and s=T-h+1,...,T+K-1,

    |d_(s+1,i)-2*d_(s,i)+d_(s-1,i)|<=C_i.

**Conclusion:**

    |d_(T+K,i)-dhat_i|<=K*(K+h)*C_i/2.

The coefficient is sharp, attained by a sequence with constant signed second difference C_i. If final continuation CE is l_0,end,i, then candidate-loss bounds follow by adding it to dhat_i plus/minus the radius and, for the lower bound, intersecting with nonnegative CE. Under a valid hypothesis the untruncated upper bound cannot be negative.

**Dependencies:** finite difference definitions, telescoping, triangle inequality, and sums of consecutive integers. Let u_r=d_r-d_(r-1); average bounds `|u_(T+k)-u_(T-j)|<=(k+j)C` over k=1,...,K and j=0,...,h-1. This gives exactly K(K+h)/2.

**Measured but not certified estimator:** if two paid-prefix blocks have positive lengths h1,h2 and secants v1,v2, `Chat_i=2*|v2_i-v1_i|/(h1+h2)` equals absolute curvature for exact quadratic sequences. It is not a maximum-curvature bound for general sequences. Prefix cancellation or changed future behavior defeats that substitution. Failure of a resulting endpoint interval refutes its adequacy on that candidate, not R3-C3.

### R3-C4 — Exact-controller eligibility intervals

**Status:** conditional theorem, proved on paper. Requires valid simultaneous per-example intervals; no concentration argument is involved.

**Inputs/hypotheses:** N>=2, finite vectors L,l,lhat,U,l_0 with `L_i<=l_i<=U_i` and `L_i<=lhat_i<=U_i`. Define

    g=l_0-l, ghat=l_0-lhat,
    r_i=max(lhat_i-L_i,U_i-lhat_i),
    kappa=||r||_2/sqrt(N(N-1)), S=SE(ghat),
    Glow=mean(l_0-U), Ghigh=mean(l_0-L),
    Flow=Glow-.5*(S+kappa),
    Fhigh=Ghigh-.5*max(0,S-kappa).

**Conclusion:** the actual growth statistic `F=mean(g)-.5*SE(g)` belongs to [Flow,Fhigh]. Hence Flow>.002 certifies eligibility and Fhigh<=.002 certifies ineligibility; otherwise abstain. For deletion, `mean(L-l_0)>.002` certifies ineligibility and `mean(U-l_0)<=.002` certifies eligibility; otherwise abstain.

**Dependencies:** mean monotonicity, Euclidean reverse triangle inequality, and contraction of the centering projection P. Specifically `|SE(g)-SE(ghat)|<=||r||_2/sqrt(N(N-1))`. The strict growth and weak deletion comparisons are essential for equality cases.

If a central forecast is outside an otherwise valid nonempty interval after intersecting with CE>=0, project it into the interval first. Such projection cannot repair false or empty underlying intervals. R3-C2 and R3-C3 are alternative suppliers of intervals, not both required simultaneously.

### R3-C5 — Abstain/refit local score regret

**Status:** conditional deterministic selection theorem, proved on paper; generic conditional elimination is inherited prior art.

**Inputs/hypotheses:** a finite menu with continuation, fixed widths, actual endpoint losses, eligibility and scores as in Section 1. Let epsilon_regret>=0. At each discard, B is the exact score of an already fully evaluated eligible incumbent. All interval-based claims invoked for any branch are simultaneously valid. A branch may be discarded only if (i) soundly certified ineligible, or (ii) its score lower bound `mean(L_j)+.001 H_j` is at least `B-epsilon_regret`. Complete the original remaining refit for every non-discarded uncertain branch, evaluate original eligibility exactly, and choose the minimum exact score among completed eligible branches and the incumbent.

**Conclusion:** the selected branch is eligible and its local score regret relative to the original fully refitted menu is at most epsilon_regret. This error does not accumulate with the number of discarded branches. Incumbent improvements preserve earlier discards.

**Dependencies:** lower-bound order transitivity and finite minimum. A discarded eligible branch has actual score at least `B_old-epsilon_regret`, while the selected score is no larger than B_old. Completed eligible branches cannot improve on the chosen minimum. R3-C4 is a sufficient source of sound ineligibility, but any sound oracle can be used.

At epsilon_regret=0 the conclusion is score optimality. Preserving the implementation's chosen branch identity in exact ties additionally requires strict score domination or explicit tie-order reasoning. Positive epsilon_regret permits omission of a full-rule winner within the allowed local score gap. No theorem about later adaptive trajectories or test performance follows.

## 3. Dependency graph

    Finite-array algebra ------------------------------> R3-C0
    Adam recurrences + Hypothesis A + reverse triangle -> R3-C1
    Endpoint parameter error + tanh/product inequalities -> R3-C2 / C2a
    R3-C1 --------------------------------------------> one input route to C2
    Paired differences + Hypothesis B + telescoping ---> R3-C3
    Valid CE intervals + centering projection ---------> R3-C4
    R3-C2 or R3-C3 ------------------------------------> candidate interval inputs to C4
    Valid score lower bounds + sound eligibility +
      actual complete refit of retained branches ------> R3-C5

No edge licenses replacing Hypothesis A or B by a measured prefix statistic. The existence of a true future residual sequence is not a cheap pre-decision bound on it. R3-C0 does not imply any general impossibility for continuation-aware prediction.

## 4. Status of empirical proposals, separate from theorem formalization

The following are completed observations from the root's Round 3 diagnostic, not formula hypotheses to be formalized as universally true. The first-anchor floating-point correction and shared-trace cost correction were executed and independently reviewed; scientific selection and coverage counts remained unchanged. The initial execution is preserved in `results/first_execution/`. Final empirical/manuscript hashes are published below and in `results/QA.json`.

| Item | Status at this interface | Meaning and limit |
|---|---|---|
| Universal clipped-residual coupling | Valid real-arithmetic envelope; measured no useful screening | All 460 structural candidates required full refit in the reported run; empirical endpoint coverage does not itself supply outward-rounding certification. |
| Actual-future-residual coupling | Retrospective oracle diagnostic | Even these intervals retained all 460 candidates; computing their residuals consumes the full refit. |
| Prefix Chat used as a future-curvature bound | Refuted as a sufficient operational enclosure on the recorded candidates | All 460 candidates had at least one endpoint enclosure failure; this does not refute conditional R3-C3. |
| Curvature-interval allocation | Measured abstention/refit of all candidates | No operational compute saving was obtained. |
| Coupled or secant point forecasts | Measured missed full-rule winners | An accurate-looking point estimate is not a sound interval; no uniform eligibility or regret guarantee follows. |
| Operational adoption | Not justified | No new rule is recommended for adoption on these results. |

The 460 count comprises 92 structural candidates at 24 Optical Digits opportunities and 368 at 96 Pendigits opportunities, replayed on original selected paths. These opportunities are not independent confirmation replicates. No new policy trajectory or final-test outcome is a conclusion of R3-C0--C5.

## 5. Corrected Round 2 scope

The preserved Round 2 result compares two **explicitly initialized full Adam states** with identical current parameters, ages, second moments, instantaneous predictions/gradients/ablation effects, and survivor optimizer state, but opposite first moments on the prospective deleted hidden bias. It establishes different finite deletion-versus-continuation outcomes for that restricted instantaneous observation interface.

It does not establish indistinguishability under the current interface: its two final continuation losses differ, and the fully executed continuation exposes that difference. Therefore its former mandatory-classification error or numerical-prediction lower bounds cannot be transferred to a screen that observes completed continuation.

The historical input-stream construction only checks abstract Adam moment feasibility under clipping and output zero-sum invariants. It is not a gradient history of the fixed zero-input softmax-CE fitting problem, and reachability of the specified full states through actual network training, even on a different dataset, remains unproved. The original obstruction concerns uniformly exact non-abstaining answers; safe abstention or bounds containing both outcomes are not ruled out. These corrections are recorded here without rewriting historical files.

## 6. Primary sources and novelty boundary

- [Kingma and Ba, Adam, Algorithm 1](https://arxiv.org/pdf/1412.6980): inherited optimizer recurrences, moments and bias correction. R3-C1 specializes elementary perturbation inequalities to the actual remaining-fit comparison; the optimizer and the dependence on its state are not new.
- [Li et al., Hyperband, JMLR, Section 5.4, Theorem 8](https://jmlr.org/papers/volume18/16-558/16-558.pdf): finite-horizon approximate selection under trajectory-envelope/budget assumptions already exists. R3-C5 is not a new general successive-allocation theorem.
- Tanh Lipschitz/monotonicity, norm reverse triangle, projection contraction, and finite-difference Taylor bounds are standard mathematical tools. Exact controller specialization and executed negative diagnostics are distinct from external originality, which remains uncertified.

## 7. Stable completed-source snapshot

These SHA256 values identify the completed independent proof and its small formula checks. The completed manuscript and empirical sources are identified in the root QA snapshot below. The original proof source has not been changed during integration.

| File relative to `theory_line_20261011/round3/` | SHA256 |
|---|---|
| `research/COUPLED_PROOF.md` | `287c608ec18f6a9f8247b008a309ac9e0ad07bed43b330a284eee9f5055bc2c5` |
| `research/check_coupled_lemmas.py` | `b5dcbdba110cd8119f2868db63494727f0fcf54e1839b4ff01c4a947c0f730f4` |
| `research/coupled_lemma_checks.json` | `6fb280f1ffde3b5c7facee6169acda0cc817b799f0f80eddc1b7991d0f56a0d4` |

The saved small-check run passed 1,700 coupled Adam step checks, 1,100 per-example nonlinear CE checks, 100 paired-SE interval checks, and 64 exact rational sharp-curvature equalities. These finite checks corroborate formulas; they are neither proofs nor validation of future residual/curvature hypotheses. The separate independent reviewer also checked the paper arguments; agent agreement is not formal verification or novelty certification.

### Root QA snapshot

The milestone is complete: stop this screening-theory branch, adopt no new hard screen. The built-in compiler succeeded, and all eight exported PDF pages were visually inspected. Independent saved-array checks passed for all 580 midpoint state hashes and 1,200 policies. No Lean status is implied by these checks or by any hash publication. The interface's own hash and all 120 replay NPZ hashes are recorded externally in `results/QA.json` to avoid a self-referential hash.

| Completed file relative to `theory_line_20261011/round3/` | SHA256 |
|---|---|
| `manuscript/paired_allocation.tex` | `2e760d82be424dd0a5ae251d98d6fccf6cfbeded3439e66b64abc41f899cb712` |
| `output/pdf/paired_allocation.pdf` | `4555fb35377f987e7c0207920275c8069d4218acc1a0902c2f3aa9f12fd68eae` |
| `PROTOCOL.md` | `2ad95854e5250a8047be094040b5fc6bcdbd6c89baf24ae6f9bb52634bbf1d9c` |
| `code/paired_allocation_diagnostic.py` | `e9cffa443442bab73f3a3b31cee5ae1e15b2b8dfffb3e696fe62a73f6df1b863` |
| `code/summarize_failures.py` | `f48a024b3a60b9fbdcc7ae88950be0329680166d0515c553ea4d8ceb83461468` |
| `results/diagnostic_summary.json` | `cacf2c6b0b96bfa490950a5a790e0681864e804bfa6a73310634ded427e0c6d7` |
| `results/candidate_diagnostics.csv` | `d96772dbd979a95277dcb735b81bd6f89e351e848ed5f14df9471f164f4c2e5b` |
| `results/allocation_events.csv` | `4f0bedd9cc8018b023dee676d7af7e8c2a579e22a209210e9ba8b60974e66fc5` |
| `results/failure_witnesses_and_cost.json` | `23e8c3084effb20af9d31a976172e989c969be2f2d697c71e33ba7504cdad5af` |
| `research/PROVENANCE_PRIOR_ART.md` | `4129a51db7334f76e14b93a29f2b22a17b610418f567d5dcf3a9cc1be5163fcd` |
| `review/INDEPENDENT_REVIEW.md` | `2d9ef57cb417551cc9c9459f407115d22010a8dcee54c8fe5af1b36103a42736` |
| `review/independent_checks.py` | `2108638e3edaec57d70f47b04ce15acadd496d0a22aef86f2cb087708c9ae86d` |
| `review/independent_checks.json` | `eb77dadc59adc69c02fd3e810440d79d5a302a2d792007ff328b7f64137aef9d` |
| `review/check_saved_diagnostic.py` | `4bfde32aba06d0b52ea407e8491c59fd4daad552cb028072990bd0086b6eafe0` |
| `review/saved_diagnostic_checks.json` | `f39ba5c316b271de921755184ddc2c07c7f3cb8f93b2ae8007c7bed4380cec32` |
| `review/RESOLUTION.md` | `4a86d12fad9784f1068fe2647b70e8bf447247c557addba63fbed6599dd6f6bd` |
