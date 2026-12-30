# How many devices should a learner audit before adding an input?

[Paper](paper.pdf) · [LaTeX](paper.tex) · [Issue #40](https://github.com/wenhaoquestion/information-driven-neural-growth/issues/40) · [Frozen comparison](PROTOCOL.md) · [Supplemental design](EXTENSION.md)

A learner is deciding whether to install a second input on a **new**
device. Repeated audits can reveal which source a particular device
uses. They still provide only one draw from the population that the
learner needs to understand. In the [released copy/swap example](https://github.com/wenhaoquestion/information-driven-neural-growth/blob/336f8df40f92d8c2ca16779669dc7c3f05b2e1f9/research/adaptive_growth/28-synthetic/README.md),
the two possible population mixes favor opposite installations.

The benchmark gives the learner the world of **one other device
perfectly**. Each row gives the first number of one-tick audits on
independent devices that clears the stated benchmark.

| What the learner must do | Audits | Boundary evidence |
| --- | ---: | --- |
| Beat disclosure on the purchase, with ideal calibration credited to each action | 2 | Worst regret falls from 0.999864 to 0.935676 across a floor of 0.941203 |
| Beat disclosure while fitting predictions without the true mix | 4 | Worst regret falls from 1.690490 to 1.640165 across a floor of 1.675858 |
| Simulate disclosure for any decision about the population | 8 | At acceptance 5/8 under L, maximum acceptance under H rises from 0.870909 to 0.880852 across 7/8 |

The two designs tie at zero and one observation. Neither achieves zero
regret in finite samples. Two fresh audits can win the minimax comparison
while losing to two repeats under a different weighting of the same
errors. On one device the excess above the purchase floor decays at
exponential rate 0.72972 per audit. Charging the prediction error from
fitting at any fixed positive weight reduces that rate to 0.18546. The
third theorem derives the transition as the weight shrinks.

## Reproduce the crossings

In this folder use CPython 3.12.3, standard library, assertions enabled.
The smallest check is

```sh
python3.12 -B check.py
```

This verifier never imports the main solver. It enumerates all raw
triples through four audits, including the 4,096 ordered histories of
length four for each design. It reconstructs both bills by summing
service errors, maximizes the purchase lower bound at every possible
likelihood cutoff, and checks the actual strategies for both losses.
The registered check through three was extended to four to include
both fitted comparisons. The disclosure value for purchase is exactly
6355/6752. At two fresh audits it is 47645977/50921472.

Complete reproduction in Bash uses one thread, no dataset and no seeds.
The PDF check additionally uses Tectonic 0.17.0 and Poppler 24.02.0.

```bash
set -euo pipefail
python3.12 -B check.py
python3.12 -B risk.py | cmp results.csv -
python3.12 -B disclose.py | cmp disclosure.txt -
python3.12 -B plot.py < results.csv | cmp plot.tex -
out=$(mktemp -d)
cp paper.tex plot.tex "$out/"
(cd "$out" && tectonic --untrusted --keep-logs paper.tex)
pdftotext -layout paper.pdf "$out/before.txt"
pdftotext -layout "$out/paper.pdf" "$out/after.txt"
cmp "$out/before.txt" "$out/after.txt"
```

The tables, simulation certificates and plot source reproduced bytewise
from a clean Git archive. All nine pages were inspected, the PDF links
checked and the extracted text matched. PDF creation times may differ.
A cache-only draft build lacked cmss10.pfb. The standard build fetched
the font and succeeded. No mathematical or registered numerical check
failed.

## Read the certificates

* [results.csv](results.csv) contains 25 rows. The world row uses
  disclosure. The one and fresh rows use the same count n of complete
  one-tick triples, retaining uninformative agreements. The likelihood
  cutoff is H over L. Keep above it, buy below and randomize at equality
  as recorded. All probabilities and bounds are rational.
* For fitting, draw one of the weights q_left or q_right before the
  audits with probabilities prob_left and its complement. Use that
  weight on L in Theorem 1. This achieves at most fit_upper. A weighted
  Bayes risk certifies fit_lower. The largest gap is below 10^(-15).
  The served_device_upper column instead serves the audited device
  under a simple rule, with its own correctly conditioned oracle. It
  gives a feasible bound and is blank for fresh devices.
* [disclosure.txt](disclosure.txt) records the supplemental weighting
  reversal and the test and mixing probabilities for simulation.
  [disclose.py](disclose.py) independently propagates vote counts
  and verifies both sides of inequality (4) for every displayed count.
* The prior pair, 64 requests, known noise mean 3/4, full one-tick
  audits and end-only service feedback are fixed. Installation costs
  1/2 plus 64 extra reads at 1/32. The same-fee optional reader cannot
  lower fitted minimax regret here. Preinstalled free capacity can save
  that fee. Serving the audited device itself removes the population
  floor. With positive recruitment or computation costs the preferred
  sampling design could change.

## Evidence and prior work

The [protocol](PROTOCOL.md) at `359bbdf67a3c259d56bb601ff2f5d503b70cc039`
precedes the [calculations](risk.py) at
`eeb52bbfca7d5a60d806768be64d751211320896`. The [simulation extension](EXTENSION.md)
at `443dfa4fd7eb4aab3638f02b00fd5d0bdce5be3e` followed those results and
preceded its own checks. The vanishing fitting weight is a further
analytic result. Section 8 compares grouped mixture identification,
adaptive coin estimation, minimax treatment choice, information from
binary experiments, mixed-source testing and experiment comparison.
The contribution concerns the thresholds and excess rates in this
decision. The underlying testing tools are classical.

One isolated public DSH Sol arithmetic check after the protocol push
asked for the two-state disclosure game alone. The reviewed question
specified both copy probabilities and wrong-action regrets, with no
answer supplied. The calculation returned keep probability 124/211
after copy, zero after swap, and regret 6355/6752. The independent
local likelihood ordering and dual maximization both agreed. The
check did not cover the other thresholds, proofs or fitted rules.

## December 30, 2026 correction to Section 6

[Review 6564344572](https://github.com/wenhaoquestion/information-driven-neural-growth/pull/49#pullrequestreview-6564344572)
identified an omitted qualification in the
[original PDF](https://github.com/wenhaoquestion/information-driven-neural-growth/blob/782df519aa8802e49d432981bf496b532fc10b65/research/adaptive_growth/40-theory/paper.pdf)
(SHA-256 `5f199ec2aa209f60e81db0f5620e2c66a5382da6db4ff27c28d4a2ba153958d7`).
At weight 3/2, buying only on `--` is correct within the table of
two disagreements. In the full experiment `0-` and `-0` also trigger a
purchase. The original solver included both, but comparing only the
difference could miss an omission of 5/128 from each total.

Run `python3.12 -B disclose.py` to check all nine ordered pairs, the
three strictly positive contributions and the normalized savings of
37/512 and 511/8192. Their difference remains 81/8192. The protocols,
numerical records and three audit thresholds are unchanged. The table
below records the corrected PDF hash.

| Artifact | SHA-256 |
| --- | --- |
| PROTOCOL.md | `aa46e520043c539ffb13fbbf603af3de4a3c637ddb8f300ec1e1ecfec9ccc120` |
| results.csv | `9e5c4cda17dc2858ad826dedef4419d36ce4bc32a5fc88eeb81383e20fbaf82a` |
| EXTENSION.md | `234fef9483c0ab038fd3137ea764afd336cd296dc64951f703bfc135c6b0f677` |
| disclosure.txt | `e1d365f46fd50e7b8b67a1e2d9374da87704d9f601cec4d00641f6dd070eaabd` |
| paper.pdf | `98039f39ad815f0e446a9c711e1652a0b42d1604e67ebca2264ac3519655bc23` |
