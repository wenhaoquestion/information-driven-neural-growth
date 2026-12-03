# Which decision rules were exercised at Chief Sealth?

**No post-cut split was nominated on either clock.** Across 48 scored issues per clock, there were zero split reviews, gate closures, parent fallback opportunities or subsequent split comparisons. Each growing policy searched at every issue. None of its four-block histories contained a valid northbound reading, including the warm histories immediately before the January 2017 cut. No candidate could obtain support in both children. [Every ranking and support count](fit_support.csv) · [All served tree runs](state_runs.csv)

The original guarded and unguarded policies issued exactly the same forecasts within each clock for all 35,056 target hours. Their north-only schedules selected the same 3,490 hours. Their exclusive schedules also agreed on all 3,490 hours and assigned directions. This identifies a zero *paired* loss or hit difference under every possible completion of the missing target readings. The individual policies' accuracy and the mean observed gain per withheld reading remain unmeasured. The 359 selected audit dates contained 8,615 intended hours and zero valid north readings. [Original issue commitments](commitments.jsonl.gz) · [Original schedules](schedule.csv.gz) · [Coverage and source reasons](source/README.md)

## Warm fitting versus deployed growth

The last valid north and south readings were on November 30, 2015. Warm commissioning could use 16,770 accepted northbound hours, including 16 busy and 16,754 quiet hours. On the delayed clock the cut saw 35 released warm months and one pending month; on the prompt clock all 36 warm months had arrived. The pending month had no valid pedestrian readings. The two clocks still used their own original month-specific calendar forecasts, release histories and discount weights. In both cases the fitted root took the lowest allowed offset, −1.5 on the log odds of north being busy. [Commissioning and original histories](commission.json)

| Clock | Released warm grid hours | Known warm north | Discounted loss of zero-offset root | Discounted loss of fitted root | Eligible warm split locations for each greedy tree | Strictly improving warm splits |
|---|---:|---:|---:|---:|---:|---:|
| Delayed | 25,554 | 16,770 | 8.904 | 4.988 | 26 | 0 |
| Prompt | 26,298 | 16,770 | 5.900 | 3.774 | 26 | 0 |

The fixed warm tree and the fixed-topology control each attempted one greedy warm split search per clock. Each considered 3,147 representations including the incumbent and 121 ordered offset pairs for each of 26 predicates. The incumbent retained the best rounded score. Thus there was no warm opening to evaluate at first deployment either. Warm fitting did change the root coefficient relative to the baseline. [Warm and scored rankings](fit_support.csv) · [Native commissioning costs](work.json)

During deployment every threshold-matched growing arm tested 26 root predicate locations on each of 48 issues. All 1,248 locations lacked known A in both children. This excluded 151,008 ordered child-offset pairs per arm per clock. The search retained the incumbent among 11 possible unsplit root offsets on each empty history, totaling 528 ranked representations and zero A scoring rows. The original log(10) gate and the immediate-growth control reached the same root. The two-clock state ledger has 22 rows, one unbroken run for each of eleven deterministic tree arms per clock. The bank and the three alternative calendar estimators retain their own original forecasts and work counts. [Eligibility and original scores](mechanism.json) · [Issue-time work](work.json)

## Closure, fallback and possible future service

The design gave 46 delayed or 47 prompt scored releases a chance to affect a later issue, followed by two or one terminal releases respectively. No case reached the point where the four matched rules could choose a split T, the frozen unsplit refit P or the incumbent I. There were zero pending or discarded split shadows, zero horizon or terminal split dispositions and zero next-issue comparisons. The corresponding CSV files preserve all columns, including the fields for a terminal choice and for a retained incumbent after an actual review. [All reviews](review_service.csv) · [All consumed and retired stages](stage_service.csv) · [Split and fallback service](split_parent.csv)

On fabricated streams, the separately sealed audit exercised ordinary T installations, P fallbacks, I retention with a next-panel comparison, retired shadows, terminal closures without service and the all-missing path. Equality fixtures covered P=I and T=P and the inclusive log(20)/log(10) boundaries. For each consumed split stage the audit checks the identity g(T,I)=g(T,P)+g(P,I), the first admissible closure, all four dispositions and the actual served tree. The synthetic cases verify behavior when those decisions occur. They provide no estimate of their effectiveness at Chief Sealth. [Synthetic tests](test_mechanism.py) · [Pre-output service seal](service_analysis_lock.json) · [Native model contract](../prototype/API.md)

## Observed work and timing

All four threshold-matched arms had zero operating parent forecasts, parent log-loss rows, matched closures, counterfactual dispositions and extra next-issue comparison rows in the target period. They still read original calendar probabilities, routed a forecast to 35,056 hours, maintained a four-release history and completed warm commissioning. On the delayed clock the native root-fitting head peaked at 1,843,858 bytes of numerical state and 3,706,170 bytes of grouped workspace for each threshold-matched arm. Its standalone three-pass timings include the policy's calendar. [Accounting counters](work.json) · [Measured timing and allocation](standalone_costs.json)

| Delayed arm | Scored issue µs/hour including commissioning | Later issue µs/hour excluding commissioning | Scored release µs/hour |
|---|---:|---:|---:|
| Parent-tested with fallback | 0.673 | 0.509 | 0.151 |
| Unguarded with fallback | 0.830 | 0.569 | 0.164 |
| Parent-tested without fallback | 0.805 | 0.653 | 0.165 |
| Unguarded without fallback | 0.774 | 0.549 | 0.167 |
| Previous whole-nominee rule | 0.677 | 0.517 | 0.174 |
| Fixed stump bank | 0.635 | 0.636 | 0.243 |

The timing differences between threshold-matched policies cannot price an exercised incremental comparison here. All four recorded zero such operations. The bank still issued 2,871 expert probabilities per intended hour, or 100,645,776 expert-hour predictions per clock, even though the scored release period supplied zero measured A outcomes. Its delayed native high-water marks were 272,568 bytes of numerical state and 315,440 bytes of grouped workspace. Evaluator storage for empty shadow and review tables is distinct from either live allocation. [Standalone pricing](standalone_costs.json) · [Original execution receipt](execution_receipt.json)

The independent postprocessor reproduced every deterministic A forecast and original warm or scored ranking, verified all five input ledger hashes and the permanent feedback tape hash, and checked the unchanged-tree loss telescopes. Its deterministic products contain 792 rank records, 22 runs, and three header-only review, stage and split–parent tables. [Verified output counts and SHA-256s](mechanism.json)
