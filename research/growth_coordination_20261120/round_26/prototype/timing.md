# Incremental transform costs

Median microseconds per issue, including original joint lift, signed prices for both labels and ordered risk receipts. Each isolated process timed three passes over four technical issues. The repeated-price fixture draws from sixteen input pairs per panel. The unique-price fixture gives every hour independently drawn prices. Neutral issues have identical original bank and growth forecasts.

| Method | 64 neutral | 64 repeated | 64 unique | 720 neutral | 720 repeated | 720 unique |
|---|---:|---:|---:|---:|---:|---:|
| Uniform | 27.2 | 524.1 | 1,245.8 | 58.0 | 4,022.5 | 14,900.2 |
| Casewise | 27.0 | 551.1 | 1,445.9 | 57.5 | 4,239.9 | 17,254.1 |
| Common hourly | 27.4 | 601.0 | 1,402.2 | 53.4 | 4,090.9 | 16,009.7 |
| Common subset | 27.4 | 698.9 | 1,570.9 | 55.0 | 6,109.0 | 22,240.4 |
| All four | 115.9 | 2,283.5 | 5,735.5 | 249.1 | 18,294.7 | 68,983.3 |

## Memory and source costs

Each transform retains zero bytes across issues. The table gives separate allocation-trace high-water marks in bytes over the four unique-price technical issues, followed by deduplicated returned array payload maxima. For the four-arm output the returned column sums the four component maxima. Process RSS, CPU samples, exact product checks, sort sizes, guard counts and price exposures are in the receipt.

| Method | 64 traced | 64 returned | 720 traced | 720 returned |
|---|---:|---:|---:|---:|
| Uniform | 64,160 | 6,720 | 701,868 | 75,600 |
| Casewise | 63,992 | 6,720 | 696,224 | 75,600 |
| Common hourly | 64,560 | 6,720 | 702,264 | 75,600 |
| Common subset | 67,068 | 6,720 | 733,180 | 75,600 |
| All four | 95,807 | 26,880 | 1,156,899 | 302,400 |

A standalone protected service also pays for one bare bank and one certified direct growth head. The four-arm service shares that single upstream pair. Each component attribution includes its own issue-time transforms; the original Round 25 ledger supplies the upstream work, release costs, memory and runtime. These technical measurements begin with already-issued q, g and bank joint values. Machine load and the distribution of distinct price pairs affect elapsed time. [Timing receipt](timing.json)
