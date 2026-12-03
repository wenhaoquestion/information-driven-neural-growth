"""Compare the closed-form audit frontier against an adaptive minimax decision tree."""
from functools import lru_cache
from itertools import combinations_with_replacement, product
import json
from pathlib import Path


def units(first, second, bits):
    if first == second:
        return (0, 0)
    missing = bits.count(-1)
    if min(first, second) >= 0:
        return (missing, 0)
    target = (1, 0) if max(first, second) == 0 else (0, 1)
    if any(b >= 0 and b != t for b, t in zip(bits, target, strict=True)):
        return (0, 0)
    return (int(missing == 1), int(missing == 2))


def optimal_width(single, double, budget):
    return single + double - min(single, budget) - min(double, max(budget-single, 0) // 2)


def literal_width(row):
    a, b, x, y = row
    values = []
    for n, s in product((0, 1), repeat=2):
        if x not in (-1, n) or y not in (-1, s):
            continue
        def hits(action):
            return int((action == 0 and n and not s) or (action == 1 and s and not n))
        values.append(hits(a) - hits(b))
    return max(values) - min(values)


@lru_cache(None)
def decision_tree(rows, budget):
    current = sum(map(literal_width, rows))
    if budget == 0 or current == 0:
        return current
    best = current
    for i, row in enumerate(rows):
        for j in (2, 3):
            if row[j] != -1:
                continue
            branches = []
            for bit in (0, 1):
                updated = row[:j] + (bit,) + row[j+1:]
                new_rows = tuple(sorted(rows[:i] + (updated,) + rows[i+1:]))
                branches.append(decision_tree(new_rows, budget-1))
            best = min(best, max(branches))
    return best


def main():
    configurations = tuple(product((-1, 0, 1), repeat=4))
    checks = pairs = 0
    for rows in combinations_with_replacement(configurations, 2):
        counts = [units(r[0], r[1], r[2:]) for r in rows]
        a, c = map(sum, zip(*counts))
        pairs += 1
        for k in range(5):
            width = decision_tree(rows, k)
            assert width == optimal_width(a, c, k), (rows, k, width, a, c)
            checks += 1
    out = dict(unordered_two_hour_configurations=pairs, budgets_per_configuration=5,
               exact_comparisons=checks, dynamic_program_states=decision_tree.cache_info().currsize)
    Path(__file__).with_suffix(".json").write_text(json.dumps(out, indent=2) + "\n")
    print(out)


if __name__ == "__main__":
    main()
