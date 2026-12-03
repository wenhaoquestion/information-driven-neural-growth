# Where protection changed an issued forecast

In the new Broadway window the learner installed one global log-odds refit on each feedback clock. No proposed split entered service. From September through December 2020, each refit changed 2,927 hourly forecasts. September, October and November supplied 96, 144 and 215 changed audit hours respectively, all without counter readings. All 96 measured disagreements occurred in December, and every one was quiet. The positive measured primary gain of 0.158 nats comes from different degrees of protection on this single global correction. The sharp full-audit interval, −13.487 to +0.304 nats, includes both signs. [Original casewise–uniform score and sharp missing bounds](broadway_2019/results.json) · [Monthly path and class evidence](field_paths.csv)

## Gains on changed audit hours

A gain is bank minus issued Bernoulli log loss in nats on the same observed hours with raw growth different from the bank. Positive values favor the indicated policy. Hours where growth equalled the bank added exactly zero to all full-audit contrasts. A dash means the reached set had zero observations.

| Site | Clock | Changed, all hours | Audit quiet | Audit busy | Audit missing | Raw growth | Uniform | Casewise | Common hourly | Common subset |
| --- | --- | --- | --- | --- | --- | --- | --- | --- | --- | --- |
| Broadway 2019–20 | delayed | 2927 | 96 | 0 | 455 | +1.346 | +0.068 | +0.226 | +0.173 | +0.173 |
| Broadway 2019–20 | prompt | 2927 | 96 | 0 | 455 | +0.735 | +0.036 | +0.226 | +0.163 | +0.163 |
| Broadway 2017–18 | delayed | 0 | 0 | 0 | 0 | — | — | — | — | — |
| Broadway 2017–18 | prompt | 0 | 0 | 0 | 0 | — | — | — | — | — |
| Fremont 2015–16 | delayed | 13917 | 1711 | 2152 | 0 | -100.314 | -2.691 | -6.095 | -4.834 | -4.838 |
| Fremont 2015–16 | prompt | 2927 | 430 | 410 | 0 | -23.047 | -0.977 | -7.738 | -4.542 | -4.554 |

## What entered service

Offsets below are additive log odds relative to the live bank. T installs the proposed structure and R refits the existing topology. For the Fremont pair the four offsets follow 00, 01, 10, 11 for hour≥19 and weekday. Binding counts are monthly **issuances** where the maximum feasible common weight was below one. A structural review opens less often. In each nonneutral service span shown, both common caps bound on every issue. In each neutral span, both used the full common weight.

| Site | Clock | First–last monthly issue | Served log-odds correction | Entry | Hourly roots binding | Subset roots binding |
| --- | --- | --- | --- | --- | --- | --- |
| Broadway 2019–20 | delayed | 2019-01–2020-08 | neutral (0.0) | initial | 0 | 0 |
| Broadway 2019–20 | delayed | 2020-09–2020-12 | global offset (-0.5) | R | 4 | 4 |
| Broadway 2019–20 | prompt | 2019-01–2020-08 | neutral (0.0) | initial | 0 | 0 |
| Broadway 2019–20 | prompt | 2020-09–2020-12 | global offset (-0.25) | R | 4 | 4 |
| Broadway 2017–18 | delayed | 2017-01–2018-12 | neutral (0.0) | initial | 0 | 0 |
| Broadway 2017–18 | prompt | 2017-01–2018-12 | neutral (0.0) | initial | 0 | 0 |
| Fremont 2015–16 | delayed | 2015-01–2015-05 | neutral (0.0) | initial | 0 | 0 |
| Fremont 2015–16 | delayed | 2015-06–2015-10 | hour≥19 × weekday (0.5,-1.0,0.125,0.125) | T | 5 | 5 |
| Fremont 2015–16 | delayed | 2015-11–2016-12 | hour≥19 × weekday (0.25,-0.5,-0.25,0.5) | R | 14 | 14 |
| Fremont 2015–16 | prompt | 2015-01–2016-08 | neutral (0.0) | initial | 0 | 0 |
| Fremont 2015–16 | prompt | 2016-09–2016-12 | global offset (0.25) | R | 4 | 4 |

At new Broadway the delayed refit qualified on 1,776 released observations, including 23 busy, and the prompt refit on 1,176 including 11 busy. The final reviews each qualified another global refit on 648 released December readings, all quiet. The terminal closure left zero later issues. These confirmation readings are separate from the 96 withheld December observations used for evaluation. The earlier Broadway replay stayed neutral on both clocks for all 24 scored months. There were no changed hours there, so whole-audit gains were exactly zero. [Fresh native reviews](broadway_2019/native/issues.jsonl.gz) · [Earlier Broadway reviews](../../round_25/evaluation/broadway/MECHANISM.md)

Delayed Fremont is the previously studied adverse path that motivated protection. Its hour≥19 by weekday split passed confirmation on 2,156 released observations and entered service in June 2015. The same pair received newly fitted coefficients in November 2015 and served through December 2016. The original split lost 65.727 nats to the bank on 960 changed audit hours. Its refit lost another 34.587 on 2,903. Prompt Fremont remained neutral through August 2016 and then served a positive global refit. These transfers describe the behavior of protection on known paths. Only delayed Fremont supplies measured service from a genuinely grown pair. [Historical Fremont service evidence](../../round_25/evaluation/fremont/MECHANISM.md) · [Registered distinction between transfers and the new window](PROTOCOL.md)

The fresh cohort has direct end-to-end wall/CPU and allocation measurements for a standalone calendar, bank, residual learner and each issuing rule. Historical transfer costs combine the original R25 learner measurements and separately timed transforms on its archived forecasts. The six paths above were read from existing original issue, work, exposure and risk ledgers. Each issued gain reconciles by month, by quiet/busy class and over the complete scored window. [Fresh integrated measurements](broadway_2019/full_standalone.json) · [Earlier Broadway component prices](broadway_2017/transform_costs.json) · [Fremont component prices](fremont_2015/transform_costs.json)
