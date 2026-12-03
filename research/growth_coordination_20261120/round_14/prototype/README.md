# What a mutable second slot did after the first interaction disappeared

On the primary synthetic law with a two-block release delay, mutable two-slot editing saved **395.14 nats per seed** against a matched model that protected the first interaction. All 24 paired streams favored mutable editing. The approximate 95% interval for the saving was **380.36 to 409.91**. The conditional expected saving was **398.21 nats** [395.39, 401.03]. The entire difference arose in the final phase, after the original interaction disappeared. The study paired fresh seeds 91400–91423. Each seed contributed all 12,288 scored cases. [Paired results](results/tables.md) · [Seed contrasts by phase](results/seed_contrasts.csv)

**Exact recovery was brief and rare.** All 24 streams served both true interactions during coexistence. All retained the surviving coefficient −CD throughout the final phase. Only one delayed stream ever served −CD alone, for 16 of its 96 final issues. The other 23 were censored at the final issue. All 24 finished with −CD plus an unrelated signed interaction. [Phase recovery](results/seed_recovery.csv) · [Transition times](results/seed_transitions.csv) · [Detailed retirement counts](results/retirements.json)

## Full-window comparison

U denotes +AB and V denotes −CD on disjoint signed-feature pairs. The stable prefix had U. The next 64 blocks followed the middle law, and the last 96 followed the final law. Every one of the 24 distinct warm streams commissioned the correct U under both clocks. Entries below give mutable two minus protected two in cumulative nats per seed. Negative values favor mutable two. Expected loss integrates over each current case label at the issued inputs and realized training history. Intervals use the mean paired difference ± 1.96 seed standard errors.

| Middle → final law | Two-block observed [approx. 95%] | Two-block expected | One-block observed [approx. 95%] | One-block expected |
| --- | ---: | ---: | ---: | ---: |
| U+V → V | −395.14 [−409.91, −380.36] | −398.21 | −409.81 [−424.78, −394.84] | −406.52 |
| U+V → U | 0.00 [0.00, 0.00] | 0.00 | +0.21 [−0.21, +0.63] | 0.00 |
| U+V → U+V | +0.87 [−0.37, +2.10] | +0.56 | +0.82 [−0.31, +1.96] | +0.68 |
| V → V | −739.52 [−784.85, −694.20] | −744.49 | −711.15 [−740.27, −682.02] | −711.94 |
| U → U | +0.88 [−1.62, +3.37] | 0.00 | +0.21 [−0.21, +0.63] | 0.00 |

Mutable two had the lowest mean realized loss on the primary law under both clocks. Under the delayed clock it saved **170.26 nats** against mutable one [151.16, 189.37], **55.73** against the simultaneous 50:50 mixture [44.37, 67.10], and **12.36** against immediate mutable editing [1.31, 23.42]. The original base cost 8,067.07, fixed warm A cost 8,220.96, and fixed warm A+B cost 8,329.38, compared with 6,796.82 for mutable two. Immediate editing beat mutable two on eight seeds, and the mixture beat it on one. [All eight policies at both clocks](results/tables.md) · [Full phase losses](results/seed_scores.csv)

The best control depended on the later law. When the newer term retired, the delayed mixture saved **25.72 nats** against mutable two [15.98, 35.46]. On immediate replacement, mutable one saved **161.20 nats** against mutable two [116.71, 205.69]. With U stationary, fixed A saved **150.52 nats** [110.12, 190.92]. Persistent addition favored protected two by an average 0.87 nats, with 22 exact loss ties and two adverse seeds for mutable two. [Paired seed contrasts](results/seed_contrasts.csv)

## How the original term left service

On the primary delayed law, both gated two-slot policies first served the exact U+V function a median of 10 blocks after the middle-phase change. Immediate editing took 4.5 blocks. Mutable two served the exact middle function on 1,239 of 1,536 issues. After U disappeared, mutable two ceased serving U at its original coefficient in every seed after a median of 5 blocks. It first removed the AB pair at every coefficient after a median of 13.5 blocks. Twenty-two of the first departures from U+V changed the coefficient on AB. Two replaced it with an unrelated term. Every one of these edits retained V.

