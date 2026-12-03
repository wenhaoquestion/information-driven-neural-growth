"""Deterministic R30 reference route constructor. Usage: planner.py INPUT CERT."""

import argparse
from collections import Counter
from fractions import Fraction
from pathlib import Path

from shared import Source, dump_json
from emitter import emit


def optimal_table(source, max_cells, existing, counts):
    """Minimize protected cost, maximize shared cuts, then minimize predecessor."""
    n = source.n
    cost = source.protected
    best = {(1, end): (cost[0, end], 0, 0) for end in range(1, n + 1)}
    counts["dp_runs"] += 1
    for cells in range(2, max_cells + 1):
        for end in range(cells, n + 1):
            winner = None
            for cut in range(cells - 1, end):
                prior_cost, prior_negative_hits, _ = best[cells - 1, cut]
                score = (prior_cost + cost[cut, end],
                         prior_negative_hits - int(cut in existing), cut)
                counts["dp_transitions_compared"] += 1
                if winner is None or score < winner:
                    winner = score
            best[cells, end] = winner
    return best


def backtrack(table, cells, end):
    cuts = []
    while cells > 1:
        cut = table[cells, end][2]
        cuts.append(cut)
        end = cut
        cells -= 1
    return frozenset(cuts)


def least_batch_successors(curve, stop, slack, counts):
    """For each capacity choose the smallest successor among shortest paths."""
    length = {stop: 0}
    successor = {}
    slopes = {k: curve[k] - curve[k + 1] for k in range(2, stop)}
    for u in range(stop - 1, 1, -1):
        best = None
        for v in range(u + 1, stop + 1):
            counts["chords_checked"] += 1
            if (v - u) * (slopes[u] - slopes[v - 1]) > slack:
                counts["chords_rejected"] += 1
                continue
            score = (1 + length[v], v)
            if best is None or score < best:
                best = score
        if best is None:
            raise ValueError("missing unit edge in the protected capacity graph")
        length[u], successor[u] = best
    return successor


def batches_for_prefix(a, b, successor):
    batches = [(k, k + 1, True) for k in range(2, a)]
    k = a
    while k < b:
        v = successor[k]
        batches.append((k, v, False))
        k = v
    return batches


def exchange_chains(old, new):
    """Split at every shared cut and every consecutive pair of new-only cuts."""
    chains = []
    old_part = []
    new_part = []

    def finish():
        if old_part or new_part:
            if (len(new_part) != len(old_part) + 1 or
                    any(not new_part[i] < p < new_part[i + 1]
                        for i, p in enumerate(old_part))):
                raise ValueError("non-alternating maximal-overlap anchor block")
            chains.append((tuple(old_part), tuple(new_part)))
            old_part.clear()
            new_part.clear()

    previous_new = False
    for gap in sorted(old | new):
        if gap in old and gap in new:
            finish()
            previous_new = False
        elif gap in new:
            if previous_new:
                finish()
            new_part.append(gap)
            previous_new = True
        else:
            old_part.append(gap)
            previous_new = False
    finish()
    if len(chains) != len(new) - len(old):
        raise ValueError("incorrect chain count")
    return chains


def partition_cost(source, cuts):
    start = 0
    total = Fraction(0)
    for end in sorted(cuts) + [source.n]:
        total += source.protected[start, end]
        start = end
    return total


def route_for_chain(source, old, new, outward, divider):
    if outward:
        pivot = sum(p <= divider for p in old)
    else:
        prefix = source.prefix
        left_cost = sum(prefix[p] - prefix[new[i]] for i, p in enumerate(old))
        right_cost = sum(prefix[new[i + 1]] - prefix[p] for i, p in enumerate(old))
        # Pivot zero moves every old token to its right. It wins the cost tie.
        pivot = 0 if right_cost <= left_cost else len(old)

    stage = [("E", old[i], new[i]) for i in range(pivot)]
    for i in range(len(old) - 1, pivot - 1, -1):
        stage.append(("E", old[i], new[i + 1]))
    stage.append(("S", new[pivot]))
    return stage


def process_batch(source, current, target, outward, divider, counts):
    remaining = exchange_chains(current, target)
    stages = []
    while remaining:
        # Current risk is fixed for this choice. Minimal new risk gives the
        # maximum CURRENT gain. Chain order resolves ties from left to right.
        winner_cost = None
        winner_index = None
        winner_cuts = None
        for index, (old, new) in enumerate(remaining):
            proposal = current.difference(old).union(new)
            cost = partition_cost(source, proposal)
            counts["current_chain_choices_evaluated"] += 1
            if winner_cost is None or cost < winner_cost:
                winner_cost, winner_index, winner_cuts = cost, index, proposal
        old, new = remaining.pop(winner_index)
        stages.append(route_for_chain(source, old, new, outward, divider))
        counts["current_chains_selected"] += 1
        current = winner_cuts
    if current != target:
        raise ValueError("batch failed to reach the selected anchor")
    return stages


def costs(source, stages):
    mass = Fraction(0)
    moves = 0
    for stage in stages:
        for action in stage:
            if action[0] == "E":
                old, new = action[1:]
                mass += abs(source.prefix[new] - source.prefix[old])
                moves += 1
    return mass, moves


def plan(source):
    counts = Counter({"path_candidates_rejected": 0, "chords_rejected": 0,
                      "current_chain_choices_evaluated": 0, "current_chains_selected": 0})
    n = source.n
    empty = frozenset()
    table = optimal_table(source, n, empty, counts)
    curve = {k: table[k, n][0] for k in range(1, n + 1)}
    initial = backtrack(table, 2, n)
    initial_cut, = initial
    slack = source.eps * curve[n] / 8
    b = next((k for k in range(2, n) if curve[k] - curve[n] <= slack), n - 1)
    successor = least_batch_successors(curve, b, slack, counts)
    divider = sum(2 * x <= 1 for x in source.x)

    for a in range(2, b + 1):
        counts["path_candidates_tested"] += 1
        current = initial
        stages = []
        anchors = []
        batches = batches_for_prefix(a, b, successor)
        for u, v, outward in batches:
            target_table = optimal_table(source, v, current, counts)
            target = backtrack(target_table, v, n)
            stages.extend(process_batch(source, current, target, outward, divider, counts))
            anchors.append({"from": u, "to": v, "cuts": sorted(target),
                            "birth_rule": "outward" if outward else "cheaper_endpoint"})
            current = target

        for gap in range(1, n):
            if len(current) == n - 2:
                break
            if gap not in current:
                stages.append([("S", gap)])
                current = current.union([gap])
        if len(stages) != n - 3:
            raise ValueError("candidate does not visit every capacity")
        mass, moves = costs(source, stages)
        action_excess = max(0, moves - 10 * source.s ** 2)
        if (source.eps * mass ** 4 > 44 ** 4 or
                moves > (n - 2) ** 2 // 4 or
                source.eps * action_excess ** 4 > (64 * n) ** 4):
            counts["path_candidates_rejected"] += 1
            continue
        metadata = {"algorithm": "R30 protected interval DP and shortest chord path",
                    "a": a, "b": b, "capacity_path": [2] + [v for _, v, _ in batches],
                    "winning_batch_targets": anchors, "counts": dict(counts)}
        return emit(source, initial_cut, stages, metadata)
    raise ValueError("all candidate prefixes rejected by the actual route budgets")


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("input", type=Path)
    parser.add_argument("certificate", type=Path)
    args = parser.parse_args()
    source = Source.load(args.input)
    dump_json(args.certificate, plan(source))


if __name__ == "__main__":
    main()
