"""Reprice only the sign sectors where the missing code is the aligned one."""
from measure import np, sys, Path, curves, KNOTS, axes, blocks, P, csv
from witness import LEVELS, lines, ct
from bounds import P as PTR

PAIRS = [(a,b) for a in range(-5,6,2) for b in range(-5,6,2)]


def lower(folder,ref,moments):
    fn = ct.CDLL(str((folder/'sector.so').resolve())).sector
    idx = np.ctypeslib.ndpointer(dtype=np.int32, flags='C_CONTIGUOUS')
    fn.argtypes = [ct.c_int,ct.c_int,PTR,PTR,idx,PTR,ct.c_int,PTR]
    fn.restype = ct.c_longlong
    function = curves(KNOTS)[:4].min(0)
    mats = [next(blocks(function,(P+float(p/(p+q)))/2,True)) for p,q,_,_ in moments]
    mat = np.ascontiguousarray(np.vstack(mats))
    cut = np.cumsum([0,*map(len,mats)],dtype=np.int32)
    assert mat.min()>-.61
    axis = axes(16384)
    with (folder/'sectors.csv').open('w') as f:
        wr = csv.writer(f,lineterminator='\n')
        wr.writerow(['orbit','banned','crossings','reference',*[f'c{k}' for k in range(36)]])
        # Only these three classes can beat the smallest constructive upper.
        for j in (-1,7,8,9):
            k = -1 if j<0 else PAIRS.index(LEVELS[j])
            out = np.zeros(37)
            count = fn(16384,512,axis,np.array(ref,float),cut,mat,k,out)
            if k>=0:
                assert out[1+k]==0
            wr.writerow([j,k,count,*out])
            print('Sector',j,'terminal crossings',count,flush=True)


if __name__=='__main__':
    lower(Path(sys.argv[1]),*lines())
