"""Build stationary policies from the public law. No losses computed here."""
from hashlib import sha256
import json
from pathlib import Path

ROOT = Path(__file__).resolve().parent
T = 64
M = (*range(1, 13), 14, 16, 20, 24)
# Rows in I,S, in sixteenths. Order match/miss or agree/favor X/favor Z.
LAW = {"X": ((14, 8), (2, 8)), "Z": ((8, 14), (8, 2)),
       "B": ((8, 8), (7, 1), (1, 7))}
EXAMPLE = (1, 1, 2, 0, 0, 1)


def specs():
    yield EXAMPLE
    for m in M:
        for u, ds, jumps, radii in [(1, (2, 3), range(2, 6), range(3)),
                                    (2, (4, 5, 6), range(5, 9), range(4))]:
            for d in ds:
                for e in range(d+1):
                    yield m, u, d, e, -1, 0  # one port
                    for r in radii:
                        for s in jumps:
                            if r < s <= m:
                                yield m, u, d, e, r, s


def graph(key):
    m, u, d, e, r, s = key
    rows = []
    for i in range(-m, m+1):
        if abs(i) <= r:
            act, targets = "B", (i, i+s, i-s)
        else:
            sign = 1 if i >= 0 else -1
            step = e if abs(i) == m else d
            act = "X" if sign == 1 else "Z"
            targets = i+sign*u, i-sign*step
        rows.append((act, tuple(m+min(m, max(-m, j)) for j in targets)))
    return rows


def fit(key):
    """Pool visit weights for each world in units of 16**(-T)."""
    rows = graph(key)
    n = len(rows)
    prior = 16**T
    active = [(0, 0)] * n
    active[key[0]] = (prior, prior)
    left, right = [0]*n, [0]*n
    transitions = [[(j, *pair) for j, pair in zip(targets, LAW[act], strict=True)]
                   for act, targets in rows]
    for _ in range(T):
        x, z = [0]*n, [0]*n
        for i, (a, b) in enumerate(active):
            if not a:
                continue
            left[i] += a
            right[i] += b
            for j, l, h in transitions[i]:
                x[j] += (a*l) >> 4
                z[j] += (b*h) >> 4
        active = list(zip(x, z))
    assert sum(left) == sum(right) == T*prior
    table = []
    for (act, targets), a, b in zip(rows, left, right):
        if not a+b:
            a = b = 1
        # Predict (cx X + cz Z) / den. Zero weight for a skipped sign.
        table.append((act, targets, 3*a if act != "Z" else 0,
                      3*b if act != "X" else 0, 4*(a+b)))
    return table


def build():
    h = sha256()
    machines = {}
    for key in specs():
        assert key not in machines
        rows = fit(key)
        machines[key] = rows
        line = json.dumps([key, rows], separators=(",", ":")) + "\n"
        h.update(line.encode())
    receipt = {path: sha256((ROOT/path).read_bytes()).hexdigest()
               for path in ("PROTOCOL.md", "machines.py")}
    receipt.update(controllers=len(machines), slots=sum(map(len, machines.values())),
                   tables=h.hexdigest())
    return receipt, machines


def verified():
    if not __debug__:
        raise RuntimeError("enable assertions")
    receipt, machines = build()
    if receipt != json.loads((ROOT/"seal.json").read_text()):
        raise ValueError("seal mismatch")
    return machines


if __name__ == "__main__":
    print(json.dumps(build()[0], indent=2, sort_keys=True))
