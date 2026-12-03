# Where protected growth gained or lost against one-slot repair

Under the primary additive change and the two-block delay, protected growth saved **859.34 nats per seed** against single-slot repair (paired 95% Monte Carlo interval −873.79 to −844.89). The value of simultaneously serving the warm term and the selected residual was **−867.89 nats** (−882.11 to −853.66). Using only the choices from the growth path cost **+8.55 nats** against repair (−12.51 to +29.60). Simultaneous service improved all 24 seeds. [Frozen identity](coexistence.md) · [Controlled registration](../prototype/PROTOCOL.md) · [Seed, clock and exposure results](coexistence_synthetic.json)

Let A be the fixed warm term, B the residual currently in service and R the entry served by repair. For each issued case, the diagnostic C serves B when B is occupied and A otherwise. The service column below subtracts the loss of C alone from the loss of A+B. The choices column subtracts the loss of R from the loss of C. The two signed columns sum to protected minus repair within **each seed**, with each arm's actual common base and observed labels. C inherits the choices from the protected learner. [Identity and boundary checks](coexistence.py) · [Archive adapter](coexistence_synthetic.py)

| Shift | Delay, blocks | Two-slot service, nats/seed | One-slot choices, nats/seed | Protected − repair, nats/seed | Cases with both slots occupied | Protected wins / ties / losses, seeds |
|---|---:|---:|---:|---:|---:|---:|
| Keep +AB, add −CD | 2 | −867.89 | +8.55 | −859.34 | 237,696 | 24 / 0 / 0 |
| Keep +AB, add −CD | 1 | −883.99 | +12.70 | −871.29 | 241,344 | 24 / 0 / 0 |
| Replace +AB with −CD | 2 | +907.28 | −22.45 | +884.83 | 237,504 | 0 / 0 / 24 |
| Replace +AB with −CD | 1 | +918.07 | −19.70 | +898.37 | 241,728 | 0 / 0 / 24 |
| Reverse AB | 2 | +1,862.26 | +2,343.81 | +4,206.07 | 144,192 | 0 / 0 / 24 |
| Reverse AB | 1 | +2,135.05 | +2,150.50 | +4,285.55 | 166,400 | 0 / 0 / 24 |
| Remove AB | 2 | +164.80 | +895.87 | +1,060.67 | 38,848 | 0 / 0 / 24 |
| Remove AB | 1 | +170.85 | +909.81 | +1,080.66 | 41,984 | 0 / 0 / 24 |
| Stationary +AB | 2 | −31.85 | +39.07 | +7.22 | 6,848 | 0 / 16 / 8 |
| Stationary +AB | 1 | −16.95 | +21.20 | +4.25 | 3,520 | 0 / 15 / 9 |

Each row represents 24 seeds and 294,912 scored cases. All 24 warm choices matched +AB on each clock, and each seed reused the same warm prefix across laws. The two clocks allowed 23 and 24 arrived warm blocks at commissioning, respectively. The audit independently ranked those warm scores against the original base, checked the full entry IDs and legal residuals, and reconstructed both served probabilities. The largest difference from either issued probability across all 240 seed–law–clock paths was 1.12 × 10⁻¹⁶ or less. The adapter also verified signed curvature and its absolute bound on every scored case. [Numerical receipt](coexistence_synthetic.json) · [Published ledgers](../prototype/results/controlled.json)

On the primary law, all of the total net benefit came from cases with both slots occupied. Protected growth had lower, equal and higher loss than repair on 161,306, 57,538 and 76,068 cases, respectively. Growth also beat the fixed warm anchor by 853.13 nats and the fixed warm two-term control by 936.77. Selecting the residual immediately achieved 7.74 fewer nats than gated growth. The study thus shows a benefit from serving the two coexisting interactions and leaves the fresh gate behind immediate selection on this endpoint. [Control comparisons and conditional exposures](coexistence_synthetic.json)

When −CD replaced +AB, the shadow's choices beat repair by 22.45 nats per seed on the delayed clock. Keeping +AB alongside the residual cost 907.28 nats and reversed that result on every seed. With AB reversed, the protected residual dictionary excludes the anchor's own coordinate pair, so it cannot install −AB there. Even on the 150,720 cases with at most one occupied slot, protected growth lost 1,585.55 nats per seed aggregated over the full cohort. On stationary +AB, adding A to the shadow's B-only prediction improved that diagnostic comparison. The actual growth policy still lost in all eight seeds that opened a residual and tied on the other sixteen. A favorable service component in isolation does not establish that admitting the residual improved on keeping the original A. [Per-seed attribution](coexistence_synthetic.json) · [Model contract](../prototype/API.md)
