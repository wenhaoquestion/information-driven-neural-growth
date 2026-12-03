# Independent mathematical audit: centered-norm utility obstruction

Task R04-T-CENTERED-UTILITY01; reviewer reader_audit. **PASS for CU1–CU4 as exact-real supplied-state statements.** No model, NumPy, numerical helper, training or data execution was performed by this reviewer. CONTROL was active under RESUME07 with this task assigned; live STOP was absent at both reading checkpoints. Reviewed hashes are recorded in MATH_AUDIT.json.

## Actual content reviewed

Read the complete PROOF_NOTE.md and source/TASK_REQUEST.txt, the RESUME07 plan, the earlier deletion_gauge proof's centered-norm identity and exclusions, and the relevant actual E07 numerics/engine source sections. Source inspection covered validate_state, remove, hidden/logit construction, stable CE, norms, and candidate eligibility/deletion selection. Status claims were not substituted for proof or source inspection.

### CU1: deletion identity

Physical deletion removes the summand a v from the model's affine output. Since a v = u + a mean(v)1 with u=a(v−mean(v)1), the logits z−a v and z−u differ by a common scalar. Exact softmax and CE are unchanged by that scalar. Direct subtraction gives

`CE(z−u,y)−CE(z,y) = u_y + log[(sum exp(z_c−u_c))/(sum exp(z_c))] = u_y + log sum p_c exp(−u_c)`.

The sign of the u_y term is correct. All exponential sums are positive finite real numbers for finite real logits. The equality is before any optimizer update or survivor reselection; equal fixed evaluation rows permit averaging. No identity is asserted for the subsequent recovery trajectory, finite-precision code paths or a computationally cheaper estimator.

### CU2: six classes, width eight, complete supplied states

With q=(1,−1,0,0,0,0), each outgoing row has mean zero. The squared row norms are exactly (2,8,18,18,18,18,18,18) in both states; outgoing rows are themselves identical across states. The prescribed positive activations all lie in (0,1), so b_j=atanh(a_j) is finite and tanh(b_j)=a_j in real arithmetic. W=0 makes this hold at every finite input in R^5. This is a real construction, not an assertion that atanh values or the resulting equality are exactly represented by float64.

The first two class-centered contributions are (q/2,q/4) in A and (q/4,q/2) in B. Each of the six remaining units contributes q/8. Thus all eight are active with nonzero class-centered contributions, and both total logits are (1/2+1/4+6/8)q=3q/2. Class 0 uniquely maximizes those logits. Full predictions and CE match on every common labeled evaluation set, though the strict-order construction specifically chooses a nonempty evaluation set with label 0 throughout.

All four parameter shapes are supplied, together with all first-moment, second-moment and coordinate-age arrays. Zero moments and ages satisfy Q>=0 and age<=step=0; ids 0..7 are distinct; born=0 is nonnegative; next_id=8 exceeds every ID. For the supplied event clock 8, every unit satisfies event−born>=2, and physical deletion yields width 7>4. These are the algebraic counterparts of the inspected source interface constraints. The source additionally requires concrete NumPy shapes/dtypes and runtime validation; those were not executed or inferred from this proof. The note correctly avoids asserting that step=0/event=8 is a reachable epoch-40 training checkpoint or that controller reservations admit it.

For f(s)=log(1+exp(−2s)+4exp(−s)), the displayed derivative is strictly negative. Deleting ID0/ID1 therefore leaves coefficients (1,5/4) in A and (5/4,1) in B. Since 1<5/4<3/2, the immediate harms are strictly positive and have the opposite strict pair orders claimed. Deleting any other unit leaves coefficient 11/8, so its harm is positive and smaller than either displayed harm. **This proves pairwise-order reversal for IDs 0 and 1, not a reversal of the globally least harmful unit.** The six additional units remain tied for the global minimum in this construction.

The final reviewed note explicitly contains that last distinction. It was clarified during review and is not a remaining defect. No decimal calculation is needed for strictness.

### CU3: observation obstruction and relation to DG4

The observation O contains full-model probabilities, common labels, complete outgoing rows (hence centered norms), IDs, eligibility, and the equal optimizer/clock metadata. It omits hidden activations and full incoming parameters. Those observations coincide between A and B while the correct strict 0/1 order differs. A deterministic function of O must return the same answer for both inputs, so it cannot recover the correct mandatory strict pair order for both. Ties or abstention do not recover the strict order, but are not prohibited. This is an information insufficiency claim on the supplied-state domain, not a claim about empirical ranking accuracy or every possible selector objective.

The earlier DG4 identity concerns invariance of centered norms to class-common outgoing-row translation. Here outgoing rows and norms remain unchanged while hidden biases/activations change, and immediate fixed-ID effects change. The two states are not related by the earlier translation. Therefore this construction addresses a separate missing-activation obstruction and does not merely reproduce DG4. It does not claim global literature novelty, changed recovered effects of any particular sign/order, fixed-seed reachability, or adopted selector superiority.

