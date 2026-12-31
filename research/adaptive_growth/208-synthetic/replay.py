"""Price the unmodified team policy before any positional optimization."""
from fractions import Fraction as F
from hashlib import sha256
from itertools import product
from pathlib import Path
import sys

HERE = Path(__file__).resolve().parent
OLD = HERE.parent/"196-synthetic"
if not __debug__:
    raise RuntimeError("enable assertions")
for line in (HERE/"inputs.sha256").read_text().splitlines():
    digest, name = line.split()
    assert sha256((HERE.parent/name).read_bytes()).hexdigest() == digest
sys.path.insert(0, str(OLD))
import design as prior
from design import UNIT, Q, G, DAYS, FEE
from score import dec, interval

BLOCKS = (1, 2, 4, 8, 16, 32, 64)
ERROR = F(10**8, Q)


def turns(b):
    return [(i, t) for first in range(1, 65, b) for i in G for t in range(first, first+b)]


def extra(b):
    order = [i for i, _ in turns(b)]
    changes = sum(i != j for i, j in zip(order, order[1:]))
    assert changes == 192//b-1
    return changes-2


def endpoints(line):
    return tuple(map(F, line.split("[")[1].split("]")[0].split(", ")))


def controls(rows):
    public = F(rows[3, 3][0], Q)+3*FEE
    published = (HERE.parent/"172-synthetic"/"results.txt").read_text()
    lo, hi = endpoints(published.split("optimal bill ")[-1])
    assert lo <= public <= public+ERROR <= hi
    private = (HERE.parent/"184-synthetic"/"bounds.txt").read_text()
    left, right = endpoints(private.split("private optimum ")[1])
    assert hi < left < right
    base = 3*(F(rows[1, 0][0], Q)+FEE)
    assert base == 3*(F(rows[1, "binding"][0], Q)+FEE)
    return base, public, left, right


def evaluate(b, streams):
    # At most three potential requests per pair. Before the current turn,
    # the three counts are independent on the paths assuming every grant.
    hist = [[UNIT, 0, 0, 0] for _ in G]
    win = [{} for _ in G]
    paid, earned = [0]*3, [0]*3
    for i, t in turns(b):
        if t == 1:
            continue
        a, c = (hist[j] for j in G if j != i)
        row = streams[i][t]
        for g in G:
            w = sum(a[j]*c[k] for j in G for k in G if j+k+g < 3)
            win[i][t, g] = w
            p, x = row.get((g, 1), (0, 0))
            paid[i] += p*w
            earned[i] += x*w
        before, after = [0]*4, [0]*4
        for (g, ask), (p, _) in row.items():
            before[g] += p
            after[g+ask] += p
        assert before == hist[i]
        hist[i] = after
    end = [0]*4
    for x, y, z in product(range(4), repeat=3):
        end[max(0, 3-x-y-z)] += hist[0][x]*hist[1][y]*hist[2][z]
    den = UNIT**3
    assert sum(end) == den and sum(paid) == sum((3-j)*p for j, p in enumerate(end))
    return [F(n, den) for n in paid], F(sum(earned), den*Q), [F(p, den) for p in end], win


def report(b, streams, rows):
    base, public, left, right = controls(rows)
    counts, gain, end, _ = evaluate(b, streams)
    bill = base-gain
    # The exact ordinary component is independently rebuilt in the audit.
    ordinary = F((OLD/"verification.txt").read_text().splitlines()[1].split()[2])+F(9, 16)
    loss = bill-ordinary-3*FEE-sum(counts)/3
    delta = public-bill
    n = extra(b)
    print("b", b, "extra", n, "grants", *map(dec, counts))
    print("exit", *map(dec, end), "loss", dec(loss, 9), "spot", dec(sum(counts)/3))
    print("bill", interval(bill-ERROR, bill+ERROR, 16))
    print("saving", interval(delta-ERROR, delta+ERROR, 16), "per change",
          interval((delta-ERROR)/n, (delta+ERROR)/n, 18) if n else "undefined")
    if b == 64:
        assert bill+ERROR >= left
        print("excess over private", interval(bill-right-ERROR, bill-left+ERROR))
    return bill


def main():
    assert extra(1) == 189
    print("public diagnostic", *(F(v)/extra(1) for v in
          ("0.000007926756431534", "0.000007926756432535")))
    _, _, rows, _, _, _, _, policies, streams = prior.verify()
    assert policies[0] == policies[1] == policies[2]
    print("ordinary 2.158816112638 fees 0.024")
    for b in BLOCKS:
        bill = report(b, streams, rows)
        if b == 1:
            lo, hi = endpoints((OLD/"results.txt").read_text().split("feasible bill ")[-1])
            assert lo <= bill-ERROR <= bill+ERROR <= hi


if __name__ == "__main__":
    main()
