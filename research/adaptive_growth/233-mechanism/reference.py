"""Change the price mesh only on active scores. Replace all four types together."""
from charges import F, SIZE, units, csv, sys, Path, BAND
from polish import OLD, curves, price


def build(out):
    f = curves(OLD)
    with (out/'prices.csv').open('w') as g:
        writer = csv.writer(g,lineterminator='\n')
        writer.writerow(['score','ask','reference','signed_mesh','other_mesh',
                         'signed_crossings','other_crossings','price']+
                        [f'{name}_{j}' for name in ('plus','minus','small','missing')
                         for j in range(12)])
        for i in BAND:
            a = price(out,i/100,1,f,16384,1024)
            b = price(out,i/100,1,f[2:],8192,1024)
            assert a[1]==b[1]
            writer.writerow([i,1,1024,16384,8192,a[0],b[0],a[1],*a[2],*b[2]])
            g.flush()


def replace(d,file):
    with file.open() as f:
        rows=csv.reader(f)
        next(rows)
        for i,row in enumerate(rows,60):
            assert list(map(int,row[:5])) == [i,1,1024,16384,8192] and len(row)==56
            z=units(F(row[7])+F('6.624999'))
            pay=[[units(F(s)/n) for s,n in zip(row[j:j+12],SIZE)] for j in (8,20,32,44)]
            d.ch[i,1]=z,pay
            d.score[i]=min(a-max(sum(c*n for c,n in zip(t,SIZE)) for t in m)
                           for a,m in [d.ch[i,0],d.ch[i,1]])
        assert i==69


if __name__=='__main__':
    build(Path(sys.argv[1]))
