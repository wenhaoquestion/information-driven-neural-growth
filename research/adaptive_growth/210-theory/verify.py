"""Use ordered signs and both contract prices at once. No price solver import."""
import csv
import importlib.util
from collections import defaultdict
from fractions import Fraction as Q
from hashlib import sha256
from itertools import product
from pathlib import Path

if not __debug__:
    raise RuntimeError("Enable assertions")
HERE = Path(__file__).resolve().parent
PREV = HERE.parent/"198-theory"
assert sha256((PREV/"verify.py").read_bytes()).hexdigest() == (
    "a92c5a84680404a0044e0a96d188289a05ec935183c2c5f4b2740a229ae9fe40")
assert sha256((PREV/"certificate.csv").read_bytes()).hexdigest() == (
    "835ebf1c7a0edd30c46225cd2006339cdf9f687cdd2def009a76b0cb6486be0f")
spec = importlib.util.spec_from_file_location("released", PREV/"verify.py")
old = importlib.util.module_from_spec(spec)
spec.loader.exec_module(old)
raw, svc, close = old.raw, old.svc, old.close
L, w, P, fee, half, H = old.L, old.w, old.P, old.fee, old.half, old.H
cells, flags, W, M = old.cells, old.flags, old.W, old.M
d = Q(1, 128)
p, n = 2*H+L*d, H-L*d


def guessing():
    # Enumerate every deterministic terminal decision, allowing ties.
    base = ((32, 16, 8, 8, 192), (34, 14, 7, 9, 192))
    assert all(sum(x) == 256 for x in base)
    def best(audit):
        choices = [0, 1, 2, 3, 4] if audit else [0, 1, 0, 1, 2]
        return max(Q(sum(base[g[k]][i] for i, k in enumerate(choices)), 512)
                   for g in product(flags, repeat=max(choices)+1))
    a, b = map(best, flags)
    assert (a, b, (a+b)/2) == (Q(257, 512), Q(259, 512), Q(129, 256))
    print("Guessing success: 257/512, 259/512, 129/256.")


def read():
    rows = defaultdict(dict)
    with (HERE/"certificate.csv").open() as f:
        for mode, key, lo, hi in list(csv.reader(f))[1:]:
            assert key not in rows[mode] and 0 <= Q(hi)-Q(lo) <= Q(2, 10**16)
            rows[mode][key] = (Q(lo)+Q(hi))/2
    assert set(rows) == {"advance", "hidden", "fixed", "single"}
    return rows


def split_bits(row):
    # The hidden-bit test can use fresh coins in each group.
    row.update(p1=p/8, n1=n/8, d1=d/8, ratio=1, audit1=row["audit0"])
    for key in ("e", "m"):
        total = row[key+"0"]
        row[key+"1"] = total*Q(3, 4)
        row[key+"0"] = total/4
    for r in flags:
        row[f"Vwarn{r}"] = row[f"Vclear{r}"]


def test(row, hidden=False):
    tests = [old.transport(row, r, False) for r in flags]
    full = [old.reports(joint) for joint in tests]
    if hidden:
        for report in full:
            # Marginalize the bit before pricing. Split the resulting
            # masses by an independent label only for the common API.
            for a, o in product(flags, cells):
                total = sum(report[l, o, a] for l in flags)
                assert report[1, o, a] == (Q(3, 4) if a else Q(1, 8))*total
                for l in flags:
                    report[l, o, a] = W[l]*total
    return tests, old.post(full)


def prices(means, fixed):
    # Optimize after each ordered observation. Average whole contracts
    # before taking their maximum separately for each bit and raw group.
    values = {}
    for l, j, checked in product(flags, range(3), flags):
        cost = mass = Q(0)
        for o in cells:
            for a in (flags if checked else (None,)):
                if (l, o, a) in means:
                    prob, t = means[l, o, a]
                    assert 0 <= t < Q(63, 100)
                    cost += prob*svc.decision(t, fixed, False)[j]
                    mass += prob
        assert mass == W[l]
        values[l, j, checked] = svc.decision(L, fixed, False)[j]-cost/mass
    return values


def check_contracts(row, means, mode):
    values = prices(means, mode == "fixed")
    for l in flags:
        for a in flags:
            close(values[l, 2, a], fee+a*row["price"])
            close(values[l, 0, a], 0)
            assert values[l, 1, a] < fee
        close(values[l, 1, 1], row["small0" if mode == "hidden" else f"small{l}"])
    if mode == "advance":
        # Detect replacing an advance choice with a late upgrade.
        gains = []
        for l in flags:
            cost = 0
            for o in cells:
                skip = means[l, o, None]
                bare = skip[0]*svc.decision(skip[1], False, False)[2]
                both = sum(mass*(row["price"]+svc.decision(t, False, False)[2])
                           for (b, obj, a), (mass, t) in means.items()
                           if b == l and obj == o and a is not None)
                cost += min(bare, both)
            gains.append(svc.decision(L, False, False)[2]-cost/W[l]-fee)
        assert min(gains) > 0
        print("Moving the maximum inside the vote sum gives positive test gains",
              *(g.bounds(9) for g in gains))


