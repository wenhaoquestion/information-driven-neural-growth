# One split decision, two continuation policies

The delayed parent gate saves **13.913595 nats** on this constructed stream of 896 withheld A readings. At the first effective fork, scored issue 6, the two policies see the same pending review and choose between the same split and unsplit parent. The parent saves **0.469662** nats over the first three issues under either continuation. Its whole-suffix contribution is **+13.788676** when later decisions use the unguarded rule and **−1.818303** when later decisions use the guarded rule. This example establishes a possible sign reversal using the native learner. It supplies no estimate of the effect on the registered synthetic or field streams. [Literal checker](check_fixture.py) · [Switch registration](../BRIEF.md)

## Source and independent loss calculation

There are 24 warm panels and 28 scored panels, each with 64 hours, two binary predictors $X,Z$, a fixed uniform four-state base and direct A probability 1/2. In each of two cohorts there are eight hours in each of the four cells $00,01,10,11$. The entries below give the number $k$ of A positives in those eight hours, using the first $k$ hours of the cell. Both cohorts have these counts. Warm panels release both A and B throughout, with B alternating within each cell. In scoring, only the first cohort's A is released, B is suppressed and the second cohort's A supplies the 32 assessment readings. The first nine scored panels come from the previous two-feature fixture. A pulse in the opposite direction and an interaction on the tail provide opportunities for different later edits. [Original two-feature fixture](../../round_22/theory/PATHS.md)

| Scored issue, one-based | A positives per cohort, in cell order |
|---|---|
| Warm | 4, 4, 4, 4 |
| 1–3 | 6, 8, 6, 8 |
| 4–5 | 6, 6, 6, 6 |
| 6 | 5, 5, 5, 5 |
| 7–9 | 3, 7, 7, 3 |
| 10–12 | 2, 0, 2, 0 |
| 13–14 | 2, 2, 2, 2 |
| 15 | 3, 3, 3, 3 |
| 16–28 | 5, 1, 1, 5 |

For a separate known-law score, specify independent Bernoulli A outcomes with a fixed rate $r=(k+1)/10$ on every hour of each table cell. The table also fixes the particular observed realization, which has positive probability. The evaluator prices the forecast issued on that realized **learning** history at $r$. This conditions on the exposed learning path and averages over the withheld hours' possible outcomes. Neither their realized bits nor their rates enter the learner. For an offset $a$, the two cell losses are $8\log(1+e^a)-ka$ and $8\log(1+e^a)-8ra$. The checker independently compares these cell sums and ranked endpoint trees against the native row forecasts. The fixed input digest covers bases, features, released labels, missingness, withheld bits and evaluation rates.

## All native switch times

The checker starts a fresh round-22 head for each prefix length $k=0,\ldots,28$ in each order and at each lag, for 116 complete paths. It performs no skipping or prefix reuse. Before serving scored issue $s$, it selects the prefix rule if $s\le k$ and the continuation rule otherwise, then releases the due panel to the existing head. Only the policy selector changes. An outstanding review still has its original forecast arrays, issued shadow IDs, number consumed, three loss gains and four-release expiry. The native reviewer decides whether that release actually closes the ticket. Both rules use the same parent forecasts and fallback. [Native decision implementation](../../round_22/prototype/gate_head.py)

For every adjacent hybrid pair the checker compares all earlier forecasts and learning states. It checks the unchanged frozen ticket immediately before each differing closure. When the live states match through the switch it verifies identical forecasts and states throughout the remaining horizon. The state comparison includes the served tree, IDs of the four released fit panels, live ticket and outstanding issue-time forecasts. The underlying source associated with each ID is fixed. Classifying which transitions agree never changes which paths are executed.

All gains use unguarded loss minus guarded loss. Each table entry uses the withheld hours on the original issue. “First three” covers horizons 0–2, beginning on the effective issue. “Later” starts at horizon 3. The numbers in parentheses are known-law expected losses on the same hours.

| Release lag | Prefix rule | Changed / all possible switch issues | First three | Later | Later minus first three | Whole deployment |
|---:|---|---:|---:|---:|---:|---:|
| 2 | G | 3 / 28 | +2.161521 (+2.011521) | +11.752074 (+6.102074) | **+9.590553 (+4.090553)** | +13.913595 (+8.113595) |
| 2 | U | 2 / 28 | +9.251036 (+8.051036) | +4.662559 (+0.062559) | **−4.588477 (−7.988477)** | +13.913595 (+8.113595) |
| 1 | G | 4 / 28 | +4.026906 (+4.926906) | −19.004673 (−8.104673) | −23.031579 (−13.031579) | −14.977767 (−3.177767) |
| 1 | U | 5 / 28 | −7.424841 (−5.699841) | −7.552926 (+2.522074) | −0.128085 (+8.221915) | −14.977767 (−3.177767) |

Under delay two, the original U/G held-out losses are 637.666364 / 623.752769 nats, with expected losses 638.866364 / 630.752769. Under delay one those values are 604.624944 / 619.602711 observed and 624.024944 / 627.202711 expected. Each prefix order recovers the same two endpoint contrasts issue by issue, including every zero and every negative contribution.

## Which delayed decisions moved the later forecasts?

| Prefix | Effective issue | Opened at | Consumed looks | G / U choice | First three observed | Later observed | Whole observed | Whole expected |
|---|---:|---:|---:|---|---:|---:|---:|---:|
| G | 6 | 3 | 2 | P / T | +0.469662 | +13.319015 | +13.788676 | +7.988676 |
| G | 14 | 12 | 1 | P / T | −0.658551 | +15.784876 | +15.126325 | +8.326325 |
| G | 16 | 14 | 1 | P / T | +2.350411 | −17.351817 | −15.001406 | −8.201406 |
| U | 6 | 3 | 2 | P / T | +0.469662 | −2.287964 | −1.818303 | −7.168303 |
| U | 15 | 12 | 2 | P / T | +8.781374 | +6.950523 | +15.731897 | +15.281897 |

The issue-3 nominee is a split on $Z$ with offsets $(0.125,0.25)$ and unsplit refit $P=0.25$. The release of issue 3 before 5 leaves the review open. The release of issue 4 before 6 brings gains over I to 3.688189 for T and 4.501297 for P. The incremental gain is −0.813108. The switch can therefore change the decision on this ticket even though its nomination and first consumed outcome precede the switch.

With U continuation, the branch that took P at issue 6 later installs a new root split at 14. The branch that took T at 6 splits a child at 15. Both eventually reach the same root at 24. With G continuation, the branch that took P at 6 uses further unsplit fallbacks at 14 and 16. The branch that took T at 6 uses a fallback inside that topology at 15, keeps the tree through two more reviews and grows a child at 26. At the original issue-6 switch, both trajectories have exactly the same three near-term loss differences. Pricing later effective forecasts yields opposite total signs. Under the prompt clock the U-prefix switch at 19 also exercises a split versus **keep I**, with observed whole contribution −58.531622 nats. The other prompt switches on this tape compare a split with a parent fallback.

Truncating the delayed tape after issue 5 exercises an upper closure in terminal drain. Both arms report the original qualification and select their respective T/P dispositions, and both have exactly zero changed service. Ending after 6, 7 or 8 instead exposes one, two or three panels of the original fork. Each adds +0.156554 observed and +0.106554 expected nats. The full checker prints every changed issue and the first-three/later split. Add the flag below to print each individual horizon for each changed switch. All other switch rows are identically zero.

~~~sh
.venv/bin/python -B research/growth_coordination_20261120/round_23/theory/check_fixture.py --horizons
~~~
