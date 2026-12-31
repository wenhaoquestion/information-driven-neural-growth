"""Forward replay after verifying the opportunity seal."""
from fractions import Fraction as F
from hashlib import sha256

from dates import verify
from baseline import OPEN, Q, PAIR, OLD
from observations import first, posterior_map, START
import replay

FEE = F(1, 125)
D, WIDTH = replay.D, replay.WIDTH


def restrict(grids, layers, codes):
    # A defaults to never buying once opportunities are exhausted. A bought
    # port always switches to the released installed column, including today.
    out = {s: [list(table) for table in grid] for s, grid in grids.items()}
    for s, grid in out.items():
        for table in grid:
            table[3] = bytearray(table[0])
    for day, actions in codes.items():
        for (s, k), code in zip(layers[day], actions, strict=True):
            table = out[s][day-2]
            assert code in (0, 1, 3, 4)
            if code == 4:
                table[3][k] = 4+table[2][k]
            elif code != 3:
                table[3][k] = code
    return out


def bits():
    joint, seen, loss = first("common", OPEN)
    # Conditional on X or Z, A matches with 7/8 or 1/2. B's signs differ
    # half the time and then Z wins with probability 1/8 or 7/8.
    for i in (0, 1):
        for j in (0, 1):
            mass = 9*(1, 7)[i]*(15, 1)[j]+7*4*(9, 7)[j]
            assert F(joint[str(i)+str(j)], START) == F(mass, 2048)
    print("joint 00 01 10 11", *(F(joint[key], START) for key in sorted(joint)))
    return seen, loss


def forward(menu, bill, grids, graph, seen, loss):
    states, sizes, ids, _ = graph
    lookup = posterior_map(states[:sizes[2]])
    run = replay.private(ids, grids)
    ledger = []
    for side, p in enumerate(OPEN):
        timing = "adaptive" if menu == "full" or (menu and side == 0) else "fixed"
        day, args = replay.start(p, timing, seen[side], lookup)
        later, error = run(*args)
        loss += error
        ledger.append([day]+later)
    assert ledger[0][0] == (0, 0, 0) and ledger[1][0] == (0, D, 0)
    assert all(x == u == 0 for x, _, u in ledger[1])
    assert all(r == 0 for _, r, _ in ledger[0])
    purchases = {t: F(x, D) for t, (x, _, _) in enumerate(ledger[0], 1) if x}
    if menu != "full":
        assert tuple(purchases) == menu
    orders, rentals, uses = (F(sum(col), D) for col in zip(*(ledger[0]+ledger[1])))
    assert orders == sum(purchases.values()) <= 1
    fees = [F(1, 16), F(2, 16), rentals*F(9, 32), orders/2, uses*F(5, 32)]
    gross = loss+sum(fees)
    assert F(bill, Q) <= gross+WIDTH and gross <= F(bill+PAIR, Q)
    fee = FEE if menu else 0
    name = "full" if menu == "full" else "+".join(map(str, menu)) or "fixed"
    print(name, *(replay.display(v) for v in (
        loss, orders, rentals, uses, *fees, sum(fees), gross, fee, gross+fee)))
    if menu != "full":
        print("  exercise", *(f"{t}={v}" for t, v in purchases.items()), "never", 1-orders)
    digest = sha256("".join(f"{x} {r} {u}\n" for side in ledger
                            for x, r, u in side).encode()).hexdigest()
    print("  ledger", digest)
    if not menu or menu == "full":
        tag = "common-adaptive-both" if menu else "common-fixed-both"
        text = (OLD/"results.txt").read_text().splitlines()
        i, = [i for i, line in enumerate(text) if line.startswith(tag+" ")]
        assert text[i+1].endswith(digest)
    return gross, loss, ledger[1]


def bracket(v, width=WIDTH, scale=10**14):
    low = (v-width)*scale//1
    high = -((width-v)*scale//1)
    assert low > 0 and high-low <= 2
    return f"[{low//scale}.{low%scale:014d}, {high//scale}.{high%scale:014d}]"


def main():
    seal, graph, grids, layers, policies, bills, full, rejected, controls = verify()
    for (timing, direction), (v, n, ties) in controls.items():
        print(timing, direction, f"{ties}/{n}", replay.display(F(v, Q)))
    print("minimum other opening lower bound minus fixed",
          (rejected-bills[()]-PAIR)*10**12//Q, "units of 1e-12 or more")
    print("active dates", len(seal["candidate_dates"]), "pairs", sum(len(d) == 2 for d in bills))
    seen, loss = bits()
    print("menu error orders rentals uses entry bits rent_cost order_cost use_cost",
          "charges before_fee option_fee with_fee")
    scores = []
    for menu in ((), *policies, "full"):
        g = restrict(grids, layers, policies[menu]) if menu in policies else grids
        cost = full if menu == "full" else bills[menu]
        scores.append(forward(menu, cost, g, graph, seen, loss))
    (f, _, renter), (one, _, a), (two, _, b), (unlimited, _, r) = scores
    assert renter == a == b == r
    print("one gross saving", bracket(f-one))
    print("one fee shortfall", bracket(FEE-(f-one)))
    print("two gross saving", bracket(f-two))
    print("second incremental", bracket(one-two))
    net = f-two-FEE
    print("two fee", "surplus" if net > 0 else "shortfall", bracket(abs(net)))
    print("full gross saving", bracket(f-unlimited))
    print("full fee surplus", bracket(f-unlimited-FEE))
    print("full over two", bracket(two-unlimited))
    for dates in policies:
        rank = sorted((v, d) for d, v in bills.items() if len(d) <= len(dates))
        (best, choice), (other, alt) = rank[:2]
        assert choice == dates
        print(choice, "next menu", alt, "gap", bracket(F(other-best, Q), F(PAIR, Q)))
        delta, span = bills[()]-best, bills[()]-full
        assert 0 < delta < span-PAIR
        print("fraction of full gain", bracket(F(delta, span), F(2*PAIR, span-PAIR)))


if __name__ == "__main__":
    main()
