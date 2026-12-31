"""Verify a lower certificate with integer arithmetic. No search solver needed."""
from fractions import Fraction as F
from functools import cache
from itertools import product
from pathlib import Path
from typing import NamedTuple
import json

S = 10**9
BIT = S // 40
DEN = 224**2
SIGNS = (-1, 1)
PAIRS = tuple(product(SIGNS, repeat=2))
SITES = (0, 2, 4)
EDIT = F(5199, 784)


class Price(NamedTuple):
    M: int
    A: int
    B: int
    c: int
    D: int
    same: int
    diff: int
    old: int
    rare: int
    diagonal: int


ZERO = Price(*([0]*10))


def orbit(mask):
    return min(mask, (mask >> 2) | ((mask & 3) << 4),
               (mask >> 4) | ((mask & 15) << 2))


def read(book=None):
    table = {}
    src = 'missing.txt' if book else 'prices.txt'
    for line in Path(src).read_text().splitlines()[1:]:
        columns = line.split()
        if book:
            if columns.pop(0) != book:
                continue
            columns.insert(0, '47')
        mask, t, i, *row = map(int, columns)
        p = Price(*row)
        assert min(row) >= 0 and p.c <= S
        assert not (t == 1 and any(p[1:5]))
        assert not (t == 3 and any(p[5:]))
        assert not (t == 2 and p.rare or t == 1 and p.diagonal)
        assert not (not mask >> i & 1 and (p.A or p.c or p.D))
        assert not (not mask >> ((i-1) % 6) & 1 and p.B)
        assert (mask, t, i) not in table
        table[mask, t, i] = p
    assert len(table) == (9 if book else 24*9)
    return table


def mass(x, a):
    return 7 if x == a else 1  # a=0 denotes a fair initial sign


def weights(x0, u0):
    return tuple(mass(x, x0)*mass(u, u0) for x, u in PAIRS)


@cache
def parts(n):
    if n == 1:
        return ((0,),)
    return tuple(p+(k,) for p in parts(n-1) for k in range(min(4, max(p)+2)))


def extra(p, w):
    cells = [0]*4
    for k, n in zip(p, w):
        cells[k] += n
    size = sum(bool(n) for n in cells)
    if size <= 2:
        return 0
    return sum(w) - (max(cells) if size == 3 else 0)


def risk(p, w, v):
    """Weighted, unnormalized within-cell sum of squares in service units."""
    n, a = [0]*4, [0]*4
    total = 0
    for k, b, x in zip(p, w, v):
        n[k] += b
        a[k] += b*x
        total += b*x*x
    return (total - sum(F(y*y, b) for b, y in zip(n, a) if b))/DEN


def down(r, k):
    return (k*r.numerator)//r.denominator


def lost(p, w):
    return sum(n for j, n in enumerate(w) if p[j] == p[j ^ 2])


def blind(p):
    return p[0] == p[1] and p[2] == p[3]


def key(p):
    names = list(dict.fromkeys(p))
    return tuple(names.index(a) for a in p)


def allows(f, j):
    return len(set(zip(f, j))) == len(set(f))


@cache
def choices(p):
    return tuple(f for f in parts(4) if allows(f, p))


@cache
def jrows(u0, y, v, q):
    """One J over singletons or pairs. Rows are ordered by branch, X, U."""
    w = weights(1, u0)
    branches = [(0, 0, 1)] if not y and not v else [(y, v, q), (-y, -v, 1)]
    wt = tuple(b*n for _, _, b in branches for n in w)
    targets = [4*(x+r)+81*(u+s) for r, s, _ in branches for x, u in PAIRS]
    future = [81*(x+r) for r, _, _ in branches for x, _ in PAIRS]
    together = y and not v
    rows = []
    for j in parts(len(wt)):
        if together:
            # f cannot use Y. It must refine both restrictions of J.
            req = (key(tuple(zip(j[:4], j[4:]))),)
            # Give U, then price the uncertainty of X+Y, including mixtures.
            residual = sum(risk(j[k::2], wt[k::2], future[k::2]) for k in (0, 1))
        else:
            req = tuple(key(j[r:r+4]) for r in range(0, len(wt), 4))
            residual = F(0)
        rows.append((req, extra(j, wt)*BIT, risk(j, wt, targets),
                     lost(j, wt), residual))
    return rows


