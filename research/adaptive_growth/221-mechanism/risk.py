"""Check old assignments without pruning and new risks at their induced priors."""
from pathlib import Path
import sys
import ctypes as ct
import numpy as np

sys.path.insert(0, str(Path('../197-mechanism').resolve()))
from check_fit import direct, load
from linked import P, axes


def audit(root):
    rows = load(root/'policy.csv')
    ref = load('../197-mechanism/fixed.csv')
    grid = ct.CDLL(str((root/'grid.so').resolve())).grid
    grid.argtypes = [ct.c_int, ct.c_double, ct.c_int, P, P]
    grid.restype = None
    for i, name, source in ((64,'Flag','Pair'),(96,'Gate','Score')):
        data = rows[(rows['kind']==name) & (rows['score']==i)]
        saved = ref[(ref['kind']==source) & (ref['score']==i)]
        prices = np.ascontiguousarray(np.c_[saved['ref_pos'],saved['ref_neg']])
        t = np.zeros((12,4))
        grid(16384,i/100,int(i<=82),prices,t)
        err = np.max(abs(t-np.stack([data[k] for k in 'PQUV'],axis=1)))
        print('Full grid',name,i,'maximum moment error %.3g' % err,flush=True)
        assert err < 1.e-10
    # Numerical diagnostic using the earlier signed envelope at these priors.
    pure = ct.CDLL(str((root/'envelope.so').resolve())).pure
    pure.argtypes = [ct.c_int,P,ct.c_double,P]
    pure.restype = ct.c_long
    bound = np.zeros(2)
    widest = mismatch = 0
    for row in rows:
        t = row['design']
        pure(8192,axes(8192),t if row['table']==1 else 1-t,bound)
        expected = t*row['new_pos']+(1-t)*row['new_neg']
        widest = max(widest,bound[1]-bound[0])
        mismatch = max(mismatch,abs(expected-bound[1]))
        assert bound[0]-1.e-10 <= expected <= bound[1]+1.e-10
    print('Signed envelopes',len(rows),'max width %.3g, upper error %.3g' % (widest,mismatch))
    # Independent midpoint rule with all 24 outputs at selected priors.
    for name,i in [('Gate',50),('Gate',63),('Flag',64),('Gate',96)]:
        r = rows[(rows['score']==i) & (rows['kind']==name)]
        for k in [0,6,9]:
            t = (i/100+r[k]['P']/(r[k]['P']+r[k]['Q']))/2
            err = direct(t,r[k]['table'])-[r[k]['new_pos'],r[k]['new_neg']]
            diff = abs(err @ [t,1-t])
            print(name,i,k,'design %.3g conditional %.3g' % (diff,max(abs(err))))
            assert diff < 2.e-6 and max(abs(err)) < .001


if __name__=='__main__':
    audit(Path(sys.argv[1]))
