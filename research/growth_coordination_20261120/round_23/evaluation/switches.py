"""Apply the frozen compact switch runner to one native site/clock issuance."""
import argparse
from collections import Counter, defaultdict
import csv
import gzip
import hashlib
from itertools import groupby
import json
import math
from pathlib import Path
import resource
import sys
from time import perf_counter, process_time
from types import SimpleNamespace

import numpy as np

HERE=Path(__file__).resolve().parent
ROOT=HERE.parents[3]
sys.path.insert(0,str(HERE.parent/'prototype'))
from switch_head import Block, decompose, forecast_digest, search_digest
from worker import BLOCKS, WARM, CLOCKS, SITES, STATES, ReleaseTape, array_sha, month_start, panel
from storage import compressed, sha, write_json

RESOURCES={'fremont':'65db-xm6k','thomas':'t8i6-tipf'}
ARMS=('guarded','unguarded')
METRICS=('held_zero','held_one','held','all_zero','all_one','all')

def read(path):
    return json.loads(path.read_bytes())

def check_lock():
    lock=read(HERE/'switch_lock.json')
    for k,h in lock['sha256'].items():
        assert sha(ROOT/k)==h,k

def check_files(directory, receipt):
    for k in ('bases.csv.gz','panels.csv.gz','issues.jsonl.gz','commitments.jsonl.gz'):
        assert sha(directory/k)==receipt['sha256'][k],k

def groups(path,clock):
    with gzip.open(path,'rt',newline='') as stream:
        rows=(r for r in csv.DictReader(stream) if r['clock']==clock)
        for t,group in groupby(rows,key=lambda row:int(row['block'])):
            yield t,list(group)

def scope_price(p,y,held):
    def component(take):
        z=float((-np.log1p(-p[take & (y==0)])).sum())
        o=float((-np.log(p[take & (y==1)])).sum())
        return z,o,z+o
    return dict(zip(METRICS,(*component(held),*component(y>=0)),strict=True))

def load_case(site,clock,native,source):
    first=month_start(site)
    issue_rows={}
    releases={}
    with gzip.open(native/'commitments.jsonl.gz','rt') as stream:
        for line in stream:
            r=json.loads(line)
            if r['clock']==clock:
                (issue_rows if r['kind']=='issue' else releases)[r['origin']]=r
    decisions={}
    with gzip.open(native/'issues.jsonl.gz','rt') as stream:
        for line in stream:
            r=json.loads(line)
            if r['clock']==clock and r['kind']=='issue':
                decisions[r['block']]=r['arms']
    expected={arm:defaultdict(list) for arm in ARMS}
    assessed=[];blocks=[];counts=[]
    with gzip.open(source/'feedback.csv.gz','rt') as fb,gzip.open(source/'assessment.csv.gz','rt') as af:
        tape=ReleaseTape(fb,site);audit=csv.DictReader(af)
        for (t,bases),(s,issued) in zip(groups(native/'bases.csv.gz',clock),groups(native/'panels.csv.gz',clock),strict=True):
            assert t==s==len(blocks)
            block=panel(first+t)
            stamps=[st.isoformat() for st in block.stamps]
            assert stamps==[r['timestamp'] for r in issued]==[r['timestamp'] for r in bases]
            y=tape.release(t,block);q=np.array([[r['q'+k] for k in STATES] for r in bases],dtype='f8')
            m=np.array([r['m'] for r in bases],dtype='f8')
            for key,arr,dt in [('original_q',q,'>f8'),('original_m',m,'>f8'),('features',block.bits,'i1')]:
                assert array_sha(arr,dt)==issue_rows[t][key+'_sha256']
            assert array_sha(y,'i1')==releases[t]['feedback_sha256']
            blocks.append(Block(q,block.bits,y,m))
            rows=[next(audit) for st in stamps];assert stamps==[r['timestamp'] for r in rows]
            fields=SITES[site][1:]
            physical=np.array([[int(r[k]) if r[k] else -1 for k in fields] for r in rows],dtype='i1')
            held=np.array([t>=WARM and hashlib.sha256(('R23-A|'+RESOURCES[site]+'|'+st[:10]).encode()).digest()[0]<64 for st in stamps])
            visible=physical.copy()
            if t>=WARM:
                visible[:,1]=-1;visible[held,0]=-1
            assert np.array_equal(visible,y)
            a=physical[:,0];assessed.append((a,held))
            counts.append({p+k:int((sel & (a==n)).sum()) for p,sel in [('held_',held),('all_',a>=0)] for n,k in [(0,'zero'),(1,'one')]})
            if t<WARM:continue
            for arm in ARMS:
                p=np.array([[r['p_'+arm+'_'+k] for k in STATES] for r in issued],dtype='f8')
                marginal=np.array([r['m_'+arm] for r in issued],dtype='f8')
                assert array_sha(p,'>f8')==issue_rows[t]['arm_sha256'][arm]
                assert array_sha(marginal,'>f8')==issue_rows[t]['arm_m_sha256'][arm]
                view=SimpleNamespace(block_id=t,probabilities=p,a_probabilities=marginal,ranking=decisions[t][arm]['ranking'])
                expected[arm]['issue_hashes'].append(forecast_digest(view))
                expected[arm]['search_hashes'].append(search_digest(view))
                for key,value in scope_price(marginal,a,held).items():
                    expected[arm][key].append(value)
        tape.exhausted();assert next(audit,None) is None and len(blocks)==BLOCKS
    return blocks,assessed,counts,expected

