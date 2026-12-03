# Results across four chronological deployments

The adaptive bank had lower cumulative log loss than the warm-selected fixed bank on all four deployments. On the fresh Italian CO stream the advantage was **0.242 nats over 4,414 hours**, or 0.055 nats per 1,000. The full bank still saved 15.033 nats over adaptive, a gap of 3.406 per 1,000, exceeding the registered +1 tolerance. Adaptive met that tolerance on all three reused streams and had strictly lower loss than full on I-94 and Beijing.

The primary policy kept three served candidates and periodically replaced one. The secondary grow policy actually increased the number served on selected routes. Grow beat fixed on all three reused streams. On Italian CO it made four expansions and lost **2.443 nats** to fixed. Because fixed, adaptive and grow start by serving four, three and one warm candidate respectively, these whole-deployment differences include their initial forecasts as well as the effects of later admissions. Each comparison describes a single time-ordered path. The fresh stream supplies one outcome-unseen test of these fixed choices.

## Full-deployment log loss

Lower loss is better. Each delta subtracts the named reference on the same observed hours. The registered tolerance is an excess over the full bank of at most +1 nat per 1,000 cases. I-94, Beijing and Jersey City were previously studied. The Italian CO stream was selected before its archive was opened. [Registered comparisons](PROTOCOL.md) · [Aggregate results](results.json)

| Stream | Arm | Hours | Total nats | Nats/hour | Δ fixed, nats | Δ fixed / 1,000 | Δ full, nats | Δ full / 1,000 | Within tolerance |
|---|---|---|---|---|---|---|---|---|---|
| I-94 | ftrl | 23,084 | 1,867.574 | 0.080903 | +4.080 | +0.177 | +4.620 | +0.200 | Yes |
| I-94 | full | 23,084 | 1,862.954 | 0.080703 | -0.540 | -0.023 | 0 | 0 | Yes |
| I-94 | fixed | 23,084 | 1,863.494 | 0.080727 | 0 | 0 | +0.540 | +0.023 | Yes |
| I-94 | adaptive | 23,084 | 1,861.184 | 0.080627 | -2.310 | -0.100 | -1.770 | -0.077 | Yes |
| I-94 | grow | 23,084 | 1,854.171 | 0.080323 | -9.322 | -0.404 | -8.783 | -0.380 | Yes |
| Beijing | ftrl | 39,724 | 7,083.099 | 0.178308 | +11.863 | +0.299 | +33.761 | +0.850 | Yes |
| Beijing | full | 39,724 | 7,049.338 | 0.177458 | -21.898 | -0.551 | 0 | 0 | Yes |
| Beijing | fixed | 39,724 | 7,071.237 | 0.178009 | 0 | 0 | +21.898 | +0.551 | Yes |
| Beijing | adaptive | 39,724 | 7,037.165 | 0.177151 | -34.071 | -0.858 | -12.173 | -0.306 | Yes |
| Beijing | grow | 39,724 | 7,032.176 | 0.177026 | -39.061 | -0.983 | -17.162 | -0.432 | Yes |
| Jersey City | ftrl | 17,516 | 2,295.469 | 0.131050 | -17.807 | -1.017 | +11.202 | +0.640 | Yes |
| Jersey City | full | 17,516 | 2,284.267 | 0.130410 | -29.009 | -1.656 | 0 | 0 | Yes |
| Jersey City | fixed | 17,516 | 2,313.276 | 0.132066 | 0 | 0 | +29.009 | +1.656 | No |
| Jersey City | adaptive | 17,516 | 2,290.314 | 0.130756 | -22.962 | -1.311 | +6.047 | +0.345 | Yes |
| Jersey City | grow | 17,516 | 2,285.259 | 0.130467 | -28.017 | -1.599 | +0.992 | +0.057 | Yes |
| Italian CO | ftrl | 4,414 | 1,292.067 | 0.292720 | +7.688 | +1.742 | +22.962 | +5.202 | No |
| Italian CO | full | 4,414 | 1,269.104 | 0.287518 | -15.275 | -3.461 | 0 | 0 | Yes |
| Italian CO | fixed | 4,414 | 1,284.379 | 0.290979 | 0 | 0 | +15.275 | +3.461 | No |
| Italian CO | adaptive | 4,414 | 1,284.137 | 0.290924 | -0.242 | -0.055 | +15.033 | +3.406 | No |
| Italian CO | grow | 4,414 | 1,286.823 | 0.291532 | +2.443 | +0.554 | +17.718 | +4.014 | No |

