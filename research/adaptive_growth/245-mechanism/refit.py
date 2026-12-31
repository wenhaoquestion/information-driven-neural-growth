"""Respond to the toll with the first assignment, holding the readout fixed."""
import csv
import ctypes as ct
from pathlib import Path
import sys
import numpy as np
from toll import TOLLS, HERE, BASE, BAND, CODES, SOURCE
from bills import fitted
from example import address, signed
sys.path.insert(0,str(BASE/'221-mechanism'))
from fit import axis, P

GRID = 16384
CHANGE = np.array([address(True,a,b,6)!=address(False,a,b,6) for a,b in CODES])
assert np.where(CHANGE)[0].tolist()==[0,3]


def setup(root):
    call = ct.CDLL(str((root/'assign.so').resolve())).tally
    call.argtypes = [ct.c_int,P,ct.c_double,ct.c_int,P,P]
    call.restype = ct.c_long
    with (HERE/'lines.csv').open() as f:
        table = {(int(r['score']),int(r['orbit']),int(r['sign'])):
                 (float(r['pos']),float(r['neg'])) for r in csv.DictReader(f)}
    return call,table


def lines(i,table):
    return np.array([table[i,j,signed(i,address(True,a,b,6),6)]
                     for j,(a,b) in enumerate(CODES)])


def risks(i,xy,moments,q):
    a,b = np.array(CODES).T/5
    P,Q,U,V = moments.T
    assert np.max(abs(np.array([sum(P),sum(Q)])-[i/100,1-i/100]))<1e-11
    old = (P+Q)*(a*a+b*b)-2*((a+b)*U+(a-b)*V)
    fresh = xy @ [i/100,1-i/100]
    redraw = sum(old+(P+Q)*fresh)
    copy = sum(old+P*xy[:,0]+Q*xy[:,1])
    return 6.605+.02*q+np.array([redraw,copy]),sum((P+Q)[CHANGE])


def assign(i,xy,call,t,q):
    # Compose the two conditional new costs at half copying. Charge once
    # regardless of the sign, before minimizing over the old predictions.
    ref = (xy+(xy @ [i/100,1-i/100])[:,None])/2+CHANGE[:,None]*(t*1.e-6)
    moments = np.zeros((12,4))
    cells = call(GRID,axis(GRID,True),i/100,q,ref,moments)
    bill,fire = risks(i,xy,moments,q)
    return bill.mean()+t*1.e-6*fire,bill,fire,moments,q,cells


def run(root):
    call,table = setup(root)
    outside = fitted(SOURCE)['Gate']
    off = np.array([sum(float(outside[max(i,100-i)][j])
                        for i in range(1,100) if i not in BAND) for j in (0,2)])
    with (SOURCE/'policy.csv').open() as f:
        orig = np.array([[float(r[k]) for k in 'PQUV'] for r in csv.DictReader(f)
                         if r['kind']=='Flag']).reshape(10,12,4)
    base = off.copy()
    p0 = 0.
    for i,m in zip(BAND,orig,strict=True):
        fee,prob = risks(i,lines(i,table),m,1)
        base += fee
        p0 += prob
    p0 /= 99
    base /= 99
    assert round(base.mean(),11)==5.04357043849
    print('six changes, original fit',*base,'firing',p0)
    with (root/'fits.csv').open('w') as f, (root/'examples.csv').open('w') as g:
        w = csv.writer(f,lineterminator='\n')
        w.writerow(['toll','score','chosen','ask','cells','orbit','P','Q','U','V'])
        v = csv.writer(g,lineterminator='\n')
        v.writerow(['toll','redraw','copy','fire','charged_half','original_charged',
                    'zero_fit_charged','response_micro','min_clue_gap'])
        for t in TOLLS:
            total = off.copy()
            fire = 0.
            gap = []
            for i in BAND:
                xy = lines(i,table)
                both = [assign(i,xy,call,t,q) for q in [0,1]]
                pick = int(both[1][0]<both[0][0])
                gap.append(both[0][0]-both[1][0])
                for _,_,_,mom,q,cells in both:
                    for j,row in enumerate(mom):
                        w.writerow([t,i,int(q==pick),q,cells,j,*row])
                total += both[pick][1]
                fire += both[pick][2]
            total /= 99
            fire /= 99
            assert total[0]>total[1]
            if t==0:
                zero,rate = total.mean(),fire
            toll = t*1.e-6
            opt = total.mean()+1.e-6+toll*fire
            ref = zero+1.e-6+toll*rate
            prev = base.mean()+1.e-6+toll*p0
            assert opt <= ref+1.e-13
            v.writerow([t,*total,fire,opt,prev,ref,(ref-opt)*1.e6,min(gap)])
            print(t,'fire',fire,'toll response', (ref-opt)*1.e6,flush=True)


if __name__=='__main__':
    run(Path(sys.argv[1]))
