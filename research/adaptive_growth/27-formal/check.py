"""Exhaust the decision trees and fixed subsets, using only feasible worlds."""

import sys
from functools import cache
from itertools import combinations, product


def box(widths):
    return tuple(product(*(range(w + 1) for w in widths)))


def solve(worlds, fees, threshold):
    """One decision per transcript. Replies and final losses use the same worlds."""
    positions = tuple(range(len(fees)))
    scores = tuple(sum(world) - threshold for world in worlds)
    root = tuple(range(len(worlds)))

    @cache
    def actions(ids):
        keep = max(0, max(scores[i] for i in ids))
        edit = max(0, -min(scores[i] for i in ids))
        return keep, edit

    def cells(ids, cols):
        groups = {}
        for j in ids:
            answer = tuple(worlds[j][i] for i in cols)
            groups.setdefault(answer, []).append(j)
        return tuple(tuple(group) for group in groups.values())

    def forced(ids, remaining, i):
        rest = tuple(j for j in remaining if j != i)
        return fees[i] + max(best(group, rest) for group in cells(ids, (i,)))

    @cache
    def best(ids, remaining):
        return min(*actions(ids), *(forced(ids, remaining, i) for i in remaining))

    fixed = {}
    for k in range(len(fees) + 1):
        for subset in combinations(positions, k):
            bill = sum(fees[i] for i in subset)
            bill += max(min(actions(group)) for group in cells(root, subset))
            fixed[subset] = bill

    first = tuple(forced(root, positions, i) for i in positions)
    adaptive = best(root, positions)
    assert adaptive == min(*actions(root), *first)
    result = actions(root), first, adaptive, fixed
    best.cache_clear()
    actions.cache_clear()
    return result


def predict(widths, fees, t):
    stop = min(max(t, 0), max(sum(widths) - t, 0))
    scan = sum(min(w, 2*p) for w, p in zip(widths, fees)) // 2
    subset = tuple(i for i, (w, p) in enumerate(zip(widths, fees)) if w > 2*p)
    return min(stop, scan), (() if stop <= scan else subset)


def compare(rows, end, first, adaptive):
    if rows is not None:
        expected = (min(end), adaptive, *first)
        observed = tuple(map(int, next(rows).split()))
        assert observed == expected, (observed, expected)


def panel(rows):
    for n in range(4):
        cases = saves = ties = 0
        for widths in product(range(4), repeat=n):
            worlds = box(widths)
            for fees in product(range(3), repeat=n):
                for t in range(-1, sum(widths) + 2):
                    end, first, adaptive, fixed = solve(worlds, fees, t)
                    compare(rows, end, first, adaptive)
                    value, subset = predict(widths, fees, t)
                    assert adaptive == min(fixed.values()) == fixed[subset] == value, (
                        widths, fees, t, adaptive, fixed, value, subset)
                    cases += 1
                    saves += adaptive < min(end)
                    ties += adaptive == min(end)
        assert cases == saves + ties
        print(f"n={n} cases={cases} strict_savings={saves} stop_ties={ties}")


def boundary():
    vals = range(7)
    coupled = tuple([(0, b, 6) for b in vals] + [(6, 0, c) for c in vals]
                    + [(a, 0, 0) for a in range(1, 6)])
    for name, worlds in (("product", box((6, 6, 6))), ("coupled", coupled)):
        assert all(set(col) == set(vals) for col in zip(*worlds))
        end, first, adaptive, fixed = solve(worlds, (1, 1, 1), 9)
        print(f"{name} worlds={len(worlds)} keep_edit={end} first={first} "
              f"adaptive={adaptive} best_fixed={min(fixed.values())}")
        print("fixed subsets", fixed)
        if name == "product":
            assert adaptive == min(fixed.values()) == 3
        else:
            assert first[0] == adaptive == 2 and min(fixed.values()) == 3


def arithmetic(rows):
    widths, fees = (4, 3, 2), (1, 2, 1)
    for t in (4, 1):
        end, first, adaptive, fixed = solve(box(widths), fees, t)
        compare(rows, end, first, adaptive)
        value, subset = predict(widths, fees, t)
        assert adaptive == min(fixed.values()) == fixed[subset] == value
        print(f"T={t} keep_edit={end} stop={min(end)} first={first} optimum={adaptive}")


def run(rows=None):
    panel(rows)
    boundary()
    arithmetic(rows)
    if rows is not None:
        assert next(rows, None) is None


if __name__ == "__main__":
    if not __debug__:
        raise RuntimeError("Enable Python assertions")
    if len(sys.argv) == 1:
        run()
    else:
        with open(sys.argv[1], encoding="ascii") as table:
            run(table)
