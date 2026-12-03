# Elliott Bay rehearsal on the 2023–25 comparison panels

Applying the Round 20 outage pattern to the original Elliott Bay forecasts changed the cumulative gain's strict sign on **28 of 80 release prefixes**. The largest change in aggregate occurred for the delayed adaptive root. Its challengers gained 5.038 nats against their incumbents with complete readings and lost 41.760 nats when scored on the visible readings. The prompt grower gained slightly more under the same artificial outage. These figures hold the nominations, forecasts and archived panels fixed. [Registered diagnostic](shadow_protocol.md) · [Original R19 receipt](../../round_19/evaluation/execution_receipt.json)

| Original path | Reviews | Used releases | Naturally complete hour visits | Artificial single-meter visits | Full gain | Visible-reading gain | Retained-pair-only gain |
|---|---:|---:|---:|---:|---:|---:|---:|
| Delayed grower | 8 | 24 | 12,344 | 9,338 | +5.686 | +4.716 | +1.246 |
| Delayed root | 5 | 9 | 6,547 | 5,038 | +5.038 | −41.760 | +5.279 |
| Prompt grower | 9 | 29 | 16,328 | 12,468 | +9.233 | +9.752 | +7.074 |
| Prompt root | 10 | 18 | 13,149 | 10,008 | +25.361 | +7.890 | +12.671 |

Each gain is the natural log of challenger probability divided by incumbent probability, summed over the indicated visits. The full score uses both recorded outcomes. The visible-reading score uses the appropriate marginal probability when the day hash hides a meter. The retained-pair-only score contributes zero on those single-meter visits. The original joint gains reproduce the archived review evidence with maximum absolute error of 5.69 × 10⁻¹⁴ nat across all panels and cumulative prefixes. [Per-review gains, dates and decisions](historical_shadow.json)

## What the withheld meter contributed

The 36,852 artificially single-meter visits had a combined full gain of +19.049 nats and a visible-reading gain of −45.672. The difference of +64.721 nats is the realized gain on the hidden bit conditional on the visible bit. For each row, a direct conditional probability calculation independently reproduced this difference to within 10⁻¹² nat. The table groups visits by which reading survived and its observed busy indicator. The last column gives counts of positive, tied and negative residuals with a 10⁻¹²-nat zero tolerance.

| Visible reading | Visits | Full gain | Visible gain | Conditional residual | Positive / tied / negative |
|---|---:|---:|---:|---:|---:|
| North, 0 | 8,783 | +4.331 | −60.772 | +65.103 | 3,225 / 4,161 / 1,397 |
| North, 1 | 10,480 | +8.222 | −26.959 | +35.181 | 3,022 / 5,398 / 2,060 |
| South, 0 | 9,922 | +6.822 | +35.640 | −28.818 | 1,176 / 5,092 / 3,654 |
| South, 1 | 7,667 | −0.327 | +6.419 | −6.746 | 1,952 / 3,582 / 2,133 |

The frozen edits change how the two directions divide the probability of exactly one busy direction. A quiet or jointly busy complete hour therefore has zero full gain, although the marginal score on one direction can favor either forecast. On 17,272 hidden visits the full and visible signs differed because one tied. No individual hidden visit had opposite strict signs. Accumulation still produced strict reversals at the review level. [Original joint model](../../round_19/evaluation/MECHANISM.md) · [Machine-readable strata by clock and model](historical_shadow.json)

## Which release decisions changed

Full and visible evidence had different signs on 30 of 80 cumulative prefixes, including two comparisons with a tie. Their classifications as above, inside or below the ±ln(10) boundaries differed on 21 of 80 prefixes. Restricting attention to releases that began with both versions of the review still open gives 18 disagreements over 76 such releases. For the two scoring rules available to an operator under the mask, visible-reading versus retained-pair-only, the corresponding counts are 36 sign differences (17 strict reversals), 16 boundary disagreements over 80 prefixes, and 13 over 76 releases that began with both versions open.

Full and visible evidence reproduced the same first boundary, four-release expiry or terminal status at the same release on 14 of 32 reviews. Of the other 18, twelve visible-reading paths were still inside when the original review closed early (seven original upper, five lower). Two original upper crossings became terminal censoring, three four-release expiries became visible-reading crossings, and one lower crossing moved a release earlier. None of the supported first crossings changed directly from upper to lower or conversely. The archive cannot settle a hypothetical review that needs fresh comparison panels after its original stop. [All first crossings and truncated paths](historical_shadow.json)

For example, the February 2025 delayed-root nomination had cumulative evidence of −1.874 nats on the first release and again on the second, using full readings. Its visible-reading evidence moved from −0.806 to −13.980 on the second release, crossing the lower boundary a month earlier. The August 2024 delayed-root nomination shows the opposite timing limitation. Full evidence crossed the upper boundary at +9.244 on its first release, while visible evidence was +0.296 when the original comparison stopped.

## Coverage and interpretation

The scorer joined 58,426 hour visits across 32 reviews. It excluded 8,158 naturally north-only visits, 14 naturally south-only and 1,886 missing both before applying the hash. Of 48,368 naturally complete visits, 11,516 retained both meters, 19,263 retained only north and 17,589 retained only south. The computation used two four-state forecasts per complete visit, two marginal sums and a conditional-gain check per hidden visit, and no model fits. Seven discarded panels with 5,135 hour visits were skipped. The 48,368 visits represent 16,883 distinct recorded hours. Artificial hiding affected 12,871 distinct hours on 614 local dates. [Reproduction code](historical_shadow.py) · [Day-hash rule](../BRIEF.md)

These sums describe the evidence preserved on this particular archive. Whole days share a mask, the same observations recur across paths and clocks, and inclusion depends on the original nominations and stops. The sign and size of the residual can change with the surviving side and the challenger. These observations do not estimate population bias, the outcome of an alternative deployment, or the effect of Elliott Bay's genuine outages. Reproduce the receipt from the project root with `python3 -B research/growth_coordination_20261120/round_20/checks/historical_shadow.py`.
