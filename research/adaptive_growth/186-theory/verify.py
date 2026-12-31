"""Read rational witnesses with no generator import. Rebuild all sign and cost laws."""
import csv
import importlib.util
from collections import defaultdict
from fractions import Fraction as Q
from functools import cache
from hashlib import sha256
from itertools import product
from pathlib import Path

if not __debug__:
    raise RuntimeError("Enable assertions")
HERE = Path(__file__).resolve().parent
LAST = HERE.parent/"174-theory"
assert sha256((LAST/"verify.py").read_bytes()).hexdigest() == (
    "8a9b3759c7448f3373b3dc756ea59bb9156b37a5a17e608666f4dc724c6d0ecb")
assert sha256((LAST/"certificate.csv").read_bytes()).hexdigest() == (
    "4a4c36fd5e238f9680d91f0459dea9d53fe215da6886e3ae968723914763d239")
spec = importlib.util.spec_from_file_location("conditional", LAST/"verify.py")
old = importlib.util.module_from_spec(spec)
spec.loader.exec_module(old)
raw, svc, L, w, P = old.raw, old.svc, old.L, old.w, old.P
half, H, fee = old.half, old.limit, old.fee
cells = tuple(product((1, -1, 0), repeat=2))
flags = (0, 1)
A, B = old.alarm
K = Q(9, 128)


@cache
def original(r):
    table = dict.fromkeys(cells, Q(0))
    for (i, j), p in raw.historical(half, r).items():
        table[raw.vote(i), raw.vote(j)] += p
    return table


def public_example():
    lo, hi = original(0), original(1)
    assert sum(abs(lo[c]-hi[c]) for c in cells)/2 == K
    for r, table in enumerate((lo, hi)):
        sent = table.copy()
        for i in (1, -1):
            j = i if r else -i
            sent[i, j] -= Q(9, 512)
            sent[i, -j] += Q(9, 512)
        assert all(sent[c] == (lo[c]+hi[c])/2 for c in cells)
        assert sent[1, 1] == Q(41, 512) and sent[1, -1] == Q(23, 512)
    print("Raw TV 9/128. Common midpoint at change mass 9/256.")


def inspect(law, r, a, u, v):
    # Include missing cells as exact zeros. No conditioning on a nonempty stratum.
    totals = defaultdict(Q)
    warnings = defaultdict(Q)
    clean, delivered = (dict.fromkeys(cells, Q(0)) for _ in range(2))
    obs = dict.fromkeys(product(flags, cells), Q(0))
    for (c, d, f), weight in law.items():
        assert weight >= 0 and f in flags and c in cells and d in cells
        totals[c, d] += weight
        warnings[c, d] += f*weight
        clean[c] += weight
        delivered[d] += weight
        obs[f, d] += weight
    assert clean == original(r) and sum(obs.values()) == 1
    for j, sign in product((0, 1), (0, 1, -1)):
        assert sum(delivered[d]-clean[d] for d in cells if d[j] == sign) == 0
    for changed, prob, size, budget in ((0, A, 1-a, u), (1, B, a, v)):
        keys = [key for key in totals if (key[0] != key[1]) == changed]
        assert sum(totals[k] for k in keys) == size
        assert sum(warnings[k] for k in keys) == size*prob
        moved = sum(max(Q(0), warnings[k]-prob*totals[k]) for k in keys)
        assert moved <= budget
    return obs


def blend(lo, hi, r):
    return {k: raw.avg(r, hi.get(k, 0), lo.get(k, 0)) for k in lo.keys() | hi.keys()}


def check_price_formulas(net, groups):
    for bit, prob in enumerate((1-A, A)):
        masses = {i: groups[bit, i][0] for i in (-1, 0, 1)}
        total = sum(masses.values())
        flagged = A+(B-A)*Q(35, 1024)
        assert total == (flagged if bit else 1-flagged)
        v = L*(1-L)*prob*K/36
        for i, p in masses.items():
            mean = groups[bit, i][1]
            assert mean == L+i*v/p and Q(485, 1000) < mean < Q(496, 1000)
        pos, neg = masses[1], masses[-1]
        n, m = Q(3, 4), Q(24, 25)
        one = 18*n*n*v*v*(1/pos+1/neg)
        two = 18*m*(1-m*L)*v+9*m*m*v*v*(1/pos+2/neg)
        assert net[bit] == [-fee, one/total-fee, two/total-fee]
    print("All six conditional price formulas match the sign losses.")


