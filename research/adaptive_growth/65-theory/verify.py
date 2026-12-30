"""Check the saved certificates against raw signs without importing the search."""
import csv
from collections import defaultdict
from fractions import Fraction as Q
from functools import cache
from itertools import product
from pathlib import Path

HERE = Path(__file__).resolve().parent
UNIT = Q(1, 10**12)
LOW, HIGH = (1, -1), (3, 4)  # 8p-4, 8q-4
PAIRS = [(8, 0), (4, 1), (0, 2)]
MODES = ["late", "early", "optional"]


def down(value, places=6):
    unit = 10**places
    n = (value*unit).__floor__()
    assert n >= 0
    return f"{n//unit}.{n%unit:0{places}d}"


def rows(file):
    with (HERE/file).open() as f:
        return list(csv.DictReader(f))


@cache
def raw(x):
    law = defaultdict(Q)
    for X, Z, source, flip in product([-1, 1], repeat=4):
        Y = flip*(X if source == 1 else Z)
        law[X, Z, Y] += Q(4+source*x, 8)*Q(4+3*flip, 8)/4
    assert sum(law.values()) == 1 and len(law) == 8
    return law


def vote(h):
    X, Z, Y = h
    return (int(X != Z and X == Y), int(X != Z and Z == Y))


def public_check():
    events = []
    for x in [-1, 4]:
        events.append(sum(p*q for a, p in raw(x).items() for b, q in raw(x).items()
                          if {vote(a), vote(b)} == {(1, 0), (0, 1)}))
    u = (4*events[1]-events[0])/sum(events)
    assert (sum(events)/2, u) == (Q(359, 4096), Q(201, 359))
    assert 9*(4+u)**2 == Q(24117921, 128881) < 248+18*u*u == Q(32689706, 128881)


@cache
def counts(n, x):
    out = {(0, 0): Q(1)}
    for _ in range(n):
        tmp = defaultdict(Q)
        for (a, b), w in out.items():
            for h, p in raw(x).items():
                i, j = vote(h)
                tmp[a+i, b+j] += w*p
        out = tmp
    assert sum(out.values()) == 1
    return out


@cache
def law(d, state):
    p, x = state
    return {h+k: a*b for h, a in counts(d[0], p).items()
            for k, b in counts(d[1], x).items()}


def majority_check():
    # Read X on a strict plus majority, Z on minus, fair tie. Copy at unit gain.
    # Five points more than determine the cubic expected saving.
    for x in [-1, 0, 1, 3, 4]:
        wx = sum(prob*(1 if j > k else Q(1, 2) if j == k else 0)
                 for (_, _, j, k), prob in law((0, 2), (1, x)).items())
        assert 2*wx-1 == Q(9*x, 64)
        saved = 64*(1-sum(p*(wx*(X-Y)**2+(1-wx)*(Z-Y)**2)
                          for (X, Z, Y), p in raw(x).items()))
        assert saved == -16+Q(27, 16)*x*x
        if x == 0:
            assert oracle(x)-saved == Q(63, 2)
        else:
            assert oracle(x)-saved < Q(63, 2)


def direct(x, u, action):
    """Saving from direct squared losses, including optional use after installation."""
    val = Q(64)
    for (X, Z, Y), prob in raw(x).items():
        pred = Q(0)
        if action in ("X", "skip", "both"):
            pred += Q(3, 32)*(4+u)*X
        if action in ("Z", "both"):
            pred += Q(3, 32)*(4-u)*Z
        val -= 64*prob*(Y-pred)**2
    return val - {"both": Q(5, 2), "skip": Q(1, 2)}.get(action, 0)


@cache
def gain(action, x, u):
    # Quadratic interpolation in u and affine interpolation in x.
    a, b, c = (basis(action, x, i) for i in [-1, 0, 1])
    return b + u*(c-a)/2 + u*u*((a+c)/2-b)


@cache
def basis(action, x, i):
    return ((4-x)*direct(-1, i, action)+(x+1)*direct(4, i, action))/5


def menu(mode):
    return {"late": ("X", "Z", "both"), "keep": ("X", "Z"),
            "early": ("both",), "optional": ("skip", "both")}[mode]


def decide(mode, u):
    # skip reads X. Z cannot win against both on [-1,0].
    return max(menu(mode), key=lambda action: gain(action, u, u))


@cache
def oracle(x):
    return max(direct(x, x, action) for action in menu("late"))


@cache
def evaluate(d, mode, r):
    L, H = law(d, LOW), law(d, HIGH)
    rules = {}
    l, h = oracle(-1), oracle(4)
    for obs in L:
        z = (1-r)*H[obs]/(r*L[obs]+(1-r)*H[obs])
        u = 5*z-1
        act = decide(mode, u)
        rules[obs] = act, u
        l -= L[obs]*gain(act, -1, u)
        h -= H[obs]*gain(act, 4, u)
    return r*l+(1-r)*h, l-h, (l, h), rules


