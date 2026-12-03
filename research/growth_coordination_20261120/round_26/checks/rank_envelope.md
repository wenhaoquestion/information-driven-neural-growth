# Which A-only schedule changes could the hourly cap permit?

Fresh Broadway’s casewise forecast selected the same hours as the bank on both clocks. Independently varying the permitted movement of each hourly forecast could exchange at most **10 hours on delayed feedback or 14 on prompt feedback** across 24 months. Every attainable schedule would still have recorded the same number of known busy hits as the bank. September through November 2020 had no measured A labels. Those months account for the entire range of possible differences under completion. In December, the one possible exchange on either clock could not change the hit count. This diagnostic was chosen after the measured Round 26 primary was available. [Monthly results and input hashes](rank_envelope.json) · [Original field primary](primary_field.md)

| Site and clock | Bank known hits / known selections | Actual casewise exchanges | Possible exchanges | Actual hit change | Possible hit change with missing A completed |
|---|---:|---:|---:|---:|---:|
| Broadway 2019–20 delayed | 258 / 1,240 | 0 | 0–10 | 0 | −9 to +9 |
| Broadway 2019–20 prompt | 256 / 1,240 | 0 | 0–14 | 0 | −13 to +13 |
| Broadway 2017–18 delayed | 380 / 1,744 | 0 | 0 | 0 | 0 |
| Broadway 2017–18 prompt | 380 / 1,744 | 0 | 0 | 0 | 0 |
| Fremont 2015–16 delayed | 1,703 / 1,746 | 188 | 0–501 | −12 | −29 to +34 |
| Fremont 2015–16 prompt | 1,707 / 1,746 | 0 | 0–29 | 0 | −4 to +2 |

An exchange replaces one bank-selected hour with one outside hour. A hit is an A reading of at least 25 passages at a selected hour. The original plan ranks all intended hours, with a separate quota of `floor(N/10)` each month. The actual casewise plan’s paired hit changes are exact under every label completion for all six paths. For fresh Broadway, 506 of the 1,746 bank selections lacked an A reading on each clock. Fremont’s three missing A readings fell outside the hours with variable membership. The two Fremont ranges therefore also apply to measured hit differences. The registered results price the two fixed plans; the capability range here allows different movement fractions even on hours with identical inputs. Its extrema use retrospective labels and provide no forward choice rule. Staffing was unobserved. [Schedule and outcome definitions](../evaluation/OUTCOMES_PROTOCOL.md)

### Which hours were fixed?

| Site and clock | Fixed selections / quota | Outside bank, individually selectable | Months with possible / actual exchanges |
|---|---:|---:|---:|
| Broadway 2019–20 delayed | 1,736 / 1,746 | 64 | 4 / 0 |
| Broadway 2019–20 prompt | 1,732 / 1,746 | 74 | 4 / 0 |
| Broadway 2017–18, each clock | 1,744 / 1,744 | 0 | 0 / 0 |
| Fremont 2015–16 delayed | 821 / 1,746 | 750 | 19 / 10 |
| Fremont 2015–16 prompt | 1,716 / 1,746 | 57 | 4 / 0 |

Individual membership can vary for more hours than can enter the schedule simultaneously. On delayed Fremont, 750 outside hours could each enter some schedule, while at most 501 could enter together across the 24 issues. The released JSON identifies every replaceable bank hour and individually selectable outside hour by zero-based row within its original issue. [Membership by month and clock](rank_envelope.json)

### Why the endpoints are sharp

For hourly bank probability $q_i$ and grown probability $g_i$, the feasible scores lie on their segment and in $[20q_i/21,(1+20q_i)/21]$. One endpoint is $q_i$. To obtain the other, clip $g_i$ to that rational interval, round to binary64, and move one representable step toward $q_i$ if the rounded value violates the bound. The checker verifies that this equals the published casewise probability, and that the next float toward $g_i$ would violate the cap whenever $g_i$ was clipped. Let $l_i,h_i$ denote the smaller and larger attainable endpoints.

* **Exchange counts.** For any designated group, its number of selected hours is maximal when every member takes $h_i$ and every nonmember takes $l_i$. Raising one group member or lowering one nonmember cannot reduce the group’s count in the top $K$ under a fixed tie order. Swapping the endpoint assignments minimizes the count. Apply this to the group outside the bank. Keeping every score at $q_i$ attains zero exchanges.
* **Paired hits.** Write $B$ for the bank selection and $S$ for any permissible selection. The hit difference is the busy count in $S\setminus B$ minus that in $B\setminus S$. For every $S$ simultaneously, assigning missing outside-bank labels 1 and missing inside-bank labels 0 maximizes this contrast. The reverse minimizes it. After fixing each such completion, the bank hit count is constant, so favoring the completed busy group gives the sharp maximum and favoring the quiet group gives the sharp minimum. Both assignments use one common label per physical hour. Omitting missing hits from both plans gives the separate measured-only range. Each issue can use its own endpoint vector; summing issue extrema therefore attains each window endpoint.
* **Membership.** To test whether an hour can enter, rank its high endpoint against every other hour’s low endpoint. To test whether it must enter, rank its low endpoint against every other hour’s high endpoint. Both extreme ranks are attainable. Equal scores use the archive’s SHA-256 ordering of timestamp and A-field ID, followed by timestamp and field ID. This also handles a tied budget edge and a zero quota. [Executable implementation](rank_envelope.py)

The checker compared 20,944 original bank and casewise ranked assignments with the archived timestamps, scores, tie keys, source field IDs and observed hits. Three small panels covered 61 feasible score vectors on adjacent binary64 values. Exhaustive comparison across 918 quota and partial-label configurations included every possible missing-label completion, exact ties, and empty and full quotas. [Verification and SHA-256 receipts](rank_envelope.json)
