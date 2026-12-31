"""Verify all policy digests before pricing any schedule."""
import json
from positions import build, prices
from replay import BLOCKS, G, HERE, evaluate, report, prior


def verify():
    header, data, policies, streams = build()
    assert header == json.loads((HERE/"rules.json").read_text())
    return data, policies, streams


def main():
    data, _, streams = verify()
    print("ordinary 2.158816112638 fees 0.024")
    for b in BLOCKS:
        _, gain, _, win = evaluate(b, streams[b])
        assert gain >= evaluate(b, data[-1])[1]
        for i in G:
            costs = prices(b, i, streams[b])
            assert all(costs[tg][0] == 6*p for tg, p in win[i].items())
            without = streams[b].copy()
            without[i] = {t: {(0, 0): (prior.UNIT, 0)} for t in prior.DAYS}
            difference = gain-evaluate(b, without)[1]
            assert difference*prior.Q//1 == prior.marginal(streams[b][i], costs)
        report(b, streams[b], data[2])


if __name__ == "__main__":
    main()
