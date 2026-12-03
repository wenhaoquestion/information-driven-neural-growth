# HB05 independent cost-contract audit

Disposition: **the bound source snapshot merits a stable independent design review, but does not authorize implementation rollout or training**. I found no arithmetic blocker in the default scalar contract. It supplies a causal, implementable candidate rule and some cost-feasible shape regimes; it does not establish a useful learned growth/pruning mechanism. R04-E01 and the whole-project acceptance gates remain unchanged.

This review reads source and saved scalar evidence only. No owner module was imported or executed, no training/forward/evaluator was called, no model arrays or raw data were loaded, and no worker was messaged or edited. CONTROL was active, STOP absent, and the experiment owner's published status still identified R04-E02 as working. Approval must bind the owner's eventual frozen delivery, rather than infer completion from these live files.

## Independent reconstruction

I independently expanded the operation formulas and recomputed the complete 64 hypothetical histories in six 20-epoch blocks. This differs from the owner's epoch loop and does not call it. All 384 event reservations and all 1,600 selected-checkpoint options agree exactly with attempt002, including stable-ID deletion ties, accepted-path IDs, widths, completed sums, extra charges and final denominators. The accompanying JSON records 12,288 compared scalar fields and hashes of 16 source/evidence artifacts. I also checked the affine fixed-width identity for every width 4–48.

The absolute cap is **2,023,359,625** proxy units and the extra-contest cap is **263,916,472**, both defined from fixed16. They are internally consistent with `S(h)=106920911h+48708577`. Full-tail reservations use the larger branch width, retain all future opportunity checks, and reserve output for the largest earlier/reachable checkpoint. Positive affine coefficients make those upper bounds cover either branch and earlier checkpoint restoration. New edits require a new reservation; a skipped edit still pays the complete training tail.

The actual returned-width comparison is a different condition. Independently reproduced counterexamples are:

| Hypothetical history and selected checkpoint | Complete candidate work | Same-width scratch | Ratio |
|---|---:|---:|---:|
| All challengers rejected; width8 | 1,027,202,081 | 904,075,865 | 1.136190 |
| Only deletion accepted; terminal width5 | 907,908,404 | 583,313,132 | 1.556468 |
| Only growth accepted; epoch0 width8 selected | 1,739,770,169 | 904,075,865 | 1.924363 |
| Same growth history; terminal width20 selected | 1,740,523,829 | 2,187,126,797 | 0.795804 |

Thus **52/64 terminal choices pass, but 12 fail; 892/1,600 checkpoint choices pass, but 708 fail**. These are dependent hypothetical scenarios, not probabilities or learned trajectories. All 384 default contests are admitted: the safety budgets do not act as a selective detector in this shape family. Any savings would arise from the sparse fixed cadence, one challenger, and changed norm ranking. Calling these results evidence that the budget detects unnecessary edits would be unsupported.

## Source and failure semantics

The proposal rule is causal: fixed alternating slots; metadata-only legality and reservation; then current pre-refit residual growth or current eligible outgoing-norm deletion. Future acceptance flags enter only after the hypothetical work is charged. Both continuation and challenger receive both common epochs; rejected branches, final gate comparisons, checkpoints and restoration remain charged. The changed rule is a bundled procedure (cadence, candidate count and deletion criterion), so a later comparison can establish procedure-level value but cannot identify which component caused an effect.

Source reviews and the adversarial report correctly limit the guarantee to a **declared operation proxy**. They retain QR work, physical state copies, shared permutations, finite-check allowances and final decision statistics. The screened control must still pay its real cached ranking **plus** fallback when called; it cannot inherit the candidate's cheap norm ranker. Shared checkpoint-forward reuse and added common checks must be applied symmetrically to scratch and screened controls. The scalar contract alone does not verify those future operation mappings or hardware cost.

`Ledger.fail` preserves completed work as a lower bound and an unknown in-flight residual, conservatively charged to its reservation; the independent partial-completion identity agrees. It blocks later in-memory additions. However, it is not an implemented durable failure protocol: the unused reservation list does not provide synchronized intents, crash recovery, partial optimizer arrays, cohort-wide failure blocking or retry prevention. The package acknowledges this. These are prerequisites for a numerical adapter, not present delivered behavior.

The state specification is sufficiently explicit for subsequent implementation review: preserve full p/m/v/coordinate-age state, global clipping, stable IDs and birth clock, absolute minibatch/LR streams, rejected-branch rollback and earliest gate-minimum checkpoint. Removing diagnostic gates changes numerical exception timing; the stronger declared checks do not prove equivalent failure traces. No historic trajectory, oracle quality or SVD optimality transfers to this changed path.

## Required next checks

1. Obtain the owner's completed, frozen manifest and exact status; independently review any delta from the bound hashes. Then request the scoped theory review and coordinator disposition.
2. Before development training, bind the numerical adapter and all three arms. Map every executed operation/check/copy to charges, including exceptional/partial work. Verify full-state transitions, global clipping, absolute streams, paired selection and checkpoint ties with synthetic inputs. Verify synchronized pre-call intents, unresolved-intent blocking, failed-run accounting and no replacement/retry with controlled interruptions.
3. Lock the proposed four-seed development protocol, returned-width denominator, all-in architecture-discovery allocation, whole-stage worst-case resource bounds and unit ablation/recovery costs. Preserve the recorded selected-width failure regimes; selection cannot be restricted to improve the cost ratio. Treat development criteria as falsifiers, not a fresh held-out success claim.

The next worthwhile empirical question is narrow: can this one cheaper, causal procedure retain useful quality and birth/deletion behavior while satisfying **actual selected-model** size and total fitting cost? Current scalar evidence makes that question feasible to investigate after review; it does not answer it.

## Bindings and resources

Primary source hashes: `contract.py` **d178f0c6130414cc4de4f6b9688db17d0b9130e26f13b4780d0d072e62079144**; `simulate.py` **8d0a8cca345b4399a3340f2f0171429997449eb3164e92316ea12f655084ece0**; attempt002 `SIMULATION.json` **9faecee188334ddaa6a2d98318eeae23887ac8905f1cad979a204c0be54123b3**. Full bindings are in `HB05_COST_CONTRACT_AUDIT.json`. Attempt001 and the check-allowance correction remain retained; this review uses attempt002 and does not erase prior diagnostic cost.

The independent reconstruction used 0.009423 CPU seconds and 0.010424 wall seconds; recorded process peak RSS was 23,412,736 bytes (22.33 MiB). New audit artifacts are under 20 KiB and below the 20-MiB artifact allowance. If that bound was intended as process RSS rather than storage, this interpreter measurement exceeds it and must be recorded as such. Source reading, hashing, reasoning and formatting are additional overhead, not zero or a complete research-cost total.
