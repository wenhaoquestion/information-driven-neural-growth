"""Refine selected positive-part integrals at the pinned reference price."""
from charges import F, SIZE, units, csv, sys, Path
from gate import OLD
from refine import price
from sharpen import curves


def build(out):
    functions = curves(OLD)
    for file,idx,q,start,n in [('tail.csv',90,0,2,16384),('band.csv',60,1,0,32768)]:
        block(out/file,idx,q,start,n,functions)


def block(file,idx,q,start,n,functions):
    with file.open('w') as f:
        w=csv.writer(f,lineterminator='\n')
        w.writerow(['score','ask','offset','mesh','crossings','price']+
                   [f'column{j}_{k}' for j in (0,1) for k in range(12)])
        for i in range(idx,idx+10):
            result=price(file.parent,i/100,q,functions[start:start+2],n,512)
            w.writerow([i,q,start,n,*result[:2],*result[2]])


def patch(d,file):
    with file.open() as f:
        rows=csv.reader(f)
        next(rows)
        for row in rows:
            i,q,k,n=map(int,row[:4])
            z,p=d.ch[i,q]
            assert z==units(F(row[5])+F('6.604999')+F(q,50))
            for b in (0,1):
                v=[units(F(s)/size) for s,size in zip(row[6+12*b:18+12*b],SIZE)]
                assert len(v)==12 and all(a<=b0+units(F('1e-12')) for a,b0 in zip(v,p[k+b]))
                p[k+b]=v
            d.score[i]=min(a-max(sum(c*n for c,n in zip(t,SIZE)) for t in m)
                           for a,m in [d.ch[i,0],d.ch[i,1]])


if __name__=='__main__':
    build(Path(sys.argv[1]))
