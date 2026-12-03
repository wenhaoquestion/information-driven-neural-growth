"""Population and finite fixed-design component gains under the registered phase laws."""

from collections import defaultdict
from decimal import Decimal as D, getcontext
from itertools import product

import numpy as np


getcontext().prec = 45
N = 64
INDEX = dict(U=0, V=1, J=2, W=3)
# Capital/lowercase denote unit/half coefficients on the same signed edge.
CASES = (("UV","U","UV"), ("V","UV","V"), ("UV","UV","V"),
         ("UV","UV","Vj"), ("V","UV","Vj"), ("V","UV","VJ"),
         ("V","UV","uV"), ("UV","UV","uV"), ("UV","Uv","UV"),
         ("U","Uv","UV"), ("V","U","V"), ("UV","U","V"), ("U","U","V"),
         ("V","Vj","Vw"), ("UV","Uj","Uv"))
DEMO = {("V","UV","Vj"), ("V","UV","uV"), ("UV","Uv","UV"), ("V","Vj","Vw"),
        ("V","U","V"), ("UV","Uj","Uv"), ("UV","UV","Vj")}


def coefficient(term):
    return 1. if term.isupper() else .5


def cut_and_changes(old, new):
    cut = "".join(term for term in old if term in new)
    minus = "".join(term for term in old if term not in cut)
    plus = "".join(term for term in new if term not in cut)
    assert len(minus) <= 1 and len(plus) <= 1
    return cut, minus, plus


def direct_cube(truth, old, cut, new):
    cube = np.array(list(product((-1,1), repeat=12)))
    h = np.array([b+.65*cube[:,0] for b in (-.4,.4)])
    words = (cube[:,1]*cube[:,2], -cube[:,3]*cube[:,4], cube[:,5]*cube[:,6], cube[:,7]*cube[:,8])
    def eta(state):
        return h+sum(coefficient(term)*words[INDEX[term.upper()]] for term in state)
    p = 1/(1+np.exp(-eta(truth)))
    def loss(state):
        x = eta(state)
        return N*(np.logaddexp(0., x)-p*x).mean()
    s, k, t = map(loss, (old,cut,new))
    return np.array([s-k,k-t,s-t])


def balanced_rows(truth, old, new):
    # Full factorial baseline, warm main sign and four independent edge signs.
    # For joint probabilities we condition on this design instead of sampling it.
    cut, minus, plus = cut_and_changes(old, new)
    do = D(str(coefficient(minus))) if minus else D(0)
    dn = D(str(coefficient(plus))) if plus else D(0)
    const_drop = const_add = D(0)
    rows = []
    def psi(v):
        return (1+v.exp()).ln()
    for l, h0, *signs in product((-1,1), repeat=6):
        h = D(".4")*l+D(".65")*h0
        def eta(state):
            return h+sum(D(str(coefficient(t)))*signs[INDEX[t.upper()]] for t in state)
        xold = signs[INDEX[minus.upper()]] if minus else 0
        xnew = signs[INDEX[plus.upper()]] if plus else 0
        p = 1/(1+(-eta(truth)).exp())
        const_drop += psi(eta(old))-psi(eta(cut))
        const_add += psi(eta(cut))-psi(eta(new))
        rows.append((xold,xnew,p))
    return rows, const_drop, const_add, do, dn


def finite_design(rows, const_drop, const_add, do, dn):
    state = {(0,0):D(1)}
    for xo, xn, p in rows:
        reached = defaultdict(D)
        for (so,sn), mass in state.items():
            reached[so,sn] += mass*(1-p)
            reached[so+xo,sn+xn] += mass*p
        state = reached
    p10 = p20 = full = fallback = D(0)
    tau10, tau20 = D(10).ln(), D(20).ln()
    distance = D("Infinity")
    direct_means = np.zeros(3)
    for (so,sn), mass in state.items():
        drop = const_drop-do*so
        add = const_add+dn*sn
        joint = drop+add
        distance = min(distance, abs(joint-tau10), abs(joint-tau20), abs(add-tau10), abs(drop-tau20))
        p10 += mass*(joint>=tau10)
        p20 += mass*(joint>=tau20)
        if joint>=tau20 and add>=tau10:
            full += mass
        elif drop>=tau20:
            fallback += mass
        direct_means += float(mass)*np.array([float(drop),float(add),float(joint)])
    assert abs(sum(state.values())-1) < D("1e-40") and distance > D("1e-9")
    return np.array([float(x) for x in (p10,p20,full,fallback)]),direct_means


def size_change_check():
    maximum = 2*np.log(np.cosh(.25))
    assert 85*maximum < np.log(200) < 86*maximum
    for sign in (-1,1):
        mid = np.linspace(-16., 16., 513)
        zero, unit = mid-sign/2, mid+sign/2
        for y in (0,1):
            def ll(x):
                return y*x-np.logaddexp(0.,x)
            joint_down = ll(mid)-ll(unit)
            incr_down = ll(mid)-ll(zero)
            p = 1/(1+np.exp(-mid))
            curvature = np.log1p(2*(np.cosh(.5)-1)*p*(1-p))
            np.testing.assert_allclose(joint_down+incr_down, curvature, atol=6e-15, rtol=0.)
            assert abs(curvature.max()-maximum) < 3e-16
            joint_up = ll(unit)-ll(mid)
            incr_up = ll(unit)-ll(zero)
            assert np.all(incr_up >= 2*joint_up-1e-14)
    print(f"Same-pair half step: maximum increment + joint over 64 rows {64*maximum:.12f}")


def main():
    size_change_check()
    print("Expected nats over 64 fresh rows: deletion, incremental addition, full change")
    conditional = []
    for law, old, new in CASES:
        cut, minus, plus = cut_and_changes(old,new)
        gain = direct_cube(law,old,cut,new)
        rows, cd, ca, do, dn = balanced_rows(law,old,new)
        gd = cd-do*sum(x*p for x,_,p in rows)
        ga = ca+dn*sum(x*p for _,x,p in rows)
        np.testing.assert_allclose(gain, [float(gd),float(ga),float(gd+ga)], atol=8e-14, rtol=0.)
        print(f"{law:2} {old:2} {cut or '0':2} {new:2}  "+" ".join(f"{g:+.6f}" for g in gain))
        if (law,old,new) in DEMO:
            assert minus and plus
            probs, checked = finite_design(rows,cd,ca,do,dn)
            np.testing.assert_allclose(checked, gain, atol=8e-14, rtol=0.)
            p10,p20,full,fallback = probs
            values = (p10*gain[2],p20*gain[2],full*gain[2]+fallback*gain[0],full*gain[2])
            conditional.append((law,old,new,probs,values))
    print("Conditional probabilities (joint10, joint20, full, fallback); next-block gains "
          "(standard, stricter, separate, no fallback)")
    for law,old,new,probs,values in conditional:
        print(f"{law:2} {old:2}->{new:2}  "+" ".join(f"{p:.7f}" for p in probs)
              +" | "+" ".join(f"{v:+.6f}" for v in values))


if __name__ == "__main__":
    main()
