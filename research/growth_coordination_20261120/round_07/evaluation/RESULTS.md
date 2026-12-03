# Does intermittent search pay on real streams?

Intermittent search saved challenger evaluations in three of four reused deployments. On Jersey City it also saved **0.460 nats**. On I-94 it cost **0.478 nats** and on Beijing **7.613 nats**. The Italian CO routes ended before the schedules diverged and yielded an exact tie. These are paired outcomes on four previously examined histories, with no independent deployment or known change-onset labels.

## Primary tradeoff

Both policies serve three warm-selected specialists and an incumbent. Dense search reviews a cold challenger in eligible consecutive windows. Square search skips entire sweeps as a route accumulates visits. These counts cover every eligible hour. One candidate pair is one five-offset candidate forecast followed by its update. A negative loss difference favors square. [Protocol and costs](PROTOCOL.md) · [Recorded results](results.json)

| Stream | Hours | Dense loss | Square loss | Δ nats | Δ / 1,000 hours | Shadow pairs D / S | All pairs D / S | Pairs saved | Nats / saved pair |
|---|---|---|---|---|---|---|---|---|---|
| I-94 | 23,084 | 1,851.948 | 1,852.427 | +0.478 | +0.021 | 21,868 / 18,424 | 91,120 / 87,676 | 3,444 | +0.000139 |
| Beijing | 39,724 | 7,015.824 | 7,023.436 | +7.613 | +0.192 | 37,612 / 24,736 | 156,784 / 143,908 | 12,876 | +0.000591 |
| Jersey City | 17,516 | 2,279.144 | 2,278.684 | -0.460 | -0.026 | 16,812 / 13,926 | 69,360 / 66,474 | 2,886 | -0.000159 |
| Italian CO | 4,414 | 1,282.999 | 1,282.999 | 0 | 0 | 3,786 / 3,786 | 17,028 / 17,028 | 0 | — |

A price of 0.000139 nats per candidate pair would exactly offset the historical loss increase on I-94. Beijing required 0.000591 nats per pair. On Jersey City square achieved both lower loss and lower work, so any nonnegative price maintains its advantage under this two-term objective. Italian CO saved no pairs and has no estimable ratio. These break-even prices use only forecast loss and charged pairs. Actual elapsed time and retained state are measured separately.

## Weight handling and one-time growth

The reset arm restores the roster prior on an admission. The share arm redistributes 5% of mass at each completed actual review, including rejections. Append retains its first qualifying challenger as a fourth resident, then stops searching that route. Dense / square counts below include partial probe windows in the work counts. A partial window produces no review. A change of roster can alter all subsequent forecasts on that route.

| Stream | Transition | Square − dense nats | Shadow pairs saved | Total pairs saved | Nats / saved total pair | Reviews D / S | Admissions D / S | Four-resident hours D / S |
|---|---|---|---|---|---|---|---|---|
| I-94 | share | +0.478 | 3,444 | 3,444 | +0.000139 | 338 / 286 | 13 / 11 | 0 / 0 |
| I-94 | reset | +0.764 | 3,444 | 3,444 | +0.000222 | 338 / 286 | 13 / 11 | 0 / 0 |
| I-94 | append | 0 | 56 | 56 | +0.000000 | 147 / 147 | 3 / 3 | 12,909 / 12,909 |
| Beijing | share | +7.613 | 12,876 | 12,876 | +0.000591 | 586 / 386 | 20 / 17 | 0 / 0 |
| Beijing | reset | -0.846 | 12,876 | 12,876 | -0.000066 | 586 / 386 | 20 / 17 | 0 / 0 |
| Beijing | append | 0 | 0 | 0 | — | 37 / 37 | 5 / 5 | 37,100 / 37,100 |
| Jersey City | share | -0.460 | 2,886 | 2,886 | -0.000159 | 260 / 215 | 17 / 16 | 0 / 0 |
| Jersey City | reset | -0.652 | 2,886 | 2,886 | -0.000226 | 260 / 215 | 17 / 16 | 0 / 0 |
| Jersey City | append | 0 | 0 | 0 | — | 82 / 82 | 6 / 6 | 11,951 / 11,951 |
| Italian CO | share | 0 | 0 | 0 | — | 57 / 57 | 4 / 4 | 0 / 0 |
| Italian CO | reset | 0 | 0 | 0 | — | 57 / 57 | 4 / 4 | 0 / 0 |
| Italian CO | append | 0 | 0 | 0 | — | 22 / 22 | 3 / 3 | 2,384 / 2,384 |