def even(t, u0, here, nxt, equipped, downstream, discounted, split=0):
    """Minimize an even contribution, subtracting all credits assigned elsewhere."""
    w = weights(1, u0)
    n = sum(w)
    a, c, d = (0, here.c, here.D) if discounted else (here.A, 0, 0)
    assert c+split <= S
    # Charge f once, including the transfer for losing X at the odd output.
    cost = {f: BIT*extra(f, w)+here.M*lost(f, w)-a*n*blind(f)
            for f in parts(4) if equipped or blind(f)}
    fp = {p: min((cost[f] for f in choices(p) if f in cost), default=None)
          for p in parts(4)}

    def mode(y=0, v=0, q=1, credit=0):
        together = y and not v
        den = n*(q+1 if y or v else 1)
        best = None
        for req, length, loss, dx, future in jrows(u0, y, v, q):
            if any(fp[p] is None for p in req):
                continue
            first = fp[req[0]]*(den//n) if len(req) == 1 else q*fp[req[0]]+fp[req[1]]
            val = first + length*(S-split)//S + down(loss, S-c-split)
            if together:
                if downstream:
                    val += down(future, nxt.c)-nxt.D*den
                else:
                    # After disclosing the old odd sign, refund its pairing credit.
                    val += S*den*81**2*7//(16*DEN)-nxt.old*den
            else:
                val += nxt.A*dx
            if best is None or val < best:
                best = val
        return best//den + d - credit

    base = mode()
    if t == 3:
        return base
    options = [base, mode(1, 0, 7, here.same), mode(-1, 0, 7, here.diff)]
    for s in SIGNS:
        options.append(mode(0, s, 1 if t == 1 else 7, here.old))
        if t == 2:
            options.extend(mode(r, s, 49, here.diagonal) for r in SIGNS)
    if t == 1:
        # One rare old-sign collision with two common singleton cells.
        # The optimal common J may vary with W but f cannot vary with Y.
        assert not discounted and n == 16
        joint = {}
        for f in cost:
            common = min(bits + down(err, S) + nxt.A*dx
                         for (j,), bits, err, dx, _ in jrows(0, 0, 0, 1)
                         if allows(f, j))
            joint[f] = 8*cost[f] + 7*common
        best = {p: min((joint[f] for f in choices(p) if f in joint), default=None)
                for p in parts(4)}
        for (p, r), bits, err, dx, _ in jrows(0, 0, 1, 1):
            if best[p] is not None and best[r] is not None:
                joint_bill = best[p]+best[r]+bits+down(err, S)+nxt.A*dx
                options.append((joint_bill - 2*n*here.rare)//(16*n))
    return min(options)


@cache
def oddrows(z0, v0, x0, mixed, book):
    w = weights(z0, v0)
    xs = SIGNS if mixed else (x0,)
    wt = tuple(mass(x, x0)*n for x in xs for n in w)
    targets = [112*x+4*z+81*v for x in xs for z, v in PAIRS]
    rows = {}
    for h in parts(4):
        if book == "binary" and max(h) > 1:
            continue
        ids = [b*(max(h)+1)+k for b in range(len(xs)) for k in h]
        h_fee = extra(h, w)*BIT*(sum(wt)//sum(w))
        if book == 'wide':
            # Keep 13/20 of the length fee and add 7/20 of a half-bit fee.
            h_fee = (13*h_fee + 7*BIT*(sum(wt)//2))//20
        for j in parts(max(ids)+1):
            g = tuple(j[i] for i in ids)
            val = h_fee+BIT*extra(g, wt)+down(risk(g, wt, targets), S)
            k = h, lost(g, wt)
            if k not in rows or val < rows[k]:
                rows[k] = val
    return sum(wt), rows


def transfer(t, h, w, p, same):
    """Total credit in units of w. Use exactly one grouping per first book."""
    fresh = lost(h, w)
    if fresh:
        return fresh*(p.same if same else p.diff)
    old = sum(m for j, m in enumerate(w) if h[j] == h[j ^ 1])
    if old:
        return old*(p.rare if t == 1 and old*8 == sum(w) else p.old)
    if t == 2:
        return p.diagonal*sum(m for j, m in enumerate(w)
                              if h[j] == h[j ^ 3] and m != w[j ^ 3])
    return 0


def odd(t, v0, x0, same, here, nxt, left, equipped, book=None):
    # Reflect signs to put z0=+1. 'same' says that U=z0.
    w = weights(1, v0)
    credit = {h: transfer(t, h, w, left, same) for h in parts(4)}
    options = []
    for mixed in (0, 1):
        den, rows = oddrows(1, v0, x0, mixed, book)
        for (h, dz), bill in rows.items():
            if not equipped and not blind(h):
                continue
            value = bill + nxt.B*dz + credit[h]*(den//sum(w))
            options.append(value//den - mixed*here.M - blind(h)*here.B)
    return min(options)


def prove(table, mask, book=None):
    data = {}
    for t, i in product((1, 2, 3), SITES):
        here = table[mask, t, i]
        nxt = table.get((mask, t+1, (i+2) % 6), ZERO)
        left = table[mask, t, (i-2) % 6]
        equipped = (mask >> i) & 1
        downstream = (mask >> ((i+2) % 6)) & 1
        olds = (0,) if t == 1 else SIGNS
        split = 7*S//20 if book == 'wide' and (t, i) == (2, 2) else 0
        restriction = book if (t, i) == (2, 4) else None
        e = [min(even(t, u, here, nxt, equipped, downstream, k, split)
                 for k in range(1+int(t > 1 and equipped))) for u in olds]
        o = [odd(t, v, x, same, here, nxt, left, mask >> ((i-1) % 6) & 1, restriction)
             for v, x, same in product(olds, SIGNS, (False, True))]
        data[f'{t}{i}'] = [e, o]
    lower = F(5589, 1024)+F(mask.bit_count(), 8)
    lower += sum(F(sum(v), len(v)*S) for rows in data.values() for v in rows)
    return lower, data


def main():
    table = read()
    checks = {mask: prove(table, mask) for mask in sorted(set(map(orbit, range(64))))}
    storage = [checks[orbit(m)][0] for m in range(64)]
    assert F(146**2, 16*DEN) > F(1, 40)
    missing = {b: prove(read(b), 47, b) for b in ('binary', 'wide')}
    print('missing', [(b, str(r), float(r)) for b, (r, _) in missing.items()])
    assert checks[47][0] < EDIT
    storage = [max(v, min(r for r, _ in missing.values())) if orbit(m) == 47 else v
               for m, v in enumerate(storage)]
    assert min(storage[:-1]) > EDIT > storage[63]
    print('full', storage[63], float(storage[63]))
    print('best proper', storage.index(min(storage[:-1])), min(storage[:-1]),
          float(min(storage[:-1])))
    data = dict(scale=S, storage=storage, switch=EDIT,
                orbit47_before=checks[47][0], missing=missing,
                intercepts={m: row for m, (_, row) in checks.items()})
    Path('lower.json').write_text(json.dumps(data, default=str, indent=2)+'\n')


if __name__ == '__main__':
    main()
