"""Certify the nonnegative rental-price comparison using integer Bellman bounds."""
import plan

Q, FEE, ENTRY = plan.Q, plan.FEE, plan.ENTRY
H = 21*Q//64
GRID = 1 << 24
# Bisection proposals only. Check both sides below with directed bounds.
BRACKETS = (("adaptive D0", 5186656), ("fixed D0", 5229034), ("both D1", 5262363))


def rental(data, sizes, rate):
    value = [0]*sizes[-1]
    for length in reversed(sizes[:-1]):
        now = []
        for k in range(length):
            x, z, b = plan.choices(value, data[k])
            now.append(min(x, z, b+rate))
        value = now
    return value[0]+ENTRY


def controls(data, sizes):
    """No-rental optima and uniform margins at the separating price H."""
    # Active, no purchase, plain Adaptive0, member never (before entry).
    prev = [[0]*sizes[-1] for _ in range(4)]
    margins = [Q]*3
    count = 0
    for length in reversed(sizes[:-1]):
        now = [[] for _ in prev]
        for k in range(length):
            node = data[k]
            x, z, b = plan.choices(prev[0], node)
            live = min(x, z, b+plan.C)
            buy = live+FEE
            never = min(plan.choices(prev[1], node)[:2])
            adaptive = min(buy, *plan.choices(prev[2], node)[:2])
            u, v, w = plan.choices(prev[3], node)
            rent = min(u, v, w+H)
            for row, val in zip(now, (live, never, adaptive, rent)):
                row.append(val)
            # D0 at H vs pure rental. D1 single and D1 rented pair at H vs Never.
            margins[0] = min(margins[0], buy-rent)
            margins[1] = min(margins[1], FEE+min(x, z)-never)
            margins[2] = min(margins[2], FEE+b+H-never)
            count += 1
        prev = now
    assert count == 262144
    return count, margins, (adaptive, buy, never), ENTRY+rent


def lower(diff):
    """Certified decimal lower bound on a positive difference, rounded down."""
    assert diff > 64
    units = (diff-64)*10**12//Q
    assert units > 0
    return f"{units//10**12}.{units%10**12:012d}"


def main():
    if not __debug__:
        raise RuntimeError("enable assertions")
    graph = plan.lattice()
    sizes, data = graph[1], list(plan.nodes(graph))
    count, margins, targets, high_bill = controls(data, sizes)
    print("Decision nodes", count, "H = 21/64")
    print("Uniform lower bounds on premium at H")
    for label, margin in zip(("D0 order vs rent", "D1 single vs Never",
                              "D1 rented pair vs Never"), margins):
        print(label, lower(margin))
    a, f, n = targets
    print("Root lower bounds")
    print("MemberNever(H) minus PlainNever", lower(high_bill-n))
    print("PlainNever minus PlainFirst0", lower(n-f))
    print("PlainFirst0 minus PlainAdaptive0", lower(f-a))
    quote = rental(data, sizes, plan.R)
    print("PlainAdaptive0 minus MemberNever(9/32)", lower(a-quote))
    print("Tariff indices over", GRID)
    print("Choice | Left | Right | Target minus left bill >= | Right bill minus target >=")
    previous = plan.R
    for (label, j), target in zip(BRACKETS, targets):
        lo, hi = j*(Q//GRID), (j+1)*(Q//GRID)
        assert previous < lo < hi < H
        left = rental(data, sizes, lo)
        right = rental(data, sizes, hi)
        print(label, j, j+1, lower(target-left), lower(right-target), sep=" | ")
        previous = hi


if __name__ == "__main__":
    main()
