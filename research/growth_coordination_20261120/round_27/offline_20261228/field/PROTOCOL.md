# Shared Broadway completion protocol

[Issue #4](https://github.com/wenhaoquestion/information-driven-neural-growth/issues/4) asks whether one set of four missing busy hours can reverse **both** Round 27 Broadway 2019–20 clocks. This is an exploratory retrospective check of published results. The individual thresholds (three delayed, four prompt) were known before this check. The shared witness has yet to be computed.

Use only released summaries at `d22f1a9b331c6758cfc2ac85e2a341c91a8c0d06`. The [field contract](../../evaluation/OUTCOMES_PROTOCOL.md) and [single-clock derivation](../../theory/FIELD.md) fix the sign, endpoint definitions and denominator. Pin the SHA-256 of each input relative to [evaluation](../../evaluation/).

| Input | SHA-256 |
| --- | --- |
| `broadway_2019/bounds_witness.csv.gz` | `074995de98373b4a9f999ac5ef4785bd0f3929b22b951835d331669fcd0545a8` |
| `broadway_2019/primary_by_period.csv` | `c75f94541cbb29aa3986de52d8d1d4a6105fcd362f102929dfdecaa6abe0073c` |
| `broadway_2019/missing_cardinality.csv.gz` | `228c78f28a2447cb9b34895ca069e5b9b8bac44c41a7617f61e6e6e70731c4de` |
| `source/verification.json` | `7d4842469b5423bec3c0493d16d2e3e72cd04850970ae934b05d60bfd1e8d356` |

1. Pair the 1,199 missing withheld A hours on **physical timestamp** across clocks. Require offset-aware timestamps, no duplicates, matching keys, and the original SHA-256 for each clock's 455 influential timestamps in their original spelling and chronological order. Check that the other 744 have zero effect. Include a negative test with misaligned clocks.
2. Hold the 2,976 measured hours fixed. Start with the measured menu loss minus allocator loss plus the gain for quiet A on each missing hour. For a busy label replace the quiet gain by the busy gain. Recover both from the witness states using their first bit. Score full-audit totals in nats with decimal arithmetic at 50 digits. Require agreement with the released cardinality lower endpoints within 1e-10 nat. Treat absolute totals at or below 1e-10 as unresolved for sign, and require strict reversal below −1e-10.
3. For each clock sort busy-minus-quiet increments ascending, breaking exact ties by ascending physical time. Reconstruct its first negative lower endpoint. The larger threshold lower-bounds the number needed jointly. Test the four lowest prompt increments as a shared set, then the delayed four if needed. If neither succeeds, search other subsets with a certified bound or report inconclusive. A shared reversal at the lower bound establishes minimality if all smaller sizes are excluded by a positive lower endpoint on at least one clock.
4. Report the timestamps and signed gains on both clocks. Any missing outcome assigned here is hypothetical. Do not fit models, issue forecasts, inspect hidden labels or use a Round 26 witness.
