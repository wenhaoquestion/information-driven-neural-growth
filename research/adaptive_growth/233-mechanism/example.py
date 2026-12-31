"""A named family of fixed examples. Ordered levels are in fifths."""
import sys
from itertools import product
from charges import SOURCE, BAND, CODES, SIZE, F, csv, fitted, Data, units
from attempts import series
from charges import GATE
from gate import UPPER
from decode209 import LEVELS, gate, entry

PAIRS=list(product(LEVELS,repeat=2))
EXCEPTIONS=sorted(((a,b) for a,b in PAIRS if a*b<0 and min(abs(a),abs(b))==1),
                  key=lambda c:(max(map(abs,c)),c))


def address(band,a,b,k):
    return (a*b<0) ^ (band and (a,b) in EXCEPTIONS[:k])


def signed(i,bit,k):
    assert i in BAND
    length=[4,7,10][min(k,2)]
    return -1 if bit and i<60+length else 1


def decoder(i,bit,third,bits,k):
    if i in BAND:
        return entry(signed(i,bit,k),third,bits)
    return gate(i,-1 if bit else 1,third,bits)


def check(k):
    assert sum(address(True,a,b,k)!=address(False,a,b,k) for a,b in PAIRS)==k
    for i,(a,b) in product(range(1,100),PAIRS):
        bit=address(i in BAND,a,b,k)
        if i in BAND:
            opposite=a*b<0 and (a,b) not in EXCEPTIONS[:k]
            neg=opposite and i<=(63 if k==0 else 66 if k==1 else 69)
        else:
            neg=(i<37) or (37<=i<=63 and a*b<0)
        want=[(u,v) for u,v in PAIRS if max(abs(u),abs(v))<5 or abs(u*v)==25
              or u*v==(-15 if neg else 15)]
        got=[decoder(i,bit,t,bits,k) for t,bits in product(LEVELS,range(4))]
        assert got==want and len(set(got))==24


def bill(k,off,old,lines):
    price=[F(0),F(0)]
    for i in BAND:
        r=s=F('6.625')
        for a,b in PAIRS:
            j=CODES.index((max(abs(a),abs(b)),min(abs(a),abs(b))*(1 if a*b>0 else -1)))
            P,Q,U,V=old[i,j]
            x,y=lines[i,j,signed(i,address(True,a,b,k),k)]
            u,v=CODES[j]
            p=F(i,100)
            both=(P+Q)*F(u*u+v*v,25)-F(2,5)*((u+v)*U+(u-v)*V)
            r+=(both+(P+Q)*(p*x+(1-p)*y))/SIZE[j]
            s+=(both+P*x+Q*y)/SIZE[j]
        price[0]+=r
        price[1]+=s
    redraw,copy=[(a+b)/99 for a,b in zip(off,price)]
    assert redraw>copy
    return redraw,(redraw+copy)/2,copy


def test():
    data=Data()
    fits=fitted(SOURCE)['Gate']
    off=[sum(fits[max(i,100-i)][j] for i in range(1,100) if i not in BAND) for j in (0,2)]
    with (SOURCE/'policy.csv').open() as stream:
        old={(int(r['score']),int(r['code'])):tuple(F(r[c]) for c in 'PQUV')
             for r in csv.DictReader(stream) if r['kind']=='Flag'}
    with open('lines.csv') as stream:
        lines={(int(r['score']),int(r['orbit']),int(r['sign'])):(F(r['pos']),F(r['neg']))
               for r in csv.DictReader(stream)}
    print('Exception order',*EXCEPTIONS)
    print('k redraw half copy gross_micro net_micro_vs_fixed_zero')
    lower=sum(data.lower(i,GATE) for i in BAND)
    for k,(delta,_,_,_) in enumerate(series(data,GATE)[:11]):
        check(k)
        cost=bill(k,off,old,lines)
        assert units(99*cost[1]-sum(off)/2+len(BAND)*UPPER)==lower-delta
        if k==0:
            ref=cost[1]
        gain=(ref-cost[1])*10**6
        print(k,*('%.11f'%v for v in cost),'%.8f %.8f'%(gain,gain-1))
    print('Decoder entries checked',11*99*36*24)
    sys.path.insert(0,str(SOURCE.parent/'197-mechanism'))
    from check_fit import direct
    for i,j,s in [(60,0,-1),(66,3,-1),(69,8,-1),(65,2,1)]:
        P,Q,_,_=old[i,j]
        t=float((F(i,100)+P/(P+Q))/2)
        err=direct(t,s)-list(map(float,lines[i,j,s]))
        diff=abs(err @ [t,1-t])
        print('Alternative fit',i,j,s,'design %.3g conditional %.3g'%(diff,max(abs(err))))
        assert diff<2.e-6 and max(abs(err))<.001


if __name__=='__main__':
    test()
