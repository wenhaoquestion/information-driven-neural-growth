"""Build and certify the policy seal. No rollout or trajectory pricing."""
from functools import cache
from hashlib import sha256
import json
from pathlib import Path

ROOT = Path(__file__).resolve().parent
T = 64
D = 10**8
LIVE = 5*D//32
U = D << 384
# First two moves are X match and miss. Then Z match and miss, then
# disagreements favoring X and Z. Agreement with both signs keeps the state.
MOVES = ((1, -1), (0, -1), (-1, 1), (0, 1), (1, 0), (-1, 0))


@cache
def odds(i, j):
    return 7**max(i, 0)*4**max(j, 0), 7**max(-i, 0)*4**max(-j, 0)


def reflect(i, j):
    a, b = odds(i, j)
    return (i, j) if a >= b else (-i, -j)


def model():
    # Every previous layer remains reachable via a paid agreement.
    states = [(0, 0)]
    sizes = [1]
    indices = {(0, 0): 0}
    nodes = []
    for t in range(T):
        for k in range(len(nodes), sizes[t]):
            i, j = states[k]
            dst = []
            for x, y in MOVES:
                s = reflect(i+x, j+y)
                if s not in indices:
                    indices[s] = len(states)
                    states.append(s)
                dst.append(indices[s])
            a, b = odds(i, j)
            nodes.append((a, b, *dst))
        sizes.append(len(states))
    return states, sizes, nodes, indices


def choose_audits(kind, n, yes_m, no_m, yes_d, no_d, m_mass, d_mass):
    """Values are weighted by unnormalized match and difference mass."""
    if kind == "Commit":
        yes, no = yes_m + yes_d, no_m + no_d
        if abs(yes-no) < (n-1)*(m_mass+d_mass):
            raise ArithmeticError("uncertain commitment")
        return (yes, 3) if yes < no else (no, 0)
    if abs(yes_m-no_m) < (n-1)*m_mass or abs(yes_d-no_d) < (n-1)*d_mass:
        raise ArithmeticError("uncertain conditional order")
    mask = int(yes_m < no_m) + 2*int(yes_d < no_d)
    return min(yes_m, no_m) + min(yes_d, no_d), mask


def solve(data, kind, ticks):
    """One lower endpoint per belief in units of 1/U. Width < n/U."""
    _, sizes, nodes, _ = data
    c = ticks*(U//D)
    future = [0]*sizes[T]
    policy = [None]*T
    for t in reversed(range(T)):
        n = T-t
        actions = bytearray(sizes[t])
        current = []
        for k, (a, b, xm, xd, zm, zd, bx, bz) in enumerate(nodes[:sizes[t]]):
            m = a+b
            den = 16*m*m
            rx, rz = 9*a*a, 9*b*b
            match_x, miss_x = 14*a+8*b, 2*a+8*b
            match_z, miss_z = 14*b+8*a, 2*b+8*a
            mx, dx = match_x*future[xm], miss_x*future[xd]
            mz, dz = match_z*future[zm], miss_z*future[zd]
            same = m*future[k]
            xwin, zwin = (7*a+b)*future[bx], (a+7*b)*future[bz]
            if kind in ("Commit", "Select"):
                vx, ax = choose_audits(kind, n, 7*same+xwin+c*match_x, mx,
                                       same+zwin+c*miss_x, dx, match_x, miss_x)
                vz, az = choose_audits(kind, n, 7*same+zwin+c*match_z, mz,
                                       same+xwin+c*miss_z, dz, match_z, miss_z)
            else:
                vx, vz, ax, az = mx+dx, mz+dz, 0, 0
            qx = ((den-rx)*U + m*vx)//den
            qz = ((den-rz)*U + m*vz)//den
            if a == b:
                assert qx == qz and ax == az
            elif abs(qx-qz) < n:
                raise ArithmeticError("uncertain source")
            best, action = (qx, ax) if qx <= qz else (qz, 4+az)
            if kind == "Live":
                qb = ((den-rx-rz)*U + m*(8*same+xwin+zwin))//den + c
                if abs(qb-best) < n:
                    raise ArithmeticError("uncertain live read")
                if qb < best:
                    best, action = qb, 8
            current.append(best)
            actions[k] = action
        policy[t] = bytes(actions)
        future = current
    return current[0] + (0 if kind == "One" else U//2), policy


def digest(payload):
    return sha256(payload).hexdigest()


def seal(data, cuts):
    states, sizes, nodes, _ = data
    # Each state has common signed coefficients (3a,3b)/(4a+4b).
    shared = [[i, j, 3*a, 3*b, 4*(a+b), *dst]
              for (i, j), (a, b, *dst) in zip(states, nodes)]
    model_hash = digest(json.dumps([sizes, shared], separators=(",", ":")).encode())
    schedules = [("One", 0), ("Live", LIVE)]
    prices = {0, LIVE}
    for endpoints in cuts.values():
        prices.update(endpoints)
    schedules.extend((kind, c) for c in sorted(prices) for kind in ("Commit", "Select"))
    decisions, costs, hashes = {}, {}, {}
    for kind, c in schedules:
        value, table = solve(data, kind, c)
        costs[kind, c] = value
        decisions[kind, c] = table
        hashes[f"{kind}/{c}"] = digest(b"".join(table))
    for key, ends in cuts.items():
        kind, rival = key.split("/")
        target = costs[rival, 0 if rival == "One" else LIVE]
        lo, hi = ends
        assert 0 <= lo < hi <= 64*D and hi-lo <= 2
        assert costs[kind, 0]+T <= target and costs[kind, lo]+T <= target
        assert costs[kind, hi] >= target+T
    receipt = dict(sources={p: digest((ROOT/p).read_bytes())
                            for p in ("PROTOCOL.md", "plan.py", "locate.py", "two.json")},
                   model=model_hash, states=sum(sizes[:-1]), cuts=cuts, policies=hashes)
    return receipt, costs, decisions


def verify():
    if not __debug__:
        raise RuntimeError("enable assertions")
    receipt = json.loads((ROOT/"seal.json").read_text())
    data = model()
    fresh, values, policies = seal(data, receipt["cuts"])
    if fresh != receipt:
        raise ValueError("decision seal mismatch")
    return data, values, policies, receipt["cuts"]


if __name__ == "__main__":
    from locate import brackets
    if not __debug__:
        raise RuntimeError("enable assertions")
    data = model()
    endpoints = brackets(data, D, T)
    print(json.dumps(seal(data, endpoints)[0], sort_keys=True, indent=2))
