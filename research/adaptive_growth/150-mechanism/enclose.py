"""Two integrations. Bound the old-code prices before clipping first distortions."""
import sys
import numpy as np
from integrate import axes, run, CAPS, PRIORS
from fractions import Fraction as F
import json

PAD = 1e-8
# All arrays use the final axis for lower and upper endpoints.
def minus(x,y):
    return x-y[...,::-1]


def mul(x,y):
    assert np.min(x)>=0 and np.min(y)>=0
    return x*y


def index(r):
    return PRIORS.index(min(r,1-r))


def branches():
    for i in range(1,100):
        p = F(i,100)
        w = F('.28')+F('.44')*p
        yield index(p), index(F('.72')*p/w), index(F('.28')*p/(1-w)), float(w)


NO,YES,NEG,W = map(np.array,zip(*branches()))


def options(x):
    w = W.reshape((99,)+(1,)*(x.ndim-1))
    return x[NO],w*x[YES]+(1-w)*x[NEG]


def select(x,ask):
    a,b = options(x)
    return np.where(ask.reshape((99,)+(1,)*(x.ndim-1)),b,a).mean(axis=0)


def enclose(z):
    bounds = z+np.array([-PAD,PAD])
    risk = 2+bounds[:,0,:]
    m = bounds[:,1:4,:].clip(0,1)
    cost,above,sing = bounds[:,4:,:].reshape(147,3,3,5,2).clip(0,1).transpose(1,0,2,3,4)
    cost[:,:,0,:] = 0
    return risk,m,cost,above,sing


def produce(lib,n):
    table = axes(n)
    raw, work2 = run(lib,table,np.tile(CAPS[None,:,None],(3,1,2)),False)
    risk,missing,t,above,single = enclose(raw)
    unasked,asked = options(risk[:,None,None,:]+t)
    gap = .02+minus(asked,unasked)
    assert np.min(gap)>0
    # All second scores skip the clue. The constant base cancels exactly.
    g = t[NO].mean(axis=0)
    g[:,1:,:] += np.array([-1e-13,1e-13])
    g = np.ascontiguousarray(g)
    old,work1 = run(lib,table,g,True)
    _,equal,z,keep,_ = enclose(old)
    print('old premia',g[:,:,0], 'second gap',gap.min(),file=sys.stderr)
    base = 2*risk[:,None,:]+z.sum(axis=1)
    a,b = options(base)
    margin = .02+minus(b,a)
    print('first gaps',np.min(np.maximum(margin[:,:,0],-margin[:,:,1]),axis=0),
          'asks',(margin[:,:,1]<0).sum(axis=0),file=sys.stderr)
    assert (np.maximum(margin[:,:,0],-margin[:,:,1])>0).all()
    assert max(work1,work2)<6000000
    return dict(risk=risk,missing=missing,t=t,above=above,single=single,equal=equal,
                z=z,keep=keep,g=g,margin=margin,work=[work2,work1])


def bounds(x):
    # Leave room for final arithmetic and round outwards to ten decimals.
    x = np.asarray(x)
    if x[0]==x[1] and x[0] in (0,1):
        return [int(x[0])]*2
    return [float(np.floor((x[0]-1e-12)*1e10)/1e10),
            float(np.ceil((x[1]+1e-12)*1e10)/1e10)]


def prob(x):
    a,b = bounds(x)
    return [max(0.,a),min(1.,b)]


def price(d,k,free=False):
    g,margin,t = d['g'],d['margin'],d['t']
    ask = margin[:,k,1]<0
    first = select(d['risk'],ask)
    fresh = d['risk'][NO].mean(axis=0)
    extra = select(d['z'][:,:,k,:],ask)
    reserve = select(d['keep'][:,:,k,:],ask)
    eq = select(d['equal'],ask)
    if not k:
        reserve = eq
    changed = minus(eq,reserve).clip(0,1).sum(axis=0) if k else np.zeros(2)
    # Each old duplicate either keeps both entries and pays the continuation
    # premium, or changes one magnitude and pays its two-visit distortion.
    distortion = minus(extra,mul(g[:,k,:],reserve)).sum(axis=0).clip(0,1)/2
    purchased = d['above'][NO,:,k,:].mean(axis=0)
    if k>=2:
        purchased[[0,2]] = 0
    if k==4:
        purchased[:] = 0
    use = mul(reserve,purchased).sum(axis=0)
    repair = d['single'][NO,:,k,:].mean(axis=0)
    repair[1] = 0
    if not k:
        repair[:] = 0
    same = minus(1,d['missing'][NO].mean(axis=0).sum(axis=0))
    single = same+mul(reserve,repair).sum(axis=0)
    wire = 0 if free else .001
    if free:
        use,single = np.ones(2),np.zeros(2)
    copy = minus(1,use+single)
    amount = .604+wire+.02*ask.mean()+2*first+fresh+extra.sum(axis=0)
    new = fresh+mul(reserve,minus(g[:,k,:],CAPS[k]*purchased).clip(0,1)).sum(axis=0)
    if free:
        new = fresh
    record = dict(bill=bounds(amount),first_clues=[int(i+1) for i in np.flatnonzero(ask)[[0,-1]]],
                  second_clues=0, old_visit=bounds(first+distortion),
                  old_distortion_per_visit=bounds(distortion),new=bounds(new),
                  changed=prob(changed), kept=[prob(x) for x in reserve],
                  single=prob(single),copy=prob(copy),purchase=prob(use),
                  fees=dict(reservation=.6,installations=.004,old_clue=str(F(int(ask.sum()),4950)),
                            new_clue=0,route=bounds(.001*minus(1,use)),
                            fourth=bounds((wire+CAPS[k])*use)))
    record['premium'] = [bounds(x) for x in g[:,k,:]]
    record['first_clue_margin_lower'] = float(np.floor((np.maximum(
        margin[:,k,0],-margin[:,k,1]).min()-1e-12)*1e10)/1e10)
    return record,amount


