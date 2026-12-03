# The cost of keeping the warm interaction

Each controlled run contains 24 warm blocks and 192 scored blocks of 64 rows. The catalog has one empty entry and four offsets for each of 66 signed pairs. The following means give physical work per seed, including all eligible warm and terminal releases. Every head independently validated 165,888 signed feature values and read 13,824 supplied base probabilities. Upstream simulation, ledger encoding and post-hoc risk calculations are outside these model costs. [Registered protocol](PROTOCOL.md) · [Per-seed and phase counters](results/resources.json)

## Additive change with two-block delay

| Policy | Warm rows reread at cut | Expert-row score gains, lifetime | Bank expert-rows trained | Nonempty served term-rows¹ | Fresh reviewed rows | Final / peak numeric B |
|---|---|---|---|---|---|---|
| Base | 0 | 0 | 0 | 0 | 0 | 0 / 0 |
| Warm anchor | 0 | 390,080 | 0 | 12,288 | 0 | 3,176 / 5,736 |
| Fixed warm two | 1,472 | 774,272 | 0 | 14,336 | 0 | 6,304 / 38,496 |
| Immediate residual | 1,472 | 3,998,144 | 0 | 22,739 | 0 | 6,304 / 38,496 |
| Residual bank | 1,472 | 390,080 | 3,608,064 | 6,402,048 | 0 | 8,392 / 40,584 |
| Single-slot repair | 0 | 3,663,360 | 0 | 12,288 | 1,523 | 3,176 / 6,760 |
| Protected growth | 1,472 | 3,998,144 | 0 | 22,192 | 557 | 6,304 / 38,496 |

¹ A deterministic head charges each nonempty term in its issued logit. For the residual bank this count charges the common anchor once for every expert that uses it; its numerical implementation computes the anchor projection once per issued row and reuses it. Scores and reviews are separate from service.

Protected growth reread 30,912 archived bytes per seed and assessed 3,998,144 historical expert-row gains, compared with 3,663,360 for single-slot repair. Its gain computation used 995,712 distinct signed pair products, 76,480 base or shifted log losses and 1,991,424 contraction terms. The original single-slot head needed 912,384 signed pair products and 1,523 prospective review rows. The average scored row served 1.806 nonempty terms for protected and 1.000 for single.

The bank served 3,207,168 expert-row probabilities and trained on 3,608,064 expert-outcome rows, including the warm replay. Its 56,376 individual weight updates and 6,389,760 masked weight contractions use different operations. A two-term conditional score consists of the original baseline plus the common anchor plus a legal residual. Anchor choice removes the four offsets on its own coordinate pair. Other pairs that can have the same realized effect keep their separate costs.

## Warm replay, retention and terminal work

The two-block clock released 23 of 24 warm panels by the cut, leaving 64 outstanding rows. The prompt clock had all 24 warm panels available. Only the four residual competitors retain released q, signs and labels for cut replay. Each archived row uses 8 bytes of q, 12 sign bytes and one label byte. Late warm rows enter the live bank or learner once on their actual first release. Warm two stays frozen after the cut. Single-slot repair continues its original score table. The table below compares both clocks on the additive law. [Commissioning and byte definitions](API.md)

### Delay 2

| Policy | Original / residual score entries | Cut rows / bytes reread | Outstanding warm rows assimilated | Bank weights | Cut numeric B | Peak pending B | Cut-receipt Python B |
|---|---|---|---|---|---|---|---|
| Base | 0 / 0 | 0 / 0 | 0 | 0 | 0 | 0 | 0 |
| Warm anchor | 265 / 0 | 0 / 0 | 0 | 0 | 4,456 | 2,560 | 19,204 |
| Fixed warm two | 265 / 261 | 1,472 / 30,912 | 0 | 0 | 38,496 | 2,560 | 27,612 |
| Immediate residual | 265 / 261 | 1,472 / 30,912 | 64 | 0 | 38,496 | 2,560 | 27,612 |
| Residual bank | 265 / 0 | 1,472 / 30,912 | 64 | 261 | 40,584 | 13,440 | 27,612 |
| Single-slot repair | 265 / 0 | 0 / 0 | 64 | 0 | 4,456 | 3,584 | 19,204 |
| Protected growth | 265 / 261 | 1,472 / 30,912 | 64 | 0 | 38,496 | 3,584 | 27,612 |

### Delay 1

| Policy | Original / residual score entries | Cut rows / bytes reread | Outstanding warm rows assimilated | Bank weights | Cut numeric B | Peak pending B | Cut-receipt Python B |
|---|---|---|---|---|---|---|---|
| Base | 0 / 0 | 0 / 0 | 0 | 0 | 0 | 0 | 0 |
| Warm anchor | 265 / 0 | 0 / 0 | 0 | 0 | 3,176 | 1,280 | 19,188 |
| Fixed warm two | 265 / 261 | 1,536 / 32,256 | 0 | 0 | 38,560 | 1,280 | 27,596 |
| Immediate residual | 265 / 261 | 1,536 / 32,256 | 0 | 0 | 38,560 | 1,280 | 27,596 |
| Residual bank | 265 / 0 | 1,536 / 32,256 | 0 | 261 | 40,648 | 6,720 | 27,596 |
| Single-slot repair | 265 / 0 | 0 / 0 | 0 | 0 | 3,176 | 2,304 | 19,188 |
| Protected growth | 265 / 261 | 1,536 / 32,256 | 0 | 0 | 38,560 | 2,304 | 27,596 |

