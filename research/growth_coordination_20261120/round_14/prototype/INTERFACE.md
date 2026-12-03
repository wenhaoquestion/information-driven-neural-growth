# Issuing a mutable forecast

`edit_head.EditHead(width, mode, delay, warm_blocks, *, allowed_pairs=None)` uses consecutive block IDs beginning at zero. The shared modes are `base`, `warm_anchor`, `warm_two`, `immediate`, `mixture`, `mutable_one`, `protected_two` and `mutable_two`. The caller issues an interior-probability vector q and a matrix of signed features. The original labels may contain missing values. At global issue t, deliver t−delay's labels before issuing the new block. After the final issue, deliver each outstanding block in order with `terminal=True`. Every warm forecast uses its originally supplied q.

```python
from edit_head import EditHead

head = EditHead(width, "mutable_two", delay, warm_blocks, allowed_pairs=pairs)
for t, (q, signs, _) in enumerate(blocks):
    if t >= delay:
        head.release(t-delay, blocks[t-delay][2])
    panel = head.issue(t, q, signs)
    forecasts[t] = panel.probabilities
for origin in range(max(0, len(blocks)-delay), len(blocks)):
    head.release(origin, blocks[origin][2], terminal=True)
```

The original full ID catalog begins with 0 (empty). Each successive feature pair has offsets −1, −0.5, +0.5, +1 in that order. A discrete served state is its sorted tuple of nonempty full IDs, including the empty tuple for a base-only predictor. A replacement may change an occupied pair's signed coefficient. Distinct observed aliases retain separate full IDs.

The original exponentially weighted scores select A at the warm cut. Each eligible deployed decision uses only the last four released blocks, including empty blocks. Historical losses are summed over valid rows using their originally issued q and features. Alternatives are unique canonical states at one edit from the incumbent, plus the incumbent. Rank by loss rounded to 10 decimals, then cardinality and full IDs. A tie in rounded loss leaves the incumbent in service. A gated arm opens a prospective review only on strict historical improvement and may install only at the trial issue's first release, before the next actual issue. The immediate arm may take one strictly improving edit before issuing the current block.

The independent exhaustive `boundary.json` example gives all inputs, warm EW scores, the first search neighborhood with losses, the later search windows, pending reviews, installed states and all issued and shadow forecasts. The two clocks deliver different warm anchors. With delay two, A is ID 4, search uses blocks [2, 3, 4, 5] at issue 7, and warm block 6 is outstanding. With delay one, A is ID 9 and the first window is [3, 4, 5, 6]. Block 4 is empty under both clocks. [Exhaustive fixture](boundary.json) · [Reference calculation](boundary.py) · [Full field reference](API.md)
