"""Enumerate possible contenders using concavity, in integer bill units."""
from charges import *
from itertools import product


def compare(d,x):
    v = [d.conditional(i,x) for i in range(50,100)]
    return sum(v)+sum(d.conditional(i,flip(x)) for i in range(51,100)),sum(v[10:20])


def candidates(corner,threshold):
    # Successively interpolate endpoint values. At each step, even the
    # smallest remaining corner must allow the requested upper threshold.
    def descend(prefix,y,t):
        if min(y)>t:
            return
        if len(y)==1:
            yield prefix
            return
        m = SIZE[len(prefix)]
        mid = len(y)//2
        first,last = y[:mid],y[mid:]
        for h in range(m+1):
            z = [a*(m-h)+b*h for a,b in zip(first,last)]
            yield from descend(prefix+(h,),z,t*m)
    yield from descend((),corner,threshold)


def screen(d):
    corners = list(product(*[(0,n) for n in SIZE]))
    vals = [compare(d,x) for x in corners]
    common,inside = zip(*vals)
    target = -min(inside)-FEE
    result = {}
    for name,a,t in [('common',common,0),('outside',[p-q for p,q in vals],target)]:
        options = [x for x in candidates(a,t) if x <= complement(x)]
        keep = []
        for x in options:
            both,band = compare(d,x)
            if (both if name=='common' else both-band)<=t:
                keep.append(x)
        result[name] = keep
        print(name,len(options),len(keep))
    print('Outside ceiling for gain above fee',micro(target))
    return result


def neighbors(x):
    yield x
    for j in range(len(x)):
        for s in (-1,1):
            if 0<=x[j]+s<=SIZE[j]:
                yield x[:j]+(x[j]+s,)+x[j+1:]


def pilot(d,r):
    def cap(x):
        ux=sum(d.upper(i,x) for i in BAND)
        return max((micro(ux-sum(d.lower(i,y) for i in BAND)),y)
                   for y in neighbors(x))
    print('One upper, limiting outside and inside',max((cap(x),x) for x in r['outside']))
    print('Gate alone',cap(GATE))
    for k in range(2):
        pairs = []
        for x in r['common']:
            if k and x>min(flip(x),complement(flip(x))):
                continue
            choices = []
            for y in [x,flip(x)][:k+1]:
                l = sum(d.lower(i,y) for i in BAND)
                dist = count_distance(y,H)
                choices.append((micro(l-sum(d.upper(i,H) for i in BAND)), dist))
            pairs.append((max(choices),x))
        print('H lower',min(pairs),'max distance',max(j[0][1] for j in pairs))


if __name__=='__main__':
    data=Data()
    result=screen(data)
    pilot(data,result)
    import json
    json.dump(result,open(sys.argv[1],'w'))
