# What must a learner observe to price a change of representation?

[Paper and figure](paper.pdf) · [LaTeX](paper.tex) · [Frozen test](PROTOCOL.md) · [Exact output](results.json) · [Issue #12](https://github.com/wenhaoquestion/information-driven-neural-growth/issues/12)

**Decide before retraining.** A learner can keep or replace a partition of
the inputs. Each cell shares a binary prediction. Both choices fit from
scratch on the same number of fresh examples. The old log may be compressed.
Which measurements let the learner decide correctly at one known price?

Theorem 1 gives a necessary and sufficient condition. With at least two
training examples, the observation law must recover each changed cell's
joint masses with both labels. With just one example, contrasts of the
old and new groupings can suffice. The exception disappears for pure splits
and for logs already containing the incumbent cell and label. Theorem 3
extends the full-training result to a class of binary proper losses.
Section 5 gives the minimum number of additional scalar observations in
this model. Section 6 separates sampling error from permanent ambiguity.

The learner sees the law of a known observation channel at decision time.
The proof quantifies over all strictly positive joint laws, with a fixed
positive charge permitting both strict choices. Numerical risks condition
on the chosen training rule and a stationary source. They do not establish
a benefit for an adaptive neural network, a warm start or a live deployment.

## Reproduce in a fresh directory

Run from this folder. Python 3.12.3 and its standard library suffice for
all computations. Tectonic 0.17.0 and Poppler are only for the paper.
The TeX engine may fetch standard packages on its first run.

```sh
set -eu
out=$(mktemp -d)
python3.12 -B check.py > "$out/results.json"
cmp results.json "$out/results.json"
python3.12 -B plot.py < "$out/results.json" > "$out/plot.tex"
cmp plot.tex "$out/plot.tex"
cp paper.tex "$out/"
(cd "$out" && tectonic --untrusted --keep-logs paper.tex)
pdftotext -layout paper.pdf "$out/original.txt"
pdftotext -layout "$out/paper.pdf" "$out/rebuilt.txt"
cmp "$out/original.txt" "$out/rebuilt.txt"
```

The two computational comparisons are byte exact. PDF metadata can vary.
The last comparison checks extracted text with the same tools.
The published [protocol](PROTOCOL.md) was fixed at
`84b6d1af9720bf0d19c2f93f52b78edac9bf2c96`. The computational checkpoint
is `d34f43759b9b13917632562923df14f8f3357311`.
SHA-256 of `results.json` is
`0c6ec6e4d5bc0d3b6aa39b63828433c8d90fd2167232376d6edc8b0f35a313be`.

## What to check

* The smallest challenge uses old cells 12|3 and new cells 1|23.
  [check.py](check.py) sums every ordered training and test sequence at
  each finite budget for both marked laws, separately from the formula.
  The seven log probabilities coincide. At one training example the
  gain equals the charge 1/36. At two it is 1/48 or 19/432. One extra
  probability, the marginal positive-label frequency, raises rank from
  five to six and resolves this pair. Only the assessor and the plot
  use the hidden offset. The k = 1 rule consumes the log alone.
* Each row in `ranks` gives old partition, new partition, training
  budget, number of opposite-root pairs visited, achieved rank and
  required rank. All 65 instances reached the predicted rank, including
  normalization, in 965 pair visits. The calculation checks the tie
  gradients of the derived formula. It is a finite challenge to the proof.
* `witness.curve` gives the hidden offset then gains in `sizes` order.
  [plot.py](plot.py) subtracts the charge and draws the one-example,
  two-example and population curves. All five budgets are retained.
  `controls` includes a sufficient channel that still hides individual
  rates and a calibrated parent that cannot decide about its children.
  The four-input split hurts before costs at three and four examples.

## Novelty and proof audit

Section 9 links the inspected primary sources and earlier project obstruction.
The risk computation has close precedents. The proposed contribution is
the characterization for one fixed price with a given observation channel.
The search covered histogram regression risk, partial monitoring, elicitation
of risk contrasts, product observations, statistical information and decision
sufficiency. No exhaustive novelty claim is intended.

The proof uses an open set of mass vectors with strict choices on both
sides, then opposite label perturbations at the same price. Fixing masses
in advance changes the answer. In the general-loss proof the positive-law
ties approach a two-input distribution while retaining arbitrary ratios
in all other cells. Dropping those cells' derivatives would invalidate the
argument. The formal statements cover neither arbitrary restricted families
of sources nor cost-free decisions. Independent checking belongs to the
designated reviewer.
