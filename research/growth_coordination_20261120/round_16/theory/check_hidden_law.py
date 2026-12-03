"""How much can released labels distinguish shared and disjoint growth laws?"""

from itertools import combinations, product

import numpy as np


def sigmoid(x):
    return 1/(1+np.exp(-x))


def entropy(p):
    return -p*np.log(p)-(1-p)*np.log1p(-p)


def risk(logit, truth):
    return np.mean(np.logaddexp(0., logit)-truth*logit)


def laws():
    # The five signed coordinates are mutually independent, even though the
    # two proposed triples share C and the first contains both coordinates of U.
    signs = np.array(list(product((-1, 1), repeat=5)))
    e, main, u, shared, outside = signs.T
    cube = np.array(list(product((-1, 1), repeat=12)))
    s = np.column_stack((cube[:,0], cube[:,1]*cube[:,2],
                         -cube[:,1]*cube[:,2]*cube[:,3], -cube[:,3]*cube[:,4]*cube[:,5]))
    assert np.unique(s, axis=0, return_counts=True)[1].tolist()==[256]*16
    anchor = .4*e+.65*main+u
    p, q = sigmoid(anchor+shared), sigmoid(anchor+outside)
    np.testing.assert_allclose(entropy(p).mean(), entropy(q).mean(), atol=1e-15)
    return anchor, shared, outside, p, q


def comparison():
    anchor, shared, outside, p, q = laws()
    h = np.mean(entropy(p))
    blind = 64*(entropy((p+q)/2).mean()-h)
    rows = {}
    for name, col in (("shared", shared), ("outside", outside)):
        for coef in (-1., -.5, 0., .5, 1.):
            rows[name,coef] = np.array([64*(risk(anchor+coef*col, z)-h) for z in (p,q)])
    print("Blind-block Bayes cost and regrets for legal single residuals")
    print("  unrestricted posterior forecast", blind)
    for c in (0., .5, 1.):
        print("  shared", c, "regret shared / disjoint", rows["shared",c],
              "prior average", rows["shared",c].mean())
    best = min(v.mean() for v in rows.values())
    assert abs(best-rows["shared",.5].mean()) < 1e-12
    np.testing.assert_allclose(rows["shared",.5], rows["outside",.5][::-1])
    base = rows["shared",0.][0]
    assert 0 < blind < best < base
    # Check the minimax reasoning against all 880 signed triple actions.
    cube = np.array(list(product((-1,1),repeat=12)))
    z = np.tile(cube,(2,1))
    x = np.repeat((-.4,.4),len(cube))+.65*z[:,0]+z[:,1]*z[:,2]
    child = (1,2,3)
    stranger = (3,4,5)
    pp = sigmoid(x-z[:,child].prod(axis=1))
    qq = sigmoid(x-z[:,stranger].prod(axis=1))
    blind_target = (pp+qq)/2
    winners, parent_floor = [], base
    for tri in combinations(range(12),3):
        w = z[:,tri].prod(axis=1)
        for b in (-1.,-.5,.5,1.):
            avg = 64*(risk(x+b*w,blind_target)-h)
            assert avg >= best-1e-11
            if abs(avg-best)<1e-11:
                winners.append((tri,b))
            if 1 in tri and 2 in tri:
                parent_floor = min(parent_floor,64*(risk(x+b*w,qq)-h))
    assert winners==[(child,-.5),(stranger,-.5)]
    assert abs(parent_floor-base)<1e-11
    print("  minimax over flat randomized, over served-only", best, base)
    print("  first two blind issues, unrestricted / flat / served-only minimax",
          2*np.array([blind,best,base]))
    # Prior probability at which an available shared half/full term first
    # beats empty/the half term in mean log loss before any changed receipt.
    ev = lambda b, c: rows["shared",c]-rows["shared",b]
    for c1,c2 in ((0.,.5),(.5,1.)):
        g = ev(c1,c2)
        print("  optimal shared",c1,"to",c2,"at prior",g[1]/(g[1]-g[0]))


def posterior_losses(z, p, q):
    # The conditional Bayes regret J(pi) is even in z, concave in pi, and
    # largest at pi=1/2. Work with the smaller posterior weight.
    prob = sigmoid(-z)
    out = np.zeros(len(prob))
    for x,y in zip(p,q):
        if x==y:
            continue
        mix = prob*x+(1-prob)*y
        out += entropy(mix)-prob*entropy(x)-(1-prob)*entropy(y)
    return prob, 64*out/len(p)


def posterior_after_release(grid=2048):
    _, _, _, p,q = laws()
    g = np.r_[np.log(p/q),np.log((1-p)/(1-q))]
    mass = np.r_[p,1-p]/len(p)  # distribution of evidence under shared truth
    integer = np.rint(grid*g).astype(int)
    delta = np.max(abs(integer/grid-g))+1e-14
    bins = {v:mass[integer==v].sum() for v in np.unique(integer)}
    low,high = min(bins), max(bins)
    state = np.ones(1)
    # For a risk invariant under exchanging the worlds, the prior mixture
    # and shared-only law of the accumulated evidence give identical means.
    for n in range(1,129):
        new = np.zeros(len(state)+high-low)
        for pos, prob in bins.items():
            start = pos-low
            new[start:start+len(state)] += prob*state
        state = new
        if n not in (1,64,128):
            continue
        assert abs(state.sum()-1) < 1e-12
        center = abs((np.arange(len(state))+low*n)/grid)
        nearest = np.maximum(0.,center-n*delta)
        furthest = center+n*delta
        upper = posterior_losses(nearest,p,q)
        lower = posterior_losses(furthest,p,q)
        result = [(max(0.,state@lo-1e-9),state@hi+1e-9) for lo,hi in zip(lower,upper)]
        print(f"  {n} eligible rows, wrong named world and next-block Bayes excess:", result)
        if n==1:
            exact = posterior_losses(abs(g),p,q)
            assert all(lo <= mass@a <= hi for a,(lo,hi) in zip(exact,result))
        if n>=64:
            assert result[1][1] < .25
    affinity = np.mean(np.sqrt(p*q)+np.sqrt((1-p)*(1-q)))
    print("  independent affinity bound on wrong-world probability at 64 rows",
          .5*affinity**64)


if __name__ == "__main__":
    comparison()
    posterior_after_release()