## Serving and search costs

One candidate forecast evaluates five logit offsets for the reached side. Every candidate forecast had one corresponding side update. A shadow candidate consumes this work while its probability is excluded from the issued mixture. Every bank also predicts and updates one incumbent per hour. FTRL is shared across banks and updates eight active tags per hour. [Work counters and scope](../prototype/API.md)

| Stream | Arm | Served forecasts | Shadow forecasts | All candidates | Reviews | Review score reads | Shadow weight reset writes | Mixture score updates | Peak bytes | End bytes |
|---|---|---|---|---|---|---|---|---|---|---|
| I-94 | full | 1,038,780 | 0 | 1,038,780 | 0 | 0 | 0 | 1,061,864 | 24,448 | 24,448 |
| I-94 | fixed | 92,336 | 0 | 92,336 | 0 | 0 | 0 | 115,420 | 2,664 | 2,664 |
| I-94 | adaptive | 69,252 | 23,084 | 92,336 | 357 | 1,785 | 3,570 | 92,336 | 2,808 | 2,808 |
| I-94 | grow | 47,878 | 44,458 | 92,336 | 357 | 2,142 | 6,810 | 70,962 | 2,760 | 2,760 |
| Beijing | full | 1,787,580 | 0 | 1,787,580 | 0 | 0 | 0 | 1,827,304 | 20,440 | 20,440 |
| Beijing | fixed | 158,896 | 0 | 158,896 | 0 | 0 | 0 | 198,620 | 2,232 | 2,232 |
| Beijing | adaptive | 119,172 | 39,724 | 158,896 | 619 | 3,095 | 6,190 | 158,896 | 2,352 | 2,352 |
| Beijing | grow | 107,776 | 51,120 | 158,896 | 619 | 3,714 | 7,890 | 147,500 | 2,336 | 2,336 |
| Jersey City | full | 788,220 | 0 | 788,220 | 0 | 0 | 0 | 805,736 | 28,456 | 28,456 |
| Jersey City | fixed | 70,064 | 0 | 70,064 | 0 | 0 | 0 | 87,580 | 3,096 | 3,096 |
| Jersey City | adaptive | 52,548 | 17,516 | 70,064 | 271 | 1,355 | 2,710 | 70,064 | 3,264 | 3,264 |
| Jersey City | grow | 31,460 | 38,604 | 70,064 | 271 | 1,626 | 5,870 | 48,976 | 3,240 | 3,240 |
| Italian CO | full | 198,630 | 0 | 198,630 | 0 | 0 | 0 | 203,044 | 24,448 | 24,448 |
| Italian CO | fixed | 17,656 | 0 | 17,656 | 0 | 0 | 0 | 22,070 | 2,664 | 2,664 |
| Italian CO | adaptive | 13,242 | 4,414 | 17,656 | 66 | 330 | 660 | 17,656 | 2,808 | 2,808 |
| Italian CO | grow | 5,930 | 11,726 | 17,656 | 66 | 396 | 1,720 | 10,344 | 2,744 | 2,744 |

Bytes cover owned persistent NumPy arrays for each bank. Warm tree storage, FTRL, Python objects, routing dictionaries, temporal buffers and transient numeric arrays fall outside this count. The three sparse methods saved 41 of 45 candidate forecasts and updates per case (91.1%). The fixed bank used all four for prediction. Adaptive spent one on search and also reviewed each route after 64 visits. Grow initially spent three on search and reduced that number on routes that expanded. FTRL alone incurred zero bank candidate evaluations. Per-month loss totals are available under each stream’s `months` entry. [Monthly losses, membership comparisons and selection counters](results.json)

## Commissioning and route exposure

