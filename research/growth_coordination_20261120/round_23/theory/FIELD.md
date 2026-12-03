# Field switch totals by site and release clock

On Fremont Bridge, the delayed parent-tested rule lost **2.759800 nats** relative to the unguarded rule on 4,775 measured withheld hours. Both prefix orders assign −3.557841 nats to the first three issues and +0.798041 nats to later issues. On Thomas Street, the delayed rules issued identical A forecasts and tied exactly on 4,125 measured withheld hours. The largest difference between prefix orders occurred on the prompt Thomas clock. Both orders recover the same +15.796809-nat gain, but 17.451347 nats shift from later issues to the first three when changing from U prefixes to G prefixes. [Fremont original results](../evaluation/fremont/results.json) · [Thomas original results](../evaluation/thomas/results.json)

Fremont is the fresh historical window for resource `65db-xm6k`, warmed in 2013–14 and assessed in 2015–16. A is `fremont_bridge_sb` and B is `fremont_bridge_nb`. These identifiers name pathway counters. Thomas is the transfer site for resource `t8i6-tipf`, warmed in 2022–23 and assessed in 2024–25. A is `pedestrian_northbound` and B is `pedestrian_southbound`. A busy hour records at least 25 passages on A. Each site contributed all 24 assessed calendar months. Every month had measured withheld A outcomes. [Field registration](../evaluation/OUTCOMES_PROTOCOL.md)

## Endpoint and attribution

Every gain is unguarded A loss minus guarded A loss on the same measured withheld readings, in nats. “Near” covers the effective issue and the next two original issues. “Later” covers the rest of the suffix. The final column subtracts the U-prefix allocation from the G-prefix allocation. Entries are rounded after summation.

| Site and clock | Quiet gain | Busy gain | Native endpoint | G prefix near / later | U prefix near / later | Difference near / later |
|---|---:|---:|---:|---:|---:|---:|
| Fremont, delayed | +4.221030 | −6.980830 | −2.759800 | −3.557841 / +0.798041 | −3.557841 / +0.798041 | 0 / 0 |
| Fremont, prompt | +3.919076 | −7.041837 | −3.122761 | −1.413614 / −1.709147 | −1.689733 / −1.433027 | +0.276120 / −0.276120 |
| Thomas, delayed | 0 | 0 | 0 | 0 / 0 | 0 / 0 | 0 / 0 |
| Thomas, prompt | +12.297763 | +3.499046 | +15.796809 | +15.545271 / +0.251538 | −1.906076 / +17.702884 | +17.451347 / −17.451347 |

Fremont had 2,201 quiet and 2,574 busy withheld readings. Thomas had 2,532 quiet and 1,593 busy. Each order's near and later totals reproduce each original class gain separately. In prompt Fremont the near difference of +0.276120 comprises **−2.921644 quiet** and **+3.197764 busy**. In prompt Thomas the near difference comprises **+17.526191 quiet** and **−0.074844 busy**. The later difference has the opposite sign for each class. Both delayed clocks have zero order difference in each class. [Fremont delayed](../evaluation/fremont/switches/delayed/summary.json) · [Fremont prompt](../evaluation/fremont/switches/prompt/summary.json) · [Thomas delayed](../evaluation/thomas/switches/delayed/summary.json) · [Thomas prompt](../evaluation/thomas/switches/prompt/summary.json)

The delayed Fremont result has one differing switch in each order. Prompt Fremont has two in each order. Thomas delayed has none in either order, including all zero-contribution months. Prompt Thomas has four on G prefixes and three on U prefixes. The exact Thomas delayed tie is supported by zero changed A forecasts across all **17,540** issued hours as well as the positive held-out denominator. For comparison, two prompt Fremont months, August 2015 and April 2016, had zero measured withheld gain even though the arms changed their A forecasts on 240 and 216 calendar hours respectively.

## Controls and missing observations

Each cell below gives the measured withheld loss followed by the competition rank among all nine arms. Smaller loss is better.

| Site and clock | Guarded | Unguarded | Gated root | Fixed stump bank |
|---|---:|---:|---:|---:|
| Fremont, delayed | 1542.626344 (6) | 1539.866544 (4) | 1495.930614 (2) | 1606.251591 (7) |
| Fremont, prompt | 1380.892766 (4) | 1377.770005 (3) | 1527.633209 (7) | 1372.177239 (1) |
| Thomas, delayed | 1429.459542 (3) | 1429.459542 (3) | 1429.998453 (5) | 1522.209964 (6) |
| Thomas, prompt | 1517.966407 (6) | 1533.763216 (7) | 1417.908541 (3) | 1441.500304 (4) |

The original sharp bounds use the same unknown A bit for both forecasts at each missing hour. On the withheld sample these bounds collapse to the four measured endpoints above. All withheld intended hours had valid A. In the separate all-hour comparison, Fremont had 17,537 valid A readings and three naturally missing A readings. Its exact bounds are **[+11.929368, +11.929368]** delayed and **[−23.857015, −23.857015]** prompt. The aggregate bound widths are zero even with those three unknown bits. Thomas had 17,540 valid A readings. Its all-hour bounds are **[0, 0]** delayed and **[+92.140697, +92.140697]** prompt. These are bounds for the recorded forecasts and every compatible completion of the original missing targets.

The read-only checker pins SHA-256 for the two original results files and the four switch summaries. It matches the original arm losses, class counts and endpoints against both switch summaries, recalculates ranks from all nine original losses, and checks equal-and-opposite near and later differences on the withheld and all-valid samples. It uses absolute tolerance $10^{-9}$ nats for independently summed scores. These comparisons use the finalized aggregate artifacts and perform no forecast or outcome replay. [Checker and six input SHA-256 values](check_field.py)

~~~sh
python3 -B research/growth_coordination_20261120/round_23/theory/check_field.py
~~~
