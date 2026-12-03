"""Single-review value of the displaced candidate on the certified learner's own prefix."""
from collections import Counter
import gzip
import hashlib
import json
import math
from pathlib import Path
from statistics import fmean,stdev

import numpy as np

HERE = Path(__file__).resolve().parent
DATA = HERE.parent/'prototype/results'
GRID = np.array([-1.5,-1,-.5,-.25,-.125,0,.125,.25,.5,1,1.5])
GAINS = ('quiet','busy','observed','expected')


def key(state):
    return tuple(map(tuple,state))


def project(state, b, mask):
    features, offsets = state
    c = np.zeros(mask.shape,dtype=np.int64)
    for j in features:
        c = 2*c + ((mask>>j)&1)
    d = GRID[list(offsets)][c]
    v = b*np.exp(d)
    return np.where(d==0., b, v/((1-b)+v))


def disposition(loss):
    if 'T' in loss and loss['I']-loss['T']>=math.log(20) and all(loss[r]-loss['T']>=math.log(10) for r in loss if r in ('R','S0','S1')):
        return 'T'
    return 'R' if loss['I']-loss['R']>=math.log(20) else 'I'


def alt_roles(op):
    picked=op['comparison']['four_cell_state']
    roles={k:key(v) for k,v in op['role_states'].items() if k in ('I','R')}
    if picked is not None:
        roles['T']=key(picked)
        if not roles['I'][0] and len(roles['T'][0])==2:
            stumps={r['features'][0]:r['state'] for r in op['candidates'] if len(r['features'])==1 and r['eligible']}
            for i,f in enumerate(roles['T'][0]):
                roles[f'S{i}']=key(stumps[f])
    return roles


def loss(p,y):
    return float(-np.log1p(-p[y==0]).sum()-np.log(p[y==1]).sum())


def price(native, backup, labels, theta, mask):
    lo=np.log1p(-backup)-np.log1p(-native)
    hi=np.log(backup)-np.log(native)
    q=float(lo[mask & (labels==0)].sum())
    b=float(hi[mask & (labels==1)].sum())
    e=float(((1-theta)*lo+theta*hi)[mask].sum())
    return q,b,q+b,e


def summarize(x):
    center=fmean(x)
    width=1.96*stdev(x)/len(x)**.5
    return dict(mean=center,interval=[center-width,center+width],positive=sum(v>1e-8 for v in x),negative=sum(v< -1e-8 for v in x))


def one(seed,event,arrays,man):
    c=Counter()
    def get(k):
        v=arrays[f'seed_{seed}_{k}']
        assert hashlib.sha256(v.tobytes()).hexdigest()==event['array_sha256'][k]
        return v
    bits=get('feature_masks')
    bank=get('bank_a')
    held=get('assessment_mask')
    c['original_held']=int(held.sum())
    y=get('labels')[:,:,0]
    fb=get('released_labels')[:,:,0]
    true=get('true_a')
    a=get('a_probabilities')[man['policies'].index('domain_direct')]
    events=event['policies']['domain_direct']
    assert not held[:24].any() and np.array_equal(held[24:],fb[24:]<0)
    records=[]
    sums=np.zeros(4)
    for op,cl in zip(events['openings'],events['reviews'],strict=True):
        s=op['block_id']
        assert s==cl['origin'] and op['comparison']['domain_state']==op['challenger_state']
        stages=cl['issued_issue_ids']
        assert list(stages)==list(range(s,min(s+4,len(bank))))
        actual={k:key(v) for k,v in op['role_states'].items()}
        alt=alt_roles(op)
        diff=alt.get('T') is not None and actual.get('T') is not None and alt['T']!=actual['T']
        c['openings']+=1
        c['displaced_including_terminal']+=int(diff)
        extra=set(alt.values())-set(actual.values()) if diff else set()
        use=fb[stages]
        c['extra_distinct_state_issue_vectors']+=len(extra)*len(stages)
        c['extra_probability_rows']+=len(extra)*use.size
        c['extra_released_loss_rows']+=len(extra)*int((use>=0).sum())
        masks,b=bits[stages],bank[stages]
        values={state:loss(project(state,b,masks),use) for state in set(actual.values())|extra}
        assert np.array_equal(masks.shape,use.shape)
        ev={role:values[state] for role,state in actual.items()}
        assert all(abs(v-cl['role_losses'][role])<1e-8 for role,v in ev.items())
        decision=disposition(ev) if len(stages)==4 else 'censored'
        assert decision==cl['decision_role']
        if cl['terminal']:
            c['terminal']+=1
            c['terminal_displaced']+=int(diff)
            continue
        t=s+3+event['delay']
        assert len(stages)==4 and t==cl['effective_issue'] and t<len(bank)
        served=actual[decision]
        np.testing.assert_allclose(a[t],project(served,bank[t],bits[t]),rtol=0,atol=1e-14)
        c['ordinary']+=1
        if not diff:
            continue
        alt_loss={k:values[state] for k,state in alt.items()}
        choice=disposition(alt_loss)
        c['displaced']+=1
        c['new_'+decision+'_old_'+choice]+=1
        fallback=choice=='T' and decision!='T'
        record=dict(origin=s,service=t,new_state=actual['T'],old_state=alt['T'],new_decision=decision,
                    old_decision=choice,new_role_loss=ev,old_role_loss=alt_loss,fallback=fallback)
        if fallback:
            p=project(alt['T'],bank[t],bits[t])
            gain=price(a[t],p,y[t],true[t],held[t])
            sums+=gain
            count=int(held[t].sum())
            c['fallback_opportunities']+=1
            c['reached_held']+=count
            record.update(held=count,gain=dict(zip(GAINS,gain)))
        records.append(record)
    return dict(seed=seed,counts=dict(c),gains=dict(zip(GAINS,sums.tolist())),displaced=records)


def main():
    man=json.loads((DATA/'controlled.json').read_bytes())
    results={}
    for stem,group in man['conditions'].items():
        path=DATA/group['events']
        with path.open('rb') as f:
            digest=hashlib.file_digest(f,'sha256').hexdigest()
            assert digest==man['event_ledgers'][path.name]
        seeds=[]
        with gzip.open(path,'rt') as f,np.load(DATA/group['archive'],allow_pickle=False) as archive:
            for seed,line in zip(range(92500,92524),f,strict=True):
                event=json.loads(line)
                assert event['seed']==seed and event['law']==group['law'] and event['delay']==group['delay']
                seeds.append(one(seed,event,archive,man))
        counts=sum((Counter(r['counts']) for r in seeds),Counter())
        estimates={metric:summarize([r['gains'][metric] for r in seeds]) for metric in GAINS}
        results[stem]=dict(counts=counts,paired=estimates,
               observed_gain_per_original_held=sum(r['gains']['observed'] for r in seeds)/counts['original_held'],
               gain_per_reached_held=(sum(r['gains']['observed'] for r in seeds)/counts['reached_held'] if counts['reached_held'] else None),
               forecasts_sha256=man['ledgers'][group['archive']],events_sha256=digest,seeds=seeds)
    return results


if __name__=='__main__':
    results=main()
    (HERE/'displaced_controlled.json').write_text(json.dumps(results,allow_nan=False,separators=(',',':'))+'\n')
    for stem,row in results.items():
        print(stem,row['counts'].get('displaced',0),row['counts'].get('fallback_opportunities',0),row['paired']['observed'])
