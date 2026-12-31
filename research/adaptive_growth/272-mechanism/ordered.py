"""Check paid events on raw labels. Also test two responding scores without pruning."""
import os
import sys
import ctypes as ct
from pathlib import Path
import numpy as np

PREV = Path('../260-mechanism').resolve()
sys.path.insert(0,str(PREV))
from events import IDX, LABELS, REV, N, tables, program, evaluate, raw_cost, read, close


def panel_cost(i,q,m,lines):
    active = int(60<=i<=69)
    r = evaluate(i,q,m,lines,active)
    query = 0
    for (a,b),j in zip(LABELS,IDX):
        # Count each physical prediction under its original orientation.
        if a*b<0 and min(abs(a),abs(b))==1 and max(abs(a),abs(b))<=3:
            k = j if i>=50 else REV[j]
            query += sum(m[k,:2])/N[k]
    close(r[2],active*query,1e-12)
    return np.r_[r[:2],query,r[2]]


def run(root):
    here = Path.cwd()
    try:
        os.chdir(PREV)
        lines,old = tables()
        perfect = read('examples.csv')
    finally:
        os.chdir(here)
    scores,examples = read('scores.csv'),read('examples.csv')
    assert len(scores)==990 and len(examples)==10
    fields = ['redraw','copy','query','override']
    for row in scores[scores['fit']=='fixed']:
        i = row['score']
        kind,j,_ = program(i)
        moments = np.array([old[kind,j,k] for k in range(12)])
        r = panel_cost(i,row['clue'],moments,lines)
        close(r,[row[k] for k in fields],1e-12)
    for row in examples:
        t = row['price']
        r = scores[(scores['fit']==row['fit'])&(scores['price']==t)]
        close(r['score'],range(1,100))
        active = (r['score']>=60)&(r['score']<=69)
        close(r['override'],r['query']*active,1e-12)
        close(sum(r['query'][~active])/99,row['negative'],1e-12)
        close([r[k].mean() for k in fields],[row[k] for k in fields],1e-12)
        bill = (r['redraw']+r['copy'])/2+1e-6*(t*r['query']+r['override'])
        close(bill.mean(),row['bill'],1e-12)
        benchmark, = perfect[(perfect['fit']==row['fit'])&(perfect['error']==0)]
        close(row['compulsory_bill'],benchmark['net_half']+(t-1)*1e-6,1e-12)
    print('495 ordered fixed cases and 990 score rows agree, including compulsory price one')
    if not root:
        return
    solve = ct.CDLL(str((root/'grid.so').resolve())).grid
    vector = np.ctypeslib.ndpointer(dtype=np.float64,flags='C_CONTIGUOUS')
    solve.argtypes = [ct.c_int,ct.c_double,ct.c_int,vector,vector]
    solve.restype = None
    for i in (42,64):
        ref = []
        p = program(i)[1]/100
        query,act = raw_cost(lines,i)
        band = int(60<=i<=69)
        for j in range(12):
            k = list(IDX).index(j if i>=50 else REV[j])
            a,b = act[k,band]
            term = (p*a+(1-p)*b)/2+1e-6*query[k]*(4+band)
            ref.append((a/2+term,b/2+term))
        choices = []
        for q in (0,1):
            m = np.zeros((12,4))
            solve(16384,p,q,np.array(ref),m)
            r = panel_cost(i,q,m,lines)
            choices.append((r[:2].mean()+(4*r[2]+r[3])*1e-6,q,r))
        _,q,win = min(choices)
        row, = scores[(scores['fit']=='response')&(scores['price']==4)&(scores['score']==i)]
        assert q==row['clue']
        close(win,[row[k] for k in fields],1e-10)
        print('Full grid',i,'ask',q,'query',round(win[2],9),'override',round(win[3],9))


if __name__=='__main__':
    run(Path(sys.argv[1]) if len(sys.argv)>1 else None)
