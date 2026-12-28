"""Past-only scheduling. Each row is a separate deployment."""
from itertools import combinations, product

import numpy as np

X = np.array(list(product((-1., 1.), repeat=3)))
N, WARM, TASKS, REPEATS = 48, 4, 96, 32
END = WARM + TASKS - 1
BUDGETS = (0, 1, 4)
ARMS = ("W", "A", "G", "M", "F")
READ, EDIT, FIT, PRICE = .025, .04, .0001, .0001


def require(ok, detail):
    if not ok:
        raise ValueError(detail)


def menu():
    eye = np.eye(3)
    weights = list(eye)
    thresholds = [0] * 3
    for i, j in combinations(range(3), 2):
        for u in (1, -1):
            weights.append(eye[i] + u * eye[j])
            thresholds.append(1)
    for i in range(3):
        j, k = sorted({0, 1, 2} - {i})
        for u, v in product((1, -1), repeat=2):
            weights.append(2 * eye[i] + u * eye[j] + v * eye[k])
            thresholds.append(1)
    for u, v in product((1, -1), repeat=2):
        weights.append([1, u, v])
        thresholds.append(0)
    return np.array(weights), np.array(thresholds)


def codes(weights, thresholds):
    event = weights @ X.T > thresholds[:, None]
    q = event.mean(1, keepdims=True)
    return (event - q) / np.sqrt(q * (1 - q))


WEIGHTS, THRESHOLDS = menu()
SUPPORT = WEIGHTS != 0
WIDTH = SUPPORT.sum(1)
FLIPS = (SUPPORT[:, None] != SUPPORT[None]).sum(2)
H = codes(WEIGHTS, THRESHOLDS)
FULL = codes(np.where(SUPPORT, WEIGHTS, .125), THRESHOLDS)


class Policy:
    def __init__(self, arm):
        require(arm in ARMS, arm)
        self.arm = arm
        self.k = 3 if arm in ("A", "G") else 25
        self.h = (FULL if arm == "F" else H)[:self.k]
        self.last = self.history = None
        self.projections = 0

    def plan(self):
        if self.arm == "G":
            return self.history.argmax(1)
        value = self.history ** 2 if self.arm == "M" else self.history
        scores = .96 * value - READ * WIDTH[:self.k]
        if self.last is not None:
            scores -= EDIT * FLIPS[self.last, :self.k]
        return scores.argmax(1)

    def project(self, y):
        self.projections += self.k
        return (y[:, None, :] * self.h).sum(2) / 8

    def serve(self, choice, y, reuse):
        self.last = choice
        h = self.h[choice]
        if reuse:
            batch = self.project(y)
            z = batch[np.arange(len(y)), choice]
        else:
            batch = None
            self.projections += 1
            z = (y * h).sum(1) / 8
        return (.8 * z[:, None]) * h, batch

    def finish(self, y, extras, batch):
        if batch is None:
            if extras.shape[1]:
                y = y.copy()
                for cube in extras.transpose(1, 0, 2):
                    y += cube
                y /= 1 + extras.shape[1]
            batch = self.project(y)
        observation = batch if self.arm == "M" else batch ** 2
        if self.history is None:
            self.history = observation
        else:
            self.history += .33 * (observation - self.history)


def issue(arm, b, calibration, supplements):
    """The driver releases the completed task's supplement only after service."""
    n = len(calibration)
    require(b in BUDGETS and calibration.shape == (n, END + 1, 8)
            and supplements.shape == (n, END, b, 8), "incomplete inputs")
    learner = Policy(arm)
    choices, panel = [], []
    for t in range(END + 1):
        batch = None
        if t >= WARM:
            action = learner.plan()
            prediction, batch = learner.serve(action, calibration[:, t], b == 0 and t < END)
            choices.append(action)
            panel.append(prediction)
        if t < END:
            learner.finish(calibration[:, t], supplements[:, t], batch)
    ids = np.stack(choices, axis=1)
    predictions = np.stack(panel, axis=1)
    require(predictions.shape == (n, TASKS, 8) and np.isfinite(predictions).all(), "panel")
    require(learner.projections == END * learner.k + (TASKS if b else 1), "projections")
    reads = WIDTH[ids].sum(1) * REPEATS * 8
    edits = FLIPS[ids[:, :-1], ids[:, 1:]].sum(1)
    if arm == "F":
        reads[:] = 3 * TASKS * REPEATS * 8
        edits[:] = 0
    counts = np.empty((n, 6), dtype=np.int64)
    counts[:, 0], counts[:, 1] = reads, edits
    # Fits, purchased labels, additions, divisions.
    counts[:, 2:] = learner.projections, END * 8 * b, END * 8 * b, END * 8 * bool(b)
    return ids, predictions, counts
