"""Commission shared-prior forecasts with lifetime, reset-once or epoch search."""

import math
from pathlib import Path
import sys

ROOT = Path(__file__).resolve().parents[2]
sys.path.insert(0, str(ROOT / "round_02/checks"))
from shared_prior import SharedPrior
from branch import CalibratedGrowth, Leaf


MODES = ("lifetime", "reset_once", "epoch")


def epoch_length(e):
    """Number of local labels in the 1-based epoch."""
    if not isinstance(e, int) or isinstance(e, bool) or e < 1:
        raise ValueError("epoch must be a positive integer")
    return math.ceil(128 * (1 + math.log(e)))


def clear_search(leaf):
    """Reuse a leaf's existing search arrays, preserving its served posterior."""
    leaf.visits = 0
    leaf.searches.fill(0)
    leaf.branch_counts.fill(0)
    leaf.null_grid.fill(0)


class CommissionedGrowth(CalibratedGrowth):
    """The original update with a leaf-local search clock and error allocation."""

    @classmethod
    def _from_owned_clone(cls, tree, mode):
        # SharedPrior already owns this independent deep copy of the trained
        # model. Transfer that copy's arrays into the instrumented backbone.
        model = cls.__new__(cls)
        model.__dict__.update(vars(tree))
        model.policy_mode = mode
        model.epoch_index = {}
        model.cut_resets = 0
        model.epoch_resets = 0
        model.candidate_side_updates = 0
        for node_id, node in enumerate(model.nodes):
            if isinstance(node, Leaf) and mode != "lifetime":
                clear_search(node)
                model.cut_resets += 1
                if mode == "epoch":
                    model.epoch_index[node_id] = 1
        return model

    def update(self, base, bits, y, node_id):
        leaf = self.nodes[node_id]
        at_cap = len(self.events) + 1 >= self.cap
        e = self.epoch_index.get(node_id)
        alpha = self.alpha
        # CalibratedGrowth.update reads self.alpha to form the threshold. Scale
        # it for this call only, so eligibility, search scores, split selection,
        # child inheritance and cap behavior run through the original code.
        try:
            if e is not None and not at_cap:
                self.alpha = alpha / (e * (e + 1))
            super().update(base, bits, y, node_id)
        finally:
            self.alpha = alpha
        if at_cap:
            return
        self.candidate_side_updates += self.j
        if self.nodes[node_id] is not leaf:
            self.events[-1].update(node_id=node_id, epoch=e)
            if e is not None:
                del self.epoch_index[node_id]
                _, left = self.nodes[node_id]
                self.epoch_index[left] = self.epoch_index[left + 1] = 1
        elif e is not None and leaf.visits == epoch_length(e):
            # The final label was allowed to open the split. A failed bank
            # releases its evidence now, before any later visit to this leaf.
            clear_search(leaf)
            self.epoch_index[node_id] = e + 1
            self.epoch_resets += 1


def make_policy(warm_tree, mode):
    """Clone a trained hard tree at the cut. See API.md for component forecasts."""
    if mode not in MODES:
        raise ValueError(f"mode must be one of {MODES}")
    # Construct SharedPrior using its normal deployment constructor. Install our
    # hard-tree subclass as the single backing state before any gates exist.
    policy = SharedPrior(warm_tree)
    commissioned = CommissionedGrowth._from_owned_clone(policy.local.hard, mode)
    policy.local.hard = commissioned
    return policy
