# Allocating a fixed panel charge among 64 controlled forecasts

Giving each row its own exposure reduced realized loss when the original interaction was replaced or reversed. In the two-block replacement experiment it saved **9.80 nats per seed** over the uniform allocation at the same issue charges, with a paired 95% interval of 8.62 to 10.98 nats saved. Under the weak law and prompt release, the proposal predicted a saving of 23.11 nats. The true generator instead implied 2.97 extra nats, and the observed extra loss was 3.78. [Seed-level comparisons and receipt](row_allocation_controlled.json)

The loss columns are row-specific minus uniform in cumulative nats per seed. Negative values favor row-specific exposure. Brackets give paired Student-*t* intervals over 24 independent seeds, with 12,288 scored rows per seed. All labels were observed, so the attainable lower and upper bounds on realized loss coincide. “At r” is the fraction of all issued rows on which the allocation exactly retained the fixed forecast.

| Law | Release delay | Realized loss [95% interval] | Expected loss under truth [95% interval] | Expected under proposal | Expected under reference | At r |
|---|---:|---:|---:|---:|---:|---:|
| Replacement | 2 | −9.80 [−10.98, −8.62] | −9.84 [−10.95, −8.73] | −10.30 | +12.26 | 25.8% |
| Replacement | 1 | −5.19 [−6.35, −4.04] | −5.07 [−6.10, −4.05] | −5.90 | +7.91 | 21.3% |
| Persistence | 2 | +0.01 [−0.46, +0.48] | +0.28 [+0.05, +0.52] | −0.86 | +0.82 | 79.1% |
| Persistence | 1 | +0.44 [−0.01, +0.90] | +0.24 [+0.05, +0.42] | −0.57 | +0.79 | 67.1% |
| Reversal | 2 | −14.98 [−16.79, −13.17] | −14.63 [−15.47, −13.78] | −15.04 | +17.99 | 21.6% |
| Reversal | 1 | −7.12 [−8.45, −5.79] | −7.01 [−7.98, −6.04] | −7.21 | +10.43 | 18.7% |
| Temporary replacement | 2 | −0.02 [−1.03, +1.00] | +0.60 [−0.20, +1.40] | −11.05 | +8.81 | 26.6% |
| Temporary replacement | 1 | −0.14 [−1.77, +1.48] | −0.43 [−1.55, +0.69] | −6.61 | +9.83 | 22.0% |
| Weak emergence | 2 | −1.10 [−3.56, +1.35] | −0.89 [−1.90, +0.12] | −26.74 | +34.98 | 42.2% |
| Weak emergence | 1 | +3.78 [+0.90, +6.66] | +2.97 [+1.49, +4.45] | −23.11 | +37.44 | 32.7% |

At every scored issue, take the original fixed forecast r, unrestricted proposal p and protected uniform forecast u. Recover the charge from the binary worst-case log loss of u relative to r, summed over the 64 rows. Check it against the archived reservation. For each row choose a probability between r and p that minimizes summed cross-entropy under p at the same panel charge. A row may remain at r even when p differs. The allocation uses the same issued forecasts and the same charge under every outcome completion. Later issue allowances remain those recorded by the uniform policy. [Registered secondary question](row_allocation_protocol.md) · [Original study contract](../prototype/STUDY_API.md)

Across 46,080 panels, 12,514 had identical inputs, 20,696 could afford the complete proposal, and 12,870 required partial exposure. The row-specific forecast retained r on 35.72% of all rows and on 11.75% of rows where r and p differed. The batched multiplier search performed 49,889,088 row evaluations in 5.83 seconds of allocation time in this run. Every issued allocation fit its original cap. The largest charge shortfall was 6.52 × 10⁻¹³ nats and the original emitted charge differed from the booked reservation by at most 2.58 × 10⁻¹⁴. [Numerical and work receipts](row_allocation_controlled.json)

The batch solver matched the reference implementation on 83 sampled original panels, with maximum probability difference below 9 × 10⁻¹⁶. Manufactured full, empty, zero-funded divergent and interior panels checked boundary handling. A separate exhaustive 251,001-point two-row grid checked the optimized objective. The published receipts include forecast digests, all paired seed differences, phase breakdowns and the original archive hashes. Because the row-specific forecast would earn different gains on settlement, a deployment under its own capital account would be needed to measure its lifetime exposure or loss. [Batched solver](row_allocation_controlled.py) · [Reference solver](row_allocation.py) · [Fixture results](row_allocation_controlled.fixture.json) · [Original completion receipt](../prototype/results/runtime.json)
