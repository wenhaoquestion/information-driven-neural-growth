"""Optimize all date menus. Only the designated nonmember needs a new recursion."""
from hashlib import sha256
from itertools import combinations
import json

from baseline import c, Q, PAIR, OPEN, HERE, OLD, digest, released


def prepare(graph, grids, values, masses):
    """Include every uninstalled state under either single read, even off policy."""
    _, sizes, _, edges = graph
    layers = {2: sorted((s, k) for (s, m, k), _ in masses if m == 0)}
    for day in range(2, 64):
        layers[day+1] = sorted({(s, v) for s, k in layers[day] for v in edges[k][:4]})
    models = {s: c.model(graph, s) for s in {s for s, _ in layers[2]}}
    after = {s: ([0]*sizes[-1], [0]*sizes[-1]) for s in models}
    data, useful = {}, []
    for day in range(64, 1, -1):
        nxt = {key: i for i, key in enumerate(layers.get(day+1, []))}
        current = {}
        for s, nodes in models.items():
            never, installed = [], []
            for k, node in enumerate(nodes[:sizes[day]]):
                n, a = c.read(c.costs(node, after[s][0], False))
                l, b = c.read(c.costs(node, after[s][1]), c.USE)
                assert a == grids[s][day-2][0][k] and b == grids[s][day-2][2][k]
                never.append(n)
                installed.append(l)
            current[s] = never, installed
        after = current
        wait, buy, kernels = [], [], []
        for s, k in layers[day]:
            n, l = current[s][0][k], current[s][1][k]
            wait.append(n)
            buy.append(l+c.BUY)
            assert abs(n-l-c.BUY) >= 128
            if day < 64:
                a, b, m, x, z = models[s][k][:5]
                dest = [nxt[s, v] for v in edges[k][:4]]
                kernels.append((x, z, 14*a+8*b, 2*a+8*b, 8*a+14*b, 8*a+2*b, 16*m, *dest))
        if any(v < w for v, w in zip(buy, wait)):
            useful.append(day)
        data[day] = wait, buy, kernels
    for s in models:
        assert after[s] == (values[s][0], values[s][2])
    return layers, data, sorted(useful)


def solve(data, dates, save=None):
    """At the last date use never's continuation for declining. Work back to day 2."""
    later = None
    for day in range(dates[-1], 1, -1):
        never, buy, kernel = data[day]
        if later is None:
            now = never.copy()
            actions = None
        else:
            now, actions = [], bytearray()
            for x, z, p, q, u, v, den, i, j, k, h in kernel:
                left = x+(p*later[i]+q*later[j])//den
                right = z+(u*later[k]+v*later[h])//den
                assert abs(left-right) >= 128
                now.append(min(left, right))
                actions.append(int(right < left))
        if save is not None and actions is None:
            actions = bytearray([3])*len(now)  # use the sealed never read if declining
        if day in dates:
            for i, cost in enumerate(buy):
                assert abs(cost-now[i]) >= 128
                if cost < now[i]:
                    now[i] = cost
                    if save is not None:
                        actions[i] = 4  # buy, then use the installed policy immediately
        if save is not None:
            save[day] = bytes(actions)
        later = now
    return later


def generate():
    graph, grids, values, first, masses, fixed, full, rejected, controls = released()
    layers, data, useful = prepare(graph, grids, values, masses)
    weights = [dict(masses)[s, 0, k] for s, k in layers[2]]
    partner = sum(w*values[s][1][k] for (s, m, k), w in masses if m == 1)

    def price(costs):
        return first+(partner+sum(x*y for x, y in zip(weights, costs)))//4096

    assert price(data[2][0]) == fixed
    bills = {(): fixed}
    for dates in combinations(useful, 1):
        bills[dates] = price(solve(data, dates))
    one = min(bills, key=bills.get)
    assert fixed-bills[one] > PAIR
    if (fixed-bills[one]+PAIR)*125 >= Q:
        raise ArithmeticError("check the conditional second-date trigger")
    for dates in combinations(useful, 2):
        bills[dates] = price(solve(data, dates))
    two = min(bills, key=bills.get)
    assert len(two) == 2
    policies, winners = {}, {}
    for dates in (one, two):
        assert bills[dates] >= full-PAIR
        assert min(v for d, v in bills.items() if len(d) <= len(dates) and d != dates) > (
            bills[dates]+PAIR)
        policies[dates] = {}
        assert price(solve(data, dates, policies[dates])) == bills[dates]
        codes = b"".join(policies[dates][d] for d in range(2, dates[-1]+1))
        winners[str(len(dates))] = {"dates": list(dates), "actions": sha256(codes).hexdigest()}
    seal = {
        "files": {name: digest(HERE/name) for name in (
            "PROTOCOL.md", "inputs.sha256", "baseline.py", "dates.py")},
        "released_fits_graph_and_policies": digest(OLD/"seal.json"),
        "opening": list(OPEN), "designee": "A", "partner": "never",
        "uninstalled_states": c.digest(layers), "candidate_dates": useful,
        "date_decisions": winners,
    }
    return seal, graph, grids, layers, policies, bills, full, rejected, controls


def verify():
    output = generate()
    if output[0] != json.loads((HERE/"seal.json").read_text()):
        raise ValueError("date policy seal mismatch")
    return output


if __name__ == "__main__":
    print(json.dumps(generate()[0], indent=2))
