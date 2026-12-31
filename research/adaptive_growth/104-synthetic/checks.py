"""Check separability, the first constrained decision and the two-member exception."""
from collections import defaultdict
from fractions import Fraction as F
from functools import cache
from itertools import product

import plan
from replay import odds, step, UNIT, ACTIVE, RENT, fmt

SCALE = plan.Q//UNIT


def kernel(graph):
    states, sizes, ids, _ = graph
    rows = []
    for state in states[:sizes[8]]:
        a, b = odds(state)
        actions = []
        for action in range(3):
            cost, moves = step(state, action)
            events = [(ids[dst], a*l+b*r) for dst, l, r in moves]
            assert sum(w for _, w in events) == 32*(a+b)
            actions.append((cost, events))
        rows.append((32*(a+b), actions))
    return rows


def check_split(rows, sizes, boundary):
    # Even after a split, evaluate every unconstrained read pair with the full
    # product of the observed-history weights. Check both possible contracts.
    pairs = 0
    for t in range(9):
        for mode, rate in ((RENT, 9), (ACTIVE, 5)):
            lval, rval = boundary[t+1][mode], boundary[t+1][RENT]
            for i, (d, left) in enumerate(rows[:sizes[t]]):
                for j, (e, right) in enumerate(rows[:sizes[t]]):
                    best = 200*UNIT
                    for a, (x, lx) in enumerate(left):
                        for b, (y, ly) in enumerate(right):
                            carry = sum(p*q*(lval[s]+rval[v]) for s, p in lx for v, q in ly)
                            charge = (rate*(a == 2)+9*(b == 2))*UNIT//32
                            best = min(best, x+y+charge+carry//(d*e*SCALE))
                    split = boundary[t][mode][i]+boundary[t][RENT][j]
                    assert abs(best*SCALE-split) <= 4*SCALE
                    pairs += 1
    print("Unconstrained one-step product checks", pairs)


def first_request(rows, boundary, windows):
    # Independently evaluate both single-read alternatives for a member who
    # cannot rent on request one, including the value of future rental rights.
    d, actions = rows[0]
    future = boundary[1][RENT]
    singles = [UNIT//16+loss+sum(w*future[k] for k, w in events)//(d*SCALE)
               for loss, events in actions[:2]]
    forced = min(singles)
    first = (plan.BUY+boundary[0][ACTIVE][0])//SCALE
    member = (plan.ENTRY+boundary[0][RENT][0])//SCALE
    late = boundary[0][plan.BUY_LATER][0]//SCALE
    assert member < late < first < forced < first+UNIT//16
    for flex in (0, 1):
        assert abs((member+forced)*SCALE-windows[1, flex][1][2]) <= 4*SCALE
    print("Enrolled first read limited to X or Z", *[fmt(F(v, UNIT)) for v in singles])
    print("Minimum minus nonmember first-date bill", fmt(F(forced-first, UNIT)))
    print("Minimum minus nonmember conditional bill", fmt(F(forced-late, UNIT)))


def divergences(h, rows, sizes, fixed, adaptive):
    """Mass of the first difference on the common paths, not unused table rows."""
    dist = {(0, 0): F(1)}
    different = {}
    for t in range(h):
        nxt = defaultdict(F)
        for (i, j), mass in dist.items():
            index = i*sizes[t]+j
            c, z = fixed[t][index], adaptive[t][index]
            if c != z:
                different[t, i, j, c, z] = mass
                continue
            d, left = rows[i]
            e, right = rows[j]
            for (k, p), (v, q) in product(left[c//3][1], right[c%3][1]):
                nxt[k, v] += mass*F(p*q, d*e)
        assert sum(nxt.values())+sum(different.values()) == 1
        dist = nxt
    return different


def compare_members(rows, graph, boundary, windows):
    states, sizes, ids, _ = graph
    first_member = plan.ENTRY+plan.BUY+boundary[0][ACTIVE][0]
    rent = plan.ENTRY+boundary[0][RENT][0]
    for h in range(9):
        fixed, vf, _ = windows[h, 0]
        adaptive, va, _ = windows[h, 1]
        # Even if both entry fees were compulsory, fixed finite dates lose.
        assert vf[2]+256 < min(2*first_member, first_member+rent)
        diff = divergences(h, rows, sizes, fixed, adaptive)
        if h < 8:
            assert not diff and vf[2] == va[2]
            continue
        k = ids[2, -3]
        assert set(diff) == {(4, k, k, 7, plan.ORDER_A)}
        probability, = diff.values()
        assert probability == F(790321, 1073741824)
        print("First reachable difference with two memberships at h=8")
        print("Request 5, odds for each", F(*odds(states[k])), "probability", probability)

    @cache
    def continue_fixed(t, i, j):
        if t == 8:
            return (boundary[t][RENT][i]+boundary[t][RENT][j])//SCALE
        a, b = divmod(fixed[t][i*sizes[t]+j], 3)
        d, left = rows[i]
        e, right = rows[j]
        x, lx = left[a]
        y, ly = right[b]
        carry = sum(p*q*continue_fixed(t+1, s, v) for s, p in lx for v, q in ly)
        return x+y+9*UNIT//32*((a == 2)+(b == 2))+carry//(d*e)

    order = (plan.BUY+boundary[4][ACTIVE][k]+boundary[4][RENT][k])//SCALE
    conditional = F(continue_fixed(4, k, k)-order, UNIT)
    saving = F(vf[2]-va[2], plan.Q)
    assert conditional > F(1, 1000) and abs(conditional*probability-saving) < F(1, 10**65)
    print("Conditional saving", fmt(conditional))
    print("Two-member saving", f"{float(conditional*probability):.15f}")


if __name__ == "__main__":
    graph, _, windows, boundary, _ = plan.verify()
    rows = kernel(graph)
    check_split(rows, graph[1], boundary)
    first_request(rows, boundary, windows)
    compare_members(rows, graph, boundary, windows)
