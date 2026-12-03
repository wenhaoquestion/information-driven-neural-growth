# Work and storage of one-slot repair

Each registered seed supplies 216 blocks of 64 valid rows, including 24 warm blocks. At 12 features the catalog has 265 entries, one empty and four offsets for each of 66 pairs. A single served correction takes one signed pair product per affected row. Historical ranking, fresh confirmation and bank mixing are additional work. The following totals include commissioning, all warm and scored issues, and terminal settlement where applicable. The reported work counts are means per seed. [Protocol](PROTOCOL.md) · [Phase counters and per-seed receipts](results/resources.json)

## Constructed replacement law

### 2-block release delay

| Policy | Score table entries | Scored blocks used by historical ranking¹ | Served nonempty term-rows, lifetime | Expert-row gains, lifetime | Fresh review rows | Reviews / installs | Static / peak pending B |
|---|---|---|---|---|---|---|---|
| Base | 0 | 0.0 | 0 | 0 | 0 | 0.0 / 0.0 | 0 / 0 |
| Warm fixed | 265 | 0.0 | 12,288 | 390,080 | 0 | 0.0 / 0.0 | 3,176 / 2,560 |
| Immediate | 265 | 192.0 | 13,696 | 3,663,360 | 0 | 0.0 / 0.0 | 3,176 / 2,560 |
| Bank | 0 | 0.0 | 3,649,536 | 0 | 0 | 0.0 / 0.0 | 5,296 / 13,568 |
| Permanent | 265 | 0.5 | 12,128 | 415,520 | 80 | 1.2 / 1.0 | 3,176 / 3,584 |
| Replaceable | 265 | 192.0 | 12,128 | 3,663,360 | 411 | 6.4 / 4.0 | 3,176 / 3,584 |

### 1-block release delay

| Policy | Score table entries | Scored blocks used by historical ranking¹ | Served nonempty term-rows, lifetime | Expert-row gains, lifetime | Fresh review rows | Reviews / installs | Static / peak pending B |
|---|---|---|---|---|---|---|---|
| Base | 0 | 0.0 | 0 | 0 | 0 | 0.0 / 0.0 | 0 / 0 |
| Warm fixed | 265 | 0.0 | 12,288 | 407,040 | 0 | 0.0 / 0.0 | 3,176 / 1,280 |
| Immediate | 265 | 192.0 | 13,760 | 3,663,360 | 0 | 0.0 / 0.0 | 3,176 / 1,280 |
| Bank | 0 | 0.0 | 3,649,536 | 0 | 0 | 0.0 / 0.0 | 5,296 / 6,784 |
| Permanent | 265 | 0.2 | 12,213 | 409,867 | 75 | 1.2 / 1.0 | 3,176 / 2,304 |
| Replaceable | 265 | 192.0 | 12,213 | 3,663,360 | 405 | 6.3 / 4.0 | 3,176 / 2,304 |

¹ Block phase is the original issue phase. Historical-score updates include zero for empty at every processed release. Bank weights are separate from historical ranks. Fresh review rows count challenger forecasts, with two losses compared per valid reviewed row.

On the two-block clock, replaceable evaluated 3,663,360 expert-row gains per seed versus 415,520 for permanent. Permanent stopped ranking for 189.5 scored issues on average. All live score tables exploit sign symmetry. For replaceable, 13,824 base losses and 55,296 distinct offset losses, 912,384 signed products and 1,824,768 contraction terms reproduce the full table. These operations have different units.

The bank served 3,663,360 expert-row probabilities, including empty, and updated 57,240 individual weights over its lifetime. Each row needs four shifted probabilities, while the product sign chooses which offset each pair receives. The native mixing kernel examined 7,299,072 masked weight terms; release used 69,120 distinct log losses and 1,824,768 contraction terms. Each issue used one frozen set of weights.

## How long each policy kept searching

