# Early abandonment changes what gets tested and what gets trained

Early abandonment makes **one** cold probe less likely to admit a null pair. Reusing the released visits can nevertheless make a **deployment** more likely to fill its four slots with noise. The two probabilities have different denominators. With a continuously fair parent and 12,288 visits, early stopping reduces the single-probe false-fill probability from **0.3690% to 0.3295%**, yet raises the chance of at least one false fill from **50.82% to 76.61%** and the chance of filling all four from **0.56% to 5.07%**. The exact calculation includes partial tests, 64-visit resident skips and cessation at capacity. [Finite calendar derivation](CALENDAR.md) · [Independent small-calendar enumeration](check_calendar_small.py)

## Which guarantee applies

| Assumption and event | Result at the registered thresholds |
|---|---|
| The current parent gives the true conditional label probability throughout a probe. | Its nonzero-offset likelihood mixture \(E_4\) is a mean-one martingale. A terminal pass \(E_5\ge10\) needs \(E_4\ge49/4\). After a drop at \(E_4\le1/16\), the conditional probability that the same probe would recover and pass by 64 is at most **1/196**. |
| One fixed nonzero grid offset gives the true conditional law relative to the current parent throughout the probe. | The probability of early dismissal from the probe's start is at most **1/4**. With an offset drawn uniformly once per probe, the mixture-average bound is **1/16**. A test can still finish at 64 without passing. |
| The signal is off-grid or the parent misses a main effect. | At a fair parent and true offset 0.75, **28.74%** of probes abandon; **10.73%** of those discarded probes would have passed. Omitting an intercept of five makes even a generating \(+2\) interaction abandon **94.18%** of the time. Conversely, an underfit parent that gets the overall mean right admitted a purely additive source's nongenerating product **97.76%** of the time. |

The \(1/196\) recovery guarantee uses the null law and conditions on the low crossing. The \(1/4\) dismissal guarantee uses the included alternative and starts before any labels have arrived. From one first crossing after 18 observations, the chance of recovery is **0.054% under the null** and **99.35% under offset +2**. An adaptive sequence of fresh probes needs its own deployment error accounting. [Stopping proof](STOPPING.md) · [Exact paths and production witness](PATHS.md) · [Misspecification counterexamples](MISSPECIFICATION.md)

## Work and footprint

Although checking starts at visit 8, the four-offset likelihood formula prevents abandonment before **visit 18 on every path**. Evaluating the lower check first at 18 would preserve every decision and remove 31.32% of those checks in the registered strong-parity runs. If every parent probability during the trial lies outside \((0.05,0.95)\), abandonment cannot occur by the last eligible check. An early closure immediately redirects the next visit. While search continues on an eligible candidate that visit still pays one product, five component forecasts and five evidence updates. Each admission at local label \(a\) adds \(T-a\) served products by horizon \(T\). [Pathwise inequalities and work identities](FOOTPRINT.md)

In the 24 registered strong-parity runs, early search reduced median delay to trained influence from **2,433 to 869 visits**. It saved **286.07 nats** and **1,007 shadow products** per deployment on average, while adding **5,640 served products** and raising mean peak numeric state by **13 bytes**. On weak parity it reached trained influence on 21/24 seeds versus 15/24 and saved 37.96 nats on average; the paired interval spanned zero. On the stationary control, false fills rose from 19 to 38 across 24 runs. These observations use the continually trained parent. [Reconciled work, false fills and loss by regime](FOOTPRINT.md) · [Registered results](../prototype/results.json)

The static route filter also changes what a paid slot represents. On the complete independent binary cube every distinct pair adds a logit direction. On a constrained grid a pair can be novel relative to the mains and duplicate an earlier admission. An eight-row exact example gives six individually novel products but only three independent directions in total. Count occupied slots, incremental rank, trained visits and bytes separately. [Rank example and paired replay](FOOTPRINT.md) · [Public route certificates](../checks/cartesian_filter.md)

On the four reused public sources and the separately registered Seattle source, the issued parent logits alone certified that the rejection boundary was unreachable on **166,033 of 177,661 checks (93.45%)** across the raw and filtered early arms. Even at age 63 this held for 2,518 of 2,758 probes. This is a statement about those realized parent paths. An online implementation of the stronger certificate would need to pay for updating it. [Per-source checks and calibration-free bound](PUBLIC_ENVELOPE.md)

## Reproduction

Run from the project root. The registered reconciliation uses the local published synthetic receipt. The two prototype fixtures in the path and footprint scripts issue forecasts before labels and compare their observed traces with independent calculations.

~~~sh
.venv/bin/python -B research/growth_coordination_20261120/round_09/theory/check_misspecification.py
.venv/bin/python -B research/growth_coordination_20261120/round_09/theory/check_paths.py --prototype
.venv/bin/python -B research/growth_coordination_20261120/round_09/theory/check_calendar.py --prototype
.venv/bin/python -B research/growth_coordination_20261120/round_09/theory/check_calendar_small.py
.venv/bin/python -B research/growth_coordination_20261120/round_09/theory/check_footprint.py --prototype --registered
.venv/bin/python -B research/growth_coordination_20261120/round_09/theory/check_public_envelope.py
~~~
