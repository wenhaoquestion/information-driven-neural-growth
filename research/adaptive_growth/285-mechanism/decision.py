"""Integer comparisons for each physical orientation, then the optional reflection."""
from itertools import product
from pressure import PREV, HERE, MULT, BAND, OLD, setup, units, F, csv, sys, np, Path
from rates import prices, DIV, ONE, SIZE, FLIP, key
from search import Search, load, SLOTS
from charges import dot, complement, GATE

SIGNS = tuple(product((0,1), repeat=2))
PER = ONE//99  # 1e-8 millionths at one score
assert ONE == 99*PER == 9900000000


def rows(path,d):
    # Match every reference to its untolled counterpart and round only
    # after computing the difference of the two saving columns.
    with path.open() as f:
        r = csv.reader(f)
        assert next(r)[5:]==list(map(str,MULT))
        for i in BAND:
            z,t = d.ch[i,1]
            deltas = {}
            for j,n in enumerate(SIZE):
                for s in (0,1):
                    k,_,v,u,label,*vals = next(r)
                    assert (int(k),int(u),int(label))==(i,j,1-2*s)
                    assert units(F('6.624999')+F(v))==z
                    deltas[j,s] = [t[s][j]-units(F(a)/n) for a in vals]
            yield i,deltas
        assert next(r,None) is None


def offer(x,fee,v,rho):
    # Group one would use minus on the entire band. Choose a mask by
    # this proxy alone. No assertion of optimality is needed here.
    move = []
    for j,(k,n) in enumerate(zip(x,SIZE)):
        price = 4*fee[14+j]+5*rho[j]
        for b in range(n):
            old = int(b<k)
            move.append(((2*old-1)*v[j]-price,j,old))
    edit = [[0]*12 for _ in (0,1)]
    for gain,j,old in sorted(move,key=lambda p:-p[0])[:6]:
        if gain>0:
            edit[old][j]+=1
    return edit


