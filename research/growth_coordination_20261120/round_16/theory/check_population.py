"""All commissioned pair anchors and every legal residual against five full-cube laws."""
import importlib.util
from itertools import combinations, product
from pathlib import Path

import numpy as np


WIDTH = 12
COEFS = (-1., -.5, .5, 1.)
PAIRS = tuple(sum(1 << i for i in ix) for ix in combinations(range(WIDTH), 2))
TRIPLES = tuple(sum(1 << i for i in ix) for ix in combinations(range(WIDTH), 3))
WORDS = (0, *PAIRS, *TRIPLES)
WORD_ID = {w: i for i, w in enumerate(WORDS)}
ENTRIES = ((0, 0.), *((w, a) for w in WORDS[1:] for a in COEFS))
ENTRY_ID = {term: i for i, term in enumerate(ENTRIES)}
M, U = 1, 2|4
LAWS = {"shared": 2|4|8, "one": 2|8|16, "disjoint": 8|16|32, "lower": 8|16, "stable": 0}
PAIR_END = 1+len(PAIRS)*len(COEFS)
W = np.array([w for w, a in ENTRIES])
B = np.array([b for w, b in ENTRIES])
A = B[:PAIR_END]
PHYS = np.array([WORD_ID[w] for w in W])
LEGAL = (W[:PAIR_END, None] != W) | (W[:PAIR_END, None] == 0)
PAIR_IDS = np.arange(PAIR_END)
FLAT_IDS = np.r_[0, np.arange(PAIR_END,len(B))]
GEN_IDS = {p: np.r_[0, np.flatnonzero(((W&p)==p) & (np.arange(len(W))>=PAIR_END))]
           for p in PAIRS}


def sigmoid(z):
    return 1/(1+np.exp(-z))


def reduced(vword):
    l, m, u, v = np.array(list(product((-1.,1.),repeat=4))).T
    h = .4*l+.65*m
    target = h+u-(v if vword else 0.)
    p = sigmoid(target)
    entropy = np.mean(np.logaddexp(0.,target)-p*target)
    base = np.mean(np.logaddexp(0.,h)-p*h)
    moments = {M:np.mean(p*m), U:np.mean(p*u)}
    if vword:
        moments[vword] = np.mean(p*v)
        moments[M^U^vword] = np.mean(p*m*u*v)
    mu = np.array([moments.get(w,0.) for w in W])
    sizes = [0., .5, 1.]
    curvature = np.array([[np.mean(np.logaddexp(0.,h+x*u+y*v)-np.logaddexp(0.,h))
                           for y in sizes] for x in sizes])
    i = (2*np.abs(B)).astype(int)
    risk = base + curvature[i[:PAIR_END,None],i] - (A*mu[:PAIR_END])[:,None] - B*mu
    return risk, entropy, moments, curvature


def full_cube():
    # Cross-tabulate literal feature and outcome sums on all 2*2^12 rows.
    # Binary matrix products compute cell totals without using span/alias rules.
    z = np.array(list(product((-1.,1.),repeat=WIDTH)))
    cols = np.ones((len(z),len(WORDS)))
    for j,w in enumerate(WORDS[1:],1):
        cols[:,j] = z[:,[i for i in range(WIDTH) if w & (1<<i)]].prod(axis=1)
    grids = {law:np.zeros(LEGAL.shape) for law in LAWS}
    entropies = dict.fromkeys(LAWS,0.)
    for m,l in product((-1.,1.),repeat=2):
        rows = cols[z[:,0]==m]
        h = .65*m+.4*l
        pos = (rows>0).astype(float)
        apos = pos[:,:1+len(PAIRS)]
        def counts(weights):
            ax = weights @ apos
            bx = weights @ pos
            joint = (weights[:,None]*apos).T @ pos
            return ((joint,ax[:,None]-joint),(bx-joint,weights.sum()-ax[:,None]-bx+joint))
        cell = counts(np.ones(len(rows)))
        yes = {}
        for law,vword in LAWS.items():
            truth = h+rows[:,WORD_ID[U]]-(rows[:,WORD_ID[vword]] if vword else 0.)
            p = sigmoid(truth)
            yes[law] = counts(p)
            entropies[law] += np.sum(np.logaddexp(0.,truth)-p*truth)
        for i,s in enumerate((1,-1)):
            for j,t in enumerate((1,-1)):
                eta = h+s*A[:,None]+t*B
                n = cell[i][j][PHYS[:PAIR_END,None],PHYS]
                normalizer = n*np.logaddexp(0.,eta)
                for law in LAWS:
                    positives = yes[law][i][j][PHYS[:PAIR_END,None],PHYS]
                    grids[law] += normalizer-positives*eta
    total = 2*len(z)
    return {law:r/total for law,r in grids.items()}, {law:h/total for law,h in entropies.items()}


