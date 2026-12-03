# What the certified three-cell search changed

The declared domain has 3,072 physical feature vectors. Only the pair (0,1) has three reachable leaves, 00, 10, and 11. Its fourth binary cell, 01, never enters a support denominator or penalty. The other 65 pairs retain four physical cells. Every rate below uses the fixed 24 seeds in its law and release clock.

## When the planted partition reached service

| Law | Delay | Policy | Seeds serving pair | Mean lag if served | Pair issues | Raised-middle issues | Wrong active feature issues | Nonneutral leaf-issues | Whole probability exact |
| --- | --- | --- | --- | --- | --- | --- | --- | --- | --- |
| band | 2 | staged | 0/24 | — | 0 | 0 | 392 | 7799 | 0 |
| band | 2 | direct | 0/24 | — | 0 | 0 | 791 | 7339 | 0 |
| band | 2 | domain_staged | 24/24 | 19.88 | 3363 | 3363 | 0 | 10359 | 0 |
| band | 2 | domain_direct | 23/24 | 8.65 | 3481 | 3481 | 160 | 10946 | 0 |
| band | 2 | domain_pair | 24/24 | 3.62 | 3658 | 3658 | 182 | 11478 | 0 |
| band | 2 | band | 24/24 | 0.00 | 3840 | 3780 | 0 | 11274 | 0 |
| band | 1 | staged | 0/24 | — | 0 | 0 | 896 | 8788 | 0 |
| band | 1 | direct | 0/24 | — | 0 | 0 | 868 | 6876 | 0 |
| band | 1 | domain_staged | 23/24 | 14.78 | 3340 | 3340 | 160 | 10812 | 0 |
| band | 1 | domain_direct | 23/24 | 8.87 | 3476 | 3476 | 160 | 10712 | 0 |
| band | 1 | domain_pair | 24/24 | 4.00 | 3644 | 3644 | 196 | 11496 | 0 |
| band | 1 | band | 24/24 | 0.00 | 3840 | 3780 | 0 | 11284 | 0 |
| threshold | 2 | staged | 0/24 | — | 0 | 0 | 92 | 770 | 0 |
| threshold | 2 | direct | 0/24 | — | 0 | 0 | 426 | 1416 | 0 |
| threshold | 2 | domain_staged | 0/24 | — | 0 | 0 | 92 | 770 | 0 |
| threshold | 2 | domain_direct | 0/24 | — | 0 | 0 | 426 | 1416 | 0 |
| threshold | 2 | domain_pair | 5/24 | 27.00 | 30 | 20 | 3840 | 14096 | 0 |
| threshold | 2 | band | 24/24 | 0.00 | 3840 | 1047 | 3209 | 9515 | 0 |
| stationary | 2 | staged | 0/24 | — | 0 | 0 | 82 | 274 | 0 |
| stationary | 2 | direct | 0/24 | — | 0 | 0 | 217 | 659 | 0 |
| stationary | 2 | domain_staged | 0/24 | — | 0 | 0 | 82 | 274 | 0 |
| stationary | 2 | domain_direct | 0/24 | — | 0 | 0 | 217 | 659 | 0 |
| stationary | 2 | domain_pair | 2/24 | 80.50 | 10 | 0 | 3840 | 13988 | 0 |
| stationary | 2 | band | 24/24 | 0.00 | 3840 | 810 | 3761 | 9345 | 0 |

Each row has 3,840 post-change issue opportunities. Lag counts blocks from 56; a qualifying state already serving on 56 has zero lag. A nonneutral leaf-issue is one reachable leaf with nonzero fitted offset on one issue. Raised middle requires the residual correction to be constant within each true band and larger in 10 than in both outer bands. Wrong features are judged against the generating law in that phase.

## Real decisions at synchronized openings

The paired paths use the same released features, bank probabilities and readings. Their retained states can differ after an earlier decision. The three columns after “Different nominees” partition the openings with different actual nominees using the two detached same-history screens.

