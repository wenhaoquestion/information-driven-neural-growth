"""Design a private policy from entry distributions. No scoring in this file."""
from collections import Counter
from fractions import Fraction as F
from functools import cache
from hashlib import sha256
from math import lcm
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
import seal as public
from seal import c, Q, SPOT, FEE

OPEN = ["NXM", "RBZ"]
STOCK = range(4)
EPS = 4096  # in units of 1/Q
EMPTY = "N"


def opening_mean(graph, roots):
    # A sees a match/miss on X and B's test of a Z win.
    return sum((9*l*u+7*r*v)*roots[s][graph[2][i+a, j+b]]
               for l, r, i, j in c.ROWS[0]
               for u, v, s, a, b in public.plan.messages(OPEN[1], "common"))//4096


def inventory(graph, codes, prior):
    """Backward terminal-indicator values for constructing the next prior."""
    states, _, ids, _ = graph

    @cache
    def terminal(t, s, idx, k, g):
        # Return masses for end balances in each source world.
        if t == 65:
            return tuple(int(j == k) for j in STOCK)*2
        r = codes[s, t, g][idx]
        if r == 2:
            if k:
                k, g = k-1, g+1
            else:
                g = EMPTY
                r = codes[s, t, g][idx]
        i, j = states[idx]
        out = [0]*8
        for l, h, di, dj in c.ROWS[r]:
            row = terminal(t+1, s, ids[i+di, j+dj], k, g)
            for b in STOCK:
                out[b] += l*row[b]
                out[b+4] += h*row[b+4]
        return tuple(out)

    updated = [F(0)]*4
    for k, weight in enumerate(prior):
        if not weight:
            continue
        for l, r, i, j in c.ROWS[0]:
            for u, v, s, a, b in public.plan.messages(OPEN[1], "common"):
                mass = terminal(2, s, ids[i+a, j+b], k, 0)
                assert sum(mass[:4]) == sum(mass[4:]) == 16**63
                for z in STOCK:
                    updated[z] += weight*(9*l*u*mass[z]+7*r*v*mass[4+z])/(4096*16**63)
    terminal.cache_clear()
    assert sum(updated) == 1
    return tuple(updated)


def hidden(graph, prior, future, actions):
    """Minimize with terminal bills future[k] and hidden entry law prior."""
    # Before a denial, g grants rule out exactly the entry stocks below g.
    scale = lcm(*(w.denominator for w in prior))
    prob = [int(w*scale) for w in prior]
    tails = [sum(prob[g:]) for g in STOCK]
    assert tails[3] > 0 and tails[0] == scale
    terminal = [sum(prob[k]*future[k-g] for k in range(g, 4))//tails[g]
                for g in STOCK]
    roots = {}
    for s in c.OFFSETS:
        nodes = c.model(graph, s)
        after = [[v]*graph[1][-1] for v in terminal]
        for t in range(64, 1, -1):
            now = []
            # After three grants or after denial, use the depleted policy.
            depleted = []
            for idx, node in enumerate(nodes[:graph[1][t]]):
                xy = c.costs(node, after[3], False)
                depleted.append(xy[actions[s, t, EMPTY][idx]])
            actions[s, t, 3] = actions[s, t, EMPTY]
            for g in range(3):
                keep, grant = after[g], after[g+1]
                values, codes = [], bytearray()
                for idx, node in enumerate(nodes[:graph[1][t]]):
                    x, z, _ = c.costs(node, keep, False)
                    a, b, m, _, _, rb, _, _, _, _, same, bx, bz = node
                    both = rb+SPOT+(8*m*grant[same]+(7*a+b)*grant[bx]
                                    +(a+7*b)*grant[bz])//(16*m)
                    ask = (tails[g+1]*both+prob[g]*depleted[idx])//tails[g]
                    best, r = public.choose((x, z, ask), 0, EPS)
                    codes.append(r)
                    values.append(best)
                now.append(values)
                actions[s, t, g] = bytes(codes)
            after = now+[depleted]
        roots[s] = after[0]
    return opening_mean(graph, roots)


def public_roots(graph, tables):
    # Fixed B and openers cancel. Compute A alone with one pair, no rights.
    roots = {}
    for s in c.OFFSETS:
        after = [0]*graph[1][-1]
        data = c.model(graph, s)
        for t in range(64, 1, -1):
            after = [c.costs(node, after, False)[tables[1, s, t, EMPTY][idx]]
                     for idx, node in enumerate(data[:graph[1][t]])]
        roots[s] = after
    return opening_mean(graph, roots)


def generate():
    graph, tables, rows = public.verify()
    assert all(row[1][0] == OPEN for row in rows.values())
    constant = rows[1, 0][0]-public_roots(graph, tables)
    receipt = dict(files={p: public.digest(HERE/p) for p in (
        "PROTOCOL.md", "inputs.sha256", "design.py")},
        public=public.digest(HERE.parent/"172-synthetic"/"seal.json"),
        opening=OPEN, priors=[], actions=[])
    prior = (F(0), F(0), F(0), F(1))
    policies, excess = {}, {}
    for n in (3, 2, 1):
        receipt["priors"].append(list(map(str, prior)))
        actions = {(s, t, EMPTY): tables[1, s, t, EMPTY]
                   for s in c.OFFSETS for t in range(2, 65)}
        if n == 3:
            # Initial stock is a rule of the contract. Never read the meter.
            for s, t, _ in list(actions):
                for g in STOCK:
                    actions[s, t, g] = tables[3, s, t, 3-g or EMPTY]
        else:
            future = [rows[n-1, k][0] if n > 1 else 0 for k in STOCK]
            optimum = hidden(graph, prior, future, actions)+constant
            relaxed = sum(prior[k]*rows[n, k][0] for k in STOCK)
            excess[n] = optimum-relaxed
            # An alternative opening must pay the public gap at positive stock.
            margin = sum(prior[k]*rows[n, k][3] for k in (1, 2, 3))
            assert 0 <= excess[n]+EPS < margin-EPS
        receipt["actions"].append(sha256(b"".join(
            actions[s, t, g] for s in c.OFFSETS for t in range(2, 65)
            for g in (*STOCK, EMPTY))).hexdigest())
        policies[n] = actions
        if n > 1:
            prior = inventory(graph, actions, prior)
    return receipt, graph, tables, rows, policies, excess


def verify():
    receipt, *data = generate()
    assert receipt == json.loads((HERE/"policy.json").read_text())
    return receipt, *data


if __name__ == "__main__":
    print(json.dumps(generate()[0], indent=2, sort_keys=True))