### CU4: absolute range/norm bound

A probability-weighted average of exp(−u_c) lies between exp(−max u) and exp(−min u). Taking logs and adding u_y establishes the two-sided inequality. Since u_y lies within that same coordinate interval, both endpoints have magnitude no greater than range(u), giving |Delta|<=range(u). For extrema r,s, Cauchy–Schwarz gives u_r−u_s=<u,e_r−e_s><=sqrt(2)||u||_2; the constant-zero range case is immediate. With u=a vbar, this becomes sqrt(2)|a|||vbar||_2. Finite tanh preactivation yields |a|<1, so the stated nonstrict row-norm envelope follows. Triangle inequality followed by averaging proves the dataset bound. None of these bounds supplies a sign or rank ordering.

Replacing u by u+k1 preserves the identity: u_y gains k while the log term loses k. The claimed exact gauge cancellation is therefore correct and consistent with using centered contributions.

## Findings, exclusions and review limits

No mathematical blocker remains in the hash-bound proof note. The pairwise/global-minimum wording was the sole clarification requested in this content review and was inspected after amendment. The initial audit did not include later SOURCE_INTERFACE, DEDUP or NEXT_DIAGNOSTIC files; the final follow-up below records their subsequent inspection. No new formal proof/credit is certified, no source-float equality or rounding-aware strictness is established, no held-out or empirical observation is used, and no experiment is admitted.

## Reviewer resource record

Read-only commands plus publication of these two owned review files. Commands: cat, rg, sed, head, shasum and test. All commands completed synchronously; no background process, independent scalar computation, target import or model/data/test/training execution occurred. Reserve the full assigned **180 aggregate local-command seconds**, including any bounded final follow-up, as the conservative parent charge; this is not a claim of measured CPU usage. Tool transport/reasoning wall time is unmeasured and not zero. No legacy package, status, canonical count or external chat was changed.

## Final bounded follow-up: interface, local comparison and proposed diagnostic

**PASS; no additional correction required.** Read the complete SOURCE_INTERFACE.md, DEDUP.md, NEXT_DIAGNOSTIC.md and checks/scalar_check.py as text, plus the source-comparison JSON and decisive saved-source passages. Reconfirmed the proof hash unchanged. All four added file hashes are in the machine-readable review. This follow-up uses the same original 180-second command allowance, not a new allocation.

SOURCE_INTERFACE maps to the actual shape/optimizer/identity checks, tanh/logit/CE formulas, physical slicing, eligibility and immediate/recovered subtraction inspected earlier. It explicitly distinguishes the real counterpart from an executable float64 checkpoint. The AST-comparison artifact states only selected function equality; the prose separately acknowledges changed shared_metrics/_utility_model metadata and avoids whole-engine equivalence. The inspected E07 utility implementation evaluates deletion before recovery and computes immediate minus selected-development CE; recovered minus continuation CE is a separate endpoint, as documented. Constant activations are correctly allowed by the stated nonzero-contribution requirement; no input-dependent feature claim is implied.

DEDUP accurately distinguishes the reviewed DG translation result and the supplied-state first-moment obstruction. Read the latter's setup, theorem and reachability qualifications and the Round3 corrected scope, plus the mechanism report's relevant duplication/newborn sections. This supports the stated local comparison without certifying those prior results anew or making a corpus-wide search claim. The note explicitly declines external novelty/priority claims and treats CU1/CU4 as elementary algebra. No independent literature claim is introduced.

NEXT_DIAGNOSTIC remains an unadopted, separately authorized proposal. It uses fixed exposed development checkpoints, predeclared ties/denominators and no held-out access; it separates all-unit from eligibility-restricted comparisons and warns about dependent pairs. Its proposed activation-weighted envelope is the valid CU4 bound, expressly not a ranker. Evaluating `u_y + logsumexp(log p - u)` with log p from stable logits is the correct real identity; the proposed numerical policy does not claim a formal finite-precision bound. All extra forwards, extraction, reductions, copies, storage and overhead remain chargeable, with no promised efficiency or recovery estimator.

The scalar script imports only json, math, time and fractions. It checks exact rational contribution sums/swaps and uses small fixed scalar floating examples for identity/shift/bound and atanh roundtrip illustrations. Its output scope explicitly excludes network/source float64 certification. The non-strict finite residual thresholds are sanity checks, not replacements for CU1–CU4's analytic proof. I did not execute the script, inspect a later execution result, or infer that any assertion passed. Parent owns the sole numerical sanity-check slot.

No further reviewer edits are planned after publication of this addendum unless explicitly requested, preserving the package freeze boundary.
