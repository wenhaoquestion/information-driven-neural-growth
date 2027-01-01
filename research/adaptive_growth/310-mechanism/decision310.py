"""Exact combinations of decimal receipts. All gaps below are in millionths."""
from witness import (F, SIZE, LEVELS, MICRO, UPPER, FIX, gate_upper, Path, csv, sys, HERE)


def rows(name):
    with (HERE/name).open() as f:
        return list(csv.DictReader(f))


def floored(x,n):
    return (x*10**n//1)/10**n


def test(mesh,out):
    U = gate_upper()
    data = [r for r in rows('columns.csv') if int(r['mesh'])==mesh]
    def base(q):
        t = [r for r in data if int(r['ask'])==q]
        assert [int(r['orbit']) for r in t]==list(range(12))
        assert len({r['reference'] for r in t})==1
        b = FIX+F(q,50)+F(t[0]['reference'])-F(1,MICRO)
        return (b-sum(F(r['free']) for r in t)-U)*MICRO,t
    d,t = base(0)
    ask,_ = base(1)
    def gap(j,key):
        alt = F(t[j][key]) if key else 0
        return d+(F(t[j]['free'])-alt)*MICRO/SIZE[j]
    def worst(key):
        return min(gap(j,key) for j in range(12))
    left,right = worst('left'),worst('right')
    print('Mesh, unpriced, ask, left, right, omit (rounded down)',
          mesh,*[floored(x,6) for x in (d,ask,left,right,worst(None))])
    if mesh==8192:
        assert left<0
        return
    assert min(left,right)>F('7.51') and worst(None)>F('25.10')
    assert ask>3997 and d>F('-1.98266')
    assert worst('pay4')<0
    with (out/'prices.csv').open('w') as f:
        wr = csv.writer(f,lineterminator='\n')
        wr.writerow(['probe','least_gap','excess_at_four','mass_at_zero','binding_orbit'])
        for field in t[0]:
            if not field.startswith('pay'):
                continue
            b = int(field[3:])
            k,j = min((gap(j,field),j) for j in range(12))
            assert k<ask and b>=4
            wr.writerow([b,k,4*max(F(0),k)/b,max(F(0),k)/b,j])
    k = worst('pay12288')
    assert k>F('8.28492')
    print('Direct four, priced 12288, excess at four, frozen mass (floors)',
          *[floored(x,9) for x in (worst('pay4'),k,4*k/12288,k/12288)])
    assert 4*k/12288>F('.00269691')
    assert F('.04')*4*k/(12288*F('.89188'))>F('.00012095')
    print('Excess for 0.04 average saving above 0.00012095')

    # Holding the entire old policy frozen recovers the earlier exact inputs.
    frozen = [r for r in rows('../298-mechanism/probes.csv') if r['score']=='86']
    for row,old in zip(t,frozen,strict=True):
        assert row['reference']==old['reference'] and row['free']==old['base']
        assert row['pay4096']==old['price']
    assert worst('pay4096')/4096>=F('.00045412')
    print('Frozen floor at price 4096 recovered. Tilted integrals differ.')

    # z and 36 ordered surpluses are conditional on one sign sector.
    sector = {}
    for r in rows('sectors.csv'):
        j = int(r['orbit'])
        ps = [F(r[f'c{k}']) for k in range(36)]
        if j>=0:
            assert ps[int(r['banned'])]==0
        sector[j] = (FIX+F(r['reference'])-F(1,MICRO)-sum(ps)-U)*MICRO
    assert sorted(sector)==[-1,7,8,9]
    singleton,upper = [],[]
    with (out/'deletions.csv').open('w') as f:
        wr = csv.writer(f,lineterminator='\n')
        wr.writerow(['orbit','initial','sector','lower','upper'])
        for j,r in enumerate(rows('avoid.csv')):
            assert (int(r['orbit']),int(r['size']))==(j,SIZE[j])
            assert (int(r['a']),int(r['b']))==LEVELS[j]
            low = gap(j,None)
            high = (F(r['no_hit_bill'])+UPPER-U)*MICRO
            refined = ''
            if j in sector:
                assert SIZE[j]==4
                refined = (3*sector[-1]+sector[j])/4
                low = max(low,refined)
            low = min(low,ask)
            assert 0<low<=high
            wr.writerow([j,gap(j,None),refined,low,high])
            singleton.append(low)
            upper.append(high)
    pair = min(ask,(sector[-1]+sector[8])/2)
    rest = min(x for j,x in enumerate(singleton) if j!=8)
    assert rest>F('55.87') and pair>105 and upper[8]<F('53.97')
    assert singleton[8]>F('51.8626') and upper[8]-d<F('55.953')
    print('Sector floors for none, 7, 8, 9',*[floored(x,6) for x in sector.values()])
    print('Best lower, feasible upper rounded up, competitor lower, two in orbit 8',
          floored(singleton[8],6),-floored(-upper[8],6),floored(rest,6),floored(pair,6))
    print('Cheapest complete avoidance relative to common',
          floored(singleton[8],6),-floored(d-upper[8],6))


if __name__=='__main__':
    for grid in (8192,16384):
        test(grid,Path(sys.argv[1]))
