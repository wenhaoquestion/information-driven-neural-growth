# HB05 independent paired-selection audit

**Confirmed: the supplied witness produces an actual original-selector interface discrepancy. Apply the narrow paired-statistic correction before assigning the numerical adapter.** This supersedes the earlier HB05 conditional source-readiness conclusion for this interface; the cost reconstruction remains valid. It does not establish that an old experiment made an incorrect selection, and does not justify changing thresholds or closing the candidate.

I read the theory addendum, probe/script, frozen scalar contract, original controller and the newly appearing `DECISION_ZH_v1.md`. I did not run the owner's probe or simulator. For an independent check, I extracted only the two source AST function definitions, `select_candidate` and `accept_challenger`, and executed them on two newly created two-element float64 vectors under NumPy 2.3.5. This imports no learner module and performs no training/forward call or saved model/data/prediction read. The check took 0.008249 seconds after imports. Exact source and report hashes are in the accompanying JSON.

## Why this is a valid interface witness

The original `select_candidate(rows,cfg)` accepts per-candidate loss vectors of matching length; its body does not require length662. The fixture contains finite, nonnegative losses and supplies the required kind, width and order fields. Continuation is row0 at width8; growth is row1 at width12. The standard growth margin .002, SE multiplier .5, deletion tolerance .002 and width penalty .001 are unchanged.

| Quantity | Independent original-source execution |
|---|---:|
| Continuation losses | (.1, .1) |
| Challenger losses | (.08, .10400000000000001) |
| Mean of elementwise paired differences | .008 |
| Difference of separately reduced CE means | .008000000000000007 |
| Paired `std(ddof=1)/sqrt(n)` | .012000000000000004 |
| Strict growth threshold | .008000000000000002 |
| Continuation penalized score | .10800000000000001 |
| Challenger penalized score | .104 |
| Original selector winner | continuation |
| Frozen scalar helper result | accept growth |

The paired mean is below the strict threshold by one binary64 ULP; the separate-mean difference lies above it. The challenger also has a strictly better score, so the eligibility discrepancy changes the action rather than only a logged statistic. These results exactly reproduce the source-isolated probe's numbers with the **actual original selector function**, including NumPy's reduction operations.

This is a valid counterexample to general floating-point interface equivalence. Its scope remains a length2 synthetic call: it does not demonstrate a discrepancy at the fixed662-row deployed gate, a jointly reachable model pair, occurrence on Landsat or any error in R04-E01 results. Real-arithmetic equality is unaffected. A separate662-row witness is unnecessary to justify preserving the declared paired-statistic interface, but the length2 example must not be presented as one.

## Smallest correction and acceptance condition

Add explicit `paired_mean_gain` to the helper signature beside the separate continuation/challenger CE means and paired SE. Require all four statistics to be finite and SE nonnegative. Use `paired_mean_gain` for growth/deletion eligibility; keep separate CE means for the existing score tuple. The future caller must compute paired gain and SE from `base_losses - challenger_losses`, using the inherited dtype and reduction semantics, not reconstruct gain from separately rounded CE summaries.

Preserve growth `>`, deletion `<=`, all margins, width penalty and tuple ties. Do not insert a tolerance, alternate summation rule or threshold retuning. A regression must show the corrected helper rejects this fixture and agrees with the source selector for ordinary growth/deletion/tie cases. Include the finite-statistic validation and caller contract in the versioned source review. This correction does not authorize changes to seeds, cadence, training or outcomes.

The 64-history cost simulation supplies acceptance flags independently of this helper. Its recorded arithmetic remains valid; a complete rerun is unnecessary unless operation allowances or simulator interfaces change. Any new finite-scalar check must be mapped to the existing stated validation allowance or explicitly charged; do not silently erase that bookkeeping obligation.

## Observed design verdict and boundaries

The bound `DECISION_ZH_v1.md` agrees with this correction-first disposition and retains the later state, cost, durability and synthetic-test prerequisites. Its additional norm-scope clarification is reasonable: decide whether only eligible norms are computed/checked, or all computed rows are checked. No known current reachable-path error is claimed there. I did not repeat the theory review or its manifest-wide verification; the complete theory package was still being assembled when read, so this audit binds the exact decision bytes rather than claiming a completed delivery.

CONTROL was active and STOP absent. Only this audit and its JSON were written; no worker source was edited and no worker was messaged. The two synthetic vectors were created in memory and were not model/data artifacts. No official test, prediction, learner, optimizer or training operation was executed.

Primary bindings: original controller `d84189630bfe0f88a9a330262f14d4ecb9bc04f3a54c91d06fb53dad14fe29fe`; frozen/current scalar contract `d178f0c6130414cc4de4f6b9688db17d0b9130e26f13b4780d0d072e62079144`; theory addendum `94984910b0bcb4a023b853546cabc601924f38938dcb65945ad414671566d2f3`; observed decision `e3f2c4b8aa0110632ccda103bf377cd2baf9f2dbb61f4a4c0fe5f92b6c92814e`.

Final source pickup: I also read the subsequently saved `DESIGN_DISPOSITION_v1.md` (SHA256 `fbd3c9789f4d43a220db0926029f044010378240ff680e9788da6ee893066d4b`). It requires the same paired-interface repair before adapter assignment, calls for norm-scope clarification, and preserves all subsequent pre-fit obligations. I agree with that bounded verdict; no full theory-package manifest verification is added by this pickup.