def table(path,rows):
    with path.open('w',newline='') as f:
        writer=csv.DictWriter(f,fieldnames=list(rows[0]),lineterminator='\n')
        writer.writeheader();writer.writerows(rows)

def analyze(site,clock,original,out):
    check_lock()
    started=perf_counter();cpu=process_time()
    rec=read(original/'execution_receipt.json')
    assert rec['site']==site
    check_files(original,rec)
    blocks,labels,counts,expected=load_case(site,clock,original,HERE/'source'/site)
    def assessor(t,panel):
        return scope_price(panel.a_probabilities,*labels[t])
    result=decompose(blocks,WARM,CLOCKS[clock],assess=assessor)
    native=result['native']
    for arm in ARMS:
        for k in ('issue_hashes','search_hashes'):
            assert native[arm][k]==expected[arm][k],(arm,k)
        for k in METRICS:
            np.testing.assert_array_equal(native[arm]['metrics'][k],expected[arm][k])
    out.mkdir(parents=True,exist_ok=True)
    if (out/'summary.json').exists():raise FileExistsError(out)
    costs=result.pop('timing')
    with compressed(out/'paths.json.gz') as file:
        json.dump(result,file,separators=(',',':'),sort_keys=True,allow_nan=False)
        file.write('\n')
    switches=[];horizons=[];summaries={}
    for order,path in result['orders'].items():
        init=native[path['continuation_rule']]
        previous={key:list(init[key]) for key in ('issue_hashes','search_hashes','trees')}
        agg={k:np.zeros(BLOCKS-WARM) for k in METRICS}
        early=Counter();later=Counter()
        for j,event in enumerate(path['switches']):
            t=event['issue_id'];assert t==WARM+j
            size=BLOCKS-t
            changed=event['changed']
            changed_indices={}
            for key in previous:
                if changed:
                    after=event['suffix_'+key];assert len(after)==size
                    changed_indices[key]=[i for i,(a,b) in enumerate(zip(previous[key][j:],after,strict=True)) if a!=b]
                    previous[key][j:]=after
                else:changed_indices[key]=[]
            deltas=event['metric_delta'] if changed else {k:[0.]*size for k in METRICS}
            review=(event['release'] or {}).get('review') or {}
            row=dict(order=order,switch=t,month=original_month(site,t),changed=changed,
                     review_origin=review.get('origin'),edit=review.get('edit'),reason=review.get('reason'),
                     g_role=event['g_role'],u_role=event['u_role'],remaining=size,
                     actual_suffix_visits=size if changed else 0,hybrid_sha256=event['hybrid_sha256'])
            for key,label in [('issue_hashes','forecast'),('search_hashes','search'),('trees','tree')]:
                when=changed_indices[key]
                row[label+'_changes']=len(when)
                row['first_'+label+'_change']=next((t+i for i in when),None)
                row['first_later_'+label+'_change']=next((t+i for i in when if i>=3),None)
            for k,values in deltas.items():
                near=math.fsum(values[:3]);tail=math.fsum(values[3:])
                row['first3_'+k]=near;row['later_'+k]=tail;row['total_'+k]=near+tail
                early[k]+=near;later[k]+=tail;agg[k][j:]+=values
            row['held_sign_reversal']=row['first3_held']*row['total_held']<0 and min(abs(row['first3_held']),abs(row['total_held']))>1e-10
            switches.append(row)
            for i in range(size):
                horizons.append(dict(order=order,switch=t,target=t+i,horizon=i+1,**counts[t+i],
                    forecast_changed=i in changed_indices['issue_hashes'],search_changed=i in changed_indices['search_hashes'],
                    tree_changed=i in changed_indices['trees'],**{k+'_gain':v[i] for k,v in deltas.items()}))
        final=native[path['prefix_rule']]
        for key in previous:assert previous[key]==final[key],(order,key)
        totals={}
        for k in METRICS:
            g=native['guarded']['metrics'][k];u=native['unguarded']['metrics'][k]
            diff=np.array(u)-np.array(g)
            np.testing.assert_allclose(diff,agg[k],rtol=0,atol=1e-10)
            totals[k]=dict(first3=early[k],later=later[k],sum=early[k]+later[k],endpoint=math.fsum(diff),
                           guarded_loss=math.fsum(g),unguarded_loss=math.fsum(u))
        rows=[s for s in switches if s['order']==order]
        summaries[order]=dict(metrics=totals,changed_switches=sum(s['changed'] for s in rows),
            sign_reversals=sum(s['held_sign_reversal'] for s in rows),
            switch_count=len(rows),changed_forecast_visits=sum(s['forecast_changes'] for s in rows),
            changed_search_visits=sum(s['search_changes'] for s in rows))
    table(out/'switches.csv',switches);table(out/'horizons.csv',horizons)
    totals={k:sum(x[k] for x in counts[WARM:]) for k in counts[0]}
    terminals={a:native[a]['terminal_releases'] for a in ARMS}
    write_json(out/'summary.json',dict(site=site,clock=clock,measurement_counts=totals,terminal_releases=terminals,
        terminal_future_exposure=0,orders=summaries,work=result['work'],native_hashes={a:native[a]['path_sha256'] for a in ARMS},
        sha256={n:sha(out/n) for n in ('paths.json.gz','switches.csv','horizons.csv')},lock_sha256=sha(HERE/'switch_lock.json')))
    peak=resource.getrusage(resource.RUSAGE_SELF).ru_maxrss
    write_json(out/'runtime.json',dict(engine=costs,full_case_elapsed_seconds=perf_counter()-started,
        full_case_cpu_seconds=process_time()-cpu,process_peak_rss_bytes=int(peak if sys.platform=='darwin' else peak*1024),
        scope='Fresh per-site per-clock process including loading the committed native panels, checking original signatures, attribution, aggregation and writing evidence. Engine scope excludes adapter and archive.'))
    print(site,clock,totals,summaries['G_prefix']['metrics']['held'],flush=True)

def original_month(site,t):
    year,month=divmod(month_start(site)+t,12)
    return f'{year:04d}-{month+1:02d}'

if __name__=='__main__':
    parser=argparse.ArgumentParser(description=__doc__)
    parser.add_argument('--site',required=True,choices=SITES)
    parser.add_argument('--clock',required=True,choices=CLOCKS)
    parser.add_argument('--directory',type=Path)
    parser.add_argument('--output-dir',type=Path)
    args=parser.parse_args()
    original=args.directory or HERE/args.site
    analyze(args.site,args.clock,original,args.output_dir or original/'switches'/args.clock)
