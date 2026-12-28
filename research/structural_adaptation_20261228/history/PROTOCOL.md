# Does better evidence from completed tasks pay for a wider search?

Scheduler registration for [#22](https://github.com/wenhaoquestion/information-driven-neural-growth/issues/22). This follows the [proposal in #17](https://github.com/wenhaoquestion/information-driven-neural-growth/blob/cf6d6624310639c0ea1641f6895eacc1b7b451d2/research/growth_coordination_20261120/round_27/offline_20261228/README.md#next-decisive-experiment). No pilot or new outcomes at registration. Only offline simulations. Preserve the earlier [design](https://github.com/wenhaoquestion/information-driven-neural-growth/blob/6a67552749d0a5d50259769230bd957de8aadf28/research/structural_adaptation_20261228/mechanism/PROTOCOL.md) and [configuration](https://github.com/wenhaoquestion/information-driven-neural-growth/blob/6a67552749d0a5d50259769230bd957de8aadf28/research/structural_adaptation_20261228/mechanism/evidence/lock.json).

## Intervention

On each independent deployment use four warm tasks and 96 scored tasks. Inputs form the lexicographic three-sign cube X. Responses are X times a unit direction with fresh fair polarity per task, plus independent standard Gaussian noise per label. Draw the initial direction by normalizing a standard Gaussian three-vector, with probability one half first scaling two uniformly chosen distinct components by 0.12. Each later task resets independently by the same rule with probability 1/16 on **drift** (primary), 1 on **rapid** (control). The sign is resampled even without reset.

- Every task has one balanced calibration cube. Before current labels, select the gate. Fit its decoder on these eight labels alone. Each scored task serves 32 balanced cubes using that fixed fit. Warm tasks have no installation or service. No service feedback.
- After each finished task with a successor, release b additional balanced cubes under that finished task's unchanged teacher. This includes all four warm tasks and the first 95 scored tasks. **Primary b = 1**, baseline 0, diagnostic 4. Histories use nested prefixes of identical draws. Average the 1 + b cubes by vertex within a task, project once per candidate, then update. Supplements never enter current service.
- Pair every arm on the same 48 deployments per law, seeds 0 through 47. Use NumPy 2.3.5 float64, Python 3.12, one thread. Independent PCG64 streams via default_rng([20261228, 22, law, seed, channel]), laws drift 0 and rapid 1. Channels 0–3 respectively generate latent tasks as in #21, calibration noise (100,8), supplements (99,4,8) and service noise (96,32,8). Lock code before issuance. Commit SHA-256 receipts for inputs, code, all choices, all predictions (eight values reused across repeats) and costs before generating service noise. Deterministic separation within a simulation, without organizational blinding. Never expose teacher or reset information to a learner.

## Policies

Use #21's ordered gates. List positive axes, two-literal ANDs by lexicographic pair, i AND (j OR k) by i with j < k, then majorities. First listed sign positive, remaining signs lexicographic with positive first. For event frequency q define h = (indicator − q)/sqrt(q(1−q)). Project z = hᵀy/8. Predict 0.8 z h with the current fit. Initialize each history with its first observation, then move 0.33 of the way to the next. These shared settings are inherited. No new tuning, no charge for the earlier study's sunk tuning. Absolute bills are incremental.

| Arm | Action before seeing current labels |
|---|---|
| W | Search all 25 by historical mean of z² with read and edit penalties. |
| A | Same rule on the first three axes only. |
| G | Legacy greedy axis maximizing history with no edit penalty in planning. Pay all physical edits in the bill. |
| M | As W with the square of the historical signed mean of z. |
| F | Fixed three-input mirror of W. Plan with W's virtual fees, pay three reads per request and zero physical flips. |

Maximize 0.96 times the indicated statistic less 0.025 per supported input and 0.04 per input added or removed since the last serving task. First installation free. First maximum wins. Changes within a support are free. A switch between axes costs two flips. Use all arms at all budgets.

## Accounting and decision

For each deployment record mean squared error L on all 24,576 requests, serving reads R, physical flips E, eight-point projections P and purchased scalar labels H = 792 b. Count work per standalone arm. For menu size K, project K times on each of 99 histories. At b = 0 reuse the current projection from each such batch and pay one extra selected fit on the final task. At positive b pay 96 separate current fits. Thus P = 99 K + (1 if b = 0 else 96). Averaging adds 792 b scalar additions and, for positive b, 792 divisions. Report these without a separate fee. The fit price includes scoring and comparison. Prices are illustrative squared-error units. Fix p = 0.0001 per purchased label, matching the price of one projection as a reference scale. Also report p = 0.

    J(p) = L + 0.025 R / 24576 + (0.04 E + 0.0001 P + p H) / 96

Positive differences favor the second arm. Require all three drift contrasts at p = 0.0001.

1. A1 − W1 tests search at equal evidence. Acquisition charges cancel.
2. A0 − W1 tests buying labels and searching against the original smaller policy.
3. W0 − W1 tests buying labels for the same search.

For each use the mean paired difference across 48 independent whole deployments, sample standard error, wins/ties/losses at absolute tolerance 1e−12 and mean ± three standard errors. These are descriptive simulation bands. All three lower endpoints above 1e−12 support purchase. Any upper endpoint below −1e−12 defeats the joint claim. Otherwise unresolved. Retain the simpler policy unless supported. Abort for incomplete or nonfinite values, mismatched receipts or any mirror discrepancy in choices or predictions. No seed replacement, optional stopping, tuning or budget selection.

## Diagnostics fixed before scoring

Report L and J for all arms and budgets, A versus W, G versus W, M versus W and F versus W at each budget, A0 versus Ab, W0 versus Wb, A0 versus Wb and the difference between the two within-policy gains. Report break-even p for purchases as 96 times the paired mean advantage at zero price divided by additional H. A negative threshold rules out a mean saving at every nonnegative price with these paths held fixed. A mirror-only win measures service cost.

To distinguish opportunity from selection error, after sealing use the previous true direction d only for diagnosis. For reset probability r and v = Xᵀh/8, score each candidate by

    U = 0.96 ((1−r)(vᵀd)² + r ||v||²/3) − 0.025 width.

Report the best W minus best axis U, and for A and W the respective best minus chosen U. This integrates over the next reset, calibration and service with reads charged. It omits edits, search and acquisition, which are billed separately. This generous information benchmark does not identify the cause of a selection error. Report the frequency of wider gates. All diagnostics including rapid are secondary.
