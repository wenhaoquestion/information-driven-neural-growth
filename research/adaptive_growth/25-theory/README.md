# What is a repeat observation worth before opening a route?

[Eight-page paper](paper.pdf) · [Source](paper.tex) · [Protocol](PROTOCOL.md) · [Issue #25](https://github.com/wenhaoquestion/information-driven-neural-growth/issues/25)

A single observation looks like independent noise in both candidate worlds.
In one world a hidden sign persists across examples within a history.
A buyer can pay for additional examples before deciding whether to connect
a feature to a readout on a fresh task. The world is shared. Hidden signs
reset independently across tasks. Both choices can update on the first
fresh pair. The edit buys access to the next input.

Theorem 1 gives the exact finite budget at which **some** positive price
first becomes worthwhile. Theorem 2 gives matching orders for the evidence
required to choose reliably and the highest useful unit price, allowing
adaptive stopping and interleaving. These are different questions. The
price depends on both the available information and the gain from the
subsequent edit. The paper treats a known pair of laws, equal prior odds,
one service prediction, and a specified charge. It gives no guarantee
about learning an unknown switch time or the value of neural growth in
the field.

## Smallest decisive check

Run in this folder with Python 3.12 and the standard library.

```sh
python3.12 -B boundary.py
```

At d = 1/2, r = 1 and cap eight, all-positive history lengths three
and four give likelihood ratios 7/4 and 41/16. Only the longer prefix crosses the
decision threshold. Stopping on the first disagreement requires 93/32
probes on average. The critical prices per probe, divided by the squared
lag-one correlation, are 113/116736 for a predetermined count and
113/84816 for the sequential buyer. At normalized price 1/1024 the best
fixed plan stops without buying, while the sequential buyer saves
1931/1867776 in the same units. Early stopping alone explains this case.

This supplemental calculation follows the frozen experiment. It sums
all 16 archive strings and the service signs directly, without importing
the main optimizer. It checks the optimum against the tables using the
proof in Section 4. The free-feature calculation retains the same archive
purchases and drops the charge for the service input. Even the stronger
comparison with free access and no purchases eliminates the case for a
paid route, by Section 3.

## Complete reproduction

The original protocol is at `ece665aa50b6272fcb4c662e28b6ab918afd20a8`.
The registered calculations are at `d6da6407064ca3d207a902f4efcc696243b464ce`.
Use Python 3.12.3 without optimization. The exact calculations require
no packages or network. The last three commands additionally use
Tectonic 0.17.0 and Poppler. Tectonic can download standard fonts.

```sh
set -eu
out=$(mktemp -d)
python3.12 -B check.py "$out/results"
diff -ru results "$out/results"
python3.12 -B plot.py < "$out/results/thresholds.csv" > "$out/plot.tex"
cmp plot.tex "$out/plot.tex"
cp paper.tex "$out/"
(cd "$out" && tectonic --untrusted --keep-logs paper.tex)
pdftotext -layout paper.pdf "$out/expected.txt"
pdftotext -layout "$out/paper.pdf" "$out/actual.txt" && cmp "$out/expected.txt" "$out/actual.txt"
```

The input and output records are rational, with no sampling uncertainty.
Only the final plot coordinates are rounded. Tables and figure source
must agree byte for byte. Compare PDF text because creation times can vary.
An initial cached-only TeX run failed on a missing cmsy7 font. The normal
build downloaded that font, compiled all eight pages and passed visual
inspection. No registered numerical check failed.

## Reading the evidence

* [thresholds.csv](results/thresholds.csv) records all 216 choices
  of emission mean d, sign persistence r, per-history cap m and total
  cap n. It gives the squared correlation, information scale, maximum
  likelihood ratio and critical prices. Thirteen settings admitted a
  positive price. The other 203 tied at zero. This is a finite horizon.
* [policies.csv](results/policies.csv) gives all 954 distinct price rows.
  Gains are relative to keeping without probes and include both bills.
  For r > 0, prices and gains use the squared correlation as the unit.
  At r = 0 use absolute units. The edit column forces an edit without
  evidence and shrinks optimally. The singleton buyer can decline to
  probe. The fixed and adaptive columns optimize purchases and subsequent
  prediction, count columns give expected probes and free columns grant
  the feature at no charge under the same sampling rule. Both buyers had
  zero net saving in 933 rows. Sequential sampling strictly improved on
  fixed sampling in eight, all at r = 1 and price 1/1024 in normalized
  units. No costly policy beat the free-feature control.
* [blocks.csv](results/blocks.csv) records the proposed block length,
  alternative mean and both raw second moments for all 18 eligible
  combinations. The program also checks filter probabilities against
  explicit hidden paths and one-step potential drift for reachable
  prefixes through depth eight. Finite enumeration cannot establish
  the universal constants or the asymptotic rate.
* Section 6 compares primary work on Markov detection, adaptive coin
  sampling and sequential testing. The calculation near independence
  has close precedents. The proposed contribution is the joint dependence
  on the repeat cap, persistence and noise under adaptive allocation,
  its conversion to a purchase threshold, and the exact finite onset
  for this decision. No exhaustive priority claim is intended.

## Supplemental arithmetic replication

One isolated DSH Sol check used the authorized `gpt-6.2-sol` profile
at `xhigh` after publication of the protocol. Only a reviewed public
question about its d = 1/2, r = 1 all-positive prefixes of lengths three
and four went to the checker, with no results supplied. The request
specified the fair null, fair initial sign, independent noise and the
test R² > 2R + 1. The complete question including the isolation instruction
had SHA-256 `58b2ab745b59c9c8fd7b078a686c4774fd7b883d4efd51bb7b16454a2d4cd824`.
One dispatch succeeded within the 600-second limit, exit 0. The client
reported 3 input tokens and 317 output tokens but no monetary cost.
These are client counters, not an independent billing estimate.

Both ratios and both comparisons matched the local calculation. The
residuals R² − 2R − 1 are −23/16 and 113/256. The separate enumeration
in [boundary.py](boundary.py) checks the actual payment decision. The
external calculation checks arithmetic only. The results and proofs do
not depend on it.

## SHA-256 receipts

| File | Digest |
| --- | --- |
| PROTOCOL.md | `80710fd09d7a70f6ddb494cdf2d81a3e23fb1898eb875c35b881fae54a795026` |
| results/blocks.csv | `fc3af05dd26a9076d5e531fd4e901ff1bad5b140c5e200f62cdb39b8961a1e21` |
| results/policies.csv | `3469fab99da738c8480d3f3e59d729bd61035e0c833887a67cb7ae9294f3a472` |
| results/thresholds.csv | `ccd9cd8add7d913ff51e5310c54744658191ada37c7440d918015fbd423df976` |
| paper.pdf | `2c112f2206348c90db6c2fd054948e9901c54101cace0b030168db4ffc9ff7fc` |
