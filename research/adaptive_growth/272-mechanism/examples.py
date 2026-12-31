"""Exact indicator on six disagreements under fixed and responding fits."""
import csv
import ctypes as ct
from pathlib import Path
import sys
import numpy as np

BASE = Path(__file__).resolve().parent.parent
PREV = BASE/'260-mechanism'
sys.path.insert(0,str(PREV))
from example import read, policy, risk, GRID, BAND, axis, P

FEES = (0,1,4,8,64)


def run(root):
    call = ct.CDLL(str((root/'assign.so').resolve())).tally
    call.argtypes = [ct.c_int,P,ct.c_double,ct.c_int,P,P]
    call.restype = ct.c_long
    data = read(PREV)
    cache = {}
    with (root/'examples.csv').open('w') as f, (root/'scores.csv').open('w') as g:
        w,v = [csv.writer(h,lineterminator='\n') for h in (f,g)]
        w.writerow('fit price redraw copy query negative override bill compulsory_bill'.split())
        v.writerow('fit price score clue redraw copy query override'.split())
        for fit in ('fixed','response'):
            for t in FEES:
                panel = []
                for i in range(1,100):
                    m,trigger,xy = policy(data,i)
                    j = int(i in BAND)
                    p = max(i,100-i)/100
                    def evaluate(q,moments):
                        z = risk(i,q,moments,trigger,xy,j)
                        query = sum((moments[:,0]+moments[:,1])[trigger])
                        return np.r_[z[:2],query,z[2]]
                    if fit=='fixed':
                        q = int(18<=i<=82)
                        r = evaluate(q,m)
                    else:
                        # Paid both inside and outside. The old assignment
                        # sees the price before committing the stored pair.
                        coeff = (xy[j]+(xy[j]@[p,1-p])[:,None])/2
                        coeff += (t+j)*1e-6*trigger[:,None]
                        def branch(q):
                            moments = np.zeros((12,4))
                            call(GRID,axis(GRID,True),p,q,coeff,moments)
                            r = evaluate(q,moments)
                            return (r[:2].mean()+1e-6*(t*r[2]+r[3]),q,r)
                        _,q,r = min(branch(0),branch(1))
                    panel.append(r)
                    v.writerow([fit,t,i,q,*r])
                redraw,copy,query,fire = np.mean(panel,axis=0)
                assert redraw>copy and query>fire>0
                total = (redraw+copy)/2+1e-6*(t*query+fire)
                if t==0:
                    cache[fit] = total
                # Same decoder and assignment class. A compulsory fee is
                # constant, leaving the responding zero-price fit intact.
                full = cache[fit]+t*1e-6
                w.writerow([fit,t,redraw,copy,query,query-fire,fire,total,full])
                print(fit,t,total,query,fire,flush=True)


if __name__=='__main__':
    run(Path(sys.argv[1]))