Every native head retained the Python catalog, 25,728 bytes in this runtime. Nonbase heads retain their original numerical score table as commissioning provenance even after its final update. The cut snapshot also contains Python numbers and ID lists; its object-graph size can share interned integers with the catalog. Peak numeric state includes overlapping retained arrays, warm archive and pending panels. Transient traced working memory appears below.

## Search exposure across shifts

| Shift | Delay | Single reviews / installs | Protected reviews / installs | Protected terminal reviews / qualified | Protected terms per scored row |
|---|---|---|---|---|---|
| Add −CD | 2 | 23.79 / 7.04 | 8.71 / 2.00 | 0.00 / 0.00 | 1.806 |
| Add −CD | 1 | 29.75 / 9.00 | 11.00 / 2.17 | 0.00 / 0.00 | 1.818 |
| Replace AB with −CD | 2 | 5.12 / 3.00 | 8.00 / 2.00 | 0.00 / 0.00 | 1.805 |
| Replace AB with −CD | 1 | 5.67 / 3.00 | 9.46 / 2.17 | 0.00 / 0.00 | 1.820 |
| Reverse AB | 2 | 6.92 / 4.08 | 73.54 / 13.04 | 0.92 / 0.21 | 1.489 |
| Reverse AB | 1 | 6.62 / 4.08 | 121.00 / 21.04 | 0.67 / 0.12 | 1.564 |
| Remove AB | 2 | 15.46 / 2.21 | 59.92 / 4.12 | 0.79 / 0.04 | 1.132 |
| Remove AB | 1 | 19.42 / 2.75 | 96.83 / 7.00 | 0.75 / 0.04 | 1.142 |
| Retain AB | 2 | 0.08 / 0.00 | 27.58 / 0.83 | 0.46 / 0.00 | 1.023 |
| Retain AB | 1 | 0.12 / 0.00 | 38.00 / 1.04 | 0.25 / 0.00 | 1.012 |

## Native timing and audit storage

The separate timing fixture has 12 warm and 36 scored blocks, with variable block size and missing outcomes. Three serial rotations give median microseconds per native call. Cut issue includes residual commissioning and its first scored forecast. Scratch is the maximum traced allocation above both call endpoints at cut. Each registered seed's caller elapsed time and internal cut timer are in the receipt. The internal timer is a subset of the first scored issue. [Timing scope](timing.json)

| Policy | Delay | Construct µs | Warm release µs | Cut issue µs | Later issue µs | Scored release µs | Terminal release µs | Cut scratch B |
|---|---|---|---|---|---|---|---|---|
| Base | 2 | 241.29 | 11.50 | 12.08 | 11.30 | 11.11 | 12.35 | 1,296 |
| Warm anchor | 2 | 235.38 | 78.68 | 282.08 | 19.73 | 11.41 | 11.83 | 4,008 |
| Fixed warm two | 2 | 235.92 | 78.42 | 1,182.88 | 19.98 | 11.55 | 11.77 | 3,480 |
| Immediate residual | 2 | 237.83 | 80.34 | 1,149.42 | 26.34 | 81.08 | 85.58 | 4,480 |
| Residual bank | 2 | 246.08 | 80.99 | 1,588.00 | 170.21 | 97.27 | 105.06 | 138,210 |
| Single-slot repair | 2 | 275.25 | 78.17 | 284.83 | 25.75 | 81.85 | 90.25 | 5,040 |
| Protected growth | 2 | 244.29 | 75.82 | 1,143.04 | 27.83 | 83.71 | 96.75 | 4,480 |
| Base | 1 | 228.46 | 11.48 | 12.00 | 11.38 | 11.34 | 11.92 | 1,296 |
| Warm anchor | 1 | 240.79 | 80.25 | 283.25 | 19.48 | 11.35 | 12.08 | 4,008 |
| Fixed warm two | 1 | 240.54 | 78.78 | 1,157.50 | 19.94 | 11.55 | 12.62 | 3,480 |
| Immediate residual | 1 | 252.75 | 79.44 | 1,190.75 | 26.32 | 81.86 | 99.08 | 4,448 |
| Residual bank | 1 | 244.08 | 77.92 | 1,654.75 | 169.09 | 97.47 | 107.83 | 138,178 |
| Single-slot repair | 1 | 248.25 | 77.49 | 294.83 | 26.18 | 83.64 | 109.50 | 5,008 |
| Protected growth | 1 | 249.08 | 77.22 | 1,169.46 | 29.35 | 88.12 | 100.00 | 4,448 |

The five compressed prediction and truth ledgers occupy 165,929,989 bytes. Their arrays contain 577,704,960 uncompressed bytes, including 109,900,800 bytes of recorded bank weights. The original JSON study receipt occupies 143,688,902 bytes. These files support audit and reconstruction and are accounted separately from the state needed to make forecasts. [Original receipts](results/controlled.json)
