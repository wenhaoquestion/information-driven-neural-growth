# Integration of protected and single-slot heads

`anchor_head.AnchorHead(width, mode, delay, warm_blocks, *, allowed_pairs=None)` uses Round 12's separate release and issue calls. Issue inputs are an ordered vector of interior base probabilities and a case-by-feature matrix of signed predicates. Labels and their validity are supplied only on the original block's release. Modes are `base`, `warm_anchor`, `warm_two`, `immediate`, `bank`, `single` and `protected`.

The original candidate catalog is empty first, then eligible feature pairs in lexicographic order, each with offsets −1, −0.5, +0.5 and +1. Choose A after the due release for the first scored issue. A nonempty A excludes all four magnitudes on that same unordered pair from the residual catalog. All retained B IDs keep the original catalog numbering. Distinct pairs with equal realized features keep their separate IDs. Score a residual challenger on the complete issued A+B forecast.

During the first scored issue, warm residual commissioning uses the fixed A and the original stored q, features and released valid outcomes for each arrived warm block in order. With delay two, the remaining warm block enters from its original q and signs only when it is released one issue later. An empty A leaves the original map intact. A terminal release can qualify a pending review without creating a later issue.

The independent `cut_fixture.json` records the original q and signs, binary or missing outcomes, original scores, A and legal IDs, residual scores and bank weights, first scored forecasts and the next release update. In this fixture A is full-catalog entry 5 with prompt release, and entry 12 with delayed release. The two clocks see precisely the same historical rows. [Independent cut fixture](cut_fixture.json) · [Generator](cut_fixture.py) · [Round brief](../BRIEF.md)

For a sequence of blocks indexed from zero, the caller owns the release clock. Each block supplies its original probability vector, signed feature matrix and eventual label vector. This example runs one protected head with a two-block delay.

```python
from anchor_head import AnchorHead

delay = 2
head = AnchorHead(12, "protected", delay, 24)
for t, (base, signs, _) in enumerate(blocks):
    if t >= delay:
        head.release(t - delay, blocks[t - delay][2])
    issue = head.issue(t, base, signs)
    forecasts[t] = issue.probabilities
    issued_terms[t] = issue.served_ids
for origin in range(max(0, len(blocks) - delay), len(blocks)):
    head.release(origin, blocks[origin][2], terminal=True)
```

Use `single` for one-slot repair. The scored bank has a full-ID probability vector available as `head.weights` and a mixture forecast on `issue.probabilities`. The commissioning receipt preserves A, its original scores, the legal residual IDs and the arrived and pending warm origins. The full panel fixture also covers an empty A, pair aliases, missing outcomes and qualified terminal reviews. [Field reference](API.md) · [Full-stream fixture](anchor_fixture.json)
