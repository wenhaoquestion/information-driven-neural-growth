from charges import *
import json


def series(d,x):
    # Try both address orientations and all prefix lengths of signed use.
    low=sum(d.lower(i,x) for i in BAND)
    best=[None]*19
    base=sum(line[0] for line in d.lines.values())
    t=[0]*12
    for h in range(11):
        if h:
            t = [a+b for a,b in zip(t,d.lines[59+h][1])]
        for a in (x,complement(x)):
            cost = base+dot(t,a)
            changes = sorted(([v,j,-1] if b else [-v,j,1])
                             for j,(m,n,v) in enumerate(zip(a,SIZE,t))
                             for b in [1]*m+[0]*(n-m))
            changes.reverse()
            z=list(a)
            for k in range(19):
                if k:
                    saving,j,sign=changes[k-1]
                    if saving>0:
                        z[j]+=sign
                        cost-=saving
                cand=(low-cost,h,a,tuple(z))
                if best[k] is None or cand[0]>best[k][0]:
                    best[k]=cand
    return best


def test(d,common):
    worst=[None]*19
    examples=[[] for _ in range(19)]
    for x in common:
        v = [series(d,x),series(d,flip(x))]
        for k in range(19):
            top=max(t[k] for t in v)
            examples[k].append((micro(top[0]),*top[1:]))
            if worst[k] is None or top<worst[k]:
                worst[k]=top
    for k,t in enumerate(worst):
        print(k,round(micro(t[0]),6),sum(a[0]<=1 for a in examples[k]),*t[1:])
    for x in sorted(examples[2])[:6]:
        print(x)


if __name__=='__main__':
    test(Data(),[tuple(x) for x in json.load(open(sys.argv[1]))['common']])
