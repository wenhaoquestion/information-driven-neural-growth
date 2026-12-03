# Independent implementation and statistical audit

Audit date: 2026-10-07 UTC. Status: **no unresolved blocking implementation defect in the reviewed versions**. This is an internal independent code review and fixture validation, not external peer review or evidence of empirical superiority.

The audit wrote only into `phase6_work/reviews/`; runner and analysis repairs were implemented by their respective owners. No confirmation experiment was launched by this reviewer. Frozen Phase 5 files and the original project were not edited.

Reviewed source identities:

- `code/frontier.py`: `295aa086521a69ddabc5483e7fcedfb1e5a0159d8813599c4169b8bb41325ce0`.
- `code/phase5_reference.py`: `21055e8e31a28dd450bc5727ad7e3a341ae61d2930816457a8bdbdc15d5cb720`.
- `analysis/analyze.py`: `1077efa84dc86e7b89ee2a4425578b874f1b9f45c73e12841383ceb3ae010157`.

## Findings repaired before confirmation

1. **Working-array overlap invalidated the old upper estimate.** At an event transition, the previous fit pool remained alive while its replacement was allocated. For the frozen R138 dimensions, a subset of simultaneously live arrays occupied 249,888 bytes, exceeding the old whole-trajectory maximum estimate of 195,472 bytes. Separately, an epoch-crossing batch kept two permutation buffers alive: an explicit live-array subset occupied 38,048 bytes versus the old fit estimate of 36,176. The owner now explicitly releases event arrays, accounts for retained permutation buffers, and names the result an estimate rather than an established upper bound. Weak-reference instrumentation confirms that every old fit-x array is dead before the next event allocation; the revised fit estimate is 45,472 bytes for the second counterexample. Both original and repaired evidence are preserved.

2. **The initial secondary target code differed from the locked endpoint.** It required all later budget points to remain below the threshold, whereas the protocol specifies the first successful evaluated final-budget point without a monotonicity assumption. The counterexample `[.02, .005, .03]` must return index 1, not nonattainment. The owner changed the function and reporting to the protocol definition and retained rebound indicators. The primary AUC and IUT were unaffected.

3. **A process interruption could leave an incomplete final filename.** Initial exclusive writes prevented overwriting but could expose partially written JSON/NPZ to resume. The runner now flushes and fsyncs an exclusive temporary file and publishes it through an atomic, non-replacing hard link. Interrupted temporary files do not masquerade as completed results. Trajectory exceptions now include seed, task, method, optimizer age and budget.

4. **Declared source identities needed comparison with actual artifact bytes.** The analysis owner added canonical configuration-hash recomputation, raw NPZ hash verification, comparison with indexed result hashes, and reconstruction of terminal risk from saved parameters and teacher matrices. Exact seed lists, common runner versions and the mandatory development-selection identity are also checked. Corruption fixtures verify these failure paths.

## Implementation checks

| Concern | Independent evidence and result |
|---|---|
| Prediction, gradient and intercept | Explicit neuron-wise prediction agrees with the matrix implementation. Finite differences cover every `w`, `a` and scalar `c`; maximum absolute error was below `2.7e-8`. An 81-node tensor Gaussian quadrature integrates the squared quadratic error exactly and confirms the `c²` contribution. |
| Teacher and evaluator isolation | Teacher rotations vary by seed and use a random namespace separate from inputs and noise. `learner` accepts only seed/configuration and the x/y stream, not teacher/evaluator objects. An instrumented `run_one` completes all 16 tiny training combinations before its first evaluation call. |
| Sequential data permissions | Joint perturbation of future x and y leaves the first two events bitwise unchanged for all four methods. Fit IDs equal previously retained IDs followed by current-block IDs, and never include future observations. Historical moments independently reconstruct from arrived rows. |
| Reuse and random streams | Reversing the order of 16 method/age/budget combinations leaves every non-timing result unchanged. H128 and random128 have identical replay-ID histories. The random growth arms share the intended birth directions. Each budget begins with a fresh state; there is no high-budget continuation or best-so-far envelope. |
| Optimizer ages | Actual global and local growth trajectories differ, while fixed-width local/global trajectories agree to numerical tolerance. Existing coordinate ages persist and newborn ages start at zero. Both modes physically maintain an age array; memory includes four parameter-sized groups. The implementation team's separate analytic newborn tests also cover global bias correction and old nonzero moments. |
| Full minibatches and budget cap | Independent recomputation verifies gradient/Adam charges, permutation charges, optimizer-step counts, visits, cumulative ledgers, event remainders and caps. Epoch tails carry into the next permutation; only a final budget-limited batch may be smaller. The resource subaudit passed 279 tiny boundary cases. |
| All declared costs | Initialization, retention allocation/update, pool copying, ID creation, moment maintenance, residual-matrix construction, eigendecomposition, direction creation, birth, fitting and permutations have explicit reserved charges. The scalar coefficients are declared proxy units, not hardware operation counts. |
| Memory | Model/optimizer inventory matches actual NumPy array sizes, including ages. At d=12, H128 retains 15,488 bytes versus 15,456 for R138: a real 32-byte difference, not exact matching. Working storage remains an estimate excluding vendor internals and audit archives. |
| Reproduction and output protection | Both executable source files are hashed. Configurations and raw datasets have separate identities; invocation filenames are unique audit identifiers and do not affect scientific randomness. Existing result writes fail without replacement; matching resume succeeds, and changed configuration is rejected. Atomic publication removes the partial-final-file failure mode. |

