"""Use every one-step candidate on the warmed partition with fixed model size."""
import math
from dataclasses import dataclass

import numpy as np


@dataclass
class Bank:
    incumbent: np.ndarray
    sides: np.ndarray
    log_odds: np.ndarray


class FixedBank:
    def __init__(self, trained_tree):
        self.routers = {}
        self.banks = {}
        self.features = np.arange(trained_tree.j)
        self.offsets = np.arange(-2., 3.)
        for i, node in enumerate(trained_tree.nodes):
            if isinstance(node, tuple):
                self.routers[i] = node
            else:
                prior = np.full(1 + trained_tree.j, -math.log(2 * trained_tree.j))
                prior[0] = -math.log(2)
                self.banks[i] = Bank(node.weights.copy(), node.searches.copy(), prior)
        self.numeric_bytes = sum(a.nbytes for bank in self.banks.values()
                                 for a in (bank.incumbent, bank.sides, bank.log_odds))

    def forecast(self, base, bits):
        node = 0
        while node in self.routers:
            feature, left = self.routers[node]
            node = left + int(bits[feature])
        bank = self.banks[node]
        side = np.asarray(bits, dtype=int)
        active = np.vstack((bank.incumbent, bank.sides[self.features, side]))
        posterior = np.exp(active - active.max(axis=1, keepdims=True))
        shifted = 1 / (1 + ((1 - base) / base) * np.exp(-self.offsets))
        components = (posterior @ shifted) / posterior.sum(axis=1)
        model_prob = np.exp(bank.log_odds - bank.log_odds.max())
        return float(model_prob @ components / model_prob.sum()), (node, side, components)

    def update(self, base, y, ticket):
        node, side, components = ticket
        bank = self.banks[node]
        bank.log_odds += np.log(components) if y else np.log1p(-components)
        increment = y * self.offsets - np.log1p(base * np.expm1(self.offsets))
        bank.incumbent += increment
        bank.sides[self.features, side] += increment


def check():
    import sys
    from pathlib import Path
    shared = Path(__file__).resolve().parents[3] / "continuation_20261120/application/shared_offset"
    sys.path.insert(0, str(shared))
    from branch import CalibratedGrowth
    warm = CalibratedGrowth(2)
    for i in range(288):
        bits = (i % 2, i // 2 % 2)
        _, node = warm.forecast(.5, bits)
        warm.update(.5, bits, bits[0] if i < 32 else i // 4 % 2, node)
    m = FixedBank(warm)
    # At each route, enumerate one shared-offset and two independent-offset
    # states explicitly (5 states for common, 25 for each candidate).
    def normalize(logw):
        w = np.exp(logw - logw.max())
        return w / w.sum()
    tables = {}
    for i, b in m.banks.items():
        tables[i] = [normalize(b.incumbent) * .5] + [
            np.outer(normalize(pair[0]), normalize(pair[1])) * .25 for pair in b.sides]
    loss_sum = 0.
    rng = np.random.default_rng(23121)
    for _ in range(360):
        base = float(rng.uniform(.05, .95))
        bits = rng.integers(0, 2, size=2)
        p, ticket = m.forecast(base, bits)
        y = int(rng.integers(2))
        route, _, _ = ticket
        pred = 1 / (1 + np.exp(-m.offsets) * (1 - base) / base)
        likelihood = pred if y else 1 - pred
        tables[route][0] *= likelihood
        for j, b in enumerate(bits):
            tables[route][j + 1] *= likelihood[None, :] if b else likelihood[:, None]
        loss_sum -= math.log(p if y else 1 - p)
        marginal_loss = -sum(math.log(sum(v.sum() for v in t)) for t in tables.values())
        assert abs(loss_sum - marginal_loss) < 1e-10
        m.update(base, y, ticket)
    print("360 prefix likelihoods matched a direct enumeration on two warmed routes.")


if __name__ == "__main__":
    check()
