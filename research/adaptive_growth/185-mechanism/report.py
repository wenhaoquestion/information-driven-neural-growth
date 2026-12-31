"""Recompute episode totals and contrasts from the two ledgers."""
import sys
import json
from pathlib import Path
import numpy as np
from circuit import CODE, PLUS, C
from sweep import read
from control import control, ROUND


def program(path):
    data = np.genfromtxt(path, delimiter=',', names=True, dtype=None, encoding='utf-8')
    assert data.shape == (1800,)
    result = {}
    for name in ('Score', 'Sign', 'Pair'):
        rows = data[data['class'] == name].reshape(50, 12)
        assert (rows['orbit'] == np.arange(12)).all()
        assert (rows['p'] == np.arange(50, 100)[:, None]).all()
        ask = rows['clue'][:, 0]
        assert (rows['clue'] == ask[:, None]).all() and set(ask) <= {0, 1}
        P, Q, U, V = (rows[key] for key in 'PQUV')
        w = P+Q
        assert (w > 0).all() and abs(w.sum(axis=1)-1).max() < 1.e-12
        assert abs(P.sum(axis=1)-np.arange(50, 100)/100).max() < 1.e-12
        a, b = CODE.T
        old = (w*(a*a+b*b)-2*(U*(a+b)+V*(a-b))).sum(axis=1)
        table = rows['table']
        assert set(table.ravel()) <= {-1, 1}
        if name == 'Sign':
            assert (table == 2*PLUS-1).all()
        if name == 'Score':
            assert (table == 1).all()
        t = np.where(table > 0, P, Q)/w
        new = (w*C.upper(C.pair[1])(t)).sum(axis=1)
        # Actual encoders may always use the exact pointwise minimum.
        lower = (w*C.interp(C.base+4*C.sides[:, 8])(t)).sum(axis=1)
        assert (lower <= new).all()
        weight = np.r_[1, 2*np.ones(49)]/99
        upper = 6.605+old+new+.02*ask+ROUND
        result[name] = dict(upper=upper, old=old, new=new, ask=ask,
                            table=table, posterior=P/w, mean=weight@upper,
                            low=weight@(upper-new+lower)-2*ROUND)
    return result


def report(root):
    info = read(root/'dual.csv')
    fit = program(root/'program.csv')
    matrix = info['sign']
    shared = {'Score': [info['score'], fit['Score']['mean']],
              'Pair': [info['pair'], fit['Pair']['mean']],
              'Sign': [matrix.min(), fit['Sign']['mean']]}
    assert (info['per_pair'] <= fit['Pair']['upper']).all()
    assert (info['per_score'] <= fit['Score']['upper']).all()
    ctl, hi, same, gap = control()
    independent = dict(Sign=[ctl.min(), hi], Score=same, Pair=same)

    def complete(law, m):
        score, sign, pair = (law[k] for k in ['Score', 'Sign', 'Pair'])
        for l, h in law.values():
            assert l <= h
        assert m[0, 1] == sign[0] and sorted(m.flat)[1] > sign[1]
        law.update(Score_minus_Sign=[score[0]-sign[1], score[1]-sign[0]],
                   Sign_minus_Pair=[max(0., sign[0]-pair[1]), sign[1]-pair[0]],
                   Sign_family_lower=m.tolist())

    complete(shared, matrix)
    complete(independent, ctl)
    assert shared['Score_minus_Sign'][0] > 0 and independent['Score_minus_Sign'][1] < 0
    fitted = {}
    for k, v in fit.items():
        idx = np.flatnonzero(v['ask'])
        assert np.array_equal(idx, np.arange(len(idx)))
        fitted[k] = dict(bill=[v['low'], v['mean']], last_ask=int(idx[-1]+50),
                         negative_tables=int(np.sum(v['table'] < 0)))
    return dict(shared=shared, independent=independent, shared_programs=fitted,
                control_maximum_spread=gap, max_boundary_leaves=info['leaves'])


if __name__ == '__main__':
    print(json.dumps(report(Path(sys.argv[1]) if len(sys.argv) > 1 else Path('.')), indent=2))
