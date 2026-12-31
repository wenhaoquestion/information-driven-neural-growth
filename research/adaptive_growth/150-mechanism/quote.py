"""Design the first encoder at a nonnegative price, including between knots."""
from fractions import Fraction as F
from pathlib import Path
import json
import sys
from policy import first, fit, WIRE

REPORT = json.loads((Path(__file__).with_name('bills.json')).read_text(),
                    parse_float=F)


def design(price,lib=None):
    """None requests the three-slot class. Return bounds and a feasible midpoint rule."""
    if price is None:
        record = REPORT['three']
    else:
        price = F(price)
        assert price>=0
        c = min(F('.161'),price)
        record = next((v for k,v in REPORT['buyer'].items() if F(k)==c),None)
    if record is not None:
        intervals = record['premium']
        ask = record['first_clues']
    elif price < WIRE:
        intervals = [[F(0),F(0)] for j in range(3)]
        ask = [19,81]
    else:
        # All second priors skip. Evaluate the actual premium and the
        # first comparison at score .19, without interpolating old choices.
        import ctypes as ct
        import numpy as np
        from integrate import P, PRIORS, axes
        from enclose import options, NO, YES, NEG, PAD, minus, bounds
        f = ct.CDLL(str(Path(lib).resolve())).integrate
        f.argtypes = [ct.c_int,P,ct.c_double,P,ct.c_int,P]
        f.restype = ct.c_long
        n = 16384
        table = axes(n)
        raw = np.zeros((147,49,2))
        caps = np.full((3,5,2),float(price-WIRE))
        for j in set(NO)|{YES[18],NEG[18]}:
            assert 0<f(n,table,float(PRIORS[j]),caps,0,raw[j])<6000000
        err = np.array([-PAD,PAD])
        g = (raw[NO,4:19:5,:].mean(axis=0)+err*1.001).clip(0,.16)
        intervals = [[F(str(v)) for v in bounds(x)] for x in g]
        if price<=F('.030'):
            ask = [19,81]
        elif price>=F('.036'):
            ask = [20,80]
        else:
            caps = np.ascontiguousarray(np.repeat(g[:,None,:],5,axis=1))
            old = np.zeros_like(raw)
            for j in (NO[18],YES[18],NEG[18]):
                assert 0<f(n,table,float(PRIORS[j]),caps,1,old[j])<6000000
            a,b = options(2*(raw[:,0,:]+err)+(old[:,4:19:5,:]+err).sum(axis=1))
            gap = .02+minus(b,a)[18]
            # Do not silently choose an unproved branch.
            ask = [19,81] if gap[1]<-1e-12 else ([20,80] if gap[0]>1e-12 else None)
    rule = tuple((F(a)+F(b))/2 for a,b in intervals)
    return ask,rule,intervals


if __name__=='__main__':
    money = None if sys.argv[1]=='three' else F(sys.argv[1])
    ask,rule,box = design(money,sys.argv[2] if len(sys.argv)>2 else None)
    print('First clue scores inclusive:',ask or 'unresolved at 19 and 81')
    print('Second clue: never')
    print('First premiums low to high:',[[float(v) for v in row] for row in box])
    old = first(F('.6'),F('.6'),rule)
    cost,route,served = fit(old,F(0),F('1.4'),money)
    print('Example:',old,route,served)
