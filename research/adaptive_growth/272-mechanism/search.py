"""Optimize both one-sided envelopes over all physically aligned edits."""
import json
import numpy as np
import csv
import sys
from rates import (PRICE, DIV, ONE, OLD, BASE, Path, ceil, setup, lines, direct, SIZE, key, BAND)
from toll import ANCHOR

CENTS = 100
FEES = (0,1,2,4,8,16,32,64,128,256,512)
SLOTS = np.repeat(np.arange(12),SIZE)
N = np.array(SIZE)
INDEX = np.array([k for n in SIZE for k in range(n)])


def load(root):
    with (root/'rates.csv').open() as f:
        rows = list(csv.reader(f))[1:]
    return {side:(np.array([list(map(int,r[1])) for r in rows if r[0]==side]),
                  np.array([list(map(int,r[2:])) for r in rows if r[0]==side]))
            for side in ('common','outside')}


class Search:
    def __init__(self,d,table,data,upper):
        self.upper = upper
        self.X,fee = data
        low,actual,rate = table
        base,pref = lines(low if upper else d.lines)
        if upper:
            gate = ceil(sum(d.gate[i] for i in BAND)-base)
            use = np.array([ceil(direct(d.lines,x)-base) for x in self.X.tolist()])
            origin = np.minimum(gate-fee[:,0],use)
            v = np.array([[w//DIV for w in row] for row in pref])
            inside = np.array([w//(DIV*ANCHOR) for w in rate])
            outside = fee[:,2:14]
            self.extra = np.zeros(len(fee),dtype=np.int64)
            self.beta = int((fee[:,1]+np.sort(fee[:,14:][:,SLOTS],axis=1)[:,-6:].sum(1)).max())
        else:
            origin = np.array([(direct(low,x)-base)//DIV for x in self.X.tolist()])
            v = np.array([[ceil(w) for w in row] for row in pref])
            inside = np.array([ceil(w)//ANCHOR+1 for w in actual])
            outside = fee[:,14:]
            self.extra = fee[:,1]
        self.inside = inside
        self.outside = outside
        self.v = np.vstack([v,v])
        self.cost = np.vstack([(self.X@v.T).T,((N-self.X)@v.T).T])
        self.base = origin[None,:]-self.cost
        self.remove = INDEX<self.X[:,SLOTS]
        assert np.min(outside)>0 and np.min(inside)>0
        assert max(abs(self.base).max(),abs(v).max(),abs(outside).max(),abs(inside).max(),
                   self.extra.max())<10**12
        self.cache = {}

    def trial(self,t):
        # t in hundredths of a millionth. Enumerate the two possible
        # negative groups and the eleven lengths of their score prefix.
        if t in self.cache:
            return self.cache[t]
        assert 0<=t<=PRICE*CENTS
        r = min(CENTS+t,ANCHOR*CENTS) if self.upper else CENTS+t
        pay = r*self.inside+t*self.outside
        a = self.base*CENTS-t*self.extra
        top = None
        for h,v in enumerate(self.v):
            plus = self.remove if h<11 else ~self.remove
            gain = np.where(plus,v[SLOTS]*CENTS,-v[SLOTS]*CENTS)-pay[:,SLOTS]
            # Force a nonempty mask for the active branch. At least one
            # edit is needed even if all move gains are negative.
            best = np.partition(gain,-6,axis=1)[:,-6:]
            change = np.minimum(best.max(1),0)+np.maximum(best,0).sum(1)
            values = a[h]+change
            top = values if top is None else np.maximum(top,values)
        if self.upper:
            j = int(top.argmax())
        else:
            grouped = top.reshape(2,-1)
            i = int(grouped.max(0).argmin())
            j = i+len(top)//2*int(grouped[1,i]>grouped[0,i])
        result = self.witness(t,j,int(top[j]))
        self.cache[t] = result
        return result

    def witness(self,t,j,target):
        r = min(CENTS+t,ANCHOR*CENTS) if self.upper else CENTS+t
        pay = r*self.inside+t*self.outside[j]
        best = None
        for h,v in enumerate(self.v):
            plus = self.remove[j] if h<11 else ~self.remove[j]
            offer = np.where(plus,v[SLOTS]*CENTS,-v[SLOTS]*CENTS)-pay[SLOTS]
            order = np.argsort(-offer,kind='stable')[:6]
            take = order[:max(1,int(np.sum(offer[order]>0)))]
            value = self.base[h,j]*CENTS-t*self.extra[j]+sum(offer[take])
            if best is None or value>best[0]:
                edits = np.bincount(SLOTS[take],minlength=12)
                best = (int(value),key(self.X[j]),h%11,int(h<11),key(edits),
                        int(edits@self.inside),int(edits@self.outside[j]+self.extra[j]))
        assert best[0]==target
        return best

    def cutoff(self):
        a,b = 0,PRICE*CENTS
        assert self.trial(a)[0]>0 and self.trial(b)[0]<=0
        while a+1<b:
            t = (a+b)//2
            if self.trial(t)[0]>0:
                a = t
            else:
                b = t
        return a,b


def run(root):
    d,*table = setup(OLD)
    data = load(root)
    lo,hi = [Search(d,table,data[k],k=='outside') for k in ('common','outside')]
    prev = list(csv.DictReader((OLD/'bounds.csv').read_text().splitlines()))[1]
    for side,v in (('lower',lo),('upper',hi)):
        origin = v.trial(0)[0]/(ONE*CENTS)
        expected = 1+float(prev['firing_'+side])
        print(side,'free',origin,'expected',expected,flush=True)
        assert abs(origin-expected)<2e-7
    # Ceiling for the query rate of a nearly optimal free program.
    beta = hi.beta+10*((ONE+98)//99)
    assert 0<beta<ONE
    print('Free query cap',beta,'/',ONE,flush=True)
    crossing = [s.cutoff() for s in (lo,hi)]
    print('Grid brackets',crossing,flush=True)
    with (root/'bounds.csv').open('w') as f:
        w = csv.writer(f,lineterminator='\n')
        w.writerow(['cents']+[name+'_'+attr for name in ('lower','upper')
                             for attr in 'active outside prefix group edits band outside_rate'.split()])
        for t in sorted(set([x*CENTS for x in FEES]+sum([list(z) for z in crossing],[]))):
            a,b = lo.trial(t),hi.trial(t)
            assert max(0,a[0])<=max(0,b[0])
            print(t/CENTS,a[0]/(ONE*CENTS),b[0]/(ONE*CENTS),a[4],b[4],flush=True)
            w.writerow([t,*a,*b])


if __name__=='__main__':
    run(Path(sys.argv[1]))