On Beijing, the direction of the schedule contrast changed with the treatment of ensemble weights. Square cost 7.613 nats with sharing and saved 0.846 with reset. Dense sharing itself saved 11.607 nats over dense reset, and square sharing saved 3.148 over square reset. Both schedules admitted more features under replacement than under append on every stream. The two append policies issued identical forecasts on all four streams. On I-94 one unfinished probe window cost dense 56 additional pairs without a review or a later change in forecasting.

**Append work by component.** Every retained fourth specialist is charged on each later visit after search stops. For these four histories, dense and square reached the same fourth-resident occupancy.

| Stream | Dense resident | Dense shadow | Dense total pairs | Square resident | Square shadow | Square total pairs |
|---|---|---|---|---|---|---|
| I-94 | 82,161 | 9,535 | 91,696 | 82,161 | 9,479 | 91,640 |
| Beijing | 156,272 | 2,368 | 158,640 | 156,272 | 2,368 | 158,640 |
| Jersey City | 64,499 | 5,309 | 69,808 | 64,499 | 5,309 | 69,808 |
| Italian CO | 15,626 | 1,466 | 17,092 | 15,626 | 1,466 | 17,092 |

## Cumulative log loss

All values are cumulative natural log loss. Each stream has one chronology and label set shared across arms. FTRL is the common base. Legacy is the round-six adaptive policy. The native and equally instrumented fixed implementations use the same intended mathematical model. The loss table uses the native fixed forecast and the timing table lists both implementations.

| Policy | I-94 | Beijing | Jersey City | Italian CO |
|---|---|---|---|---|
| dense_share | 1,851.9484 | 7,015.8235 | 2,279.1437 | 1,282.9988 |
| square_share | 1,852.4265 | 7,023.4364 | 2,278.6839 | 1,282.9988 |
| dense_reset | 1,852.6095 | 7,027.4309 | 2,289.6085 | 1,285.3267 |
| square_reset | 1,853.3733 | 7,026.5846 | 2,288.9566 | 1,285.3267 |
| dense_append | 1,855.0721 | 7,050.7521 | 2,297.2138 | 1,284.2654 |
| square_append | 1,855.0721 | 7,050.7521 | 2,297.2138 | 1,284.2654 |
| fixed3 | 1,863.9062 | 7,070.4264 | 2,313.3324 | 1,284.2718 |
| fixed4 | 1,863.4937 | 7,071.2366 | 2,313.2756 | 1,284.3791 |
| full | 1,862.9540 | 7,049.3384 | 2,284.2666 | 1,269.1043 |
| fixed3_share | 1,860.5814 | 7,066.4877 | 2,299.9020 | 1,282.6288 |
| fixed4_share | 1,860.8787 | 7,067.9336 | 2,299.5921 | 1,282.8057 |
| full_share | 1,862.7551 | 7,040.5377 | 2,266.2733 | 1,267.4572 |
| additive | 1,849.7780 | 7,051.1849 | 2,310.4216 | 1,294.9385 |
| legacy | 1,861.1837 | 7,037.1654 | 2,290.3138 | 1,284.1370 |
| ftrl | 1,867.5741 | 7,083.0993 | 2,295.4686 | 1,292.0668 |

Across the six duplicated fixed controls, the largest absolute per-hour native versus metered probability difference was 1.44e-15. Full-precision losses of both implementations are stored by stream and month. [Losses and implementation checks](results.json)

## Warm acquisition and deployed state

