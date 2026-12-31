"""Round 011. Integer delivery calculation and checks on reviewed Git blobs."""

import csv
import hashlib
import json
import re
import subprocess
from collections import defaultdict
from fractions import Fraction as Q
from itertools import product
from pathlib import Path


PINS = {
    153: ("40c57d76e6c63bf8a38df93a97d562f4f5edc95f", "152-synthetic"),
    154: ("fcb2e1f69fb5ad6472bff910a5afa2973e3986c1", "151-formal"),
    155: ("418e4b1d8926095df76771ca913fa6b11360dbef", "149-theory"),
    156: ("330d09ddecacf4e8a194c702cfc21f33733938de", "150-mechanism"),
    157: ("47f1987eef91279714ec904dfca8a2ed98b9d22e", "148-discovery"),
}


def blob(pr, name):
    head, folder = PINS[pr]
    return subprocess.check_output(
        ["git", "cat-file", "blob", f"{head}:research/adaptive_growth/{folder}/{name}"],
        cwd=Path(__file__).resolve().parent,
    )


def table(pr, name):
    return json.loads(blob(pr, name), parse_float=Q)


def lines(pr, name):
    return blob(pr, name).decode().splitlines()


S = 1 << 120
FEE = Q(1, 125)
# X match, X miss, Z match, Z miss. Encode odds multiplier 7^i 4^j by 256i+j.
X, Y, Z, W = 255, -1, -255, 1
SINGLE = (X, Y, Z, W)
ALL = SINGLE + (0, 256, -256)


def expand(steps):
    layers = [{X, Y}]  # First read is always X. Next action is on request 2.
    for _ in range(62):
        layers.append({k+h for k in layers[-1] for h in steps})
    return layers


def state(k, b):
    i = (k+128)//256
    j = k-256*i
    assert abs(i) <= 63 and abs(j) <= 63
    # B sends one on a Z win. Weight by its likelihood and the source prior.
    x = 9*(1 if b else 15)*7**max(0, i)*4**max(0, j)
    z = 7*(7 if b else 9)*7**max(0, -i)*4**max(0, -j)
    denom = 16*(x+z)**2
    risk = lambda v: S + (-9*S*v)//denom
    return (risk(x*x), risk(z*z), risk(x*x+z*z)+5*S//32,
            7*x+4*z, x+4*z, 4*x+7*z, 4*x+z, 7*x+z, x+7*z, 8*(x+z))


