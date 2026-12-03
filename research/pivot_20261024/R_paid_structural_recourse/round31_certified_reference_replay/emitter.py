"""Encode a prescribed list of structural actions, without using its planner state."""
from bisect import bisect_left
from fractions import Fraction

from shared import EXPRESSIONS


def endpoint_curve(n, cell):
    """Evaluate one bound of the original min-plus expression, by right endpoint."""
    best = {(0, 0): Fraction(0)}
    for right in range(1, n + 1):
        best[right, 1] = cell[0, right]
        for count in range(2, right + 1):
            best[right, count] = min(
                best[middle, count - 1] + cell[middle, right]
                for middle in range(count - 1, right)
            )
    return {count: best[n, count] for count in range(1, n + 1)}


def emit(source, initial_cut, stages, metadata):
    """Apply explicit E/S instructions and encode all observable serving states."""
    n = source.n
    if len(stages) != n - 3 or not 0 < initial_cut < n:
        raise ValueError("history needs one initial cut and exactly N-3 stages")
    lower = endpoint_curve(n, source.lower)
    upper = endpoint_curve(n, source.upper)
    events = []
    active = {initial_cut: 1}
    next_id = 2
    moved = 0
    born = 0
    mass = Fraction(0)
    peak = 0
    stage = 2

    def write(name, resident, **fields):
        nonlocal peak
        cuts = sorted(active)
        edges = [0, *cuts, n]
        left = sum(source.lower[a, b] for a, b in zip(edges, edges[1:]))
        right = sum(source.upper[a, b] for a, b in zip(edges, edges[1:]))
        lo = left / upper[stage]
        hi = right / lower[stage]
        if not (0 < lo <= hi <= (1 + source.eps / 8) * lo):
            raise ValueError(f"insufficient certified ratio precision at {name}, K={stage}")
        if name in ("initial", "output") and hi > 1 + source.eps:
            raise ValueError(f"formal output quality exceeds limit at K={stage}")
        peak = max(peak, resident)
        events.append({"event": name, "K": stage, "den": stage, "cuts": cuts,
                       "W": resident, "l": str(lo), "u": str(hi), **fields})

    write("initial", 2, token=1)
    for stage, actions in enumerate(stages, start=3):
        write("enter", len(active) + 1)
        split_count = 0
        for action in actions:
            q = len(active) + 1
            boundaries = [0, *sorted(active), n]
            if action[0] == "S" and len(action) == 2:
                gap = action[1]
                if split_count or not 0 < gap < n or gap in active:
                    raise ValueError(f"invalid birth at K={stage}, gap={gap}")
                pos = bisect_left(boundaries, gap)
                left, right = boundaries[pos - 1], boundaries[pos]
                write("S.prepare", q + 1, at=gap, parent=[left, right])
                active[gap] = next_id
                write("S.commit", q + 1, at=gap, token=next_id,
                      children=[[left, gap], [gap, right]])
                next_id += 1
                born += 1
                split_count += 1
            elif action[0] == "E" and len(action) == 3:
                old, new = action[1:]
                if old not in active or old == new:
                    raise ValueError(f"invalid source for E at K={stage}, gap={old}")
                pos = boundaries.index(old)
                if not boundaries[pos - 1] < new < boundaries[pos + 1]:
                    raise ValueError(f"E leaves its adjacent pair at K={stage}, gap={new}")
                token = active[old]
                write("E.old", q, **{"token": token, "from": old, "to": new})
                write("E.buffer", q + 1)
                del active[old]
                write("E.merge", q + 1)
                write("E.release1", q)
                write("E.release2", q - 1)
                write("E.prepare", q)
                active[new] = token
                charge = abs(source.prefix[new] - source.prefix[old])
                write("E.restore", q, token=token, charge=str(charge))
                mass += charge
                moved += 1
            else:
                raise ValueError(f"unknown structural instruction at K={stage}: {action!r}")
        if split_count != 1 or len(active) + 1 != stage:
            raise ValueError(f"stage K={stage} did not add exactly one permanent cut")
        write("output", stage)
    return {
        "format": "r31-v1", "expressions": EXPRESSIONS, "events": events,
        "totals": {"M": str(mass), "J": moved, "S": born, "W": peak},
        "metadata": metadata,
    }
