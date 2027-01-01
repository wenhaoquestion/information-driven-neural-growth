"""Price a loss at one score jointly with the original gain. Integers throughout."""
from itertools import product
from checks import report
from outside import (csv, sys, Path, np, PREV, FEES, setup, N, F, PER, DIV, OLD)
from decision import ONE, load, Search, SLOTS, orient, active
from rates import outside, key
from pressure import signed

NUM,DEN = 523,5000  # slope on score 70
TARGET = ONE//25


def offers(common,credit,slack,out):
    # A pre-play mixture of the original baseline and its own offer.
    caps = {}
    with (OLD/'offers.csv').open() as f, (out/'caps.csv').open('w') as dst:
        wr = csv.writer(dst,lineterminator='\n')
        wr.writerow(['common','query_numerator','weight','excess_upper'])
        for row in csv.DictReader(f):
            x = tuple(map(int,row['common']))
            m = [int(a)+int(b) for a,b in zip(row['remove'],row['add'])]
            k = slack+sum(a*b for a,b in zip(m,credit))
            weight = F(TARGET,int(row['net']))
            assert 0<weight<1 and 0<k<=512*PER
            caps[x] = 4*weight*F(k,512*PER)
            wr.writerow([key(x),k,weight,caps[x]])
    bounds = [caps[orient(x)] for x in common.tolist()]
    assert len(bounds)==1498 and len(set(orient(x) for x in common.tolist()))==len(caps)==750
    all_fits = max(bounds)
    better = max(map(min,zip(bounds[:749],bounds[749:])))
    assert all_fits<F('0.52730') and better<F('0.19337')
    print('Upper from original offers, every fit and better reflection',float(all_fits),float(better))


def splits(d,base):
    # Orient the group using minus as one, including losers on average.
    z,(a,b,*_) = d.ch[70,1]
    v = np.array([(x-y)//DIV for x,y in zip(a,b)])
    slack = -(base//DIV)
    assert slack>0 and slack<v@N
    gross = slack-np.minimum(0,v*N).sum()
    ranges = [range(n+1) if w<=0 else range(min(n+1,1+gross//w)) for n,w in zip(N,v)]
    X = np.array(list(product(*ranges)))
    take = X[X@v<slack]
    print('Split slack, per-member increments',slack,v.tolist())
    print('Ranged, potential score improvements',len(X),len(take))
    assert len(take)==10319 and (N@v)>2*slack
    return take,slack-take@v,slack


def support(s,lo):
    # Numerator in units of ONE*DEN. Active branch only.
    fee = DEN*(5*s.inside+4*s.outside)+4*NUM*99*np.array(lo)
    assert np.abs(fee).max()<10**16
    result = []
    for h,w in enumerate(s.v):
        bits = s.remove if h<11 else ~s.remove
        change = np.where(bits,w[SLOTS],-w[SLOTS])*DEN-fee[:,SLOTS]
        top = np.partition(change,-6,axis=1)[:,-6:]
        delta = np.maximum(0,top).sum(1)+np.minimum(0,top.max(1))
        result.append(DEN*s.base[h]+delta)
    return np.max(result,axis=0)


def show(name,X,cap):
    j = int(cap.argmax())
    print(name,key(X[j]),cap[j],cap[j]/(ONE*DEN))
    return int(cap[j])


def run(root):
    signed()
    (base,lo,credit),(_,low86,_) = report()
    d,*table = setup(FEES)
    A,h,slack = splits(d,base)
    data = load(root)
    offers(data['common'][0],credit,slack,root)
    # Outside counts for draws with g>0. Price even the best such
    # improvement when h<=0 by the actual minimum fee at .70.
    B = data['outside'][0]
    assert len(B)==12321
    r = Search(d,table,data['outside'],True)
    assert active(r).max()*100000 < 89188*ONE
    good = show('Global winner screen with toll',B,support(r,lo))
    # For h>0 the old screen alone would be invalid. Rebuild rates for
    # the entire split set. Include the no-edit alternative for every X.
    gate,_,tax,credit,over = outside(PREV,d,A)
    assert tax.min()>=0
    fee = np.column_stack([gate,over,tax,credit])
    s = Search(d,table,(A,fee),True)
    empty = s.base.max(0)
    cap = np.maximum(active(s),empty)
    assert cap.max()*100000 < -1284*ONE
    print('Best average bound over all possible splits',cap.max()/ONE)
    active_cap = show('Split active',A,support(s,lo)+NUM*99*h)
    idle_cap = show('Split empty',A,DEN*empty+NUM*99*h)
    best = max(0,good,active_cap,idle_cap)
    lower = F(TARGET*DEN-best,NUM*ONE)
    assert lower>F('-7.43')
    print('Support maximum in millionths',best/(DEN*ONE))
    print('Excess lower at target',float(lower))
    assert min(lo)>=105235 and min(low86)>=45412
    print('Positive draw minimum excess at 70 and 86',4*min(lo)/PER,4*min(low86)/PER)
    print('Necessary excess at 86 for target',float(F(4*min(low86),PER)/25/F('.89188')))


if __name__=='__main__':
    run(Path(sys.argv[1]))
