"""Project original committed forecasts, then issue the four protected policies in isolation."""
import argparse
from contextlib import contextmanager
import csv
from datetime import datetime, timezone
import gzip
import hashlib
import io
import itertools
import json
import math
from pathlib import Path
import shutil
import tempfile
from time import perf_counter
import numpy as np
from cohorts import ARMS,HERE,PREVIOUS,SITES,STATES,paths
from native import ROOT,invoke,read,sha,write

KEYS=('scenario','clock','phase','block','month','issue_time','timestamp','cell')
OUTPUTS=('transformed.csv.gz','transform_issues.jsonl.gz','transform_boundary.json')

def sig(joint,marginal):
    h=hashlib.sha256()
    for x in (joint,marginal):h.update(np.ascontiguousarray(x,dtype='>f8').tobytes())
    return h.hexdigest()

def project(directory,target):
    receipt=read(directory/'execution_receipt.json')
    for name in ('panels.csv.gz','commitments.jsonl.gz'):
        assert sha(directory/name)==receipt['sha256'][name],name
    with gzip.open(directory/'commitments.jsonl.gz','rt') as ledger:
        commitments={(r['clock'],r['block']):r for r in map(json.loads,ledger) if r['kind']=='issue'}
    assert list(commitments)==[(c,t) for c in ('delayed','prompt') for t in range(48)]
    with gzip.open(directory/'panels.csv.gz','rt',newline='') as f, target.open('xb') as out, gzip.GzipFile(filename='',mode='wb',fileobj=out,mtime=0,compresslevel=3) as z, io.TextIOWrapper(z,encoding='utf-8',newline='') as text:
        source=csv.DictReader(f);table=csv.writer(text,lineterminator='\n')
        table.writerow((*KEYS,'q','g',*('b_'+s for s in STATES)))
        seen=[]
        for ix,items in itertools.groupby(source,lambda row:(row['clock'],int(row['block']))):
            rows=list(items); original=commitments[ix];seen.append(ix)
            assert len(rows)==original['rows']
            for arm in ('bank','domain_direct'):
                joints=[[float(r[f'p_{arm}_{s}']) for s in STATES] for r in rows]
                ms=[float(r[f'm_{arm}']) for r in rows]
                assert sig(joints,ms)==original['sha256'][arm],(ix,arm)
            for r in rows:
                table.writerow((*(r[k] for k in KEYS),r['m_bank'],r['m_domain_direct'],*(r['p_bank_'+s] for s in STATES)))
        assert seen==list(commitments)
    return sha(target)

