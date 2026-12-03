"""Finite marginal-calibration witness, roster sizes, and a forcing path under the stationary law."""

from fractions import Fraction
from itertools import product
from math import ceil, comb, exp, log, log1p, sqrt

from check_selection import BOTH, U, roster


def history_bound():
    p = 66
    roster_sizes = [1+4*p, 1+4*p+4*(p-1), 1+2+2*(3+4*(p-2))]
    assert [len(roster(s)[0]) for s in ((),(U,),BOTH)] == roster_sizes
    vertices = [1,4*p,16*comb(p,2)]
    edges = sum(n*(m-1) for n,m in zip(vertices,roster_sizes))//2
    assert sum(vertices)==34585 and edges==8992500
    print(f"Neighborhood sizes including unchanged {roster_sizes}; graph has {edges:,} undirected edges.")
    for named,m in (("one fixed starting term",roster_sizes[1]-1),("adaptive state",edges)):
        print(f"256 independent conditional labels, 95% simultaneous bound ({named}): "
              f"{sqrt(2*log(2*m/.05)/256):.6f} nat/row")


def dependence():
    # Empty-to-unit constant positive shift and p=.5, legal at a mutable-two issue.
    d = 1.
    cutoff=next(k for k in range(65) if k*d-64*(log1p(exp(d))-log(2))>=log(10))
    assert cutoff==42
    law={30:Fraction(1,2),31:Fraction(4,11),42:Fraction(3,22)}
    assert sum(law.values())==1 and sum(k*v for k,v in law.items())==32
    assert sum(k*(k-1)*v for k,v in law.items())==64*63*Fraction(1,4)
    # K exchangeable successes placed uniformly at random realize pairwise independence.
    print("Pairwise independent, fair sealed margins; pass chance",sum(v for k,v in law.items() if k>=cutoff))


def minimum_rows():
    for start, finish in (((1,0),(1,1)), ((1,1),(0,1)), ((1,0),(1,.5)),
                          ((1,.5),(1,1)), ((1,1),(.5,1)), ((.5,1),(0,1)), ((1,0),(0,1))):
        gains=[]
        for offset,main,u,v,y in product((-1,1),repeat=5):
            h=.4*offset+.65*main
            a=h+start[0]*u+start[1]*v
            b=h+finish[0]*u+finish[1]*v
            # y is the signed outcome, +1 for a success.
            gains.append(log1p(exp(-y*a))-log1p(exp(-y*b)))
        hi=max(gains)
        n=ceil(log(10)/hi)
        assert (n-1)*hi<log(10)<=n*hi
        print(f"{start} to {finish}: greatest single-row gain {hi:.9f}, fewest possible valid rows {n}")


def repeated_edits():
    # Each row in the forcing block has all + signs and exogenous offset -.4.
    def ll(x): return -log1p(exp(-x))
    incumbent = (U,)
    candidates,_ = roster(incumbent)
    from check_selection import COEF
    h=.25
    def total_gain(s): return 64*(ll(h+sum(COEF[list(s)]))-ll(h+1))
    best = min(candidates,key=lambda s:(round(-4*total_gain(s),10),len(s),s))
    gain=total_gain(best)
    assert len(best)==2 and U in best and gain>log(10)
    for lag in (1,2):
        # Let the ten forced issue blocks be 0..9. Once blocks 0..3 settle,
        # an older pending review either installs an error or frees the slot in L-1 issues.
        full_window_issue=3+lag
        for blocked in range(lag):
            test=full_window_issue+blocked
            assert test+lag<=9 and gain>=log(10)
    probability_row=(1/2**13)*(1/(1+exp(-1.25)))
    print(f"Four forced releases select {best}; fresh gain {gain:.9f} nats, "
          f"log probability of a ten-block forcing window {640*log(probability_row):.3f}.")


if __name__ == "__main__":
    history_bound()
    dependence()
    minimum_rows()
    repeated_edits()
