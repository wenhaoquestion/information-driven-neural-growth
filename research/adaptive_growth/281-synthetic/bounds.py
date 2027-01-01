"""Small conflict certificate using only coefficients and the advance controls."""
from fractions import Fraction as F
from itertools import product

from replay import evaluate, read


def excess(t, p, q, flip=None):
    """Best masked excess on one slot, in original input coordinates."""
    a, b, u, v = t
    total = 0
    for j, (w, r) in enumerate(((u, p), (v, q))):
        x, y = (b, a) if flip == j else (a, b)
        total += min((F(x*z, 16)-r)**2+(F(y*z, 16)-(1-r))**2 for z in (0, w))
    return F(5, 32)*total


def certificate(p, means):
    r, c, half = F(25, 32), F(43, 50), F(1, 2)
    write = F(1, 256)
    now, later = F(15, 448), F(11, 448)
    floor = F(5, 8)*(r*(1-r)+r*c*(1-c)+(1-r)/4)
    base = floor + F(3, 32) + F(12, 8192)
    assert base == F(12083, 40960)
    start = (4, 0, 2, 2)
    final = [excess(t, a, b) for t, a, b in (
        ((4, 1, 3, 3), c, c), ((4, 2, 3, 2), c, half), ((4, 4, 2, 2), half, half))]
    assert max(final)+write < later
    # A conflict can be aligned by a flip now and one refit next round.
    first = excess(start, r, 1-r, 1)+write
    witness = now + first + write + sum(w*x for w, x in zip((r*r, 2*r*(1-r), (1-r)**2), final))
    print("common cost", base, "aligned one-slot excess with rental", witness)
    print("nonconflicting second targets, largest refit bound", max(final)+write, "rent", later)

    # Give every continuation except repeated conflict zero excess. If
    # enabling on the repeated conflict, a write is precluded by the flip.
    bounds = []
    for t in product(range(5), repeat=4):
        if max(t[:2]) != 4:
            continue
        initial = excess(t, r, 1-r) + write*(t != start)
        aligned = min(excess(t, c, 1-c, j) for j in range(2))
        bounds.append((initial, initial+r*r*(later+write+aligned)))
    assert len(bounds) == 225
    cheapest = min(x for x, _ in bounds)
    tests = {
        "one slot throughout": min(x for _, x in bounds),
        "created first": F(5, 64)+r*r*later,
        "create on repeat": cheapest+r*r*(F(3, 64)+later+write),
        "no sign access": means["+-"]["advance", "Adaptive", 0].total()-base,
    }
    for label, cost in tests.items():
        print("conflict, deferred installation lower bound,", label, cost)
        assert cost > witness
    blocked = excess(start, r, 1-r)+now
    assert blocked > tests["no sign access"]
    print("conflict, enabling consumes update, lower bound", blocked)

    menu = p["menus"]
    one = menu["outside"]["One"][0]
    assert one == menu["outside"]["Adaptive"][0] == menu["outside"]["Wait"][0]
    assert p["policies"][one]["actions"] == p["policies"][menu["reserved"]["One"][0]]["actions"]
    assert p["policies"][one]["enable"] == ["+-", "-+"]
    assert p["policies"][menu["outside"]["One"][1]]["enable"] == ["+-+-", "-+-+"]
    for m, keys in menu["advance"].items():
        assert keys[0] == menu["consumes"][m][0]
    for h in ("++", "+-", "-+", "--"):
        agree = h[0] == h[1]
        b = means[h]
        paid = b["reserved", "One", 0]
        rental = b["outside", "One", 0]
        growth = b["advance", "Adaptive", 0]
        assert rental.total()-paid.total() == (-F(3, 112) if agree else F(3, 448))
        if agree:
            assert rental.total() == growth.total() < base+now
        else:
            assert rental.total() == base+witness
            assert growth.total() == base+tests["no sign access"]
        print(h, "One minus Adaptive, advance", paid.total()-growth.total(),
              "outside", rental.total()-b["outside", "Adaptive", 0].total())
    print("unconditional resident floor", base+F(3, 32))
    assert base+F(3, 32) > means["all"]["reserved", "One", 0].total()


if __name__ == "__main__":
    panel = read()
    averages, _ = evaluate(panel)
    certificate(panel, averages)