def laws():
    examples = defaultdict(dict)
    with (HERE/"laws.csv").open() as f:
        for name, rate, i, j, k, l, bit, weight in list(csv.reader(f))[1:]:
            law = examples[name, int(rate)]
            key = (int(i), int(j)), (int(k), int(l)), int(bit)
            assert key not in law and Q(weight) > 0
            law[key] = Q(weight)
    d = Q(5, 2048)
    cases = dict(least=(K/2, Q(31, 2048), 0), changed=(H, 0, d),
                 unchanged=(H, d, 0), shared=(H, d/2, d/2),
                 changed_limit=(Q(7, 128), 0, Q(5, 1024)),
                 priced=(Q(35, 1024), 1, 0))
    assert set(examples) == set(product(cases, flags))
    outputs = {}
    for name, limits in cases.items():
        laws = [examples[name, r] for r in flags]
        obs = [inspect(m, r, *limits) for r, m in enumerate(laws)]
        for r in (Q(1, 3), half, L, Q(7, 8)):
            mixed = inspect(blend(*laws, r), r, *limits)
            assert mixed == blend(*obs, r)
        assert (obs[0] == obs[1]) == (name != "priced")
        assert all(min(o.values()) > 0 for o in obs)
        net, posterior = old.prices([(0, 1-L, obs[0]), (1, L, obs[1])])
        if name != "priced":
            assert all(value == -fee for line in net.values() for value in line)
            assert all(t == L for p, t in posterior.values())
        else:
            assert all(-Q(1, 100) < max(line) < -Q(1, 200) for line in net.values())
            check_price_formulas(net, posterior)
            print("At 35/1024, best net prices by bit", *(max(net[b]).bounds(12) for b in flags))
        outputs[name] = obs
    assert outputs["changed"] == outputs["unchanged"] == outputs["shared"]
    for (bit, cell), mass in outputs["unchanged"][0].items():
        i, j = cell
        by_group = ((247, 121, 448, 896), (81, 63, 64, 128))
        col = {1: 0, -1: 1, 0: 2 if i or j else 3}[i*j]
        assert 4096*mass == by_group[bit][col]
    print("Five simultaneous erasures. All 18 outcomes matched. All six examples feasible.")
    return outputs

def rebuild(a, r, keep, changed):
    # Alternate transport: when product changes, flip only the second sign.
    joint = defaultdict(Q)
    direction = 2*r-1
    for c, weight in original(r).items():
        x, y = c
        rows = [(c, weight, keep*direction*x*y/2)]
        if x*y == direction:
            rows = [(c, weight-a/2, keep/2), ((x, -y), K/4, -changed/2),
                    ((-x, -y), a/2-K/4, changed/2)]
        for d, p, transfer in rows:
            flag = (A if c == d else B)*p+transfer
            joint[c, d, 1], joint[c, d, 0] = flag, p-flag
    return joint


def frontier():
    with (HERE/"frontier.csv").open() as f:
        grid = [tuple(map(Q, row)) for row in list(csv.reader(f))[1:]]
    assert len(set(row[:2] for row in grid)) == len(grid) == 348
    for a, v, u, high, shift in grid:
        # Invert the two warning-score inequalities independently.
        gap = max(Q(5, 8)*(K-a)-2*v, Q(7, 8)*(K-a)-a/4)
        assert u == max(Q(0), gap/2, gap-Q(7, 1024))
        assert K/2 <= a <= H and 0 <= shift <= v and 0 <= high <= u
        observations = [inspect(rebuild(a, r, h, shift), r, a, u, v)
                        for r, h in enumerate((u, high))]
        assert observations[0] == observations[1]
    print("348 budget pairs: lower bounds and alternative ordered couplings coincide.")


