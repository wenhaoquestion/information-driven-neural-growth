"""Exact aggregation of the rounded integrals, per member rather than per orbit."""
from outside import *
from common import SCALE
from rates import ceil


def tests(i,X,d,rows):
    z,t = d.ch[i,int(i==70)]
    g = d.gate[i]
    other,U = d.ch[i,int(i!=70)]
    wrong = other-g-sum(n*max(col) for n,col in zip(SIZE,zip(*U)))
    assert wrong>1000*MIC
    distinct = int(different(d,i,X,1).min())*DIV
    base = z-g-sum(v*n for v,n in zip(t[0],SIZE))
    alt = min(z-g-sum(v*n for v,n in zip(col,SIZE)) for col in t[1:])
    assert min(distinct,base+(alt-base)//4)>0
    print(i,'distinct, other common mixture, clue change, plus residual')
    print(*[round(v/MIC,5) for v in (distinct,base+(alt-base)//4,wrong,base)])
    delta = []
    for j,n in enumerate(SIZE):
        k,_,a,b,*r = next(rows)
        assert (int(k),int(b))==(i,j) and z==units(F('6.604999')+F(i==70,50)+F(a))
        raw = [units(F(x)/n) for x in r]
        assert abs(raw[0]-t[0][j])<=units(F('1e-12'))
        delta.append([t[0][j]-w for w in raw])
    lo,hi = [],[]
    for j,(_,left,right,pay,rebate) in enumerate(delta):
        if i==86:
            assert base+min(left,right)>7*MIC
        lo.append((base+pay)//(DIV*TOLL))
        hi.append(ceil(-rebate))
    assert min(lo)>0
    if i==86:
        print('Least tilt excess left and right',*[round((base+min(r[k] for r in delta))/MIC,5) for k in (1,2)])
    print('Minimum code mass',min(lo)/PER)
    return base,lo,hi


def report():
    d,*_ = setup(FEES)
    X = maps()
    assert len(X)==750
    out = []
    with (HERE/'probes.csv').open() as f:
        rows = csv.reader(f)
        next(rows)
        for i in [70,86]:
            out.append(tests(i,X,d,rows))
        assert next(rows,None) is None
    return out


if __name__=='__main__':
    report()
