"""Hard, global and local bank forecasts on a single lifetime proposal tree."""

import copy
from dataclasses import dataclass, field
import math
from pathlib import Path
import sys
from types import SimpleNamespace

import numpy as np

ROOT = Path(__file__).resolve().parents[2]
sys.path.insert(0, str(ROOT / "round_03/checks"))
from fixed_bank import FixedBank
sys.path.insert(0, str(ROOT / "reversible"))
from reversible import CalibratedGrowth, Step, log_probability
from branch import Leaf


def mix(parent, child, log_child_odds):
    if child == parent:
        return parent
    small = math.exp(-abs(log_child_odds))
    high, low = (child, parent) if log_child_odds >= 0 else (parent, child)
    return min(max(parent, child), max(min(parent, child), (high + small * low) / (1 + small)))


@dataclass(frozen=True, slots=True)
class Visit:
    seen: int
    leaf_id: int
    deployment_leaf: int
    hard_probability: float
    fixed_probability: float
    global_probability: float
    local_probability: float
    bank_ids: tuple
    steps: tuple
    _tickets: tuple = field(repr=False)
    _base: float = field(repr=False)
    _owner: object = field(repr=False)


class BankGrowth:
    """Commission once on a fitted CalibratedGrowth; issue forecasts before labels."""

    def __init__(self, warm_tree: CalibratedGrowth):
        self.tree = copy.deepcopy(warm_tree)
        self.gate_odds = {}
        self.global_log_odds = 0.
        self.candidate_side_updates = 0
        self._owner = object()
        self._heads = {}
        self.banks = {}
        self.offsets = np.arange(-2., 3.)
        for node_id, node in enumerate(self.tree.nodes):
            if isinstance(node, Leaf):
                self._install_bank(node_id)

    def _install_bank(self, node_id):
        # FixedBank is a model over a router and its leaves. Give it a one-leaf
        # view so the original code handles initialization, prediction AND all
        # updates. Its constructor copies weights/shadows away from the detector.
        leaf = self.tree.nodes[node_id]
        head = FixedBank(SimpleNamespace(j=self.tree.j, nodes=(leaf,)))
        head.features = self.tree.arange
        head.offsets = self.offsets
        self._heads[node_id] = head
        self.banks[node_id] = head.banks[0]

    def forecast(self, base, bits):
        if not 0 < base < 1:
            raise ValueError("base must be an interior probability")
        raw = np.asarray(bits)
        if raw.shape != (self.tree.j,) or not np.all((raw == 0) | (raw == 1)):
            raise ValueError("expected one binary value per candidate")
        sides = np.array(raw, dtype=int, copy=True)
        sides.setflags(write=False)
        node_id = 0
        bank_ids = []
        while isinstance(self.tree.nodes[node_id], tuple):
            if node_id in self.gate_odds:
                bank_ids.append(node_id)
            feature, left = self.tree.nodes[node_id]
            node_id = left + int(sides[feature])
        bank_ids.append(node_id)

        probabilities, tickets = [], []
        for bank_id in bank_ids:
            p, ticket = self._heads[bank_id].forecast(base, sides)
            probabilities.append(p)
            tickets.append(ticket)
        fixed, hard = probabilities[0], probabilities[-1]
        local = hard
        steps = []
        for i in range(len(bank_ids) - 2, -1, -1):
            ancestor, parent = bank_ids[i], probabilities[i]
            steps.append(Step(ancestor, parent, local))
            local = mix(parent, local, self.gate_odds[ancestor])
        global_p = mix(fixed, hard, self.global_log_odds)
        visit = Visit(self.tree.seen, node_id, bank_ids[0], hard, fixed, global_p, local,
                      tuple(bank_ids), tuple(reversed(steps)), tuple(tickets), base, self._owner)
        return local, visit

    def update(self, base, bits, y, visit):
        if visit._owner is not self._owner or visit.seen != self.tree.seen:
            raise ValueError("use a current forecast from this model")
        sides = visit._tickets[0][1]
        if y not in (0, 1) or base != visit._base or not np.array_equal(bits, sides):
            raise ValueError("supply the observed binary label and the forecast's base and bits")
        for step in visit.steps:
            self.gate_odds[step.node_id] += (log_probability(step.child_probability, y)
                                             - log_probability(step.parent_probability, y))
        if visit.steps:
            self.global_log_odds += (log_probability(visit.hard_probability, y)
                                     - log_probability(visit.fixed_probability, y))
        for bank_id, ticket in zip(visit.bank_ids, visit._tickets):
            self._heads[bank_id].update(base, y, ticket)

        leaf_id = visit.leaf_id
        old_leaf = self.tree.nodes[leaf_id]
        if len(self.tree.events) + 1 < self.tree.cap:
            self.candidate_side_updates += self.tree.j
        self.tree.update(base, sides, y, leaf_id)
        if self.tree.nodes[leaf_id] is not old_leaf:
            self.tree.events[-1]["node_id"] = leaf_id
            self.gate_odds[leaf_id] = 0.
            _, left = self.tree.nodes[leaf_id]
            self._install_bank(left)
            self._install_bank(left + 1)