| Law | Delay | Original policy | Openings | Different nominees | Shared incumbent | Inherited state, neither local screen changed | Inherited state, local screen changed | Certified three-cell nominee | Equal first-service hours | Changed first-service hours | Different states, identical first forecast |
| --- | --- | --- | --- | --- | --- | --- | --- | --- | --- | --- | --- |
| band | 2 | staged | 936 | 620 | 28 | 4 | 588 | 28 | 20947 | 37421 | 0 |
| band | 2 | direct | 936 | 569 | 25 | 6 | 538 | 25 | 18936 | 39432 | 0 |
| band | 2 | fixed_pair | 936 | 747 | 44 | 0 | 703 | 747 | 23903 | 36001 | 0 |
| band | 1 | staged | 1152 | 666 | 25 | 11 | 630 | 25 | 26608 | 45584 | 0 |
| band | 1 | direct | 1152 | 718 | 27 | 11 | 680 | 27 | 23497 | 48695 | 0 |
| band | 1 | fixed_pair | 1152 | 911 | 49 | 0 | 862 | 911 | 29192 | 44536 | 0 |
| threshold | 2 | staged | 936 | 1 | 1 | 0 | 0 | 1 | 58368 | 0 | 0 |
| threshold | 2 | direct | 936 | 7 | 7 | 0 | 0 | 7 | 58368 | 0 | 0 |
| threshold | 2 | fixed_pair | 936 | 7 | 7 | 0 | 0 | 7 | 59545 | 359 | 0 |
| stationary | 2 | staged | 936 | 0 | 0 | 0 | 0 | 0 | 58368 | 0 | 0 |
| stationary | 2 | direct | 936 | 3 | 3 | 0 | 0 | 3 | 58368 | 0 | 0 |
| stationary | 2 | fixed_pair | 936 | 3 | 3 | 0 | 0 | 3 | 59780 | 124 | 0 |

The first-service counts include every ordinary review closure, including a keep decision, and each opening of the immediately fitted pair. Terminal closures have zero service hours. Comparisons across histories describe paired deployments and include their subsequent adaptations.

## Selection on identical original evidence

| Law | Delay | Incumbent history | Openings | New nominee | Displaced existing nominee | Different decided state | Different effective state | Different first panels | Changed first hours | All held first hours | Held gain on first panels, nats |
| --- | --- | --- | --- | --- | --- | --- | --- | --- | --- | --- | --- |
| band | 2 | direct | 936 | 563 | 563 | 436 | 436 | 436 | 24631 | 14557 | +498.60 |
| band | 2 | domain_direct | 936 | 25 | 25 | 23 | 23 | 23 | 1456 | 14557 | +46.64 |
| band | 1 | direct | 1152 | 707 | 707 | 596 | 586 | 586 | 33287 | 18051 | +688.70 |
| band | 1 | domain_direct | 1152 | 27 | 27 | 23 | 23 | 23 | 1440 | 18051 | +56.67 |
| threshold | 2 | direct | 936 | 7 | 7 | 0 | 0 | 0 | 0 | 14557 | +0.00 |
| threshold | 2 | domain_direct | 936 | 7 | 7 | 0 | 0 | 0 | 0 | 14557 | +0.00 |
| stationary | 2 | direct | 936 | 3 | 3 | 0 | 0 | 0 | 0 | 14557 | +0.00 |
| stationary | 2 | domain_direct | 936 | 3 | 3 | 0 | 0 | 0 | 0 | 14557 | +0.00 |

These contrasts hold the incumbent, training history, subsequent four released panels and first-service bank fixed. The two finalists each face their own fitted component stumps where required. Positive first-panel gain is four-cell loss minus declared-domain loss. This matched comparison ends at the first panel and does not price later learning.

## Work to the planted partition after onset

