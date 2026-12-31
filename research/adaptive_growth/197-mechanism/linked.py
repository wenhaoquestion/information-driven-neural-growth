"""A known half-linkage design. The data-generating r is never an input."""
from pathlib import Path
import sys
import numpy as np

BASE = Path(__file__).resolve().parent.parent/'185-mechanism'
sys.path.insert(0, str(BASE))
from bound import C, CODE, COST, chords, bins, axes, Planner, P, ct
from policies import PLUS
from circuit import TABLE


def compose(p, lines):
    """Map conditional costs on the new sign into costs on the old sign."""
    mean = p*lines[:, 0]+(1-p)*lines[:, 1]
    return (lines+mean[:, None])/2


class Plan(Planner):
    def __init__(self, root, p, kind):
        super().__init__(root/'cells.so', C.pair[1])
        self.p = p
        self.kind = kind

    def best(self, old):
        t = (self.p+old)/2
        pos, ask = super().best(t)
        neg, other = super().best(1-t)
        neg = neg[:, ::-1]
        diff = pos-neg
        gate = {'Score': np.zeros(len(t), bool),
                'Sign': PLUS == 0,
                'Pair': diff[:, 0]*t+diff[:, 1]*(1-t) > 0}[self.kind]
        self.table = np.where(gate, -1, 1)
        return compose(self.p, np.where(gate[:, None], neg, pos)), np.where(gate, other, ask)

    def fit(self, query, size=256, steps=12, start=None):
        return self.evaluate(bins(size), self.p, query, True, False, steps, start)