| Law | Delay | Permanent score blocks | Replaceable score blocks | Permanent reviews | Replaceable reviews | Replaceable installs | Terminal reviews | Terminal qualified |
|---|---|---|---|---|---|---|---|---|
| Replace AB with −CD | 2 | 24.5 | 216 | 1.2 | 6.4 | 4.0 | 0.00 | 0.00 |
| Replace AB with −CD | 1 | 24.2 | 216 | 1.2 | 6.3 | 4.0 | 0.00 | 0.00 |
| Reverse AB | 2 | 24.5 | 216 | 1.2 | 6.7 | 5.0 | 0.00 | 0.00 |
| Reverse AB | 1 | 24.2 | 216 | 1.2 | 7.5 | 5.0 | 0.00 | 0.00 |
| Remove AB | 2 | 24.5 | 216 | 1.2 | 15.7 | 3.3 | 0.17 | 0.00 |
| Remove AB | 1 | 24.2 | 216 | 1.2 | 20.8 | 3.6 | 0.04 | 0.00 |
| Add −CD | 2 | 24.5 | 216 | 1.2 | 25.2 | 8.3 | 0.29 | 0.17 |
| Add −CD | 1 | 24.2 | 216 | 1.2 | 30.2 | 10.7 | 0.12 | 0.08 |
| Retain AB | 2 | 24.5 | 216 | 1.2 | 1.4 | 1.0 | 0.04 | 0.00 |
| Retain AB | 1 | 24.2 | 216 | 1.2 | 1.3 | 1.0 | 0.00 | 0.00 |

Both clocks scored 12,288 rows after 1,536 warm rows. At the cut the one-block clock had 24 released warm blocks and the two-block clock had 23. Warm fixed freezes at that point. A permanent installation stops score accumulation before the triggering release enters its table. Replacing continues through all releases. Any terminal review can qualify with zero installation and zero subsequent service. The receipts split ordinary releases from terminal settlement and preserve warm-origin releases that arrived after the cut. [Original event ledger](results/controlled.json)

## Retention and measured native costs

All policies carry the same Python ID catalog, 25,728 bytes on this runtime, in addition to the numerical buffers above. Each score arm retains one original q and twelve sign bytes per active row. Reviews retain the two issued logits. The bank retains base plus four offset logits and the 66 pair signs per row for later release. Under delays one and two the peaks are respectively 64 and 128 pending rows. Numeric pending bytes can be zero for policies that retain only row counts. Pending payload totals exclude caller-owned records. [Catalog and structural memory scope](API.md)

A separate fixture uses 48 blocks across both clocks and contains variable row counts, partial missingness and all-missing blocks. Time is the median per block over three serial rotations; warm/scored release timing uses the original issue block. The two scratch columns show maximum traced allocations above both call endpoints on ordinary scored issues and releases. The registered parallel-study timings are preserved separately, with release time classified by when the caller performed the release. [Timing methodology](timing.json)

| Policy | Delay | Init µs | Warm issue µs | Warm release µs | Scored issue µs | Scored release µs | Terminal release µs | Issue scratch B | Release scratch B |
|---|---|---|---|---|---|---|---|---|---|
| Base | 2 | 240.21 | 9.94 | 9.02 | 9.45 | 8.78 | 9.27 | 2,248 | 1,712 |
| Warm fixed | 2 | 234.29 | 13.80 | 77.51 | 18.20 | 9.02 | 9.54 | 6,264 | 1,712 |
| Immediate | 2 | 232.00 | 21.74 | 71.05 | 20.42 | 74.55 | 87.29 | 3,840 | 22,136 |
| Bank | 2 | 236.29 | 163.51 | 85.53 | 159.04 | 90.47 | 100.00 | 143,362 | 143,186 |
| Permanent | 2 | 232.58 | 11.31 | 70.60 | 17.52 | 13.37 | 9.29 | 5,632 | 18,554 |
| Replaceable | 2 | 228.96 | 11.31 | 71.66 | 22.61 | 77.19 | 92.48 | 6,056 | 23,032 |
| Base | 1 | 217.96 | 10.07 | 9.11 | 9.44 | 8.85 | 9.58 | 2,248 | 1,712 |
| Warm fixed | 1 | 225.25 | 11.18 | 72.41 | 17.56 | 9.08 | 9.54 | 6,264 | 1,712 |
| Immediate | 1 | 232.62 | 21.95 | 73.22 | 20.53 | 74.44 | 90.62 | 3,808 | 22,120 |
| Bank | 1 | 237.50 | 163.93 | 86.20 | 159.59 | 89.08 | 103.00 | 143,330 | 143,186 |
| Permanent | 1 | 250.38 | 12.37 | 72.14 | 17.84 | 11.20 | 10.08 | 5,632 | 16,586 |
| Replaceable | 1 | 231.46 | 11.24 | 70.76 | 24.32 | 78.83 | 91.33 | 6,024 | 22,600 |