`runner_audit_results.json` records the 33-row, d=4 fixture, 16 independent combinations and their reversed-order repetition. Exact quadrature risk error was at most `8.88e-16`. These are correctness fixtures, not experimental evidence.

## Statistical checks

The planned primary data contain 256 independent seed-level teacher/data/optimizer realizations. Four methods and five budgets are paired observations within each realization, not 5,120 independent units. Local-age sensitivity reuses the first 32 primary seeds and cannot enlarge the primary sample. Primary, secondary and smoke seed lists do not overlap the Phase 5 top-level configured seed union; development is separately disjoint from confirmation.

The AUC correctly integrates **raw final excess risk** against the log of allocated seven-event budget, with normalized trapezoidal weights. An affine function of log budget is integrated exactly; multiplying every budget by seven leaves the normalized integral unchanged. No risk logarithm, data-dependent integration interval, monotone envelope or dropped high-risk seed is introduced.

The three primary contrasts are H minus comparator. Each uses seed-level paired differences and a one-sided 95% Student-t upper bound. Success requires all three upper bounds to be negative; a deterministic analytic fixture confirms that one adverse comparator blocks success even if the other two pass. Each comparison retains N=256. Secondary groups cannot trigger the primary success flag. Bootstrap resamples whole paired rows with a fixed seed and remains sensitivity reporting.

The analysis refuses missing or duplicate trajectories, unplanned seeds, nonfinite risk, cap inconsistencies, changed source identity, parameter/risk disagreement, altered indexed result bytes, stale configuration hashes and changed raw NPZ bytes. Ten independent corruption fixtures passed. No incomplete-case success route was found.

The development selector uses the same 16 distinct development seeds, three rates and all five budgets for each method, selecting one rate by mean AUC and breaking exact ties toward the smaller rate. Confirmation checks the selected method rates and source identity. This is balanced tuning within the declared small candidate grid; it is not a claim of globally optimized baselines.

The completed development selection chose `0.0075` for all four methods. The reviewer checked the saved score table against this rule and the confirmation freeze against the reviewed source hashes. Thus the realized confirmation has a common selected learning rate; comparisons still concern complete algorithms with their search charges and resulting fitting/optimizer histories.

## Saved-artifact validation and remaining scope

The independent `audit_saved_results.py` was run on the repaired smoke artifacts: **2 datasets, 32 complete trajectories, 224 events and 512 saved parameter-risk evaluations** passed. It reconstructs every initial/before/after/final risk from raw teacher matrices, recomputes fitting and permutation charges, verifies complete access ledgers and historical moments, checks optimizer-step continuity, and compares actual result bytes with completion/failure index hashes. Maximum risk discrepancy was `8.88e-16`.

All three completed development batches also passed the same validator: **48 dataset/rate jobs, 960 trajectories, 6,720 events and 15,360 parameter-risk evaluations**, with maximum risk error `6.67e-16`. These are the same 16 independent development teachers reused across rates, not 48 independent teachers. Their separate results are saved as `saved_development_lr0075_audit.json`, `saved_development_lr015_audit.json` and `saved_development_lr03_audit.json`.

The same read-only validator was then run successfully on all three completed confirmation directories:

| Completed batch | Dataset/age jobs | Complete trajectories | Events checked | Saved parameter risks independently reconstructed |
|---|---:|---:|---:|---:|
| Primary, global Adam | 256 | 5,120 | 35,840 | 81,920 |
| Secondary, null and rank-two noiseless | 64 | 1,280 | 8,960 | 20,480 |
| Local-age sensitivity | 32 | 640 | 4,480 | 10,240 |
| **Total confirmation artifacts** | **352** | **7,040** | **49,280** | **112,640** |