| Stream | Warm labels | Cut leaves | Warm candidate updates | Warm tree bytes | Warm candidates ranked by fixed | Offset entries ranked by fixed | Final FTRL keys |
|---|---|---|---|---|---|---|---|
| I-94 | 17,491 | 6 | 787,095 | 28,104 | 270 | 2,700 | 349 |
| Beijing | 2,033 | 5 | 91,485 | 23,480 | 225 | 2,250 | 421 |
| Jersey City | 17,540 | 7 | 789,300 | 32,728 | 315 | 3,150 | 380 |
| Italian CO | 3,257 | 6 | 146,565 | 28,104 | 270 | 2,700 | 400 |

One shared warm replay trained FTRL and the original routing tree. The table sums its four measured forecast/update intervals. Commissioning columns give the median elapsed time to initialize each bank across the three passes. They exclude common warming and feature preparation.

| Stream | Warm training (s) | Full µs | Full native µs | Fixed µs | Adaptive µs | Grow µs |
|---|---|---|---|---|---|---|
| I-94 | 0.679 | 20.0 | 23.2 | 161.5 | 134.5 | 136.2 |
| Beijing | 0.077 | 17.6 | 20.2 | 121.0 | 114.1 | 118.6 |
| Jersey City | 0.688 | 31.7 | 26.3 | 159.7 | 183.2 | 163.8 |
| Italian CO | 0.125 | 18.6 | 20.7 | 149.1 | 129.4 | 136.9 |

Route IDs identify leaves of a stream’s warmed router. Fixed serves four candidates on every route, adaptive serves three, and grow starts with one and can reach three. A promotion takes effect on the next visit to that same route. Each row below contains all deployment visits to that route.

| Stream | Route | Visits | Adaptive swaps | Grow additions | Grow swaps | Final grow width | Visits at grow width 1/2/3 |
|---|---|---|---|---|---|---|---|
| I-94 | 5 | 7,659 | 3 | 2 | 1 | 3 | 640/320/6,699 |
| I-94 | 6 | 594 | 0 | 0 | 0 | 1 | 594/0/0 |
| I-94 | 7 | 5,816 | 0 | 0 | 0 | 1 | 5,816/0/0 |
| I-94 | 8 | 7,441 | 9 | 2 | 11 | 3 | 2,240/640/4,561 |
| I-94 | 9 | 817 | 2 | 2 | 0 | 3 | 128/64/625 |
| I-94 | 10 | 757 | 0 | 0 | 0 | 1 | 757/0/0 |
| Beijing | 3 | 17,605 | 9 | 2 | 6 | 3 | 704/704/16,197 |
| Beijing | 5 | 3,358 | 3 | 2 | 0 | 3 | 640/576/2,142 |
| Beijing | 6 | 2,306 | 1 | 0 | 0 | 1 | 2,306/0/0 |
| Beijing | 7 | 9,164 | 7 | 2 | 3 | 3 | 192/64/8,908 |
| Beijing | 8 | 7,291 | 7 | 2 | 3 | 3 | 1,024/320/5,947 |
| Jersey City | 3 | 3,466 | 3 | 2 | 2 | 3 | 2,752/64/650 |
| Jersey City | 6 | 8,838 | 1 | 2 | 1 | 3 | 3,520/1,984/3,334 |
| Jersey City | 7 | 2,007 | 6 | 2 | 3 | 3 | 1,088/64/855 |
| Jersey City | 8 | 765 | 0 | 0 | 0 | 1 | 765/0/0 |
| Jersey City | 10 | 614 | 1 | 1 | 0 | 2 | 64/550/0 |
| Jersey City | 11 | 1,028 | 2 | 2 | 0 | 3 | 448/128/452 |
| Jersey City | 12 | 798 | 2 | 2 | 1 | 3 | 448/128/222 |
| Italian CO | 5 | 1,821 | 2 | 1 | 0 | 2 | 1,792/29/0 |
| Italian CO | 6 | 1,191 | 2 | 0 | 0 | 1 | 1,191/0/0 |
| Italian CO | 7 | 375 | 1 | 1 | 0 | 2 | 64/311/0 |
| Italian CO | 8 | 844 | 1 | 2 | 0 | 3 | 192/128/524 |
| Italian CO | 9 | 52 | 0 | 0 | 0 | 1 | 52/0/0 |
| Italian CO | 10 | 131 | 0 | 0 | 0 | 1 | 131/0/0 |

