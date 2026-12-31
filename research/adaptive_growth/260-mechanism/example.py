"""Two legal fits with one alignment and exact-score decoding."""
from pathlib import Path
import csv
import ctypes as ct
import sys
import numpy as np
from lines import BAND, OLD, BASE, P
sys.path.insert(0,str(BASE/'221-mechanism'))
from fit import axis

CODES = [(a,b) for a in (1,3,5) for b in range(-a,a+1,2)]
ERRORS = (0,.01,.5)
GRID = 16384


def read(root):
    with OLD.open() as f:
        old = {(r['kind'],int(r['score']),int(r['code'])):
               [float(r[k]) for k in 'PQUV'] for r in csv.DictReader(f)}
    with (root/'lines.csv').open() as f:
        keys = {(r['kind'],int(r['score']),int(r['code']),int(r['sign'])):
                [float(r[k]) for k in ['pos','neg']] for r in csv.DictReader(f)}
    assert (len(old),len(keys))==(720,1440)
    return old,keys


def policy(data,i):
    old,keys = data
    kind = 'Flag' if i in BAND else 'Gate'
    j = max(i,100-i)
    keys0 = [(kind,j,k) for k in range(12)]
    m = np.array([old[k] for k in keys0])
    active = np.array(
        [k in ((0,3) if i>=50 else (1,4)) for k in range(12)])
    # Canonical orientation at low scores reverses the second coordinate.
    def menu(k,on):
        if i not in BAND and abs(i-50)>13:
            return 1
        b = CODES[k][1]
        sign = 1 if b>0 else -1
        return -sign if on and active[k] else sign
    lines = np.array([[keys[*a,menu(k,on)] for k,a in enumerate(keys0)]
                      for on in (False,True)])
    return m,active,lines


def risk(i,ask,m,trigger,xy,prob):
    p = max(i,100-i)/100
    a,b = np.array(CODES).T/5
    P,Q,U,V = m.T
    assert max(abs(sum(P)-p),abs(sum(Q)-1+p))<1e-10
    cost = 6.605+.02*ask+sum((P+Q)*(a*a+b*b)-2*((a+b)*U+(a-b)*V))
    def branch(h):
        X,Y = xy[h].T
        return cost+np.array([sum((P+Q)*(p*X+(1-p)*Y)), sum(P*X+Q*Y)])
    off,on = branch(0),branch(1)
    return np.r_[(1-prob)*off+prob*on,prob*sum((P+Q)[trigger]),
                 (on-off).mean()*1e6]


def run(root):
    call = ct.CDLL(str((root/'assign.so').resolve())).tally
    call.argtypes = [ct.c_int,P,ct.c_double,ct.c_int,P,P]
    call.restype = ct.c_long
    data = read(root)
    with (root/'examples.csv').open('w') as f, (root/'panel.csv').open('w') as g:
        w,v = [csv.writer(h,lineterminator='\n') for h in (f,g)]
        w.writerow('fit error redraw copy true false net_half'.split())
        v.writerow('fit error score ask redraw copy fire on_minus_off_micro'.split())
        for fit in ['fixed','response']:
            for e in ERRORS:
                out = []
                for i in range(1,100):
                    m,trigger,xy = policy(data,i)
                    p = max(i,100-i)/100
                    prob = 1-e if i in BAND else e
                    if fit=='fixed':
                        q = int(18<=i<=82)
                        r = risk(i,q,m,trigger,xy,prob)
                    else:
                        mix = (1-prob)*xy[0]+prob*xy[1]
                        prices = (mix+(mix@[p,1-p])[:,None])/2
                        prices += prob*1e-6*trigger[:,None]
                        def branch(q):
                            moments = np.zeros((12,4))
                            call(GRID,axis(GRID,True),p,q,prices,moments)
                            return risk(i,q,moments,trigger,xy,prob)
                        opts = [branch(q) for q in [0,1]]
                        q = int(opts[1][:2].mean()+1e-6*opts[1][2] <
                                opts[0][:2].mean()+1e-6*opts[0][2])
                        r = opts[q]
                    out.append(r)
                    v.writerow([fit,e,i,q,*r])
                full = np.array(out)
                bill = full[:,:2].mean(axis=0)
                true = full[59:69,2].sum()/99
                false = (full[:59,2].sum()+full[69:,2].sum())/99
                charged = bill.mean()+(1+true+false)*1e-6
                assert bill[0]>bill[1]
                w.writerow([fit,e,*bill,true,false,charged])
                print(fit,e,'true',true,'false',false,'charged',charged,flush=True)


if __name__=='__main__':
    run(Path(sys.argv[1]))
