"""Deterministic Round 27 fixtures. Run with .venv/bin/python; --native adds the shared API comparison."""
import argparse
from fractions import Fraction as F
from math import comb, prod
import os
from pathlib import Path
import platform
import sys
from time import perf_counter, process_time

for thread_var in ("OPENBLAS_NUM_THREADS", "OMP_NUM_THREADS", "VECLIB_MAXIMUM_THREADS"):
    os.environ[thread_var] = "1"

import mpmath as mp
import numpy as np
import scipy
from scipy.optimize import Bounds, LinearConstraint, brentq, minimize

EPS = np.log1p(.05)
ADVERSE_LIMIT = F(20, 21)
mp.iv.dps = 50


def fraction(x):
    return F.from_float(float(x))


def iv(x):
    return mp.iv.mpf(x.numerator) / x.denominator


def oriented(q, g, rates):
    return tuple(np.where(g >= q, 1-x, x) for x in (q, g, rates))


def emitted(q, g, costs):
    adverse, _, _ = oriented(q, g, g)
    return np.clip(q + np.sign(g-q)*adverse*(-np.expm1(-costs)), np.minimum(q,g), np.maximum(q,g))


def worst(q, p):
    return np.maximum(np.log1p((p-q)/(1-p)), np.log1p((q-p)/p))


def loss(p, r):
    return float(np.sum(-r*np.log(p) - (1-r)*np.log1p(-p)))


def loss_change(new, old, r):
    delta = new-old
    return np.sum(-r*np.log1p(delta/old) - (1-r)*np.log1p(-delta/(1-old)))


def exact_feasible(q, p, k):
    def ratio(bank, pred):
        return min(pred/bank, (1-pred)/(1-bank))
    ratios = sorted(ratio(fraction(a), fraction(b)) for a,b in zip(q,p))
    return prod(ratios[:k]) >= ADVERSE_LIMIT**k


def safe(q, g, p, k):
    p = np.clip(p, np.minimum(q,g), np.maximum(q,g))
    used = np.sort(worst(q, p))[-k:].sum()
    if used > k*EPS:
        p = emitted(q, g, worst(q,p)*(k*EPS/used))
    steps = 0
    while not exact_feasible(q, p, k):
        p = np.nextafter(p, q)
        steps += 1
        assert steps < 20
    return p, steps


def proxies(q, g, k):
    a, b, _ = oriented(q, g, g)
    case = safe(q, g, emitted(q, g, np.minimum(np.log(a/b),EPS)), k)[0]
    def excess(weight):
        return np.sort(worst(q, q+weight*(g-q)))[-k:].sum()-k*EPS
    weight = 1. if excess(1.) <= 0 else brentq(excess, 0., 1., xtol=5e-16)
    common = safe(q, g, q+weight*(g-q), k)[0]
    name = "case" if loss(case,g) <= loss(common,g) else "common"
    return {"case":case, "common":common}, name, weight


def general(q, g, r, k):
    # 2N+1 variables: N costs, threshold tau, N epigraph excesses.
    a,b,z = oriented(q,g,r)
    n = len(q)
    caps = np.log(a/b)
    def value_grad(x):
        w = a*np.exp(-x[:n])
        value = np.sum(-z*np.log(w) - (1-z)*np.log1p(-w))
        grad = np.zeros(2*n+1)
        grad[:n] = (z-w)/(1-w)
        return value, grad
    constraints = np.zeros((n+1, 2*n+1))
    eye = np.eye(n)
    constraints[:n,:n] = eye
    constraints[:n,n] = -1
    constraints[:n,n+1:] = -eye
    constraints[n,n] = k
    constraints[n,n+1:] = 1
    upper = np.r_[np.zeros(n), k*EPS]
    init = np.r_[np.minimum(caps, EPS/2), EPS/2, np.zeros(n)]
    optim = minimize(value_grad, init, jac=True, method="SLSQP",
                     bounds=Bounds(np.zeros(2*n+1), np.r_[caps,k*EPS,np.full(n,k*EPS)]),
                     constraints=LinearConstraint(constraints,-np.inf,upper),
                     options={"maxiter":200,"ftol":8e-14})
    assert optim.success, optim.message
    p0 = emitted(q, g, optim.x[:n])
    p, steps = safe(q, g, p0, k)
    return p, optim.nit, optim.nfev, steps, loss_change(p,p0,r)


