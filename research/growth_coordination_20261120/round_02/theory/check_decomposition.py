"""One run with two deployment leaves and a nested promotion. Print cumulative nats."""
import copy
import json
from itertools import product

from check_mixtures import CalibratedGrowth, Offset, ReversibleGrowth, loss, sum_loss, weighted_p


def run():
    source = CalibratedGrowth(3, cap=5)
    first = [Offset(), Offset()]
    second = [[Offset(), Offset()] for _ in range(2)]
    third = [Offset(), Offset()]
    # Per deployment leaf, track stop (F), keep the first new split (M),
    # and follow the complete hard path (H). M and H coincide on the right.
    losses = [[0.] * 3 for _ in range(2)]
    left_prior = [0.5, 0.25, 0.25]
    endpoint_prior = [0.5, 0.5]
    local = leafwise = global_mix = 0.
    max_error = 0.
    for t in range(1, 1057):
        i = t - 1
        x, z, w = bits = (i % 2, i // 2 % 2, i // 4 % 2)
        y = x if t <= 32 else z
        if t > 192:
            if x == 1:
                y = 1
            elif z == 0:
                y = w
        if t <= 32:
            _, node = source.forecast(0.5, bits)
            source.update(0.5, bits, y, node)
        else:
            if t == 33:
                model = ReversibleGrowth.at_deployment(source)
                hard, frozen = copy.deepcopy(source), copy.deepcopy(source)
                frozen.cap = 2
            # Independent expert bank. Cutoffs are verified against production below.
            f = first[x].predict(0.5)
            m = second[x][z].predict(0.5) if t > (95, 96)[x] else f
            h = third[w].predict(0.5) if x == z == 0 and t > 325 else m
            served, visit = model.forecast(0.5, bits)
            pf, nf = frozen.forecast(0.5, bits)
            ph, nh = hard.forecast(0.5, bits)
            # Score all three served probabilities before training on this label.
            left, right = losses
            pg = weighted_p([pf, ph], [left[0] + right[0], left[2] + right[2]])
            pl = weighted_p([pf, ph], [losses[x][0], losses[x][2]])
            local += loss(served, y)
            leafwise += loss(pl, y)
            global_mix += loss(pg, y)
            for j, p in enumerate((f, m, h)):
                losses[x][j] += loss(p, y)
            # Enumerate six joint fixed prunings with their live-tree prior.
            policies = list(product(range(3), [0, 2]))
            expanded_local = sum_loss([left[a] + right[b] for a, b in policies],
                                      [left_prior[a] / 2 for a, b in policies])
            collapsed = [sum_loss([row[0], row[2]], endpoint_prior) for row in losses]
            global_identity = sum_loss([left[0] + right[0], left[2] + right[2]], endpoint_prior)
            left_nested = sum_loss(left, left_prior) - collapsed[0]
            dependence = sum(collapsed) - global_identity
            errors = [pf - f, ph - h, local - expanded_local, leafwise - sum(collapsed),
                      global_mix - global_identity, (local - leafwise) - left_nested,
                      (leafwise - global_mix) - dependence,
                      (local - global_mix) - (left_nested + dependence)]
            max_error = max(max_error, *map(abs, errors))
            assert max_error < 1e-9
            hard.update(0.5, bits, y, nh)
            frozen.update(0.5, bits, y, nf)
            model.update(0.5, bits, y, visit)
        first[x].update(0.5, y)
        if t > 32:
            second[x][z].update(0.5, y)
        if x == z == 0 and t > 95:
            third[w].update(0.5, y)
    events = [(e["sample"], e["feature"]) for e in hard.events]
    assert events == [(32, 0), (95, 1), (96, 1), (325, 2)]
    assert hard.events == model.hard.events and set(model.gates) == {1, 2, 3}
    return {"deployment_after_row": 32, "scored_visits": t - 32,
            "events_as_absolute_row_and_feature": events,
            "deployment_leaf_stop_middle_hard_losses": losses,
            "local_loss": local, "leafwise_endpoint_mixture_loss": leafwise,
            "global_endpoint_mixture_loss": global_mix, "local_minus_leafwise": local - leafwise,
            "leafwise_minus_global": leafwise - global_mix, "local_minus_global": local - global_mix,
            "largest_prefix_error": max_error}


if __name__ == "__main__":
    print(json.dumps(run(), indent=2, allow_nan=False))