| Policy | First event | Seeds | Mean lag if reached | Cumulative raw candidates | Historical grid values | Cumulative bank expert-row issues | Mean standalone call time, ms |
| --- | --- | --- | --- | --- | --- | --- | --- |
| direct | nomination | 0/24 | — | — | — | — | — |
| direct | confirmation | 0/24 | — | — | — | — | — |
| direct | service | 0/24 | — | — | — | — | — |
| staged | nomination | 0/24 | — | — | — | — | — |
| staged | confirmation | 0/24 | — | — | — | — | — |
| staged | service | 0/24 | — | — | — | — | — |
| domain_staged | nomination | 24/24 | 13.8 | 121.0 | 22,162.7 | 3,989,450.7 | 77.11 |
| domain_staged | confirmation | 24/24 | 19.9 | 123.2 | 22,603.6 | 4,418,920.0 | 81.40 |
| domain_staged | service | 24/24 | 19.9 | 123.2 | 24,715.6 | 4,504,104.0 | 82.08 |
| domain_direct | nomination | 23/24 | 3.4 | 630.8 | 17,762.6 | 3,103,660.5 | 143.80 |
| domain_direct | confirmation | 23/24 | 8.7 | 634.2 | 17,854.0 | 3,462,914.8 | 148.65 |
| domain_direct | service | 23/24 | 8.7 | 634.2 | 19,967.9 | 3,548,098.8 | 149.65 |
| domain_pair | nomination | 24/24 | 3.6 | 536.2 | 17,856.7 | 3,119,864.0 | 123.07 |
| domain_pair | confirmation | 0/24 | — | — | — | — | — |
| domain_pair | service | 24/24 | 3.6 | 536.2 | 17,856.7 | 3,119,864.0 | 123.07 |
| band | nomination | 24/24 | 3.0 | 8.0 | 17,597.7 | 3,066,624.0 | 50.49 |
| band | confirmation | 0/24 | — | — | — | — | — |
| band | service | 24/24 | 0.0 | 7.0 | 15,496.7 | 2,640,704.0 | 47.07 |

Costs accumulate from issue zero through the named call, separately for the residual and shared bank. At a closure the due bank release has run; first service also charges the new bank issue and the residual opening if due. Immediate policies choose and serve at the same opening and run no prospective confirmations.

## Original full probabilities on the physical domain

| Policy | Correct whole probability / 3,840 issues | Mean absolute probability error | Mean worst-cell error |
| --- | --- | --- | --- |
| truth | 3840 | 0.00000 | 0.00000 |
| bank | 0 | 0.22071 | 0.38521 |
| root | 0 | 0.31722 | 0.32619 |
| guarded | 2381 | 0.03382 | 0.06222 |
| unguarded | 1642 | 0.06258 | 0.12023 |
| global | 0 | 0.22071 | 0.38521 |
| direct | 0 | 0.19564 | 0.35803 |
| domain_direct | 0 | 0.10224 | 0.18284 |
| domain_staged | 0 | 0.10196 | 0.17753 |
| fixed_pair | 0 | 0.19115 | 0.42882 |
| domain_pair | 0 | 0.11145 | 0.21367 |
| band | 0 | 0.11009 | 0.20642 |

For every issue the original fixed-bank weights give an intercept plus twelve probability differences. Evaluate the served offset on that bank on every physically allowed input. Whole-function recovery requires every probability to be within 10⁻¹² of the generating law. The planted partition and its nonneutral coefficients are counted independently of probability recovery.

## Negative and unchanged deployments

| Law | Delay | Certified wins | Ties | Losses | Least favorable seed | Gain, nats | First differing issue | Original first admitted state | Certified first admitted state |
| --- | --- | --- | --- | --- | --- | --- | --- | --- | --- |
| band | 2 | 23 | 1 | 0 | 92500 | +0.00 | — | [[7,8],[7,2,3,8]] | [[7,8],[7,2,3,8]] |
| band | 1 | 23 | 1 | 0 | 92502 | +0.00 | — | [[2,9],[3,7,8,2]] | [[2,9],[3,7,8,2]] |
| threshold | 2 | 0 | 24 | 0 | 92500 | +0.00 | — | [[7,8],[7,2,3,8]] | [[7,8],[7,2,3,8]] |
| stationary | 2 | 0 | 24 | 0 | 92500 | +0.00 | — | [[7,8],[7,2,3,8]] | [[7,8],[7,2,3,8]] |

Cases use withheld loss on all 192 scored issues; positive values favor the certified direct policy. State encodings give feature IDs and grid indices. A null first state means no ordinary growth was served. All seeds and each policy’s original first challenger and first post-onset challenger remain in the case ledger.

[Measured milestone call times](structure_milestone_timing.csv) · [Whole-domain service](structure_service.csv) · [Every opening](structure_openings.csv.gz) · [Review evidence](structure_reviews.csv.gz) · [Same-history choices](structure_displacements.csv.gz) · [Synchronized deployments](structure_synchronized.csv.gz) · [Milestones and censoring](structure_firsts.csv.gz) · [All seed cases](structure_cases.csv) · [Phase denominators](structure_actions.csv)
