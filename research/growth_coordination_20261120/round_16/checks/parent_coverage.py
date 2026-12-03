"""Finite checks for parent-pair coverage. This script takes no data inputs."""

from collections import Counter
from functools import reduce
from itertools import combinations, product
import json
from math import comb
from operator import or_
from pathlib import Path


def audit(pairs, triples, cover, expected_maxima, expected_counts):
    pairs, triples = tuple(sorted(pairs)), tuple(sorted(triples))
    masks = {
        p: sum(1 << i for i, t in enumerate(triples) if set(p) <= set(t))
        for p in pairs
    }

    def count(generators):
        return reduce(or_, (masks[p] for p in generators), 0).bit_count()

    outputs = {}
    for k in (1, 2, 3):
        frequencies = Counter(count(choice) for choice in combinations(pairs, k))
        maximum = max(frequencies)
        assert sum(frequencies.values()) == comb(len(pairs), k)
        assert (maximum, frequencies[maximum]) == (expected_maxima[k-1], expected_counts[k-1])
        outputs[k] = {
            "physical_triples": maximum, "four_offset_candidates": 4 * maximum,
            "attaining_parent_sets": frequencies[maximum], "sets_examined": sum(frequencies.values()),
            "coverage_histogram": dict(sorted(frequencies.items())),
        }

    assert count(cover) == len(triples)
    visits = sum(masks[p].bit_count() for p in cover)
    return {
        "pairs": len(pairs), "triples": len(triples),
        "single_parent_fanout_histogram": dict(sorted(Counter(m.bit_count() for m in masks.values()).items())),
        "maxima_by_generator_count": outputs, "minimum_cover_size_proved_in_note": len(cover),
        "minimum_cover_example": cover, "minimum_cover_parent_triple_visits": visits,
        "minimum_cover_four_offset_visits_before_dedup": 4 * visits,
        "unique_four_offset_triple_candidates": 4 * len(triples),
        "all_parent_triple_visits": sum(m.bit_count() for m in masks.values()),
    }


def main():
    v = tuple(range(12))
    parts = (v[:6], v[6:])
    full = audit(combinations(v, 2), combinations(v, 3),
                 [p for part in parts for p in combinations(part, 2)],
                 (10, 20, 30), (66, 1485, 13860))
    hours, days, direction = tuple(range(23)), tuple(range(23, 26)), (26,)
    axes = (hours, days, direction)
    cross = audit([p for a, b in combinations(axes, 2) for p in product(a, b)],
                  product(*axes), list(product(days, direction)),
                  (23, 46, 69), (3, 3, 1))
    assert full["minimum_cover_size_proved_in_note"] == comb(12, 2) - 36
    assert cross["minimum_cover_size_proved_in_note"] == 3
    result = {"controlled": full, "calendar": cross}
    Path(__file__).with_suffix(".json").write_text(json.dumps(result, indent=2) + "\n")
    print("Verified all one-, two- and three-parent subsets on both domains and both full-cover constructions.")


if __name__ == "__main__":
    main()
