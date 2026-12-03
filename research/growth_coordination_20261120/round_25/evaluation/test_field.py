"""Test the complete field adapter on artificial binary readings, both calendars and both clocks."""
import argparse
import csv
import gzip
import json
from pathlib import Path
import tempfile

import public_worker as w

def run(site):
    grid=w.Grid(site)
    with tempfile.TemporaryDirectory() as temp:
        root=Path(temp)
        with gzip.open(root/'feedback.csv.gz','wt',newline='') as f:
            writer=csv.writer(f,lineterminator='\n');writer.writerow(('timestamp',*w.SITES[site][1:3]))
            for t,b in enumerate(grid.blocks):
                for i,dt in enumerate(b.stamps):
                    a=int(((dt.hour>=7) and (dt.hour<18)) if t>=25 else ((i+t)%4==0))
                    if (i%11==0) or (t>=24 and dt.day%3==0):a=''
                    v='' if t>=24 or i%9==0 else int((i+3*t)%7==0)
                    writer.writerow((dt.isoformat(),a,v))
        w.operational(site,root,root)
        work=json.loads((root/'work.json').read_bytes())
        issued={c:[] for c in w.CLOCKS}
        with gzip.open(root/'commitments.jsonl.gz','rt') as f:
            for z in map(json.loads,f):
                if z['kind']=='issue':issued[z['clock']].append(z['sha256'])
        for c in w.CLOCKS:
            for a in ('domain_direct','fixed_pair','band','base','month','bank','unguarded'):
                w.replay(site,c,root/'feedback.csv.gz',grid,[a],expected=dict(work=work['clocks'],issued=issued))
        return json.loads((root/'worker_receipt.json').read_bytes())

if __name__=='__main__':
    p=argparse.ArgumentParser(description=__doc__);p.add_argument('--record',type=Path);args=p.parse_args()
    result={site:run(site) for site in w.SITES}
    if args.record:
        with args.record.open('x') as f:json.dump(result,f,indent=2);f.write('\n')
    else:assert result==json.loads((w.HERE/'execution_fixture.json').read_bytes())
    print('Two synthetic site tapes and all domain/control forecasts passed.')
