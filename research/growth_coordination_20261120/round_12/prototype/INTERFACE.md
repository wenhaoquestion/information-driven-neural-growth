# Release and issue integration

The shared engine is `panel_head.PanelHead(width, mode, delay, warm_blocks, *, allowed_pairs=None)`. Create one native instance per policy per clock. The modes are `base`, `warm_fixed`, `immediate`, `bank`, `permanent` and `replaceable`. Supply a lexicographically ordered list of distinct `(i,j)` pairs using zero-based feature indices. The synthetic default is the whole independent cube's pair dictionary. Entry 0 is empty. Each successive pair contributes the four offsets in order −1, −0.5, +0.5 and +1. Calendar entries with matching realized products retain their own IDs.

Block IDs start at zero, including warm blocks. For issue block t, first release original block t−delay if t≥delay. The public caller updates its common calendar counts from this same due release before constructing q for issue t. Pass only known base probabilities and a case-by-feature signed matrix to the prediction call. Never give it outcomes or the later assessment of validity.

```python
head = PanelHead(width, mode, delay, warm_blocks, allowed_pairs=pairs)
for t in range(warm_blocks + scored_blocks):
    if t >= delay:
        release = head.release(t - delay, labels_for_due_block(t - delay))
    q, z = inputs_known_at_issue(t)
    panel = head.issue(t, q, z)
```

The first scored block is t=warm_blocks. The warm winner is fixed once, from all and only the releases received before that issue. Under delay two the last warm block still awaits release then. The first release of a challenged block compares its originally issued incumbent and challenger forecasts on the same valid rows. A qualifying installation can serve on the issue immediately following that release. A second review can open on the same issue only after closing the old one and updating the historical scores.

To settle issued panels beyond the horizon, call `release(original_block_id, labels, terminal=True)` in original issue order. Terminal settlement can score a review and record its outcome. It cannot install a correction into an issued panel. The numerical API specifies the exact event and accounting fields. [Round brief](../BRIEF.md)
