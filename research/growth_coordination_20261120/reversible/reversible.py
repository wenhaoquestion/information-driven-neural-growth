"""Local log-loss gates around the original shared-offset split search."""

import copy
from dataclasses import dataclass
import math
from pathlib import Path
import sys

import numpy as np

SHARED_OFFSET = Path(__file__).resolve().parents[2] / "continuation_20261120/application/shared_offset"
sys.path.insert(0, str(SHARED_OFFSET))
from branch import COARSE, COARSE_CHANGE, CalibratedGrowth


@dataclass(slots=True)
class Gate:
    weights: np.ndarray
    log_child_odds: float = 0.0

    @property
    def child_weight(self):
        odds = math.exp(-abs(self.log_child_odds))
        return 1 / (1 + odds) if self.log_child_odds >= 0 else odds / (1 + odds)


@dataclass(frozen=True, slots=True)
class Step:
    node_id: int
    parent_probability: float
    child_probability: float


@dataclass(frozen=True, slots=True)
class Visit:
    seen: int
    leaf_id: int
    hard_probability: float
    steps: tuple


def log_probability(p, y):
    return math.log(p) if y else math.log1p(-p)


class ReversibleGrowth:
    """Search at the hard leaf. Combine forecasts at promoted ancestors.

    Pass the Visit returned by forecast() to update() for the same row. Both
    operations take the incoming base probability before its learner updates.
    """

    def __init__(self, feature_count, cap=32, alpha=.05):
        self.hard = CalibratedGrowth(feature_count, cap, alpha)
        self.gates = {}

    @classmethod
    def at_deployment(cls, hard_tree):
        """Clone a fitted hard tree. Only subsequent promotions receive gates."""
        model = cls.__new__(cls)
        model.hard = copy.deepcopy(hard_tree)
        model.gates = {}
        return model

    def forecast(self, base, bits):
        path = [] if self.gates else None
        hard_probability, leaf_id = self.hard.forecast(base, bits, path)
        probability = hard_probability
        steps = []
        if path:
            gate_ids = []
            node_id = 0
            for _, side in path:
                if node_id in self.gates:
                    gate_ids.append(node_id)
                _, left = self.hard.nodes[node_id]
                node_id = left + int(side)
            shifted = base * (1 + COARSE_CHANGE) / (1 + base * COARSE_CHANGE)
            for node_id in reversed(gate_ids):
                gate = self.gates[node_id]
                w = np.exp(gate.weights - gate.weights.max())
                parent = float(w @ shifted / w.sum())
                steps.append(Step(node_id, parent, probability))
                child_weight = gate.child_weight
                probability = (1 - child_weight) * parent + child_weight * probability
        return probability, Visit(self.hard.seen, leaf_id, hard_probability, tuple(reversed(steps)))

    def update(self, base, bits, y, visit):
        if visit.seen != self.hard.seen:
            raise ValueError("forecast must come from the current model step")
        if y not in (0, 1):
            raise ValueError("binary outcome required")
        if visit.steps:
            increment = y * COARSE - np.log1p(base * COARSE_CHANGE)
            for step in visit.steps:
                gate = self.gates[step.node_id]
                gate.log_child_odds += (log_probability(step.child_probability, y)
                                        - log_probability(step.parent_probability, y))
                gate.weights += increment

        old_leaf = self.hard.nodes[visit.leaf_id]
        self.hard.update(base, bits, y, visit.leaf_id)
        if self.hard.nodes[visit.leaf_id] is not old_leaf:
            # update() incorporated y before replacing the leaf. Keep just its
            # offset weights. The former search arrays can now be released.
            self.gates[visit.leaf_id] = Gate(old_leaf.weights)