def one_sign(k, row, future):
    rx, rz, _, a, b, c, d, _, _, norm = row
    return min(rx+(a*future[k+X]+b*future[k+Y])//norm,
               rz+(c*future[k+Z]+d*future[k+W])//norm)


def build():
    """Cache the installed solution and both order branches, independently of p."""
    pre, post = expand(SINGLE), expand(ALL)
    grids = []
    mass = {}
    for bit in (0, 1):
        states = {k: state(k, bit) for k in post[-1]}
        nxt = defaultdict(int)
        stages = []
        for live, available in zip(reversed(pre), reversed(post), strict=True):
            current, choices = {}, []
            for k in available:
                row = states[k]
                dual, win_x, win_z, norm = row[2], row[7], row[8], row[9]
                delay = one_sign(k, row, nxt)
                now = min(delay, dual+(norm*nxt[k]+win_x*nxt[k+256]+win_z*nxt[k-256])//(2*norm))
                current[k] = now
                if k in live:
                    choices.append((k, row, now, delay))
            stages.append(choices)
            nxt = current
        grids.append(stages)
        for k, x, z in [(X, 7, 4), (Y, 1, 4)]:
            wx, wz = 9*x*(1 if bit else 15), 7*z*(7 if bit else 9)
            mass[bit, k] = Q(wx+wz, 2048)
            assert Q(states[k][3]-states[k][4], states[k][-1])*Q(4, 3) == Q(wx, wx+wz)
    assert [mass[b, k]*2048 for k in (Y, X) for b in (0, 1)] == [387, 205, 1197, 259]
    return grids, mass


def receiver(grid, probability, trace=None):
    """Cost in scale units from request two. None denotes binding never."""
    grids, mass = grid
    cost = Q(0)
    if probability is not None:
        num, den = probability.numerator, probability.denominator
        assert 0 <= num <= den
    for bit, stages in enumerate(grids):
        nxt = defaultdict(int)
        for t, choices in enumerate(stages):
            current = {}
            for k, row, now, delay in choices:
                v = one_sign(k, row, nxt)
                if probability is not None:
                    order = S//2+delay+num*(now-delay)//den
                    if trace is not None and not bit and (64-t, k) in ((2, X), (2, Y), (3, X+Y), (3, Y+Z), (4, Y+Z+W)):
                        rx, rz, _, a, b, c, d, _, _, norm = row
                        ex = rx+(a*nxt[k+X]+b*nxt[k+Y])//norm
                        ez = rz+(c*nxt[k+Z]+d*nxt[k+W])//norm
                        trace[64-t, k] = (Q(v-order, S), Q(ex-ez, S))
                    v = min(v, order)
                current[k] = v
            nxt = current
        cost += sum(mass[bit, k]*nxt[k] for k in (X, Y))
    return cost/S


def bounds(saving):
    # At most two floors per read and one more at the single delivery draw.
    return saving-Q(128, S), saving+Q(128, S)


def bracket(row):
    a, b = re.findall(r"\[([^\]]+)\]", row)[0].split(",")
    return Q(a), Q(b)

def delivery():
    seal = table(153, "seal.json")
    for name, digest in seal["files"].items():
        assert hashlib.sha256(blob(153, name)).hexdigest() == digest
    rows = lines(153, "results.txt")
    fixed, instant, delay = [next(row for row in rows if row.startswith(label+" 59."))
                             for label in ("fixed", "immediate", "delayed")]
    for row in [fixed, instant, delay]:
        loss, orders, rents, uses, entry, bits, rc, oc, uc, fees, gross, fee, paid = map(Q, row.split()[1:])
        assert max(abs(rc-9*rents/32), abs(oc-orders/2), abs(uc-5*uses/32),
                   abs(fees-entry-bits-rc-oc-uc), abs(loss+fees-gross), abs(gross+fee-paid)) < Q(4, 10**12)
    assert fixed.split()[1:-2] == delay.split()[1:-2]
    gross = bracket(next(r for r in rows if r.startswith("immediate gross saving")))
    gap = bracket(next(r for r in rows if "next strict gap" in r))
    assert gross[1]-gap[0] < FEE
    early = FEE/gross[1], FEE/gross[0]
    assert Q(".82251388699") < early[0] < early[1] < Q(".82251388700")

    # Keep the p=1 stopping rule. On a slow delivery use the best pending read.
    slow = [Q(0), Q(0)]
    shared = Q(0)
    histories = rows[rows.index(next(r for r in rows if r.startswith("day posterior")))+1:]
    assert len(histories) == 208
    for row in histories:
        _, _, im, lag, mass, buy, wait, _, margin = row.split()
        assert buy.startswith("order") and wait.startswith("wait")
        assert Q(mass) == Q(im) <= Q(lag)
        shared += Q(mass)
        for i, val in enumerate(bracket(margin)):
            slow[i] += Q(mass)*val
    assert abs(shared-Q(instant.split()[2])) < Q(1, 10**12)
    policy = [(FEE-s)/(g-s) for s, g in product(slow, gross)]
    assert Q(".96225587182") < min(policy) <= max(policy) < Q(".96225587183")
    print("#153 early threshold", *map(float, early))
    print("Fast rule, slow branch", *map(float, slow), "threshold", float(min(policy)), float(max(policy)))

    grid = build()
    assert sum(len(x) for stages in grid[0] for x in stages) == 174720
    never = receiver(grid, None)
    values = {}
    for s in ("0", ".90", ".95", ".96", ".96208798412", ".96208798414", ".97", "1"):
        p = Q(s)
        trace = {}
        value = never-receiver(grid, p, trace)
        values[s] = bounds(value)
        print("After order", s, "gross", float(value), "net", float(value-FEE))
        if s in (".90", "1"):
            # On bits 10 wait with X. On 00 wait with Z, and again after a Z match.
            for key, sign in [((2, X), -1), ((2, Y), 1), ((3, Y+Z), 1)]:
                margin, read_diff = trace[key]
                assert margin < -Q(".10") and sign*read_diff > Q(".20")
            third = trace[3, X+Y][0]
            fourth, read_diff = trace[4, Y+Z+W]
            assert third > Q(".023") and read_diff < -Q(".09")
            assert fourth < -Q(".008") if s == ".90" else fourth > Q(".005")
            print("Wait minus order on request 3 and 4 examples", float(third), float(fourth))
    assert values["0"][0] <= 0 <= values["0"][1]
    assert gross[0] < values["1"][0] < values["1"][1] < gross[1]
    assert values[".96208798412"][1] < FEE < values[".96208798414"][0]
    assert values[".90"][1] < FEE < Q(".90")*gross[0]


if __name__ == "__main__":
    if not __debug__:
        raise SystemExit("Enable assertions")
    delivery()
