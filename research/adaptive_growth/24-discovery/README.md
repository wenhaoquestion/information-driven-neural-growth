# The price of changing a recurrent communication graph

[Research note](note.pdf) · [Source](note.tex) · [Protocol](PROTOCOL.md) · [Exact enumeration](check.py) · [Results](results.json) · [Issue #24](https://github.com/wenhaoquestion/information-driven-neural-growth/issues/24)

**A change in physical access can pay even with free retraining.** Consider
a processor with one incoming and one outgoing wire. After calibration
it can change every message, memory update and readout. It still cannot
use a fresh sign that needs three steps to arrive when the deadline is two.
Theorem 1 solves the joint choice of initial graph and paid replacement for
a family of such tasks. It permits all permutation graphs, including short
cycles and designs that mix the two candidate orders.

In the six-site example, three noisy readings cost 3/16. Two positive
readings favor the other wiring but the benefit falls short of the edit
charge. Three positives trigger replacement of three connections.
The change makes nine useful source and destination pairs reachable.

| Design | Expected total bill for 24 predictions |
| --- | ---: |
| Best fixed permutation with adaptive messages | 1293/224 |
| Best editable permutation, 2 per replacement | 2355/448 |
| Fixed union with three spare wires at price u each | 33/14 + 3u |

The saving is **33/64** against the fixed permutation. The fixed union wins
below **433/448** per spare wire for the horizon. It has more physical ports.
Both one-port designs still choose three measurements when each can buy
zero to three before calibration. This is a finite model of communication
with specified costs. No hardware performance or neural training result
is inferred. The proof depends on a physical permutation, a hop deadline
and fresh independent inputs. A free bus or preinstalled routing fabric
changes the question.

## Reproduction

From this directory use Python 3.12.3 with its standard library. There are
no input files for the mathematical check. The plot reads the saved JSON.
Use a separate output directory so the receipts remain untouched.

```sh
set -eu
out=$(mktemp -d)
python3 check.py > "$out/results.json"
cmp results.json "$out/results.json"
head -n 54 "$out/results.json"
python3 plot.py > "$out/curve.tex"
cmp curve.tex "$out/curve.tex"
cp note.tex "$out/"
(cd "$out" && SOURCE_DATE_EPOCH=1798416000 tectonic note.tex)
```

Only the last line needs Tectonic (tested on 0.17.0 with its TeX bundle).
The epoch fixes PDF metadata to the note date. Plot positions alone are
rounded. The JSON represents rational quantities as strings or integers.
Each case includes a spare-link price giving equality. The last array
reports minima over fixed measurement counts, as pairs of cost and count.

The census checks all 518,400 ordered pairs of six-site layouts, then
retains the fewest edits for each reachable count signature and start.
All 84 settings matched the predicted optimal costs exactly, with 25
strict improvements and 59 ties. A free permanent union beat the editable
model in 81 settings and tied in three. No checks were skipped. The
full-distribution example with an asymmetric prior is an analytic extension
beyond the frozen checks.

## Independent check and prior work

A quick challenge is to reconstruct the positive-reading counts in
Section 5. With all three positive, the posterior is 27/28, the event
has probability 7/32, and the paid improvement is three times 39/14
minus the six-unit bill. Multiply by 7/32. For the general proof, check
the walk count in (2), the placement of the initial minimum outside the
log average, and whether a mixed initial layout could gain more option
value than either cycle. The exchange argument on pages 3–4 addresses
this last competitor.

The closest linear result is the node-variant least-squares solution of
[Segarra, Marques and Ribeiro, Proposition 5](https://arxiv.org/pdf/1510.03947#page=8).
The closest work on charging edits is
[Bienkowski et al., cost model and Theorem 2.4](https://eprints.cs.univie.ac.at/6460/1/44-perf20bmatch.pdf#page=2).
The search also covered graph shifts, demand-aware topology design and
GNN rewiring. See Section 6 for the primary comparisons. The proposed
contribution is exact attainment of the communication and cost bounds
together in this family. No priority claim. The earlier work on
[scalar partitions](https://github.com/wenhaoquestion/information-driven-neural-growth/pull/18)
and [gate selection](https://github.com/wenhaoquestion/information-driven-neural-growth/pull/21)
has different constraints. Here the fixed policy can adapt all local
weights and functions, while a physical change affects which independent
inputs reach downstream sites in time.
