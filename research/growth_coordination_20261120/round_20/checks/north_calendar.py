"""Issue prespecified north-only calendar forecasts from first-due feedback, then score them."""
from collections import Counter,defaultdict
import csv
from datetime import datetime
import gzip
import hashlib
import io
from itertools import combinations,groupby
import json
import math
from pathlib import Path
from statistics import median
from time import perf_counter_ns

import numpy as np
from withheld_north import ARMS,CLOCKS,EVAL,HERE,MONTHS,SOURCE,STATES,getjson,read_assessment,sha

MODES=('direct','paired_calendar','joint_marginal')
SCENARIOS=('masked','natural')
CLOCK_DELAY={'delayed':2,'prompt':1}


def tapes(path):
    with gzip.open(path,'rt',newline='') as f:
        blocks=[];labels=[]
        for month,group in groupby(csv.DictReader(f),key=lambda row:row['timestamp'][:7]):
            stamp=[];cell=[];y=[]
            for row in group:
                t=row['timestamp'];dt=datetime.fromisoformat(t)
                stamp.append(t);cell.append(3*dt.hour+max(0,dt.weekday()-4))
                y.append([int(row[d]) if row[d] else -1 for d in ('north','south')])
            blocks.append((month,tuple(stamp),np.asarray(cell,dtype=np.uint8),(dt.month-1)//3));labels.append(np.asarray(y,np.int8))
    assert len(blocks)==104 and sum(len(b[1]) for b in blocks[:96])==70112 and tuple(b[0] for b in blocks[96:])==MONTHS
    return blocks,labels


class Calendar:
    def __init__(self,mode):
        self.mode=mode;self.counts=np.zeros((5,72,2),dtype=np.int64)
        self.pending={};self.peak=self.counts.nbytes;self.pbytes=0
        self.prior=(1.,2.) if mode=='joint_marginal' else (.5,1.)

    def issue(self,b,quarter,cells):
        busy,n=self.counts[0].T;alpha,strength=self.prior
        pp=(busy+alpha)/(n+strength)
        qb,qn=self.counts[quarter+1].T
        result=((qb+32.*pp)/(qn+32.))[cells]
        self.pending[b]=(quarter,cells.copy());self.pbytes+=cells.nbytes
        self.peak=max(self.peak,self.counts.nbytes+self.pbytes)
        return result

    def release(self,b,y):
        quarter,cells=self.pending.pop(b);self.pbytes-=cells.nbytes
        ok=y[:,0]>=0
        if self.mode!='direct':ok&=y[:,1]>=0
        busy=ok&(y[:,0]==1)
        if np.any(ok):
            delta=np.stack((np.bincount(cells[busy],minlength=72),np.bincount(cells[ok],minlength=72)),axis=1)
            self.counts[0]+=delta;self.counts[quarter+1]+=delta
        return int(ok.sum()),int(busy.sum())


def trace(blocks,tape,mode,delay):
    h=Calendar(mode);predictions=[];work=defaultdict(Counter);ns=Counter()
    def release(due,phase):
        start=perf_counter_ns();n,busy=h.release(due,tape[due]);ns[phase+'_release']+=perf_counter_ns()-start
        r=work['released_warm_origins' if due<96 else 'released_target_origins']
        r.update(hours=len(tape[due]),eligible=n,busy=busy,excluded=len(tape[due])-n,pooled_and_quarter_case_updates=2*n,
                 dense_count_cell_additions=288*int(n>0),blocks=1)
    for b,(_,_,cells,q) in enumerate(blocks):
        phase='warm' if b<96 else 'scored'
        if b>=delay:release(b-delay,phase)
        start=perf_counter_ns();p=h.issue(b,q,cells);ns[phase+'_issue']+=perf_counter_ns()-start
        r=work[phase+'_issue'];r.update(blocks=1,issued_rows=len(cells),pooled_cell_probabilities=72,quarter_cell_probabilities=72)
        if b>=96:predictions.append(p)
    for due in range(len(blocks)-delay,len(blocks)):release(due,'terminal')
    assert h.pbytes==0 and sum(w['eligible'] for w in work.values())==h.counts[0,:,1].sum()
    assert np.array_equal(h.counts[0],h.counts[1:].sum(axis=0))
    return predictions,dict(fixed_int64_count_entries=h.counts.size,fixed_state_bytes=h.counts.nbytes,
                peak_retained_numeric_bytes=h.peak,peak_pending_cell_bytes=h.peak-h.counts.nbytes,counts=work),ns


def repeat_trace(blocks,tape,mode,delay):
    ref=None;samples=[]
    for i in range(5):
        pred,work,ns=trace(blocks,tape,mode,delay)
        if i==0:ref=pred;first=work
        else:assert all(np.array_equal(a,b) for a,b in zip(ref,pred,strict=True)) and work==first
        samples.append(ns)
    times={k:int(median([n[k] for n in samples])) for k in samples[0]}
    return ref,{**first,'passes':5,'phase_median_ns':times,'per_pass_ns':samples,
                'median_scored_issue_plus_release_us_per_intended_hour':median([n['scored_issue']+n['scored_release'] for n in samples])/5831/1000}


def parse_original(pins,grids):
    receipt=getjson(EVAL/'execution_receipt.json')
    for k in ('panels.csv.gz','commitments.jsonl.gz'):
        pins[k]=sha(EVAL/k);assert pins[k]==receipt['sha256'][k]
    pins['execution_receipt.json']=sha(EVAL/'execution_receipt.json')
    domain=getjson(EVAL/'domain.json');extra_arms=tuple(domain['arms']);assert len(extra_arms)==15 and set(ARMS)<=set(extra_arms)
    assert sha(EVAL/'domain.json')==receipt['sha256']['domain.json'];pins['domain.json']=sha(EVAL/'domain.json')
    commits={}
    with gzip.open(EVAL/'commitments.jsonl.gz','rt') as f:
        for line in f:
            x=json.loads(line)
            if x['kind']=='issue' and x['origin']>=96:commits[x['scenario'],x['clock'],x['origin']]=x
    vals={};checked=0
    with gzip.open(EVAL/'panels.csv.gz','rt',newline='') as f:
        rr=csv.DictReader(line for j,line in enumerate(f) if j==0 or ',scored,' in line[:32])
        for (s,c,b),raw in groupby(rr,key=lambda row:(row['scenario'],row['clock'],int(row['block']))):
            block=list(raw);month,stamps,cells,q=grids[b]
            assert [x['timestamp'] for x in block]==list(stamps) and np.array_equal([int(x['cell']) for x in block],cells)
            com=commits.pop((s,c,b));assert len(block)==com['rows']
            out={}
            for a in (extra_arms if s=='masked' else ('base',)):
                joint=np.array([[float(row['p_'+a+'_'+state]) for state in STATES] for row in block])
                assert hashlib.sha256(joint.astype('>f8').tobytes()).hexdigest()==com['arm_sha256'][a];checked+=1
                out[a]=joint[:,1]+joint[:,3]
            vals[s,c,month]=out
    assert not commits and checked==256
    return vals,checked


def metrics(y,p):
    ll={a:np.where(y,-np.log(v),-np.log1p(-v)) for a,v in p.items()}
    n=len(y);arms={};diff={}
    for a,v in ll.items():
        total=math.fsum(v);arms[a]=dict(nats=total,per_reading=total/n if n else None)
    for a,b in combinations(p,2):
        total=math.fsum(ll[a]-ll[b]);distinct=int(np.count_nonzero(p[a]!=p[b]))
        assert abs(total-(arms[a]['nats']-arms[b]['nats']))<2e-12
        diff[a+'_minus_'+b]=dict(nats=total,per_reading=total/n if n else None,differing_rows=distinct)
    return dict(n=n,busy=int(y.sum()),arms=arms,comparisons=diff)


def emit(rows,out):
    with out.open('wb') as raw,gzip.GzipFile(filename='',fileobj=raw,mode='wb',mtime=0) as g,io.TextIOWrapper(g,newline='') as f:
        w=csv.writer(f);w.writerow(('scenario','clock','month','timestamp',*MODES));w.writerows(rows)


def fixture():
    h=[Calendar(a) for a in MODES];cells=np.array([0],np.uint8)
    for a in h:
        assert a.issue(0,0,cells)[0]==a.issue(1,0,cells)[0]==.5
        a.release(0,np.array([[1,-1]]))
    result=[float(a.issue(2,0,cells)[0]) for a in h]
    assert result==[25/33,.5,.5]
    for a in h:a.release(1,np.array([[0,1]]))
    later=[float(a.issue(3,0,cells)[0]) for a in h]
    assert later==[.5,8/33,(32/3)/33]
    return dict(initial=.5,after_north_only=result,after_next_complete=later)


def main():
    pins={s:sha(SOURCE/s) for s in ('feedback_masked.csv.gz','feedback_natural.csv.gz')}
    frozen=getjson(SOURCE/'source_verification.json')['assessed_tables']
    assert all(h==frozen[k]['sha256'] for k,h in pins.items())
    forecasts={};expenses={};ledger=[]
    for s in SCENARIOS:
        grid,tape=tapes(SOURCE/('feedback_'+s+'.csv.gz'))
        if s=='masked':first_grid=grid;warm=[t.copy() for t in tape[:96]]
        else:
            assert all(a[1]==b[1] and np.array_equal(a[2],b[2]) for a,b in zip(first_grid,grid,strict=True))
            assert all(np.array_equal(a,b) for a,b in zip(warm,tape[:96],strict=True))
        for c,delay in CLOCK_DELAY.items():
            mode_out={};expenses[s,c]={}
            for mode in MODES:mode_out[mode],expenses[s,c][mode]=repeat_trace(grid,tape,mode,delay)
            for j,(month,stamps,_,_) in enumerate(grid[96:]):
                vals={a:mode_out[a][j] for a in MODES};forecasts[s,c,month]=vals
                ledger.extend((s,c,month,t,*(vals[a][h] for a in MODES)) for h,t in enumerate(stamps))
    out=HERE/'north_calendar.issues.csv.gz';emit(ledger,out)
    # Only after the original fixed calendar paths have completed, join assessment and archived policies.
    assess,order,counts,receipts=read_assessment();pins.update(receipts)
    assert [t for _,stamps,_,_ in grid[96:] for t in stamps]==order
    other,n= parse_original(pins,grid)
    clean={};worst=0.
    for s in SCENARIOS:
        clean[s]={}
        for c in CLOCKS:
            z={};clean[s][c]=z
            for subset,ncase in (('withheld',2351),('known',5590)):
                sub={'months':{}};z[subset]=sub;all_y=[];all_ps=defaultdict(list)
                for j,month in enumerate(MONTHS):
                    stamps=grid[96+j][1]
                    assert not set(forecasts[s,c,month])&set(other[s,c,month])
                    values={**forecasts[s,c,month],**other[s,c,month]}
                    err=float(np.max(abs(values['joint_marginal']-values['base'])));worst=max(worst,err);assert err<=3e-16
                    keep=np.array([assess[t][0] is not None and (subset=='known' or assess[t][1]) for t in stamps])
                    y=np.array([assess[t][0] for i,t in enumerate(stamps) if keep[i]],dtype=np.int8)
                    ps={a:v[keep] for a,v in values.items()};sub['months'][month]=metrics(y,ps)
                    all_y.append(y)
                    for a,v in ps.items():all_ps[a].append(v)
                total=metrics(np.concatenate(all_y),{a:np.concatenate(v) for a,v in all_ps.items()})
                assert total['n']==ncase
                for key,d in total['comparisons'].items():assert abs(d['nats']-math.fsum(m['comparisons'][key]['nats'] for m in sub['months'].values()))<1e-12
                sub['total']=total
    result=dict(registration_sha256=sha(HERE/'north_calendar.protocol.md'),checker_sha256=sha(Path(__file__)),source_sha256=pins,
        fixture=fixture(),additional_context='All other issued masked arms shown descriptively. Named controls fixed in the registration are obs, complete, base, bank_obs, bank_complete.',official_joint_forecast_digests_verified=n,maximum_original_vs_analytic_north_probability_error=worst,
        issuance_sha256=sha(out),denominators=counts,results=clean,
        expenses={s:{c:expenses[s,c] for c in CLOCKS} for s in SCENARIOS},
        timing_scope='Five deterministic passes. Median time for calendar.issue and release arithmetic on original pending features. Shared source preparation, assessment, condition slicing and serialization excluded. Peak numeric storage includes count arrays and pending uint8 cell IDs; temporary arithmetic, Python objects and published ledgers excluded.')
    (HERE/'north_calendar.json').write_text(json.dumps(result,indent=1,allow_nan=False)+'\n')
    for s in SCENARIOS:
        for c in CLOCKS:
            for subset in ('withheld','known'):
                a=clean[s][c][subset]['total']
                print(s,c,subset,a['n'],{k:round(v['nats'],3) for k,v in a['arms'].items()})
    return result


if __name__=='__main__':main()