## Measured forecast and update time

Each cell is the median of three pass-level means, followed by the minimum–maximum, in microseconds per scored case. Each pass used a rotated bank order and the same inputs. Full native calls the original fixed bank directly. Its forecasts exactly matched the wrapped full bank on all cases and timing passes. Timers exclude source reads, scoring, feature construction and shared FTRL from the bank times. FTRL times are shown separately. [Timing samples and execution environment](timing.json)

| Stream | Arm | Forecast µs/case | Update µs/case |
|---|---|---|---|
| I-94 | ftrl | 1.06 (1.03–1.07) | 2.36 (2.34–2.41) |
| I-94 | full | 23.60 (22.93–23.71) | 16.43 (16.07–17.13) |
| I-94 | fixed | 15.52 (15.49–16.17) | 9.91 (9.71–10.64) |
| I-94 | adaptive | 15.49 (15.29–16.31) | 10.27 (10.19–11.19) |
| I-94 | grow | 15.52 (15.33–15.81) | 10.30 (10.25–10.69) |
| I-94 | full_native | 15.61 (15.60–15.90) | 6.93 (6.88–7.07) |
| Beijing | ftrl | 1.12 (1.09–1.13) | 2.46 (2.43–2.51) |
| Beijing | full | 23.36 (23.05–23.76) | 16.29 (16.15–17.34) |
| Beijing | fixed | 15.58 (15.42–16.20) | 9.99 (9.67–10.66) |
| Beijing | adaptive | 15.58 (15.26–16.21) | 10.44 (10.25–11.19) |
| Beijing | grow | 15.42 (15.34–15.68) | 10.42 (10.29–10.62) |
| Beijing | full_native | 15.72 (15.61–15.78) | 7.01 (6.96–7.09) |
| Jersey City | ftrl | 1.10 (1.08–1.19) | 2.46 (2.42–2.49) |
| Jersey City | full | 23.63 (23.41–24.05) | 16.39 (16.32–17.47) |
| Jersey City | fixed | 15.90 (15.76–16.52) | 10.08 (9.75–10.84) |
| Jersey City | adaptive | 15.83 (15.66–16.46) | 10.52 (10.35–11.27) |
| Jersey City | grow | 15.80 (15.75–15.96) | 10.52 (10.41–10.69) |
| Jersey City | full_native | 15.99 (15.91–16.00) | 7.09 (7.01–7.09) |
| Italian CO | ftrl | 1.06 (1.01–1.09) | 2.37 (2.34–2.39) |
| Italian CO | full | 22.94 (22.85–23.60) | 16.01 (15.99–17.08) |
| Italian CO | fixed | 15.53 (15.14–16.08) | 9.87 (9.52–10.48) |
| Italian CO | adaptive | 15.43 (15.20–15.92) | 10.31 (10.19–10.92) |
| Italian CO | grow | 15.30 (15.28–15.40) | 10.29 (10.23–10.38) |
| Italian CO | full_native | 15.51 (15.49–15.65) | 6.94 (6.90–6.96) |

The native full bank updated in 6.93–7.09 µs per case across stream medians. Adaptive took 10.27–10.52 µs. Their forecast times were similar. Against the wrapped full bank, all three sparse policies had lower median forecast and update times on every stream. On Italian CO the wrapped full bank required 22.94 µs for its forecast and 16.01 µs for its update, while the same exhaustive predictor called directly required 15.51 and 6.94 µs. The smaller candidate count delivered a clear reduction in tracked work and bank array memory. The native implementation retained a lower combined forecast-and-update time on these runs.

## Promotion dates

Case counts begin with the first scored hour of each stream. Route visits count local deployment labels through the triggering label. Feature IDs use the registered 45-bit dictionary. Across the four streams the primary adaptive policy made 62 replacements. The grow policy made 29 expansions and 31 replacements. Each event below lists the entering feature and, for replacements, the feature it displaced. [Predicate dictionary](../../../continuation_20261120/application/features.py) · [Full event states](results.json)

