# What a branch adds above the updating west calendar

The public calendar already distinguishes every hour and day type available to the growing tree. A branch can still help by pooling recent errors across several of those cells while the calendar retains older counts. On the **23,611 west readings actually released to learners** in 2018–21, the delayed A-support tree saved 178.90 nats over the direct calendar. That saving comprised **317.62 nats gained** in cell-quarters with no busy reading and **138.73 nats lost** in cell-quarters with any busy reading. A single refittable root saved another 96.33 nats over the tree on these same issued observations. These are descriptive results on the feedback tape, separate from the prespecified withheld-A endpoint. [Public protocol](../evaluation/PROTOCOL.md) · [Original-issue receipt](../evaluation/execution_receipt.json) · [Read-only checker](check_calendar.py)

## The information and the update rule

Let C encode local clock hour × weekday/Saturday/Sunday. The 23 hour thresholds and the three day-type indicators are deterministic functions of these 72 cells. Conditional on C, quarter, issue date and available history, routing an hour through any issued tree adds zero conditional mutual information about west demand. Its leaves group existing cells. Distinct estimates for the same cell can still have different forecast losses. The direct table estimates a separate historical rate for each cell and season. The tree can apply a common recent log-odds correction across a group and can change that correction over time. Its four-release ranking history and prospective confirmation determine when the correction is served. A change at a particular date can therefore affect many related cells before their own accumulated counts move appreciably.

In one cell let N,Y count all known and busy west outcomes across arrived seasons. Let n_q,y_q be the corresponding counts for calendar quarter q, accumulated across years. The pooled rate is P=(Y+1)/(N+2), and the issued direct probability is M_q=(y_q+32P)/(n_q+32). A newly released batch from quarter h supplies r known west observations, of which x are busy. With I=1 if q=h and zero otherwise, the exact updates are

$$
P'-P=\frac{x-rP}{N+2+r},\qquad
M'_q-M_q=\frac{I(x-rM_q)+32(P'-P)}{n_q+32+Ir}.
$$

The same-quarter estimate moves through both the local count and its pooled target. Another quarter of the same cell moves only through the second term. Other cells receive no update from these readings. A known quiet reading increments r and contributes zero to x. An absent west reading increments neither count, including when east is known. The auxiliary east-given-west table can change in a different way while leaving this west rate intact. The original month and feedback delay determine which counts have arrived. [Direct calendar implementation](../evaluation/direct_calendar.py)

If the true conditional west rate equals M_q, a nonzero correction b in that cell increases its expected log loss by KL(Bern(M_q) ‖ Bern(σ(logit M_q+b))). The excess is strictly positive wherever b differs from zero. Conversely, if recent broad changes leave true rates above M_q by approximately the same log-odds offset in several cells, pooling evidence about b can improve their forecasts. With a stable cell-quarter rate and an increasing representative sample for that cell-quarter, the fixed weight 32 has vanishing relative influence. Any lasting advantage of a residual correction then requires some further estimation error or changing demand.

**Two finite outcomes for the same calendar and branch.** Consider equally common morning and afternoon cells. Each starts with 100 busy west readings among 1,000 pooled observations, and 20 busy among 200 for the current quarter, giving M=.100110. Each then receives 16 same-quarter observations. Two are busy in the morning and four in the afternoon. The calendar now issues .101765 and .110083. If the true morning probability remains .100110 and the true afternoon probability has shifted to σ(logit(.100110)+1)=.232187, the afternoon branch corrects faster. If current truth instead coincides with the updated direct calendar in both cells, the same branch overpredicts.

| True rates for the next 32 morning and 32 afternoon hours | Direct-calendar loss | Best grid root loss | Afternoon +1 tree loss |
|---|---:|---:|---:|
| Persistent afternoon shift | 29.67084 | 28.60713 (b=+.5) | 27.78458 |
| Updated direct calendar is calibrated | 21.62025 | 21.62025 (b=0) | 23.64133 |

These are expected Bernoulli losses in nats on the same 64 hours. The example prices the stated issued branches and does not assume that the short review actually opens or qualifies. [Finite update and risk check](check_calendar.py)

## What persisted on the field path?

The checker reconstructed *every* original pooled and quarter count from visible west readings, using release-before-issue chronology on both clocks. It then joined the sealed native west forecasts to the same visible readings. The direct calendar, A-support tree, root and bank had identical west forecasts within each clock across the natural-east and permanent-east scenarios. Consequently each clock is counted once. No withheld west label, assignment, nominee or split-parent shadow enters this comparison.

