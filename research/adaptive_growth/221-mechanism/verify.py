"""Independent check from labeled pairs, table allocations and sign laws."""
import json
from itertools import product
from pathlib import Path
import sys
import numpy as np

BASE = Path('../209-mechanism')
sys.path.insert(0, str(BASE))
from decode209 import signals, gate, flag
from hybrid import select, example

GRID = list(range(-5,6,2))
PAIRS = list(product(GRID, repeat=2))
ORBITS = sorted({(max(abs(x),abs(y)), (1 if x*y>0 else -1)*min(abs(x),abs(y)))
                 for x,y in PAIRS})


def label(x,y):
    return ORBITS.index((max(abs(x),abs(y)), (1 if x*y>0 else -1)*min(abs(x),abs(y))))


def read(path):
    return np.genfromtxt(path, names=True, delimiter=',', dtype=None, encoding='utf8')


def close(a, b, tol=2.e-12):
    error = abs(np.asarray(a)-b).max()
    assert error < tol, error


def controls(policy, published, bills):
    count = 0
    totals = {}
    visits = (0, .5, .75, 1)
    for name in ['Gate','Flag']:
        totals[name] = []
        for i in range(1,100):
            j = max(i,100-i)
            use = 'Flag' if name=='Flag' and 60<=j<=69 else 'Gate'
            old = 'Pair' if use=='Flag' else ('Score' if j>63 else 'Sign')
            rows = policy[(policy['kind']==use) & (policy['score']==j)]
            ref = published[(published['kind']==old) & (published['score']==j)]
            assert len(rows)==12 and np.array_equal(rows['table'], ref['table'])
            # Check every original, ordered address before folding.
            flip = 1 if i>=50 else -1
            for x,y in PAIRS:
                k = label(x,y*flip)
                t = rows[k]['table']*flip
                menu = [(a,b) for a,b in PAIRS if abs(a*b)==25 or
                        (abs(a)<5 and abs(b)<5) or a*b==15*t]
                g,h = signals(x,y)
                impl = [gate(i,g,z,b) if name=='Gate' else flag(i,g,h,z,b)
                        for z,b in product(GRID,range(4))]
                assert menu == impl
                if name=='Flag':
                    assert menu == [example(i,select(i,x,y),z,b)
                                    for z,b in product(GRID,range(4))]
                count += len(impl)
            # Enumerate the 2 by 2 law with both old visits.
            p = j/100
            values = []
            for rate in visits:
                total = 6+.6+.002*2+.001+.02*(18<=i<=82)
                for r,(a,b) in zip(rows,ORBITS):
                    P,Q = r['P'],r['Q']
                    total += (a*a+b*b)*(P+Q)/25-.4*(a*(r['U']+r['V'])+b*(r['U']-r['V']))
                    trans = np.array([[rate+(1-rate)*p,(1-rate)*(1-p)],
                                      [(1-rate)*p,rate+(1-rate)*(1-p)]])
                    total += np.array([P,Q]) @ trans @ [r['new_pos'],r['new_neg']]
                values.append(total)
            totals[name].append(values)
        values = np.mean(totals[name],axis=0)
        close(values[[0,1,3]], bills['fixed_0_half_1'][name])
        close(values[2], (values[1]+values[3])/2)
        assert values[0]>values[1]>values[2]>values[3]
        print(name,'fixed bills',*(round(x,11) for x in values))
    print('Gate and Flag addresses',count,'Hybrid',count//2)
    return np.array([totals[k] for k in ('Gate','Flag')])[:,:,1]+2.e-7


def selectors():
    # Enumerate both labels. Generate all single-code flips explicitly.
    group = np.array([label(x,y) for x,y in PAIRS])
    whole = np.array(list(product([0,1],repeat=12)))[:,group]
    gate_map = np.array([int(x*y<0) for x,y in PAIRS])
    single = np.logical_xor(gate_map,np.eye(36,dtype=bool)).astype(int)
    expanded = np.vstack([whole,single,1-single])
    counts = expanded @ np.eye(12,dtype=int)[group]
    keys, pos = np.unique(counts,axis=0,return_index=True)
    assert len(pos)==4120 and np.array_equal(np.bincount(group),keys[-1])
    exact = (expanded[pos]==gate_map).all(axis=1) | (expanded[pos]!=gate_map).all(axis=1)
    assert exact.sum()==2 and np.array_equal(keys+keys[::-1],np.broadcast_to(keys[-1],keys.shape))
    print('orbits',np.bincount(group).tolist(),'cut vertices',sum(~exact),'pairs',sum(~exact)//2)
    return expanded[pos], exact, keys


def check(upper, bills):
    acts, exact, keys = selectors()
    flat = np.loadtxt('../197-mechanism/fine.csv',skiprows=1,delimiter=',')
    for r in np.loadtxt(BASE/'tight.csv',skiprows=1,delimiter=','):
        j = int((r[0]-50)*2+r[1])
        assert flat[j,5]==r[5]
        flat[j,6:30] = r[6:]
    # Enumerate both addresses' mixtures, excluding only repeated unique
    # signed contents for the distinct case. No displacement formula.
    menu = np.array([[a,b,4-a-b,0] for a in range(5) for b in range(5-a)]+[[0,0,0,4]])/4
    unique = np.max(menu[:,:2],axis=1)==1
    allowed = [(j,k) for j,k in product(range(16),repeat=2) if j!=k or not unique[j]]
    assert len(allowed)==254
    agg = np.zeros((len(acts),3))
    gate_flag = local = hybrid = ceiling = 0.
    worst = bills['non_gate_minus_Flag_micro'][1][0]
    track = []
    for i in range(1,100):
        indices = np.array([label(x,y if i>=50 else -y) for x,y in PAIRS])
        j = 2*abs(i-50)
        score = np.inf
        diff = np.full(len(acts),np.inf)
        for r in flat[j:j+2]:
            assert r[0]==max(i,100-i)
            z = 6.605+.02*r[1]+r[5]-1.e-6
            prices = r[6:54].reshape(4,12)[:,indices]/np.bincount(indices)[indices]
            a = acts @ prices.T @ menu.T
            b = (1-acts) @ prices.T @ menu.T
            score = min(score, z-(prices.sum(axis=1)@menu.T).max())
            gain = np.full(len(acts),-np.inf)
            for m,n in allowed:
                np.maximum(gain,a[:,m]+b[:,n],out=gain)
            diff = np.minimum(diff,z-gain)
        low = np.minimum(score,diff)
        # On the band isolate strong pairs disagreeing with the public score.
        bit = np.array([int(x*y<0) if abs(i-50)<10 or abs(i-50)>19
                        else int(min(abs(x),abs(y))>1 and x*y*(i-50)<0)
                        for x,y in PAIRS])
        where = (acts==bit).all(axis=1)
        assert sum(where)==1
        hybrid += low[where].item()
        if 10<=abs(i-50)<=19:
            ceiling += upper[0,i-1]-low[where].item()
            assert low[exact].min() > upper[1,i-1]
        else:
            close(low[where].item(),low[exact].min())
        local += min(low)
        gate_flag += max(0,low[exact].min()-upper[1,i-1])
        agg[:,0] += low
        for k in (0,1):
            u = upper[k,i-1]
            delta = np.minimum(max(0,score-u),diff-u)
            agg[:,1+k] += delta
        victim = (keys==np.array(list(map(int,worst)))).all(axis=1)
        track.append(delta[victim].item())
    text = Path('panel.txt').read_text().splitlines()
    close(hybrid/99,float(text[-2].split()[-1]))
    close(ceiling*1.e6/99,float(text[-1].split()[-1]),1.e-8)
    print('Hybrid floor %.11f and Bit minus Hybrid upper %.8f' % (hybrid/99,ceiling*1.e6/99))
    close(agg,agg[::-1])
    close(min(agg[:,0])/99,bills['Bit'][0])
    close(local/99,json.loads(Path('first.json').read_text())['scorewise_relaxation'])
    close(gate_flag*1e6/99,bills['Gate_minus_Flag_micro'][0],1.e-8)
    for k,name in enumerate(('Gate','Flag')):
        val = min(agg[~exact,1+k])*1.e6/99
        target = bills['non_gate_minus_'+name+'_micro'][0]
        close(val,target,1.e-8)
        print('outside Gate minus',name,'lower in millionths',round(val,8))
    vals = np.array(track)*1.e6/99
    close(sum(vals),bills['Bit_minus_Flag_micro'][0],1.e-8)
    print('worst count vector',worst,'positive, negative, zero scores',
          sum(vals>0),sum(vals<0),sum(vals==0))
    print('positive and negative contributions',round(vals[vals>0].sum(),8),round(vals[vals<0].sum(),8))


if __name__=='__main__':
    root = Path(sys.argv[1]) if len(sys.argv)>1 else Path('.')
    bills = json.loads((root/'bills.json').read_text())
    upper = controls(read(root/'policy.csv'),read('../197-mechanism/fixed.csv'),bills)
    check(upper,bills)
