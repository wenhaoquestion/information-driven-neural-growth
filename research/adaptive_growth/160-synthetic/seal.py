"""Generate the complete policy receipts before the raw-record replay."""
from fractions import Fraction as F
from hashlib import sha256
import json

import problem as p

# Secant search locates a candidate interval. Only integer bounds certify it.
LOW = F("0.34143602867693244376")
HIGH = F("0.34143602867693244378")
PRICES = {"installed-price": p.USE, "rental-price": p.RENT, "low": LOW,
          "high": HIGH, "probe": F(3, 8)}


def actions(tables):
    return sha256(b"".join(codes for s in p.c.OFFSETS for d in range(2, 65)
                           for codes in tables[s][d].values())).hexdigest()


def high_check(graph, rivals, spot):
    # On the probe's nonmember role, S and N have the same reachable actions.
    # On the member role, ordinary rental is strictly cheaper than spot.
    for pair, _, weights in p.menu("spot", graph[2], PRICES["probe"]):
        if pair != ("NXM", "RBZ"):
            continue
        for (s, m, k), _ in weights:
            if m != "S":
                continue
            states = {k}
            for d in range(2, 65):
                data = rivals[s][d]["N"]
                assert all(data[u] == spot[s][d]["S"][u] < 2 for u in states)
                states = {v for u in states for v in graph[3][u][2*data[u]:2*data[u]+2]}
        return
    raise AssertionError("missing probe")


def generate():
    graph = p.c.lattice()
    roots, rivals = p.build(graph)
    controls = {key: p.optimize(key, graph[2], roots) for key in ("binding", "lottery")}
    fixed = controls["binding"][0]
    lottery = controls["lottery"][0]
    assert abs(F(fixed, p.Q)-F("60.438924888703")) < F(2, 10**12)
    assert abs(F(fixed-lottery, p.Q)-p.FEE+F("0.002498763")) < F(1, 2*10**9)
    assert p.WIDTH < fixed-lottery < p.FEE*p.Q-p.WIDTH
    # A first order cannot beat the binding minimum (see problem.menu).
    assert controls["lottery"][1] == ("NXM", "RBZ")
    tables, receipt = {}, {}
    for name, price in PRICES.items():
        spot, grid = p.build(graph, price)
        if name == "probe":
            high_check(graph, rivals, grid)
        row = p.optimize("spot", graph[2], roots | spot, price, name == "probe")
        controls[name], tables[name] = row, grid
        receipt[name] = dict(price=str(price), actions=actions(grid))
    assert controls["probe"][0] == fixed
    assert controls["low"][0]+p.FEE*p.Q+p.WIDTH < fixed
    assert controls["high"][0]+p.FEE*p.Q > fixed+p.WIDTH
    assert controls["low"][1] == controls["high"][1]
    assert tables["low"] == tables["high"]
    assert all(controls[k][3] == 1 for k in ("low", "high"))
    # Bind the order, states and complete conditional-mean fits.
    states, sizes, _, edges = graph
    fits = {str(s): p.c.digest([(3*a, 3*b, 4*m) for a, b, m, *_ in p.c.model(graph, s)])
            for s in p.c.OFFSETS}
    seal = dict(files={f: p.digest(p.HERE/f) for f in
                       ("PROTOCOL.md", "inputs.sha256", "problem.py", "seal.py")},
                graph=p.c.digest([states, sizes, edges, p.c.ROWS, p.c.BASE]),
                first_fit=[27, 21, 64], fits=fits,
                starts={k: list(row[1]) for k, row in controls.items()},
                controls=actions(rivals), spot=receipt)
    return seal, graph, controls, rivals, tables


def verify():
    result = generate()
    if result[0] != json.loads((p.HERE/"seal.json").read_text()):
        raise ValueError("policy receipt differs")
    return result


if __name__ == "__main__":
    print(json.dumps(generate()[0], indent=2))
