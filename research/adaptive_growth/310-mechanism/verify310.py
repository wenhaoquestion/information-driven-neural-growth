"""Independent ordered arithmetic and a second feasible rule using a full grid."""
from itertools import product, combinations
from pathlib import Path
import ctypes as ct
import sys
import numpy as np

D = range(-5,6,2)
CODES = list(product(D,D))
SECTORS = list(product([-1,1],repeat=2))
OLD = Path('../221-mechanism')
P = np.ctypeslib.ndpointer(dtype=np.float64,flags='C_CONTIGUOUS')


def restore(c,sgn):
    a,b = c
    x,y = (a+b)*sgn[0],(a-b)*sgn[1]
    return (x+y)//2,(x-y)//2


def read(path):
    return np.genfromtxt(path,delimiter=',',names=True,dtype=None,encoding='utf8')


def test(folder):
    reps = [c for c in CODES if c[0]>=abs(c[1])]
    members = [{restore(c,s) for s in SECTORS} for c in reps]
    assert set.union(*members)==set(CODES) and sum(map(len,members))==36
    ix = np.array([next(j for j,m in enumerate(members) if c in m) for c in CODES])
    N = np.bincount(ix)
    U = read(OLD/'panel.csv')['gate_upper'][85]
    data = read('columns.csv')
    grid = data[data['mesh']==16384]
    skip,buy = grid[:12],grid[12:]
    assert not skip['ask'].any() and buy['ask'].all()
    assert (6.624999+buy[0]['reference']-sum(buy['free'])-U)*1e6>3997
    total = 6.604999+skip[0]['reference']-U
    base = (skip['free']/N)[ix]
    def replace(name):
        a = np.tile(base,(36,1))
        np.fill_diagonal(a,0 if name is None else (skip[name]/N)[ix])
        return (total-a.sum(axis=1))*1e6
    left,right = (min(replace(k)) for k in ('left','right'))
    assert left>7.5178 and right>25.1022
    direct = min(replace('pay4'))
    assert direct<0
    rate = max(min(replace(k))/int(k[3:]) for k in grid.dtype.names if k.startswith('pay'))
    assert rate>.00067422 and min(replace('pay4096'))/4096>.00045412
    print('Ordered tilt and best mass floors',round(left,5),round(right,5),round(rate,8))

    # Work with actual deletions in each of four physical orientations.
    data = np.loadtxt('sectors.csv',delimiter=',',skiprows=1)
    sector = {}
    for row in data:
        j,k = map(int,row[:2])
        if j>=0:
            assert CODES[k]==reps[j] and row[4+k]==0
        sector[j] = (6.604999+row[3]-sum(row[4:])-U)*1e6
    singles = replace(None)
    survivors = []
    for k,c in enumerate(CODES):
        if singles[k]>60:
            continue
        j = ix[k]
        assert j in sector
        vals = [sector[j] if restore(reps[j],s)==c else sector[-1] for s in SECTORS]
        singles[k] = max(singles[k],sum(vals)/4)
        if singles[k]<54:
            survivors.append(c)
    assert set(survivors)==members[8] and min(singles)>51.8626
    assert min(singles[ix!=8])>55.87
    for a,b in combinations(survivors,2):
        vals = [sector[8] if restore(reps[8],s) in (a,b) else sector[-1] for s in SECTORS]
        assert sum(vals)/4>105
    print('Only possible cheapest singletons in fifths',survivors)

    # Use an unpooled 2048-square computation and independent erf axes.
    frame = read(OLD/'policy.csv')
    rows = frame[(frame['kind']=='Gate')&(frame['score']==86)]
    pos,neg = rows['new_pos'],rows['new_neg']
    mean = .86*pos+.14*neg
    ref = np.column_stack(((pos+mean)/2,(neg+mean)/2))
    fn = ct.CDLL(str((folder/'grid.so').resolve())).grid
    fn.argtypes = [ct.c_int,ct.c_double,ct.c_int,P,P]
    fn.restype = None
    def evaluate(j):
        A = ref.copy()
        if j>=0:
            A[j] += 100
        m = np.zeros((12,4))
        fn(2048,.86,0,A,m)
        p,q,u,v = m.T
        if j>=0:
            assert p[j]+q[j]==0
        assert abs(p.sum()+q.sum()-1)<1e-11
        a,b = np.array(reps).T/5
        loss = 2+(p+q)@((a*a+b*b)/2)-(u+v)@a-(u-v)@b
        new = 2+p@ref[:,0]+q@ref[:,1]
        return .605+2*loss+new
    free = evaluate(-1)
    alt = evaluate(8)
    cap = ((3*free+alt)/4+2e-7-U)*1e6
    assert cap<55.87
    print('Independent full-grid upper above common reference',round(cap,5))


if __name__=='__main__':
    test(Path(sys.argv[1]))
