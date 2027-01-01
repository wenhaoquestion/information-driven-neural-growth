"""Explain the task preference using the two optimized timing branches."""
from fractions import Fraction as F

from replay import FEE, draws, mean, observed, path, read


def compare(p):
    mode = "unreserved"
    plans = p["plans"][mode]

    def bill(h, m):
        rows = []
        for d, raw, w in draws():
            word = observed(raw, h[2])
            if word.startswith(h):
                rows.append((w, path(plans[m][h], mode, m, d, word, False)))
        return mean(rows)

    print("Confirmed vote, conditional losses, extra capacity and creation fees,",
          "opposite fee saved, Early minus Wait")
    for pair in ("+-", "-+"):
        net = {}
        for vote in "+-":
            q = "AB"[pair.index(vote)]
            h = pair+q+vote
            first, wait = (bill(h, m) for m in ("Early", "Wait"))
            for b in (first, wait):
                assert (b.reserve, b.flips, b.first, b.second, b.writes, b.paid) == (
                    0, 0, 0, 0, 2, 1)
            assert (first.early, first.late, wait.early, wait.late) == (1, 0, 0, F(25, 32))
            assert (first.extra1, first.extra2, wait.extra1, wait.extra2) == (0, 0, 1, 0)
            extra = (first.periods-wait.periods)/32+(1-wait.late)/64
            assert extra == F(85, 2048)
            delta = first.loss-wait.loss+extra-FEE
            assert first.total()-wait.total() == delta
            print(h, first.loss, wait.loss, extra, FEE, delta)
            denied = pair+q+("-" if vote == "+" else "+")
            reject = bill(denied, "Wait")
            assert reject.total() == bill(denied, "One").total() < bill(denied, "Early").total()
            assert reject.late == 0
            net[vote] = (25*min(first.total(), wait.total())+7*reject.total())/32
        skip = bill(pair+"0.", "Adaptive").total()
        assert net["-"] < net["+"] < skip
        print(pair, "net cost for negative, positive, skip", net["-"], net["+"], skip)

    # Same draws. Only a repeated regular conflict would create without purchase.
    r, c = F(25, 32), F(43, 50)
    joint = {}
    for d, raw, w in draws():
        a, b = raw[:2], raw[4:]
        old = a[0] != a[1] and a == b
        new = a[0] != a[1] and raw[2+a.index("-")] == "-"
        for regime, timing in (("none", (False, old)), ("selective", (new, False))):
            contract = p["contracts"][regime]["Adaptive"]
            k = observed(raw, contract["query"][a])
            actions = plans["Adaptive"][k[:4]]["actions"]
            assert (actions[k[:4]][1], actions[k][1]) == timing
        joint[old, new] = joint.get((old, new), 0)+F(w, 4*8**6)
    assert joint[True, True] == r*r*c/2
    assert joint[True, False] == (1-r)*r/4
    assert joint[False, True] == r/2-joint[True, True]
    assert sum(joint.values()) == 1
    print("Delayed moved earlier", joint[True, True], "prevented", joint[True, False],
          "added", joint[False, True], "neither", joint[False, False])


if __name__ == "__main__":
    compare(read())