All expected tuples were present exactly once; no failure or high-risk observation was dropped. The maximum independent saved-risk discrepancy was `1.12e-15`. These totals exclude all fixtures, smoke runs and development trials. The 32 local-age jobs reuse primary teachers and are not additional independent primary samples. Evidence is in `saved_primary_audit.json`, `saved_secondary_audit.json` and `saved_age_audit.json`. Example reproduction command:

```sh
PYTHONDONTWRITEBYTECODE=1 /path/to/existing/.venv/bin/python \
  phase6_work/reviews/audit_saved_results.py \
  --run-dir phase6_work/experiments/confirmation_primary \
  --output phase6_work/reviews/saved_primary_audit.json
```

The t-based uncertainty statement remains an approximation for independent paired means with potentially heavy-tailed loss. A valid implementation and significant result would still require interpretation of magnitude, actual charged work and age sensitivity. Neither an interval crossing zero nor a failed conjunction proves equivalence. Resource conclusions must retain the proxy-versus-hardware and estimated-versus-measured-memory distinctions. Learner timings exclude archive serialization and major counter updates but contain small control/allocation/instrumentation overhead and process contention; they are not a controlled hardware benchmark.

## Independent final-statistics reconstruction and interpretation

`audit_final_statistics.py` reconstructs the primary AUCs directly from all raw primary JSON files without importing the production analysis module. It forms the fixed five nodal trapezoid weights independently, recomputes paired means, standard errors, one-sided bounds and p-values, and reproduces the 10,000 whole-row bootstrap with a different chunk size. It also checks the exported per-seed AUC CSV. Every quantity agrees to numerical tolerance with the frozen analysis source identified above. This is verification of the registered calculation, not a new endpoint or alternative test.

| Comparator | Mean H minus comparator AUC | One-sided 95% upper bound | One-sided p |
|---|---:|---:|---:|
| Random R128 | -0.0005814549 | -0.0005150673 | 2.593e-35 |
| Random R138 | -0.0004310832 | -0.0003374470 | 2.823e-13 |
| Fixed7 | -0.0096220935 | -0.0038628144 | 0.00311735 |

The frozen primary intersection-union criterion passes with `p=0.00311735`. All three paired bootstrap 95% intervals are also negative, as sensitivity reporting. The primary result concerns **mean integrated terminal excess risk in this specified regime**, not a universal efficiency principle or guaranteed savings for a particular seed.

The fixed7 comparison needs prominent tail-distribution context. Fixed7's AUC mean is `0.0149794`, median `0.00511176` and maximum `0.600657`; H's mean is `0.00535730` and median `0.00523681`. The paired H-minus-fixed7 median is **positive** (`0.0000848879`): H has lower AUC on 118 of 256 teachers and higher AUC on 138. The five teachers most favorable to H contribute **68.34% of the net mean difference**. This descriptive diagnostic retains every seed and does not replace or reverse the predeclared mean test. It rules out interpreting the mean advantage as superiority for the typical or majority teacher. Empirical bootstrap resampling corroborates uncertainty conditional on the observed distribution; it cannot eliminate uncertainty about unobserved extreme tails.

Local-age sensitivity has favorable mean H-minus-comparator signs, but ordinary two-sided t intervals cross zero for R138 and fixed7. For H-minus-R138 the interval is `[-0.00205805, 0.0000854876]`; for H-minus-fixed7 it is `[-0.0552520, 0.0146397]`. Their negative bootstrap intervals cannot be substituted to claim a separately confirmed three-comparator age-robust result. Fixed7's local-minus-global AUC is identically zero on all 32 paired teachers, consistent with its lack of newborn coordinates.

The predefined compressed-budget comparisons remain descriptive. Their mean actual-work ratios range approximately from `0.799986` to `0.800040`, because integer remainders make actual charged work slightly different from allocated work. The latter ratios are not uniformly at most 0.8, and none of these paired endpoints identifies minimum attainable cost. A strict claim of at least 20% actual-cost savings or minimum-cost savings is therefore unsupported by this calculation alone.

Supporting files: `audit_first_principles.py`, `first_principles_results.json`, `audit_runner.py`, `runner_audit_results.json`, `cost_memory_microcheck.py`, `cost_memory_microcheck_baseline.json`, `cost_memory_microcheck_repaired.json`, `audit_statistics.py`, `statistics_audit_results.json`, `audit_saved_results.py`, `saved_smoke_audit.json`, the three `saved_development_*_audit.json` files, `saved_primary_audit.json`, `saved_secondary_audit.json`, `saved_age_audit.json`, `audit_final_statistics.py`, and `final_statistics_audit.json`.
