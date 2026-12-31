"""Search immediate and delayed delivery for a predesignated learner."""
from collections import Counter
from hashlib import sha256
from pathlib import Path
import json
import sys

HERE = Path(__file__).resolve().parent
if not __debug__:
    raise RuntimeError("enable assertions")


def digest(path):
    return sha256(path.read_bytes()).hexdigest()


for line in (HERE/"inputs.sha256").read_text().splitlines():
    expected, path = line.split()
    assert expected == digest(HERE.parent/path), path
sys.path.insert(0, str(HERE.parent/"140-synthetic"))
import baseline as base
from baseline import c, plan, Q, PAIR, OPEN


def continuation(graph, offset, grids):
    # Columns L, immediate without membership, delayed without and with membership.
    nodes = c.model(graph, offset)
    later = [[0]*graph[1][-1] for _ in range(4)]
    tables, gaps = {}, {}
    for t in range(64, 1, -1):
        today = [[] for _ in later]
        actions = [bytearray() for _ in later]
        margins = [[], []]
        for k, node in enumerate(nodes[:graph[1][t]]):
            active = c.costs(node, later[0])
            live = c.read(active, c.USE)
            # Appending 4 encodes an order. With lag the current read is
            # uninstalled, followed by L at t+1 in every observation branch.
            choices = [live]
            for col, price in ((1, None), (2, None), (3, c.RENT)):
                wait = c.read(c.costs(node, later[col], price is not None), price)
                cost, read = live if col == 1 else c.read(active, price)
                order = cost+c.BUY, 4+read
                choices.append(c.better(wait, order))
                if col < 3:
                    margins[col-1].append(wait[0]-order[0])
                if col > 1 and t == 64:
                    assert order[0]-wait[0] == c.BUY
            for row, codes, (bill, action) in zip(today, actions, choices):
                row.append(bill)
                codes.append(action)
        assert actions[0] == grids[t-2][2] and actions[1] == grids[t-2][3]
        tables[t] = tuple(map(bytes, actions))
        gaps[t] = margins
        later = today
    return tables, gaps, later


def candidates(timing, ids, start, lag):
    # By relabeling take A as designee and include both bit directions.
    for direction in plan.DIRECTIONS:
        for p in plan.candidates(direction):
            if timing == "delayed" and p[0][0] == "L":
                continue
            for pending in ((False, True) if timing == "delayed" else (False,)):
                upfront, weights = pending*c.BUY, Counter()
                for side, (arm, read, code) in enumerate(p):
                    x = "XZB".index(read)
                    m = "NRL".index(arm)
                    upfront += Q-9*(81, 49, 130)[x]*Q//4096
                    upfront += (code != "-")*c.BIT+(arm == "R")*c.ENTRY+(arm == "L")*c.BUY
                    if x == 2:
                        upfront += c.RENT if arm == "R" else c.USE
                    if side == 0 and m < 2:
                        # Value columns 0..4 are released N/R/L/AN/AR, 5..6 are delayed.
                        m = 2 if pending else m+(5 if timing == "delayed" else 3)
                    for a, b, i, j in c.ROWS[x]:
                        for u, v, s, h, k in plan.messages(p[1-side], "common"):
                            weights[s, m, ids[i+h, j+k]] += 9*a*u+7*b*v
                assert sum(weights.values()) == 8192
                total = sum(w*(start[s][m][k] if m < 5 else lag[s][m-3][k])
                            for (s, m, k), w in weights.items())
                yield upfront+total//4096, p, pending, direction


def generate():
    graph, grids, start, _, _, fixed, full, rejected, _ = base.released()
    tables, gaps, lag, hashes = {}, {}, {}, {}
    for s in c.OFFSETS:
        tables[s], gaps[s], lag[s] = continuation(graph, s, grids[s])
        assert lag[s][:2] == [start[s][2], start[s][3]]
        hashes[str(s)] = sha256(b"".join(row for t in range(2, 65)
                                         for row in tables[s][t])).hexdigest()
    winners, rows = {}, {}
    for timing in ("immediate", "delayed"):
        options = sorted(candidates(timing, graph[2], start, lag),
                         key=lambda r: (r[0], plan.DIRECTIONS.index(r[3]), r[2], plan.tie(r[1])))
        best, opening, pending, direction = options[0]
        assert best >= full-PAIR and best <= fixed+PAIR
        if timing == "immediate":
            assert best == full
        tied = []
        for cost, pair, ordered, d in options:
            if cost-best < PAIR:
                # Only the two orientations of a no-purchase optimum may tie.
                assert pair in (OPEN, OPEN[::-1]) and not ordered
                tied.append(pair)
        assert opening == OPEN and not pending and direction == "both"
        if len(tied) > 1:
            assert len(tied) == 2 and best == fixed
            for s, m, k in dict(plan.evaluate(OPEN, "common", "fixed", graph[2], start)[1][1]):
                here = {k}
                for day in range(2, 65):
                    old = grids[s][day-2][m]
                    new = tables[s][day][2+m]
                    assert all(new[u] == old[u] for u in here)
                    here = {v for u in here for v in base.children(graph[3][u], old[u])}
        winners[timing] = dict(scripts=list(opening), order_first=pending, directions=direction)
        rows[timing] = options
    seal = dict(files={f: digest(HERE/f) for f in ("PROTOCOL.md", "inputs.sha256", "policy.py")},
                released={d: digest(HERE.parent/d/"seal.json")
                          for d in ("128-synthetic", "140-synthetic")},
                designee="A", partner="never", delivery_lag=1, starts=winners,
                actions=hashes)
    return seal, graph, grids, tables, gaps, rows, fixed, full, rejected


def verify():
    result = generate()
    if result[0] != json.loads((HERE/"seal.json").read_text()):
        raise ValueError("policy seal mismatch")
    return result


if __name__ == "__main__":
    print(json.dumps(generate()[0], indent=2))
