"""Exact finite support tests and label-prediction risks. No study data are read."""

from fractions import Fraction
from itertools import product
from math import comb, exp, fsum, log, log1p


GRID = (-1.5, -1, -.5, -.25, -.125, 0, .125, .25, .5, 1, 1.5)


def logistic(z):
    small = exp(-abs(z))
    return 1/(1+small) if z >= 0 else small/(1+small)


def cross_entropy(p, q):
    return -p*log(q) - (1-p)*log1p(-q)


def binomial(n, p):
    return [comb(n, s)*p**s*(1-p)**(n-s) for s in range(n+1)]


def rare_forecasts(k, successes, g):
    high = logistic(g)
    posterior = logistic(g*(2*successes-k))
    q = (1-high) + (2*high-1)*posterior
    # A symmetric grid permits minimax ties to be randomized, if needed.
    return q, min((logistic(d) for d in GRID), key=lambda v:cross_entropy(q,v))


def prediction_risk(n, source, target, g):
    """Bayes/minimax excess for one new target row; source opportunity count is fixed."""
    high = logistic(g)
    entropy = cross_entropy(high,high)
    count_law = binomial(n,source)
    excess = [[],[]]
    separate = [[[],[]],[[],[]]]
    for k, prob_k in enumerate(count_law):
        high_counts = binomial(k,high)
        low_counts = high_counts[::-1]
        for s,(h,l) in enumerate(zip(high_counts,low_counts)):
            continuous, discrete = rare_forecasts(k,s,g)
            mix = (h+l)*prob_k/2
            for bucket, forecast in zip(excess,(continuous,discrete)):
                bucket.append(mix*(cross_entropy(continuous,forecast)-entropy))
            for world,weight,truth in ((0,h,high),(1,l,1-high)):
                for j,forecast in enumerate((continuous,discrete)):
                    separate[world][j].append(prob_k*weight*(cross_entropy(truth,forecast)-entropy))
    assert abs(fsum(count_law)-1)<1e-13
    risks = [target*fsum(bucket) for bucket in excess]
    assert max(abs(target*fsum(bucket)-risks[j]) for world in separate
               for j,bucket in enumerate(world))<1e-12
    missing_bound = target*count_law[0]*(log(2)-entropy)
    assert missing_bound <= risks[0]+1e-14 and risks[0] <= risks[1]+1e-14
    return risks, missing_bound


def enumerate_support():
    # Reachable common cells have conditional probabilities 1/4, 1/2 and 1/4 in both worlds.
    support = ((0,0),(1,0),(1,1),(0,1))
    rare = Fraction(1,7)
    zero_law = (Fraction(1,4),Fraction(1,2),Fraction(1,4),Fraction(0))
    positive_law = tuple((1-rare)*v for v in zero_law[:3])+(rare,)
    for n in range(1,6):
        overlap = Fraction(0)
        for path in product(range(len(support)),repeat=n):
            a,b=Fraction(1),Fraction(1)
            for i in path:
                a*=zero_law[i]
                b*=positive_law[i]
            if 3 not in path:
                assert b == a*(1-rare)**n
            else:
                assert a==0
            overlap+=min(a,b)
        assert overlap==(1-rare)**n
        randomized=overlap/(1+overlap)
        assert randomized == overlap*(1-randomized)
    assert all(b<=a for a,b in support[:3]) and support[3]==(0,1)
    print("Support likelihood ratio, overlap and minimax errors verified on every four-cell path through length 5.")


def enumerate_labels():
    # A complete enumeration in two physically possible worlds corroborates the aggregated calculation.
    n,source,target,g=5,.25,.20,1.5
    high=logistic(g)
    truth_entropy=cross_entropy(high,high)
    conditional = [[0.,0.],[0.,0.]]
    for tape in product((0,1,2),repeat=n):  # common, rare quiet, rare busy
        k = n-tape.count(0)
        s = tape.count(2)
        forecasts = rare_forecasts(k,s,g)
        for i,p in enumerate((high,1-high)):
            mass=(1-source)**(n-k)*source**k*p**s*(1-p)**(k-s)
            for j,q in enumerate(forecasts):
                conditional[i][j]+=target*mass*(cross_entropy(p,q)-truth_entropy)
    risks,_=prediction_risk(n,source,target,g)
    assert max(abs(risk-exact) for world in conditional for risk,exact in zip(world,risks)) < 1e-14
    print("Five-opportunity outcome enumeration verified both world risks and both action classes.")


def main():
    enumerate_support()
    enumerate_labels()
    n,k=256,192
    source,target,g=1/128,1/4,1.5
    high=logistic(g)
    js=log(2)-cross_entropy(high,high)
    no_input=(1-source)**n
    no_label=(1-source)**k
    print("Example n/k/source/target",n,k,source,target)
    print("no rare input / no revealed rare label / fewer than 8 available rare labels",
          no_input,no_label,fsum(binomial(k,source)[:8]))
    print("support TV / equal-prior error / minimax testing error",
          1-no_input,no_input/2,no_input/(1+no_input))
    print("zero-count 95% upper bound on source incidence",1-.05**(1/n))
    print("four wholly dependent 64-row groups, P(no rare input)",(1-source)**4)
    print("rare prediction p+/p−, no-information excess, confidently wrong excess",
          high,1-high,js,(2*high-1)*g)
    for name,t in (("source",source),("transfer",target)):
        risks,lower=prediction_risk(k,source,t,g)
        print(name,"excess over the oracle nats/row, no-label bound / exact minimax / grid minimax",
              lower,*risks,"per 64",*(64*v for v in (lower,*risks)))
    unobserved,_=prediction_risk(0,source,target,g)
    assert abs(unobserved[0]-target*js)<1e-14
    print("no rare training response possible; transfer minimax per 64",64*unobserved[0])
    for n_label in (0,1,2,4,8):
        loss,_=prediction_risk(n_label,1.,1.,g)
        print("given rare-label count",n_label,"exact unrestricted and grid excess per rare case",*loss)


if __name__=="__main__":
    main()
