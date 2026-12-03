# Growing a second interaction factor

With a persistent warm interaction AB and a new disjoint interaction CD, adding a factor after a qualifying test saved **391.61 nats per 12,288-forecast stream** against training two dense factors from the first warm row. The paired 95% interval for the saving was **270.22 to 513.00 nats**, with 23 wins in 24 seeds. Of that mean saving, 389.88 nats accrued after the change began. The earlier four-slot exact explicit-pair grower achieved the lowest mean loss on both disjoint shifts. [All ten controls and paired contrasts](results/tables.md)

## Registered primary comparison

All streams had 384 warm labels from the same rank-one-representable law. The AB coefficient was +1.2 from the first warm row. The warm logit also contained a signed ±0.4 offset and a separate main effect of 0.65. Each change began at scored visit 2,049. Each row below includes all 24 seeds and all 294,912 scored forecasts per arm. Negative differences favor the selected singleton factor installed at a qualifying review. Intervals are approximate, seed-paired 95% Monte Carlo intervals. Shared inputs and pre-onset labels couple the laws.

| Change | Selected mean nats | Dense rank two | Selected − dense [95% interval] | Wins / ties / losses | Born / censored |
| --- | ---: | ---: | ---: | ---: | ---: |
| Strong disjoint CD, −1.2 | 6,049.97 | 6,441.58 | −391.61 [−513.00, −270.22] | 23 / 0 / 1 | 24 / 0 |
| Weak disjoint CD, −0.6 | 6,418.13 | 6,569.98 | −151.85 [−186.16, −117.55] | 23 / 0 / 1 | 24 / 0 |
| Linear C, +1.2 | 5,979.30 | 5,986.04 | −6.74 [−9.52, −3.95] | 21 / 0 / 3 | 15 / 9 |
| Reverse AB to −1.2 | 6,648.34 | 6,847.95 | −199.61 [−236.25, −162.97] | 23 / 0 / 1 | 24 / 0 |
| Stationary AB | 6,494.64 | 6,501.94 | −7.30 [−10.09, −4.51] | 21 / 0 / 3 | 15 / 9 |

On the strong change, installing the same blind singleton at the deployment cut incurred 68.58 more nats than waiting for the gate. Keeping rank one incurred 1,037.14 more. The dimension-normalized exhaustive control incurred 52.80 more. The earlier exact four-slot explicit grower saved a further 37.17 nats versus selected birth [11.30, 63.04] and won 19 of 24 seeds. On stationary data, keeping rank one had lower mean loss than selected birth by 1.02 nats, with a paired interval spanning zero. All regimes include the same six pre-onset gates on the coupled prefix. The stationary arm produced 15 births while the generating law remained unchanged. Two confirmations hit the already-present AB. [Seed-level losses and unconditional denominators](results/seed_outcomes.csv)

## What the comparison at the same birth shows

The selected factor, blind factor and single explicit pair qualified on exactly the same visits on every stream. Their prefix losses, including their first subsequent issued forecasts, were identical. All loss differences among these three arms therefore came after the added parameters had received a training label. On the strong shift selected birth saved 38.49 nats versus the blind anchor [9.46, 67.51], with 17 wins, three ties and four losses. Selected chose an endpoint of CD on 17 of 24 seeds, compared with four for blind. This is evidence for the chosen anchor under this generator and frozen initialization. [Actual gates and issued probabilities](results/seed_gates.csv)

Against adding the one confirmed pair, selected factor birth saved 213.66 nats on average on the strong change [31.34, 395.98] while winning only **six of 24 seeds**. The following post-run breakdown uses the observed confirmation and the known generating law. Its groups describe where the unconditional result came from.

| Strong-shift gate | Seeds | Selected − explicit, mean nats | Selected wins vs explicit | Selected − blind, mean nats |
| --- | ---: | ---: | ---: | ---: |
| Confirmed the new CD after onset | 17 | +43.86 | 0 | −61.04 |
| Opened before onset | 6 | −794.79 | 5 | +36.91 |
| Opened after onset on another pair | 1 | −1,104.58 | 1 | −107.47 |

When the gate identified the changed pair, a zero-initialized coefficient on exactly that product learned it more efficiently on these streams. Explicit also won all 17 correctly confirmed weak-CD cases (37.07 nats on average) and all 17 correctly confirmed AB reversals (49.22 nats). A single explicit birth commits that seat to its confirmed pair. A new factor can later learn other pair coefficients, including after an early or misplaced gate. Only the full 24-seed comparisons above estimate aggregate predictive performance for the registered design. [All seed events, paired losses and post-birth windows](results/controlled.json)

## The forecasts actually issued

