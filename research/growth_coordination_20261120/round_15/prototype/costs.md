# The cost of testing the new term

On the retire-original law with delay two, the separate gate issued a third original forecast on 11.3 replacement reviews per seed. It scored 723 additional cut-model outcomes and wrote 5,781 additional bytes of cut logits to its pending queue. Its total validation cost was 9,960 row log losses, compared with 8,976 for joint. The relative total includes the change in nominations after the two gates began serving different states.

Each mean covers 24 seeds. A single path issued 24 warm blocks and 192 scored blocks, with 64 valid cases per block. Both clocks preserve all outcomes and all terminal reviews. [Per-seed resource reconciliation](results/resources.json)

## One, two or three forecasts per review

Every nomination freezes S and T. On replacement the instrumented implementation also freezes and scores K. The separate gates use K in the decision. Standard gates use it for the registered audit. On insertion K equals S and on deletion K equals T, so the issued array and original loss are reused. Each additional replacement issue constructs a float64 K logit per row from the original q and signs. If K is empty its issued probability reuses q, while the native queue still retains the separately computed logit. [Review API](API.md)

### Primary law, delay 2

| Policy | Searches | Legal states ranked | Reviews | Replacement reviews | K outcome rows, decision / audit | Operational validation losses | Installed K / all edits |
|---|---|---|---|---|---|---|---|
| Base | 0.0 | 0 | 0.0 | 0.0 | 0 / 0 | 0 | 0.0 / 0.0 |
| Warm anchor | 0.0 | 0 | 0.0 | 0.0 | 0 / 0 | 0 | 0.0 / 0.0 |
| Fixed warm two | 0.0 | 0 | 0.0 | 0.0 | 0 / 0 | 0 | 0.0 / 0.0 |
| Immediate two | 192.0 | 100,037 | 0.0 | 0.0 | 0 / 0 | 0 | 0.0 / 105.6 |
| 50:50 mixture | 343.1 | 90,241 | 41.0 | 24.4 | 0 / 1,563 | 5,243 | 0.0 / 6.2 |
| Mutable one | 174.0 | 46,121 | 18.0 | 18.0 | 0 / 1,152 | 2,304 | 0.0 / 3.9 |
| Protected two | 169.0 | 44,120 | 23.0 | 6.4 | 0 / 411 | 2,939 | 0.0 / 2.3 |
| Joint | 122.5 | 63,889 | 70.1 | 53.5 | 0 / 3,424 | 8,976 | 0.0 / 11.2 |
| Strict joint | 121.1 | 63,172 | 71.2 | 54.6 | 0 / 3,493 | 9,115 | 0.0 / 8.4 |
| Separate, no fallback | 120.5 | 62,847 | 72.0 | 55.3 | 3,541 / 0 | 12,752 | 0.0 / 2.4 |
| Separate + fallback | 120.4 | 62,961 | 72.2 | 11.3 | 723 / 0 | 9,960 | 1.8 / 4.2 |

### Primary law, delay 1

| Policy | Searches | Legal states ranked | Reviews | Replacement reviews | K outcome rows, decision / audit | Operational validation losses | Installed K / all edits |
|---|---|---|---|---|---|---|---|
| Base | 0.0 | 0 | 0.0 | 0.0 | 0 / 0 | 0 | 0.0 / 0.0 |
| Warm anchor | 0.0 | 0 | 0.0 | 0.0 | 0 / 0 | 0 | 0.0 / 0.0 |
| Fixed warm two | 0.0 | 0 | 0.0 | 0.0 | 0 / 0 | 0 | 0.0 / 0.0 |
| Immediate two | 192.0 | 100,037 | 0.0 | 0.0 | 0 / 0 | 0 | 0.0 / 105.7 |
| 50:50 mixture | 384.0 | 100,992 | 63.1 | 36.1 | 0 / 2,312 | 8,080 | 0.0 / 9.6 |
| Mutable one | 192.0 | 50,880 | 24.8 | 24.8 | 0 / 1,584 | 3,168 | 0.0 / 6.2 |
| Protected two | 192.0 | 50,112 | 38.4 | 11.4 | 0 / 728 | 4,912 | 0.0 / 3.4 |
| Joint | 192.0 | 100,145 | 122.8 | 94.7 | 0 / 6,061 | 15,717 | 0.0 / 18.6 |
| Strict joint | 192.0 | 100,140 | 127.5 | 100.5 | 0 / 6,432 | 16,325 | 0.0 / 12.9 |
| Separate, no fallback | 192.0 | 100,159 | 134.6 | 103.1 | 6,597 / 0 | 23,829 | 0.0 / 4.0 |
| Separate + fallback | 192.0 | 100,494 | 134.5 | 20.0 | 1,280 / 0 | 18,496 | 2.9 / 7.0 |

