# Jersey City deployment audit

## Source and timing

The published trip histories contain completed records with start and end times. The operator filters staff and test-station trips and rides under 60 seconds. The target therefore concerns recorded qualifying departures. The separately published live feed describes system status. Availability of a live finalized count of qualifying departures immediately after an hour closes needs an operator-side event feed or a latency assumption. An archive supplies event time but little evidence of when records became available. [Operator's data description](https://citibikenyc.com/system-data)

The operator permits analysis and describes a source-material exception for noncommercial reports and studies. Section 2(b) prohibits redistribution as a standalone dataset. Use the operator's download interface, record each archive URL and SHA-256, and retain code and derived analytical outputs. Reproduction should fetch any missing trip-level inputs from the operator. This audit uses no trip-level extracts. [Operator's data policy](https://citibikenyc.com/data-sharing-policy)

New Jersey Executive Order 107 took effect at 9 p.m. local time on March 21, 2020. It supplies an external calendar marker. Seasonality, changes in travel behavior before and after the order, and bike availability can all affect recorded demand. A single-system replay can compare forecasts exposed to the same events. Estimating a pandemic effect or detector delay from a known physical onset requires additional evidence. [Executive Order 107, §26](https://www.nj.gov/infobank/eo/056murphy/pdf/EO-107.pdf)

Independent UTC-hour enumeration gave 8,758 eligible hours in 2019 and 8,782 in 2020, including 1,940 before the order and 6,842 from its effective time. The archive omits time-zone offsets, so the protocol omits both occurrences of the repeated fall 01:00 each year. The next 02:00 has a missing lag. A complete source month can contain hours with zero recorded starts. Zero can reflect low use, lack of bikes or a reporting gap. [Registered source and clock conventions](../evaluation/PROTOCOL.md)

An independent start-month scan confirmed a single exception across 24 ZIPs. The September 2020 archive holds 40,382 September starts plus 13,451 October entries. The source team matched the latter to October records on every field with multiplicity and registered a pre-scoring correction to keep each in-month copy. [Amendment](../evaluation/SOURCE_AMENDMENT.md) · [Archive reconciliation](../evaluation/data/file_month_audit.json)

**How much does the observation clock matter?** Of 323,343 qualifying starts in the 8,782 scored hours, 91,708 (28.4%) had yet to end when their start hour closed. This affected 7,022 hours. If a feed only emitted rides at completion, even with zero reporting delay, the provisional count at closing time would miss the 40-start threshold on 903 hours (10.3%). Among the 8,781 forecasts with an eligible lag, 4,022 (45.8%) would receive a different previous-hour category. These figures use end timestamps only for the observation-clock diagnostic. Serving the historical forecasts as evaluated requires timely departure telemetry and filtering. The comparisons share this assumption. [Aggregate audit](audit_replay.py) · [Source provenance](../evaluation/PROVENANCE.md)

## Decision and interval accounting specified before reviewing scores

Keep every scored hour in each paired total. Give the mean with its denominator, the number of distinct forecasts and deployment promotions, and signed calendar-month totals. A comparison confined to the newly split leaf describes where a difference arose. Use the full deployment to decide its net value. Separate model loss from candidate updates, reset work and storage. The historical totals are exact for the replay. [Round brief](../BRIEF.md)

For uncertainty about the **cumulative conditional expected loss difference on the monitored path**, define $d_t(y)=\ell_{\rm epoch,t}(y)-\ell_{k,t}(y)$ and $D=\sum_t d_t(Y_t)$. Just before the label, let $\mu_t=E[d_t(Y_t)\mid\mathcal F_{t-1},X_t]$. Fix four comparators (lifetime, reset-once, frozen and FTRL), a family error budget of 0.05, and $\rho=1$ nat². For binary outcomes set $r_t=|d_t(1)-d_t(0)|$ and $V=\sum_t r_t^2/4$. For each comparator take

$$D\ \pm\sqrt{2(V+\rho)\log\!\left[80\sqrt{(V+\rho)/\rho}\right]}.$$

Intersect this with $[\sum_t\min_y d_t(y),\sum_t\max_y d_t(y)]$. Identical forecasts give $[0,0]$. Conditional Hoeffding gives a unit-initial supermartingale $\exp(\lambda\sum_t(d_t-\mu_t)-\lambda^2 V/2)$ for each fixed $\lambda$. Mixing $\lambda$ under $N(0,1/\rho)$ and applying Ville's inequality at level $1/80$ gives the displayed two-sided interval. A union bound covers all four preselected contrasts. The construction permits serial dependence and can be wide. Its target is the sum of conditional expectations given the actual past, including preceding model updates. Generalization to another deployment remains an empirical question. [Howard et al., 2020](https://arxiv.org/abs/1808.03204)

| Epoch shared-prior minus comparator | Observed cumulative nats | Simultaneous interval for cumulative conditional expected nats |
|---|---:|---:|
| Lifetime shared-prior | +0.4142 | [−56.83, +56.03] |
| Reset-once shared-prior | +0.6931 | [−10.59, +11.98] |
| Frozen routing with online updates | +0.6931 | [−10.59, +11.98] |
| FTRL | +18.0800 | [−137.92, +221.83] |

Each observed comparison favored its incumbent over the registered horizon. Each interval includes both signs. Across this deployment 510 eligible hours had zero recorded starts. The audit reads the frozen ledger and cached operator ZIPs, verifies archive hashes for the completion diagnostic, and prints aggregate results. [Prediction ledger](../evaluation/predictions.csv.gz)

~~~sh
.venv/bin/python -B research/growth_coordination_20261120/round_03/checks/audit_replay.py
~~~
