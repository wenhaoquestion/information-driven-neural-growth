# When did the selected factor gain on dense rank two?

On the strong disjoint shift, **389.95 of the 391.61 nats saved per seed accrued after birth**. All 24 seeds opened a factor. Choosing the confirmed pair’s endpoint also saved 38.49 nats per seed against a blind endpoint at the same birth. The comparison with a single explicit coefficient depended on which pair was confirmed. When the gate found the new CD pair after onset, the explicit coefficient beat the selected factor on **all 17 such seeds**, in both disjoint laws. [Preregistered decomposition](attribution_protocol.md) · [Verification and seed-level results](attribution_results.json)

## Selected factor minus dense rank two

Each entry is a cumulative natural-log loss difference averaged over **all 24 seeds**, with zero contribution from an unoccupied stage. Each law has 294,912 scored visits. The triggering label belongs to the prebirth stage because its forecast had already been issued. The first forecast after birth is counted as installed even though the new term still contributes zero. The three stage contributions sum to the whole within every seed. Forecast-time installation status is observable on that visit. Separating never-born runs from other uninstalled visits uses the eventual gate outcome. [Analysis protocol](attribution_protocol.md) · [All denominators and intervals](attribution_results.json)

| Shift | Seeds born / never born | Through closing label on born seeds | After birth | Never-born streams | Whole, nats [approx. paired 95% interval] | After-birth visits |
|---|---:|---:|---:|---:|---:|---:|
| Strong disjoint | 24 / 0 | −1.66 | −389.95 | 0 | −391.61 [−513.00, −270.22] | 249,984 |
| Weak disjoint | 24 / 0 | −1.88 | −149.97 | 0 | −151.85 [−186.16, −117.55] | 244,480 |
| Linear C | 15 / 9 | −2.04 | −0.83 | −3.87 | −6.74 [−9.52, −3.95] | 111,232 |
| AB reversal | 24 / 0 | +0.41 | −200.02 | 0 | −199.61 [−236.25, −162.97] | 250,816 |
| Stationary | 15 / 9 | −2.01 | −1.65 | −3.63 | −7.30 [−10.09, −4.51] | 132,928 |

The same six seeds opened before onset in each law, **6/24 distinct shared prefixes**. Two confirmed the existing AB interaction. For the new-pair criterion all six openings preceded any new interaction. Those six constituted 6/24 births in each disjoint law and the reversal law, and 6/15 births in each of the linear and stationary laws. In each disjoint law, 17 of the remaining 18 at-risk seeds confirmed CD after onset. The eighteenth confirmed another pair. All births had at least one subsequent forecast. [Event visits, pairs, and seed IDs](attribution_results.json)

## What the addition bought relative to matched alternatives

These are after-birth mean nats per **all 24 seeds**, with approximate, unadjusted 95% paired intervals. Selected, blind and explicit used the same gate, and their issued probabilities agreed with continuing rank one through the first forecast after that gate. Their complete-deployment differences therefore equal the after-birth contributions. Across the 15 born seeds only, selected cost 0.90 nats against rank one on the linear shift and 1.63 nats on the stationary law. The other nine seeds in each condition had identical forecasts throughout. [Scored archives](../prototype/results/controlled.json) · [Per-exposed-seed and per-1,000-visit results](attribution_results.json)

| Shift | Selected − blind singleton | Selected − explicit pair | Selected − continuing rank one |
|---|---:|---:|---:|
| Strong disjoint | −38.49 [−67.51, −9.46] | −213.66 [−395.98, −31.34] | −1,037.14 [−1,065.28, −1,009.00] |
| Weak disjoint | −14.30 [−28.12, −0.48] | −26.94 [−73.37, +19.49] | −243.51 [−256.50, −230.52] |
| Linear C | −0.09 [−0.52, +0.34] | +3.05 [−0.47, +6.57] | +0.56 [−2.65, +3.78] |
| AB reversal | −14.59 [−33.33, +4.14] | −44.20 [−129.15, +40.76] | −465.56 [−517.84, −413.29] |
| Stationary | +0.06 [−0.40, +0.53] | +3.72 [−0.12, +7.57] | +1.02 [−2.24, +4.28] |

**Supplementary split after inspection.** In the strong disjoint law, selected beat explicit on 6/24 seeds despite its favorable mean. Splitting both disjoint laws by what their common gate confirmed localizes that difference. Each entry below is the after-birth mean **within the indicated group**. The gate category refers to whether the tested pair matched the newly planted CD term. It does not identify a causal effect of assigning that gate category. [Group counts and per-seed values](attribution_results.json)

| Gate outcome | Seeds per law | Strong selected − explicit | Weak selected − explicit | Strong selected − blind | Weak selected − blind |
|---|---:|---:|---:|---:|---:|
| Opening before onset | 6 | −794.79 | −169.23 | +36.91 | +26.03 |
| Confirmed CD after onset | 17 | +43.86 | +37.07 | −61.04 | −28.53 |
| Confirmed another pair after onset | 1 | −1,104.58 | −261.40 | −107.47 | −14.47 |

Within the 17 CD confirmations, choosing a confirmed endpoint beat blind anchoring on 15 strong-shift seeds with two ties, and on 14 weak-shift seeds with two ties and one loss. Installing the confirmed product directly still scored better than the selected factor on all 17 in each law. The factor’s mean advantage over explicit came from runs that opened on a different term. In those runs the factor could train additional pair coefficients, and the two choices also changed subsequent optimizer trajectories. The simulation labels the true interaction; that information would be unavailable to a live policy. [Runnable audit](attribution.py) · [Controlled study design](../prototype/PROTOCOL.md)
