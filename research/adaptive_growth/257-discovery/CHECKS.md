# What the two calculations establish

## Prices over the whole half-line

[envelope.py](envelope.py) takes released service bounds and
enumerates the four purchase patterns and every assignment of
counts to their available leaves. Each reached first branch gets
its own change flag. The [ledger](envelope.json) has 434 labelled
maps before flags and 1,600 after. The proof groups the latter as
follows.

| Case | Number | Decisive comparison |
| --- | ---: | --- |
| Some terminal cell straddles majority | 1,128 | Grant the offending pair its own program |
| Change affects some count below 3 | 338 | Replace the entire edited branch |
| Only 111 gets a change | 12 | Compare with two fixed purchase policies |
| Retain with excess purchases | 88 | Move the largest cell to the short branch or decline |
| Retain at minimum purchase probability | 34 | Compare the four bills |

The 88 use the same pooled service as a cheaper tree at positive
prices. At zero, any unsplit pair is strictly costly. The 34
break down into 2, 4, 4 and 24 codes when splitting neither, just
the high pair, just the low pair or both. This counts public maps
and actions on reached paths. It makes no count of minimizers
inside an optimal service program.

The first attempt to lower bound the high split by subtracting
separate absolute intervals gives −0.024316 rounded down. Even the
general option to ignore information only improves this to zero.
The same paid program can simulate its old writes under plain
opening messages. Refitting the opening estimates alone gives a
conditional improvement of at least 729/28672. Its excess over
1/40 is 61/143360. Treating the high and low improvements as equal
would go beyond this calculation.

## Direct test without the count reduction

[ordered.py](ordered.py) reconstructs the log distribution from
the order and three error events. It calculates the opening
conditional means by grouping all 64 sign vectors at each site and
scores the refit by both target orders, following [OPENING](OPENING.md).
It checks reflection on all 255 nonempty subsets. These are exact
finite expectations. The two orders enter the estimator only
through a public posterior.

Label a subset by a mask with bit z for binary log z. Iterate the
first mask, then both purchase decisions and all submasks of each
purchased branch. Allow empty branches and constant second bits.
The four totals are 256, 6,561, 6,561 and 65,536. For every leaf
use these lower bounds on its excess over its share of optimal
fixed full service.

* For retention take the larger of the direct opening improvement
  and the free-message floor less the separate retention witnesses.
* For a change take the free-message change floor including the
  edit fee, less the same witnesses. Require the same change flag
  on both children. Allow a fresh best changed layout per child
  as a relaxation. This only makes edited trees cheaper.

Sum leaves, then subtract the fee saved on all unpurchased logs.
Every tree with a change on positive mass still loses by more than
0.04776 at zero and 0.04229 at 1/40 from A. These are lower
bounds. Every zero is a permutation of masks 1, 22, 104, 128,
so all four counts are recovered and retention attains equality.
The best lower bounds over trees buying on just one branch are
729/57344 and 61/286720 above the optimum. See [all ties and
margins](ordered.json). The calculation compares its results to
the reduced test record only after computing the margins.
Complementing logs and exchanging the two site blocks covers B.
The separate published exclusion handles all other starts.

## Dependencies

The checks share [released service bounds](../248-discovery/README.md).
The reproduction rebuilds the sealed witnesses, the free-message
floors and the paid bounds in that study. It relies on the earlier
[narrow](../176-discovery/README.md) and
[leased](../224-discovery/README.md) proofs for the exceptional
retention floor and the [full disclosure](../236-discovery/README.md)
comparison. No new policy search, held panel or trial is involved.
The complete input hashes are in [INPUTS](INPUTS.md).
