"""Check frozen panel loss bounds and a counterfactual delayed update rule."""

import calendar
import math
from random import Random


def logsumexp(values):
    high = max(values)
    return high + math.log(math.fsum(math.exp(value - high) for value in values))


def score_panel(rows, log_weights, scale):
    """Each row gives the issued probability of its realized label per expert."""
    assert 0 < len(rows) <= scale
    experts = range(len(log_weights))
    component_losses = [-math.fsum(math.log(row[i]) for row in rows) for i in experts]
    mixture_loss = -math.fsum(
        logsumexp([weight + math.log(prob) for weight, prob in zip(log_weights, row)])
        for row in rows
    )
    unnormalized = [w - loss / scale for w, loss in zip(log_weights, component_losses)]
    log_normalizer = logsumexp(unnormalized)
    holder_bound = -scale * log_normalizer
    assert mixture_loss <= holder_bound + 1e-10
    posterior = [value - log_normalizer for value in unnormalized]
    return mixture_loss, component_losses, holder_bound, posterior


def check_chains(lengths, chains):
    rng = Random(31459)
    panels = []
    for length in lengths:
        rows = []
        for _ in range(length):
            p = [rng.uniform(.1, .9), rng.uniform(.1, .9)]
            rows.append(p if rng.getrandbits(1) else [1 - value for value in p])
        panels.append(rows)
    initial = [-math.log(2)] * 2
    assert sorted(index for chain in chains for index in chain) == list(range(len(lengths)))
    incurred = 0.0
    total_comparators = [0.0, 0.0]
    allowance = 0.0
    for chain in chains:
        scale = max(lengths[index] for index in chain)
        weights = initial.copy()
        chain_bound = 0.0
        chain_losses = [0.0, 0.0]
        for index in chain:
            loss, components, bound, weights = score_panel(panels[index], weights, scale)
            incurred += loss
            chain_bound += bound
            for i, value in enumerate(components):
                total_comparators[i] += value
                chain_losses[i] += value
        telescoped = -scale * logsumexp(
            [w - loss / scale for w, loss in zip(initial, chain_losses)]
        )
        assert math.isclose(chain_bound, telescoped, rel_tol=0, abs_tol=1e-9)
        allowance += scale * math.log(2)
    assert incurred <= min(total_comparators) + allowance + 1e-9
    return allowance


def check_ordinary_updates(m, pairs):
    # Update by the full issued likelihood after each panel. Score each row at
    # the unchanged issue-time weight. The odds return to one after each pair.
    weights = [-math.log(2)] * 2
    total = 0.0
    for _ in range(pairs):
        for observed in ([.75, .25], [.25, .75]):
            total -= m * logsumexp([w + math.log(q) for w, q in zip(weights, observed)])
            logs = [w + m * math.log(q) for w, q in zip(weights, observed)]
            weights = [value - logsumexp(logs) for value in logs]
    reference = -pairs * m * math.log(.75 * .25)
    excess_per_pair = m * math.log(1.5 * (1 + 3**m) / (3 + 3**m))
    assert math.isclose(total - reference, pairs * excess_per_pair, abs_tol=1e-9)
    assert excess_per_pair > 0
    return excess_per_pair


if __name__ == "__main__":
    uniform = [-math.log(2)] * 2
    example = [[.75, .25]] * 8
    loss, _, bound, _ = score_panel(example, uniform, len(example))
    assert abs(loss - bound) < 1e-12
    print(f"Repeated-row Holder equality, m=8: {loss:.9f} nats")
    print(f"Ordinary update, m=8, excess per panel pair: {check_ordinary_updates(8, 30):.9f}")
    months = [(2026, 12), (2027, 1), (2027, 2)]
    lengths = [24 * calendar.monthrange(year, month)[1] for year, month in months]
    assert lengths == [744, 744, 672]  # New York has no offset transition in these months.
    for name, chains in (("December available to February", [[0, 2], [1]]),
                         ("December unavailable to February", [[0], [1], [2]])):
        print(f"{name}: {check_chains(lengths, chains):.6f} nats")
