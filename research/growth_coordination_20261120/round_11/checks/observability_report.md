# What the hourly forecasts separated on Fremont Bridge

The fixed-specification hourly main-effects model had mean Brier loss **0.039357** in 2023–2024. The monthly calendar model had **0.112315** when its training history extended through the previous month and **0.113201** with one additional month of delay. The three forecasts cover the same 17,529 settled hours and 6,867 events of at least 100 recorded passages. The monthly panels contained 17,540 intended hours, including 11 without a settled label. Every settled timestamp, UTC offset and binary outcome matched the hourly ledger. [Preregistered comparison](observability_protocol.md) · [Registration hash](observability_lock.json) · [Paired results and source hashes](observability_results.json)

| First policy minus second | Direct mean squared-error change | Contribution from between-bin resolution | Contribution from binned calibration | Within-bin remainder change |
| --- | ---: | ---: | ---: | ---: |
| Hourly main minus prompt monthly | −0.072958 | −0.073276 | −0.000863 | +0.001182 |
| Hourly main minus delayed monthly | −0.073844 | −0.073685 | −0.000916 | +0.000757 |
| Delayed monthly minus prompt monthly | +0.000886 | +0.000409 | +0.000053 | +0.000425 |

The five probability bins have boundaries at 0.20, 0.40, 0.60 and 0.80. Resolution measures how far the event frequencies in these bins lie from the overall event frequency. The hourly model put 5,969 hours in the highest bin, of which 97.00% were busy, and 9,820 in the lowest, of which 1.73% were busy. The prompt monthly model put 2,760 hours in the highest bin, of which 93.26% were busy, and 7,405 in the lowest, of which 2.40% were busy. Greater separation of the bin frequencies accounts for most of the cross-clock Brier difference. Both models issued probabilities that varied within each bin. The within-bin term preserves that information when reconciling the direct score. [All bin counts, forecast means and event frequencies](observability_results.json)

| Forecast | Brier loss | Between-bin resolution | Binned calibration error | Within-bin remainder |
| --- | ---: | ---: | ---: | ---: |
| Hourly main effects, updated after each observation | 0.039357 | 0.196667 | 0.000078 | −0.002336 |
| Monthly rolling, through previous month | 0.112315 | 0.123391 | 0.000941 | −0.003518 |
| Monthly rolling, through two months before issue | 0.113201 | 0.122982 | 0.000994 | −0.003093 |
| Monthly frozen, through December 2022 | 0.112863 | 0.122704 | 0.001213 | −0.003929 |
| Monthly frozen, through November 2022 | 0.112611 | 0.122704 | 0.000942 | −0.003909 |

All rows share outcome uncertainty 0.238282. For each row, subtract resolution from uncertainty and add calibration error and the within-bin remainder to recover Brier loss. The remainder equals mean within-bin forecast variance minus twice the mean within-bin forecast–outcome covariance, with weights proportional to bin size. It can be negative. The numerical receipt also gives all 12 hourly policies against the prompt monthly comparator, by year and overall. [Decomposition and all comparisons](observability_results.json)

The hourly main model issued one hour at a time with lag features and immediate feedback. The 72-cell monthly model used only local hour and day class and issued a full month at once. Their gap combines different predictors, models, horizons and feedback schedules. Comparing the two rolling monthly policies holds their other rules fixed. The assumed extra month of delay raised mean squared error by 0.000950 in 2023 and 0.000823 in 2024. In 2023, within-bin changes contributed 0.000796. In 2024, weaker between-bin resolution contributed 0.000829. Pooling the years changes the bin frequencies used in the decomposition. The public release scenarios use archived editions and assumed month-start cutoffs. [Hourly information contract](../evaluation/PROTOCOL.md) · [Monthly information contract](../evaluation/monthly/PROTOCOL.md)

The scorer checked both score identities on every full-period and annual pair. A separate implementation accumulated decimal forecast moments directly from the two published ledgers, including bin populations, and matched all 16 pooled decompositions within 5.6 × 10⁻¹⁷. The 2019–2020 paired ledgers served as a code fixture only. [Scorer](observability.py) · [Independent verification](observability_verify.py) · [2023–2024 receipt](observability_verification.json) · [Fixture receipt](observability_fixture_verification.json)