On delay two the standard joint decision used 70.1 fresh S–T comparisons per seed. Instrumentation added 3,424 audit-only K outcomes. The separate gate used 72.2 S–T comparisons. It applied the 11.3 replacement cuts and reused 60.9 insertion/deletion aliases. Its 1.8 eligible K choices yielded 1.8 live fallback deletions. Terminal approvals remain in the decision receipts.

## Search, commissioning, storage and service

Every ready adaptive issue rereads four released blocks and scores each distinct legal one-edit state on the valid rows. Grouping alternatives by the term retained across a change allows four shifted log-loss values per row to cover all 66 candidate pairs. Warm selection separately scores 265 original entries on 23 arrived panels (1,472 rows) at delay two, or all 24 panels (1,536 rows) at delay one. Only fixed warm two replays every arrived warm panel around its first selected term. The mixture commissions two independent heads and averages 13,824 pairs of output probabilities, including warm service.

| Policy | Delay | Warm expert-rows | Cut replay rows | History rows reread | Historical scalar losses | Served / nominee term-rows | K term-rows, decision / audit | Peak pending B, decision / physical | Peak numeric B, physical |
|---|---|---|---|---|---|---|---|---|---|
| Base | 2 | 0 | 0 | 0 | 0 | 0 / 0 | 0 / 0 | 0 / 0 | 0 |
| Warm anchor | 2 | 390,080 | 0 | 0 | 0 | 12,288 / 0 | 0 / 0 | 2,560 / 2,560 | 5,736 |
| Fixed warm two | 2 | 774,272 | 1,472 | 0 | 0 | 15,360 / 0 | 0 / 0 | 2,560 / 2,560 | 38,496 |
| Immediate two | 2 | 390,080 | 0 | 49,152 | 491,520 | 24,555 / 0 | 0 / 0 | 2,560 / 2,560 | 11,112 |
| 50:50 mixture | 2 | 780,160 | 0 | 87,829 | 439,147 | 34,744 / 4,091 | 0 / 411 | 7,125 / 8,107 | 25,211 |
| Mutable one | 2 | 390,080 | 0 | 44,555 | 222,773 | 12,288 / 1,152 | 0 / 0 | 3,584 / 4,096 | 12,648 |
| Protected two | 2 | 390,080 | 0 | 43,275 | 216,373 | 22,456 / 2,939 | 0 / 411 | 3,584 / 4,075 | 12,627 |
| Joint | 2 | 390,080 | 0 | 31,360 | 313,600 | 22,456 / 8,960 | 0 / 3,419 | 3,584 / 4,096 | 12,648 |
| Strict joint | 2 | 390,080 | 0 | 31,008 | 310,080 | 22,456 / 9,099 | 0 / 3,488 | 3,584 / 4,096 | 12,648 |
| Separate, no fallback | 2 | 390,080 | 0 | 30,848 | 308,480 | 22,456 / 9,195 | 3,536 / 0 | 4,096 / 4,096 | 12,648 |
| Separate + fallback | 2 | 390,080 | 0 | 30,816 | 308,160 | 16,760 / 9,216 | 701 / 0 | 4,096 / 4,096 | 12,648 |
| Base | 1 | 0 | 0 | 0 | 0 | 0 / 0 | 0 / 0 | 0 / 0 | 0 |
| Warm anchor | 1 | 407,040 | 0 | 0 | 0 | 12,288 / 0 | 0 / 0 | 1,280 / 1,280 | 4,456 |
| Fixed warm two | 1 | 807,936 | 1,536 | 0 | 0 | 15,872 / 0 | 0 / 0 | 1,280 / 1,280 | 38,560 |
| Immediate two | 1 | 407,040 | 0 | 49,152 | 491,520 | 24,555 / 0 | 0 / 0 | 1,280 / 1,280 | 9,832 |
| 50:50 mixture | 1 | 814,080 | 0 | 98,304 | 491,520 | 35,128 / 6,496 | 0 / 728 | 4,565 / 5,547 | 22,651 |
| Mutable one | 1 | 407,040 | 0 | 49,152 | 245,760 | 12,288 / 1,584 | 0 / 0 | 2,304 / 2,816 | 11,368 |
| Protected two | 1 | 407,040 | 0 | 49,152 | 245,760 | 22,840 / 4,912 | 0 / 728 | 2,304 / 2,816 | 11,368 |
| Joint | 1 | 407,040 | 0 | 49,152 | 491,520 | 22,773 / 15,699 | 0 / 6,053 | 2,304 / 2,816 | 11,368 |
| Strict joint | 1 | 407,040 | 0 | 49,152 | 491,520 | 22,840 / 16,307 | 0 / 6,424 | 2,304 / 2,816 | 11,368 |
| Separate, no fallback | 1 | 407,040 | 0 | 49,152 | 491,520 | 22,547 / 17,208 | 6,584 / 0 | 2,816 / 2,816 | 11,368 |
| Separate + fallback | 1 | 407,040 | 0 | 49,152 | 491,520 | 17,179 / 17,165 | 1,229 / 0 | 2,816 / 2,816 | 11,368 |