def bernstein(y):
    """Cubic Bernstein coefficients from observations at 0, 1/3, 2/3, 1."""
    a, b, c, d = y
    return a, (-5*a+18*b-9*c+2*d)/6, (2*a-9*b+18*c-5*d)/6, d


def interior(d, A, B):
    # Enclose every response in the bracket, even either action at a switch.
    # Each coefficient of likelihood times saving is concave in the fitted u.
    worst = Q(-1000)
    for p, left, right, outer in [(1, -1, 3, 0), (3, 1, 4, 3)]:
        xs = [left+Q(k, 3)*(right-left) for k in range(4)]
        laws = [law(d, (p, x)) for x in xs]
        floor = [Q(0)]*4
        for obs, (a, u) in A.items():
            b, v = B[obs]
            assert u >= v and min(bernstein([P[obs] for P in laws])) >= 0
            choices = [bernstein([P[obs]*gain(action, x, fit)
                                  for x, P in zip(xs, laws)])
                       for action in sorted({a, b}) for fit in (u, v)]
            floor = [old+min(col) for old, col in zip(floor, zip(*choices))]
        for action in menu("late"):
            best = bernstein([direct(x, x, action) for x in xs])
            worst = max(worst, *(r-s for k, (r, s) in enumerate(zip(best, floor))
                                  if k != outer))
    return worst


def check(row, target):
    mode = row["timing"]
    d = int(row["shifted"]), int(row["target"])
    a, b, lo, hi = (Q(row[key]) for key in ["left", "right", "lower", "upper"])
    assert 0 < a < b < 1 and b-a == hi-lo == UNIT
    va, da, ra, A = evaluate(d, mode, a)
    vb, db, rb, B = evaluate(d, mode, b)
    assert da > 0 > db
    w = -db/(da-db)
    e, f = [w*x+(1-w)*y for x, y in zip(ra, rb)]
    assert lo <= max(va, vb) <= e == f <= hi
    jump = [obs for obs in A if A[obs][0] != B[obs][0]]
    assert len(jump) == int(row["switches"])
    if jump:
        # Bound endpoint differences for either pure action throughout [a,b].
        # Every tangent gain is 12-Lipschitz in u on [-1,4] at both states.
        error = 24*max(A[o][1]-B[o][1] for o in A)
        assert len(jump) == 1 and da > error and db < -error
        # At an exact switch, the left action fraction is -D_right/(D_left-D_right).
        # Both endpoint differences vary by at most error, with the same denominator
        # bound after shifting both in the same direction.
        margin = error/(da-db)
        print(" switch", jump, "left action fraction in",
              down(w-margin, 8), down(w+margin+Q(1, 10**8), 8))
    if d == (0, 2):
        for (_, _, j, k), (action, u) in A.items():
            saved = target.pop((mode, j, k))
            read = "X" if action == "skip" else action
            assert read == saved["read"] and 0 <= u-Q(saved["u_at_left_floor"]) < UNIT
            for x in (-1, 4):
                assert gain(action, x, u) == direct(x, u, action)
        if mode == "late":
            for state, prob in [(LOW, Q(3095, 4096)), (HIGH, Q(95, 256))]:
                assert sum(p for o, p in law(d, state).items() if A[o][0] == "both") == prob
    if mode != "late":
        assert min(evaluate(d, "keep", r)[0] for r in (a, b)) > hi
    other = interior(d, A, B)
    assert other < lo, (mode, d, float(other), float(lo))
    print(mode, d, row["lower"], row["upper"], "other coefficients <", down(other+Q(1, 10000), 4))
    if mode == "late" and d == (8, 0):
        # #58, risks.csv row r=2, n=8
        assert Q("6.84332754468") <= lo <= hi <= Q("6.84332754940")
    return a, b, hi


def compare(mode, cert):
    a, b, hi = cert
    for d in PAIRS:
        for m in ([mode] if mode == "late" else [mode, "keep"]):
            if (d, m) == ((0, 2), mode):
                continue
            # The Bayes value is concave in the two-state weight.
            bound = min(evaluate(d, m, r)[0] for r in (a, b))
            assert bound > hi
            print(" alternative", d, m, "gap at least", down(bound-hi))


if __name__ == "__main__":
    if not __debug__:
        raise RuntimeError("Enable assertions")
    public_check()
    majority_check()
    table, policy = rows("bounds.csv"), rows("target.csv")
    assert [(r["timing"], int(r["shifted"]), int(r["target"])) for r in table] == [
        (m, *d) for m in MODES for d in PAIRS]
    target = {(r["timing"], int(r["plus"]), int(r["minus"])): r for r in policy}
    assert len(target) == len(policy) == 18
    for row in table:
        cert = check(row, target)
        if int(row["target"]) == 2:
            compare(row["timing"], cert)
    assert not target
    print("Verified nine continuous games, allocation gaps and public arithmetic.")
