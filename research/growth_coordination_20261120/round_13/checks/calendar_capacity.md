# When two calendar terms reduce to one forecast

On every intended Spokane issue month in 2023–2024, 28,600 of the 2,010,720 permissible ordered two-term configurations give exactly the forecast of a registered one-slot model. Another 17,160 change only the size of an existing calendar effect, to an amplitude outside the single-slot coefficient menu. The other 1,964,960 use two distinct directions across that month's hourly grid. These counts weight every allowed pair of IDs equally. The frequencies with which a trained model selects them are a separate empirical question. [Sealed protocol](calendar_capacity_protocol.md) · [All 24 monthly grids](calendar_capacity.json)

| Effect on one month's grid | Ordered configurations |
|---|---:|
| Two offsets cancel, giving the uncorrected base | 11,440 |
| Sum equals a nonempty registered one-term forecast | 17,160 |
| Same direction, with effective magnitude 1.5 or 2 | 17,160 |
| Two linearly independent directions | 1,964,960 |

An hour-by-month or day-type-by-month pair has a constant month sign throughout the issue. Each of 26 directions (23 hourly thresholds and three day types) therefore has 11 different pair IDs, up to an overall sign. Each of the 69 hour-by-day-type directions has one ID. This gives 95 directions from 355 physical pairs. Once a first pair is chosen its own ID is excluded for the second term. There are 26 × 11 × 10 ordered collinear pair choices and 16 signed coefficient combinations per choice. Four sums cancel, six equal a legal nonzero amplitude, and six exceed the legal amplitudes. Across a complete year all 355 directions are distinct up to sign, so all 2,010,720 distinct-pair combinations use two directions.

For two independent sign patterns X and Y, their product takes both signs. With nonzero coefficients a,b, the magnitude of aX+bY takes the two unequal values |a+b| and |a−b|. Every single-slot candidate has constant absolute logit offset. This establishes exact separation on the intended grid, independent of the underlying seasonal base.

The best single candidate can still approximate a two-direction forecast. For each two-term offset T, each one-term direction Z and each allowed signed amplitude c, the total squared logit error is ∑T² + n c² − 2c∑TZ. The checker computes the exact minimum, including the empty candidate, from integer sign inner products weighted by the intended hours. Across two-direction configurations the median distance to the closest registered single entry was **0.5 logit units RMS** in every month. The smallest monthly distance ranged from **0.20083 to 0.20412**. Differences in base rate and target labels determine the corresponding effects on log loss and operational decisions. [Exact computation and direct enumeration check](calendar_capacity.py)
