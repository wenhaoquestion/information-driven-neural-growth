# What a fresh epoch buys after a late change

**Verdict for the lead.** The specified one-bank detector controls the probability of any false promotion after commissioning at 5%, conditional on the information at the cut, under the shared-offset null on the tested visits. The address and epoch allocations must both be charged. Historical tests have their own error budget. [Spending proof and assumptions](EPOCHS.md)

For the original fair-gate, ±1-logit change, a fresh epoch starting at a late change needs about **\(18.107\log e\) labeled leaf visits**, where \(e\) is that leaf's epoch index. If the change occurs partway through an epoch, the remainder and the next full epoch together give an \(O(\log W)\) high-probability delay after \(W\) post-cut visits. The all-history detector takes about **1.092 times its entire pre-change visit count** on the same model. Resetting once at commissioning removes pre-cut evidence but leaves the post-cut quiet period in its bank. [Delay calculation](EPOCHS.md) · [All-history theorem](../../theory/DELAY.md)

The weak-signal answer depends on the question asked. Write \(p=\Pr(Y=B)\) for the probability that the fair gate matches the label after the change. A clean late epoch typically crosses when \(p>0.636228\). Repeated epochs eventually cross almost surely already at **\(p=0.5608512\)** and above. Strictly below that second boundary, the probability of ever crossing after a sufficiently late change tends to zero. Between the boundaries, a lifetime crossing need not fit a short deployment. These are statements about a single eligible root, continuing fresh independent observations, spare capacity and a permanent symmetric change. [Thresholds, finite-horizon bounds and proof](EPOCHS.md)

At \(p=0.60\) an all-history detector has negative stationary score slope. The epoch detector nevertheless promotes almost surely. For a change at a fresh late epoch its delay has log-scale exponent **0.3478** in \(W\). At the exact eventual-growth boundary, detection is almost sure but the mean delay is infinite. [Weak-signal rates](WEAK_RATES.md)

## Prediction checked against the prototype

The cut followed 4,096 quiet visits. The change came after 8,192 additional quiet visits, 204 visits into epoch 21. All three models began with the same trained leaf. The rounded deterministic track checked the cumulative score and its first crossing. A separate 96-seed IID comparison retained pre-change openings and censored every undetected path at 2,400 post-change visits.

| Search policy | Predicted strong delay, expected counts | Observed strong delay, rounded track | Strong IID detected / at risk | Weaker IID \(p=0.63\) detected / at risk |
|---|---:|---:|---:|---:|
| Lifetime all-history | 13,480 | 13,477 | 0 / 96 | 0 / 96 |
| Reset once at commissioning | 9,008 | 9,007 | 0 / 95 | 0 / 95 |
| Recurring one-bank epochs | **433** | **433** | **95 / 95** | **80 / 95** |

The epoch detector's median post-change delays were 381 and 1,097 visits for the strong and weaker IID changes. The latter includes 15 right-censored paths in the at-risk denominator. Both reset policies opened once before onset among the 96 seeds. No seed opened before commissioning. The three rounded-track triggering rows matched the online implementation exactly, with trigger evidence differing by at most \(1.85\times10^{-10}\) nats. For the strong change, the finite-horizon bound gives at least 95% chance of growth by visit **723**, conditional on reaching the change unsplit. These checks measure detection. The prototype and deployment evaluations measure subsequent loss and cost. [All counts and seeds](check_delay.json) · [Online implementation](../prototype/epoch.py)

## Reproduce

Run both commands from the project root with the project Python environment and NumPy. The first prints the saved results, including the comparison with the online prototype. The second independently checks the rare-event calculation at the exact weak-signal boundary by binomial recursion.

~~~sh
.venv/bin/python -B research/growth_coordination_20261120/round_03/theory/check_delay.py --prototype
.venv/bin/python -B research/growth_coordination_20261120/round_03/theory/check_critical.py
~~~
