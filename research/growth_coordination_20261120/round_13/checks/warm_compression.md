# Warm rescoring can use 72 calendar cells per issued month

**The warm anchor can be chosen after compression.** Keep the originally issued seasonal probability and two integer counts for each month, local hour and day class. These values recover the mathematical loss of every permitted anchor and residual, with month boundaries intact for score decay and bank updates. On the archived 2017–2022 Fremont warm data, 52,572 hourly observations became 5,184 cells. The much smaller number of summands matters more than the byte saving against an already packed hourly archive. [Registration of the calendar and warm cut](../evaluation/PROTOCOL.md) · [Fremont verification results](warm_compression.json)

### Which information to retain

Use a chronological issue-month index $m$ and the cell index $c=3h+d$, with hour $h=0,\ldots,23$ and day class $d=0,1,2$ for weekdays, Saturday and Sunday. Calendar rules determine the 37 signs $z_{mc}$ for every intended hour in the cell. At issue, retain binary64 $q_{mc}$, the seasonal probability as actually issued under that release clock. At settlement, record $n_{mc}$ valid labels and $s_{mc}$ positives. The arrays can have implicit month and cell IDs. Calendar clocks, dictionary order and month origin must be retained or reproducible. [Frozen calendar implementation](../../round_12/evaluation/calendar_base.py)

For entry $E=(i,j,d_E)$ let $u_E=d_Ez_i z_j$, with $u_\emptyset=0$. For any permitted $A,B$, write $\eta_{mc}=\operatorname{logit}(q_{mc})+u_A+u_B$. The exact block loss is

$$
L_m(A,B)=\sum_c\left[n_{mc}\log(1+\exp\eta_{mc})-s_{mc}\eta_{mc}\right].
$$

The residual gain is $L_m(A,\emptyset)-L_m(A,B)$. At positive $N_m=\sum_c n_{mc}$, the bank consumes $L_m(A,B)/N_m$. At $N_m=0$ the gains are zero, the score table decays once and the bank skips its update. Preserve the month and its position even if all cells have zero valid outcomes. Process only arrived months in release order. For a pending warm month, keep its original $q$ table and the dated grid needed to align its later outcomes. December 2022, with 744 intended issues, was pending at the delayed fixture cut. [Warm and delayed-release contract](../BRIEF.md)

### Actual warm receipt check

The checker read the released Fremont warm panels under both clocks, verified their archived file and dictionary hashes, and checked that every hourly $q$ was identical within its cell. It compared independently accumulated hourly signed-label losses and grouped count losses. Both chose anchor ID **374** on both clocks. After residual rescoring, both chose ID **355** at the delayed cut (71 arrived months) and empty at the prompt cut (72). Applying the pending December release against the original delayed probabilities also matched. All 2,013,561 legal ordered $(A,B)$ combinations were checked on the delayed November 2022 panel, reusing 381 distinct within-month anchor shifts while retaining every catalog ID. Separate fixtures checked missing labels, reordering within cells, and a release with no valid labels. [Reproducible check](warm_compression.py) · [Prior public ledger receipt](../../round_12/evaluation/reproduction.json)

The largest difference in residual block loss across the commissioning replays was $7.28\times10^{-12}$ nats, in block mean loss $1.06\times10^{-14}$, and in a bank weight $1.23\times10^{-15}$. No prefix winner changed. Binary64 accumulation order did change 18,209 delayed and 17,185 prompt residual entry scores **after rounding to 12 decimals**, counting entries at each arrived prefix. A near tie on another input could therefore change the nominated ID. Exact-real sufficiency does not establish bitwise compatibility with the existing numerical kernel. [Precision and winner comparisons](warm_compression.json)

### Storage and work

These are logical payload bytes per standalone clock at its commissioning cut. Month origin and row/cell positions are implicit in each layout. The packed hourly layouts use the same stored $q$ per cell as the grouped layout and preserve each outcome’s position. General hourly outcomes have three states, missing, zero and one.

| Warm archive encoding | Delayed, 71 months | Prompt, 72 months |
|---|---:|---:|
| Hourly binary64 $q$, 37 signed bytes, one status byte | 2,384,088 | 2,418,312 |
| Hourly binary64 $q$, signs reconstructed, one status byte | 466,452 | 473,148 |
| Cell-shared $q$, two status bits per hour | 53,856 | 54,618 |
| Cell-shared $q$, five ternary statuses per byte | 51,276 | 52,001 |
| **Cell-shared $q$, one uint8 each for $n,s$ per cell** | **51,120** | **51,840** |
| Cell-shared $q$, one bit per hour if every label is valid | 47,376 | 48,045 |

Each count fits in a byte because a particular hour occurs at most 31 times in a month under the registered DST rule. The grouped archive saves **5.09%** against two-bit hourly storage on the prompt clock, but only 161 bytes against five-trit packing. All labels happened to be valid in these warm months, allowing the smaller one-bit hourly fixture encoding. A general one-bit scheme also needs a missingness record. Shared headers, Python objects, scratch arrays, provenance files and live pending receipts are outside these payloads. Holding the pending month’s 72 base probabilities requires another 576 bytes when charged separately. [Encoding counts](warm_compression.json)

For one residual rescore with nonempty $A$, an implementation that skips its own pair has 354 residual pair products, four offsets each, and one empty entry. The same symmetric kernel can use five softplus evaluations and two signed projection terms per pair per input unit. On the prompt history, hourly and grouped scans take **262,860 versus 25,920 softplus evaluations**, **18,610,488 versus 1,835,136 pair products** and **37,220,976 versus 3,670,272 signed projection terms** in the uncached calculation. Each still has 102,024 entry-level decays or bank-member updates per complete pass. An empty anchor permits all 355 pairs. Reusing geometry across months can avoid repeated pair-product formation in either implementation. [Kernel counted](../../round_12/prototype/panel_head.py) · [Exact operation totals for both clocks](warm_compression.json)

Grouping itself reads every settled hourly status and updates the corresponding cell counts. The grouped rescore additionally weights each cell’s softplus and linear term by its counts. A release system still needs its source edition, dated issues, and evidence associating incoming labels with the right hours. Within-cell order and individual settlements cannot be recovered from $n,s$. These figures describe a compressed training archive and a possible rescore algorithm; the study’s native elapsed times, measured allocations and custody charges remain the evidence for its actual implementation. The check used earlier Fremont warm receipts only. [Scoring script and scope](warm_compression.py)