def dual_gap(q, g, r, p, k, lam, multipliers):
    # Given any such rational multipliers, weak duality bounds all feasible primal optima.
    assert len(multipliers) == len(q) and all(0<=u<=lam for u in multipliers)
    assert sum(multipliers) <= k*lam and exact_feasible(q,p,k)
    gap = iv(lam*k)*mp.iv.log(iv(1/ADVERSE_LIMIT))
    for qf,gf,rf,pf,u in zip(q,g,r,p,multipliers):
        a,b,z,w = map(fraction, (qf,gf,rf,pf))
        if gf >= qf:
            a,b,z,w = 1-a,1-b,1-z,1-w
        best = max(b,min(a,(z+u)/(1+u)))
        gap += iv(z)*mp.iv.log(iv(best/w)) + iv(1-z)*mp.iv.log(iv((1-best)/(1-w)))
        gap -= iv(u)*mp.iv.log(iv(a/best))
    return 0. if gap.b==0 else max(0.,np.nextafter(float(gap.b),np.inf))


def sign_frequency(proxy, p, r):
    # Independence is an extra illustrative assumption for frequencies only.
    high, low = map(fraction,p[:2])
    old_high,old_low = map(fraction,proxy[:2])
    prob_high,prob_low = map(fraction,r[:2])
    weak = len(p)-1
    prob = F(0)
    cutoffs = []
    for label in (0,1):
        high_ratio = high/old_high if label else (1-high)/(1-old_high)
        winning = []
        for n in range(weak+1):
            ratio = high_ratio*(low/old_low)**n*((1-low)/(1-old_low))**(weak-n)
            assert ratio!=1
            if ratio>1:
                winning.append(n)
                prob += (prob_high if label else 1-prob_high)*comb(weak,n)*prob_low**n*(1-prob_low)**(weak-n)
        assert winning==list(range(winning[-1]+1))
        cutoffs.append(winning[-1])
    assert cutoffs==[29,33]
    return prob


def symmetric(key, q, g, r, k):
    a,b,z = oriented(q,g,r)
    caps = np.log(a/b)
    def m(c, i):
        w = a[i]*np.exp(-c)
        return (w-z[i])/(1-w)
    if np.all(r==g) and key=="A":
        c = np.full(len(q),EPS)
        w = F(1,2)*ADVERSE_LIMIT
        u = [(w-(1-fraction(gi)))/(1-w) for gi in g]
        lam = sum(u)/k
    elif np.all(r==g) and key in ("B","C"):
        t = brentq(lambda t: (len(q)-1)*m(t,1)-(k-1)*m(k*EPS-(k-1)*t,0),
                   0,EPS,xtol=5e-16)
        c = np.full(len(q),t)
        c[0] = k*EPS-(k-1)*t
        lam = fraction(m(c[0],0))
        u = [lam]+[lam*F(k-1,len(q)-1)]*(len(q)-1)
    elif np.all(r==g) and key=="extra":
        c = np.zeros(len(q))
        c[0] = k*EPS
        lam = fraction(m(c[0],0))
        u = [lam,lam]+[F(0)]*(len(q)-2)
    elif key=="extra":
        c = np.zeros(len(q))
        c[1] = k*EPS
        lam = fraction(m(c[1],1))
        u = [lam,lam]+[F(0)]*(len(q)-2)
    else:
        assert key=="C"
        c = np.zeros(len(q))
        lam = F(0)
        u = [lam]*len(q)
    assert all(c<=caps+1e-14) and all(c>=0)
    return safe(q,g,emitted(q,g,c),k)[0], lam, u


