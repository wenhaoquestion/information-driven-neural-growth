"""Forward self-check of the sealed meter policy, tracking both source masses."""
from collections import Counter, defaultdict
from fractions import Fraction as F
from hashlib import sha256

from design import verify, OPEN, EMPTY, STOCK, Q, FEE, EPS
from observations import first, START, posterior_map, increments, weights, error_fraction

U = 1 << 192
ERR = F(126, U)


def dec(x, places=12):
    v = round(x*10**places)
    a, b = divmod(abs(v), 10**places)
    return ("-" if v < 0 else "")+f"{a}.{b:0{places}d}"


def interval(lo, hi, places=15):
    d = 10**places
    a, b = lo*d//1, -((-hi*d)//1)
    assert F(a, d) <= lo <= hi <= F(b, d)
    return f"[{dec(F(a, d), places)}, {dec(F(b, d), places)}]"


def trace(graph, records, actions, stock=None):
    """Stock belongs to the environment only. None selects B's rental policy."""
    lookup = posterior_map(graph[0][:graph[1][2]])
    hist = defaultdict(lambda: [0, 0])
    for left, right in records.values():
        s, i, j = lookup[F(left, right)]
        cell = hist[s, i, j, 0]
        cell[0] += left
        cell[1] += right
    loss = 0
    den = START
    paid = denied = decline_x = 0
    for t in range(2, 65):
        nxt = defaultdict(lambda: [0, 0])
        for (s, i, j, g), (x, z) in hist.items():
            a, b = weights(s, i, j)
            assert a*z == b*x
            idx = graph[2][i, j]
            # Encode denial as -1-g so we can still audit cumulative use.
            read = actions[s, t, g if g >= 0 else EMPTY][idx]
            if read == 2:
                if stock is None:
                    paid += x+z
                elif g < stock:
                    assert g >= 0
                    paid += x+z
                    g += 1
                else:
                    assert g == stock
                    denied += x+z
                    g = -1-g
                    read = actions[s, t, EMPTY][idx]
                    assert read in (0, 1)
                    if read == 0:
                        decline_x += x+z
            symbol = "XZB"[read]
            num, div = error_fraction(s, i, j, symbol)
            loss += (x+z)*(num*U//div)
            for di, dj, l, h in increments(symbol):
                dst = nxt[s, i+di, j+dj, g]
                dst[0] += x*l
                dst[1] += z*h
        den *= 32
        paid *= 32
        denied *= 32
        decline_x *= 32
        loss *= 32
        assert tuple(map(sum, zip(*nxt.values()))) == (9*den//16, 7*den//16)
        hist = nxt
    end = Counter()
    if stock is not None:
        for (*_, g), cell in hist.items():
            used = g if g >= 0 else -1-g
            assert 0 <= used <= stock and (g >= 0 or used == stock)
            end[stock-used] += F(sum(cell), den)
        assert sum(end.values()) == 1
        assert sum(j*w for j, w in end.items()) == stock-F(paid, den)
        assert 0 <= decline_x <= denied <= den*end[0]
    return F(loss, den*U), F(paid, den), F(denied, den), F(decline_x, den), end


def main():
    receipt, graph, tables, rows, policies, excess = verify()
    _, records, initial = first("common", OPEN)
    rents = {(s, t, 0): data for (n, s, t, m), data in tables.items() if n == 1 and m == "R"}
    partner, rental, *_ = trace(graph, records[1], rents)
    rental += 1
    fixed = F(3, 16)+F(9, 32)*rental
    print("Each pair: rental uses and ordinary charges including entry and two bits",
          dec(rental), dec(fixed))
    dist = [F(0), F(0), F(0), F(1)]
    total = used = loss = refused = F(0)
    for n in (3, 2, 1):
        assert list(map(str, dist)) == receipt["priors"][3-n]
        print("pair", 4-n, "entry law", *map(dec, dist))
        print("stock grants denial fallback_X fallback_Z error paid end[0..3] exact row hash")
        nxt = [F(0)]*4
        risk = grants = denials = F(0)
        for k, p in enumerate(dist):
            if not p:
                continue
            a, count, no, dx, end = trace(graph, records[0], policies[n], k)
            err = initial+partner+a
            bill = err+fixed+FEE+count/3
            values = [count, no, dx, no-dx, err, bill, *(end[j] for j in STOCK)]
            raw = " ".join(map(str, values[:4]+values[6:])).encode()
            print(k, *map(dec, values), sha256(raw).hexdigest())
            risk += p*err
            grants += p*count
            denials += p*no
            for j in STOCK:
                nxt[j] += p*end[j]
        cost = risk+fixed+FEE+grants/3
        total += cost
        loss += risk
        used += grants
        refused += denials
        assert sum(nxt) == 1 and used+sum(j*nxt[j] for j in STOCK) == 3
        print("mean grants denials error paid", *map(dec, (grants, denials, risk, cost)))
        dist = nxt
    public = F(rows[3, 3][0], Q)+3*FEE
    binding = 3*F(rows[1, "binding"][0], Q)
    separate = 3*(F(rows[1, 1][0], Q)+FEE)
    assert total == loss+3*(fixed+FEE)+used/3
    assert total+3*ERR >= public
    assert abs(total-public-sum(excess.values())/Q) < 4*ERR
    print("exit law", *map(dec, dist))
    print("grants denials unused error ordinary spot fees total")
    print(*map(dec, (used, refused, 3-used, loss, 3*fixed, used/3, 3*FEE, total)))
    for label, v in (("binding", binding), ("separate", separate), ("public", public)):
        print(label, interval(v, v+F(EPS, Q)))
    for n in (2, 1):
        print("pair", 4-n, "excess with public future", interval(
            (excess[n]-EPS)/Q, (excess[n]+EPS)/Q))
    print("feasible private", interval(total, total+3*ERR))
    assert public < total < total+3*ERR < binding < separate


if __name__ == "__main__":
    main()
