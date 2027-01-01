"""Price arbitrary old assignments with full disclosure of the ordered pair."""
from pathlib import Path
import csv
import sys
import numpy as np

HERE = Path(__file__).resolve().parent
ROOT = HERE.parent
KNOTS = ROOT/'197-mechanism'
sys.path.insert(0,str(KNOTS))
from sharpen import curves, dense, GRID
from linked import Plan, compose, C, COST, axes
from floor import integral
from certify import PAD

P = .86
LO,HI = .501,.918
FEES = (4,1024,2048,4096,8192,12288,16384,32768)
FIELDS = ['free','left','right',*[f'pay{b}' for b in FEES]]


def tables(fun):
    # One policy chosen at the nearer original knot throughout each half.
    points = np.unique(np.r_[GRID,C.r,.5*(C.r[1:]+C.r[:-1]),LO,HI])
    t = points[(points>=LO)&(points<=HI)]
    idx = np.abs((t[1:]+t[:-1])[:,None]/2-C.r).argmin(1)
    a,b = C.pair[1][idx].T
    margin = np.full(3,np.inf)
    for x in (t[:-1],t[1:]):
        line = a*x+b*(1-x)+PAD
        alt = np.array([np.interp(x,GRID,row) for row in fun[1:4]])
        margin = np.minimum(margin,(alt-line).min(1)*1e6)
    assert np.all(margin>[.26,147.44,.55])
    print('Minimum menu gaps in millionths',np.round(margin,6))


def blocks(family,center,q):
    chords,t = dense(center,family)
    def select(lo,hi):
        keep = (t[:-1]<=hi)&(t[1:]>=lo)
        assert np.any(keep) and t[:-1][keep].min()<=lo and t[1:][keep].max()>=hi
        return compose(P,chords[keep])
    lines = select(P/2,(P+1)/2)
    yield lines
    if q:
        return
    # Under a one-code hypothesis the tilt has nonpositive assigned mean.
    for y,sign,part in [(LO,1,select(P/2,LO)),(HI,-1,select(HI,(P+1)/2))]:
        k = 2*y-P
        yield part+.15*sign*np.array([1-k,-k])
    for b in FEES:
        yield lines+b*1e-6


def columns(folder,family,q,mesh,coarse):
    fit = Plan(folder,P,'Score').fit(q)
    ref = np.ascontiguousarray(fit[6][:,2:])
    starts,ends,parts = [0],[0],[]
    for a in fit[8]:
        for rows in blocks(family,(P+a)/2,q):
            parts.append(rows)
            ends.append(ends[-1]+len(rows))
        starts.append(ends[-1])
    A = np.ascontiguousarray(np.vstack(parts))
    assert A.min()>-.61 and len(starts)==13
    out = np.zeros(len(A)+1)
    boxes = integral(folder)(mesh,coarse,axes(mesh),P,q,ref,np.array(starts,np.int32),A,out)
    values = np.maximum.reduceat(out[1:],ends[:-1]).reshape(12,-1)
    return boxes,out[0],values


def run(folder):
    fun = curves(KNOTS)
    tables(fun)
    # Take the best type at each knot BEFORE chording. The true cost with
    # freely chosen contents is concave. No assumption of a plus decoder.
    free = fun[:4].min(0)
    assert (fun[0]-free)[430:931].max()>1e-4
    print('Largest plus versus free lower-knot gap',round((fun[0]-free)[430:931].max()*1e6,6))
    with (folder/'columns.csv').open('w') as f:
        writer = csv.writer(f,lineterminator='\n')
        writer.writerow(['mesh','coarse','ask','crossings','reference','orbit',*FIELDS])
        for mesh,coarse in ((8192,256),(16384,512)):
            for q in (0,1):
                boxes,z,vals = columns(folder,free,q,mesh,coarse)
                for j,row in enumerate(vals):
                    writer.writerow([mesh,coarse,q,boxes,z,j,*row,*(['']*(len(FIELDS)-len(row)))])
                print('Grid, clue, terminal crossings',mesh,q,boxes,flush=True)


if __name__=='__main__':
    run(Path(sys.argv[1]))
