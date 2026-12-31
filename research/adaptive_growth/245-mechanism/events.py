"""Reconstruct physical masks, charges and example bills on ordered inputs."""
from fractions import Fraction as Q
from pathlib import Path
import ctypes as ct
import json
import sys
import numpy as np
import numpy.lib.recfunctions
from verify import OLD, IDX, LABELS, N, close, maps, read
from example import address


def decisions():
    cases = np.array([[(60<=i<70 and a*b<0 and min(abs(a),abs(b))==1
                        and max(abs(a),abs(b))<=3) for a,b in LABELS]
                      for i in range(1,100)])
    actual = np.array([[address(60<=i<70,a,b,6)!=address(False,a,b,6)
                        for a,b in LABELS] for i in range(1,100)])
    assert np.array_equal(cases,actual)
    assert np.array_equal(cases.sum(axis=1),[0]*59+[6]*10+[0]*30)
    null = Q(int(cases.sum()),cases.size)
    gross = Q('1.040335751982836')-1
    assert null==Q(5,297) and gross/null==Q('2.3959436677804584')
    assert gross*99/10==Q('0.3993239446300764')
    print('Uniform control',null,'ordered comparisons',cases.size,'triggers',cases.sum())
    print('Exceptions',*[c for c,hit in zip(LABELS,cases[59]) if hit])
    return cases


def masks():
    receipt = json.loads(Path('witness.json').read_text())
    labels = np.cumsum(np.eye(12,dtype=int)[IDX],axis=0)[np.arange(36),IDX]-1
    total = 0
    for side,field in [('lower','fixed_rates'),('upper','relaxed_coefficients')]:
        rate = np.array(receipt[field])[IDX]
        rec = receipt[side]
        for row in [rec['limiting']]+[v['retained'] for v in rec['points'].values()]:
            x = maps(np.array([list(map(int,row['outside']))]))[0]
            y = x.copy()
            for j,k in row['flip']:
                y[(IDX==j)&(labels==k)] ^= True
            fires = np.vstack([x!=y if 60<=i<=69 else np.zeros(36,bool) for i in range(1,100)])
            assert np.sum(fires)==len(row['flip'])*10<=60
            assert np.array_equal(fires[59:69],np.broadcast_to(x!=y,(10,36)))
            close(sum(rate[x!=y]),row['coefficient'],1e-14)
            total += 1
    print('Aligned masks',total,'each held across the 10 scores')


def evaluate(rows,i,hit,xy):
    # Expand all 36 old predictions. Restore each coordinate's sign and
    # order before charging both visits. xy holds conditional new costs.
    assert np.array_equal(rows['orbit'],range(12))
    a,b = np.asarray(LABELS).T/5
    P,Q,U,V = [rows[s][IDX]/N[IDX] for s in 'PQUV']
    close(sum(P)+sum(Q),1,1e-12)
    old = (P+Q)*(a*a+b*b)-2*(abs(a+b)*U+abs(a-b)*V)
    X,Y = xy[IDX].T
    original = 6.605+.02*rows['ask'][0]+sum(old)
    redraw = np.sum((P+Q)*(i*X+(100-i)*Y)/100)
    copy = np.sum(P*X+Q*Y)
    return np.array([original+redraw,original+copy,sum((P+Q)[hit])])


def test(root):
    flags = decisions()
    masks()
    fits = read('fits.csv')
    prev = read('../221-mechanism/policy.csv')
    new = read(OLD/'lines.csv')
    lines = {}
    off = np.zeros(3)
    for i in range(1,100):
        if 60<=i<=69:
            choice = []
            for j in range(12):
                members = np.where(IDX==j)[0]
                signs = [1 if flags[i-1,k] or LABELS[k][0]*LABELS[k][1]>0 else -1
                         for k in members]
                assert len(set(signs))==1
                r, = new[(new['score']==i)&(new['orbit']==j)&(new['sign']==signs[0])]
                choice.append([r['pos'],r['neg']])
            lines[i] = np.array(choice)
        else:
            a = max(i,100-i)
            q = prev[(prev['score']==a)&(prev['kind']=='Gate')].copy()
            q = np.lib.recfunctions.rename_fields(q,{'code':'orbit'})
            off += evaluate(q,a,flags[i-1],np.c_[q['new_pos'],q['new_neg']])
    before = off.copy()
    for i in lines:
        q = prev[(prev['score']==i)&(prev['kind']=='Flag')].copy()
        q = np.lib.recfunctions.rename_fields(q,{'code':'orbit'})
        before += evaluate(q,i,flags[i-1],lines[i])
    before /= 99
    close(before[2],.02117205285781692,1e-14)
    for row in read('examples.csv'):
        t = row['toll']
        total = off.copy()
        for i in lines:
            opts = []
            for q in (0,1):
                r = fits[(fits['score']==i)&(fits['toll']==t)&(fits['ask']==q)]
                v = evaluate(r,i,flags[i-1],lines[i])
                opts.append((v[:2].mean()+t*1e-6*v[2],v,r))
            idx = int(opts[1][0]<opts[0][0])
            assert np.all(opts[idx][2]['chosen']==1) and np.all(opts[1-idx][2]['chosen']==0)
            total += opts[idx][1]
        total /= 99
        if t==0:
            zero = total
        def bill(v):
            return v[:2].mean()+1.e-6*(1+t*v[2])
        close(total,[row[k] for k in ['redraw','copy','fire']],1.e-12)
        close([bill(total),bill(before),bill(zero)],
              [row[k] for k in ['charged_half','original_charged','zero_fit_charged']],1.e-12)
    print('Original example firing %.10f'%before[2], 'all 140 clue branches checked')
    if root is not None:
        grid = ct.CDLL(str((root/'grid.so').resolve())).grid
        vector = np.ctypeslib.ndpointer(dtype=np.float64,flags='C_CONTIGUOUS')
        grid.argtypes = [ct.c_int,ct.c_double,ct.c_int,vector,vector]
        grid.restype = None
        # Separate uniform-grid minimization at the requested toll.
        i = 64
        x,y = lines[i].T
        toll = 1.e-6*np.array([np.any(flags[i-1,IDX==j]) for j in range(12)])
        ref = np.c_[.82*x+.18*y+toll,.32*x+.68*y+toll]
        result = np.zeros((12,4))
        grid(16384,.64,1,ref,result)
        saved = fits[(fits['score']==i)&(fits['toll']==1)&(fits['ask']==1)]
        error = np.max(abs(result-np.stack([saved[k] for k in 'PQUV'],axis=1)))
        assert error<1.e-10,error
        print('Unpruned score 64 maximum moment discrepancy %.3g'%error)


if __name__=='__main__':
    test(Path(sys.argv[1]) if len(sys.argv)>1 else None)
