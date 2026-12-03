# How many missing Broadway readings could reverse the result?

On the two-month clock, the casewise cap gained 0.157551 nats over the uniform mixture on 2,976 measured audit hours. There were 1,199 unmeasured audit hours. On 744 the forecasts tied, so recovering any of those readings would leave this primary difference unchanged. On all 455 remaining hours a busy reading would reduce the casewise advantage relative to a quiet reading. This retrospective calculation holds the issued forecasts fixed. It does not estimate which missing hours were busy. [Measured primary](primary_field.md)

| Completion of the 455 influential hours | Two-month clock | One-month clock |
|---|---:|---:|
| Full gain with all 455 quiet, nats | +0.304250 | +0.587403 |
| Fewest busy hours that can reverse the ranking | 8 | 9 |
| Fewest busy hours that force reversal at any locations among the 455 | 11 | 16 |
| Full gain with all 455 busy, nats | −13.486609 | −17.255379 |

The receipt also gives a **single nine-hour assignment** that reverses both clocks at once. Eight cannot reverse the one-month clock. All other influential hours are quiet in that witness. If only the total busy count across *all* 1,199 unknown hours were known, 755 busy readings would force reversal on the two-month clock, and 760 would force it on the one-month clock. Those counts include the 744 ties.

For each unknown hour, take the busy-outcome gain minus the quiet-outcome gain. With exactly m unknown busy hours the full gain is the all-quiet gain plus the sum of m such differences. The m smallest and m largest differences attain the sharp lower and upper bounds. The verifier enumerates a small instance with positive, negative and zero differences, then applies the formula to all 1,200 counts and saves the timestamps of the reversal witnesses. [Reproducible reader](missing_cardinality.py) · [All bounds and witnesses](missing_cardinality.json)
