# Does the split improve on refitting its original leaf?

**Under persistent subgroup drift and permanent B outage, 73 splits entered service that legacy support would have excluded on their actual training histories.** With the primary two-block delay they gained 31.28 nats over their historically refitted parents on the permanently withheld A readings during confirmation and 37.12 nats on first service. On first service, 51 gained and 22 lost. The corresponding expected gains under the generating A law were 32.01 and 28.88 nats. Across all 651 newly eligible proposals, including rejections, the confirmation comparison instead lost 225.67 nats. [All original proposal comparisons](heldout_parent_controlled.reviews.jsonl.gz)

## Matched confirmation and first service

| Two-block subgroup/permanent history | Proposals | Held-out quiet / busy readings in confirmation | Better / tied / worse than parent | Branch gain | Recalibration gain | Effective splits | First-service branch gain |
|---|---:|---:|---:|---:|---:|---:|---:|
| Both rules eligible before the history emptied | 36 | 866 / 1,012 | 16 / 0 / 20 | −10.86 | −4.70 | 1 | −0.74 |
| A-support only after the history emptied | 651 | 15,313 / 17,220 | 240 / 1 / 410 | −225.67 | −54.65 | 73 | +37.12 |
| All A-support proposals | 687 | 16,179 / 18,232 | 256 / 1 / 430 | −236.53 | −59.36 | 74 | +36.38 |
| All legacy proposals | 36 | 866 / 1,012 | 16 / 0 / 20 | −10.86 | −4.70 | 1 | −0.74 |

The common history first contained zero complete discordant pairs at issue 29 on the delayed clock and 28 on the prompt clock (first scored issue 24). In the primary A-support arm, the branch's confirmation loss relative to its parent was 154.85 nats on withheld quiet readings and 81.69 on withheld busy readings. Recalibration contributed a further 59.36 nats of loss, giving 295.89 nats lost against the incumbent. The 74 installed splits gained 31.47 nats against parents during the same held-out confirmation, while the 613 proposals without service lost 268.01. Those 613 included 297 lower crossings, 309 four-release expiries and seven terminal censors. No primary upper crossing was terminal.

Across 2,152 confirmation panels and 137,728 physical-hour visits, 34,411 withheld A readings contributed to the primary A-support score. The 74 first services included 537 withheld quiet readings and 612 busy readings (4,736 intended hour visits), with +20.03 and +16.36 nats of branch gain respectively. For all proposals, mean confirmation branch gain per seed was −9.86 nats [−13.44, −6.27]. Mean first-service gain was +1.52 [+1.04, +1.99]. These descriptive intervals use all 24 seed totals and 1.96 sample standard errors. On the prompt clock, 843 A-support nominations lost 318.35 nats on confirmation, while 97 first services gained 9.69 nats (+0.40 per seed [−0.21, +1.02]). The prompt legacy arm nominated 32 splits and its one first service gained 0.50 nat. [Per-condition totals and seed estimates](heldout_parent_controlled.json)

## Where the branch added value

| Law, permanent B outage, delay two, A-support | Nominations / first services | Confirmation gain, realized / expected | First-service gain, realized / expected |
|---|---:|---:|---:|
| Subgroup | 687 / 74 | −236.53 / −227.54 | +36.38 / +28.75 |
| Uniform A shift | 896 / 91 | −415.41 / −374.61 | −8.14 / −14.44 |
| Second meter only | 1,018 / 44 | −563.77 / −517.98 | −8.17 / −7.10 |
| Two-feature interaction | 994 / 55 | −512.86 / −519.15 | −10.46 / −9.52 |
| Stationary | 1,018 / 44 | −563.77 / −517.98 | −8.17 / −7.10 |

For each law, A-support produced identical proposal, exposure and scored branch histories across all three B-availability settings. Its eligibility label can still change. For delayed subgroup drift, legacy eligibility excluded 651 of its 687 proposals under permanent outage, 367 under recovery and zero with B available throughout. The recovery legacy tree nominated 493 splits, including 457 after complete discordance returned, and its 52 first services gained 51.68 nats. With B available it reproduced the 687 A-support proposals and first-service gain of 36.38 nats. Each first-service sum reflects the arm's own installations and exposure. [Results by original availability and history](heldout_parent_controlled.json)

## Scope, custody and cost

The unit is one strict split nominated by either gated growing tree on an original scored history. For each proposal the audit retains the current tree S, its historical refit P at the affected leaf, and the two-child nominee T. The other leaves must match. It routes each of the four actually released history panels through S and counts available A outcomes and complete discordant pairs in each proposed child. Legacy eligibility requires a positive discordant count in both children on that history. Each proposal's record preserves both counts, its historical comparisons, the consumed confirmation issue IDs, retired shadows and any first effective issue. [Registered diagnostic](heldout_parent_protocol.md) · [Original study and archive](../prototype/STUDY_API.md)

On the common withheld A readings, branch gain is the Bernoulli loss of P minus the loss of T. Recalibration gain is the loss of S minus that of P. Their sum equals improvement over S on the same rows. Each term is also calculated with the generating probability of A replacing the realized bit. Since all forecasts retain the same conditional B distribution at each hour, either completion of a missing B gives that same forecast-to-forecast joint gain on the given A. First service compares the historical parent against the installed split on its actual first served issue. Upper crossings in terminal settlement have zero subsequent service. The code excludes retired overlap, and distinguishes an intervening four-release history with zero complete discordance from one where B has returned. [Audit code and fixture](heldout_parent_controlled.py)

The 15 conditions, 24 seeds, two clocks and two primary arms produced 47,943 split reviews. Across the original histories, 22,036 occurred before the first empty history or with uninterrupted coverage, 15,191 in an empty history and 10,716 following recovery. There were 3,166 effective installations, 30 terminal upper crossings and 564 terminal censors. Comparing three fixed forecasts on 151,324 consumed panels required 9,684,736 hour visits, including 2,416,316 held-out A readings. Comparing two on first service added 202,624 hour visits and 50,431 held-out A readings. Every reviewed set had at least one eligible held-out reading. The scorer also verified native gains against 7,268,420 visible A visits, with maximum absolute discrepancy 7.07 × 10⁻¹⁴ nat. It excluded 9,332 retired panels and performed zero fits. Repeated visits share outcomes across clocks, arms and scenarios. Reproduce with `.venv/bin/python -B research/growth_coordination_20261120/round_21/checks/heldout_parent_controlled.py` or add `--fixture` for the deterministic check. [Original archive manifest](../prototype/results/controlled.json)
