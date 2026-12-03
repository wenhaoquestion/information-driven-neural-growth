"""Budgeted two-choice slot schedules on original synthetic panels."""
import hashlib
import json
from pathlib import Path

import numpy as np

from scores import ARMS, LAWS, OUT, SEEDS, WINDOWS, estimate, write


def tie_ranks(seed):
    rows=np.arange(64)
    out=np.empty((192,64),dtype=np.uint8)
    for t in range(24,216):
        def priority(i):
            key=f'R18-synthetic-allocation-v1|{seed}|{t}|{i}'.encode()
            return hashlib.sha256(key).digest(),i
        out[t-24,sorted(rows,key=priority)]=rows
    return out


def select(p,ranks):
    # First pick the best row from each independent slot, then its three highest winners.
    left=p[...,::2];right=p[...,1::2]
    side=(right>left)|((right==left)&(ranks[...,1::2]<ranks[...,::2]))
    winners=2*np.arange(32)+side
    prices=np.take_along_axis(p,winners,axis=-1)
    ranks=np.broadcast_to(ranks,p.shape)
    tie=np.take_along_axis(ranks,winners,axis=-1)
    slots=np.lexsort((tie,-prices),axis=-1)[...,:3]
    return np.take_along_axis(winners,slots,axis=-1).astype(np.uint8)


def check(p,ranks,selected):
    # Independent full 64-row scan with a used-slot set. Apply to every original schedule.
    order=np.lexsort((np.broadcast_to(ranks,p.shape),-p),axis=-1)
    first=order[...,0]
    available=order//2!=first[...,None]//2
    second=np.take_along_axis(order,available.argmax(axis=-1)[...,None],axis=-1)[...,0]
    available &= order//2!=second[...,None]//2
    third=np.take_along_axis(order,available.argmax(axis=-1)[...,None],axis=-1)[...,0]
    assert np.array_equal(np.stack((first,second,third),axis=-1),selected)


def main():
    stats=[];pairs=[];groups={};archive={};rank={seed:tie_ranks(seed) for seed in SEEDS}
    for law in LAWS:
        with np.load(OUT/f'{law}.npz') as data:
            for seed in SEEDS:
                def get(name):return data[f'seed_{seed}_{name}']
                p=get('probabilities')[:,:,24:];truth=get('true_probabilities')[24:];y=get('labels')[24:]
                assert get('valid')[24:].all()
                p=np.concatenate([p,np.broadcast_to(truth,(2,1,*truth.shape))],axis=1)
                idx=select(p,rank[seed]);check(p,rank[seed],idx)
                shape=p.shape
                orig=np.take_along_axis(p,idx,axis=-1)
                yy=np.take_along_axis(np.broadcast_to(y,shape),idx,axis=-1)
                ee=np.take_along_axis(np.broadcast_to(truth,shape),idx,axis=-1)
                key=f'{law}_{seed}_'
                for name,array in [('rows',idx),('probabilities',orig),('labels',yy),('generating_probabilities',ee)]:archive[key+name]=array
                ref=idx[:,4:5,...,None,:];overlap=(idx[...,None]==ref).any(axis=-1)
                slots=(idx[...,None]//2==ref//2).any(axis=-1)
                for ci,d in enumerate((2,1)):
                    for w,(start,end) in WINDOWS.items():
                        sl=slice(start-24,end-24);cases=(end-start)*3
                        actual=yy[ci,:,sl].sum(axis=(1,2)).astype(int);expected=ee[ci,:,sl].sum(axis=(1,2))
                        for i,mode in enumerate(ARMS):
                            row=dict(law=law,seed=seed,clock=d,window=w,policy=mode,selected=cases,
                                reference_rows_in_common=int(overlap[ci,i,sl].sum()),reference_slots_in_common=int(slots[ci,i,sl].sum()),
                                different_schedules=int((~overlap[ci,i,sl].all(axis=-1)).sum()),covered=int(actual[i]),expected_covered=float(expected[i]),
                                covered_minus_reference=int(actual[i]-actual[4]),expected_minus_reference=float(expected[i]-expected[4]))
                            stats.append(row);groups.setdefault((law,d,w,mode),[]).append(row)
    np.savez_compressed(OUT/'shift_schedules.npz',**archive);write('seed_shifts.csv',stats)
    for (law,d,w,m),data in groups.items():
        for metric in ('covered_minus_reference','expected_minus_reference','different_schedules'):
            pairs.append(dict(law=law,clock=d,window=w,policy=m,metric=metric,**estimate([v[metric] for v in data])))
    write('shift_intervals.csv',pairs)
    result=dict(status='PASS',source_sha256=hashlib.sha256(Path(__file__).read_bytes()).hexdigest(),
        policy_panels_verified=len(LAWS)*len(SEEDS)*192*2*len(ARMS),selected_per_issue=3,
        check='All original schedules and order matched independent row-priority scan with one selection per two-row slot.')
    (OUT/'shift_verification.json').write_text(json.dumps(result,indent=2)+'\n')


if __name__=='__main__':main()