All policies use the same warmed routes and one pre-update FTRL probability. Native fixed selectors rank two-sided warm likelihoods. Additive selects four signed predictors one at a time using supervised scores conditional on its earlier choices, then revisits every warm label to fit its correction. Times below are deployment-head construction medians over three passes. The input count covers the additive selector’s warm dictionary. Its ridge solves and chronological replay incur additional work.

| Stream | Warm labels | Cut routes | Warm candidate updates | Warm + deployment bits materialized | Warm offset entries ranked by fixed3 | Additive warm input values | Additive workspace ≥ bytes | Fixed3 init µs | Additive init ms |
|---|---|---|---|---|---|---|---|---|---|
| I-94 | 17,491 | 6 | 787,095 | 1,825,875 | 2,700 | 787,095 | 1,049,760 | 150.3 | 137.45 |
| Beijing | 2,033 | 5 | 91,485 | 1,879,065 | 2,250 | 91,485 | 146,520 | 132.7 | 19.36 |
| Jersey City | 17,540 | 7 | 789,300 | 1,577,520 | 3,150 | 789,300 | 902,160 | 161.5 | 141.55 |
| Italian CO | 3,257 | 6 | 146,565 | 345,195 | 2,700 | 146,565 | 195,480 | 149.8 | 28.81 |

Rows below give **initial / final / peak** retained numeric bytes. Heads count arrays they own. Native additive includes coefficient, selected-ID and gradient-accumulator buffers. The common FTRL, Python objects, construction workspace and transient arrays are outside these state counts. Peaks measure persistent state during the actual trajectory. The full Bayesian head is the original vectorized implementation. [Numerical accounting](baselines.py) · [Scheduled heads](../prototype/search_bank.py)

| Head | I-94 | Beijing | Jersey City | Italian CO |
|---|---|---|---|---|
| dense_share | 2,576 / 2,688 / 2,688 | 2,128 / 2,240 / 2,240 | 3,024 / 3,136 / 3,136 | 2,128 / 2,576 / 2,576 |
| square_share | 2,576 / 2,352 / 2,688 | 2,128 / 1,904 / 2,240 | 3,024 / 3,024 / 3,136 | 2,128 / 2,576 / 2,576 |
| dense_reset | 2,576 / 2,688 / 2,688 | 2,128 / 2,240 / 2,240 | 3,024 / 3,136 / 3,136 | 2,128 / 2,576 / 2,576 |
| square_reset | 2,576 / 2,352 / 2,688 | 2,128 / 1,904 / 2,240 | 3,024 / 3,024 / 3,136 | 2,128 / 2,576 / 2,576 |
| dense_append | 2,576 / 2,640 / 2,688 | 2,128 / 2,160 / 2,192 | 3,024 / 3,040 / 3,136 | 2,128 / 2,528 / 2,528 |
| square_append | 2,576 / 2,528 / 2,688 | 2,128 / 2,160 / 2,192 | 3,024 / 3,040 / 3,136 | 2,128 / 2,528 / 2,528 |
| fixed3 | 2,080 / 2,080 / 2,080 | 1,744 / 1,744 / 1,744 | 2,416 / 2,416 / 2,416 | 2,080 / 2,080 / 2,080 |
| fixed4 | 2,664 / 2,664 / 2,664 | 2,232 / 2,232 / 2,232 | 3,096 / 3,096 / 3,096 | 2,664 / 2,664 / 2,664 |
| full | 24,448 / 24,448 / 24,448 | 20,440 / 20,440 / 20,440 | 28,456 / 28,456 / 28,456 | 24,448 / 24,448 / 24,448 |
| fixed3_share | 2,168 / 2,168 / 2,168 | 1,816 / 1,816 / 1,816 | 2,520 / 2,520 / 2,520 | 2,168 / 2,168 / 2,168 |
| fixed4_share | 2,752 / 2,752 / 2,752 | 2,304 / 2,304 / 2,304 | 3,200 / 3,200 / 3,200 | 2,752 / 2,752 / 2,752 |
| full_share | 24,536 / 24,536 / 24,536 | 20,512 / 20,512 / 20,512 | 28,560 / 28,560 / 28,560 | 24,536 / 24,536 / 24,536 |
| additive | 384 / 384 / 384 | 320 / 320 / 320 | 448 / 448 / 448 | 384 / 384 / 384 |
| legacy | 2,808 / 2,808 / 2,808 | 2,352 / 2,352 / 2,352 | 3,264 / 3,264 / 3,264 | 2,808 / 2,808 / 2,808 |

