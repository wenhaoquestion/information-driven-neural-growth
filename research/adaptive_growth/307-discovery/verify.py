"""Reconstruct both order losses and each fee from marginal source laws."""
from fractions import Fraction as F
from hashlib import sha256
from itertools import product
from pathlib import Path
import json


def read(name):
    return json.loads(Path(name+'.json').read_text())


for seal in ('seal.sha256', 'second.sha256'):
    for row in Path(seal).read_text().splitlines():
        digest, f = row.split()
        assert sha256(Path(f).read_bytes()).hexdigest() == digest
plan, odd, score = map(read, ('plan', 'odd', 'score'))
B = (0, 1)


def s(bit):
    return 2*bit-1


def joined(*args):
    return ''.join(map(str, args))


def mean(rows):
    mass = 0
    total = None
    for m, *v in rows:
        mass += m
        if total is None:
            total = [0]*len(v)
        assert len(total) == len(v)
        for j, y in enumerate(v):
            total[j] += m*y
    return [F(n, mass) for n in total]


def loss(pred, a, b):
    # Order A gives two current signs. For B use the mean given the
    # predecessor history, plus the innovation from each delayed sign.
    return [(pred-a)**2, (pred-b)**2]


def early():
    # The fourth symbol marks an X flip when the other word omitted W.
    for x0, y0, u, w, dx, dy, dt, du, dw, fx, fy in product(B, repeat=11):
        p = 7**((dx, dy, dt, du, dw, fx, fy).count(0))
        a = x0 ^ dx
        b = y0 ^ dy
        fresh = s(a)+s(b)
        lag = s(u)+s(w)
        received = (0 if dx else s(u))+(0 if dy and dx else s(w))
        err1 = loss(4*fresh+9*received, 16*fresh, 12*lag)
        l = (not dt)*x0
        proxy = (not dx)*(int(u or w) if dy else u)
        r, v = u*(not dx), w*(not dy)
        m, n = u ^ du, w ^ dw
        h = 2 if fy else v ^ n
        f = 2 if fx else r ^ m
        table = plan['relay'][joined(a, b, v, h)]
        j = table['send'][joined(r, f, n)]
        assert table['change'][j] == fx
        fresh = s(a ^ fx)+s(b ^ fy)
        est = F(table['mean'][joined(proxy, l, j)])
        err2 = loss(4*fresh+est, 16*fresh, 12*(s(m)+s(n)))
        yield (p, *err1, *err2, int(dy or w), int(dy or dx or u), int(h != 0), len(j)-1)


def side(refined):
    for z, v, d, e, a, b in product(B, repeat=6):

        p = 7**((d, e, a, b).count(0))
        prev = z ^ d
        lag = v ^ a
        cur = prev ^ b
        ref = v*(not d)
        actual = s(lag)
        pred = F(actual)
        if b:
            if refined:
                pred = F(odd[joined(prev, z*(not e), ref)])
            else:
                pred = F(3, 4) if ref else F(-7, 12)
        # The common even sign cancels in both errors.
        err1 = loss(4*s(prev)+9*s(v)*(not d), 16*s(prev), 12*s(v))
        err2 = loss(4*s(cur)+9*pred, 16*s(cur), 12*actual)
        # f and the copied g have the same length law by translation.
        yield p, *err1, *err2, int(d or v), int(b or lag != ref)


def tag(old, initial, change, flip):
    if flip:
        return '?'+str(initial*(not change))
    return str(old)


def end():
    # Marginalize two independent lag paths to the terminal tables.
    for x, u, v, dx, dz, du, dv, fx, fz, nu, nv, nx in product(B, repeat=12):
        p = 7**((dx, dz, du, dv, fx, fz, nu, nv, nx).count(0))
        t = plan['final'][str(x)]
        name = tag(u ^ du, u, dx, fx)+'/'+tag(v ^ dv, v, dz, fz)
        k, d = t['labels'][name]
        ta = t['books'][k]
        a = x ^ nx
        b, c = u ^ du ^ nu, v ^ dv ^ nv
        h = ta['f'][joined(a, b)]
        j = ta['g'][h][joined(a, c)]
        val = F(t['values'][k][d][h][j])
        # Z2 is fair even given its two change flags. The term 3 Z2 is
        # independent of the above variables. Integrate its final flip.
        yield (p, (val-16*s(a))**2+193, (val-16*s(a)-12*s(c))**2+9,
               len(h)-1, len(j)-1)


def rebuild(refined):
    ea, eb, fa, fb, h, j, h2, j2 = mean(early())
    oa, ob, pa, pb, g, g2 = mean(side(refined))
    ta, tb, f3, g3 = mean(end())
    # At zero the reference is (4,4) or (16,4) in 32nds. A hidden
    # predecessor with no past costs 256, a one-step innovation costs 112.
    even = [(288, 32+512), (ea, eb+224), (fa, fb+224), (386+162, 18+18+224)]
    odds = [(144, 16+256), (oa, ob+112), (pa, pb+112), (ta, tb+112)]
    losses = [[[F(l, 1024) for l in x] for x in (aa, bb)]*3 for aa, bb in zip(even, odds)]
    fees = [[a, b]*3 for a, b in [(0, 0), (0, 0), (h, g), (j, g), (h2, g2), (j2, g2),
                                   (0, f3), (0, g3)]]
    assert fees == [list(map(F, row)) for row in score['extras']]
    for t in range(4):
        for i, pair in enumerate(losses[t]):
            original = list(map(F, score['losses'][t][i]))
            saving = sum(k*(a-b) for k, a, b in zip((1, 3), original, pair))/4
            assert saving == (F(score['refit'][t][i]) if refined else 0)
            if not (refined and t == 2 and i % 2):
                assert original == pair, (t, i, original, pair)
    totals = [sum(v[d] for t in losses for v in t) for d in B]
    fee = F(6, 8)+sum(map(sum, fees))/40
    bill = fee+(totals[0]+3*totals[1])/4
    if not refined:
        assert bill == F(score['bill'])
    print('refined', refined, 'order losses', *map(float, totals), 'bill', float(bill))
    return dict(losses=losses, extras=fees, fee=fee, totals=totals, bill=bill)


if __name__ == '__main__':
    before, after = rebuild(False), rebuild(True)
    result = dict(first=before, second=after, improvement=before['bill']-after['bill'])
    Path('verified.json').write_text(json.dumps(result, indent=2, default=str)+'\n')
