"""Accumulate the two weighted endpoint risks and the sensitivity correction on each cell."""
from cells import S


def stats3(w, rows):
    # Coefficients describe common, fresh and lagged contributions.
    # At the two endpoint posteriors the denominator is 224.
    # Refitting loses K within a cell relative to the fully disclosed reference.
    left = [112*c+28*f+63*l for c, f, l in rows]
    right = [112*c+4*f+81*l for c, f, l in rows]
    delta = [r-l for l, r in zip(left, right)]
    masses, prices = [0], [0]
    for mask in range(1, 1 << len(rows)):
        ids = [i for i in range(len(rows)) if mask >> i & 1]
        total = sum(w[i] for i in ids)

        def centered(v):
            return total*sum(w[i]*v[i]**2 for i in ids)-sum(w[i]*v[i] for i in ids)**2

        n = 144*centered(left)+112*centered(right)-63*centered(delta)
        assert n >= 0
        masses.append(total)
        prices.append(n*S//(total*256*224**2))
    return masses, prices