Separate with fallback read 647,136 logical history bytes at delay two, covering 16,118,027 candidate–case combinations per seed. Its grouped computation evaluated 308,160 historical scalar log losses and 8,135,424 signed contraction terms. The joint path read 658,560 history bytes and evaluated 313,600 historical scalar log losses. Fixed and base policies perform zero deployment searches.

A four-block history holds 5,376 numeric bytes per adaptive path. The ordinary scored pending row holds 20 bytes of q and signs, a fresh S–T comparison adds 16 logit bytes, and a replacement adds eight K logit bytes. Decision-only peaks reconstruct each live FIFO with audit-only K bytes removed. Physical peaks count all buffers at their actual overlapping times. The fixed warm-two replay archive holds 30,912 bytes at delay two and 32,256 bytes at delay one. Reachable Python catalog sizes are 25,728 bytes per head and 51,456 bytes for the two independently costed mixture heads in the measured interpreter. Snapshot containers and static numeric arrays appear separately in the JSON.

## Replacement frequency across laws

Each cell gives mean replacement reviews / operational cut-model outcome evaluations per seed. Joint and strict joint run the cut solely for audit. Qualifying terminal branches are shown as totals across the 24 separate-with-fallback paths.

| Law | Delay | Joint | Strict joint | Separate, no fallback | Separate + fallback | Fallback installs/seed | Terminal T / K approvals |
|---|---|---|---|---|---|---|---|
| Retire original | 2 | 53.5 / 0 | 54.6 / 0 | 55.3 / 3,541 | 11.3 / 723 | 1.75 | 1 / 0 |
| Retire original | 1 | 94.7 / 0 | 100.5 / 0 | 103.1 / 6,597 | 20.0 / 1,280 | 2.88 | 1 / 0 |
| Retire newer | 2 | 53.3 / 0 | 52.8 / 0 | 55.1 / 3,528 | 12.0 / 768 | 1.75 | 0 / 0 |
| Retire newer | 1 | 88.4 / 0 | 93.6 / 0 | 98.1 / 6,280 | 19.2 / 1,229 | 2.42 | 0 / 0 |
| Keep both | 2 | 14.1 / 0 | 15.5 / 0 | 14.9 / 955 | 14.3 / 915 | 0.21 | 0 / 0 |
| Keep both | 1 | 22.3 / 0 | 24.2 / 0 | 24.5 / 1,565 | 20.6 / 1,317 | 0.62 | 0 / 0 |
| Replace | 2 | 53.8 / 0 | 48.9 / 0 | 49.0 / 3,139 | 10.8 / 691 | 1.58 | 1 / 0 |
| Replace | 1 | 130.9 / 0 | 131.3 / 0 | 115.2 / 7,373 | 20.8 / 1,333 | 3.12 | 1 / 0 |
| Stationary | 2 | 37.2 / 0 | 37.1 / 0 | 37.9 / 2,427 | 6.8 / 432 | 1.04 | 0 / 0 |
| Stationary | 1 | 108.4 / 0 | 109.9 / 0 | 122.0 / 7,805 | 13.3 / 851 | 2.29 | 0 / 0 |

## Native time and independent audit files