def check(key, g, r, k, repeat, native, stable):
    q = np.full(len(g),.5)
    policies, choice, weight = proxies(q,g,k)
    policies["bank"] = q
    native_alloc = None
    print(f"\n{key} N={len(q)} K={k} B={k*EPS:.12f} common weight={weight:.12f} choice={choice}")
    for name, valuation in (("alloc",g),("oracle",r)):
        p_sym, lam, u = symmetric(key,q,g,valuation,k)
        certified = dual_gap(q,g,valuation,p_sym,k,lam,u)
        assert certified < 1e-12
        timings = []
        for _ in range(1 if stable else repeat):
            t_wall, t_cpu = perf_counter(), process_time()
            p_num, nit, nfev, repair_steps, repair_cost = general(q,g,valuation,k)
            timings.append((perf_counter()-t_wall, process_time()-t_cpu))
        gap = dual_gap(q,g,valuation,p_num,k,lam,u)
        error = max(abs(p_sym-p_num))
        assert gap < 1e-10 and error < 2e-7
        wall,cpu = np.median(timings,axis=0)*1e3
        time_report = "" if stable else f" median wall/cpu ms={wall:.3f}/{cpu:.3f}"
        print(f" {name} SLSQP iter/eval={nit}/{nfev}{time_report}"
              f" repair_ulp_steps={repair_steps} repair_cost={repair_cost:+.2e}"
              f" max_p_error={error:.3g} dual_gap<={gap:.3g} symmetry_gap<={certified:.3g}")
        policies[name]=p_sym
        if native:
            result = (native.allocate(q,g,k=k) if name=="alloc" else native.oracle(q,g,r,k=k))
            err = np.max(np.abs(result.a_probabilities-p_sym))
            native_gap = dual_gap(q,g,valuation,result.a_probabilities,k,lam,u)
            cert = result.certificate
            print(f"  native {result.path}: iterations={cert['iterations']} repair_steps={cert['repair_steps']} "
                  f"repair_cost={cert['repair_objective_cost']:+.2e} p_error={err:.3g} independent_gap<={native_gap:.3g} "
                  f"reported_gap<={result.gap_bound:.3g}")
            assert err < 2e-7 and native_gap < 1e-10
            if name=="alloc":
                native_alloc = result.a_probabilities
    if native:
        menu = native.menu(q,g,k=k)
        assert menu.menu_choice == {"case":"casewise","common":"common_subset"}[choice]
        assert max(abs(menu.a_probabilities-policies[choice])) < 1e-13
    policies["raw"] = g
    for name in ("bank","raw","case","common","alloc","oracle"):
        p = policies[name]
        use = np.sort(worst(q,p))[-k:].sum()
        if name!="raw":
            assert exact_feasible(q,p,k)
        print(f" {name:6s} p[0:2]={p[0]:.12f},{p[1]:.12f} "
              f"topK={use:.12f} self={loss(p,g):.12f} truth={loss(p,r):.12f} "
              f"all0={loss(p,q*0):.12f} all1={loss(p,q*0+1):.12f}")
    p, proxy = policies["alloc"], policies[choice]
    gain0, gain1 = np.log1p((proxy-p)/(1-proxy)), np.log1p((p-proxy)/proxy)
    lo,hi = np.minimum(gain0,gain1).sum(),np.maximum(gain0,gain1).sum()
    true_gain = np.sum((1-r)*gain0+r*gain1)
    self_gain = np.sum((1-g)*gain0+g*gain1)
    print(f" proxy-minus-alloc row0(y0,y1)={gain0[0]:+.10f},{gain1[0]:+.10f} "
          f"row1={gain0[1]:+.10f},{gain1[1]:+.10f} "
          f"attainable=[{lo:+.10f},{hi:+.10f}] "
          f"self={self_gain:+.12f} truth={true_gain:+.12f}")
    assert (key=="A" and np.array_equal(proxy,p)) or (key!="A" and self_gain>0 and lo<0<hi)
    assert key not in ("C","extra") or true_gain<0
    if key in ("B","C"):
        print(f" independent-label probability of realized positive gain: {float(sign_frequency(proxy,p,r)):.12f}")
    return p, native_alloc


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--repeat",type=int,default=5)
    parser.add_argument("--native",action="store_true")
    parser.add_argument("--stable",action="store_true",
                        help="Solve once, omitting wall time, CPU time and machine metadata.")
    args = parser.parse_args()
    assert args.repeat>=1
    native = None
    if args.native:
        sys.path.insert(0, str(Path(__file__).resolve().parents[1]/"prototype"))
        import allocator as native
    if not args.stable:
        print("Independent epigraph optimizer. Kernel + emitted feasibility/repair timing per solve.")
        print(platform.machine(),platform.python_version(), "numpy",np.__version__,
              "scipy",scipy.__version__,"mpmath",mp.__version__,"timing repeats",args.repeat)
    g_a = np.where(np.arange(64)%2==0,.749,.751)
    g_b = np.full(64,.525)
    g_b[0] = .88
    check("A",g_a,g_a,6,args.repeat,native,args.stable)
    b = check("B",g_b,g_b,6,args.repeat,native,args.stable)
    c = check("C",g_b,1-g_b,6,args.repeat,native,args.stable)
    assert all(np.array_equal(before,after) for before,after in zip(b,c))
    g = np.r_[.88,.55,np.full(18,.5)]
    r = np.r_[.12,.90,np.full(18,.5)]
    check("extra",g,r,2,args.repeat,native,args.stable)


if __name__=="__main__":
    main()