## Measured forecast and update times

Entries show median **forecast / update µs per eligible case** across three rotated-order passes. The common adapter materializes all 45 bits before any head reads them. Search savings reduce downstream candidate accesses. Scheduled and metered fixed heads charge forecast and update reads separately. Native banks reuse the reached sides cached in the forecast ticket. Additive reads its four selected bits again on update and fits four scalar slopes, a bias and a common gradient accumulator. Per-head timings exclude shared FTRL, feature generation, ledgers and reporting. [Timings, ranges and raw passes](timing.json)

| Measured head | I-94 | Beijing | Jersey City | Italian CO |
|---|---|---|---|---|
| dense_share | 19.12 / 11.30 | 19.22 / 11.39 | 19.46 / 11.50 | 18.93 / 11.08 |
| square_share | 18.34 / 10.73 | 17.87 / 10.52 | 18.64 / 10.85 | 18.76 / 10.75 |
| dense_reset | 18.74 / 10.70 | 18.87 / 10.84 | 19.04 / 10.90 | 18.62 / 10.57 |
| square_reset | 18.19 / 10.41 | 17.76 / 10.26 | 18.49 / 10.54 | 18.49 / 10.49 |
| dense_append | 17.05 / 9.96 | 16.10 / 9.60 | 17.02 / 9.99 | 16.86 / 9.84 |
| square_append | 17.06 / 9.91 | 16.14 / 9.62 | 17.06 / 10.02 | 16.88 / 9.88 |
| legacy | 16.35 / 11.14 | 16.39 / 11.21 | 16.69 / 11.41 | 16.30 / 11.06 |
| fixed3 | 14.04 / 5.71 | 14.02 / 5.77 | 14.13 / 5.80 | 13.97 / 5.80 |
| metered_fixed3 | 16.30 / 10.23 | 16.85 / 10.44 | 17.03 / 10.34 | 16.80 / 10.20 |
| fixed4 | 13.88 / 5.62 | 14.08 / 5.72 | 14.15 / 5.64 | 13.82 / 5.62 |
| metered_fixed4 | 16.25 / 9.83 | 16.80 / 9.97 | 16.60 / 10.09 | 16.37 / 9.82 |
| full | 15.70 / 6.97 | 16.34 / 7.16 | 16.32 / 7.08 | 16.05 / 7.06 |
| metered_full | 24.20 / 16.74 | 24.12 / 16.84 | 24.62 / 17.05 | 24.10 / 16.71 |
| fixed3_share | 13.27 / 6.04 | 13.78 / 6.25 | 13.71 / 6.30 | 13.46 / 6.15 |
| metered_fixed3_share | 15.97 / 9.55 | 15.97 / 9.68 | 16.19 / 9.72 | 16.07 / 9.50 |
| fixed4_share | 13.25 / 5.81 | 13.75 / 5.98 | 13.64 / 6.00 | 13.46 / 5.92 |
| metered_fixed4_share | 15.94 / 9.58 | 16.07 / 9.67 | 16.31 / 9.74 | 16.13 / 9.56 |
| full_share | 15.53 / 7.21 | 15.85 / 7.38 | 15.85 / 7.40 | 15.76 / 7.33 |
| metered_full_share | 23.70 / 16.42 | 24.05 / 16.74 | 24.04 / 16.85 | 23.72 / 16.38 |
| additive | 3.64 / 2.73 | 3.70 / 2.84 | 3.80 / 2.91 | 3.59 / 2.75 |
| ftrl | 1.23 / 2.04 | 1.31 / 2.13 | 1.07 / 2.08 | 1.85 / 2.02 |

FTRL is timed during the one shared preparation pass. It has no separate fixed-bank commission or challenger. Native fixed3/fixed4 and their sharing counterparts call compact route-local numerical banks. Metered rows use the same outer implementation as the scheduled policies.

