# Beijing PM2.5 source and coverage

Song Chen (2015), *Beijing PM2.5*, UCI Machine Learning Repository, DOI 10.24432/C5JS49. The hourly target comes from the US Embassy monitor in Beijing. Airport weather fields in the source were excluded from the replay. The unmodified archive is redistributed under CC BY 4.0 with attribution. The derived ledger adds the thresholded target, previous local hour's reading where available, probabilities and routing information. [UCI catalog](https://archive.ics.uci.edu/dataset/381/beijing+pm2+5+data) · [License](https://creativecommons.org/licenses/by/4.0/)

The catalog provided the date range, hourly frequency, station, units, integer target type and NA convention before registration. The earlier project deployments used Washington and Seoul bike counts and I-94 traffic. Searches of project report and implementation text and the formal claim registry for the Beijing PM2.5 name, source filename and DOI found no previous evaluation. The study design and upstream implementations were fingerprinted at 22:40:41 Pacific on November 20, 2026, before downloading the observations. [First synthesis](../../SYNTHESIS.md) · [Protocol lock](protocol_lock.json)

| Source object | Bytes | SHA-256 |
|---|---:|---|
| Official ZIP, stored as `data/beijing.zip` | 2,010,658 | `40cdd29c24918e855133dce280ff59779bb0b5852898e05bafcf422a4cc0a175` |
| `PRSA_data_2010.1.1-2014.12.31.csv` inside ZIP | 2,010,494 | `4127f868775e31b3956522adc0ec75af8937dde6a3896e8beed3a376c6d27f1c` |

The local archive was fetched from the official UCI ZIP URL after the lock. The driver checks its SHA-256 before reading rows. [Original download](https://archive.ics.uci.edu/static/public/381/beijing%2Bpm2%2B5%2Bdata.zip) · [Archived ZIP](data/beijing.zip)

All 43,824 local calendar hours from January 1, 2010 through December 31, 2014 had a source row. There were zero duplicate timestamps, zero conflicting duplicate readings and zero absent timestamps. There were 2,067 missing concentrations. A missing label received neither a score nor an update. If the next observed hour followed a missing reading, its lag was marked missing. The two observed zeros, both in deployment, were retained. The source has no separate station-closure indicator. [Coverage checks](results.json)

| Phase | Calendar hours | Missing concentration | Forecasts with labels | Positive labels | Scored or training cases with missing lag |
|---|---:|---:|---:|---:|---:|
| Warm-up, Jan–Mar 2010 | 2,160 | 127 | 2,033 | 668 | 8 |
| Deployment, Apr 2010–Dec 2014 | 41,664 | 1,940 | 39,724 | 14,894 | 206 |

With the first 24 hours missing their concentration, the first warm-up update used the measurement for January 2, 2010 at 00:00. The deployment started with the April 1, 2010 00:00 observation and ended with the December 31, 2014 23:00 observation. All timestamps use the published local calendar. The code assumes the previous hour's published PM2.5 reading was available when issuing the next forecast. [Predictions](predictions.csv.gz) · [Driver](run.py)
