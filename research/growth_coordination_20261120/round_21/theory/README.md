# Can a tree learn a useful subgroup from one working meter?

**Yes on the programmed subgroup drift. The benefit did not carry over to the registered delayed field comparison.** The primary gain is legacy A loss minus A-support loss on originally valid, withheld A readings. All policies issue before labels arrive. A is the first simulated meter and the westbound pedestrian counter at Mountains to Sound Trail. X and Z are features, and B is the partner meter. [Registration](../BRIEF.md) · [Scoring and feature conventions](../prototype/PROTOCOL.md)

| Permanent B outage, two-block release | Simulated subgroup drift | Mountains to Sound Trail, 2018–21 |
|---|---:|---:|
| Valid withheld A readings (busy / quiet) | 73,603 (38,751 / 34,852) over 24 seeds | 7,774 (142 / 7,632) |
| A-support loss / legacy loss, total nats | 43,836.23 / 49,666.03 | 603.84 / 593.53 |
| Legacy minus A-support | +5,829.80 total, **+242.91 per seed** | **−10.31 total** |
| Gain per withheld reading | +.079206 | −.001327 |
| Busy / quiet contribution, total nats | +2,987.05 / +2,842.75 | +.70 / −11.01 |
| Root minus A-support | +242.43 per seed | −43.54 total |
| Fixed stump bank minus A-support | −8.62 per seed | −71.44 total |

Every controlled seed favored A-support over legacy. The registered paired interval was +235.27 to +250.55 nats per seed, and the mean gain under the known generating probabilities was +243.74. The field tree saved 31.18 nats over the updating direct quarter calendar, but its greater search freedom cost 10.31 nats against legacy. The latter difference is identical under every completion of the 887 naturally missing audit-date readings. Prompt release yielded +224.30 nats per controlled seed and +3.05 public nats over legacy. [Independent controlled primary](../checks/primary_controlled.json) · [Independent public primary](../checks/primary_public.json) · [Public assessment and costs](../evaluation/RESULTS.md)

## What the single meter identifies

- **Paired loss.** Given a direct A marginal, copying the auxiliary B-given-A conditionals uniquely minimizes relative entropy to the original joint. Every full-pair log-loss difference between two such lifts equals the observed A log-loss difference on that hour. A different B conditional can reverse the full-data comparison even when a model improves A calibration. [Proof and numerical reversals](LIFT.md)
- **Missing B.** Under permanent B loss, all 82,944 archived native forecast digests for stationary and B-only drift agreed. The latent B outcome differed on 48,783 post-change hours. Over the delayed A-support assignments the two worlds had identical west-busy hits, while their exclusive hits fell from 9,348 to 8,927. [Identification limits and original-issue checks](IDENTIFICATION.md)
- **Legacy eligibility.** After a permanent outage, late warm releases extend support through at most the fifth scored issue with two-block feedback. A pending split can first serve as late as the tenth. A previously served branch can persist indefinitely. In these controlled streams both actual legacy branches merged before subgroup drift began. [Exact issue and release bounds](CLOCK.md)

## When growing helps

- **Discovering a branch.** For a prespecified free zero root with 192 measured post-change A labels, a finite-sample bound puts the chance of nominating the true X predicate above 69.75%. Under stationary truth, an eligible split can gain 5.24 fresh nats and pass its gate even though it costs 7.68 true nats per 64 new hours. [Finite nomination and confirmation proofs](LEARNING.md)
- **Fixed alternatives.** The true X stump exists in the fixed dictionary. The bank can learn its predictions before a gated tree installs a split. In contrast, parity needs a four-leaf tree for exact representation. No first split improves its population loss, while every fixed stump mixture pays at least 6.719 nats per panel against the correct tree. On the actual delayed interaction streams A-support lost 10.18 nats per seed to legacy. It also lost 18.32 on uniform drift and 6.68 each on stationary and B-only drift. [Capacity and counterexamples](CAPACITY.md) · [Original bank weights, costs and timing](BANK_SERVICE.md) · [All paired comparisons](../prototype/results/paired_intervals.csv)
- **Learning above a calendar.** Every public split predicate groups hour/day-type cells the direct calendar already distinguishes. Tree improvements can arise from faster recalibration across several sparse cells. On 23,611 learner-visible west readings the delayed tree saved 178.90 nats over the quarter calendar, while the matched root saved a further 96.33. This descriptive cohort is disjoint from the masked-date primary. [Calendar updating proof and audit](CALENDAR.md)
- **Assigning observation shifts.** A common root offset preserves the west ranking. A legal subgroup edit can save 3.86 expected A nats yet lose 2.84 expected busy hits on a 64-hour panel. The public delayed A-support tree changed 124 west shifts relative to the base and earned one additional hit over legacy. It scored 73,366 candidates against 4,308 for legacy. [Assignment proof and archived schedules](RANKING.md) · [Public costs](../evaluation/costs.csv)

## Reproduce

Run from the project root with the project Python environment, the two original data archives and the reused Round 19 base-law code. The archive checks read the original receipt-bound forecasts, sensor releases, masks, weights or assignments. Finite examples use separately specified conditions.

~~~sh
r21=research/growth_coordination_20261120/round_21/theory
export OPENBLAS_NUM_THREADS=1 VECLIB_MAXIMUM_THREADS=1 OMP_NUM_THREADS=1 PYTHONHASHSEED=0
for script in "$r21"/check_*.py; do
    case "$script" in
        */check_clock.py) .venv/bin/python -B "$script" --archives --public ;;
        */check_identification.py|*/check_west_rank.py) .venv/bin/python -B "$script" --controlled --public ;;
        *) .venv/bin/python -B "$script" ;;
    esac || exit 1
done
~~~

[Theory verification receipt](verification.json) · [Controlled archive schema](../prototype/STUDY_API.md) · [Public execution receipt](../evaluation/execution_receipt.json)

The clean-reproduction check matches 33 public artifacts and 15 controlled NPZ files to the saved replay receipts. It also verifies all 360 controlled seed records after removing the eight run-specific elapsed timers per arm and clock, and reruns the eight original theory checks in fresh processes to compare their output hashes. Reproduce it with `.venv/bin/python -B research/growth_coordination_20261120/round_21/theory/reconcile_clean.py`. [Reconciled receipt](clean_reproduction.json) · [Checker](reconcile_clean.py)
