"""Check actual rounded fits, old encoding, the released control and public arithmetic."""
import csv
from fractions import Fraction as F
from hashlib import sha256
from itertools import combinations, product
import json
from pathlib import Path
import re
from policy import GRID, M, WIRE, nearest, fit, loss, first, tent, exit_cost

HERE = Path(__file__).resolve().parent


def pins():
    items = re.findall(r'\]\((\.\.[^)]*)\) \| (\w{64})',(HERE/'PROTOCOL.md').read_text())
    assert len(items)==5
    for name,h in items:
        assert sha256((HERE/name).read_bytes()).hexdigest()==h


def menus(old,grid):
    # Literal feasible predictions before enforcing the prescribed fit.
    groups = [{(z,s*z) for z in grid} for s in (1,-1)]
    for dest,src,s in product(range(2),range(2),(1,-1)):
        groups.append({p for p in product(grid,repeat=2) if p[dest]==s*old[src]})
    return groups


def control():
    a,k,e = F(1,3),F(2,3),F(1,10**30)
    grid = (-F(1),-a,a,F(1))
    cases = set(grid)|{-5,5}|{z+t for z,t in product((-k,0,k),(-e,0,e))}
    assert len(cases)==15
    different = 0
    for old in product(grid,repeat=2):
        groups = menus(old,grid)
        least = next(n for n in range(4,11) if any(len(set.union(*c))==16
                     for c in combinations(groups,n)))
        assert least==(6 if abs(old[0])==abs(old[1]) else 4)
        for x,y in product(cases,repeat=2):
            cost,route,pair = fit(old,x,y,WIRE,grid)
            assert route[0]!='buy'
            a,b = nearest(x,grid),nearest(y,grid)
            # Recover the earlier construction separately. Positive relative
            # sign priority in the new protocol may change a tied prediction.
            if abs(a)==abs(b):
                s = b/a
                z = nearest((x+s*y)/2,grid)
                assert (z,s*z)==(a,b)
            else:
                assert abs(old[0]) in (abs(a),abs(b))
            assert cost==loss(F(x),F(y),(a,b))+WIRE
            different += pair!=(a,b)
    print('four-level fits',3600,'different equal-cost ties',different)
    parent = HERE/'../138-mechanism'
    single = json.loads((parent/'bills.json').read_text())['Single']
    low,high = map(F,single['losses']['initial'])
    c,fixed = F(7,550),F('.605')
    for factor in (F(3,2),F(2)):
        left,right = (3*d+factor*c+fixed for d in (low,high))
        print('four levels',factor,'clue charges',float(left),float(right))
    assert F('.08213162') < F('5.19057481797')-right
    with (parent/'risks.csv').open() as stream:
        rows = list(csv.DictReader(stream))
    for n in (48,96):
        risks = {F(r['prior']):F(r['pair_'+str(n)]) for r in rows}
        total = fixed
        for count in (1,2):
            ask = []
            for i in range(1,100):
                p = F(i,100)
                w = F('.28')+F('.44')*p
                no = count*risks[p]
                yes = F('.02')+count*(w*risks[F('.72')*p/w]+(1-w)*risks[F('.28')*p/(1-w)])
                if yes<no:
                    ask.append(i)
                total += min(no,yes)/99
            assert ask==([] if count==1 else list(range(19,82)))
        assert F('5.10522730')<total<F('5.10522732')
        print(n,'nodes, optimized four-level estimate',float(total))


def six():
    e = F(1,10**30)
    cases = set(GRID)|{-5,5}|{F(i,5)+t for i,t in product(range(-4,5,2),(-e,0,e))}
    allpairs = set(product(GRID,repeat=2))
    values = {}
    for x,y in product(cases,repeat=2):
        ordinary = nearest(x),nearest(y)
        table = {p:loss(F(x),F(y),p) for p in allpairs}
        base = table[ordinary]
        distinct = min(val for (a,b),val in table.items() if abs(a)!=abs(b))
        assert 2*(distinct-base)==exit_cost(x,y)
        premium = (F('.004'),F('.003'),F('.002'))
        a,b = first(x,y,premium)
        surcharge = premium[M.index(abs(a))] if abs(a)==abs(b) else 0
        expected = min(2*table[ordinary]+(premium[M.index(abs(ordinary[0]))]
                       if abs(ordinary[0])==abs(ordinary[1]) else 0),2*distinct)
        assert 2*table[a,b]+surcharge==expected
        values[x,y] = base,table
    maxima = {}
    for old in product(GRID,repeat=2):
        groups = menus(old,GRID)
        possible = set.union(*groups)
        equal = abs(old[0])==abs(old[1])
        assert len(possible)==(28 if equal else 36)
        maximum = 0
        for (x,y),(base,table) in values.items():
            paid,route,pair = fit(old,x,y)
            minimum = min(table[p] for p in possible)
            assert pair in possible and paid==minimum+WIRE
            assert minimum-base==tent(old,x,y)
            assert (route[0]=='single')==any(table[p]==minimum for p in groups[0]|groups[1])
            maximum = max(maximum,minimum-base)
        maxima[abs(old[0]) if equal else 0] = maximum
    assert [maxima[x] for x in (0,*M)]==list(map(F,('0','.08','.16','.08')))
    for m,x,y in [(M[0],2,M[1]),(M[1],2,0),(M[2],M[1],0)]:
        old = (-m,m)
        tie = WIRE+tent(old,x,y)
        assert fit(old,x,y,tie)[1][0]!='buy'
        assert fit(old,x,y,tie-e)[1][0]=='buy'
        assert fit(old,x,y,tie+e)[1][0]!='buy'
    assert first(0,0,(0,0,0))==(M[0],M[0])
    assert first(F('.399'),F('.399'),(F('.0008'),0,0))==(M[0],M[0])
    assert first(-F('.399'),0,(F('.001'),0,0))==(-M[1],-M[0])
    print(len(values)*36,'six-level fits with exact costs and signs, maxima',maxima)


if __name__=='__main__':
    pins()
    control()
    six()
