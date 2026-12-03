"""Exhaust the two post-review visits of a five-bit stationary law."""

import argparse
from copy import deepcopy
from itertools import product
import math
from pathlib import Path
import random
import sys

import numpy as np


ROUND = Path(__file__).resolve().parents[1]
sys.path.insert(0, str(ROUND.parent/"round_10"/"prototype"))
import factor_head as native


WIDTH, ROUTE = 5, 1
TARGET = (0, 1)
OLD_EDGE = (2, 4)
BITS = list(product((0, 1), repeat=WIDTH))
SIGNS = 2*np.asarray(BITS)-1
TARGET_BIT = SIGNS[:, TARGET[0]]*SIGNS[:, TARGET[1]]
OLD_BIT = SIGNS[:, OLD_EDGE[0]]*SIGNS[:, OLD_EDGE[1]]
OFFSETS = np.arange(-2., 3.)
GROW = ("parent", "selected", "blind", "explicit")
EXPECTED = {".22": (.544264829603, .544283017237, .544318892641, .544247793042),
            "1.2": (.615232958661, .614268875465, .615296734079, .611743402444)}


def designated_rows():
    order = list(range(len(BITS)))
    rng = random.Random(503)
    warm, prefix = [], []
    for block in range(8):
        rng.shuffle(order)
        for ix in order:
            edge = OLD_BIT if block < 6 else TARGET_BIT
            (warm if block < 6 else prefix).append((ROUTE, .5, BITS[ix], int(edge[ix] > 0)))
    return warm, prefix


def confirmed_state(warm, prefix):
    parent = native.FactorHead(WIDTH, [ROUTE], warm)
    log_mass = np.zeros(5)
    for route, q, bits, label in prefix:
        _, t = parent.forecast(route, q, bits)
        edge = t.signs[0]*t.signs[1]
        sign = 2*label-1
        log_mass += np.logaddexp(0., -sign*t.eta) - np.logaddexp(0., -sign*(t.eta+OFFSETS*edge))
        parent.update(route, q, bits, label, t)
    log_e5 = float(np.logaddexp.reduce(log_mass)-math.log(5))
    assert len(prefix) == 64 and log_e5 > math.log(10)
    return parent.states[ROUTE], log_e5


def anchors():
    selected = TARGET[random.Random(916271+ROUTE).getrandbits(1)]
    blind = random.Random(915271+ROUTE).choice(range(WIDTH))
    assert (selected, blind) == (1, 3)
    return selected, blind


def extra_logits(mode, x, residual):
    if mode == "parent":
        return np.zeros(len(SIGNS))
    if mode == "explicit":
        g = residual*x[0]*x[1]
        return TARGET_BIT*(.1*g/math.sqrt(1+g*g))
    selected, blind = anchors()
    k = selected if mode == "selected" else blind
    factor = np.zeros(WIDTH)
    factor[k] = 1/math.sqrt(WIDTH-1)
    gradient = np.clip(residual*((factor@x)*x-factor) - .0001*factor, -2., 2.)
    factor += .1*gradient/np.sqrt(1+gradient*gradient)
    return ((SIGNS@factor)**2-factor@factor)/2


def second_logits(state):
    """Issue the first postbirth row and perform one actual simultaneous parent update."""
    logits = np.zeros((len(GROW), len(BITS), 2, len(BITS)))
    for i, x in enumerate(SIGNS):
        p, _, projection = native._served(state, .5, x)
        for y in (0, 1):
            updated = deepcopy(state)
            native._learn(updated, x, p, projection, y)
            base = np.array([native._served(updated, .5, z)[1] for z in SIGNS])
            for h, mode in enumerate(GROW):
                logits[h, i, y] = base+extra_logits(mode, x, y-p)
    return logits


def risk(logits, old, target):
    q = 1/(1+np.exp(-(old*OLD_BIT + target*TARGET_BIT)))
    weights = np.stack((1-q, q), axis=1)
    loss = (1-q)*np.logaddexp(0., logits) + q*np.logaddexp(0., -logits)
    return np.mean(np.sum(weights*loss.mean(axis=-1), axis=-1), axis=-1)


