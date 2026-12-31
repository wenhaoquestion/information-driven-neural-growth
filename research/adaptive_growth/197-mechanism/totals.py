"""Only average over the public score once. Never refit at evaluation."""
import json
from linked import sys, Path, np, BASE, CODE, PLUS
from sweep import read

PAD = 2.e-7
WEIGHT = np.r_[1, 2*np.ones(49)]/99
KINDS = ('Score', 'Pair', 'Sign')


def load(path):
    return np.genfromtxt(path, delimiter=',', names=True, dtype=None, encoding='utf8')


def cost(r, ask, new):
    p = np.arange(50, 100)[:, None]/100
    P, Q, U, V = (r[k] for k in 'PQUV')
    assert np.all(ask == ask[:, :1]) and set(ask.flat) <= {0, 1}
    assert set(r['table'].flat) <= {-1, 1}
    assert np.max(abs(P.sum(axis=1)-p[:, 0])) < 1.e-12
    assert np.max(abs(Q.sum(axis=1)+p[:, 0]-1)) < 1.e-12
    assert (P+Q > 0).all()
    a, b = CODE.T
    old = ((P+Q)*(a*a+b*b)-2*(U*(a+b)+V*(a-b))).sum(axis=1)
    values = []
    for rate in (0, .5, 1):
        positive = rate*P+(1-rate)*p*(P+Q)
        gain = positive*new['new_pos']+(P+Q-positive)*new['new_neg']
        values.append(6.605+old+.02*ask[:, 0]+gain.sum(axis=1))
    whole = np.array(values) @ WEIGHT
    assert abs(whole[0]+whole[2]-2*whole[1]) < 1.e-13
    assert whole[1]-whole[2] > 2*PAD
    idx = np.flatnonzero(ask[:, 0])
    assert np.array_equal(idx, np.arange(len(idx)))
    return dict(at_0_half_1=whole.tolist(), first_ask_through=int(idx[-1]+50),
                old_twice=4+WEIGHT@old, negative_tables=int((r['table'] < 0).sum())), values[1]


def programs(root):
    saved = load(root/'fixed.csv')
    out, per = {}, {}
    for name in KINDS:
        r = saved[saved['kind'] == name].reshape(50, 12)
        assert np.all(r['score'] == np.arange(50, 100)[:, None])
        assert np.all(r['code'] == np.arange(12))
        assert abs(2*r['design']-r['P']/(r['P']+r['Q'])-r['score']/100).max() < 1.e-13
        if name == 'Sign':
            assert np.all(r['table'] == 2*PLUS-1)
        if name == 'Score':
            assert np.all(r['table'] == 1)
        out[name], per[name] = cost(r, r['ask'], r)
    prior = load(BASE/'program.csv')
    r = prior[prior['class'] == 'Pair'].reshape(50, 12)
    new = load(root/'full.csv').reshape(50, 12)
    assert np.array_equal(r['p'], new['score']) and np.array_equal(r['orbit'], new['code'])
    out['full_design_Pair'], _ = cost(r, r['clue'], new)
    return out, per


def report(root):
    prior = json.loads((BASE/'bills.json').read_text())
    zero = {k: prior['independent'][k] for k in KINDS}
    one = {k: prior['shared'][k] for k in KINDS}
    assert zero['Pair'] == zero['Score']
    fixed, per = programs(root)
    upper = {k: fixed[k]['at_0_half_1'][1]+PAD for k in KINDS}
    for k in KINDS:
        assert upper[k] < zero[k][0]
        assert one[k][0] <= fixed[k]['at_0_half_1'][2]+PAD
    # The archived full-copy encoder uses a different terminal partition.
    # Its billed variant uses the same 2048-grid rule as the robust example.
    wrong = fixed['full_design_Pair']['at_0_half_1']
    assert wrong[1]-PAD > upper['Pair'] and wrong[2]-PAD < fixed['Pair']['at_0_half_1'][2]+PAD

    def compare(path):
        d = read(root/path)
        m = d['sign']
        assert m.min() == m[0, 1]
        lower = dict(Sign=m.min(), Score=d['score'], Pair=d['pair'])
        for k in KINDS:
            assert lower[k] <= upper[k]
        assert (d['per_score'] <= per['Score']+PAD).all()
        assert (d['per_pair'] <= per['Pair']+PAD).all()
        best = WEIGHT@np.maximum(d['per_score']-per['Pair']-PAD, 0)
        other = .75*m.min()+.25*sorted(m.flat)[1]
        assert other > upper['Sign']
        def gap(a, b):
            return [lower[a]-upper[b], upper[a]-lower[b]]
        return dict(bills={k: [lower[k], upper[k]] for k in KINDS},
                    Score_minus_Pair=gap('Score', 'Pair'), Sign_minus_Pair=gap('Sign', 'Pair'),
                    Sign_minus_Score=gap('Sign', 'Score'), nested_Score_minus_Pair_lower=best,
                    winning_scores=int(np.sum(d['per_score'] > per['Pair']+PAD)),
                    Sign_families=m.tolist(), other_contents_lower=other, max_crossings=d['leaves'])
    first = compare('lower.csv')
    final = compare('fine.csv')
    assert first['Sign_minus_Score'][0] < 0 < final['Sign_minus_Score'][0]
    assert final['Score_minus_Pair'][0] > 0 and final['Sign_minus_Pair'][0] > 0
    return dict(robust=final, preliminary=first, fixed=fixed, fixed_margin=PAD,
                optimized_at_zero=zero, optimized_at_one=one)


if __name__ == '__main__':
    print(json.dumps(report(Path(sys.argv[1]) if len(sys.argv)>1 else Path('.')), indent=2))
