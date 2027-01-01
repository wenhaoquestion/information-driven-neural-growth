"""Check the universal outside score without presuming symmetry of the old rule."""
import csv
import sys
from pathlib import Path
import numpy as np

HERE = Path(__file__).resolve().parent
OLD = HERE.parent/'285-mechanism'
sys.path.insert(0,str(OLD))
from decision import setup, OLD as FEES, PREV, SIZE, units, F, PER, DIV
from rates import different
from paired import C, PAD, curves, KNOTS, GRID, Plan, dense, compose, integral, axes

MIC = PER*DIV
N = np.array(SIZE)
LO,HI = .501,.918
LABELS = ('base','left','right','price','credit')
TOLL = 4096
CREDIT = 512


def maps():
    with (OLD/'offers.csv').open() as f:
        return np.array([list(map(int,r['common'])) for r in csv.DictReader(f)])


def menus(fun):
    # Prove one plus menu works even if the decoder were given the exact code.
    knots = np.unique(np.r_[C.r,(C.r[1:]+C.r[:-1])/2,GRID,LO,HI])
    t = knots[(knots>=LO)&(knots<=HI)]
    ids = np.argmin(abs(C.r-(t[1:]+t[:-1])[:,None]/2),axis=1)
    bound = np.full(3,np.inf)
    for x in (t[:-1],t[1:]):
        upper = x*C.pair[1][ids,0]+(1-x)*C.pair[1][ids,1]+PAD
        lower = np.array([np.interp(x,GRID,row) for row in fun[1:4]])
        bound = np.minimum(bound,(lower-upper).min(1)*1e6)
    assert np.all(bound>[.25,147,.55])
    print('Minimum margins over plus in millionths',np.round(bound,5))


def integrate(root,i,fun):
    p = i/100
    q = int(i==70)
    fit = Plan(root,p,'Score').fit(q)
    ref = np.ascontiguousarray(fit[6][:,2:])
    g,cuts,blocks = [0],[],[]
    for a in fit[8]:
        raw,x = dense((p+a)/2,fun[0])
        all_t = (x[1:]>=p/2)&(x[:-1]<=(1+p)/2)
        lines = compose(p,raw[all_t])
        left,right = lines,lines
        if i==86:
            b,e = 2*LO-p,2*HI-p
            left = compose(p,raw[all_t&(x[:-1]<=LO)])+.15*np.array([1-b,-b])
            right = compose(p,raw[all_t&(x[1:]>=HI)])-.15*np.array([1-e,-e])
        for part in (lines,left,right,lines+TOLL*1e-6,lines-CREDIT*1e-6):
            cuts.append(len(part))
            blocks.append(part)
        g.append(sum(cuts))
    mat = np.ascontiguousarray(np.vstack(blocks))
    assert mat.min()>-.61
    out = np.zeros(len(mat)+1)
    terms = integral(root)(16384,512,axes(16384),p,q,ref,np.array(g,np.int32),mat,out)
    totals = np.maximum.reduceat(out[1:],np.r_[0,np.cumsum(cuts)[:-1]])
    return terms,out[0],totals.reshape(12,-1)


def write(root):
    fun = curves(KNOTS)
    menus(fun)
    with (root/'probes.csv').open('w') as f:
        wr = csv.writer(f,lineterminator='\n')
        wr.writerow(['score','crossings','reference','orbit',*LABELS])
        for i in (70,86):
            terms,z,cols = integrate(root,i,fun)
            for k,row in enumerate(cols):
                wr.writerow([i,terms,z,k,*row])


if __name__=='__main__':
    write(Path(sys.argv[1]))