The additive head had the lowest loss on I-94 and used 3.64 µs to forecast and 2.73 µs to update there. Dense sharing had the lowest Beijing loss. Full sharing led on Jersey City and Italian CO. On both streams its native implementation updated faster than either primary scheduled arm. On Beijing the square head reduced median forecast and update times to 17.87 and 10.52 µs, against 19.22 and 11.39 for dense. The Italian CO paths performed identical candidate work, yet their wall times differed across measured calls. The timing differences there give a direct check on host and measurement variation.

## Exposure on each deployment route

The exact common-prefix check compares each dense/square pair, including forecasts, resident IDs, charged probe, review, admission and eviction. It includes local visit 5,760 and sums the qualifying rows across all routes. The earliest unequal issued probability for the primary pair occurred on local visit 5,825 in all three distinguishable streams, after the first extra 64-label window closed.

| Stream | Rows in verified common prefix per pair | Routes wholly inside it | First differing primary forecast (deployment case, route) |
|---|---|---|---|
| I-94 | 19,448 | 6, 9, 10 | 2018-02-16T20:00:00 (17,674, route 8) |
| Beijing | 22,944 | 5, 6 | 2011-12-16T14:00:00 (13,722, route 3) |
| Jersey City | 14,438 | 3, 7, 8, 10, 11, 12 | 2022-06-25T00:00:00-04:00 (12,958, route 6) |
| Italian CO | 4,414 | 5, 6, 7, 8, 9, 10 | No difference |

The first opportunity for the schedule clocks to differ is local visit 5,761. Each of the 45 features has one 64-visit slot. Resident slots and idle cycles skip shadow evaluation. D / S counts refer to the primary shared-weight pair. Partial gives the number of charged visits in an unfinished final window. A positive or negative route delta contributes directly to its stream total.

| Stream | Route | Visits | Square idle | Actual shadow D / S | Reviews D / S | Admits D / S | Partial D / S | Δ loss, nats |
|---|---|---|---|---|---|---|---|---|
| I-94 | 5 | 7,659 | 1,899 | 7,275 / 5,440 | 113 / 85 | 6 / 4 | 43 / 0 | +0.338 |
| I-94 | 6 | 594 | 0 | 594 / 594 | 9 / 9 | 0 / 0 | 18 / 18 | 0 |
| I-94 | 7 | 5,816 | 56 | 5,432 / 5,376 | 84 / 84 | 0 / 0 | 56 / 0 | 0 |
| I-94 | 8 | 7,441 | 1,681 | 6,993 / 5,440 | 109 / 85 | 5 / 5 | 17 / 0 | +0.140 |
| I-94 | 9 | 817 | 0 | 817 / 817 | 12 / 12 | 2 / 2 | 49 / 49 | 0 |
| I-94 | 10 | 757 | 0 | 757 / 757 | 11 / 11 | 0 / 0 | 53 / 53 | 0 |
| Beijing | 3 | 17,605 | 8,965 | 16,645 / 8,256 | 260 / 129 | 9 / 6 | 5 / 0 | +7.991 |
| Beijing | 5 | 3,358 | 0 | 3,230 / 3,230 | 50 / 50 | 2 / 2 | 30 / 30 | 0 |
| Beijing | 6 | 2,306 | 0 | 2,306 / 2,306 | 36 / 36 | 1 / 1 | 2 / 2 | 0 |
| Beijing | 7 | 9,164 | 3,404 | 8,588 / 5,504 | 134 / 86 | 2 / 2 | 12 / 0 | -0.000 |
| Beijing | 8 | 7,291 | 1,531 | 6,843 / 5,440 | 106 / 85 | 6 / 6 | 59 / 0 | -0.378 |
| Jersey City | 3 | 3,466 | 0 | 3,274 / 3,274 | 51 / 51 | 3 / 3 | 10 / 10 | 0 |
| Jersey City | 6 | 8,838 | 3,078 | 8,390 / 5,504 | 131 / 86 | 4 / 3 | 6 / 0 | -0.460 |
| Jersey City | 7 | 2,007 | 0 | 2,007 / 2,007 | 31 / 31 | 5 / 5 | 23 / 23 | 0 |
| Jersey City | 8 | 765 | 0 | 701 / 701 | 10 / 10 | 0 / 0 | 61 / 61 | 0 |
| Jersey City | 10 | 614 | 0 | 614 / 614 | 9 / 9 | 1 / 1 | 38 / 38 | 0 |
| Jersey City | 11 | 1,028 | 0 | 1,028 / 1,028 | 16 / 16 | 2 / 2 | 4 / 4 | 0 |
| Jersey City | 12 | 798 | 0 | 798 / 798 | 12 / 12 | 2 / 2 | 30 / 30 | 0 |
| Italian CO | 5 | 1,821 | 0 | 1,821 / 1,821 | 28 / 28 | 2 / 2 | 29 / 29 | 0 |
| Italian CO | 6 | 1,191 | 0 | 999 / 999 | 15 / 15 | 1 / 1 | 39 / 39 | 0 |
| Italian CO | 7 | 375 | 0 | 311 / 311 | 4 / 4 | 0 / 0 | 55 / 55 | 0 |
| Italian CO | 8 | 844 | 0 | 652 / 652 | 10 / 10 | 1 / 1 | 12 / 12 | 0 |
| Italian CO | 9 | 52 | 0 | 0 / 0 | 0 / 0 | 0 / 0 | 0 / 0 | 0 |
| Italian CO | 10 | 131 | 0 | 3 / 3 | 0 / 0 | 0 / 0 | 3 / 3 | 0 |

