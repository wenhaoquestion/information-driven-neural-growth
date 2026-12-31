"""Verify the seals before scoring. Print all candidates and directed fee intervals."""
from fractions import Fraction as F
from hashlib import sha256
import json

import history as h
import plan


def fmt(value):
    return f"{float(value):.12f}"


def interval(value):
    # Every total has at most 128 singly rounded conditional risks.
    radius = F(128, h.UNIT)
    scale = 10**14
    lo = int((value-radius)*scale//1)
    hi = -int(-(value+radius)*scale//1)
    assert 0 < lo <= hi and hi-lo <= 2
    return f"[{lo//scale}.{lo%scale:014d}, {hi//scale}.{hi%scale:014d}]"


def run(panels):
    private, pooled = panels
    ledgers, singles, winners = {}, {}, {}
    print("Code | Error | Orders | Rentals | Installed | Entry | Rental fees | "
          "Order fees | Installed fees | Bill | First rentals")
    for name, panel in zip(("Local", "Pooled"), panels):
        graph, tables, roots, selected = panel
        for flexible in (0, 1):
            family = name+("-A" if flexible else "-F")
            costs = {}
            for (flex, idx), value in roots.items():
                if flex != flexible:
                    continue
                label = h.LABELS[idx]
                key = family+"-"+label
                initial = tuple("NRL".index(c) for c in label)
                if name == "Local":
                    accounts = []
                    for side, mode in enumerate(initial):
                        denied = label == "RR" and side == 1
                        cache_key = flex, mode, denied
                        if cache_key not in singles:
                            singles[cache_key] = h.private(private, *cache_key)
                        accounts.append(singles[cache_key])
                    independent, pi = h.private_joint(accounts, False)
                    common, pc = h.private_joint(accounts, True)
                    assert independent == common
                    if label == "NN" and flexible:
                        joint_orders = pi, pc
                else:
                    accounts = h.pooled(pooled, flexible, initial)
                row = tuple(map(sum, zip(*(a.mean() for a in accounts))))
                if name == "Local":
                    assert row == independent
                assert abs(row[-1]-F(value, plan.Q)) < F(1, 10**65)
                ledgers[key] = [a.dates for a in accounts]
                first = sum(sum(a.rentals[0]) for a in accounts)
                assert first in (0, 2*h.M)
                print(key, *map(fmt, row), first//(2*h.M), sep=" | ")
                costs[idx] = row
            win = selected[flexible]
            assert all(k == win or row[-1]-costs[win][-1] > F(1, 10**64)
                       for k, row in costs.items())
            winners[family] = costs[win]
            print("Winner", family, h.LABELS[win])
    print("Joint private P(both order) with adaptive NN, independent and common",
          *map(fmt, joint_orders))
    print("SHA-256 of date weights", sha256(json.dumps(ledgers, separators=(",", ":")).encode()).hexdigest())
    for name, panel in zip(("Local", "Pooled"), panels):
        for flexible in (0, 1):
            family = name+("-A" if flexible else "-F")
            label = h.LABELS[panel[3][flexible]]
            for side, (orders, _, _) in enumerate(ledgers[family+"-"+label]):
                dates = [t+1 for t, w in enumerate(orders) if any(w)]
                print(family, "AB"[side], "order dates", *(dates or ["none"]))
    pf, pa, sf, sa = (winners[k][-1] for k in ("Local-F", "Local-A", "Pooled-F", "Pooled-A"))
    for bill, old in ((pf, "60.844647673959"), (pa, "60.838255127456")):
        assert abs(bill-F(old)) <= F(2, 10**12)
    print("Independent disclosure fees, both classes exactly 0 by separation")
    print("Local timing saving", interval(pf-pa))
    print("Common fixed break-even", interval(pf-sf))
    print("Common adaptive break-even", interval(pa-sa))
    if sf == sa:
        assert winners["Pooled-A"] == winners["Pooled-F"]
        assert pooled[3][0] == pooled[3][1]
        label = h.LABELS[pooled[3][0]]
        assert ledgers["Pooled-F-"+label] == ledgers["Pooled-A-"+label]
        assert winners["Pooled-A"][1] == 0
        print("Common pooled timing tie by an order-free adaptive optimum")
    else:
        print("Common pooled timing saving", interval(sf-sa))


if __name__ == "__main__":
    run(plan.verify())
