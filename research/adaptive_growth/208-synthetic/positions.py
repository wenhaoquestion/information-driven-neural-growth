"""Design position-specific strategies against fixed rival streams."""
from fractions import Fraction as F
from hashlib import sha256
import json
from replay import HERE, BLOCKS, G, UNIT, Q, turns, prior, controls


def prices(b, who, events):
    # Remove 'who'. Each remaining event has an unconditional rank among
    # those two streams. A focal request displaces a later event of rank 3-g.
    hist = [[0]*4 for _ in G]
    others = [i for i in G if i != who]
    for i in others:
        for (g, a), (p, _) in events[i][64].items():
            hist[i][g+a] += p
    later, result = [0]*3, {}
    for i, t in reversed(turns(b)):
        if t == 1:
            continue
        if i == who:
            a, c = (hist[j] for j in others)
            for g in G:
                w = sum(a[j]*c[k] for j in G for k in G if j+k+g < 3)
                result[t, g] = 6*w, 6*later[g], None
            continue
        j = 3-i-who
        for (k, a), (p, x) in events[i][t].items():
            if a:
                hist[i][k+1] -= p
                hist[i][k] += p
                for g in range(3-k):
                    later[g] += x*hist[j][2-g-k]
    assert all(hist[i] == [UNIT, 0, 0, 0] for i in others)
    return result


def design(data, b):
    graph, _, _, model, gains, empty, _, frozen, copies = data
    team, streams, updates = list(frozen), list(copies), []
    for _ in range(3):
        changed = []
        for i in G:
            cost = prices(b, i, streams)
            before = prior.marginal(streams[i], cost)
            policy, value = prior.response(graph, model, gains, empty, cost)
            if value > before+10**8:
                candidate = prior.stream(graph, gains, empty, policy)
                assert abs(prior.marginal(candidate, cost)-value) < 10**8
                team[i], streams[i] = policy, candidate
                changed.append(i+1)
        updates.append(changed)
        if not changed:
            break
    return dict(sweeps=updates, positions=list(map(prior.key, team))), team, streams


def build():
    data = prior.verify()
    rows = data[2]
    base, public, _, _ = controls(rows)
    isolated = base-3*F(rows[1, 0][0]-rows[1, 3][0], Q)
    assert isolated < public < isolated+F(rows[1, 3][3]-10**8, Q)
    header = {f: sha256((HERE/f).read_bytes()).hexdigest() for f in
              ("PROTOCOL.md", "inputs.sha256", "replay.py", "unchanged.txt", "positions.py")}
    positions, policy, events = {}, {}, {}
    for b in BLOCKS:
        positions[str(b)], policy[b], events[b] = design(data, b)
    return dict(files=header, inherited=prior.key(data[7][0]), rules=positions), data, policy, events


if __name__ == "__main__":
    print(json.dumps(build()[0], sort_keys=True, indent=2))
