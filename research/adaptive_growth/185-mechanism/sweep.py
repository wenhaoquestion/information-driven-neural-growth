"""Shared signs. Joint lower comparison for Score, Sign and Pair."""
from pathlib import Path
import sys
import csv
import numpy as np
from bound import anchor, dual, CODE

# Safety allowance per whole dual bill after the inherited knot margins.
MARGIN = 1e-6


def run(folder, coarse=512, n=4096):
    root = Path(folder)
    with (root/'dual.csv').open('w') as out:
        writer = csv.writer(out, lineterminator='\n')
        names = ['plus', 'minus', 'small', 'missing', 'pair']
        writer.writerow(['p', 'ask', 'coarse', 'fine', 'leaves', 'price']+
                        [f'{name}_{i}' for name in names for i in range(12)])
        for i in range(50, 100):
            # All schedules are legal. Use a less expensive proof for
            # the disfavored clue branch, except near the boundary.
            for ask in (0, 1):
                p = i/100
                ref, s = anchor(root/'cells.so', p, ask)
                k, size = (coarse, n) if ask == int(i <= 85) or 83 <= i <= 87 else (128, 1024)
                value, pen, calls = dual(root/'price.so', p, ask, ref, s, size, k)
                price = value[0]-6.605-.02*ask+pen[:, 0].sum()
                writer.writerow([i, ask, k, size, calls, format(price, '.17g')]+
                                [format(x, '.17g') for x in pen.T.ravel()])
            if i % 10 == 0:
                out.flush()
                print('completed score', i, flush=True)


def read(path):
    x = np.loadtxt(path, delimiter=',', skiprows=1).reshape(50, 2, 66)
    assert np.all(x[:, :, 0] == np.arange(50, 100)[:, None])
    assert np.all(x[:, :, 1] == np.arange(2))
    price = 6.605+.02*x[:, :, 1]+x[:, :, 5]-MARGIN
    pen = x[:, :, 6:].reshape(50, 2, 5, 12)
    pos = pen[:, :, :, CODE[:, 1] > 0].sum(axis=3)
    neg = pen[:, :, :, CODE[:, 1] < 0].sum(axis=3)
    both = price[:, :, None]-pos-neg
    pair = both[:, :, 4].min(axis=1)
    score = both[:, :, :4].min(axis=(1, 2))
    by_sign = (price[:, :, None, None]-pos[:, :, :4, None]-neg[:, :, None, :4]).min(axis=1)
    # When reflecting the world, swap the sign selector inputs and
    # also swap T+ and T- in the output categories.
    flip = [1, 0, 2, 3]
    reflected = by_sign[1:, flip, :][:, :, flip].transpose(0, 2, 1)
    all_sign = np.concatenate([reflected[::-1], by_sign])
    weighted = lambda a: (2*a.sum()-a[0])/99
    return dict(score=weighted(score), pair=weighted(pair), sign=all_sign.mean(axis=0),
                best_clue=np.argmin(both[:, :, :4].min(axis=2), axis=1),
                per_score=score, per_pair=pair,
                winning=both.min(axis=1).argmin(axis=1), leaves=int(x[:, :, 4].max()))


if __name__ == '__main__':
    run(*sys.argv[1:])
    info = read(Path(sys.argv[1])/'dual.csv')
    for k in ('score', 'pair', 'sign', 'best_clue', 'leaves'):
        print(k, info[k])