def single_contract(row):
    for combo in product(flags, repeat=2):
        law = dict(p1=W[1]*p, n1=W[1]*n, d1=W[1]*d, m0=M[0]/2, m1=M[1]/2)
        for l, a in enumerate(combo):
            law[f"e{l}"] = Q(0) if a else W[l]*d/2
        _, means = test(law)
        gross = prices(means, False)
        for l, a in enumerate(combo):
            for k in flags:
                assert gross[l, 1, k] < fee
                close(gross[l, 0, k], 0)
            if a:
                close(gross[l, 2, 1], row["price"]+fee)
            else:
                close(gross[l, 2, 0], row[f"bare{l}"])
                close(gross[l, 1, 1], row[f"small{l}"])
                assert gross[l, 2, 0] < fee
    print("All four warning-dependent single-contract assignments checked.")


def plan(row, means, fixed):
    policy = {}
    for l, i in product(flags, (-1, 0, 1)):
        prob = row["ratio"] if l else 1
        z = row[f"z{l}"]
        audit = row[f"audit{l}"]
        fits = [(L, z)]*3
        if i:
            fits = []
            for a in (None, 0, 1):
                mean = means[l, (1, i), a][1]
                single = int(mean > L)
                assert single == int((i == 1) != (a == 1))
                fits.append((L if fixed else mean, single))
        policy[l, i] = prob, audit, fits
    # No choice to change the contract on a zero product.
    for l in flags:
        assert len({policy[l, i][:2] for i in (-1, 0, 1)}) == 1
    return policy


def orientation():
    probes = raw.current(half, L)
    smallest = min(sum(x) for x in probes.values())
    assert smallest == Q(1, 1024)
    for _, q in raw.STATES:
        for r in (0, half, L, 1):
            # Conditional on both votes and either service source, the
            # sign used to assign the contract is still fair.
            table = defaultdict(Q)
            for (o, v), pair in raw.current(q, r).items():
                for s, p0 in enumerate(pair):
                    table[raw.vote(o), raw.vote(v), s, o[0]] += p0
            for i, j, s in product((-1, 0, 1), (-1, 0, 1), flags):
                assert table[i, j, s, -1] == table[i, j, s, 1]
    print("Smallest prepayment mass", smallest*W[1], "and conditional sign balance checked.")


def exercise(row, mode):
    if mode == "hidden":
        split_bits(row)
    tests, means = test(row, mode == "hidden")
    check_contracts(row, means, mode)
    policy = plan(row, means, mode == "fixed")
    old.endpoint(row, policy, tests, mode)
    old.population_check(row, policy)
    eps = Q(1, 10000)
    tau = 4*eps/P
    total = audited = 0
    for l in flags:
        rate, t, _ = policy[l, 1]
        assert 0 < 2*tau*rate*max(t, 1-t) < 1
        total += W[l]*rate
        audited += W[l]*rate*t
    close(total, row["take"])
    close(audited, row["checked"])
    for r in (0, half, L, 1):
        law = old.prev.blend(*tests, r)
        at_price = old.saving(policy, row, law, row["price"], half, r, tau)
        for c in (0, fee, row["price"]+Q(1, 10**6)):
            gain = old.saving(policy, row, law, c, half, r, tau)
            extra = P*tau*audited*(row["price"]-c)
            close(gain-at_price, extra)
            if c <= fee:
                assert gain >= extra-P*tau*r*(1-r)-old.tol
                assert old.history.base(half, r)-gain-raw.informed(2, r) < old.history.regret
            elif r in flags:
                assert gain < 0
    print(mode, "ordered costs, common test, endpoint envelope, 8 populations and price perturbations pass.")


def main():
    guessing()
    orientation()
    old.controls()
    released = old.read()
    rows = read()
    for mode in ("all", "select"):
        row = released[mode]
        tests, means = test(row)
        old.optimal(row, mode, means)
        old.endpoint(row, old.plans(row, mode, means), tests, mode)
    single_contract(rows["single"])
    close(released["all"]["price"], rows["single"]["price"])
    for mode in ("advance", "hidden", "fixed"):
        exercise(rows[mode], mode)
    assert (released["all"]["price"] < fee < rows["fixed"]["price"]
            < rows["hidden"]["price"] < rows["advance"]["price"] < released["select"]["price"])
    print("At audit fee 0.01 mandatory ties, advance and late verification improve.")


if __name__ == "__main__":
    main()