The common gate trained its incumbent on the closing label before installing the new parameters. All 102 observed law-by-seed births had an observed following forecast. At that first subsequent visit, each of the three matched heads issued exactly the rank-one probability and retained its two effective coefficients. All three issued probabilities different from the untreated rank-one model at the **second** subsequent visit in every one of those 102 cases. The other 18 streams, nine linear and nine stationary, retained the rank-one forecast through the entire horizon. Across arms this verifies 360 complete matched prefixes. [Interleaved boundary fixture](birth_fixture.json) · [Independent ledger verification](ledger_verification.json)

For example, strong-shift seed 91101 confirmed at visit 2,240. At visit 2,241 rank one, selected, blind and explicit all issued 0.683584958. At 2,242 their actual probabilities were 0.528585945, 0.533031906, 0.526561150 and 0.542621765, respectively. The full ledgers preserve the probabilities and labels without rounding. On the strong shift there were 249,984 actual post-birth forecasts per matched arm, within the 294,912 primary forecasts. All 24 seeds contribute to the primary even where post-birth exposure is zero in the other laws. [Birth dates, first two issues and unconditional differences](results/seed_gates.csv)

At threshold 0.50 on the strong shift, selected produced 146,917 alarms versus 146,469 for dense rank two among 294,912 forecasts and 147,118 positive outcomes. There were 12,994 upward switches and 12,546 downward switches. False positives fell from 38,364 to 35,541 and misses from 39,013 to 35,742. All three registered thresholds, and their event and nonevent denominators, are available for every seed and model. [Actions by seed](results/seed_actions.csv)

## The coefficients that served those forecasts

For a pair (i,j) the effective logit coefficient is the sum of vᵢvⱼ over active factors, plus any separately trained weight on the pair. The plot averages each issued model's effective AB and CD coefficients over **all 24 seeds**. The vertical line marks the first changed outcome. It includes early births, incorrect gates and the original warm coefficient.

![Mean effective AB and CD coefficients over all seeds, before and after the strong and weak disjoint changes](results/effective_coefficients.png)

On the strong change at visit 2,560, mean CD coefficients were −0.598 for selected, −0.205 for blind, −0.614 for explicit and −0.009 for dense rank two. On the final issue they were −1.201, −1.199, −0.897 and −1.027, against a generating coefficient of −1.2. The mean selected AB coefficient on that final forecast was +1.198. The weak change ended with selected CD at −0.587 and dense rank two at −0.329, against −0.6. These differences describe the registered optimizer and horizon. A dense rank-two architecture can represent both disjoint interactions. [Checkpoints by seed, arm and visit](results/coefficient_checkpoints.csv)

## Cost of the decision

On the strong change, each of the three matched heads processed a mean 1,872 active search labels per seed, with 66 scores updated per active label. Each incurred 123,552 pair-score updates, 9,360 cold component forecasts and 1,836.25 ranked candidates on average. The score tables stopped updating at birth. The earlier four-slot exact grower continued searching for additional admissions and processed 780,560 pair-score updates per seed. The selected arm used 2,212 peak numeric array bytes per route, including the eligible ID table, scores, mask and selected endpoint assignments. Fixed dense rank two used 496 bytes, and rank one used 304. Deployment retained the selected arm's search arrays after stopping further statistic updates. Relative to dense rank two it saved 27,072 lifetime factor-coordinate updates per strong-shift seed. Each censored stream, by contrast, paid for all 811,008 exact score updates. [Lifetime costs and denominators](costs.md) · [Per-seed accounting](results/resources.json)

On a separate two-route fixture the median commissioning times were 5.82 ms for selected and 16.85 ms for dense rank two. Selected took 17.44 µs per forecast and 23.78 µs per update, compared with 12.84 and 21.61 µs for dense rank two. These elapsed measurements come from three rotated serial passes on this host. The fixture had one birth and one untriggered route. The receipt separates time spent before and after local birth and measures transient allocations on a separate pass. [Timing and allocation receipt](timing.json)

## Reproduction and evidence

The shared numerical contract and the interleaved fixture were published before registered scoring. The independent verifier regenerated 120 input streams, all 480 search histories and every one of the 1,080 learned trajectories. It recomputed 14,745,600 forecasts and 29,491,200 AB/CD coefficient values, including the supplied-base series. Maximum discrepancy was 1.77×10⁻¹³ in probability and 1.62×10⁻¹³ in coefficients. Every gate date and endpoint matched. [Reproduction instructions](REPRODUCTION.md) · [Independent receipt](ledger_verification.json) · [Portable evaluation bundle](shared_model.zip)

The [full controlled JSON](results/controlled.json) indexes five original row-level ledgers and their SHA-256 digests. [Strong disjoint](results/strong_disjoint.npz) · [Weak disjoint](results/weak_disjoint.npz) · [Linear C](results/linear_c.npz) · [AB reversal](results/reverse_ab.npz) · [Stationary](results/stationary.npz)
