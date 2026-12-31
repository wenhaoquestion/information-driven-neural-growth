"""Expand the aligned maps on raw labels and check old fits without pooling."""
from pathlib import Path
import ctypes as ct
import sys
import numpy as np
from check import IDX, LABELS, N, REV, close, read


def tables():
    raw = read('lines.csv')
    lines = {(r['kind'],r['score'],r['code'],r['sign']):(r['pos'],r['neg']) for r in raw}
    fits = read('../221-mechanism/policy.csv')
    old = {(r['kind'],r['score'],r['code']):[r[key] for key in 'PQUV'] for r in fits}
    return lines,old


def program(i):
    band = 60<=i<=69
    flip = -1 if i<50 else 1
    return ('Flag' if band else 'Gate'),max(i,100-i),flip


def raw_cost(lines,i):
    kind,j,sgn = program(i)
    event,actions = [],[]
    for (a,b),k in zip(LABELS,IDX):
        off = a*b<0
        on = off and abs(a)+abs(b)>4
        event.append(on!=off)
        code = k if sgn==1 else REV[k]
        def rule(bit):
            flip = sgn*(-1 if bit else 1)
            if abs(i-50)>13 and not 60<=i<=69:
                flip = 1
            return lines[kind,j,code,flip]
        actions.append([rule(off),rule(on)])
    return np.array(event),np.array(actions)


def evaluate(i,q,rows,lines,prob):
    hit,vals = raw_cost(lines,i)
    u = np.array(LABELS)/5
    a,b = u[:,0],u[:,1]*program(i)[2]
    k = IDX if i>=50 else np.array(REV)[IDX]
    P,Q,R,S = (rows[k]/N[k,None]).T
    orig = 6.605+.02*q+sum((a*a+b*b)*(P+Q)-2*(abs(a+b)*R+abs(a-b)*S))
    p = program(i)[1]/100
    X,Y = (vals[:,0]*(1-prob)+vals[:,1]*prob).T
    return np.array([orig+sum((P+Q)*(p*X+(1-p)*Y)),orig+sum(P*X+Q*Y),
                     prob*sum((P+Q)[hit])])


def check(root):
    lines,old = tables()
    panel = read('panel.csv')
    fixed = panel[panel['fit']=='fixed']
    for r in fixed:
        i = r['score']
        kind,j,sgn = program(i)
        m = np.array([old[kind,j,k] for k in range(12)])
        prob = 1-r['error'] if 60<=i<=69 else r['error']
        cost = evaluate(i,r['ask'],m,lines,prob)
        close(cost,[r[k] for k in ['redraw','copy','fire']],1e-12)
    print('Rebuilt',len(fixed),'fixed scores on 36 ordered entries')
    t = fixed[fixed['error']==.01]
    inside = (t['score']>=60)&(t['score']<=69)
    effect = t['on_minus_off_micro']
    miss,wrong = -effect[inside].sum()/99,effect[~inside].sum()/99
    fees = (t['fire'][~inside].sum()/.01-t['fire'][inside].sum()/.99)/99
    print('Fixed slope in millionths',*[round(v,7) for v in (miss,wrong,fees)])
    # One false-positive and one false-negative case. Enumerate every
    # calibration bin independently of the adaptive tree, with both clues.
    grid = ct.CDLL(str((root/'grid.so').resolve())).grid
    vector = np.ctypeslib.ndpointer(dtype=np.float64,flags='C_CONTIGUOUS')
    grid.argtypes = [ct.c_int,ct.c_double,ct.c_int,vector,vector]
    grid.restype = None
    for i,prob in [(42,.01),(64,.99)]:
        kind,j,sgn = program(i)
        p = j/100
        r, = panel[(panel['fit']=='response')&(panel['score']==i)&(panel['error']==.01)]
        hit,act = raw_cost(lines,i)
        ref = []
        for k in range(12):
            h = list(IDX).index(k if sgn==1 else REV[k])
            x,y = np.average(act[h],axis=0,weights=[1-prob,prob])
            shift = (p*x+(1-p)*y)/2+prob*1e-6*hit[h]
            ref.append((x/2+shift,y/2+shift))
        opt = []
        for q in (0,1):
            m = np.zeros((12,4))
            grid(16384,p,q,np.array(ref),m)
            value = evaluate(i,q,m,lines,prob)
            opt.append((value[:2].mean()+1e-6*value[2],q,value))
        _,ask,best = min(opt)
        assert ask==r['ask']
        close(best,[r[k] for k in ['redraw','copy','fire']],1e-10)
        print('Full grid agrees at score',i,'ask',ask,'fire',round(best[2],10))


if __name__=='__main__':
    check(Path(sys.argv[1]))
