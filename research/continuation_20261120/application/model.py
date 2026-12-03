"""A growing tree of Bernoulli predictors with sequentially tested local splits."""
import json
import math
import os
import tempfile
from pathlib import Path


def _leaf(depth, feature_count, observations=0, positives=0):
    return {
        "depth": depth, "n": observations, "ones": positives,
        "trial_n": 0, "trial_ones": 0,
        # One pair of (n, positive) counters and one log likelihood per predicate.
        "shadow": [[0, 0, 0, 0, 0.0] for _ in range(feature_count)],
    }


def _constant_log_likelihood(ones, total):
    if ones == 0 or ones == total:
        return 0.0
    zeros = total - ones
    return ones * math.log(ones / total) + zeros * math.log(zeros / total)


class GrowingBernoulliTree:
    """Binary predicates must be observable before the corresponding label arrives."""

    def __init__(self, n_features, max_leaves=32, alpha=0.05, min_branch=16):
        if not isinstance(n_features, int) or n_features < 1:
            raise ValueError("n_features must be a positive integer")
        if not isinstance(max_leaves, int) or max_leaves < 1:
            raise ValueError("max_leaves must be a positive integer")
        if not 0 < alpha < 1 or not isinstance(min_branch, int) or min_branch < 1:
            raise ValueError("alpha must lie in (0,1) and min_branch must be positive")
        self.n_features = n_features
        self.max_leaves = max_leaves
        self.alpha = alpha
        self.min_branch = min_branch
        self.nodes = [_leaf(0, n_features)]
        self.seen = 0
        self.work = 0
        self.events = []
        self.metadata = {}

    @property
    def leaf_count(self):
        return (len(self.nodes) + 1) // 2

    def _route(self, bits):
        if len(bits) != self.n_features or any(b not in (0, 1) for b in bits):
            raise ValueError(f"expected {self.n_features} binary features")
        i = 0
        while "split" in self.nodes[i]:
            node = self.nodes[i]
            i = node["children"][int(bits[node["split"]])]
        return i

    def predict(self, bits):
        node = self.nodes[self._route(bits)]
        return (node["ones"] + 0.5) / (node["n"] + 1)

    def explain(self, bits):
        leaf_id = self._route(bits)
        path = []
        i = 0
        while i != leaf_id:
            node = self.nodes[i]
            j = node["split"]
            bit = int(bits[j])
            path.append((j, bit))
            i = node["children"][bit]
        leaf = self.nodes[leaf_id]
        return {"leaf": leaf_id, "observations": leaf["n"], "positives": leaf["ones"],
                "path": path, "probability": (leaf["ones"]+0.5)/(leaf["n"]+1)}

    def update(self, bits, y):
        if y not in (0, 1):
            raise ValueError("y must be binary")
        y = int(y)
        i = self._route(bits)
        node = self.nodes[i]
        self.seen += 1
        node["n"] += 1
        node["ones"] += y
        if self.leaf_count >= self.max_leaves:
            return
        node["trial_n"] += 1
        node["trial_ones"] += y
        self.work += self.n_features
        depth = node["depth"]
        threshold = (math.log(self.n_features / self.alpha) + depth*math.log(2)
                     + math.log(depth+1) + math.log(depth+2))
        log_null = _constant_log_likelihood(node["trial_ones"], node["trial_n"])
        best_index = None
        best_score = -math.inf
        for j, counters in enumerate(node["shadow"]):
            side = 2*int(bits[j])
            total, positives = counters[side:side+2]
            matching = positives if y else total-positives
            counters[4] += math.log((matching+0.5)/(total+1))
            counters[side] += 1
            counters[side+1] += y
            score = counters[4] - log_null
            if min(counters[0], counters[2]) >= self.min_branch and score > best_score:
                best_index, best_score = j, score
        if best_index is None or best_score < threshold:
            return
        counts = node["shadow"][best_index]
        left_id = len(self.nodes)
        for count, ones in ((counts[0], counts[1]), (counts[2], counts[3])):
            self.nodes.append(_leaf(depth+1, self.n_features, count, ones))
        self.nodes[i] = {"depth": depth, "split": best_index, "children": [left_id, left_id+1]}
        self.events.append({"sample": self.seen, "node": i, "depth": depth, "feature": best_index,
                            "visits_since_birth": node["trial_n"], "branch_n": [counts[0], counts[2]],
                            "log_evidence": best_score, "log_threshold": threshold})

    def save(self, path, metadata=None):
        """Atomically save predictor and trial state so learning can resume."""
        target = Path(path)
        record = {"version": 1, "state": dict(vars(self))}
        if metadata is not None:
            record["state"]["metadata"] = metadata
        target.parent.mkdir(parents=True, exist_ok=True)
        with tempfile.NamedTemporaryFile(mode="w", dir=target.parent, delete=False,
                                         encoding="utf-8") as output:
            temp = Path(output.name)
            try:
                json.dump(record, output, allow_nan=False, separators=(",", ":"))
                output.write("\n")
                output.flush()
                os.fsync(output.fileno())
            except BaseException:
                temp.unlink(missing_ok=True)
                raise
        try:
            os.replace(temp, target)
        finally:
            temp.unlink(missing_ok=True)

    @classmethod
    def load(cls, path):
        with Path(path).open(encoding="utf-8") as source:
            doc = json.load(source)
        if doc.get("version") != 1:
            raise ValueError("unsupported tree state version")
        state = doc["state"]
        tree = cls(state["n_features"], state["max_leaves"], state["alpha"], state["min_branch"])
        for key in ("nodes", "seen", "work", "events", "metadata"):
            setattr(tree, key, state[key])
        return tree
