"""Verify the policy, then integrate uniform priority and first refusals."""
from fractions import Fraction as F
from hashlib import sha256
from itertools import product
from design import verify, stream, rivals, DAYS, G, UNIT, Q, FEE, HERE


def dec(x, digits=12):
    v = round(x*10**digits)
    a, b = divmod(abs(v), 10**digits)
    return ("-" if v < 0 else "")+f"{a}.{b:0{digits}d}"


def interval(a, b, digits=15):
    d = 10**digits
    x, y = a*d//1, -((-b*d)//1)
    assert F(x, d) <= a <= b <= F(y, d)
    return f"[{dec(F(x, d), digits)}, {dec(F(y, d), digits)}]"


def receipt(values):
    return sha256(" ".join(map(str, values)).encode()).hexdigest()


def aggregate(events):
    # Before exhaustion, all potential histories coincide with actual ones.
    # A denied applicant makes no more attempts. Use only the first denied
    # event per stream for counts, even when other streams have been denied.
    exit_law = [0]*4
    daily = []
    paid = gain = multiple = collision = clash_denied = 0
    for t in DAYS:
        multi = block = denied = served = earned = 0
        for triple in product(*(e[t].items() for e in events)):
            used = sum(k for (k, _), _ in triple)
            asks = sum(r for (_, r), _ in triple)
            left = max(0, 3-used)
            u, v, w = [p for _, (p, _) in triple]
            mass = u*v*w
            if t == 64:
                exit_law[max(0, left-asks)] += mass
            if not left or not asks:
                continue
            multi += mass*(asks > 1)
            block += mass*(asks > left)
            denied += mass*max(0, asks-left)
            served += mass*min(left, asks)
            for _, (p, x) in triple:
                if x:
                    earned += x*(mass//p)*(6*min(asks, left)//asks)
        daily.extend((multi, block, denied, served))
        paid += served
        gain += earned
        multiple += multi
        collision += block
        clash_denied += denied
    scale = UNIT**3
    assert sum(exit_law) == scale
    assert 3*scale-paid == sum(i*v for i, v in enumerate(exit_law))
    assert collision <= exit_law[0]
    # Cross-check each potential gain against marginal win probabilities.
    direct = 0
    for i, e in enumerate(events):
        prices = rivals(*(events[j] for j in G if i != j))
        direct += sum(x*prices[t, g][0] for t in DAYS
                      for (g, a), (_, x) in e[t].items() if a)
    assert direct == gain
    return ([F(v, scale) for v in daily], [F(v, scale) for v in exit_law],
            F(paid, scale), F(gain, 6*scale*Q), F(multiple, scale),
            F(collision, scale), F(clash_denied, scale))


def denials(graph, empty, policy, prices):
    # Evaluate the event that the last potential application fails. It is
    # equivalent to at least one denial, since the actual stream stops there.
    from design import start, c
    from collections import defaultdict
    hist = {k: [*v, 0, 0] for k, v in start(graph).items()}
    for t in DAYS:
        nxt = defaultdict(lambda: [0]*4)
        for (s, idx, g), (x, z, u, v) in hist.items():
            apply = g < 3 and policy[s, t, g][idx]
            if apply:
                u = x*(6*UNIT**2-prices[t, g][0])
                v = z*(6*UNIT**2-prices[t, g][0])
            r = 2 if apply else empty[s, t][idx]
            i, j = graph[0][idx]
            for l, h, a, b in c.ROWS[r]:
                cell = nxt[s, graph[2][i+a, j+b], g+int(apply)]
                for k, value in enumerate((x, z, u, v)):
                    assert value%16 == 0
                    cell[k] += value//16*(l if k%2 == 0 else h)
        hist = nxt
    return F(sum(u+v for x, z, u, v in hist.values()), 6*UNIT**3)


def main():
    graph, codes, rows, model, gains, empty, seed, team, streams = verify()
    binding = 3*F(rows[1, "binding"][0], Q)
    separate = 3*(F(rows[1, 1][0], Q)+FEE)
    isolated = 3*(F(rows[1, 3][0], Q)+FEE)
    base = 3*(F(rows[1, 0][0], Q)+FEE)
    assert base == binding+3*FEE
    error = F(10**8, Q)
    line, = [r for r in (HERE.parent/"184-synthetic"/"bounds.txt").read_text().splitlines()
             if r.startswith("private optimum ")]
    lo, hi = map(F, line.split("[")[1][:-1].split(", "))
    print("binding, separate, isolated relaxation, runner-up opening gap")
    print(*map(dec, (binding, separate, isolated, F(rows[1, 3][3], Q))))
    for label, policies, events in (("seed", [seed]*3, [stream(graph, gains, empty, seed)]*3),
                                    ("team", team, streams)):
        daily, end, count, value, multi, clash, lost = aggregate(events)
        prices = [rivals(*(events[j] for j in G if i != j)) for i in G]
        refused = sum(denials(graph, empty, policies[i], prices[i]) for i in G)
        assert 0 <= lost <= refused <= 3
        bill = base-value
        print(label, "daily hash", receipt(daily), "exit hash", receipt(end))
        print("exit 0..3", *map(dec, end))
        print("positive-stock multi, oversubscribed, denied in clash, denied empty, grants")
        print(*map(dec, (multi, clash, lost, refused-lost, count)))
        print("spot cost, option fees, saved before fees", *map(dec, (count/3, 3*FEE, value)))
        print("feasible bill", interval(bill-error, bill+error))
        print("saving vs binding", interval(binding-bill-error, binding-bill+error))
        print("saving vs separate", interval(separate-bill-error, separate-bill+error))
        print("saving vs sequential", interval(lo-bill-error, hi-bill+error))
        if label == "seed":
            initial = bill
        else:
            print("gain over seed", interval(initial-bill-error, initial-bill+error))
            print("gap over relaxation", interval(bill-isolated-error, bill-isolated+error))
            assert bill+error < isolated+F(rows[1, 3][3], Q)
            assert bill+error < binding < separate


if __name__ == "__main__":
    main()