For each of 16 successive calendar quarters and 72 cells, sum the signed west residual R=Σ(y−m_issued) over hours with visible west. Positive R indicates underprediction, negative R overprediction. Of 1,152 possible cell-quarters, 1,080 had any visible reading and only 165 had any busy reading. For “next quarter” compare the same cell in consecutive quarters. For “same season next year” compare it four quarters later. Both epochs must contain visible readings. The restricted rows require at least one busy reading in **both** epochs. Each entry counts twice underpredicted / twice overpredicted / reversed sign. There were no residual ties. Pairs reuse epochs and share day-level conditions.

| Pair definition | Eligible pairs | Delayed direct | Delayed A-support | Prompt direct | Prompt A-support |
|---|---:|---:|---:|---:|---:|
| Next quarter, all | 1,008 | 22 / 875 / 111 | 16 / 862 / 130 | 23 / 874 / 111 | 30 / 825 / 153 |
| Next quarter, busy in both | 74 | 22 / 12 / 40 | 16 / 34 / 24 | 23 / 12 / 39 | 30 / 14 / 30 |
| Same season next year, all | 792 | 1 / 694 / 97 | 16 / 674 / 102 | 1 / 692 / 99 | 19 / 649 / 124 |
| Same season next year, busy in both | 38 | 1 / 22 / 15 | 16 / 5 / 17 | 1 / 21 / 16 | 19 / 1 / 18 |

Many persistent negative signs followed from observing only quiet hours while issuing positive probabilities. Persistence of a sign measures neither its magnitude nor calibrated uncertainty. On the delayed clock there were 859 adjacent-epoch pairs where the A-support tree changed its next-epoch total probability in the direction suggested by the prior direct-calendar residual. It reduced the next epoch’s absolute residual in 783 and increased it in 76, saving 221.52 nats in aggregate. Restricting to the 53 such pairs with busy hours in both epochs, it reduced the residual in 14, increased it in 39 and cost **130.14 nats**. This is a retrospective match of the prior sign with the already-issued correction. At two-month lag the entire previous quarter’s labels had not necessarily arrived at the first issue of the next quarter.

| Clock and issued forecast | Predicted busy count (actual 422) | Sum of absolute cell-quarter residuals | Visible west log loss, nats |
|---|---:|---:|---:|
| Delayed direct | 1,019.38 | 858.18 | 1,931.62 |
| Delayed A-support | 812.43 | 644.14 | 1,752.73 |
| Delayed root | 682.53 | 537.78 | 1,656.40 |
| Delayed stump bank | 622.36 | 511.00 | 1,666.50 |
| Prompt direct | 1,005.54 | 835.11 | 1,912.21 |
| Prompt A-support | 543.82 | 441.92 | 1,588.71 |
| Prompt root | 574.96 | 476.93 | 1,620.66 |
| Prompt stump bank | 581.58 | 452.41 | 1,598.33 |

Across the 165 delayed cell-quarters containing busy hours, direct beat A-support on realized west loss in 98 and lost in 67. Across the 915 quiet-only cell-quarters it beat A-support in 150 and lost in 765. On the prompt clock, counts where direct won / tied / lost were 76 / 12 / 77 in the busy group and 96 / 4 / 815 in the quiet-only group. These strata are defined using outcomes of the epoch. They do not supply an issue-time rule for choosing a predictor.

| Year | Known west | Busy | Delayed residual direct / tree | Delayed gain of tree, nats | Prompt gain of tree, nats |
|---|---:|---:|---:|---:|---:|
| 2018 | 6,550 | 264 | −36.95 / −315.34 | −126.36 | −11.61 |
| 2019 | 6,502 | 50 | −249.14 / −59.65 | +140.70 | +159.96 |
| 2020 | 6,551 | 108 | −152.76 / +38.80 | +49.97 | +47.96 |
| 2021 | 4,008 | 0 | −158.53 / −54.23 | +114.59 | +127.18 |

The original direct calendar beat the growing tree in 2018 on both clocks. In 2021 every visible west target was quiet, so reducing positive probabilities helped. Missing and administratively withheld west hours remain outside these totals. Reproduce them with the standard-library checker below. [Input locking and release rules](../evaluation/CONTRACT.md)

~~~sh
python3 -B research/growth_coordination_20261120/round_21/theory/check_calendar.py
~~~
