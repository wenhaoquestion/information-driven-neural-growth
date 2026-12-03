# Shared split-review interface

Use `GateHead(width, "guarded", delay, warm_blocks)` for the parent-tested candidate and `"unguarded"` for the matched reference. Both can fall back to the exact frozen parent. The existing direct-A and auxiliary joint calendars supply original m and q. The head returns an issued A probability and joint forecast for each intended hour. The caller stores assessor-only labels separately from actual first releases. [All policy names and fields](API.md)

```python
from gate_head import GateHead

head = GateHead(width, mode, delay, warm_blocks)
for t, (q, m, features) in enumerate(issues):
    if t >= delay:
        origin = t - delay
        save_settlement(head.release(origin, signed_readings[origin]))
    save_original(head.issue(t, q, features, m=m))
for origin in range(max(0, len(issues) - delay), len(issues)):
    save_settlement(head.release(origin, signed_readings[origin], terminal=True))
```

On each split issue archive the incumbent, the nominated split and the counterfactual parent fitted to the same historical rows. Accumulate all three losses on the same consumed first releases. Retain the four matched decisions from the closure, the installed role, and the first effective issue if one exists. A choice to retain I can still produce a matched next-issue evaluation. A terminal qualification cannot serve. The release-only boundary and the first panel actually served are distinct records. [Boundary examples](FIXTURE.md) · [Controlled study design](PROTOCOL.md)
