"""Joint bounds for all Hamming radii. Exact integer comparisons until display."""
import csv
import json
import sys
from itertools import product
from pilot import compare, candidates
from attempts import series
from polish import patch
from reference import replace
from charges import (Data, HERE, Path, BAND, SIZE, H, GATE, FEE, micro, dot,
                     count_distance, complement, flip)


def key(x):
    return ''.join(map(str,x))


def prices(d):
    # With the new reference, a skipped clue cannot improve the band
    # floor. Plus dominates both nonsigned types on every code.
    low = {}
    for i in BAND:
        z,t = d.ch[i,1]
        a,b,c,e = t
        assert all(u>=max(v,w) for u,v,w in zip(a,c,e))
        skip,s = d.ch[i,0]
        assert skip-sum(max(col)*n for col,n in zip(zip(*s),SIZE)) > z-dot(a,SIZE)
        low[i] = (z-dot(a,SIZE),[x-y for x,y in zip(a,b)])
    for lines in [low,d.lines]:
        assert all(dot(SIZE,v)>0 for _,v in lines.values())
        assert all(all(b>a for a,b in zip(lines[i][1],lines[i+1][1]))
                   for i in range(60,69))
    return low


def prefixes(lines):
    # A minus table on one address can help only on a prefix.
    acc = [0]*12
    for i in BAND:
        acc = [a+b for a,b in zip(acc,lines[i][1])]
        yield tuple(acc)


def best_inside(x, sums, fixed):
    # Keep one outside labeling. For each prefix take the most favorable
    # k changes of its 36 individual entries, including partial orbits.
    best = [fixed]*19
    for v in sums:
        for a in (x,complement(x)):
            price = fixed+dot(a,v)
            savings = []
            for j,w in enumerate(v):
                if w>0:
                    savings.extend([w]*a[j])
                elif w<0:
                    savings.extend([-w]*(SIZE[j]-a[j]))
            savings.sort(reverse=True)
            for k in range(19):
                if 0<k<=len(savings):
                    price -= savings[k-1]
                best[k] = min(best[k],price)
    return best


def screen(d,cut):
    # Keep both regions, including any self-complementary counts.
    corners = list(product(*[(0,n) for n in SIZE]))
    all_cost, active = zip(*(compare(d,x) for x in corners))
    outer = [a-b for a,b in zip(all_cost,active)]
    target = -min(active)-cut
    common = [x for x in candidates(all_cost,0) if x<=complement(x)]
    outside = [x for x in candidates(outer,target) if x<=complement(x)]
    return common,outside,target


def limits(d,common):
    keep = []
    for x in common:
        if compare(d,x)[0]<=0:
            keep.append(x)
    choices = [tuple(max(a,b) for a,b in zip(series(d,x),series(d,flip(x))))
               for x in keep]
    return keep,[min(col) for col in zip(*choices)], [sum(v[0]<=FEE for v in col)
                                                      for col in zip(*choices)]


def bounds(root):
    d=Data(root)
    patch(d,root/'tail.csv')
    replace(d,root/'prices.csv')
    low = prices(d)
    sums = list(prefixes(low))
    fixed = sum(v for v,_ in low.values())
    cut = 85*FEE//100
    common,outside,target = screen(d,cut)
    keep,lo,fail = limits(d,common)
    gate_upper = sum(d.gate[i] for i in BAND)
    upper = [None]*19
    live = []
    for x in outside:
        total,inside = compare(d,x)
        extra = total-inside
        if extra>target:
            continue
        live.append(x)
        use = min(gate_upper-extra, sum(d.upper(i,x) for i in BAND))
        for k,v in enumerate(best_inside(x,sums,fixed)):
            pair = (use-v,key(x))
            if upper[k] is None or pair>upper[k]:
                upper[k]=pair
    gross = []
    for k,(v,h,x,y) in enumerate(lo):
        assert count_distance(x,y)<=k
        b,z=upper[k]
        if k==0:
            v=b=0
        else:
            b=max(cut,b)
        assert v<=b
        gross.append((k,micro(max(0,v)),micro(b),fail[k],h,key(x),key(y),z))
    return dict(common_interpolation=len(common),common=len(keep),
                outside_interpolation=len(outside),outside=len(live),
                outside_limit=micro(target),threshold=micro(cut),
                common_vectors=list(map(key,keep)),outside_vectors=list(map(key,live))),gross


if __name__=='__main__':
    root=Path(sys.argv[1])
    receipt,rows=bounds(root)
    with (root/'screen.json').open('w') as stream:
        json.dump(receipt,stream,indent=2)
        stream.write('\n')
    with (root/'bounds.csv').open('w') as stream:
        w=csv.writer(stream,lineterminator='\n')
        w.writerow('k lower_micro upper_micro uncertified prefix outside inside converse'.split())
        w.writerows(rows)
    print({k:v for k,v in receipt.items() if not isinstance(v,list)})
    for row in rows:
        print(*row)
