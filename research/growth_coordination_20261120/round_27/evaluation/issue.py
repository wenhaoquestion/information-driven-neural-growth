"""Reissue R27 allocations from exact historical R26 probabilities without refitting any model."""
import argparse
import csv
from datetime import datetime,timezone
import gzip
import itertools
import json
import os
from pathlib import Path
import shutil
import subprocess
import sys
import tempfile
from time import perf_counter
from cohorts import ARMS,HERE,KEYS,ROUND25,ROUND26,SITES,STATES,paths
from field_io import compressed,read,sha,sig,write

ROOT=HERE.parents[3]
OUTPUTS=('allocated.csv.gz','allocation_issues.jsonl.gz','allocation_boundary.json')
ISOLATE=ROUND25/'isolate.py'


def projection(site,target):
    cfg=paths(site);native=cfg['native'];prior=cfg['prior'];rec=read(prior/'transform_receipt.json');under=read(native/'execution_receipt.json')
    assert sha(native/'panels.csv.gz')==rec['native_panel_sha256']==under['sha256']['panels.csv.gz']
    assert sha(native/'commitments.jsonl.gz')==rec['native_commitments_sha256']==under['sha256']['commitments.jsonl.gz']
    assert sha(prior/'transformed.csv.gz')==rec['sha256']['transformed.csv.gz'] and sha(prior/'transform_issues.jsonl.gz')==rec['sha256']['transform_issues.jsonl.gz']
    with gzip.open(native/'commitments.jsonl.gz','rt') as f:
        old={(z['clock'],z['block']):z for z in map(json.loads,f) if z['kind']=='issue'}
    with gzip.open(prior/'transform_issues.jsonl.gz','rt') as f:
        prior_sigs={(z['clock'],z['block'],z['arm']):z['sha256'] for z in map(json.loads,f)}
    references={c:[] for c in ('delayed','prompt')};seen=[]
    with gzip.open(native/'panels.csv.gz','rt',newline='') as f,gzip.open(prior/'transformed.csv.gz','rt',newline='') as h,compressed(target) as out:
        table=csv.writer(out,lineterminator='\n');table.writerow((*KEYS,'q','g',*('b_'+s for s in STATES)))
        stream=zip(csv.DictReader(f),csv.DictReader(h),strict=True)
        for (c,t),items in itertools.groupby(stream,lambda pair:(pair[0]['clock'],int(pair[0]['block']))):
            rows=list(items);xy,z=zip(*rows);seen.append((c,t));assert len(rows)==old[c,t]['rows']
            for arm,source,expected in [('bank',xy,old[c,t]['sha256']['bank']),('domain_direct',xy,old[c,t]['sha256']['domain_direct']),
                                      ('casewise',z,prior_sigs[c,t,'casewise']),('subset_common',z,prior_sigs[c,t,'subset_common'])]:
                joints=[[float(row[f'p_{arm}_{s}']) for s in STATES] for row in source];m=[float(row[f'm_{arm}']) for row in source]
                assert sig(joints,m)==expected,(site,c,t,arm)
            assert t==len(references[c]);references[c].append({a:prior_sigs[c,t,a] for a in ('casewise','subset_common')})
            for r,q in rows:
                assert all(r[k]==q[k] for k in KEYS)
                table.writerow((*(r[k] for k in KEYS),r['m_bank'],r['m_domain_direct'],*(r['p_bank_'+s] for s in STATES)))
    assert seen==[(c,t) for c in references for t in range(48)]
    return references