def switch_caps(lib):
    # Only the unqueried second priors enter the premium once the
    # all-price clue comparison has been proved.
    from integrate import P,ct
    n = 8192
    table = axes(n)
    f = ct.CDLL(str(lib)).integrate
    f.argtypes = [ct.c_int,P,ct.c_double,P,ct.c_int,P]
    f.restype = ct.c_long
    caps = np.tile(np.array([.027,.029,.031,.033,.035])[None,:,None],(3,1,2))
    raw = np.zeros((147,49,2))
    for j in set(NO):
        assert 0 < f(n,table,float(PRIORS[j]),caps,0,raw[j]) < 6000000
    return raw


def certify(d,switch):
    # Second clue. Concavity gives chords below, supporting lines above.
    # On each .0004 interval use the left lower value for answering and
    # the right upper value for skipping, since both increase.
    r,t,u = d['risk'],d['t'],d['above']
    worst = 1.
    for k in range(4):
        a,b = CAPS[k:k+2]
        for m in range(100):
            x = a+.0004*m
            y = x+.0004
            lo = (1-m/100)*t[:,:,k,0]+(m/100)*t[:,:,k+1,0]
            hi = np.minimum(t[:,:,k,1]+(y-a)*u[:,:,k,1],
                            t[:,:,k+1,1]-(b-y)*u[:,:,k+1,0])
            _,query = options(r[:,0,None]+lo)
            skip,_ = options(r[:,1,None]+hi)
            worst = min(worst,float(np.min(.02+query-skip)))
    assert worst>.0006

    # First clue. A difference of two clipped integrals has derivative
    # bounded by subtracting the smallest and largest possible live masses.
    # At zero the right derivative is the entire duplicate probability.
    a,b = options(np.stack((d['keep'][:,:,4,0],d['equal'][:,:,1]),axis=-1))
    slope = minus(b,a)
    g,marg = d['g'],d['margin']
    minimum = marg[:,0,0]+(slope[:,:,0].clip(max=0)*g[:,4,1]).sum(axis=1)
    maximum = marg[:,0,1]+(slope[:,:,1].clip(min=0)*g[:,4,1]).sum(axis=1)
    assert min(minimum[:18].min(),minimum[81:].min()) > .0008
    assert maximum[19:80].max() < -.0008
    assert slope[[18,80],:,0].min() > .0008
    # Bound the sign at two prices inside the first segment. Moving back
    # from .041 only needs derivative bounds for premia up to that point.
    a,b = options(np.stack((d['keep'][:,:,1,0],d['equal'][:,:,1]),axis=-1))
    grad = minus(b,a)[18]
    probe = (switch[:,4:19,:].reshape(147,3,5,2)+np.array([-PAD,PAD]))[NO].mean(axis=0)
    signs = {}
    for j in (1,4):
        change = minus(g[:,1,:],probe[:,j,:])
        assert change.min()>0 and grad.min()>0
        interval = minus(marg[18,1],mul(grad,change).sum(axis=0))
        signs[('.030' if j==1 else '.036')] = bounds(interval)
    assert signs['.030'][1]<0<signs['.036'][0]
    return dict(second_clue_margin_lower=float(np.floor((worst-1e-12)*1e9)/1e9),
                gradient_at_19=[bounds(x) for x in slope[18]],
                first_19_query_minus_skip=signs)


def summarize(d,switch):
    report = dict(max_leaves_per_prior=d['work'],continuous=certify(d,switch))
    control,base = price(d,4)
    report['three'] = control
    buyer = {}
    for label,k in [('0',0),('.001',0),('.041',1),('.081',2),('.121',3),
                    ('.161',4),('.201',4)]:
        item,total = price(d,k,label=='0')
        if k==4:
            saving = [0,0]
        elif k<2:
            saving = bounds(minus(base,total))
        else:
            # Only the middle premium differs. The same first scores query.
            m = d['margin']
            assert np.all((m[:,k,1]<0)==(m[:,4,1]<0))
            live = select(d['keep'][:,1,:,:],m[:,4,1]<0)
            delta = minus(d['g'][1,4],d['g'][1,k])
            saving = bounds(mul(delta,np.array([live[4,0],live[k,1]])))
        if k!=4:
            assert saving[0]>0
        item['saving'] = saving
        buyer[label] = item
    report['buyer'] = buyer
    return report


if __name__=='__main__':
    from pathlib import Path
    lib = Path(sys.argv[1]).resolve()
    d = produce(lib,32768)
    print(json.dumps(summarize(d,switch_caps(lib)),indent=2))
