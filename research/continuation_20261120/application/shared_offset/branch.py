"""Separate an online model's local calibration from changes in its routing."""
import math
from dataclasses import dataclass
import numpy as np

COARSE = np.arange(-2., 3.)
FINE = np.linspace(-2., 2., 33)
COARSE_CHANGE = np.expm1(COARSE)
FINE_CHANGE = np.expm1(FINE)
LOG_PRIOR = math.log(len(COARSE))


@dataclass
class Leaf:
    depth: int
    weights: np.ndarray
    searches: np.ndarray
    branch_counts: np.ndarray
    null_grid: np.ndarray
    visits: int = 0

    @classmethod
    def new(cls, depth, features, weights):
        return cls(depth, weights.copy(), np.zeros((features,2,len(COARSE))),
                   np.zeros((features,2),dtype=int), np.zeros(len(FINE)))


class CalibratedGrowth:
    """Each leaf applies one local posterior to the same incoming base forecast."""
    def __init__(self, feature_count, cap=32, alpha=.05):
        self.j = feature_count
        self.alpha = alpha
        self.cap = cap
        self.nodes = [Leaf.new(0,self.j,np.zeros(len(COARSE)))]
        self.arange = np.arange(self.j)
        self.events = []
        self.seen = 0

    def forecast(self, base, bits, path=None):
        if not 0 < base < 1:
            raise ValueError("base forecast must lie strictly between zero and one")
        i = 0
        while isinstance(self.nodes[i], tuple):
            feature,left = self.nodes[i]
            side = int(bits[feature])
            if path is not None:
                path.append((feature, bool(side)))
            i = left + side
        leaf = self.nodes[i]
        w = np.exp(leaf.weights - leaf.weights.max())
        shifted = base*(1+COARSE_CHANGE)/(1+base*COARSE_CHANGE)
        return float(w @ shifted/w.sum()), i

    def update(self, base, bits, y, node_id):
        self.seen += 1
        leaf = self.nodes[node_id]
        increment = y*COARSE - np.log1p(base*COARSE_CHANGE)
        leaf.weights += increment
        if len(self.events)+1 >= self.cap:
            return
        leaf.visits += 1
        leaf.null_grid += y*FINE - np.log1p(base*FINE_CHANGE)
        choice = (self.arange, np.asarray(bits,dtype=int))
        leaf.searches[choice] += increment
        leaf.branch_counts[choice] += 1
        eligible = leaf.branch_counts.min(axis=1) >= 16
        if not eligible.any():
            return
        null_upper = leaf.null_grid.max() + leaf.visits/2048.
        evidence = np.logaddexp.reduce(leaf.searches,axis=2).sum(axis=1) - 2*LOG_PRIOR - null_upper
        evidence[~eligible] = -np.inf
        winner = int(np.argmax(evidence))
        d = leaf.depth
        threshold = math.log(self.j/self.alpha) + d*math.log(2) + math.log((d+1)*(d+2))
        if evidence[winner] < threshold:
            return
        self.nodes[node_id] = (winner,len(self.nodes))
        for s in (0,1):
            self.nodes.append(Leaf.new(d+1,self.j,leaf.searches[winner,s]))
        self.events.append({"sample":self.seen,"feature":winner,"depth":d,
                            "visits":leaf.visits,"log_evidence":float(evidence[winner]),
                            "threshold":threshold})