def band(d,i,change,credit,x,edit):
    # s and v contain the signs indexed by address 0 and 1.
    # 0 means plus, 1 means minus. Flow is a count of physical entries.
    z,t = d.ch[i,1]
    b,delta = d.lines[i]
    group = (complement(x),x)
    u = b+sum(min(0,dot(w,delta)) for w in group)
    skip,other = d.ch[i,0]
    assert skip-sum(max(a)*n for a,n in zip(zip(*other),SIZE))>u+units(F('.001'))
    flow = {}
    for h,w in enumerate(group):
        flow[h,h] = tuple(m-n for m,n in zip(w,edit[h]))
        flow[h,1-h] = edit[h]
        assert min(flow[h,h])>=0
    credit_loss = dot(credit,edit[0])+dot(credit,edit[1])
    result = []
    for s in SIGNS:
        gap = z-u-sum(dot(t[s[h]],w) for h,w in enumerate(group))
        if gap>0:
            continue
        # Upper bound on band query probability times PER.
        rate = -((gap//DIV-credit_loss)//512)
        by_scale = []
        for r,a in enumerate(MULT):
            best = None
            for v in SIGNS:
                value = gap
                for (h,k),w in flow.items():
                    if s[h]!=v[k]:
                        value += sum(n*change[j,s[h]][r] for j,n in enumerate(w))
                bound = value//(DIV*a)
                if v==s and s[0]==s[1]:
                    bound = max(0,bound)
                best = bound if best is None else max(best,bound)
            by_scale.append(best)
        result.append([g-5*rate for g in [max(by_scale),*by_scale]])
    assert result
    return tuple(map(min,zip(*result)))


def active(search):
    # The earlier constructive bound, without reflection, allowing a
    # different old rule on the band. Retain the active branch even if negative.
    out = []
    pay = 5*search.inside+4*search.outside
    for h,w in enumerate(search.v):
        bits = search.remove if h<11 else ~search.remove
        move = np.where(bits,w[SLOTS],-w[SLOTS])-pay[:,SLOTS]
        keep = np.partition(move,-6,axis=1)[:,-6:]
        inc = np.maximum(keep,0).sum(1)+np.minimum(0,keep.max(1))
        out.append(search.base[h]-4*search.extra+inc)
    return np.max(out,axis=0)


def orient(x):
    assert x[2] in (0,2)
    return tuple(x) if x[2]==2 else complement(x)


def run(root):
    d,*table = setup(OLD)
    data = load(root)
    lo = Search(d,table,data['common'],False)
    hi = Search(d,table,data['outside'],True)
    old = active(lo)
    joint = active(hi)
    print('Earlier active lower without reflection',old.min()/ONE)
    print('Earlier joint upper',joint.max()/ONE)
    assert old.min()<0 and joint.max()*100000<89188*ONE
    common,fee = data['common']
    assert len(common)==1498 and np.array_equal(common[:749,FLIP],common[749:])
    c = {}
    for row,cost in zip(common.tolist(),fee.tolist()):
        x = orient(row)
        if x in c:
            assert cost==c[x]
        c[x] = cost
    assert len(c)==750
    shifts = list(rows(HERE/'prices.csv',d))
    credit = prices(PREV,d)
    scores = {}
    with (root/'offers.csv').open('w') as f:
        wr = csv.writer(f,lineterminator='\n')
        wr.writerow(['common','remove','add','outside_rate',*BAND,'net',*MULT])
        for x,cost in sorted(c.items()):
            edit = offer(x,cost,lo.v[10].tolist(),lo.inside.tolist())
            outside = cost[1]+sum(dot(w,cost[14:]) for w in edit)
            vals = [band(d,i,v,credit[i,1][1],x,edit) for i,v in shifts]
            net = [sum(a)-4*outside for a in zip(*vals)]
            scores[x] = net
            wr.writerow([key(x),key(edit[1]),key(edit[0]),outside,
                         *(s[0] for s in vals),*net])
    vals = np.array([scores[orient(x)] for x in common.tolist()])
    low = vals.min(0)
    high = np.maximum(vals[:749],vals[749:]).min(0)
    print('Distinct oriented vectors',len(c))
    print('All fits, first adaptive then each multiplier',low.tolist())
    print('Better reflection, same order',high.tolist())
    print('Worst guarantee',low[0]/ONE,'best guarantee',high[0]/ONE)
    assert high[0]*100000>13956*ONE
    print('Product sign',scores[GATE][0]/ONE)
    assert low[0]*100000>4003*ONE and low[2]*100000>3649*ONE
    check70(d,common,data['outside'][0],joint)


def check70(d,common,all_x,joint):
    screen = all_x[joint*100000>6941*ONE]
    # Use Python integers for all price comparisons after the screen.
    print('Joint candidates at four',len(screen))
    assert len(screen)==1913
    i = 70
    g = d.gate[i]
    skipped,other = d.ch[i,0]
    gap = skipped-sum(n*max(r) for n,r in zip(SIZE,zip(*other)))-g
    z,(a,b,*_) = d.ch[i,1]
    plus = z-dot(a,SIZE)-g
    minus = z-dot(b,SIZE)-g
    print('Skip, two minus, plus missing a code',
          *(x/(DIV*PER) for x in (gap,minus,plus+min(a))))
    assert min(gap,minus,plus+min(a))>42*DIV*PER
    for name,X,k in [('unscreened',all_x,-6),('common',common,7),('joint',screen,5)]:
        margin = min(z-dot(a,x)-dot(b,complement(x))-g
                     for w in X.tolist() for x in [w,complement(w)])
        print(name,'split floor minus feasible plus',margin/(PER*DIV))
        assert margin>k*PER*DIV
    print('Strict comparison uses the joint price screen')


if __name__=='__main__':
    run(Path(sys.argv[1]))
