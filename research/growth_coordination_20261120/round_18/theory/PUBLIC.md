# How much could the original Thomas Street forecasts lose?

**The 74.4-nat primary allowance covered every issued prefix.** The lowest feasible cumulative gain against the fixed warm reference was **−37.200 nats** on each clock. It occurred immediately after the August issue with two-month feedback, and after the July issue with one-month feedback. At those points previously settled forecasts had earned zero gain and the entire 37.200 nats was still outstanding. Every one of the 11,662 scored direction-hours eventually had a valid label. The terminal gains were +2.283 and +3.480 nats, respectively. [Original forecast rows](../evaluation/panels.csv.gz) · [Issue and settlement receipts](../evaluation/issues.jsonl.gz)

| Feedback | Arm | Lifetime allowance | Lowest gain floor | Peak outstanding adverse loss | Gain floor after final release |
|---|---|---:|---:|---:|---:|
| Two months | Small | 14.88 | −7.440 | 7.440 | +0.555 |
| Two months | Primary | 74.40 | −37.200 | 37.200 | +2.283 |
| Two months | Large | 297.60 | −127.035 | 127.035 | +3.745 |
| Two months | No reinvestment | 74.40 | −37.200 | 37.200 | +2.283 |
| One month | Small | 14.88 | −7.440 | 7.580 | +0.836 |
| One month | Primary | 74.40 | −37.200 | 37.803 | +3.480 |
| One month | Large | 297.60 | −127.799 | 127.799 | +6.187 |
| One month | No reinvestment | 74.40 | −37.200 | 37.200 | +3.453 |

All four arms reached their lowest floor at the same issue on each clock. A prior settled gain can make the later outstanding liability larger than the worst cumulative shortfall. On the one-month primary path, the July panel earned 1.206 nats before the August issue incurred 37.803 nats of adverse liability. The floor at that issue was −36.597 nats. Permanently missing scored labels contributed zero nats throughout both paths. [Original row liabilities](../evaluation/row_liabilities.csv.gz)

## When exposure changed a forecast

Every scored issue had positive nominal exposure. On the two-month clock the first seven panels served exactly the reference on all **10,174** direction-hours at $\lambda=1$. In August all **1,488** remaining forecasts changed materially. On the one-month clock the corresponding counts were **8,686** exact ties in January–June and **2,976** material changes in July–August. These counts hold for every protected arm. The reference and proposal already agreed on all exact ties. Every nonzero change exceeded the protocol's $10^{-12}$ absolute-probability threshold.

| Arm | Two-month August $\lambda$ | One-month July $\lambda$ | One-month August $\lambda$ |
|---|---:|---:|---:|
| Small | 0.065555 | 0.064957 | 0.066850 |
| Primary | 0.318669 | 0.316075 | 0.324078 |
| Large | 1 | 1 | 1 |
| No reinvestment | 0.318669 | 0.316075 | 0.319088 |

## Original-emission check

For a direction-hour with original reference and served probabilities $r,m$, define the two possible gains $g_1=\log(m/r)$ and $g_0=\log((1-m)/(1-r))$. Positive gain means lower log loss than the reference. The exact cost of its adverse outcome is $w=-\min(g_0,g_1)$. At any point in the original issuance and feedback order the sharp lower bound on cumulative gain is

$$
H=\sum_{\rm released\ valid}g_y -
\sum_{\rm released\ missing}w -
\sum_{\rm outstanding}w .
$$

This includes both directions of each outstanding hour, regardless of which labels eventually arrive. Every unresolved binary outcome can take its adverse value on the registered completion space. A scored issue lowers the floor by each new row's $w$. Releasing a valid row raises it by $g_y+w\geq 0$, and releasing a permanently missing row transfers its unchanged liability to the missing subtotal. Consequently the minimum for a monthly issue occurs after its last row. The floor describes issued forecasts conditional on the feedback already received. Its validity requires no distributional or calibration assumption. [Registered public protocol](../evaluation/PROTOCOL.md) · [Prefix proof](INVARIANT.md)

The checker verifies the numerical receipt and hashes, confirms the 70,112 warm rows per clock were uncharged ties, and prices both outcomes from the original binary64 probabilities with 60-digit decimal arithmetic. Across eight clock/arm paths it checks **186,592** row prefixes at issue and release, including terminal releases, and another **93,296** prefixes in original issue order with eventual valid labels substituted. At each event it reconciles the native free capital against released gains, missing charges, outstanding quotes and discarded positive settlements. The largest individual adverse loss above its stored floating-point quote was $3.83\times10^{-17}$ nat rounded upward. Every prefix test used the actual emitted probabilities and passed with at least 7.44 nats of headroom to the lifetime allowance, to the displayed precision. [Independent checker](check_public.py) · [Dated execution receipt](../evaluation/execution_receipt.json)

Run the standard-library checker from the repository root.

~~~sh
python3 -B research/growth_coordination_20261120/round_18/theory/check_public.py
~~~
