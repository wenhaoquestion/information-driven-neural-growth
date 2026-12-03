# What fitting a coefficient changed on the original Round 17 forecasts

On the persistent −0.25 interaction with two-block release, fitted H=8 saved **42.12 population log-loss nats per seed** against coarse H=8 (paired 95% interval 21.24 to 62.99, 19 of 24 seeds lower). Of that saving, 40.05 nats came from the size or sign of the coefficient on the physical tuple each rule actually served, and 2.06 came from its choice of physical tuple or empty. The intervals for those two savings were [22.35, 57.75] and [−3.20, 7.33]. Each rule nominated and eventually served the true tuple on all 24 active streams. [Registered diagnostic](excess_risk_protocol.md) · [Paired contrasts](excess_risk.paired.csv)

**Most of the coefficient saving occurred on other triples.** Coarse versus fitted H=8 spent 88.96 versus 88.54 of the 192 scored blocks per seed serving a non-ABC triple. The coefficient loss on these blocks fell from 131.41 to 96.80 nats, accounting for 34.61 of the 40.05-nat saving. The coefficient loss on ABC fell from 19.62 to 14.17. Thus the contrast includes how strongly each method served a spurious feature. Both methods made their own search and confirmation decisions, so these are contributions along their issued paths. The fine grid, which also permits smaller magnitudes, saved 38.45 nats against coarse H=8 [16.40, 60.50]. [Issued states and issue-level decomposition](excess_risk.issues.csv.gz) · [Paired contrasts](excess_risk.paired.csv)

## The seven paths on the primary law

The first three numerical columns are mean cumulative population nats above Bayes over 192 served blocks. All 24 warm anchors were correct on both clocks. The family's best prediction therefore reached Bayes at both signal levels. The final columns count seeds out of 24 that never newly nominated or never served ABC while its coefficient was nonzero. [Means, counts and intervals](excess_risk.means.csv) · [Individual seed results](excess_risk.seeds.csv)

| Two-block release | Coefficient | Physical identity or empty | Total excess | Never nominated | Never served |
| --- | ---: | ---: | ---: | ---: | ---: |
| Coarse H=1 | 132.39 | 47.05 | 179.44 | 0 | 3 |
| Coarse H=8 | 151.03 | 39.36 | 190.39 | 0 | 0 |
| Fitted H=1 | 76.52 | 43.32 | 119.84 | 0 | 6 |
| Fitted H=8 | 110.98 | 37.29 | 148.27 | 0 | 0 |
| Fine grid H=8 | 111.29 | 40.65 | 151.94 | 0 | 0 |
| Named ABC H=1 | 7.31 | 33.18 | 40.50 | 0 | 6 |
| Named ABC H=8 | 7.26 | 7.59 | 14.85 | 0 | 0 |

Giving fitted search the physical identity in advance reduced H=8 excess by 133.42 nats [106.25, 160.59]. Within the named control, H=8 saved 25.65 [18.14, 33.15] against H=1. Within the full fitted search, H=8 cost 28.43 more than H=1 [−5.61, 62.47]. Thus eventual service of ABC on every stream coexisted with a large cumulative loss. [Paired differences by horizon and search scope](excess_risk.paired.csv)

At their own review openings, coarse H=8 nominated 1,354 times across 24 seeds, with 1.70 nats of population excess per nominated block. Fitted H=8 nominated 1,183 times with 1.36 nats per nominated block. The sums are 96.02 and 67.13 nats per seed respectively. Each proposal was scored once, using its frozen opening coefficient. These opportunity counts differ because the methods ran their own review schedules. [Nomination totals and counts](excess_risk.means.csv)

## Fitted H=8 minus coarse H=8 on each law

Negative total differences favor fitted. All values are mean nats per seed across the complete scored window. The fitted-minus-coarse family gap was zero throughout. [Paired intervals and component values](excess_risk.paired.csv)

| Law | Delay in blocks | Coefficient | Physical identity or empty | Total [paired 95% interval] |
| --- | ---: | ---: | ---: | ---: |
| Weak −0.25 | 2 | −40.05 | −2.06 | −42.12 [−62.99, −21.24] |
| Weak −0.25 | 1 | −65.19 | −3.53 | −68.72 [−90.32, −47.12] |
| Medium −0.625 | 2 | −20.41 | +0.19 | −20.22 [−29.60, −10.84] |
| Medium −0.625 | 1 | −22.40 | +1.89 | −20.50 [−29.34, −11.67] |
| Strong −1 | 2 | −2.54 | +4.22 | +1.68 [−2.99, +6.35] |
| Strong −1 | 1 | −3.54 | +0.23 | −3.31 [−9.74, +3.12] |
| Pulse −0.625 | 2 | −58.71 | +1.80 | −56.92 [−64.93, −48.90] |
| Pulse −0.625 | 1 | −58.39 | +0.76 | −57.63 [−65.80, −49.46] |
| Stationary | 2 | −51.48 | 0.00 | −51.48 [−83.31, −19.65] |
| Stationary | 1 | −70.83 | 0.00 | −70.83 [−102.90, −38.76] |

For the two-block pulse, fitted H=8 cost 0.83 nats more during its 16 active blocks, saved 53.85 after the signal disappeared, and saved 3.90 in the stable prefix. It missed an active nomination on 1/24 seeds and missed active service on 3/24. Both persistent medium and strong laws had zero missed active nominations or service for every audited arm on both clocks. Stationary has zero streams with an active truth. The CSV gives nominal ABC visit counts separately for these controls. [Phase-specific estimates](excess_risk.paired.csv) · [Coverage denominators](excess_risk.means.csv)

## Estimation and checks

For every original scored issue, the calculation holds its warm anchor fixed, integrates Bernoulli risk over all 8,192 equally likely feature/exogenous sign vectors, and multiplies by 64 cases. B is Bayes risk. F optimizes over empty or an eligible triple with coefficient in [−1,1], including both signs. I optimizes the coefficient on the served physical tuple, or retains empty. D uses the actual issued coefficient. Coefficient, identity and family losses are D−I, I−F and F−B. A newly opened nominee receives the same decomposition at its opening issue. For named arms only ABC and empty are eligible. Seed intervals use the 24 seed totals, paired before forming a contrast, with a two-sided Student t interval on 23 degrees of freedom. [Protocol](excess_risk_protocol.md) · [Implementation](excess_risk.py)

The checker reopened all five original archives, verified every input array it used against the source hashes, and reconstructed base, truth, all 322,560 served panels and 131,197 opening nominees. The largest original probability discrepancy was 2.23×10⁻¹⁶. The maximum additive residual was zero in binary64. The smallest component was −1.43×10⁻¹⁴ nats per 64-case block and none was below −10⁻¹⁰. A separate full-cube Newton calculation across 220 triples on each of five designed cases agreed with the parity-compressed bisection solver within 2.23×10⁻¹⁶ nats per case. [Verification receipt](excess_risk.json) · [Full-cube fixture](excess_risk.fixture.json) · [Original ledger specification](../prototype/STUDY_API.md)

The primary realized-label total was −39.21 nats and expected loss on the originally drawn features was −42.18. The integrated −42.12 averages over the full feature distribution conditional on each original state. All three concern the same policies and quantify different sources of randomness. The public holdout supplies observed passage counts without generating probabilities, so this population decomposition applies only to the controlled streams. [Controlled study score table](../prototype/results/tables.md)
