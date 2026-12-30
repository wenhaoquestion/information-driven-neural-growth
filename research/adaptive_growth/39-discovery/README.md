# One shortcut beats rewiring. Three recover full access.

[Four-page proof and examples](shortcuts.pdf) · [LaTeX](shortcuts.tex) · [Protocol](PROTOCOL.md) · [Issue #39](https://github.com/wenhaoquestion/information-driven-neural-growth/issues/39)

Under the two-hop deadline from [the released six-site study](../24-discovery/README.md),
the cheapest editable permutation costs **2355/448** over four requests.
Install the directed cycle 0 → 1 → 2 → 3 → 4 → 5 → 0 before calibration.
One additional wire **1 → 4** lets site 4 see signals from 0 and 1 and
site 5 see the signal from 1. The fixed learner can now beat the edit,
although six relevant source and receiver pairs remain inaccessible.

| Spares | Add to the previous row | Minimum bill before spare fees | Optimal labeled designs | Largest fee per spare that still matches or beats editing |
| ---: | --- | ---: | ---: | ---: |
| 0 | Base cycle | 1293/224 | 2 | Cannot match |
| 1 | 1 → 4 | 519/112 | 6 | 279/448 |
| 2 | 3 → 0 | 783/224 | 6 | 789/896 |
| 3 | 5 → 2 | 33/14 | 2 | 433/448 |

The three-wire union is necessary to reach the full-input bill within this
class. Even with all inputs, the latent regime is uncertain. At a common
nonnegative price per spare the best fixed model buys the maximum allowed
below 255/224 and zero above. All permitted counts tie at that price.
If fewer spares win ties, choose zero there. With all three available the
editable model beats the best fixed model strictly above 433/448.

Each spare adds its own outgoing and incoming ports. The fixed designer can
choose any base permutation, any distinct spare arcs with shared endpoints
allowed, and any local functions or messages using the same log. All
computation, layout search and message contents are free for both sides.
The benchmark is the original editable permutation without permanent spares.
No inference is made for arbitrary graphs lacking a permutation backbone,
hybrid designs with both edits and spares, paid bandwidth, or real training.
All cases are synthetic. The result concerns the value of physical access.

## Reproduce

From this directory use Python 3.12.3 with the standard library. No datasets,
network or environment variables are required for the checks. The shortest
check is `python3 score.py`. It verifies the [seal](seal.json), scores the
committed predictions and reports exact bills. Rebuild the entire result in
a fresh directory to check the search too.

```sh
set -eu
out=$(mktemp -d)
cp PROTOCOL.md search.py predict.py score.py delivery.py shortcuts.tex "$out/"
python3 "$out/search.py" > "$out/layouts.json"
cmp layouts.json "$out/layouts.json"
python3 "$out/predict.py" "$out/issue"
for file in predictions.i8 seal.json; do
  cmp "$file" "$out/issue/$file"
  cp "$out/issue/$file" "$out/"
done
python3 "$out/score.py" > "$out/scores.json"
cmp scores.json "$out/scores.json"
python3 "$out/delivery.py" > "$out/delivery.tex"
cmp delivery.tex "$out/delivery.tex"
(cd "$out" && SOURCE_DATE_EPOCH=1798588800 tectonic shortcuts.tex)
```

Only the last step requires Tectonic (tested with 0.17.0 and its TeX bundle).
The epoch fixes PDF metadata to the research date.

## Audit trail

1. [Freeze](https://github.com/wenhaoquestion/information-driven-neural-growth/commit/4c4db003898fc9402d94e14421fff32e200d3394)
   the thresholds, law, costs and tie rules. The two endpoint bills
   were known before the search.
2. [Search](search.py) all 3,258,720 labeled base and spare combinations.
   [Layouts](layouts.json) includes the first lexicographic witness, every tied
   winner and a census per exact budget. Each census entry is
   `[missing common pairs, missing private pairs, count]`. Loops are
   included. A repeated spare in a walk of length two can only be a loop
   and contributes no nonself pair. Off-cycle placements never improved
   on the subsets of the union.
3. [Forward labeled signals](predict.py) for two rounds for all 16 minimizing
   designs and the edit controller. The [pre-score checkpoint](https://github.com/wenhaoquestion/information-driven-neural-growth/commit/533fe33ba7e2394c3e719f3a9d5a219bf28d0d19)
   contains all 52,224 predictions. Each byte of `predictions.i8` is a signed
   integer divided by 56. The seal fixes order, offsets and input hashes.
4. [Score](score.py) the panel by direct squared errors, using the two
   cyclic orders to construct targets. All eight logs, two states and
   64 input vectors give 1,024 weighted cases per design. Every
   [total](scores.json) matched the analytic objective. No skipped checks.
   A separate public arithmetic replication agreed on the released
   posterior table and editable benchmark. Local arithmetic is decisive.

The proposed contribution is the exact fixed-budget optimum and the proof
that composing two spares cannot improve it. Theorem 1 extends the proof for
up to two spares to any number of two-site blocks at least three with a
symmetric posterior. Only the six-site case was enumerated. For comparison,
[SpiderDAN, §2](https://arxiv.org/pdf/2411.11426#page=2) adds a matching to
a supplied infrastructure for demand-weighted mean distance.
[Directed Buy-at-Bulk Spanners, Definition 1.2](https://arxiv.org/pdf/2404.05172#page=3)
imposes a distance requirement on every demand. Here prediction loss sets
the price of an unmet pair. No priority claim.

For independent checking, try to achieve 19 useful pairs with two spares.
If the extra pair uses both spares, check what happens to delivery of the
three common pairs. Recompute the one-spare bill from the six missing
private pairs, then repeat the panel check without using the census.
