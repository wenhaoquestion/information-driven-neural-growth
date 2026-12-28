"""One-bit estimators. Each batch row is one independent deployment."""
from itertools import combinations, product

import numpy as np

WARM, TASKS, REPEATS = 4, 96, 32
READ, EDIT, FIT = 0.025, 0.04, 0.0001
X = np.array(list(product((-1., 1.), repeat=3)))
METHODS = ("wire", "zero", "one", "pair", "dense", "restart", "table",
           "mean", "mirror", "axis", "indexed")
DIRECT = ("zero", "one", "pair", "dense", "restart", "table", "mirror")
VIRTUAL = ("mirror", "indexed")
HISTORY = ("wire", "mean", *VIRTUAL)


def gates():
    """Sparse integer weights and thresholds, in registered tie order."""
    rows = []
    for indices in combinations(range(3), 1):
        rows.append((np.eye(3)[indices[0]], 0))
    for i, j in combinations(range(3), 2):
        for sign in (1, -1):
            rows.append((np.eye(3)[i] + sign * np.eye(3)[j], 1))
    for i in range(3):
        j, k = sorted({0, 1, 2} - {i})
        for u, v in product((1, -1), repeat=2):
            rows.append((2 * np.eye(3)[i] + u * np.eye(3)[j] + v * np.eye(3)[k], 1))
    for u, v in product((1, -1), repeat=2):
        rows.append(([1, u, v], 0))
    return tuple(map(np.array, zip(*rows)))


def normalize(events):
    p = events.mean(axis=-1, keepdims=True)
    return (events - p) / np.sqrt(p * (1 - p))


WEIGHT, THRESHOLD = gates()
SUPPORT = WEIGHT != 0
WIDTH = SUPPORT.sum(1)
FLIPS = (SUPPORT[:, None] != SUPPORT[None]).sum(2)
H = normalize(WEIGHT @ X.T > THRESHOLD[:, None])
LUT = normalize((np.arange(1, 128)[:, None] >> np.arange(8)) & 1)
# The fixed physical neuron actually uses every installed input.
FULL = normalize(np.where(SUPPORT, WEIGHT, 0.125) @ X.T > THRESHOLD[:, None])


def grid(method):
    if method == "zero":
        return [(0., 0., 0.)]
    if method == "dense":
        return list(product((0.125, 0.5), (0., 0.5, 0.9), (0.6, 0.85)))
    if method in ("one", "restart", "table"):
        return [(0., 1., n / 10) for n in range(3, 11)]
    return list(product((0.125, 0.33, 0.67, 1.), (0.,), (0.6, 0.8, 1.)))


def update(state, z, a, signed=False):
    observation = z if signed else z ** 2
    return observation if state is None else state + a * (observation - state)


def project(features, labels):
    return (features * labels[:, None, :]).sum(-1) / 8


class Learner:
    """No service outcomes, regime, teacher or future calibration in this API."""

    def __init__(self, method, config, warm):
        self.name = method
        self.a, self.blend, self.s = config
        self.n = len(warm)
        self.rows = np.arange(self.n)
        self.previous = None
        self.history = None
        self.fits = 0
        self.ids = np.broadcast_to(np.arange(25), (self.n, 25))
        codes = FULL if method in ("dense", "restart", "mirror") else H
        if method == "zero":
            return
        if method == "table":
            self.ids = np.broadcast_to(np.arange(127), (self.n, 127))
            codes = LUT
        if method in ("one", "pair", "axis"):
            self.ids = self.ids[:, :3]
        if method in ("one", "pair"):
            axes = np.stack([project(H[None, :3], y) for y in warm.transpose(1, 0, 2)])
            self.fits += 3 * WARM
            ranking = np.argsort(-np.mean(axes ** 2, axis=0), kind="stable")
            if method == "one":
                self.ids = ranking[:, :1]
            else:
                top = np.sort(ranking[:, :2], axis=1)
                # Pair starts in the menu are 3, 5 and 7 for 01, 02 and 12.
                first = 3 + 2 * (top.sum(1) - 1)
                self.ids = np.column_stack((top, first, first + 1))
                padding = SUPPORT[top].any(axis=1)[:, None] & ~SUPPORT[self.ids]
                weights = WEIGHT[self.ids] + 0.125 * padding
                self.features = normalize(weights @ X.T > THRESHOLD[self.ids, None])
                for t in range(WARM):
                    pair = project(self.features[:, 2:], warm[:, t])
                    z = np.column_stack((axes[t, self.rows[:, None], top], pair))
                    self.history = update(self.history, z, self.a)
                    self.fits += 2
                return
        self.features = codes[self.ids]
        if method not in ("one", "restart", "table"):
            for t in range(WARM):
                z = self.calibrate(warm[:, t])
                self.history = update(self.history, z, self.a, method == "mean")

    def calibrate(self, labels):
        self.fits += self.ids.shape[1]
        return project(self.features, labels)

    def plan(self):
        """Return local menu indices before today's labels, or defer to refit."""
        if self.name in HISTORY:
            value = self.history ** 2 if self.name == "mean" else self.history
            score = (2 * self.s - self.s ** 2) * value - READ * WIDTH
            if self.previous is not None:
                score -= EDIT * FLIPS[self.previous]
            return score.argmax(1)
        if self.name in ("pair", "axis"):
            return self.history.argmax(1)
        if self.name == "one":
            return np.zeros(self.n, dtype=int)
        return None

    def fit_issue(self, planned, labels):
        if self.name == "zero":
            return np.full(self.n, -1), np.zeros_like(labels)
        z = self.calibrate(labels)
        if planned is None:
            score = z ** 2
            if self.name == "dense":
                score = (1 - self.blend) * self.history + self.blend * score
            planned = score.argmax(1)
        if self.history is not None:
            self.history = update(self.history, z, self.a, self.name == "mean")
        idx = self.rows, planned
        self.previous = self.ids[idx]
        predictions = (self.s * z[idx])[:, None] * self.features[idx]
        return self.previous, predictions


def issue(method, config, calibration):
    """Simulator supplies the next calibration vector only after plan()."""
    learner = Learner(method, config, calibration[:, :WARM])
    choices, panel = [], []
    for t in range(WARM, WARM + TASKS):
        plan = learner.plan()
        choice, prediction = learner.fit_issue(plan, calibration[:, t])
        choices.append(choice)
        panel.append(prediction)
    return np.stack(choices, 1).astype("i2"), np.stack(panel, 1), learner.fits


def resources(method, choices, fits):
    """Rows are deployments. Columns count serving reads, flips and fits."""
    width = {"zero": 0, "one": 1, "axis": 1, "pair": 2}.get(method, 3)
    fan = WIDTH[choices] if method in ("wire", "mean", "indexed") else np.full_like(choices, width)
    edits = np.zeros(len(choices), dtype=int)
    if method in ("wire", "mean"):
        edits = FLIPS[choices[:, :-1], choices[:, 1:]].sum(1)
    return np.column_stack((fan.sum(1) * REPEATS * 8, edits, np.full(len(choices), fits)))


def price(counts):
    return counts @ np.array([READ / (REPEATS * 8), EDIT, FIT]) / TASKS