The source includes first-observed probe, review, admission and readmission dates by route and policy, the opening and closing roster IDs, all qualifying admissions and the next-visit eligibility of each change. These labels supply observed forecast performance. The date of an underlying physical regime change and the truth of a historical promotion are unknown. [Route histories and admissions](results.json)

## Calendar-month contributions

Every full or partial source month is included. Δ gives square minus dense cumulative nats. Pairs saved gives dense minus square total candidate pairs for the primary shared-weight comparison. Months before the first exposed route can show exact ties. A changed roster or weight can continue to affect loss outside the month in which a probe was skipped. [Per-month arm losses and counters](results.json)

### I-94

| Month | Hours | Share Δ nats | Share pairs saved | Reset Δ nats | Append Δ nats |
|---|---|---|---|---|---|
| 2016-01 | 461 | 0 | 0 | 0 | 0 |
| 2016-02 | 509 | 0 | 0 | 0 | 0 |
| 2016-03 | 472 | 0 | 0 | 0 | 0 |
| 2016-04 | 601 | 0 | 0 | 0 | 0 |
| 2016-05 | 720 | 0 | 0 | 0 | 0 |
| 2016-06 | 713 | 0 | 0 | 0 | 0 |
| 2016-07 | 738 | 0 | 0 | 0 | 0 |
| 2016-08 | 743 | 0 | 0 | 0 | 0 |
| 2016-09 | 711 | 0 | 0 | 0 | 0 |
| 2016-10 | 724 | 0 | 0 | 0 | 0 |
| 2016-11 | 718 | 0 | 0 | 0 | 0 |
| 2016-12 | 728 | 0 | 0 | 0 | 0 |
| 2017-01 | 744 | 0 | 0 | 0 | 0 |
| 2017-02 | 657 | 0 | 0 | 0 | 0 |
| 2017-03 | 740 | 0 | 0 | 0 | 0 |
| 2017-04 | 711 | 0 | 0 | 0 | 0 |
| 2017-05 | 744 | 0 | 0 | 0 | 0 |
| 2017-06 | 720 | 0 | 0 | 0 | 0 |
| 2017-07 | 738 | 0 | 0 | 0 | 0 |
| 2017-08 | 743 | 0 | 0 | 0 | 0 |
| 2017-09 | 716 | 0 | 0 | 0 | 0 |
| 2017-10 | 744 | 0 | 0 | 0 | 0 |
| 2017-11 | 716 | 0 | 0 | 0 | 0 |
| 2017-12 | 740 | 0 | 0 | 0 | 0 |
| 2018-01 | 742 | 0 | 0 | 0 | 0 |
| 2018-02 | 672 | +0.002 | 253 | 0 | 0 |
| 2018-03 | 733 | -0.001 | 475 | +0.766 | 0 |
| 2018-04 | 720 | -0.027 | 465 | -0.275 | 0 |
| 2018-05 | 743 | -0.214 | 496 | -1.067 | 0 |
| 2018-06 | 719 | +0.132 | 405 | +0.642 | 0 |
| 2018-07 | 744 | +0.397 | 481 | +0.776 | 0 |
| 2018-08 | 740 | +0.446 | 355 | +0.819 | 0 |
| 2018-09 | 720 | -0.256 | 514 | -0.898 | 0 |

