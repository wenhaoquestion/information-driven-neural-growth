"""Online Bernoulli calibration with a finite menu of log-odds offsets."""
import math
from dataclasses import dataclass

import numpy as np


OFFSETS = np.arange(-2, 3, dtype=float)
ODDS_RATIO = np.exp(OFFSETS)
CHANGE = np.expm1(OFFSETS)
LOG_FIVE = math.log(len(OFFSETS))


def posterior(log_weights):
    weights = np.exp(log_weights - np.max(log_weights))
    return weights / weights.sum()


def mixture_forecast(base, log_weights):
    shifted = base * ODDS_RATIO / (1.0 + base * CHANGE)
    return float(posterior(log_weights) @ shifted)


def log_ratios(base, y):
    """Single-event log LR of each odds shift against its predictable input."""
    return y * OFFSETS - np.log1p(base * CHANGE)


@dataclass
class Visit:
    bits: np.ndarray
    leaf: int
    prediction: float
    edge_inputs: list


class Node:
    def __init__(self, depth, feature_count, incoming):
        self.depth = depth
        self.incoming = incoming
        self.feature = None
        self.children = None
        self.counts = np.zeros((feature_count, 2), dtype=int)
        self.shadows = np.zeros((feature_count, 2, len(OFFSETS)))


class ResidualTree:
    def __init__(self, features, alpha=0.05, min_branch=16, max_leaves=32):
        self.features = features
        self.indices = np.arange(features)
        self.alpha = alpha
        self.min_branch = min_branch
        self.max_leaves = max_leaves
        self.nodes = [Node(0, features, None)]
        self.events = []
        self.seen = 0
        self.edge_updates = 0
        self.side_updates = 0

    @property
    def leaves(self):
        return (len(self.nodes) + 1) // 2

    def forecast(self, base, bits):
        bits = np.asarray(bits, dtype=int)
        node_id = 0
        path = []
        while self.nodes[node_id].feature is not None:
            parent = self.nodes[node_id]
            node_id = parent.children[bits[parent.feature]]
            path.append((node_id, base))
            base = mixture_forecast(base, self.nodes[node_id].incoming)
        return Visit(bits, node_id, base, path)

    def update(self, visit, y):
        self.seen += 1
        for node_id, base in visit.edge_inputs:
            self.nodes[node_id].incoming += log_ratios(base, y)
        self.edge_updates += len(visit.edge_inputs)
        if self.leaves == self.max_leaves:
            return

        node = self.nodes[visit.leaf]
        selected = (self.indices, visit.bits)
        node.counts[selected] += 1
        node.shadows[selected] += log_ratios(visit.prediction, y)
        self.side_updates += self.features
        eligible = (node.counts >= self.min_branch).all(axis=1)
        if not eligible.any():
            return
        # Each side has an independent uniform offset prior, hence two log(5) terms.
        scores = np.logaddexp.reduce(node.shadows, axis=2).sum(axis=1) - 2 * LOG_FIVE
        scores[~eligible] = -np.inf
        winner = int(scores.argmax())
        depth = node.depth
        threshold = math.log(self.features / self.alpha) + depth * math.log(2)
        threshold += math.log(depth + 1) + math.log(depth + 2)
        if scores[winner] < threshold:
            return
        first = len(self.nodes)
        node.feature = winner
        node.children = (first, first + 1)
        for side in range(2):
            self.nodes.append(Node(depth + 1, self.features, node.shadows[winner, side].copy()))
        self.events.append({
            "sample": self.seen, "node": visit.leaf, "depth": depth, "feature": winner,
            "children": list(node.children), "branch_n": node.counts[winner].tolist(),
            "log_evidence": float(scores[winner]), "log_threshold": threshold,
            "inherited_offset_posteriors":
                [posterior(self.nodes[k].incoming).tolist() for k in node.children],
        })
        node.counts = node.shadows = None
