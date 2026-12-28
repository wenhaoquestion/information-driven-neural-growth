# When is a new ReLU worth its price?

[Paper](paper.pdf) · [LaTeX source](paper.tex) · [Lean proof](Price.lean) · [Frozen protocol](PROTOCOL.md) · [Receipt](receipt.txt) · [Issue #14](https://github.com/wenhaoquestion/information-driven-neural-growth/issues/14)

**Decision.** For an exact fit on known integer labels, pair adjacent slope changes of the same sign when doing so lowers total cost. A linear pass finds the cheapest partition. It gives the minimum over all allowed networks for every input and horizon **if and only if each gap costs at least as much as either adjacent grid unit separately**. Even expensive pairs can be skipped. For three successive positive changes with grid prices 1, 2, 3 and gap prices 2, 3, pairing the last two costs 4 overall, pairing the first two costs 5 and grid-only costs 6.

This addresses the [structural adaptation question](../../../RESEARCH_TASK_EN.md) for a scalar readout with a free affine skip and integer parameters. The signs of the second differences, including zeros, and the prices determine the purchases. The magnitudes set the weights. Free reuse assumes complete refitting of a grid coefficient. An existing fixed off-grid unit, noisy prediction, acquiring labels, training work and generalization are outside this result.

## What was checked

| Lean theorem in `ReLUPrice` | Scope |
|---|---|
| `jump_eval`, `jump_network` | Actual signed ReLU samples and the affine skip give the stated second differences. |
| `attain`, `lower`, `affordable` | Every partition price given by the recurrence is attained. Under the price inequalities, every exact fit pays at least that much, even with arbitrary cancellations. |
| `sharp` | Both inequalities are necessary for a universal guarantee. The two opposite jumps in the proof work at any violating edge. |
| `uniform_count`, `width` | At unit prices, count the odd positions of each uninterrupted same-sign run. |
| `grid_affordable` | With only grid knots, pay once for each nonzero change, including any zero-price refits. |

The uniform count replicates a discrete case of [Debarre et al., Theorem 4 and Eq. (33)](https://arxiv.org/pdf/2003.10112v3) and [Aziznejad et al., Theorem 4](https://bigwww.epfl.ch/publications/aziznejad2202.pdf#page=6). The latter already allows all continuous piecewise-linear interpolants. The paper compares the price condition to weighted variation and path regularization. The result here concerns fixed charges by site and gap. We make no broad novelty claim.

A separate counting argument checks the lower bound. Assign each nonzero target change to one summand contributing its sign. A summand assigned two changes covers a legal pair. One assigned a single change can be replaced by a grid hinge for at most its price. Drop unassigned units and reset the magnitudes to the target changes. This gives a partition at no greater cost. Lean instead assigns each site the increase in optimum prefix cost and bounds the total credit of every unit.

## Reproduce

Use Bash, GNU coreutils, Python 3 (tested on 3.12.3) and [Lean 4.34.1](https://github.com/leanprover/lean4/releases/tag/v4.34.1) on Linux. Put the Lean release on scratch and its `bin` on `PATH`. The tested x86-64 archive `lean-4.34.1-linux.tar.zst` has SHA-256 `47bf4bbd78f70c2e9670598ab7124d92b6efb7330ff33e5fbb4030f6fd72e4e4`. Use an existing scratch directory for `TMPDIR`. From this folder run

```sh
bash verify.sh
```

The script makes a fresh scratch copy, checks the proof with warnings as errors, prints all nine public axiom sets, replays the module with `leanchecker`, then compares the full transcript to [receipt.txt](receipt.txt). It retains the build and log in the printed scratch directory. Only `propext`, `Classical.choice` and `Quot.sound` occur. Kernel replay uses Lean's own kernel. No Mathlib, external datasets or numerical tolerances enter the proof.

[Probe.lean](Probe.lean) emits both prices for 4,372 cases. [enumerate_fits.py](enumerate_fits.py) independently enumerates disjoint pair masks, checks the singleton tie rule, and evaluates the selected network and grid comparator on every input. All prices matched. Uniform and maximum-endpoint prices each saved cost in 686 of 1,093 cases. Free even sites and sum prices each tied grid-only in all 1,093. These are counts over a finite grid. No sampling distribution is assumed.

**Failure outside the premise.** With grid price 3 and gap price 1, two gap units produce jumps `(1, 0, -1)` by cancellation. They pay 2 against the partition price of 6. The search covers 325 multisets of up to two units, with gaps starting at sites 0, 1 or 2. It requires a witness with both jumps of each unit visible. The universal converse in `sharp` is a separate strengthening of the registered test.

To build the paper with Tectonic 0.17.0 and a scratch cache, run

```sh
out=$(mktemp -d "${TMPDIR:?}/relu-paper.XXXXXXXX")
SOURCE_DATE_EPOCH=1798416000 tectonic --keep-logs --outdir "$out" paper.tex
```
