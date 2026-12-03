# Cost-capped one-step bank study

The primary question is whether changing which experts the bank serves lowers cumulative log loss when a new association is concentrated in one feature. The diffuse and stationary controls measure what the same policy pays when a single new expert is a poor target. All inputs are synthetic. No public-trial rows or labels enter the study.

## Data and endpoints

Use all 16 seeds from 90600 through 90615, with 384 warm and 3,072 scored visits per seed and condition. Generate 16 independent binary features. Select hidden columns by shuffling the ordered feature indices with Python's `random.Random(seed + 1000000).shuffle`. The first column in the permutation carries the persistent warm signal and the second carries the selective new signal. The model sees feature values and the historical labels. The evaluation harness alone knows the permutation.

Use an independent `random.Random(seed)` for observations. For each visit draw 16 bits with consecutive `getrandbits(1)` calls, one more bit determining an exogenous base logit of −0.4 or +0.4, and an independent uniform with `random()`. Write each signed feature as z = 2x − 1. The warm label is one if the uniform falls below the logistic transform of the base logit plus 0.65 times the signed warm feature. This gives the warm selector a real signal and changes the position of the useful features across seeds. All three conditions reuse the raw feature draws, base logits, uniforms and warm labels within a seed.

| Scored condition | Addition to the warm data-generating logit |
| --- | --- |
| Selective | 1.8 times the signed selective feature |
| Diffuse | 1.8 times the sum of the 15 signed non-warm features divided by √15 |
| No new signal | Zero |

The selective and diffuse additions have the same population variance. The underlying warm relationship persists throughout all cases. The stationary condition can still reward a well-chosen fixed subset.

## Fixed resource ceiling and selection

Use one warm route and the same five offsets (−2, −1, 0, 1, 2) as the original one-step bank. Train the incumbent and both sides of all 16 features on the 384 warm rows. Rank the features by warm integrated log likelihood summed over both sides, breaking ties by lower feature index. The fixed comparator allocates its four slots to the top four before the first scored observation and keeps updating those experts. The adaptive arm starts from the top three; its fourth slot pays to forecast and update one rotating challenger. Use blocks of 64 observations per route and a promotion margin of ln(10) over the weakest resident's block log likelihood. Use the published reset and challenger order. The full arm uses all 16 candidates in the original FixedBank. Keep all choices for all three conditions. [Model interface](API.md)

The common hard ceiling for adaptive and fixed is four candidate forecast evaluations and four selected-side candidate updates per visit, plus their common incumbent. Verify the measured totals for every policy. Count the challenger's forecasts and updates within these totals, report them separately, and also report reviews, promotions, ranking, mixture work, retained array bytes and common warm work. Report the full-bank costs on the same scale. Distinguish equal candidate-work budgets from differences in actual selection arithmetic, occupancy and elapsed time. Preserve the policy's full cost dictionary both at commissioning and after scoring. Record the maximum retained array bytes seen at commissioning, at each review boundary and after the final update. All scored visits reach one route, so these boundaries include each possible change to the expert allocation.

Score the probability issued before each label is supplied. The primary contrast for each seed is adaptive minus warm-selected fixed cumulative binary log loss, in natural logarithms, summed over every scored visit. Report all seeds, the arithmetic mean of paired differences, mean ± 1.96 paired-seed standard errors, and counts of wins, ties and losses with a 1e−8 nat tie tolerance. Report cumulative and per-visit losses for all arms, including the full bank and the bare exogenous base, plus adaptive minus full and fixed minus full. Report each paired difference per scored visit. Under the lead's descriptive convention, the adaptive bank approaches the full bank when mean adaptive minus full loss is ≤0.001 nat per scored visit. The intervals describe Monte Carlo variability across these synthetic streams. [Round brief](../BRIEF.md)

## Reproducibility

Record the ordered SHA-256 digest of input base probabilities, bits and labels and of each policy's scored binary64 forecasts. Each input row contributes the base as eight big-endian bytes, then one byte per feature in index order, then one byte for the label. Each scored forecast contributes eight big-endian bytes. Record the source hashes for this protocol, the implementation, original bank dependencies and the driver at scoring. Repeat the registered runs and require the same predictions, selected feature sets, measured costs and losses for a deterministic replay. A changed protocol or model requires a distinct freeze before scoring. Retain every registered run and all disappointing results.