def execute(site,out,pricing=False):
    location=paths(site);out=out.resolve();out.mkdir(parents=True,exist_ok=True)
    underlying=out/'native' if (out/'native/execution_receipt.json').exists() else location['native']
    name='incremental_costs.json' if pricing else 'transform_receipt.json'
    if (out/name).exists():raise FileExistsError(out/name)
    lock=read(HERE/'transform_lock.json')
    for k,h in lock['sha256'].items():assert sha(ROOT/k)==h,k
    start=datetime.now(timezone.utc).isoformat();elapsed=perf_counter()
    with tempfile.TemporaryDirectory() as temp:
        stage=Path(temp);names=[]
        for f in (PREVIOUS/'isolate.py',HERE/'field_transform.py',HERE/'cohorts.py',HERE.parent/'prototype/transform.py'):
            k=str(f.relative_to(ROOT));staged=stage/k;staged.parent.mkdir(parents=True,exist_ok=True);shutil.copyfile(f,staged)
            assert sha(staged)==lock['sha256'][k];names.append(k)
        source=stage/'issue_inputs.csv.gz';inputs_sha=project(underlying,source);names.append(source.name)
        args=['--source',str(source),'--output-dir',str(stage/'output')]
        if pricing:
            orig=read(out/'transform_receipt.json');assert orig['projected_inputs_sha256']==inputs_sha
            expected={c:[{} for _ in range(48)] for c in ('delayed','prompt')}
            with gzip.open(out/'transform_issues.jsonl.gz','rt') as f:
                for r in map(json.loads,f):expected[r['clock']][r['block']][r['arm']]=r['sha256']
            assert all(set(b)==set(ARMS) for cc in expected.values() for b in cc)
            write(stage/'expectations.json',expected);names.append('expectations.json');args+=['--expectations',str(stage/'expectations.json')]
        invoke(stage,dict(module=str((HERE/'field_transform.py').relative_to(ROOT)),inputs=names,arguments=args,scenario=site,action='transform_price' if pricing else 'transform_issue'))
        if pricing:
            prices=read(stage/'output/incremental_costs.json');prices.update(boundary=read(stage/'output/boundary.json'),transform_receipt_sha256=sha(out/'transform_receipt.json'));write(out/name,prices)
        else:
            for n in OUTPUTS:shutil.copyfile(stage/'output'/('boundary.json' if n=='transform_boundary.json' else n),out/n)
            write(out/name,dict(status='passed',site=site,started_utc=start,finished_utc=datetime.now(timezone.utc).isoformat(),
                elapsed_seconds=perf_counter()-elapsed,native_panel_sha256=sha(underlying/'panels.csv.gz'),projected_inputs_sha256=inputs_sha,
                native_receipt_sha256=sha(underlying/'execution_receipt.json'),native_commitments_sha256=sha(underlying/'commitments.jsonl.gz'),
                implementation_lock_sha256=sha(HERE/'transform_lock.json'),protocol_lock_sha256=sha(HERE/'protocol_lock.json'),
                sha256={n:sha(out/n) for n in OUTPUTS},issues=96,arm_issues=384,source_kind='fresh frozen learner' if site=='broadway_2019' else 'exact R25 panel'))
    print(site,name,sha(out/name),flush=True)

def combine_costs(site,out):
    native=out/'native' if (out/'native/standalone_costs.json').exists() else paths(site)['native']
    inputs=read(native/'standalone_costs.json');increment=read(out/'incremental_costs.json');result={}
    for clock,policies in inputs['clocks'].items():
        baseline=policies['domain_direct'];result[clock]={}
        for a in ARMS:
            inc=increment['clocks'][clock][a]['scored']; native_us=baseline['median_scored_issue_us_per_hour']
            result[clock][a]=dict(incremental_us_per_hour=inc['median_us_per_hour'],native_standalone_issue_us_per_hour=native_us,
               component_sum_issue_us_per_hour=native_us+inc['median_us_per_hour'],native_standalone_release_us_per_hour=baseline['median_scored_release_us_per_hour'],
               incremental_peak_traced_bytes=inc['peak_traced_bytes'],native_traced_peak_bytes=baseline['trace']['total_traced_bytes'],
               peak_traced_sum_upper_estimate_bytes=inc['peak_traced_bytes']+baseline['trace']['total_traced_bytes'],
               transform_state_between_issues_bytes=0,native_calendar_peak_numeric_bytes=baseline['calendar_peak_numeric_bytes'],
               native_bank_peak_numeric_bytes=baseline['head_peak_numeric_bytes'],native_residual_peak_numeric_bytes=baseline['residual_peak_numeric_bytes'])
    write(out/'transform_costs.json',dict(site=site,clocks=result,native_cost_sha256=sha(native/'standalone_costs.json'),
          incremental_cost_sha256=sha(out/'incremental_costs.json'),scope='Sum of the measured standalone bank/calendar/growth issue time and separately timed transform. Release time is shared unchanged. Transfer costs reuse the pinned R25 native measurements. Archive processing is excluded; fresh direct end-to-end timing is separate.'))

if __name__=='__main__':
    p=argparse.ArgumentParser(description=__doc__);p.add_argument('--site',choices=SITES,required=True);p.add_argument('--directory',type=Path);p.add_argument('--prices-only',action='store_true');p.add_argument('--combine-costs',action='store_true');a=p.parse_args();out=a.directory or paths(a.site)['directory']
    if a.combine_costs:combine_costs(a.site,out)
    else:execute(a.site,out,a.prices_only)