### Beijing

| Month | Hours | Share Δ nats | Share pairs saved | Reset Δ nats | Append Δ nats |
|---|---|---|---|---|---|
| 2010-04 | 718 | 0 | 0 | 0 | 0 |
| 2010-05 | 737 | 0 | 0 | 0 | 0 |
| 2010-06 | 565 | 0 | 0 | 0 | 0 |
| 2010-07 | 744 | 0 | 0 | 0 | 0 |
| 2010-08 | 676 | 0 | 0 | 0 | 0 |
| 2010-09 | 468 | 0 | 0 | 0 | 0 |
| 2010-10 | 742 | 0 | 0 | 0 | 0 |
| 2010-11 | 664 | 0 | 0 | 0 | 0 |
| 2010-12 | 744 | 0 | 0 | 0 | 0 |
| 2011-01 | 672 | 0 | 0 | 0 | 0 |
| 2011-02 | 672 | 0 | 0 | 0 | 0 |
| 2011-03 | 625 | 0 | 0 | 0 | 0 |
| 2011-04 | 536 | 0 | 0 | 0 | 0 |
| 2011-05 | 712 | 0 | 0 | 0 | 0 |
| 2011-06 | 711 | 0 | 0 | 0 | 0 |
| 2011-07 | 741 | 0 | 0 | 0 | 0 |
| 2011-08 | 570 | 0 | 0 | 0 | 0 |
| 2011-09 | 719 | 0 | 0 | 0 | 0 |
| 2011-10 | 616 | 0 | 0 | 0 | 0 |
| 2011-11 | 715 | 0 | 0 | 0 | 0 |
| 2011-12 | 743 | +0.006 | 128 | 0 | 0 |
| 2012-01 | 670 | -0.019 | 257 | 0 | 0 |
| 2012-02 | 690 | +0.035 | 305 | 0 | 0 |
| 2012-03 | 740 | -0.123 | 294 | +0.053 | 0 |
| 2012-04 | 719 | +0.070 | 348 | +0.130 | 0 |
| 2012-05 | 691 | -0.192 | 270 | -0.561 | 0 |
| 2012-06 | 708 | -0.233 | 279 | -0.447 | 0 |
| 2012-07 | 688 | +0.683 | 326 | +0.071 | 0 |
| 2012-08 | 623 | +1.210 | 333 | +0.411 | 0 |
| 2012-09 | 714 | +1.005 | 331 | +0.689 | 0 |
| 2012-10 | 740 | +0.131 | 308 | +0.165 | 0 |
| 2012-11 | 698 | +0.052 | 357 | +0.104 | 0 |
| 2012-12 | 614 | -0.142 | 154 | -0.607 | 0 |
| 2013-01 | 739 | +1.716 | 241 | +1.566 | 0 |
| 2013-02 | 671 | +0.555 | 279 | +0.592 | 0 |
| 2013-03 | 739 | -0.537 | 235 | -0.608 | 0 |
| 2013-04 | 715 | -0.430 | 403 | -2.345 | 0 |
| 2013-05 | 727 | -1.057 | 466 | -0.113 | 0 |
| 2013-06 | 718 | -0.356 | 364 | -0.044 | 0 |
| 2013-07 | 737 | +0.383 | 274 | +0.060 | 0 |
| 2013-08 | 735 | +0.456 | 136 | +0.023 | 0 |
| 2013-09 | 717 | -0.092 | 177 | -0.006 | 0 |
| 2013-10 | 738 | -0.146 | 131 | +0.048 | 0 |
| 2013-11 | 718 | -0.039 | 99 | -0.002 | 0 |
| 2013-12 | 724 | -0.035 | 183 | -0.001 | 0 |
| 2014-01 | 737 | +0.011 | 361 | +0.001 | 0 |
| 2014-02 | 669 | +0.221 | 313 | -0.038 | 0 |
| 2014-03 | 743 | -0.097 | 381 | +0.044 | 0 |
| 2014-04 | 717 | -0.140 | 557 | -0.007 | 0 |
| 2014-05 | 742 | -0.178 | 622 | -0.007 | 0 |
| 2014-06 | 703 | +1.955 | 561 | -0.090 | 0 |
| 2014-07 | 737 | +1.183 | 512 | -0.007 | 0 |
| 2014-08 | 733 | +0.541 | 602 | +0.069 | 0 |
| 2014-09 | 715 | +1.694 | 606 | -0.002 | 0 |
| 2014-10 | 743 | +0.226 | 596 | +0.001 | 0 |
| 2014-11 | 706 | -0.061 | 522 | +0.005 | 0 |
| 2014-12 | 716 | -0.642 | 565 | +0.005 | 0 |

