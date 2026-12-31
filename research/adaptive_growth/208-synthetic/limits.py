"""Bounds with all positions free and with any one pair free."""
from fractions import Fraction as F
from bills import verify
from positions import prices
from replay import BLOCKS, G, HERE, Q, ERROR, controls, evaluate, extra, interval, prior
from bounds import best  # released unrestricted single-pair upper recursion


def main():
    data, _, events = verify()
    graph, _, rows, model, gains, empty, *_ = data
    base, public, private, _ = controls(rows)
    low = base-3*F(rows[1, 0][0]-rows[1, 3][0], Q)-ERROR
    print("isolated total", interval(low, low+2*ERROR))
    for b in BLOCKS:
        streams = events[b]
        bill = base-evaluate(b, streams)[1]
        assert low+F(rows[1, 3][3], Q) > bill+ERROR
        print("b", b, "global saving",
              interval(public-bill-ERROR, public+ERROR-(private if b == 64 else low)))
        if extra(b):
            print("per extra change", interval((public-bill-ERROR)/extra(b),
                                               (public+ERROR-low)/extra(b), 18))
        improvements = []
        for i in G:
            cost = prices(b, i, streams)
            # Earlier successes include every path with room for one more.
            relaxed = {key: (w, h, w) for key, (w, h, _) in cost.items()}
            upper = best(graph, model, gains, empty, relaxed)
            retained = prior.marginal(streams[i], cost)
            improvements.append(F(upper-retained, Q)+ERROR)
        assert min(improvements) >= 0
        print("one pair improvement", interval(0, max(improvements), 20))


if __name__ == "__main__":
    main()