| Mutable-two final state, pooled over 24 primary seeds | Two-block delay, issues | One-block delay, issues |
| --- | ---: | ---: |
| V alone, the exact law | 16 | 1 |
| V with U at its original coefficient | 116 | 65 |
| V with a different AB coefficient | 280 | 199 |
| V with a term on another pair | 1,892 | 2,039 |
| **All final issues** | **2,304** | **2,304** |

Delayed seed 91418 reached V alone 44 blocks into the final phase. Prompt seed 91410 reached it 48 blocks into that phase for a single issue. Neither clock produced a direct U+V → V installation. Among the delayed controls, immediate editing reached V alone in six seeds, mutable one in 24 and protected two in zero. Mutable one had no middle-phase U+V service. The phase and transition exports retain nonattainment and all exposure. [State and service timeline](results/seed_transitions.csv) · [Primary case archive](results/add_retire_old.npz)

A hindsight check evaluated V alone on the same four released blocks used by each eligible primary final-phase search. V alone had lower rounded historical loss than the actual mutable incumbent at **932 of 1,215** delayed searches. Another neighbor won 928 of those rankings. V alone was nominated four times and qualified once. No search nominated a direct deletion from exact U+V to V. Prompt release produced 1,559 strict historical improvements for V alone, seven nominations and one installation. These counts locate the bottleneck in the recorded procedures. They use knowledge of V solely to evaluate the historical candidate after the run. [Diagnostic and per-seed counts](results/retirements.json) · [Independent diagnostic audit](results/retirements_verification.json) · [Fresh review register](results/reviews.csv)

![Fraction of seeds serving the complete generating function over all three phases](results/service.png)

Each pair product is a distinct Walsh basis function on the full 4,096-input sign cube. Equality of the complete coefficient maps therefore verifies the issued function at every signed input. For the probability mixture, the two independent exogenous base offsets at each signed input imply exact equality to truth only when both member forecasts equal truth. The case ledgers distinguish ID equality, component presence, exact whole function and equality on the observed panel. [Protocol and mixture identity](PROTOCOL.md) · [Cube and service reconstruction](read_ledgers.py)

## Actions, search work and reproducibility

At threshold 0.50 on the delayed primary law, mutable two missed 40,954 of 147,310 positive cases and produced 41,034 false alarms among 147,602 negative cases. Protected two missed 44,055 and produced 44,105 false alarms. Immediate editing missed 40,696 and produced 40,981 false alarms. The three thresholds, all seeds, both clocks and all arms remain in the action files. [Threshold actions](results/seed_actions.csv)

On that same law, mutable two searched a mean 121.6 times per seed, compared with 168.0 for protected two. Its larger neighborhoods required 63,431 candidate states versus 43,859, and 311,360 historical scalar log-loss evaluations versus 215,093. The two learners each retained 5,376 bytes of released history and peaked at 12,136 bytes of numerical arrays. The mixture paid for both of its independent learners, including two warm fits and 10,752 history bytes. At the delayed cut, each gated learner had received 23 warm blocks and scored 390,080 original warm expert-rows. The final warm block first affected the deployed history at its actual release. Later scored issues on the separate serial timing fixture averaged 272.3 µs for mutable two, 193.8 µs for protected two, and 425.0 µs for the mixture (median of three measured passes for each operation). The 6-worker registered study finished in 56.48 seconds. [Full costs and measurement scope](costs.md) · [Native timings](timing.json) · [Runtime receipt](results/runtime.json)

Independent replay reconstructed all 1,920 policy paths and 26,542,080 issued probabilities. It agreed on every winner and strict-improvement decision across 168,010 searches. A few rounded historical losses differed by one unit at the tenth decimal place under the independent arithmetic. All 44,872 fresh reviews and 5,762 installations matched, including 51 terminal qualifications with zero service. These counts cover the three gated standalone heads. The mixture's duplicate member work is charged in its own resource receipts. The clean re-execution reproduced every compressed case archive byte for byte and all nontiming values in the full results JSON. [Independent ledger audit](ledger_verification.json) · [Clean re-execution](reproduction.json) · [Export audit](results/exports_verification.json) · [Reproduction guide](REPRODUCTION.md) · [Portable engine and fixtures](shared_model.zip)

The 2025 Spokane evaluation pinned this same model lock and all three numerical source files. The 45 files in the preceding Round 13 delivery still match their original hashes. [Shared public implementation lock](../evaluation/implementation_lock.json) · [Round 13 delivery](../../round_13/prototype/delivery.json) · [Round 14 delivery](delivery.json)
