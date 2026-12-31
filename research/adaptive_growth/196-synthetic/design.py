"""Seal unilateral team improvements using independent potential request streams."""
from collections import defaultdict
from fractions import Fraction as F
from hashlib import sha256
from itertools import product
from pathlib import Path
import json
import sys

HERE = Path(__file__).resolve().parent
if not __debug__:
    raise RuntimeError("enable assertions")
for line in (HERE/"inputs.sha256").read_text().splitlines():
    digest, name = line.split()
    assert sha256((HERE.parent/name).read_bytes()).hexdigest() == digest
sys.path.insert(0, str(HERE.parent/"172-synthetic"))
import seal as ref
from seal import Q, FEE, SPOT, c, plan

OPEN = ["NXM", "RBZ"]
DAYS = range(2, 65)
G = range(3)
UNIT = 4096*16**63


def prepare():
    graph, codes, rows = ref.verify()
    assert rows[1, 3][1] == [OPEN] and rows[1, 0][1][0] == OPEN
    # Each use replaces optimal single-sign service followed by no more uses.
    model, gains, empty, seed = {}, {}, {}, {}
    for s in (0, -1):
        model[s] = c.model(graph, s)
        after = [0]*graph[1][-1]
        for t in reversed(DAYS):
            empty[s, t] = codes[1, s, t, "N"]
            now, gain = [], []
            for idx, node in enumerate(model[s][:graph[1][t]]):
                x, z, both = c.costs(node, after)
                assert (x, z)[empty[s, t][idx]] == min(x, z)
                now.append(min(x, z))
                gain.append((min(x, z)-both-SPOT, abs(x-z)))
            gains[s, t] = gain
            after = now
            for g in G:
                # Use the best depleted single whenever declining to apply.
                seed[s, t, g] = bytes(r == 2 for r in codes[1, s, t, 3-g])
    return graph, codes, rows, model, gains, empty, seed


def start(graph):
    hist = defaultdict(lambda: [0, 0])
    for l, r, i, j in c.ROWS[0]:
        for u, v, s, a, b in plan.messages(OPEN[1], "common"):
            cell = hist[s, graph[2][i+a, j+b], 0]
            cell[0] += 9*l*u*(UNIT//4096)
            cell[1] += 7*r*v*(UNIT//4096)
    return hist


def stream(graph, gains, empty, policy):
    # Unconditional mass and mass times gain for each (previous count, attempt).
    hist, daily = start(graph), {}
    for t in DAYS:
        nxt = defaultdict(lambda: [0, 0])
        events = defaultdict(lambda: [0, 0])
        for (s, idx, g), (x, z) in hist.items():
            ask = int(g < 3 and policy[s, t, g][idx])
            cell = events[g, ask]
            cell[0] += x+z
            if ask:
                cell[1] += (x+z)*gains[s, t][idx][0]
            r = 2 if ask else empty[s, t][idx]
            i, j = graph[0][idx]
            assert x%16 == z%16 == 0
            for a, b, di, dj in c.ROWS[r]:
                dst = nxt[s, graph[2][i+di, j+dj], g+ask]
                dst[0] += x//16*a
                dst[1] += z//16*b
        assert sum(v[0] for v in events.values()) == UNIT
        daily[t] = dict(events)
        hist = nxt
    return daily


def rivals(left, right):
    # Probability of success and expected displaced gain, both unconditional.
    # Divide all weights by 6*UNIT**2. Gains also have scale Q.
    result, later = {}, [0]*3
    for t in reversed(DAYS):
        for g in G:
            rank = 3-g
            success = survival = same = at_rank = 0
            for ((i, a), (p, x)), ((j, b), (q, y)) in product(
                    left[t].items(), right[t].items()):
                need = rank-i-j
                if need >= 0:
                    survival += 6*p*q
                if need <= 0:
                    continue
                count = a+b
                success += (6*min(need, count+1)//(count+1))*p*q
                if need <= count:
                    mass = (x*q+y*p)*(6//count)
                    at_rank += mass
                    same += mass*need//(count+1)
            assert 0 < success <= survival <= 6*UNIT**2
            result[t, g] = success, later[g]+same, survival
            later[g] += at_rank
    return result


def response(graph, model, gains, empty, prices):
    # Maximize the change from leaving the rival streams alone. A later
    # check can bound the improvement possible by changing the single sign.
    policy, roots = {}, {}
    norm = 6*UNIT**2
    for s, nodes in model.items():
        after = [[0]*graph[1][-1] for _ in range(4)]
        for t in reversed(DAYS):
            now = []
            for g in G:
                w, h, _ = prices[t, g]
                prob, displaced = w*Q//norm, h//norm
                keep, buy = after[g], after[g+1]
                values, code = [], bytearray()
                for idx, node in enumerate(nodes[:graph[1][t]]):
                    a, b, m, _, _, _, xp, xm, zp, zm, same, bx, bz = node
                    if empty[s, t][idx] == 0:
                        wait = ((14*a+8*b)*keep[xp]+(2*a+8*b)*keep[xm])//(16*m)
                    else:
                        wait = ((8*a+14*b)*keep[zp]+(8*a+2*b)*keep[zm])//(16*m)
                    ask = prob*gains[s, t][idx][0]//Q-displaced
                    ask += (8*m*buy[same]+(7*a+b)*buy[bx]+(a+7*b)*buy[bz])//(16*m)
                    code.append(ask > wait)
                    values.append(max(ask, wait))
                policy[s, t, g] = bytes(code)
                now.append(values)
            after = now+[after[3]]
        roots[s] = after[0]
    return policy, sum((x+z)*roots[s][k] for (s, k, _), (x, z) in start(graph).items())//UNIT


def marginal(events, prices):
    return sum(x*prices[t, g][0]-p*prices[t, g][1]
               for t, row in events.items() for (g, a), (p, x) in row.items() if a)//(6*UNIT**3)


def key(policy):
    return sha256(b"".join(policy[s, t, g] for s in (0, -1) for t in DAYS for g in G)).hexdigest()


def build():
    graph, codes, rows, model, gains, empty, seed = prepare()
    team, history = [seed]*3, []
    streams = [stream(graph, gains, empty, seed)]*3
    cache = {}
    for sweep in range(3):
        improved = False
        for who in G:
            others = [i for i in G if i != who]
            prices = rivals(*(streams[i] for i in others))
            pair = tuple(sorted(key(team[i]) for i in others))
            if pair not in cache:
                cache[pair] = response(graph, model, gains, empty, prices)
            option, val = cache[pair]
            before = marginal(streams[who], prices)
            if val > before+10**8:
                updated = stream(graph, gains, empty, option)
                assert abs(marginal(updated, prices)-val) < 10**8
                streams[who], team[who] = updated, option
                improved = True
            history.append(key(team[who]))
        if not improved:
            break
    seal = dict(files={f: ref.digest(HERE/f) for f in ("design.py", "PROTOCOL.md", "inputs.sha256")},
                control=ref.digest(HERE.parent/"172-synthetic"/"seal.json"),
                opening=OPEN, seed=key(seed), updates=history, final=list(map(key, team)))
    return seal, (graph, codes, rows, model, gains, empty, seed, team, streams)


def verify():
    seal, data = build()
    assert seal == json.loads((HERE/"policy.json").read_text())
    return data


if __name__ == "__main__":
    print(json.dumps(build()[0], indent=2, sort_keys=True))
