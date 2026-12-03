# How much could a direction-only tree improve the measured north forecast?

On all **5,590** naturally measured north readings in the 2026 Elliott Bay target, counts were below the busy threshold of 25. There were 5,566 recorded zeros and 24 positive subthreshold counts. Under the delayed calendar, a single root at the lowest allowed offset \(-1.5\) attains the best possible **9,018.08 nats** of north loss within the entire directional tree family on these readings. Even relaxing the offset constraint all the way to minus infinity leaves **6,989.35 nats**, because the calendar's predicted both-busy mass itself implies north busy. This is a hindsight capacity calculation from original issued probabilities and direct natural readings. [Public source receipt](../evaluation/source/source_receipt.json) · [Read-only checker](check_public_floor.py)

Fix an original base \(q\) with both-busy mass \(c=q_{11}\), discordance \(d=q_{10}+q_{01}\) and log-odds \(z=\log(q_{10}/q_{01})\). A north-quiet observation costs

\[
 -\log[1-c-d\sigma(z+b)].
\]

For interior base probabilities this loss increases strictly in the directional offset \(b\). Its greatest lower bound over unrestricted \(b\) is \(-\log(1-c)\); its minimum on the legal grid occurs at \(-1.5\). Because **every assessed north indicator is quiet**, the *same root* attains every hour's grid minimum simultaneously. A convex mixture of the legal stumps also obeys the same floor. Aggregate-changing calendar policies can have a different floor.

| Telemetry and clock | Unrestricted-direction infimum | Grid minimum | Issued observed-reading tree | Issued complete-only tree | Assessed hours where observed tree attains grid minimum |
|---|---:|---:|---:|---:|---:|
| Masked, delayed | 6,989.35 | 9,018.08 | 9,377.41 | 9,875.71 | 2,736 |
| Masked, prompt | 6,988.96 | 9,017.50 | 9,146.90 | 9,824.26 | 4,233 |
| Natural, delayed | 6,989.35 | 9,018.08 | 9,350.48 | 9,875.71 | 2,464 |
| Natural, prompt | 6,988.96 | 9,017.50 | 9,136.15 | 9,824.26 | 3,928 |

All entries use the same 5,590 known assessment bits across the eight months. The complete-only and observed-reading paths share the same originally issued base within each scenario and clock. Both calendar scenarios here reach identical floors at a given clock because neither receives a complete 2026 pair. The distinct clocks give slightly different floors as the last warm releases arrive. The observed-reading tree attains the grid floor on every assessed hour in July and August under both delayed paths. Prompt feedback expands that run to June–August under the administrative mask and May–August under natural telemetry.

The delayed masked observed-reading tree saves 498.30 nats on this descriptive assessment and leaves 359.33 nats above the grid minimum. This includes 3,239 target readings visible to the masked learner on release and 2,351 administratively withheld. Their issue-time forecasts precede release. The separately registered check prices the withheld subset alone. Reaching the north-score floor requires no subgroup distinction on this edition and provides no observation of the south direction. The primary exclusive-hit contrast retains its sharp delayed interval of **[0,129]** over 581 shifts. [Withheld readings](../checks/withheld_north.md) · [Primary schedule bounds](../checks/primary_issues.json)
