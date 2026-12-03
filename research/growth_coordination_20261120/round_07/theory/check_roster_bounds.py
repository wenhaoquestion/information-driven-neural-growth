"""Enumerate the legal partial-sweep work range on a small dictionary."""

from itertools import combinations
from math import exp, fsum, log, log1p


def charged_sets(j, slate):
    def visit(feature, residents, charged):
        if feature == j:
            yield charged
        elif feature in residents:
            yield from visit(feature + 1, residents, charged)
        else:
            queried = charged | {feature}
            yield from visit(feature + 1, residents, queried)
            for old in residents:
                yield from visit(feature + 1, (residents - {old}) | {feature}, queried)
    yield from visit(0, set(slate), set())


def check(j=5, k=2, block=3):
    cases = 0
    for initial in combinations(range(j), k):
        traces = list(charged_sets(j, initial))
        first_absent = next(i for i in range(j) if i not in initial)
        for t in range(j * block + 1):
            widths = [max(0, min(block, t-i*block)) for i in range(j)]
            values = [sum(widths[i] for i in charged) for charged in traces]
            assert min(values) == sum(widths[i] for i in range(j) if i not in initial)
            assert max(values) == sum(widths[first_absent:])
            for charged in traces:
                early_evictions = set(initial) & charged
                assert sum(widths[i] for i in charged) == (
                    sum(widths[i] for i in range(j) if i not in initial)
                    + sum(widths[i] for i in early_evictions)
                )
            cases += 1
    return cases


def registered_information_gap():
    def entropy(p):
        return -p*log(p) - (1-p)*log1p(-p)
    gains = []
    for base in (-.4, .4):
        for warm in (-.65, .65):
            p, q = [1 / (1 + exp(-(base + warm + extra))) for extra in (-1.8, 1.8)]
            gains.append(entropy((p + q)/2) - (entropy(p) + entropy(q))/2)
    return fsum(gains) / len(gains)


if __name__ == "__main__":
    print("Verified prefix and starting-roster cases:", check())
    low, high = 64 * (14*13 - 2*16), 64 * (14*16 - 2*13)
    assert (low, high) == (9600, 12672)
    print("Official matched-pair work savings:", low, "to", high)
    gap = registered_information_gap()
    assert abs(gap - .2597107653752523) < 1e-14
    print(f"Blind-bit population loss above oracle: {gap:.10f} nats per visit")
