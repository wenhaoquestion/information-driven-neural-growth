# First-direction probability and partial-meter feedback

Use the same nine-mode implementation in the public and synthetic studies. The supplied auxiliary q has state order 00, 10, 01, 11. If the direct calendar estimates A-busy probability from more A readings than complete pairs, supply that estimate explicitly as m. A leaf changes the log odds of m and uses the original q only for B conditional on A. The primary score and the A-busy schedule read the issued `a_probabilities` directly. [Numerical contract](API.md)

```python
from a_head import ATreeHead

head = ATreeHead(width, "a_support", delay, warm_blocks)
for t, (original_joint, direct_a, features) in enumerate(panels):
    if t >= delay:
        origin = t - delay
        save_release(head.release(origin, signed_readings[origin]))
    issued = head.issue(t, original_joint, features, m=direct_a)
    save_issue(issued)
for origin in range(max(0, len(panels) - delay), len(panels)):
    save_release(head.release(origin, signed_readings[origin], terminal=True))
```

Represent a reported quiet A by zero and a missing A by −1 or NaN. Preserve any independently reported B in the same row. A B-only row carries zero A likelihood and can age the support history. The caller owns the calendar, timestamp and original forecast archive. At each issue the calendar must already include the due first release. Only valid, available A readings update the direct A calendar. Only available complete pairs update the auxiliary joint calendar. [Warm and scored information boundary](PROTOCOL.md) · [Original case contract](STUDY_API.md)