def check_library(risk, entropy, ids, targets, vword):
    # Every anchor at once. Verify all minimizing residuals, including ties.
    vals = risk[:,ids]
    ok = LEGAL[:,ids]
    best = np.where(ok,vals,np.inf).min(axis=1)
    true_res = np.isin(ids,targets)[None,:] & ok
    expect = true_res | ((ids==0)[None,:] & ~true_res.any(axis=1)[:,None])
    np.testing.assert_array_equal(ok & (np.abs(vals-best[:,None])<1e-12),expect)
    exact = np.zeros(len(A),dtype=bool)
    # Orthogonal true coefficients must be present exactly, in either slot.
    for ix,(aword,a) in enumerate(ENTRIES[:PAIR_END]):
        left = {(U,1.)}
        if vword:
            left.add((vword,-1.))
        if aword:
            if (aword,a) not in left:
                continue
            left.remove((aword,a))
        if len(left)<=1:
            residual = ENTRY_ID[next(iter(left), (0,0.))]
            exact[ix] = LEGAL[ix,residual] and residual in ids
    np.testing.assert_array_equal(best<entropy+1e-12, exact)
    return best


def native_cross_check(native, vword, risk, entropy):
    # The prototype independently uses its Walsh transform on the issued logit
    # losses. Compare all allowed residuals under a range of commissioned states.
    u_id = ENTRY_ID[(U, 1.)]
    v_id = ENTRY_ID[(vword,-1.)] if vword else 0
    anchors = [0, u_id, ENTRY_ID[(U,.5)], ENTRY_ID[(U,-1.)], ENTRY_ID[(1|2,-.5)],
               ENTRY_ID[(1|8,1.)], ENTRY_ID[(8|16,-1.)]]
    error = 0.
    for i in anchors:
        native_risk, exact, bayes, _, _ = native.evaluate_cube(0,u_id,v_id,i)
        ok = LEGAL[i]
        error = max(error, np.max(np.abs(risk[i,ok]-native_risk[ok])))
        np.testing.assert_array_equal(exact[ok],np.abs(risk[i,ok]-entropy)<1e-12)
        assert abs(bayes-entropy)<2e-14
        named_ids = native.family("named",i,i or u_id,v_id,0)
        want = np.flatnonzero(((W==vword) & LEGAL[i]) | (W==0))
        np.testing.assert_array_equal(named_ids, want)
    assert error < 2e-13
    return error


def main():
    native_src = Path(__file__).resolve().parents[1]/"prototype"/"population.py"
    spec = importlib.util.spec_from_file_location("round16_population", native_src)
    native = importlib.util.module_from_spec(spec)
    spec.loader.exec_module(native)
    assert tuple((sum(1<<i for i in term),b) for term,b in native.ENTRIES)==ENTRIES
    direct, entropies = full_cube()
    main_anchor = ENTRY_ID[(U,1.)]
    nstates = int(LEGAL.sum())
    assert nstates == 302369 and int(LEGAL[:,:PAIR_END].sum()) == 69169
    for law,vword in LAWS.items():
        risk,entropy,moments,cost = reduced(vword)
        err = np.max(np.abs(direct[law][LEGAL]-risk[LEGAL]))
        assert err < 2e-13 and abs(entropy-entropies[law])<2e-14
        targets = [main_anchor]+([ENTRY_ID[(vword,-1.)]] if vword else [])
        def best(ids):
            return check_library(risk,entropy,ids,targets,vword)
        base, flat, pair = (best(np.array([0])), best(FLAT_IDS), best(PAIR_IDS))
        named = best(np.flatnonzero((W==0) | (W==vword)))
        generated = {w:best(ids) for w,ids in GEN_IDS.items()}
        served, shifted = base.copy(), base.copy()
        for i,(w,_) in enumerate(ENTRIES[1:PAIR_END],1):
            rotated = ((w<<1)&((1<<WIDTH)-1)) | (w>>(WIDTH-1))
            served[i], shifted[i] = generated[w][i],generated[rotated][i]
        native_err = native_cross_check(native,vword,risk,entropy)
        print(law,"entropy",f"{entropy:.12f}","full-cube max residual",f"{err:.3g}",
              "native max residual",f"{native_err:.3g}")
        print("  nonzero target moments", {w:round(float(x),12) for w,x in moments.items()})
        print("  exact anchor counts (empty resid, served, shifted canonical, flat, pair, named)",
              [int(np.count_nonzero(x<entropy+1e-12)) for x in (base,served,shifted,flat,pair,named)])
        print("  +U excess, same class order", [round(float(x[main_anchor]-entropy),12)
                                                  for x in (base,served,shifted,flat,pair,named)])
        if law == "shared":
            print("  curvature table",cost.round(12).tolist())
            for w,d in [(0,0.),(U,1.),(U,.5),(U,-.5),(U,-1.),(8|16,.5),(8|16,1.),
                        (M^U^vword,.5),(M^U^vword,-.5),(M^U^vword,1.),(M^U^vword,-1.)]:
                i = ENTRY_ID[w,d]
                print("  anchor",w,d,"empty / named excess", *(f"{r[i]-entropy:.12f}" for r in (base,named)))
    print(f"Verified {nstates:,} legal states per law (5 laws), all 66 possible generator pairs.")


if __name__ == "__main__":
    main()
