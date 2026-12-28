"""Offline decisions on public scores, released diagnostics and calibration only."""
from fractions import Fraction as F

import numpy as np

GRID = tuple(F(i, 100) for i in range(1, 100))
FEE = F(1, 50)
SCHEDULES = ("skip", "all", "hard", "linear")
BASE = ("hard", "skip", "all", "entropy", "mirror", "ridge", "sign",
        "linear", "linear_skip", "linear_match")
FAMILIES = ("bayes", "project")
METHODS = BASE + tuple(f"{name}_{kind}" for name in FAMILIES
                       for kind in ("skip", "match", "tuned"))


def prefit(r):
    """Exact mode. Zero means separate, ±1 the signed tie."""
    if r > F(79, 100):
        return 1
    if r < F(21, 100):
        return -1
    return 0


def hard_risk(p):
    return min(F(11, 9) - F(8, 9) * max(p, 1-p), F(13, 25))


def linear_risk(p):
    return p / (1+2*p) + (1-p) / (3-2*p)


def answers(p, q):
    """Probability and posterior for negative, then positive answer."""
    positive = p*q + (1-p)*(1-q)
    return ((1-positive, p*(1-q)/(1-positive)), (positive, p*q/positive))


def value(risk, p, q):
    return risk(p) - sum(prob * risk(r) for prob, r in answers(p, q))


def analytical(q):
    """Population calculation only. No seeds or hidden outcomes."""
    result = {}
    for name, curve in (("hard", hard_risk), ("linear", linear_risk)):
        gains = [value(curve, p, q) for p in GRID]
        buying = [i for i, g in enumerate(gains, 1) if g > FEE]
        net = sum(max(0, g - FEE) for g in gains) / F(99)
        result[name] = dict(buy_percentiles=buying, net_vs_skip=str(net),
                            mean=float(net), gross_at_half=str(gains[49]))
    return result


def compile_tables(q):
    """Shared 99-row ROM. Column order is erasure, negative, positive."""
    posteriors = [[p, *(r for _, r in answers(p, q))] for p in GRID]
    buy = {name: np.array([value(curve, p, q) > FEE for p in GRID])
           for name, curve in (("hard", hard_risk), ("linear", linear_risk))}
    center = sorted(range(99), key=lambda i: (abs(i-49), i))
    buy["entropy"] = np.zeros(99, dtype=bool)
    buy["entropy"][center[:buy["hard"].sum()]] = True
    buy["skip"] = np.zeros(99, dtype=bool)
    buy["all"] = np.ones(99, dtype=bool)
    mode = np.array([[prefit(r) for r in row] for row in posteriors], dtype=np.int8)
    return buy, np.array(posteriors, dtype=float), mode


def strategy(name, locked):
    if name in ("hard", "skip", "all", "entropy"):
        return "hard", name
    if name == "mirror":
        return "mirror", "hard"
    if name in ("ridge", "sign"):
        return name, "skip"
    if name == "linear":
        return "linear", "linear"
    rule, kind = name.split("_")
    if kind == "tuned":
        return rule, locked[rule]
    return rule, "hard" if kind == "match" else "skip"


def request(schedule, index, tables):
    """Zero-based grid indices. No private diagnostic in this call."""
    return tables[0][schedule][index]


def install(rule, index, answer, tables):
    """Return a posterior and a prefit commitment. No current labels."""
    column = np.where(answer == 0, 0, np.where(answer < 0, 1, 2))
    r = tables[1][index, column]
    if rule in ("hard", "mirror"):
        mode = tables[2][index, column]
    elif rule == "sign":
        mode = np.where(r >= 0.5, 1, -1).astype(np.int8)
    else:
        # project has a fixed one-gain slot whose sign is programmed later.
        mode = np.full_like(index, 2 if rule == "project" else 0, dtype=np.int8)
    return r, mode


def refit(rule, r, mode, z):
    """Produce a pair of gains and the physical route (-1, 0, +1)."""
    z1, z2 = z[..., 0], z[..., 1]
    plus, minus = (z1 + z2) / 2, (z1 - z2) / 2
    route = np.zeros_like(mode)
    if rule in ("hard", "mirror", "sign"):
        b = (z1 + mode * z2) / 3
        a1 = np.where(mode, b, z1 / 2)
        a2 = np.where(mode, mode * b, z2 / 2)
        if rule != "mirror":
            route = mode
    elif rule == "ridge":
        a1, a2 = z1/2, z2/2
    else:
        if rule == "linear":
            u = 2*r*plus / (1 + 2*r)
            v = 2*(1-r)*minus / (3 - 2*r)
        elif rule in FAMILIES:
            log_odds = np.log(r / (1-r)) + 2*z1*z2 / 3
            w = np.exp(-np.logaddexp(0, -log_odds))
            u, v = 2*w*plus/3, 2*(1-w)*minus/3
            if rule == "project":
                keep = abs(u) >= abs(v)
                route = np.where(keep, 1, -1).astype(np.int8)
                u, v = np.where(keep, u, 0), np.where(keep, 0, v)
        else:
            raise ValueError(rule)
        a1, a2 = u + v, u - v
    return np.stack((a1, a2), axis=-1), route


def price_milli(rule, mask, route):
    """Integer thousandths per installation, prior to development charge."""
    signs = (route != 0).astype(np.int16)
    extra = int(rule in FAMILIES) + int(rule == "project")
    return 1 + 20 * mask.astype(np.int16) + 21 * (2-signs) + signs + extra