def execute(site,out,pricing=False):
    out=out.resolve();out.mkdir(parents=True,exist_ok=True);target=out/('incremental_costs.json' if pricing else 'allocation_receipt.json')
    if target.exists():raise FileExistsError(target)
    lock=read(HERE/'implementation_lock.json')
    for k,h in lock['sha256'].items():assert sha(ROOT/k)==h,k
    cfg=paths(site);prior=cfg['prior'];native=cfg['native'];start=datetime.now(timezone.utc).isoformat();mark=perf_counter()
    with tempfile.TemporaryDirectory() as tmp:
        stage=Path(tmp);names=[]
        for key in lock['runtime_modules']:
            dest=stage/key;dest.parent.mkdir(parents=True,exist_ok=True);shutil.copyfile(ROOT/key,dest);names.append(key)
            assert sha(dest)==lock['sha256'][key]
        source=stage/'issue_inputs.csv.gz';refs=projection(site,source);input_sha=sha(source);names.append(source.name)
        if pricing:
            rec=read(out/'allocation_receipt.json');assert rec['projected_inputs_sha256']==input_sha
            refs={c:[{} for _ in range(48)] for c in ('delayed','prompt')}
            with gzip.open(out/'allocation_issues.jsonl.gz','rt') as f:
                for r in map(json.loads,f):refs[r['clock']][r['block']][r['arm']]=r['sha256']
            assert all(set(z)==set(ARMS) for rr in refs.values() for z in rr)
        reference=stage/'forecast_signatures.json';write(reference,refs);names.append(reference.name)
        argv=['--source',str(source),'--references',str(reference),'--output-dir',str(stage/'output')]
        if pricing:argv.append('--prices-only')
        write(stage/'boundary_config.json',dict(module=str((HERE/'field_worker.py').relative_to(ROOT)),inputs=names,
            arguments=argv,scenario=site,action='allocator_price' if pricing else 'allocator_issue'))
        env={k:os.environ[k] for k in ('LANG','LC_ALL','PATH','SYSTEMROOT') if k in os.environ}
        env.update({k:'1' for k in ('VECLIB_MAXIMUM_THREADS','OPENBLAS_NUM_THREADS','OMP_NUM_THREADS','MKL_NUM_THREADS')})
        subprocess.run([sys.executable,'-B','-I',str(stage/ISOLATE.relative_to(ROOT))],cwd=stage,env=env,check=True)
        produced=stage/'output'
        if pricing:
            costs=read(produced/'incremental_costs.json');costs.update(boundary=read(produced/'boundary.json'),allocation_receipt_sha256=sha(out/'allocation_receipt.json'));write(target,costs)
        else:
            for name in OUTPUTS:shutil.copyfile(produced/('boundary.json' if name=='allocation_boundary.json' else name),out/name)
            write(target,dict(status='passed',site=site,started_utc=start,finished_utc=datetime.now(timezone.utc).isoformat(),elapsed_seconds=perf_counter()-mark,
                  native_panel_sha256=sha(native/'panels.csv.gz'),transformed_sha256=sha(prior/'transformed.csv.gz'),native_receipt_sha256=sha(native/'execution_receipt.json'),
                  prior_transform_receipt_sha256=sha(prior/'transform_receipt.json'),prior_transform_issues_sha256=sha(prior/'transform_issues.jsonl.gz'),
                  native_commitments_sha256=sha(native/'commitments.jsonl.gz'),implementation_lock_sha256=sha(HERE/'implementation_lock.json'),
                  protocol_lock_sha256=sha(HERE/'protocol_lock.json'),projected_inputs_sha256=input_sha,menu_reference_sha256=sha(reference),
                  sha256={n:sha(out/n) for n in OUTPUTS},issues=96,arm_issues=192))
    print(site,target.name,sha(target),flush=True)


def total_prices(site,out):
    cfg=paths(site);native=cfg['native'];original=read(native/'standalone_costs.json');wrappers=read(out/'incremental_costs.json');prior=read(cfg['prior']/'transform_costs.json');clocks={}
    for c,rows in original['clocks'].items():
        h=rows['domain_direct'];clock={};clocks[c]=clock
        for a in ARMS:
            inc=wrappers['clocks'][c][a]['scored'];old=h['median_scored_issue_us_per_hour']
            clock[a]=dict(incremental_us_per_hour=inc['median_us_per_hour'],incremental_cpu_us_per_hour=inc['median_cpu_us_per_hour'],
                    native_standalone_issue_us_per_hour=old,component_sum_issue_us_per_hour=old+inc['median_us_per_hour'],
                    native_release_us_per_hour=h['median_scored_release_us_per_hour'],incremental_peak_traced_bytes=inc['peak_traced_bytes'],
                    native_traced_peak_bytes=h['trace']['total_traced_bytes'],peak_traced_sum_upper_estimate_bytes=inc['peak_traced_bytes']+h['trace']['total_traced_bytes'],
                    persistent_transform_state_bytes=0)
    write(out/'allocation_costs.json',dict(site=site,clocks=clocks,native_cost_sha256=sha(native/'standalone_costs.json'),
          prior_protected_cost_sha256=sha(cfg['prior']/'transform_costs.json'),incremental_cost_sha256=sha(out/'incremental_costs.json'),
          scope='Sum of measured historical standalone domain_direct bank/calendar/growth and the newly timed allocator or menu (including generating both options from q/g). All trajectories are the original retrospective issues. No live native refit was run. Allocation storage and outcome comparisons are distinct.'))

if __name__=='__main__':
    p=argparse.ArgumentParser(description=__doc__);p.add_argument('--site',required=True,choices=SITES);p.add_argument('--directory',type=Path);p.add_argument('--prices-only',action='store_true');p.add_argument('--combine-costs',action='store_true');args=p.parse_args();out=args.directory or paths(args.site)['directory']
    if args.combine_costs:total_prices(args.site,out)
    else:execute(args.site,out,args.prices_only)
