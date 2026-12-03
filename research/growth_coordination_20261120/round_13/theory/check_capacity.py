"""Exact population risk for every commissioned anchor and every allowed residual."""

from itertools import combinations, product
import numpy as np


WIDTH = 12
OFFSETS = (-1., -.5, .5, 1.)
PAIRS = list(combinations(range(WIDTH), 2))
U, V = (1, 2), (3, 4)
ENTRIES = [(None, 0.)] + [(pair, d) for pair in PAIRS for d in OFFSETS]
EDGE = np.array([0] + [i+1 for i in range(len(PAIRS)) for _ in OFFSETS])
COEF = np.array([d for _, d in ENTRIES])
ALLOWED = (EDGE[:, None] != EDGE[None, :]) | (EDGE[:, None] == 0)
LAWS = {"add": (1., -1.), "replace": (0., -1.), "reverse": (-1., 0.),
        "delete": (0., 0.), "keep": (1., 0.)}


def sigmoid(x):
    return 1/(1+np.exp(-x))


def softplus(x):
    return np.logaddexp(0., x)


def risk(truth, prediction):
    return float(np.mean(-truth*np.log(prediction) - (1-truth)*np.log1p(-prediction)))


def reduced_risks():
    signs = np.array(list(product((-1., 1.), repeat=4)))
    h = .4*signs[:, 0]+.65*signs[:, 1]
    u, v = signs[:, 2:].T
    sizes = np.array([0., .5, 1.])
    index = np.searchsorted(sizes, np.abs(COEF))
    curvature = np.empty((3, 3))
    for i, a in enumerate(sizes):
        for j, b in enumerate(sizes):
            curvature[i, j] = np.mean(softplus(h+a*u+b*v)-softplus(h))
    result = {}
    entropy = {}
    for law, (g, k) in LAWS.items():
        target = sigmoid(h+g*u+k*v)
        entropy[law] = risk(target, target)
        moments = np.zeros(len(PAIRS)+1)
        moments[PAIRS.index(U)+1] = np.mean(target*u)
        moments[PAIRS.index(V)+1] = np.mean(target*v)
        benefit = COEF*moments[EDGE]
        result[law] = (risk(target, sigmoid(h)) + curvature[index[:, None], index[None, :]]
                       - benefit[:, None] - benefit[None, :])
    return result, entropy


def full_cube_check(expected):
    """Independent finite cross-entropy sum, grouped by the two tested product signs."""
    cube = np.array(list(product((-1., 1.), repeat=WIDTH)))
    i, j = np.array(PAIRS).T
    columns = np.column_stack((np.ones(len(cube)), cube[:, i]*cube[:, j]))
    u, v = columns[:, PAIRS.index(U)+1], columns[:, PAIRS.index(V)+1]
    totals = {law: np.zeros(ALLOWED.shape) for law in LAWS}
    for base, anchor in product((-.4, .4), (-1., 1.)):
        keep = cube[:, 0] == anchor
        h = base+.65*anchor
        true = {law: sigmoid(h+g*u[keep]+k*v[keep]) for law, (g, k) in LAWS.items()}
        masks = {sign: (columns[keep] == sign).astype(float) for sign in (-1, 1)}
        for sa, sb in product((-1, 1), repeat=2):
            ma, mb = masks[sa], masks[sb]
            freq = (ma.T @ mb)[EDGE[:, None], EDGE[None, :]]
            logits = h+sa*COEF[:, None]+sb*COEF[None, :]
            all_softplus = freq*softplus(logits)
            for law, p in true.items():
                positives = (ma.T @ (p[:, None]*mb))[EDGE[:, None], EDGE[None, :]]
                totals[law] += all_softplus-positives*logits
    for law, total in totals.items():
        actual = total/(2*len(cube))
        np.testing.assert_allclose(actual[ALLOWED], expected[law][ALLOWED], atol=2e-14, rtol=0.)


