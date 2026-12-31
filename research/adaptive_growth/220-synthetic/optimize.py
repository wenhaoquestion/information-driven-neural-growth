"""Choose the words by backward induction. No selected-word replay here."""
from hashlib import sha256
from pathlib import Path
import json
import sys

HERE = Path(__file__).resolve().parent
GRID = HERE.parent/"208-synthetic"
if not __debug__:
    raise RuntimeError("enable assertions")


def digest(p):
    return sha256(p.read_bytes()).hexdigest()


for line in (HERE/"inputs.sha256").read_text().splitlines():
    expected, path = line.split()
    assert digest(HERE.parent/path) == expected
sys.path.insert(0, str(GRID))
from replay import prior, UNIT, Q, G, DAYS

BILLION = 10**9
SCALE = Q*UNIT**3*BILLION
TARIFFS = (0, 42)


def tables(stream):
    # laws[t] is the potential count distribution after t local requests.
    laws = [(UNIT, 0, 0, 0)]*2
    gains = [(0, 0, 0)]*2
    for t in DAYS:
        before, after, net = [0]*4, [0]*4, [0]*3
        for (g, ask), (p, x) in stream[t].items():
            before[g] += p
            after[g+ask] += p
            if ask:
                net[g] += x
        assert tuple(before) == laws[-1] and sum(after) == UNIT
        laws.append(tuple(after))
        gains.append(tuple(net))
    # For any two rival times, success weights by previous own applications.
    weights = []
    for a in laws:
        row = []
        for b in laws:
            z = a[0]*b[0]
            one = z+a[0]*b[1]+a[1]*b[0]
            two = one+a[0]*b[2]+a[1]*b[1]+a[2]*b[0]
            row.append((two, one, z))
        weights.append(row)
    return laws, gains, weights


def edge(gains, weights, t, j, k):
    a, b, c = gains[t+1]
    x, y, z = weights[j][k]
    return (a*x+b*y+c*z)*BILLION


def solve(gains, weights, rate):
    # V stores the optimal score and negative change count. The continuation
    # after advancing coordinate i uses i as its previous letter.
    toll = rate*(SCALE//BILLION)
    policy = bytearray(3*65**3)
    future = {}
    for a in range(64, -1, -1):
        layer = {}
        for b in range(64, -1, -1):
            for c in range(64, -1, -1):
                if (a, b, c) == (64, 64, 64):
                    layer[b, c] = [(0, 0)]*3
                    continue
                options = []
                for i, t, j, k in ((0, a, b, c), (1, b, c, a), (2, c, a, b)):
                    if t == 64:
                        continue
                    nxt = (future if i == 0 else layer)[b+(i == 1), c+(i == 2)]
                    v, count = nxt[i]
                    options.append((v+edge(gains, weights, t, j, k), count, -i))
                states = []
                for last in G:
                    best, count, neg = max((v-toll*(-i != last), n-(-i != last), i)
                                           for v, n, i in options)
                    states.append((best, count))
                    policy[3*((a*65+b)*65+c)+last] = -neg
                layer[b, c] = states
        future = layer
    # At the origin symmetry and lexical preference let us start with 1.
    assert len(set(future[0, 0])) == 1
    v, neg = future[0, 0][0]
    pos, last, word = [0]*3, 0, ""
    for _ in range(192):
        a, b, c = pos
        last = policy[3*((a*65+b)*65+c)+last]
        pos[last] += 1
        word += str(last+1)
    assert pos == [64]*3 and word.startswith("1")
    assert -neg == sum(i != j for i, j in zip(word, word[1:]))
    return dict(word=word, extra=-neg-2, numerator=str(v+2*toll),
                decisions=sha256(policy).hexdigest())


def build():
    data = prior.verify()
    assert data[-2][0] == data[-2][1] == data[-2][2]
    laws, gains, weights = tables(data[-1][0])
    receipt = dict(files={p: digest(HERE/p) for p in ("PROTOCOL.md", "inputs.sha256", "optimize.py")},
                   common=prior.key(data[-2][0]), scale=str(SCALE),
                   plans={str(r): solve(gains, weights, r) for r in TARIFFS})
    return receipt, data, laws, gains, weights


def verify():
    seal, *data = build()
    assert seal == json.loads((HERE/"words.json").read_text())
    return seal, *data


if __name__ == "__main__":
    print(json.dumps(build()[0], sort_keys=True, indent=2))
