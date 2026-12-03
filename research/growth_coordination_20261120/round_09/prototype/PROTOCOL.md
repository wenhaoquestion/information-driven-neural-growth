# Controlled test of early abandonment

Use seeds 90900–90923. For each seed compare two growing policies on the same stream of 384 warm observations followed by 12,288 scored visits. The primary endpoint is early minus fixed-duration cumulative Bernoulli log loss, separately on each of four registered laws. Negative values favor early abandonment. Record every seed, event and issued forecast. The additional weak-signal diagnostic uses the same seeds and raw draws. [Shared brief](../BRIEF.md) · [Policy API](API.md)

## Input law

Each visit has twelve independently fair binary features. Use Python `random.Random(seed + 1_000_000).shuffle` on IDs 0…11. The first three shuffled IDs define the persistent warm anchor, A and B. A second generator, `random.Random(seed)`, draws twelve consecutive `getrandbits(1)` input values, a thirteenth fair bit selecting baseline logit −0.4 or +0.4, then a label uniform from `random()`. Set z=2x−1. The label equals one when that uniform is below the sigmoid of the generating logit. The warm logit and the first 2,048 deployment logits consist of the baseline logit plus 0.65 times the signed anchor.

| Study | Condition ID | Term added from deployment visit 2,049 |
| --- | --- | --- |
| Primary | parity18 | 1.8 z_A z_B |
| Primary | parity075 | 0.75 z_A z_B |
| Primary | linear18 | 1.8 z_A |
| Primary | stationary | Zero |
| Secondary weak-signal diagnostic | parity035_diagnostic | 0.35 z_A z_B |

All policies receive the baseline probability and binary feature vector before issuing a prediction, followed by the common observed label. The hidden identifiers and onset are used only to generate the stream and analyze recorded outcomes. Across conditions, each seed reuses all raw inputs and label uniforms. An input SHA-256 concatenates, for each chronological row, the eight-byte big-endian baseline probability, twelve unsigned-byte input bits in index order and one label byte. Record warm and complete input hashes separately.

## Paired policies

Both growing policies use the original all-main-effects linear head, scalar AdaGrad step of 0.2, zero warm pair coefficients, cold five-offset tests, four slots and lexicographic cycling over the 66 distinct pairs. Train every already served coefficient on the closing label. At age 64 only, admit a candidate with E₅≥10 and initialize its coefficient to zero. Growing heads use the same 64-visit skip for a previously admitted pair. After filling four slots, stop searching. Every distinct pair is orthogonal on the independent binary cube to the intercept, main effects and every other pair. Raw and initially filtered dictionaries coincide when the filter receives the full cube. This experiment scores the two distinct search trajectories once each.

The fixed-duration policy uses all 64 local visits for each candidate. At each candidate age from 8 through 63 inclusive, the early policy checks E₄, the arithmetic mean of the four nonzero offsets' cumulative likelihood ratios against the currently served head. If E₄≤1/16, discard its evidence immediately, step to the next dictionary slot, and use the next route visit as age one of the next slot. An early abandon cannot admit. The identity E₅=(1+4E₄)/5 holds on every active visit. An unfinished horizon-end probe contributes its partial work and evidence, and remains in the ledger as censored.

Include the original round-eight warm-supervised four-pair head, the all-66-pair head, the main-effects-only head, and the untrained exogenous baseline. The supervised fixed-four comparator ranks pairs by warm-only cold-mixture evidence and replays the same warm rows to train the selected coefficients. Full fits every pair on all warm and deployment labels. All learned heads issue their own forecast before updating. Report absolute cumulative losses as well as paired comparisons against each fixed control. [Round-eight controls](../../round_08/prototype/API.md)

## Endpoints, discovery and work

Report each seed's total, pre-onset and post-onset loss, signed differences, and totals per scored visit. For a paired mean give the approximate Monte Carlo interval mean ±1.96 sample standard errors and wins, ties and losses with a 10⁻⁸-nat tie tolerance. Preserve paired outcomes even when a stronger fixed comparator wins. Report weak-signal results and all misses for each parity regime.

Record every closed candidate test, its start and end visits, duration, pair, E₄ and E₅ in log space and decision. Report abandoned / all closed candidate tests both pooled and per seed. Count ineligible resident skips separately. Preserve active final partial tests and idle final intervals. Count distinct candidates probed and reviewed, repeat tests, correct and incorrect admissions, pre-onset fills, remaining slots, capacity exhaustion and its visit. For the parity regimes distinguish a true pair admitted before onset by chance from a successful post-change admission. All pair admissions under a linear or stationary law are incorrect for the generating relationship.

After onset record the first probe, first fresh probe, first closure and first review of the true pair, each actual early rejection, subsequent attempts and ultimate admission. Keep censored delays null and report how many seeds supplied a delay. Measure admission on its closing label, first service on the next local visit, and first trained influence on the first later forecast with a nonzero estimated coefficient for that pair; classify a trained term available at onset with delay zero. If capacity fills while the true pair is absent, report the resulting capacity-limited miss separately. Use complete and post-onset counts so a changed early stopping calendar that straddles the change remains visible.

As a post-score diagnostic, reconstruct E₅ through the nominal age 64 for each observed early dismissal with a complete following horizon. Compute the five cumulative alternative likelihoods using the recorded served probability at each hypothetical window visit. From a dismissal at age 8–63, the earliest any fresh successor can enter the served set is 64 labels later, after the dismissed window's nominal closing label. Thus the same parent forecast and label sequence is available for this local counterfactual. Record would-have-admitted cases, including which concern the true pair, and count horizon-censored counterfactuals individually. No subsequent roster is reconstructed from this calculation.

Charge actual candidate products, five shadow predictions and evidence writes per probe visit, E₄ checks, cold resets, transitions, hypothesis count, resident work, input accesses and stored state. For the primary pair report signed work differences as early minus fixed duration. A probe ending sooner can redirect the next visit without saving a five-component evaluation. Include warm/full fixed costs and model parameter count separately. Every input bit is materialized in the common synthetic harness. Timing uses independent matched fixtures. [Work definitions](API.md)

## Reproduction

Freeze this protocol, the driver, model sources and public contract before scoring the registered seeds. Store raw warm and deployment inputs, all pre-label probabilities, active candidate and shadow forecast, and the log evidence after each observed active probe visit. Verify the five-offset evidence against the ratio of observed shadow and parent likelihoods. Repeat the first registered seed of each condition and require identical numerical ledgers, state and decision traces. Separate deterministic output from elapsed timing.