| Stream | Arm | Event | Source timestamp | Case | Route | Route visit | In | Out |
|---|---|---|---|---|---|---|---|---|
| I-94 | adaptive | replacement | 2016-06-02T12:00:00 | 2,796 | 5 | 640 | 10 | 33 |
| I-94 | grow | expansion | 2016-06-02T12:00:00 | 2,796 | 5 | 640 | 27 | — |
| I-94 | adaptive | replacement | 2016-07-13T12:00:00 | 3,773 | 5 | 960 | 15 | 0 |
| I-94 | grow | expansion | 2016-07-13T12:00:00 | 3,773 | 5 | 960 | 37 | — |
| I-94 | adaptive | replacement | 2016-08-31T18:00:00 | 4,952 | 9 | 128 | 1 | 31 |
| I-94 | grow | expansion | 2016-08-31T18:00:00 | 4,952 | 9 | 128 | 1 | — |
| I-94 | adaptive | replacement | 2016-10-11T20:00:00 | 5,925 | 8 | 2,240 | 11 | 18 |
| I-94 | grow | expansion | 2016-10-11T20:00:00 | 5,925 | 8 | 2,240 | 12 | — |
| I-94 | adaptive | replacement | 2016-11-10T18:00:00 | 6,627 | 9 | 192 | 2 | 1 |
| I-94 | grow | expansion | 2016-11-10T18:00:00 | 6,627 | 9 | 192 | 4 | — |
| I-94 | adaptive | replacement | 2016-12-26T21:00:00 | 7,716 | 8 | 2,880 | 23 | 11 |
| I-94 | grow | expansion | 2016-12-26T21:00:00 | 7,716 | 8 | 2,880 | 33 | — |
| I-94 | adaptive | replacement | 2017-01-02T16:00:00 | 7,879 | 8 | 2,944 | 24 | 23 |
| I-94 | grow | replacement | 2017-01-02T16:00:00 | 7,879 | 8 | 2,944 | 35 | 33 |
| I-94 | adaptive | replacement | 2017-05-15T20:00:00 | 11,047 | 8 | 3,840 | 38 | 19 |
| I-94 | grow | replacement | 2017-05-15T20:00:00 | 11,047 | 8 | 3,840 | 4 | 19 |
| I-94 | adaptive | replacement | 2017-05-31T23:00:00 | 11,434 | 8 | 3,968 | 40 | 38 |
| I-94 | grow | replacement | 2017-05-31T23:00:00 | 11,434 | 8 | 3,968 | 6 | 4 |
| I-94 | adaptive | replacement | 2017-07-24T20:00:00 | 12,721 | 8 | 4,352 | 1 | 40 |
| I-94 | grow | replacement | 2017-07-24T20:00:00 | 12,721 | 8 | 4,352 | 13 | 6 |
| I-94 | grow | replacement | 2017-11-29T21:00:00 | 15,785 | 8 | 5,184 | 26 | 13 |
| I-94 | grow | replacement | 2017-12-17T23:00:00 | 16,216 | 8 | 5,312 | 28 | 26 |
| I-94 | adaptive | replacement | 2017-12-30T14:00:00 | 16,518 | 5 | 5,376 | 43 | 42 |
| I-94 | grow | replacement | 2017-12-30T14:00:00 | 16,518 | 5 | 5,376 | 21 | 42 |
| I-94 | grow | replacement | 2018-01-28T20:00:00 | 17,219 | 8 | 5,696 | 34 | 12 |
| I-94 | adaptive | replacement | 2018-02-04T23:00:00 | 17,389 | 8 | 5,760 | 25 | 1 |
| I-94 | grow | replacement | 2018-02-04T23:00:00 | 17,389 | 8 | 5,760 | 36 | 35 |
| I-94 | adaptive | replacement | 2018-02-16T06:00:00 | 17,660 | 8 | 5,824 | 26 | 25 |
| I-94 | grow | replacement | 2018-02-16T06:00:00 | 17,660 | 8 | 5,824 | 37 | 36 |
| I-94 | adaptive | replacement | 2018-02-24T07:00:00 | 17,853 | 8 | 5,888 | 27 | 26 |
| I-94 | grow | replacement | 2018-02-24T07:00:00 | 17,853 | 8 | 5,888 | 38 | 37 |
| I-94 | grow | replacement | 2018-04-28T20:00:00 | 19,367 | 8 | 6,336 | 0 | 28 |
| Beijing | adaptive | replacement | 2010-05-09T22:00:00 | 933 | 7 | 192 | 11 | 22 |
| Beijing | grow | expansion | 2010-05-09T22:00:00 | 933 | 7 | 192 | 3 | — |
| Beijing | adaptive | replacement | 2010-05-21T04:00:00 | 1,201 | 7 | 256 | 12 | 11 |
| Beijing | grow | expansion | 2010-05-21T04:00:00 | 1,201 | 7 | 256 | 7 | — |
| Beijing | adaptive | replacement | 2010-05-30T09:00:00 | 1,417 | 3 | 704 | 37 | 44 |
| Beijing | grow | expansion | 2010-05-30T09:00:00 | 1,417 | 3 | 704 | 27 | — |
| Beijing | grow | expansion | 2010-09-19T04:00:00 | 3,861 | 3 | 1,408 | 6 | — |
| Beijing | adaptive | replacement | 2010-11-17T02:00:00 | 4,983 | 8 | 1,024 | 19 | 2 |
| Beijing | grow | expansion | 2010-11-17T02:00:00 | 4,983 | 8 | 1,024 | 1 | — |
| Beijing | adaptive | replacement | 2010-12-18T21:00:00 | 5,744 | 6 | 384 | 27 | 24 |
| Beijing | adaptive | replacement | 2011-02-03T21:00:00 | 6,800 | 8 | 1,344 | 24 | 1 |
| Beijing | grow | expansion | 2011-02-03T21:00:00 | 6,800 | 8 | 1,344 | 13 | — |
| Beijing | adaptive | replacement | 2011-02-10T06:00:00 | 6,953 | 3 | 3,008 | 30 | 26 |
| Beijing | grow | replacement | 2011-02-10T06:00:00 | 6,953 | 3 | 3,008 | 33 | 44 |
| Beijing | adaptive | replacement | 2011-02-28T18:00:00 | 7,397 | 3 | 3,136 | 32 | 25 |
| Beijing | adaptive | replacement | 2011-04-02T23:00:00 | 8,073 | 5 | 640 | 35 | 44 |
| Beijing | grow | expansion | 2011-04-02T23:00:00 | 8,073 | 5 | 640 | 25 | — |
| Beijing | adaptive | replacement | 2011-04-05T12:00:00 | 8,130 | 8 | 1,600 | 28 | 3 |
| Beijing | grow | replacement | 2011-04-05T12:00:00 | 8,130 | 8 | 1,600 | 18 | 2 |
| Beijing | adaptive | replacement | 2011-04-10T17:00:00 | 8,185 | 3 | 3,648 | 41 | 37 |
| Beijing | grow | replacement | 2011-04-10T17:00:00 | 8,185 | 3 | 3,648 | 43 | 6 |
| Beijing | adaptive | replacement | 2011-05-24T18:00:00 | 9,133 | 3 | 4,160 | 4 | 32 |
| Beijing | grow | replacement | 2011-05-24T18:00:00 | 9,133 | 3 | 4,160 | 6 | 27 |
| Beijing | adaptive | replacement | 2011-05-31T17:00:00 | 9,270 | 3 | 4,224 | 5 | 4 |
| Beijing | grow | replacement | 2011-05-31T17:00:00 | 9,270 | 3 | 4,224 | 7 | 6 |
| Beijing | adaptive | replacement | 2011-09-17T05:00:00 | 11,687 | 5 | 960 | 40 | 0 |
| Beijing | adaptive | replacement | 2011-10-12T19:00:00 | 12,200 | 7 | 2,880 | 10 | 8 |
| Beijing | grow | expansion | 2012-01-28T03:00:00 | 14,668 | 5 | 1,216 | 1 | — |
| Beijing | adaptive | replacement | 2012-02-15T23:00:00 | 15,120 | 8 | 3,072 | 6 | 19 |
| Beijing | grow | replacement | 2012-02-15T23:00:00 | 15,120 | 8 | 3,072 | 41 | 18 |
| Beijing | adaptive | replacement | 2012-03-05T10:00:00 | 15,555 | 8 | 3,200 | 8 | 6 |
| Beijing | grow | replacement | 2012-03-05T10:00:00 | 15,555 | 8 | 3,200 | 43 | 41 |
| Beijing | adaptive | replacement | 2012-03-19T09:00:00 | 15,888 | 7 | 3,648 | 23 | 10 |
| Beijing | adaptive | replacement | 2012-05-05T22:00:00 | 17,027 | 5 | 1,472 | 3 | 40 |
| Beijing | adaptive | replacement | 2012-07-05T14:00:00 | 18,414 | 7 | 4,352 | 34 | 23 |
| Beijing | adaptive | replacement | 2012-12-21T21:00:00 | 22,270 | 3 | 9,728 | 7 | 30 |
| Beijing | adaptive | replacement | 2013-01-15T05:00:00 | 22,725 | 3 | 9,920 | 10 | 5 |
| Beijing | grow | replacement | 2013-01-15T05:00:00 | 22,725 | 3 | 9,920 | 12 | 7 |
| Beijing | adaptive | replacement | 2013-01-24T14:00:00 | 22,948 | 3 | 9,984 | 11 | 41 |
| Beijing | grow | replacement | 2013-02-19T16:00:00 | 23,572 | 3 | 10,240 | 17 | 12 |
| Beijing | adaptive | replacement | 2013-02-21T17:00:00 | 23,621 | 8 | 4,608 | 32 | 8 |
| Beijing | grow | replacement | 2013-04-26T07:00:00 | 25,137 | 7 | 5,696 | 9 | 3 |
| Beijing | adaptive | replacement | 2013-09-12T09:00:00 | 28,440 | 8 | 5,312 | 43 | 28 |
| Beijing | grow | replacement | 2014-06-16T03:00:00 | 35,021 | 7 | 8,128 | 2 | 7 |
| Beijing | adaptive | replacement | 2014-07-29T19:00:00 | 36,059 | 7 | 8,384 | 11 | 34 |
| Beijing | grow | replacement | 2014-07-29T19:00:00 | 36,059 | 7 | 8,384 | 6 | 2 |
| Beijing | adaptive | replacement | 2014-08-07T06:00:00 | 36,262 | 7 | 8,448 | 13 | 11 |
| Jersey City | adaptive | replacement | 2021-03-09T20:00:00-05:00 | 1,629 | 10 | 64 | 0 | 30 |
| Jersey City | grow | expansion | 2021-03-09T20:00:00-05:00 | 1,629 | 10 | 64 | 0 | — |
| Jersey City | adaptive | replacement | 2021-03-18T12:00:00-04:00 | 1,836 | 7 | 768 | 19 | 27 |
| Jersey City | adaptive | replacement | 2021-05-07T07:00:00-04:00 | 3,031 | 7 | 1,024 | 23 | 34 |
| Jersey City | adaptive | replacement | 2021-06-02T06:00:00-04:00 | 3,654 | 7 | 1,088 | 24 | 39 |
| Jersey City | grow | expansion | 2021-06-02T06:00:00-04:00 | 3,654 | 7 | 1,088 | 1 | — |
| Jersey City | grow | expansion | 2021-07-12T06:00:00-04:00 | 4,614 | 7 | 1,152 | 4 | — |
| Jersey City | grow | replacement | 2021-08-25T06:00:00-04:00 | 5,670 | 7 | 1,216 | 6 | 39 |
| Jersey City | grow | expansion | 2021-12-08T18:00:00-05:00 | 8,201 | 6 | 3,520 | 27 | — |
| Jersey City | adaptive | replacement | 2021-12-19T09:00:00-05:00 | 8,456 | 11 | 448 | 41 | 28 |
| Jersey City | grow | expansion | 2021-12-19T09:00:00-05:00 | 8,456 | 11 | 448 | 15 | — |
| Jersey City | adaptive | replacement | 2021-12-31T07:00:00-05:00 | 8,742 | 7 | 1,408 | 29 | 23 |
| Jersey City | grow | replacement | 2021-12-31T07:00:00-05:00 | 8,742 | 7 | 1,408 | 9 | 1 |
| Jersey City | adaptive | replacement | 2022-01-04T15:00:00-05:00 | 8,846 | 12 | 448 | 37 | 31 |
| Jersey City | grow | expansion | 2022-01-04T15:00:00-05:00 | 8,846 | 12 | 448 | 16 | — |
| Jersey City | adaptive | replacement | 2022-02-01T06:00:00-05:00 | 9,509 | 7 | 1,536 | 31 | 19 |
| Jersey City | grow | replacement | 2022-02-01T06:00:00-05:00 | 9,509 | 7 | 1,536 | 11 | 4 |
| Jersey City | grow | expansion | 2022-02-06T17:00:00-05:00 | 9,640 | 12 | 576 | 20 | — |
| Jersey City | adaptive | replacement | 2022-04-13T00:00:00-04:00 | 11,206 | 11 | 576 | 43 | 41 |
| Jersey City | grow | expansion | 2022-04-13T00:00:00-04:00 | 11,206 | 11 | 576 | 20 | — |
| Jersey City | adaptive | replacement | 2022-04-20T11:00:00-04:00 | 11,385 | 12 | 704 | 41 | 37 |
| Jersey City | grow | replacement | 2022-04-20T11:00:00-04:00 | 11,385 | 12 | 704 | 23 | 16 |
| Jersey City | grow | expansion | 2022-06-06T12:00:00-04:00 | 12,514 | 6 | 5,504 | 3 | — |
| Jersey City | adaptive | replacement | 2022-06-12T08:00:00-04:00 | 12,654 | 7 | 1,792 | 35 | 24 |
| Jersey City | adaptive | replacement | 2022-07-17T04:00:00-04:00 | 13,490 | 3 | 2,752 | 8 | 5 |
| Jersey City | grow | expansion | 2022-07-17T04:00:00-04:00 | 13,490 | 3 | 2,752 | 38 | — |
| Jersey City | adaptive | replacement | 2022-08-03T03:00:00-04:00 | 13,897 | 3 | 2,816 | 9 | 6 |
| Jersey City | grow | expansion | 2022-08-03T03:00:00-04:00 | 13,897 | 3 | 2,816 | 39 | — |
| Jersey City | adaptive | replacement | 2022-08-23T00:00:00-04:00 | 14,374 | 3 | 2,880 | 10 | 7 |
| Jersey City | grow | replacement | 2022-08-23T00:00:00-04:00 | 14,374 | 3 | 2,880 | 41 | 5 |
| Jersey City | grow | replacement | 2022-10-10T05:00:00-04:00 | 15,531 | 3 | 3,072 | 44 | 38 |
| Jersey City | adaptive | replacement | 2022-10-14T14:00:00-04:00 | 15,636 | 6 | 7,744 | 2 | 43 |
| Jersey City | grow | replacement | 2022-10-14T14:00:00-04:00 | 15,636 | 6 | 7,744 | 40 | 43 |
| Italian CO | adaptive | replacement | 2004-09-25T08:00:00 | 434 | 5 | 192 | 37 | 36 |
| Italian CO | adaptive | replacement | 2004-10-22T01:00:00 | 721 | 7 | 64 | 34 | 0 |
| Italian CO | grow | expansion | 2004-10-22T01:00:00 | 721 | 7 | 64 | 34 | — |
| Italian CO | grow | expansion | 2004-11-04T04:00:00 | 1,022 | 8 | 192 | 5 | — |
| Italian CO | adaptive | replacement | 2004-12-03T02:00:00 | 1,677 | 8 | 320 | 11 | 0 |
| Italian CO | grow | expansion | 2004-12-03T02:00:00 | 1,677 | 8 | 320 | 10 | — |
| Italian CO | adaptive | replacement | 2005-01-21T21:00:00 | 2,753 | 6 | 896 | 16 | 0 |
| Italian CO | adaptive | replacement | 2005-03-14T11:00:00 | 3,915 | 6 | 1,088 | 19 | 1 |
| Italian CO | adaptive | replacement | 2005-04-02T13:00:00 | 4,366 | 5 | 1,792 | 19 | 37 |
| Italian CO | grow | expansion | 2005-04-02T13:00:00 | 4,366 | 5 | 1,792 | 36 | — |
