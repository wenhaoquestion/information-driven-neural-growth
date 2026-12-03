# Which archived hours can distinguish the two search schedules?

I counted visits to the actual frozen routes in the four archived deployment ledgers, without using their outcomes. With 45 candidates and 64-visit windows, one sweep lasts 2,880 local visits. The first two square-spaced sweeps touch, so the first visit at which square search goes idle is **5,761**. Any route whose replay ends earlier must give exactly the same dense and intermittent forecasts when both use identical starting state, transition rules and candidate ordering. [Executable count](schedule_exposure.py) · [Per-route exposure and dates](schedule_exposure.json)

| Deployment | Scored hours | Hours outside square sweeps | Routes containing those hours | Shadow pairs avoided if warm top three stay resident |
|---|---:|---:|---:|---:|
| I‑94 | 23,084 | 3,636 | 3 | 3,380 |
| Beijing | 39,724 | 13,900 | 3 | 12,928 |
| Jersey City | 17,516 | 3,078 | 1 | 2,886 |
| Italian CO | 4,414 | 0 | 0 | 0 |

The last column is a fixed-roster diagnostic. It removes windows for the three warm residents because the dense arm would skip those slots too. The registered adaptive experiment will measure its own actual rosters and work. The “outside” column counts immediate search-exposure differences. Different past admissions can continue to affect forecasts after two schedules return to the same nominal candidate window.

Italian CO cannot distinguish the schedules on these settings. It provides a direct equality check for the two implementations. Beijing has the most hours on which the schedules can differ. Historical replay losses remain exploratory.