Three serial order rotations on a separate fixture supply median microseconds per native call. The 12 warm and 36 scored blocks vary from 48 to 80 rows and include partially and entirely missing outcomes. The first scored issue includes commissioning and the first eligible ranking. Each later issue time includes any prospective forecasts and every audit-only K constructed by the instrumented path. Scratch reports peak tracemalloc bytes above both endpoints of any later scored issue, on a separate identical replay. Registered per-seed timings are in the JSON. [Timing and allocation measurements](timing.json)

| Policy | Delay | Construct µs | Warm issue / release µs | First scored issue µs | Later issue µs | Ordinary / terminal release µs | Later issue scratch B |
|---|---|---|---|---|---|---|---|
| Base | 2 | 271.3 | 16.3 / 12.6 | 18.5 | 14.4 | 11.7 / 11.6 | 2,336 |
| Warm anchor | 2 | 253.9 | 16.7 / 80.7 | 286.2 | 22.8 | 11.6 / 11.6 | 5,720 |
| Fixed warm two | 2 | 243.5 | 16.3 / 76.6 | 1,146.3 | 24.9 | 11.9 / 12.0 | 5,664 |
| Immediate two | 2 | 258.2 | 17.0 / 79.1 | 745.7 | 478.0 | 18.3 / 16.8 | 72,391 |
| 50:50 mixture | 2 | 546.7 | 41.9 / 166.1 | 1,160.4 | 490.6 | 41.3 / 32.0 | 60,018 |
| Mutable one | 2 | 262.1 | 17.5 / 79.6 | 532.9 | 245.0 | 18.2 / 14.5 | 60,218 |
| Protected two | 2 | 269.4 | 17.7 / 81.4 | 572.0 | 224.3 | 18.2 / 14.2 | 60,218 |
| Joint | 2 | 259.6 | 16.8 / 79.4 | 749.8 | 305.9 | 24.2 / 25.5 | 72,271 |
| Strict joint | 2 | 255.1 | 18.1 / 81.5 | 762.7 | 301.3 | 23.4 / 24.7 | 72,271 |
| Separate, no fallback | 2 | 252.5 | 17.0 / 80.4 | 741.9 | 308.4 | 23.1 / 26.5 | 72,271 |
| Separate + fallback | 2 | 254.5 | 17.0 / 80.2 | 740.8 | 294.0 | 22.8 / 23.1 | 72,271 |
| Base | 1 | 240.8 | 15.7 / 12.2 | 15.5 | 14.2 | 11.3 / 12.0 | 2,336 |
| Warm anchor | 1 | 250.2 | 16.5 / 80.1 | 281.3 | 22.7 | 11.8 / 12.2 | 5,720 |
| Fixed warm two | 1 | 253.0 | 16.7 / 77.5 | 1,185.6 | 24.7 | 11.7 / 12.4 | 5,664 |
| Immediate two | 1 | 257.5 | 16.9 / 78.7 | 659.9 | 469.0 | 18.8 / 17.7 | 72,487 |
| 50:50 mixture | 1 | 503.1 | 42.3 / 164.0 | 1,063.1 | 575.7 | 47.0 / 34.4 | 60,242 |
| Mutable one | 1 | 275.1 | 17.7 / 80.8 | 521.6 | 276.7 | 18.6 / 15.0 | 60,314 |
| Protected two | 1 | 253.3 | 17.3 / 78.8 | 514.2 | 283.1 | 22.1 / 14.9 | 60,314 |
| Joint | 1 | 251.8 | 17.5 / 79.5 | 647.3 | 480.2 | 30.5 / 38.1 | 72,367 |
| Strict joint | 1 | 248.6 | 16.9 / 80.6 | 651.2 | 481.5 | 31.1 / 38.0 | 72,367 |
| Separate, no fallback | 1 | 248.1 | 16.9 / 78.9 | 647.2 | 478.1 | 30.5 / 38.6 | 72,367 |
| Separate + fallback | 1 | 250.2 | 17.0 / 80.5 | 671.5 | 493.2 | 34.6 / 34.9 | 72,367 |

The five compressed archives occupy 77,581,670 bytes. Their uncompressed arrays occupy 1,007,717,760 bytes. Original K probabilities and signed IDs account for 159,252,480 and 1,244,160 bytes, including the placeholders for issues without a nomination. The original structured study receipt occupies 537,768,996 bytes. The independently reproducible numerical state and caller-retained archive have separate scopes. [Study outputs](results/controlled.json)