def pure_summary(expected, entropy):
    representatives = [0, ENTRIES.index((U, 1.)), ENTRIES.index((U, .5)),
                       ENTRIES.index((U, -.5)), ENTRIES.index((U, -1.)),
                       ENTRIES.index((V, -1.)), ENTRIES.index((V, -.5)),
                       ENTRIES.index((V, .5)), ENTRIES.index((V, 1.)),
                       ENTRIES.index(((0, 1), .5)), ENTRIES.index(((0, 1), 1.))]
    assert int(ALLOWED.sum()) == 265+264*261
    results = {}
    for law, grid in expected.items():
        permitted = np.where(ALLOWED, grid, np.inf)
        least = permitted.min(axis=1)
        excess = least-entropy[law]
        active = np.isclose(permitted, least[:, None], rtol=0., atol=1e-12)
        assert np.min((permitted-least[:, None])[~active]) > .0101
        ecount = int(np.count_nonzero(np.abs(excess) < 1e-12))
        assert ecount == {"add": 2, "replace": 2, "reverse": 2, "delete": 1, "keep": 2}[law]
        # Check risk-minimizing residual identities, including all additive ties.
        gu, gv = LAWS[law]
        for a, (pair, _) in enumerate(ENTRIES):
            true_edges = [(p, d) for p, d in ((U, gu), (V, gv)) if d and p != pair]
            minimizers = [ENTRIES.index(item) for item in true_edges] if true_edges else [0]
            assert list(np.flatnonzero(active[a])) == sorted(minimizers)
        results[law] = excess
        print(f"{law:7s} entropy {entropy[law]:.9f} single {least[0]:.9f} exact anchors {ecount}")
    print("Anchor                           excess per row: add, replace, reverse, delete, keep")
    for i in representatives:
        print(f"{str(ENTRIES[i]):26s}", " ".join(f"{abs(results[law][i]):.9f}" for law in LAWS))
    print("Additive sufficient good-anchor probability",
          1-results["add"][0]/results["add"].max())


def bank_check():
    z = np.array(list(product((-1., 1.), repeat=4)))
    h, u, v = .4*z[:, 0]+.65*z[:, 1], z[:, 2], z[:, 3]
    a = h+u
    profiles = np.array([.5*(sigmoid(a-d)+sigmoid(a+d)) for d in (0., .5, 1.)])
    prior = .5*profiles[0]+.25*(profiles[1]+profiles[2])
    truth = sigmoid(a-v)
    fixed = .05*prior+.95*truth
    assert np.all((fixed-truth)*v >= 0)
    print("Additive A=+U share-floor excess", risk(truth, fixed)-risk(truth, truth))
    for name, target_eta in (("reverse", h-u), ("delete", h)):
        p = sigmoid(target_eta)
        for share in (0., .05):
            m = profiles[2]
            fit = share*prior+(1-share)*m
            deriv = (1-share)*np.mean((fit-p)/(fit*(1-fit))*(profiles-m), axis=1)
            assert min(deriv[:2]) > .015 and abs(deriv[2]) < 1e-14
            print(name, share, f"optimal bank {risk(p, fit):.12f}",
                  "directional derivatives", deriv.round(10).tolist())


def check_alias_and_offset():
    rows = np.array(list(product((-1., 1.), repeat=3)))
    x, y, z = rows.T
    retained = y == z
    total = x*y-x*z
    assert np.all(total[retained] == 0) and np.all(np.abs(total[~retained]) == 2)
    # A positive-weight forecast mixture on two distinct shifts has a smaller
    # logit increment than the supplied +0.8 change of the exogenous offset.
    offsets = np.array([-.4, .4])
    probs = .3*sigmoid(offsets+.65+1) + .7*sigmoid(offsets+.65-1)
    mixture_logits = np.log(probs)-np.log1p(-probs)
    assert 0 < np.diff(mixture_logits).item() < .8


if __name__ == "__main__":
    grids, entropy = reduced_risks()
    full_cube_check(grids)
    pure_summary(grids, entropy)
    bank_check()
    check_alias_and_offset()
    print("Verified all 69,169 legal ordered configurations on all 8,192 input/offset cells per law.")
