# How many entries must change?

[Paper](paper.pdf) · [Source](paper.tex) · [Protocol](PROTOCOL.md) · [All budgets](bounds.csv) · [Audit](AUDIT.md) · [Issue #233](https://github.com/wenhaoquestion/information-driven-neural-growth/issues/233)

**The smallest budget that pays is between two and six changed entries, inclusive.** A single change helps before fees but leaves at least 0.15 millionths more to pay. Six save at least 0.04033 millionths after the fee. These are conditional numerical bounds for the [released Gaussian experiment](../221-mechanism/PROTOCOL.md). The fee is one millionth per three-visit episode, including episodes outside the band. There is no sampling or live assessment.

| Maximum changed pairs | Gross saving in millionths | After fee in millionths |
|---:|---:|---:|
| 0 | 0 | −1 |
| 1 | 0.01687 to 0.85000 | −0.98313 to −0.15000 |
| 2 | 0.44738 to 1.36918 | −0.55262 to 0.36918 |
| 3 | 0.64598 to 1.65033 | −0.35402 to 0.65033 |
| 4 | 0.79690 to 1.74713 | −0.20310 to 0.74713 |
| 5 | 0.90214 to 1.84394 | −0.09786 to 0.84394 |
| 6 | 1.04033 to 1.94074 | 0.04033 to 0.94074 |
| 18 (unrestricted) | 1.20837 to 2.06574 | 0.20837 to 1.06574 |

Endpoints here are rounded outward. A zero net saving ties. Budgets two through five allow either decision and a tie. Identical bounds from ten through eighteen do not establish equality. Unrestricted switching beats a single exception by at least 0.35837 millionths.

## What changes

The [earlier comparison](../230-scheduler/README.md) varied which scores activate a second Boolean map. Here the indicator always denotes **0.60 through 0.69 inclusive**. We vary how many of the 36 ordered old weight pairs can switch addresses. The outside and inside maps are chosen jointly. Both predict from the old pair alone once the map has been selected. Swapping the address labels and corresponding decoder tables costs nothing. All entries count, however rarely visited.

The free alternative chooses any common Boolean map. Both sides optimize their fits, both clue decisions and the two 24-entry decoder tables at every score. The new encoder still sees the full old pair. The old predictions must be served twice. A single hidden copy probability applies to the entire score average. The [endpoint argument](paper.pdf#page=3) justifies optimizing at half copying, including for asymmetric maps and randomized programs.

[Chakraborty et al., Definition 1](https://arxiv.org/pdf/2512.19654#page=2) constrain label changes relative to a supplied clustering. [Sun and Goyal, p. 5](https://arxiv.org/pdf/1210.8400#page=5) allow a side message to affect a quantizer's codebook. Here the first rule is optimized too, and fitting determines the distribution of the symbols being summarized.

## How to read the bounds

1. **Align actual entries.** In each of 12 orbits, count the ones sent to address one. For given counts the least distance is the smaller of the sum of absolute count differences and the same sum against the globally complemented target. Nesting supports attains it for any fixed outside map. Two fixed masks with equal counts can disagree. The [independent check](audit.py) enumerates masks within each orbit and finds 423,731,201 labeled count pairs admitting at most one change.
2. **Keep both competitors.** [The screening calculation](certificate.py) uses the [released assignment inequality](../221-mechanism/paper.pdf#page=5) and the ability to duplicate identical table contents. Interpolate lower bounds from 4,096 corners and recheck survivors. [The two lists](screen.json) contain 749 possible common optima and 3,966 possible outside counts for pairs saving over 0.85 millionths, each up to complement. The latter screen is deliberately broader. These are necessary conditions.
3. **Choose one mask for ten scores.** Both the band floor and the [priced feasible fits](lines.csv) have a checked monotonicity property. Only one address can benefit from a negative table, on a prefix of the band. Sum each entry's contribution over that prefix before choosing edits. Try both orientations and all prefix lengths. The converse allows the free comparator to extend the outside map or use the product sign. The construction keeps a common optimum or its full-law reflection outside and changes at most the allowed number of actual entries inside. See [equations (3) and (4)](paper.pdf#page=7).
4. **Interpret the witnesses.** In [bounds.csv](bounds.csv), the two saving columns display gross endpoints rounded to nearest after integer comparisons. `uncertified` counts surviving common vectors for which the construction falls short of certifying strict gain. `prefix`, `outside` and `inside` give a limiting construction. `converse` gives a retained maximizer before applying the 0.85 cutoff or the zero-budget identity. The largest retained one-entry cap is 0.842262 rounded up. Digits in each string follow the orbit order on page 3, including leading zeros. No row identifies an optimizer.

## What a controller could implement

The [decoder example](example.py) starts from product sign. At six edits it overrides opposite-sign pairs whose smaller magnitude is 0.2 and larger magnitude is at most 0.6. The decoder can then use the negative table for the remaining opposite pairs through 0.69. In [these fixed programs](example.txt), using the same old fit in the band, two and three edits save about 0.98013 and 1.07719 millionths gross relative to the zero-edit member. The apparent crossover is too close to the numerical allowances to infer a threshold. The optimized comparison also faces a stronger rival.

Both direct decoders take 28,512 table bits. In addition to a 36-bit common map, a fixed list of k exceptions takes 6k bits, or a mask takes 36 bits. Two public score comparisons and an AND detect the band. Use k pair equalities, an OR, an AND with the band and an XOR with the original bit. The example at six allows simpler magnitude tests. These are storage and logic counts. Fitting constants, offline search and logic have no separate tariff. This result concerns the information available to a fixed circuit and establishes no benefit from physically growing a network.

## Chronology and numerical limits

The [freeze](https://github.com/wenhaoquestion/information-driven-neural-growth/commit/cf853ba8e28a2ae41d416045c783e6171bd80c4c) precedes the [initial screen](pilot.txt) and [first construction](attempts.txt). Those gave a bracket of two through seven, with 18 failures at six and no positive guarantee for one. The [exploratory refinement](REFINEMENT.md) kept the earlier charges except where explicitly reintegrated. [Tail](tail.csv) and [intermediate band](band.csv) passes reduced those 18 failures to six and then two. [Replacing all four charges and their reference together](prices.csv) on purchased-clue band branches removed the last two. [Intermediate results](progress.txt) and the [distance audit](AUDIT.md) preserve the negative checks and explain the generalized alignment formula.

Assume the [inherited arithmetic and tail allowances](../209-mechanism/paper.pdf#page=9) cover the new integrations, including 0.000001 deducted per lower bill and 0.0000002 added per feasible bill. The comparisons use integer scale 10⁴⁴ on decimal receipts. The [float audit](audit.txt) independently expands all 11,390,625 count vectors, tests 254 distinct-content allocations on corners and candidates and uses a 36-step dynamic program. All 142,776 individual changes on retained outside cases also agree. Four midpoint checks of alternative new encoders and 940,896 ordered decoder tests are included. These checks cannot certify the integration allowances.

## Reproduce

Run from this directory with Python 3.12.3, NumPy 2.6.0 and assertions enabled. For a fast independent check of the final bounds from the saved numerical inputs use

```sh
set -euo pipefail
export OPENBLAS_NUM_THREADS=1 OMP_NUM_THREADS=1 MKL_NUM_THREADS=1
sha256sum -c inputs.sha256
python3 -B audit.py | cmp audit.txt -
```

The [full replay](replay.sh) uses a fresh empty output directory. It also needs python-flint 0.9.0, g++ 13.3 with extended precision long double, Tectonic 0.17 with its standard bundle cached and Poppler. Byte checks target this environment.

```sh
out=$(mktemp -d)
bash replay.sh "$out"
```

A single-thread run from a clean export matched all 94 pinned inputs, predecessor bills, signed fits, initial bracket, integration passes, screens, 19 budgets, audits, examples, chart, PDF text and links. It took 124.65 seconds elapsed and 124.58 CPU seconds with about 400 MiB peak resident memory, including compilation and typesetting.
