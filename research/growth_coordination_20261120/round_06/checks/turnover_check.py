"""Small exact checks for the proposed turnover experiment. No trial data."""
from itertools import product
import math


def schedule_check(j=16, block=64, horizon=16384):
    sweep = j * block
    probes = 0
    r = 0
    while 1 + sweep * r*r <= horizon:
        probes += min(sweep, horizon - sweep * r*r)
        r += 1
    assert probes <= sweep * (1 + math.isqrt((horizon-1)//sweep))
    for t in range(1, horizon+1):
        # First complete sweep starting on or after onset t.
        r0 = math.isqrt((t-1)//sweep)
        r0 += int(sweep * r0*r0 < t-1)
        end = sweep * (r0*r0+1)
        assert sweep*r0*r0+1 >= t
        assert end-t+1 <= 2*math.sqrt(sweep*(t-1)) + 2*sweep + 1e-8
    return probes


def power_bound(g, block=64, h=math.log(10)):
    eta = 1 / (1 + math.exp(-g))
    k = math.ceil((h+2*math.log(5)-block*math.log(2*(1-eta))) / g)
    power = sum(math.comb(block,i)*eta**i*(1-eta)**(block-i) for i in range(k, block+1))
    sufficient = k*math.log(2*eta) + (block-k)*math.log(2*(1-eta)) - 2*math.log(5)
    assert sufficient >= h and sufficient-g < h
    return k, power


def track_check():
    # Columns track persistent slots. Slot 2 receives a new identity at the
    # boundary after rows 2 and 4. T maps retained slots to themselves and an
    # evicted slot to its replacement. Redraws share mass uniformly.
    likelihoods = ((.6,.7,.2), (.5,.9,.1), (.3,.1,.9), (.2,.3,.8), (.8,.2,.1), (.4,.4,.9))
    m, epsilon = 3, .2
    checkpoints = (2,4)
    def trans(i,j):
        return (1-epsilon)*int(i==j) + epsilon/m
    filtered = [1/m]*m
    total = 1.
    for t, fs in enumerate(likelihoods):
        if t in checkpoints:
            filtered = [sum(filtered[i]*trans(i,j) for i in range(m)) for j in range(m)]
        predictive = sum(w*f for w,f in zip(filtered,fs))
        total *= predictive
        filtered = [w*f/predictive for w,f in zip(filtered,fs)]
    summed = 0.
    for a,b,c in product(range(m), repeat=3):
        path_mass = trans(a,b)*trans(b,c)/m
        path = (a,a,b,b,c,c)
        joint = math.prod(likelihoods[t][i] for t,i in enumerate(path))
        summed += path_mass*joint
        s = int(a!=b)+int(b!=c)
        bound = math.log(m) + s*math.log(m/epsilon) - (2-s)*math.log1p(-epsilon)
        assert -math.log(total) + math.log(joint) <= bound + 1e-12
    assert abs(summed-total)<1e-14
    return total


if __name__ == "__main__":
    print("Scheduled probe rows before skipping residents:", schedule_check())
    for g in (1,2):
        print("Offset magnitude; minimum correct labels; guaranteed admission probability:",
              g, *power_bound(g))
    print("Dynamic-program and enumerated mixture joint:",track_check())
