"""Exercise the empty-anchor equivalence and a harmful protected anchor through the native heads."""

from itertools import product
from pathlib import Path
import sys

import numpy as np

sys.path.insert(0, str(Path(__file__).resolve().parents[1]/"prototype"))
from anchor_head import AnchorHead


def run(lag, empty):
    warm, scored = 24, 80
    z = np.array(list(product((-1, 1), repeat=6)), dtype=np.int8)
    q = np.full(len(z), .5)
    parent = z[:, 1]*z[:, 2]
    # Each product of two signs is fair given this three-way sign on the full cube.
    neutral_label = (z[:, :3].prod(axis=1) == 1).astype(int)
    rows = []
    for t in range(warm+scored):
        b = t-warm
        if empty and (b < 0 or 18 <= b < 36):
            y = neutral_label.copy()
        elif b < 36:
            y = (parent == 1).astype(int)
        else:
            y = (parent == -1).astype(int)
        if empty and b in (4, 21, 38):
            y[:] = -1
        rows.append(y)

    protected, single = [AnchorHead(6, name, lag, warm) for name in ("protected", "single")]
    decisions = []
    losses = []
    served = []

    def release(t, terminal=False):
        g, r = [model.release(t, rows[t], terminal=terminal)["review"] for model in (protected, single)]
        if empty:
            assert g == r
        if r is not None and r["installed"]:
            decisions.append((t, r["incumbent_id"], r["nominee_id"]))
        if not empty:
            assert g is None

    for t, y in enumerate(rows):
        if t >= lag:
            release(t-lag)
        g, r = [model.issue(t, q, z) for model in (protected, single)]
        if t < warm:
            continue
        served.append((g.served_ids, r.served_ids))
        assert g.anchor_id == r.anchor_id
        valid = y >= 0
        def nll(p):
            return -np.where(y[valid], np.log(p[valid]), np.log1p(-p[valid])).sum()
        losses.append(nll(g.probabilities)-nll(r.probabilities))
        if empty:
            assert g.anchor_id == 0 and (g.served_ids, g.nominee_id) == (r.served_ids, r.nominee_id)
            assert g.pending_review_block == r.pending_review_block
            np.testing.assert_array_equal(g.probabilities, r.probabilities)
            if r.nominee_id is None:
                assert g.shadow_probabilities is None
            else:
                np.testing.assert_array_equal(g.shadow_probabilities, r.shadow_probabilities)
            np.testing.assert_array_equal(protected.residual_scores, single.original_scores)
        else:
            assert protected.entries[g.anchor_id] == (1, 2, 1.)
            assert g.residual_id == 0 and g.nominee_id is None
    for t in range(len(rows)-lag, len(rows)):
        release(t, terminal=True)
    reread = protected.accounting()["cut_work"]["archive_reread_rows"]
    assert reread == len(z)*(warm-lag+1)
    assert single.accounting()["cut_work"]["archive_reread_rows"] == 0

    if empty:
        assert not any(losses)
        assert any(old == 0 and new != 0 for _, old, new in decisions)
        assert any(old != 0 and new != 0 for _, old, new in decisions)
        print(f"L={lag}, empty anchor: identical scores, forecasts, reviews and losses; "
              f"{len(decisions)} installations; {reread} additional rows reread by growth.")
    else:
        reverse_id = protected.entries.index((1, 2, -1.))
        first = next(b for b, (_, ids) in enumerate(served) if ids == (reverse_id,))
        assert all(ids == (reverse_id,) for _, ids in served[first:])
        np.testing.assert_allclose(losses[first:], len(z), atol=2e-13, rtol=0.)
        assert sum(losses) > 0
        print(f"L={lag}, destructive reversal: repair first served the reversed pair {first-36} blocks "
              f"after the change; protected-minus-repair total {sum(losses):.6f} nats.")


if __name__ == "__main__":
    for lag in (1, 2):
        for empty in (True, False):
            run(lag, empty)
