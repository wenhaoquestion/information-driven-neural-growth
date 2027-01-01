"""Compare two continuations while keeping each actual old assignment fixed."""
from pathlib import Path
import csv
import sys
import numpy as np

HERE = Path(__file__).resolve().parent
PREV = HERE.parent/'272-mechanism'
sys.path.insert(0, str(PREV))
from paired import (C, PAD, COST, ask, margin, deletion, curves, KNOTS, GRID, dense,
                    compose, axes, Plan, integral, BAND, setup, OLD, units, F)

MULT = (4, 10, 20, 40, 80)
MESH = 4096


def signed():
    # The last score is outside the band. We also need it for the strict
    # comparison with a refitted program.
    force = np.array(list(margin(C, deletion(C))))[10:21]
    r = C.r
    m = (r[1:]+r[:-1])/2
    t = np.r_[r, m, m]
    ids = np.r_[np.arange(len(r)), np.arange(len(m)), np.arange(1,len(r))]
    use = (t >= .30-1e-10) & (t <= .85+1e-10)
    a, b = [t*z[ids,0]+(1-t)*z[ids,1]+PAD for z in C.pair]
    small = C.interp(COST[2])(t)
    buyer = C.interp(ask(C.interp(C.all),r))(t)
    assert force.min() > 38e-6
    assert (small-(a+b)/2)[use].min() > 108e-6
    assert (buyer-np.maximum(a,b))[use].min() > .002
    print('Deletion, small side and new clue tests pass through score 70')


def spline(fun):
    # Bound F_other - F_common above. C.pair has order minus, plus.
    knots = np.arange(300,851,25)
    t = np.unique(np.r_[GRID, C.r, (C.r[1:]+C.r[:-1])/2])
    t = t[(t>=.30)&(t<=.85)]
    mid = (t[1:]+t[:-1])/2
    ids = np.argmin(abs(mid[:,None]-C.r),axis=1)
    grid = knots/1000
    k = np.searchsorted(grid,mid)
    both = []
    for s,ref in enumerate(C.pair):
        y = (fun[1-s,knots]-fun[s,knots])*1e6
        pad = np.zeros(len(y))
        for x in (t[1:],t[:-1]):
            upper = ref[ids,0]*x+ref[ids,1]*(1-x)+PAD
            delta = (upper-np.interp(x,GRID,fun[s]))*1e6-np.interp(x,grid,y)
            for j in (k,k-1):
                np.maximum.at(pad,j,delta)
        both.append(y+pad+.15)
    return grid,np.array(both)


def integrate(root,i,fun,grid,h):
    p = i/100
    fit = Plan(root,p,'Score').fit(1)
    ref = np.ascontiguousarray(fit[6][:,2:])
    pos,lines,cuts = [0],[],[]
    for w in fit[8]:
        for j in (0,1):
            _,nodes = dense((p+w)/2,fun[j])
            pts = np.unique(np.r_[nodes,grid,p/2,(1+p)/2])
            pts = pts[(pts>=p/2)&(pts<=(1+p)/2)]
            pts = pts[np.r_[True,np.diff(pts)>1e-10]]
            assert abs(pts[0]-p/2)<1e-12 and abs(pts[-1]-(1+p)/2)<1e-12
            for a in MULT:
                f = np.interp(pts,GRID,fun[j])-a*1e-6*np.interp(pts,grid,h[j])
                b = np.diff(f)/np.diff(pts)
                c = f[:-1]-b*pts[:-1]
                lines.append(compose(p,np.c_[c+b,c]))
                cuts.append(len(b))
        pos.append(sum(cuts))
    mat = np.ascontiguousarray(np.vstack(lines))
    assert mat.min()>-.61
    out = np.zeros(len(mat)+1)
    terms = integral(root)(MESH,1024,axes(MESH),p,1,ref,
                           np.array(pos,dtype=np.int32),mat,out)
    pay = np.maximum.reduceat(out[1:],np.r_[0,np.cumsum(cuts)[:-1]])
    return terms,out[0],pay.reshape(12,2,len(MULT))


def build(root):
    signed()
    d,*_ = setup(OLD)
    fun = curves(KNOTS)
    grid,h = spline(fun)
    np.savetxt(root/'splines.csv',np.c_[grid,h.T],delimiter=',',fmt='%.17g',
               header='prior,minus_less_plus,plus_less_minus',comments='')
    with (root/'prices.csv').open('w') as f:
        wr = csv.writer(f,lineterminator='\n')
        wr.writerow(['score','crossings','reference','orbit','common_sign',*MULT])
        for i in BAND:
            terms,z,pay = integrate(root,i,fun,grid,h)
            assert units(F('6.624999')+F(str(z)))==d.ch[i,1][0]
            for j,cols in enumerate(pay):
                for s,row in enumerate(cols):
                    wr.writerow([i,terms,z,j,1-2*s,*row])
            print('Integrated',i,terms,flush=True)
            f.flush()


if __name__=='__main__':
    build(Path(sys.argv[1]))