def challenge():
    # Fixed 1/16 change. A warning on unchanged pairs is concentrated
    # on agreements. Changes retain exactly the independent sensitivity.
    _, original_bit = old.flow(1, (1, Q(0)))
    trial = defaultdict(Q)
    for c, mass in original(1).items():
        if c[0]*c[1] == 1:
            d = c[0], -c[1]
            trial[c, d, 1], trial[c, d, 0] = H*B/2, H*(1-B)/2
            trial[c, c, 1] = (1-H)*A/2
            mass -= H/2+trial[c, c, 1]
        trial[c, c, 0] = mass
    law = inspect(trial, 1, H, 1, 0)
    for c in cells:
        assert sum(law[b, c]-original_bit[b, c] for b in flags) == 0
    assert old.probability(law, 1) == old.probability(original_bit, 1)
    row = old.data()["full"]
    score = old.service(row, Q(1, 10), half, 1)
    old.close(P*old.gain(original_bit, score), row["reduction"])
    excess = -P*old.gain(law, score)
    assert excess > 8*row["allowance"]
    print("Rounded study 178 rule at rate one. Surcharge", excess.bounds(12))


def comparisons():
    # Reconstruct the released controls, including fixed change mass at
    # the three binding rates and both endpoints of the no-change experiment.
    old.controls()
    row = old.data()["full"]
    atoms = old.price_check(row, False)
    for _, _, law in atoms:
        assert old.probability(law, 1) == Q(21, 128)
    old.deploy(row, atoms, "full")
    grid = {Q(0), half, Q(1)}
    for x in (L, row["X"], svc.prev["switch_two"]):
        grid.update(x+Q(j, 10**8) for j in (-1, 0, 1))
    for r in grid:
        W = old.prior.old.base(half, r)
        informed = raw.informed(2, r)
        assert W-informed <= old.prior.old.regret
        if r in (0, 1):
            assert W-informed == old.prior.old.regret
        if r == L:
            assert W == informed
        for p, q in raw.STATES:
            assert old.prior.old.base(q, r) <= W
            # Fixed mass H is possible even at nonfair populations.
            clean = old.prior.clean(q, r)
            assert min(clean[1, 0], clean[0, 1]) >= H/2
    print("Baseline, informed profiles, eight populations, contacts and neighbors pass.")


def score_policies():
    # Test the three separating scores separately. For the first two,
    # check a positive price as well. Use actual ordered service losses.
    # (cap, unchanged budget, changed budget, selected score, price)
    examples = ((Q(1, 32), 1, 1, 0, fee), (H, 0, 0, 1, fee),
                (Q(3, 64), 0, 1, 2, Q(0)), (Q(35, 1024), 1, 1, 0, Q(0)))
    derivative = 18*Q(24, 25)*(1-Q(24, 25)*L)
    take = Q(1, 100)
    for h, u, v, idx, cost in examples:
        left, right = A-h, A-K
        score_max, lo, hi = ((1, left, right+h),
                             (B, (B-A)*left-u-v, (B-A)*right+min(u, A*right)+v),
                             (1, (1-A)*left-u, (1-A)*right+min(u, A*right)+(1-B)*h))[idx]
        center = L*lo+(1-L)*hi
        margin = derivative*L*(1-L)*(lo-hi)-cost
        assert margin > 0
        unpaid = w+take*(w+center-score_max)/(1-take)
        assert 0 <= unpaid <= 1
        for p, q in raw.STATES:
            for r in (0, half, 1):
                x = old.prior.old.mapped(q, r)
                base = svc.baseline(2, q, r)
                for i, f in product((-1, 0, 1), flags):
                    score = (i == -1)*(1, B-f, 1-f)[idx]
                    coin = score_max-score
                    assert 0 <= coin <= 1
                    actual = base-raw.avg(take, svc.cost(2, L, coin, q, r)+cost,
                                          svc.cost(2, L, unpaid, q, r))
                    assert actual == take*(derivative*(x-L)*(center-score)-cost)
        # Check minimum of gain on each interval after adding the curvature
        # slack in the unaided regret. Concavity leaves only three endpoints.
        for x in (Q(0), L, Q(1)):
            m = lo-K*x if x <= L else hi+K*(1-x)
            gain = derivative*(x-L)*(center-m)-cost
            slack = old.prior.old.regret-old.prior.old.base(half, x)+raw.informed(2, x)
            assert slack+P*take*gain >= P*take*margin
    print("All three score policies match actual paid and unpaid bills.")


if __name__ == "__main__":
    public_example()
    laws()
    frontier()
    challenge()
    comparisons()
    score_policies()
