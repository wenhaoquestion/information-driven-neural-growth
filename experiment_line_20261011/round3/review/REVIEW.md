# Independent review of round-three compact controls

Status: completed. Protocol, implementation, development selection, locked pilot, final metrics, accounting, final reports and rendered figure have been independently reviewed. The reviewer authored no scientific experiment code, selected no hyperparameters or thresholds, and writes only this review directory. This is an independent-agent internal review, not external replication.

## Prospective scope and fairness

The prospective concerns and protocol assessment are in [PROSPECTIVE_REVIEW.md](PROSPECTIVE_REVIEW.md). The frozen study separates conditional growth-path value at a discovered width from independent compact architecture selection. Both digit tests were exposed before this round. New results remain exploratory, even when saved behind hash locks or paired over eight optimization seeds.

Q1 provides six exact discovered widths with three initial rates, two schedules and four stopping choices on two training-side seeds. All 72 complete tuning trajectories are paid, including tails beyond a selected earlier checkpoint. Pilot stopping is globally fixed from these development results. Its richer schedule/stopping search is not equal to the archived dynamics' eight rate-tuning trials. Scratch-only comparison is conditional on knowing the architecture and cannot alone establish an end-to-end discovery advantage.

Q2 independently allocates a fixed 22,309,159,085-unit search ceiling across widths 8/12/16/24/32 and three cosine rates. It promotes the two best initial 30-epoch pairs in frozen order and selects only from actually observed development checkpoints. Its possible early ranking mistakes and omitted constant schedule are limitations. Equal work is not equal trial count or exhaustive tuning. All rejected trials must remain in one-off and amortized accounting.

## Preservation and source boundaries

`audit_prior.py` verifies all 558 round-one and 739 round-two manifest entries with no differences. `audit_training.py` checks frozen protocol/split/source hashes and their saved source copies. After smoke, the runner's only source change adds the transitive `adaptive_original.py` dependency to the hash inventory. The earlier smoke snapshot is preserved and its numerical code is unchanged. Expanded search, tuning, pilot and selection sources agree.

One premature invocation of the selector before tuning finished failed with `FileNotFoundError`; its failure JSON and stdout are preserved. It produced no selection or model and was rerun after completion. This is an orchestration failure, distinct from the zero failed training trajectories.

## Independent execution and saved-data checks

`audit_resume.py` executes a small synthetic case. It observes the actual input/label arrays passed to 240 gradient calls, comparing them with independently generated minibatch permutations. Uninterrupted 60 epochs and resumed 30+30 epochs produce bitwise-identical complete parameter, moment, variance, coordinate-age, identity and counter states, identical checkpoint states, and equal ledgers. The saved fixed32 constant60 smoke state also matches every archived state array bitwise. This tests implementation fidelity, not new scientific evidence. Its 41,793,356 proxy units and 0.055 seconds are extra audit overhead.

`audit_training.py` checks all 136 completed saved records: 2 smoke runs, 38 budget-search segments, 72 conditional tuning runs and 24 unique pilot models. It independently reconstructs all 427 development checkpoint CE and accuracy values from saved parameter arrays, with exactly zero discrepancy. It reconstructs per-minibatch cost formulas, initialization and evaluation costs, cumulative versus segment ledgers, all epoch rates/stream hashes, dimensions, parameter counts, state bytes, coordinate ages and update counters. Eight resumed search segments preserve all earlier history and state checkpoints. Pilot checkpoint feedback does not change globally selected stopping.

Q2's initial 30 trials cost 16,207,867,128 units. The reconstructed frozen survivors are width24/rate.03 and width32/rate.03. All affordability decisions and saved segment costs agree. Total search cost including selection is 22,233,356,020, below its cap by 75,803,065. Primary compact and secondary minimum-CE choices coincide at width24, rate.03, cosine120, epoch120. This choice is at the largest rate and stopping horizon; it is the declared budgeted result, not evidence of exhaustive optimality.

Q1's development-selected choices reconstruct exactly: width13 .03/cosine/120; width14 .01/constant/120; widths15/16 .03/cosine/90; width17 .01/constant/120; width20 .03/cosine/90. Four of six rates reach the upper grid boundary; three stopping choices reach the horizon. The competence qualification must remain in interpretation. Total Q1 trajectory cost is 134,884,584,288 plus separately recorded selection arithmetic.

The 48 requested pilot aliases deduplicate to **24** unique fitted states. Every scratch alias depends on its exact archived dynamic width and the frozen corresponding configuration. Reuse when widths/configurations coincide does not add independent evidence. Both grid aliases refer to the same models. All 75 pilot lock entries, source hashes and protocol/selection hashes pass before the parent's evaluator is allowed to score the exposed test.

## Pre-evaluation handoff

At the pre-evaluation handoff, metric reconstruction and full report accounting remained pending. No implementation or lock blocker was found. The completed checks are recorded below.

## Independent exposed-test reconstruction

