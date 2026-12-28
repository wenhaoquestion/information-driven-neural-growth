"""Price the sealed predictors exactly. Run from any directory with Python 3.12."""

from collections import defaultdict
import csv
from decimal import Decimal, localcontext
from itertools import product
import json
import sys

from policy import ROOT, Q, FEE, READ, T, HALF, SIGNALS, EXTRA_PRIORS, book, digest, receipt

SEAL = "de85ffd87c73b4fe6b376ea22dd902d598b4fd8dde7cdcdb82e33f64a9f40164"
PAIRS = list(product((1, -1), repeat=2))
ARMS = ("One", "Add", "Skip", "SkipFee")


def verified():
    data = (ROOT / "seal.json").read_bytes()
    table = book()
    if digest(data) != SEAL or receipt(table) != json.loads(data):
        raise ValueError("Protocol, policy or decision commitment changed")
    return table


def transition(rho, swap):
    """Rows and columns in ++, +-, -+, -- order."""
    return [[(1 + rho * x * u) * (1 + rho * z * v) / 4 for u, v in PAIRS]
            for x, z in (pair[::-1] if swap else pair for pair in PAIRS)]


def square(matrix):
    return [[sum(a * b for a, b in zip(row, col, strict=True)) for col in zip(*matrix)]
            for row in matrix]


def clock_check(rho):
    identity, swap = (transition(rho, flip) for flip in (False, True))
    assert all(sum(row) == 1 for row in identity + swap)
    assert (identity != swap) == (rho > 0)
    assert square(identity) == square(swap) == transition(rho ** 2, False)


def records(rho, world):
    """One independent service request. Only the assessor uses world."""
    for x, z in PAIRS:
        for y in (1, -1):
            signal = x if world == "I" else z
            yield x, z, y, (1 + rho * signal * y) / 8


def current_costs(actions, triples):
    """Expected error and extra reads from actual signed predictions."""
    out = {}
    for arm, weights in actions.items():
        loss = Q(0)
        for x, z, y, prob in triples:
            # Pass only the purchased values to the linear readout.
            inputs = {"X": x, "Z": z}
            observed = {k: inputs[k] for k in weights}
            prediction = sum(w * observed[k] for k, w in weights.items())
            loss += prob * (y - prediction) ** 2
        out[arm] = loss, len(weights) - 1
    return out


def weighted(parts):
    sums = {arm: [Q(0), Q(0)] for arm in ARMS}
    for mass, costs in parts:
        for arm, (error, extra) in costs.items():
            sums[arm][0] += mass * error
            sums[arm][1] += mass * extra
    return sums


def profile(table, rho, prior, world, limit):
    """Per-request costs conditional on the number of earlier released triples."""
    triples = list(records(rho, world))
    steps = defaultdict(int)
    for x, z, y, prob in triples:
        if prob:
            steps[(x - z) * y // 2] += prob
    assert sum(steps.values()) == 1
    mass = {0: Q(1)}
    costs = {}
    curve = []
    for n in range(limit):
        assert sum(mass.values()) == 1 and max(map(abs, mass)) <= n
        for d in mass.keys() - costs.keys():
            costs[d] = current_costs(table[rho, prior, d], triples)
        curve.append(weighted((prob, costs[d]) for d, prob in mass.items()))
        after = defaultdict(int)
        for d, prob in mass.items():
            for delta, chance in steps.items():
                after[d + delta] += prob * chance
        mass = after
    return curve


def deployment(curve, b, horizon=T):
    # A batch of length k scores k fresh requests at the same released count.
    return weighted((min(b, horizon - n), curve[n]) for n in range(0, horizon, b))


def row(rho, prior, b, world, costs, horizon=T):
    errors = {arm: costs[arm][0] for arm in ARMS}
    extra = {arm: costs[arm][1] for arm in ARMS}
    assert extra["One"] == 0 and extra["Add"] == horizon
    assert costs["Skip"] == costs["SkipFee"] and 0 <= extra["Skip"] <= horizon
    bills = {arm: errors[arm] + READ * extra[arm] + (FEE if arm in ("Add", "SkipFee") else 0)
             for arm in ARMS}
    gain = bills["One"] - bills["Add"]
    if world == "mean":
        assert bills["SkipFee"] <= bills["Add"] and bills["Skip"] <= bills["One"]
    return dict(rho=str(rho), prior=str(prior), b=b, world=world, updates=(horizon - 1) // b,
                one_error=errors["One"], add_error=errors["Add"], skip_error=errors["Skip"],
                skip_reads=horizon + extra["Skip"], one_bill=bills["One"], add_bill=bills["Add"],
                skip_bill=bills["Skip"], skip_fee_bill=bills["SkipFee"], one_minus_add=gain,
                break_even_fee=gain + FEE, add_minus_skip=bills["Add"] - bills["Skip"],
                add_minus_skip_fee=bills["Add"] - bills["SkipFee"],
                result="buy" if gain > 0 else "keep" if gain < 0 else "tie")


def grid(table):
    for r in SIGNALS:
        clock_check(r)
    setups = [(r, HALF, range(1, T + 1)) for r in SIGNALS]
    setups.extend((Q(3, 4), pi, (T,)) for pi in EXTRA_PRIORS)
    for rho, pi, batches in setups:
        curves = {w: profile(table, rho, pi, w, T if pi == HALF else 1) for w in ("I", "S")}
        for b in batches:
            totals = {w: deployment(curve, b) for w, curve in curves.items()}
            totals["mean"] = weighted([(pi, totals["I"]), (1 - pi, totals["S"])])
            for w, costs in totals.items():
                yield row(rho, pi, b, w, costs)


def display(value):
    if not isinstance(value, Q):
        return value
    with localcontext() as ctx:
        ctx.prec = 40
        return format(Decimal(value.numerator) / Decimal(value.denominator), ".12f")


def write(rows, stream):
    writer = csv.DictWriter(stream, fieldnames=rows[0].keys(), lineterminator="\n")
    writer.writeheader()
    for item in rows:
        writer.writerow({k: display(v) for k, v in item.items()})


if __name__ == "__main__":
    if not __debug__:
        raise SystemExit("Run with assertions enabled")
    write(list(grid(verified())), sys.stdout)