### Jersey City

| Month | Hours | Share Δ nats | Share pairs saved | Reset Δ nats | Append Δ nats |
|---|---|---|---|---|---|
| 2021-01 | 744 | 0 | 0 | 0 | 0 |
| 2021-02 | 672 | 0 | 0 | 0 | 0 |
| 2021-03 | 743 | 0 | 0 | 0 | 0 |
| 2021-04 | 720 | 0 | 0 | 0 | 0 |
| 2021-05 | 744 | 0 | 0 | 0 | 0 |
| 2021-06 | 720 | 0 | 0 | 0 | 0 |
| 2021-07 | 744 | 0 | 0 | 0 | 0 |
| 2021-08 | 744 | 0 | 0 | 0 | 0 |
| 2021-09 | 720 | 0 | 0 | 0 | 0 |
| 2021-10 | 744 | 0 | 0 | 0 | 0 |
| 2021-11 | 719 | 0 | 0 | 0 | 0 |
| 2021-12 | 744 | 0 | 0 | 0 | 0 |
| 2022-01 | 744 | 0 | 0 | 0 | 0 |
| 2022-02 | 672 | 0 | 0 | 0 | 0 |
| 2022-03 | 743 | 0 | 0 | 0 | 0 |
| 2022-04 | 720 | 0 | 0 | 0 | 0 |
| 2022-05 | 744 | 0 | 0 | 0 | 0 |
| 2022-06 | 720 | -0.003 | 170 | 0 | 0 |
| 2022-07 | 744 | -0.015 | 483 | 0 | 0 |
| 2022-08 | 744 | +0.176 | 553 | 0 | 0 |
| 2022-09 | 720 | -0.200 | 509 | 0 | 0 |
| 2022-10 | 744 | +0.016 | 397 | -0.125 | 0 |
| 2022-11 | 719 | -0.370 | 422 | -0.430 | 0 |
| 2022-12 | 744 | -0.065 | 352 | -0.096 | 0 |

### Italian CO

| Month | Hours | Share Δ nats | Share pairs saved | Reset Δ nats | Append Δ nats |
|---|---|---|---|---|---|
| 2004-09 | 556 | 0 | 0 | 0 | 0 |
| 2004-10 | 392 | 0 | 0 | 0 | 0 |
| 2004-11 | 679 | 0 | 0 | 0 | 0 |
| 2004-12 | 640 | 0 | 0 | 0 | 0 |
| 2005-01 | 676 | 0 | 0 | 0 | 0 |
| 2005-02 | 663 | 0 | 0 | 0 | 0 |
| 2005-03 | 723 | 0 | 0 | 0 | 0 |
| 2005-04 | 85 | 0 | 0 | 0 | 0 |
