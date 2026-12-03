"""End-to-end field adapter fixture using only fabricated readings on the two registered calendars."""
import argparse
from contextlib import ExitStack
import csv
import gzip
import hashlib
import json
from pathlib import Path
import tempfile

import numpy as np

import field_worker as w

def invented(site,root):
    blocks=[w.panel(w.month_start(site)+t) for t in range(w.BLOCKS)]
    stamps=[st.isoformat() for block in blocks for st in block.stamps]
    ys=[]
    with gzip.open(root/'feedback.csv.gz','wt',newline='') as file:
        writer=csv.writer(file,lineterminator='\n')
        writer.writerow(('timestamp',*w.SITES[site][1:]))
        for t,block in enumerate(blocks):
            labels=[]
            for i,stamp in enumerate(block.stamps):
                a=int(((stamp.hour>=21)^(stamp.weekday()>=5)) if t>25 else ((i+2*t)%5==0))
                b=int((i+5*t)%13==0)
                if i%17==0 or (t>=24 and stamp.day%4==0):a=-1
                if i%11==0 or t>=24:b=-1
                labels.append((a,b))
                writer.writerow((stamp.isoformat(),a if a>=0 else '',b if b>=0 else ''))
            ys.append(np.array(labels,dtype='i1'))
    for c,delay in w.CLOCKS.items():
        bank=w.LiveBank(delay)
        rows={v:[] for v in ('q','m','b','bank_joint')}
        for t,block in enumerate(blocks):
            if t>=delay:bank.release(t-delay,ys[t-delay],False)
            cal,head=bank.issue(t,block)
            for key,value in [('q',cal.auxiliary),('m',cal.marginal),('b',head.a_probabilities),('bank_joint',head.probabilities)]:
                rows[key].append(value)
        np.savez_compressed(root/(c+'.npz'),start=np.cumsum([0]+[len(v.stamps) for v in blocks],dtype='i4'),
            timestamp=np.array(stamps,dtype='S25'),x=np.concatenate([v.bits for v in blocks]).astype('i1'),
            **{k:np.concatenate(v) for k,v in rows.items()})

def run(site):
    with tempfile.TemporaryDirectory() as d:
        path=Path(d);invented(site,path);w.operational(site,path,path)
        issued={'delayed':[],'prompt':[]}
        with gzip.open(path/'commitments.jsonl.gz','rt') as f:
            for line in f:
                r=json.loads(line)
                if r['kind']=='issue':issued[r['clock']].append(r['sha256'])
        work=json.loads((path/'work.json').read_bytes())
        for c in w.CLOCKS:
            inputs=w.PackedInput(path/(c+'.npz'),site)
            expected=dict(issued=issued,work=work['clocks'])
            for arm in w.ARMS:
                work1,_=w.replay(site,c,path/'feedback.csv.gz',inputs,[arm],expected=expected)
                if arm!='bank':assert w.residual_bytes(work1['arms'][arm])>=0
        return json.loads((path/'worker_receipt.json').read_bytes())

if __name__=='__main__':
    p=argparse.ArgumentParser(description=__doc__);p.add_argument('--record',type=Path)
    args=p.parse_args()
    result={site:run(site) for site in w.SITES}
    path=w.HERE/'execution_fixture.json'
    if args.record:
        with args.record.open('x') as f:json.dump(result,f,indent=2);f.write('\n')
    else:assert result==json.loads(path.read_bytes())
    print('Verified fabricated field service and standalone work for both clocks and sites.')
