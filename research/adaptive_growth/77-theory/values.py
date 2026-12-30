"""Closed-form values on each retention interval. All entries are rational."""
import csv
from fractions import Fraction as F

# |E[C | votes at the fair mix]| and mass, by number of shared-device probes
SINGLE, DOUBLE = F(3, 4), F(24, 25)
LAW = [
    [(F(0), F(1))],
    [(F(0), F(1, 2)), (SINGLE, F(1, 2))],
    [(F(0), F(39, 128)), (SINGLE, F(1, 2)), (DOUBLE, F(25, 128))],
]
COST = {"late": F(5, 2), "optional": F(2)}
MODES = ("late", "one", "mandatory", "optional")
SCALE = 10**12


def threshold(m, mode):
    """Bracket the root of 9(1-r*m)^2 = switching price on [0,1]."""
    i, j = 0, SCALE
    while j-i > 1:
        k = (i+j)//2
        if 9*(1-m*F(k, SCALE))**2 > COST[mode]:
            i = k
        else:
            j = k
    return F(i, SCALE), F(j, SCALE)


def both(mode, r, m):
    if mode in COST:
        return 9*(1-r*m)**2 > COST[mode]
    return mode == "mandatory"


def coefficients(k, mode, r):
    # At r>0, value = c0+c1*r+c2*r^2. Subtract
    # (1-r)*(2q-1)^2*(d0+d1*r) for the risk of the displayed policy.
    c0, c1, c2 = F(36), F(0), F(0)
    d0, d1 = F(0), F(0)
    for m, mass in LAW[k]:
        if both(mode, r, m):
            c0 -= mass*F(31, 2)
            c2 -= mass*18*m*m
            d1 += mass*36*m*m
        else:
            c0 -= mass*(9-(F(1, 2) if mode == "optional" else 0))
            c1 -= mass*18*m
            c2 -= mass*9*m*m
            d0 += mass*18*m
            d1 += mass*18*m*m
    return c0, c1, c2, d0, d1


def switches():
    return sorted((*threshold(m, mode), mode, m) for mode in COST for m in (SINGLE, DOUBLE))


def decimal(x):
    i = int(x*SCALE)
    assert F(i, SCALE) == x
    return f"{i//SCALE}.{i%SCALE:012d}"


if __name__ == "__main__":
    cuts = switches()
    with open("switches.csv", "w", newline="") as f:
        out = csv.writer(f, lineterminator="\n")
        out.writerow(("index", "timing", "magnitude", "lower", "upper"))
        for i, (a, b, mode, m) in enumerate(cuts, 1):
            out.writerow((i, mode, m, decimal(a), decimal(b)))
    with open("profiles.csv", "w", newline="") as f:
        out = csv.writer(f, lineterminator="\n")
        out.writerow(("phase", "probes", "menu", "c0", "c1", "c2", "d0", "d1"))
        samples = [cuts[0][0]/2]+[cut[1] for cut in cuts]
        for phase, r in enumerate(samples):
            for k in range(3):
                assert sum(mass for _, mass in LAW[k]) == 1
                for mode in MODES:
                    out.writerow((phase, k, mode, *coefficients(k, mode, r)))
