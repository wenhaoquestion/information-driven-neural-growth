"""Enumerate ideal score ambiguity before observing round-ten forecasts."""

import itertools
import json
import random
from collections import Counter
from pathlib import Path

import numpy as np


def fixture(j=12, width=4, seed=910271):
    rng = random.Random(seed)
    signs = np.array([[2 * rng.getrandbits(1) - 1 for _ in range(width)]
                      for _ in range(j)], dtype=np.int64)
    pairs = list(itertools.combinations(range(j), 2))
    return signs, pairs


def enumerate_cases(signs, pairs, structures):
    width = signs.shape[1]
    gram = signs @ signs.T
    rows, cols = zip(*pairs)
    counts = Counter()
    tie_sizes = Counter()
    first_miss = None
    for edges in structures:
        residual = np.zeros((len(signs), len(signs)), dtype=np.int64)
        neighbor = {}
        for (i, j), weight in edges:
            residual[i, j] = residual[j, i] = weight
            neighbor[i], neighbor[j] = (j, weight), (i, weight)
        h = residual @ signs
        direct = h @ signs.T
        scores = (direct + direct.T)[rows, cols]
        # Independent sparse expression using each vertex's single neighbor.
        for idx, (i, j) in enumerate(pairs):
            score = 0
            if i in neighbor:
                k, w = neighbor[i]
                score += w * gram[k, j]
            if j in neighbor:
                k, w = neighbor[j]
                score += w * gram[k, i]
            assert scores[idx] == score
        scores = np.abs(scores)
        winners = [pairs[idx] for idx in np.flatnonzero(scores == scores.max())]
        true = {edge for edge, _ in edges}
        assert scores.max() == 2 * width
        assert true.issubset(winners)
        counts["cases"] += 1
        counts["false_tied_for_first"] += bool(set(winners) - true)
        counts["lex_first_is_false"] += winners[0] not in true
        tie_sizes[len(winners)] += 1
        if first_miss is None and winners[0] not in true:
            first_miss = dict(edges=edges, winners=winners, choice=winners[0])
    return {**counts, "top_set_size_histogram": dict(sorted(tie_sizes.items())),
            "first_lex_miss": first_miss}


def main():
    signs, pairs = fixture()
    # Reversing both weights only flips scores, leaving this ranking unchanged.
    conditions = {
        "single": ([(p, 1)] for p in pairs),
        "two_opposite": ([(p, 1), (q, -1)] for p, q in itertools.combinations(pairs, 2)
                         if set(p).isdisjoint(q)),
        "two_same_diagnostic": ([(p, 1), (q, 1)] for p, q in itertools.combinations(pairs, 2)
                                if set(p).isdisjoint(q)),
    }
    result = {key: enumerate_cases(signs, pairs, cases)
              for key, cases in conditions.items()}
    assert result["single"]["cases"] == 66
    assert result["two_opposite"]["cases"] == result["two_same_diagnostic"]["cases"] == 1485
    result["route_0_sign_rows"] = signs.tolist()
    out = Path(__file__).with_suffix(".json")
    out.write_text(json.dumps(result, indent=2) + "\n")
    for key in conditions:
        print(key, result[key])


if __name__ == "__main__":
    main()