After the parent evaluator completed, `audit_evaluation.py` rechecked every lock and reconstructed CE/accuracy directly from all 24 new model arrays and the 24 reused cached/screened/grow-only reference arrays on all 3,498 official test examples. Every value agrees exactly. This is repeat observation of an exposed benchmark; it adds no fresh confirmation.

The primary same-width scratch-minus-screened CE difference is +0.007131768, with descriptive paired-t interval [-0.028351989, +0.042615525]. The upper endpoint does not satisfy the frozen +0.005 criterion. Exact width/parameter/inference equality holds per seed. Standalone scratch fitting costs 68.1136% of screened fitting after consistently adding archived separate development evaluation to its production ledger. Using the raw production-only denominator would give 68.1764%; that small denominator difference is explicitly reconciled.

Fixed16 minus screened has CE difference +0.030907805, interval [-0.005797935, +0.067613545]. It meets the 110% mean-width requirement (ratio 1.075630) but not the CE criterion. The independently selected width24 grid point has CE difference +0.021187609, interval [-0.007080866, +0.049456084], width ratio 1.613445, and therefore also fails the compactness criterion. Primary and secondary grid choices are identical, not separate evidence. These fixed controls have greater mean accuracy, but accuracy cannot replace the prospectively primary CE endpoint.

Wide intervals crossing zero and +0.005 support neither confirmed equality nor proven dynamic superiority. The compact-control results do not erase the observed dynamic CE/size tradeoff under this policy. They also do not establish that its growth trajectory is generally useful, particularly with richer fixed-model tuning, rate/horizon boundaries, only two tuning seeds and an exposed test distribution.

## Independent total-cost reconstruction

`audit_accounting.py` reconstructs every report mean, interval, ratio, frozen criterion flag, archived tuning sum and amortization scenario from saved records. It confirms 208,401,665,520 metered new work units: 205,437,236,448 training/selection plus 2,964,429,072 exposed-test evaluation. This stays below the declared 300-billion soft budget. There are 136 execution segments from 128 fresh training starts, including eight resumed search segments, and 24 unique pilot models behind 48 aliases. Research/audit/plot/orchestration overhead is separate and is not claimed to be fully metered.

All 56 historical Pendigits rate trials sum to 148,556,475,173 units. Method-specific totals are separately retained; screened alone is 22,309,159,085. Conservatively charging all eight Optical screen-development trials adds 41,289,246,033 to screened-method development. This allocation must be shown as a sensitivity distinct from a task-only regime where prior method development is sunk. It is not a hidden extra per-fit cost or an exact valuation of research labor. `accounting_audit.json` independently supplies task-only scenario totals for M=1,10,100 as well as validating the report's conservative scenarios.

The six-width scratch tuning suite costs 134,884,584,288 trajectory units plus 8,640 selection units. Its complete actually executed research cost cannot disappear when displaying a hypothetical on-demand per-width deployment policy. The analysis correctly keeps this suite separate from Q2's independent search and records both expected one-width and observed-width-union scenarios. Discover-once/reuse and rediscover-before-every-fit are distinct assumptions with distinct formulas. Repeated retraining after a fixed width/config is selected amortizes search; repeatedly fitting a dynamic algorithm still pays structure discovery each run. Actual historical/current wall times are descriptive and are not a controlled speed benchmark.

## Review decision

No data, implementation, source-lock, selection, metric or arithmetic blocker remains in the executed compact-control study. Its negative or uncertain results are preserved: competent controls under the declared search do not meet the primary CE/compactness criteria, and the evidence does not justify the conditional premise that fixed compact training has erased every dynamic tradeoff. Equally, it does not prove growth-path value or justify costly scaling. The appropriate conclusion is a bounded unresolved tradeoff on this exposed task, with all discovery/tuning costs visible, and at most a minimal separately planned independent evaluation if a concrete compact CE/inference objective warrants it. Continued optimization against these two test sets would remain exploratory and cannot deliver confirmation.


## Final prose and figure consistency

Read the final English report, Chinese decision and reproduction index. Their rounded tables, primary differences and intervals, failed CE/compactness criteria, cost regimes, explicit reuse assumptions, boundary limitations, preserved orchestration error and exposed-benchmark language agree with the audited records. The reports retain accuracy separately, do not convert failure to show fixed-model consistency into proof of dynamic superiority, and propose no automatic further experiment. The on-demand-width scenario is labeled hypothetical/conditional while the full six-width executed suite remains charged in the research ledger. The newly explicit screened task-only scenario independently satisfies its formula and contrasts correctly with the conservative historical-development regime.

Inspected the final PNG after annotation repair. Panel B labels are legible inside the axes, and panel D now shows both screened cost regimes explicitly. Per-seed CE points, fitting bars and accounting curves match the saved summaries. Timing figures retain their descriptive qualification. Final preservation verification again passes all 558 round-one and 739 round-two manifest entries. No required numerical, fairness or interpretation correction remains.
