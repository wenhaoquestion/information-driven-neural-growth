"""Decompose binary score gains with the two orders of aggregate-risk adjustment."""
import json
from pathlib import Path

import numpy as np


def logit(probability):
    p = np.asarray(probability, dtype=float)
    if p.ndim != 1 or not len(p) or not np.all((p > 0) & (p < 1)):
        raise ValueError("A nonempty panel of strictly interior probabilities is required")
    return np.log(p) - np.log1p(-p)


def sigmoid(z):
    return np.exp(-np.logaddexp(0., -z))


def match(z, target, original_sum):
    if target == original_sum:
        return z.copy(), 0.
    mean = target / len(z)
    center = np.log(mean) - np.log1p(-mean)
    low, high = center - np.max(z), center - np.min(z)
    for _ in range(64):
        mid = (low + high) / 2
        if sigmoid(z + mid).sum() < target:
            low = mid
        else:
            high = mid
    shift = (low + high) / 2
    assert abs(sigmoid(z + shift).sum() - target) <= 1e-12 * len(z)
    return z + shift, float(shift)


def hybrids(tree, comparator):
    z_p, z_q = logit(tree), logit(comparator)
    if len(z_p) != len(z_q):
        raise ValueError("Compare the same intended hours")
    p_mass, q_mass = np.sum(tree), np.sum(comparator)
    z_q_star, shift_q = match(z_q, p_mass, q_mass)
    z_p_star, shift_p = match(z_p, q_mass, p_mass)
    return (z_p, z_q, z_q_star, z_p_star), dict(
        tree_mass=float(p_mass), comparator_mass=float(q_mass),
        comparator_shift=shift_q, tree_shift=shift_p,
        max_mass_error=float(max(abs(sigmoid(z_q_star).sum()-p_mass),abs(sigmoid(z_p_star).sum()-q_mass))))


def score(hybrid_logits, y, selected):
    y = np.asarray(y, dtype=float)[selected]
    if not np.all((y >= 0) & (y <= 1)):
        raise ValueError("A scored row needs a binary label or generating probability")
    def loss(z):
        z = z[selected]
        return float((y * np.logaddexp(0., -z) + (1-y) * np.logaddexp(0., z)).sum())
    p,q,q_star,p_star = map(loss,hybrid_logits)
    gain = q-p
    total_first, total_last = q-q_star,p_star-p
    total = (total_first+total_last)/2
    return dict(n=len(y), gain=gain, total_first=total_first, total_last=total_last,
                change_in_total=total, differences_across_hours=gain-total)


def fixture():
    cases = 0
    for q in ([.03,.12,.72,.88], [1e-12,1e-6,.99,1-1e-10], [.36]*4):
        q = np.asarray(q)
        y = np.array([0.,1.,0.,1.])
        for p in (q.copy(), q[::-1], sigmoid(logit(q)+.8), np.array([.12,.58,.90,.26])):
            h, m = hybrids(p,q)
            for subset in (np.ones(4,dtype=bool), np.array([True,False,True,False]),np.zeros(4,dtype=bool)):
                for targets in (y, np.array([.2,.4,.9,.8])):
                    r = score(h, targets, subset)
                    assert abs(r["gain"]-r["change_in_total"]-r["differences_across_hours"]) < 1e-12
                    if abs(p.sum()-q.sum()) < 1e-14:
                        assert abs(r["change_in_total"]) < 1e-11
                    if np.ptp(logit(p)-logit(q)) < 1e-10:
                        assert abs(r["differences_across_hours"]) < 1e-9
                    b = m["comparator_shift"]
                    if subset.any() and abs(b)>1e-6:
                        c = (np.logaddexp(0.,h[2][subset])-np.logaddexp(0.,h[1][subset])).mean()/b
                        assert min(q[subset].mean(),sigmoid(h[2][subset]).mean())-1e-9 <= c <= max(
                            q[subset].mean(),sigmoid(h[2][subset]).mean())+1e-9
                        assert abs(r["total_first"]-subset.sum()*b*(targets[subset].mean()-c)) < 1e-10
                    cases += 1
    return {"forecast_target_subset_cases":cases}


if __name__ == "__main__":
    result = fixture()
    Path(__file__).with_name("prevalence_fixture.json").write_text(json.dumps(result,indent=2)+"\n")
    print(result)
