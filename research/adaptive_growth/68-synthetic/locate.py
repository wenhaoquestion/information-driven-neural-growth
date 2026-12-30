"""Optional numerical locator. Its proposals require plan.py certification."""
import numpy as np


def brackets(data, unit, horizon):
    _, sizes, nodes, _ = data
    p = np.array([a/(a+b) for a, b, *_ in nodes])
    q = 1-p
    xm, xd, zm, zd, bx, bz = np.array([row[2:] for row in nodes]).T
    rx, rz = 1-9*p*p/16, 1-9*q*q/16

    def bill(kind, ticks):
        c = ticks/unit
        v = np.zeros(sizes[-1])
        for t in reversed(range(horizon)):
            s = slice(sizes[t])
            same = v[s]/16
            win_x, win_z = (1+6*p[s])*v[bx[s]]/16, (1+6*q[s])*v[bz[s]]/16

            def later(prob, match, miss, win, lose):
                h = (8+6*prob)/16
                m, d = h*v[match], (1-h)*v[miss]
                if kind == "Commit":
                    return np.minimum(m+d, 8*same+win+lose+c)
                return (np.minimum(m, 7*same+win+c*h)
                        + np.minimum(d, same+lose+c*(1-h)))

            v = np.minimum(rx[s]+later(p[s], xm[s], xd[s], win_x, win_z),
                           rz[s]+later(q[s], zm[s], zd[s], win_z, win_x))
        return v[0]+0.5

    cuts = {}
    for kind in ("Commit", "Select"):
        memo = {0: bill(kind, 0)}
        for name, target in [("One", 30.545112331734), ("Live", 30.479394253354)]:
            low, high = 0, 64*unit
            if memo[0] >= target:
                raise ArithmeticError("certify free-price exclusion before proceeding")
            while high-low > 1:
                j = (low+high)//2
                if j not in memo:
                    memo[j] = bill(kind, j)
                if memo[j] < target:
                    low = j
                else:
                    high = j
            cuts[f"{kind}/{name}"] = [low, high]
    return cuts