def production(warm, prefix, state, log_e5, reference_logits):
    """Replay all prefixes and branches through the R11 public birth interface."""
    sys.path.insert(0, str(ROUND/"prototype"))
    from birth_head import commission

    probabilities = np.empty_like(reference_logits)
    largest = 0.
    selected, blind = anchors()
    coordinate = {"selected": selected, "blind": blind, "explicit": None}

    def replay(mode):
        head = commission(WIDTH, [ROUTE], warm, "rank1" if mode == "parent" else mode)
        for route, q, bits, y in prefix:
            _, ticket = head.forecast(route, q, bits)
            head.update(route, q, bits, y, ticket)
        if mode != "parent":
            event = head.last_birth
            assert event["step"] == 64 and tuple(event["pair"]) == TARGET
            assert event["coordinate"] == coordinate[mode]
            assert abs(head.last_test["log_e5"]-log_e5) < 1e-11
        return head

    for n, mode in enumerate(GROW):
        for i, x in enumerate(BITS):
            raw = native._served(state, .5, SIGNS[i])[1]
            for y in (0, 1):
                branch = replay(mode)
                _, ticket = branch.forecast(ROUTE, .5, x)
                assert abs(ticket.eta-raw) < 1e-13
                branch.update(ROUTE, .5, x, y, ticket)
                for j, u in enumerate(BITS):
                    p, next_ticket = branch.forecast(ROUTE, .5, u)
                    probabilities[n, i, y, j] = p
                    largest = max(largest, abs(next_ticket.eta-reference_logits[n, i, y, j]))
    assert largest < 1e-12
    print(f"Public gate and 8,192 second logits checked; maximum logit error {largest:.3g}")
    return probabilities


def certify(probabilities):
    """Enclose risks of the binary64 issued probabilities with interval arithmetic."""
    from mpmath import iv

    iv.dps = 30
    for target, published in EXPECTED.items():
        q = [1/(1+iv.exp(-iv.mpf("1.2")*int(x)-iv.mpf(target)*int(t)))
             for x, t in zip(OLD_BIT, TARGET_BIT)]
        for n, center in enumerate(published):
            total = iv.mpf(0)
            for i, first in enumerate(q):
                for y, weight in enumerate((1-first, first)):
                    following = iv.mpf(0)
                    for j, second in enumerate(q):
                        p = iv.mpf(float(probabilities[n, i, y, j]))
                        following -= second*iv.ln(p)+(1-second)*iv.ln(1-p)
                    total += weight*following
            total /= len(BITS)**2
            assert center-1e-12 < total and total < center+1e-12
    print("All eight risks lie within 1e-12 of their displayed twelve-place values.")


if __name__ == "__main__":
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--production", action="store_true", help="check all branches using the Round 11 public interface")
    parser.add_argument("--certify", action="store_true", help="enclose the public forecast risks using mpmath.iv")
    args = parser.parse_args()
    warm, prefix = designated_rows()
    state, evidence = confirmed_state(warm, prefix)
    logits = second_logits(state)
    print("opening log E5", evidence)
    print("rank-one coefficients", state.factors[0]*state.factors[1], state.factors[2]*state.factors[4])
    incumbent = np.array([native._served(state, .5, x)[1] for x in SIGNS])
    for target, expected in EXPECTED.items():
        b = float(target)
        q = 1/(1+np.exp(-1.2*OLD_BIT-b*TARGET_BIT))
        population_loss = lambda eta: np.mean(np.logaddexp(0., eta)-q*eta)
        gain = population_loss(incumbent)-population_loss(incumbent+b*TARGET_BIT)
        unit_gain = population_loss(incumbent)-population_loss(incumbent+TARGET_BIT)
        values = risk(logits, 1.2, b)
        assert gain > 0 and (unit_gain > 0) == (b == 1.2)
        assert np.allclose(values, expected, atol=1e-12, rtol=0.)
        print(f"b={target} incumbent risk gain adding b or +1: {gain:.12f}, {unit_gain:.12f}")
        print("  "+", ".join(f"{k} {v:.12f}" for k,v in zip(GROW, values)))
    if args.production or args.certify:
        p = production(warm, prefix, state, evidence, logits)
        if args.certify:
            certify(p)
