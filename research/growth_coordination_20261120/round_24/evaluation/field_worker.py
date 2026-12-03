"""Issue five frozen residual heads on the live, verified Round 23 bank."""
import argparse
from collections import Counter,defaultdict
from contextlib import ExitStack
import csv
from dataclasses import replace
import gc
import gzip
import hashlib
import json
import resource
from pathlib import Path
from statistics import median
import sys
from time import perf_counter_ns,process_time_ns
import tracemalloc

import numpy as np

HERE=Path(__file__).resolve().parent
SERIES=HERE.parents[1]
sys.path.append(str(SERIES/'round_23/evaluation'))
from worker import Calendar,GateHead,ReleaseTape,month_start,panel,SITES,STATES,CLOCKS,WARM,BLOCKS,array_sha
from storage import compressed,sha,write_json
sys.path.insert(0,str(HERE/'source'))
from inputs import load_inputs
sys.path.insert(0,str(HERE.parent/'prototype'))
from residual_head import ResidualHead

ARMS=('direct','global','staged','fixed_stump','fixed_pair','bank')
DETERMINISTIC=('panels.csv.gz','issues.jsonl.gz','confirmations.csv.gz','commitments.jsonl.gz','work.json')

def clean(value):
    if isinstance(value,np.ndarray):return value.tolist()
    if isinstance(value,np.generic):return value.item()
    if hasattr(value,'__dict__'):return vars(value)
    raise TypeError(type(value))

def packed(value):
    return json.dumps(value,default=clean,sort_keys=True,separators=(',',':'),allow_nan=False)

def jsonline(handle,row):
    handle.write(packed(row)+'\n')

def stream_hash(p,m):
    h=hashlib.sha256()
    for array in (p,m):h.update(np.ascontiguousarray(array,dtype='>f8').tobytes())
    return h.hexdigest()

class PackedInput:
    def __init__(self,path,site):
        self.data=load_inputs(path)
        self.blocks=[panel(month_start(site)+t) for t in range(BLOCKS)]
        self.stamps=[[v.isoformat() for v in b.stamps] for b in self.blocks]
        self.start=np.cumsum([0]+[len(b.stamps) for b in self.blocks])
        np.testing.assert_array_equal(self.start,self.data['start'])
        assert self.start[WARM]==17516 and self.start[-1]==35056
        for t,block in enumerate(self.blocks):
            s=self.interval(t)
            assert np.array_equal(self.data['x'][s],block.bits)
            assert np.array_equal(self.data['timestamp'][s],np.asarray(self.stamps[t],dtype='S25'))
    def interval(self,t):return slice(self.start[t],self.start[t+1])

class LiveBank:
    def __init__(self,delay):
        self.cal=Calendar('base')
        self.bank=GateHead(26,'bank',delay,WARM)
    def issue(self,t,block):
        cal=self.cal.issue(t,block)
        model=self.bank.issue(t,cal.auxiliary,block.bits,m=cal.marginal)
        return cal,model
    def release(self,t,y,terminal):
        bank=self.bank.release(t,y,terminal=terminal)
        cal=self.cal.release(t,y)
        return dict(calendar=cal,bank=bank)
    def accounting(self):return dict(calendar=self.cal.accounting(),bank=self.bank.accounting())

class Meter:
    def __init__(self,trace):
        self.elapsed=defaultdict(Counter);self.cpu=defaultdict(Counter);self.peaks=Counter()
        self.trace=trace
    def call(self,bucket,phase,fn,*args,**kwargs):
        if self.trace:
            tracemalloc.reset_peak();before=tracemalloc.get_traced_memory()[0]
        wall=perf_counter_ns();cpu=process_time_ns()
        result=fn(*args,**kwargs)
        self.cpu[bucket][phase]+=process_time_ns()-cpu
        self.elapsed[bucket][phase]+=perf_counter_ns()-wall
        if self.trace:
            after,peak=tracemalloc.get_traced_memory()
            self.peaks['total_traced_bytes']=max(self.peaks['total_traced_bytes'],peak)
            self.peaks['over_entry_bytes']=max(self.peaks['over_entry_bytes'],peak-before)
            self.peaks['temporary_above_endpoints_bytes']=max(self.peaks['temporary_above_endpoints_bytes'],peak-max(after,before))
        return result

class Ledgers:
    def __init__(self,stack,out):
        def output(name):return stack.enter_context(compressed(out/name))
        self.panels=csv.writer(output('panels.csv.gz'),lineterminator='\n')
        self.panels.writerow(('scenario','clock','phase','block','month','issue_time','timestamp','cell',
                   *(f'p_{a}_{k}' for a in ARMS for k in STATES),*(f'm_{a}' for a in ARMS)))
        self.shadows=csv.writer(output('confirmations.csv.gz'),lineterminator='\n')
        self.shadows.writerow(('clock','block','timestamp','arm','review_origin','role','m'))
        self.issues=output('issues.jsonl.gz')
        self.commitments=output('commitments.jsonl.gz')
    def issue(self,c,t,inputs,arrs,outputs,meta,signature):
        stamps=inputs.stamps[t];phase='warm' if t<WARM else 'scored';mo=stamps[0][:7]
        tab=np.column_stack([*(arrs[a][0] for a in ARMS),*(arrs[a][1] for a in ARMS)]).tolist()
        for stamp,cell,vals in zip(stamps,inputs.blocks[t].cells,tab,strict=True):
            self.panels.writerow(('permanent',c,phase,t,mo,stamps[0],stamp,int(cell),*vals))
        for arm,v in outputs.items():
            for role,vector in v.role_a_probabilities.items():
                if v.shadow_index is None:continue
                for stamp,prob in zip(stamps,vector,strict=True):
                    self.shadows.writerow((c,t,stamp,arm,v.review_origin,role,prob))
        jsonline(self.issues,dict(clock=c,kind='issue',block=t,month=mo,phase=phase,arms=meta))
        jsonline(self.commitments,dict(clock=c,kind='issue',block=t,rows=len(stamps),sha256=signature))
    def release(self,c,t,y,terminal,bank,decisions):
        jsonline(self.issues,dict(clock=c,kind='release',block=t,terminal=terminal,bank=bank,arms=decisions))
        jsonline(self.commitments,dict(clock=c,kind='release',block=t,terminal=terminal,rows=len(y),
                 known_A=int((y[:,0]>=0).sum()),known_B=int((y[:,1]>=0).sum()),feedback_sha256=array_sha(y,'i1')))

def new_head(arm,delay):
    modes={'fixed_stump':'immediate_stump','fixed_pair':'immediate_pair'}
    return ResidualHead(26,modes.get(arm,arm),delay,WARM)

def issue(head,t,bank,x):
    native=head.issue(t,bank.a_probabilities,x,joint=bank.probabilities)
    # Original marginals are stored independently of the rounded sum of two joint cells.
    # Preserve the R23 joint on every unchanged direct-A row, including warm issues.
    unchanged=native.a_probabilities==bank.a_probabilities
    if np.all(unchanged):
        joint=bank.probabilities
    elif np.any(unchanged):
        joint=native.probabilities.copy()
        joint[unchanged]=bank.probabilities[unchanged]
        joint.setflags(write=False)
    else:
        joint=native.probabilities
    return replace(native,probabilities=joint)

def metadata(p):
    return {k:getattr(p,k) for k in ('state','role_states','ranking','review_origin','shadow_index','pending_review_block')}

def residual_bytes(account):
    return account['peak_state_array_bytes']

def replay(site,c,source,inputs,selected,ledgers=None,expected=None,trace=False):
    delay=CLOCKS[c];meter=Meter(trace)
    live=meter.call('bank','construct',LiveBank,delay)
    heads={a:meter.call('residual','construct',new_head,a,delay) for a in selected if a!='bank'}
    with gzip.open(source,'rt',newline='') as f:
        tape=ReleaseTape(f,site)
        def release(t,terminal):
            y=tape.release(t,inputs.blocks[t])
            ph='terminal_release' if terminal else 'warm_release' if t<WARM else 'scored_release'
            bank=meter.call('bank',ph,live.release,t,y,terminal)
            decisions={a:meter.call('residual',ph,head.release,t,y,terminal=terminal) for a,head in heads.items()}
            if ledgers:ledgers.release(c,t,y,terminal,bank,decisions)
        for t,block in enumerate(inputs.blocks):
            if t>=delay:release(t-delay,False)
            ph='warm_issue' if t<WARM else 'cut_issue' if t==WARM else 'scored_issue'
            cal,bank=meter.call('bank',ph,live.issue,t,block)
            s=inputs.interval(t);data=inputs.data
            for k,v in [('q',cal.auxiliary),('m',cal.marginal),('b',bank.a_probabilities),('bank_joint',bank.probabilities)]:
                assert np.array_equal(data[k][s],v),(site,c,t,k)
            outputs={a:meter.call('residual',ph,issue,h,t,bank,block.bits) for a,h in heads.items()}
            arrs={'bank':(bank.probabilities,bank.a_probabilities)}
            for arm,v in outputs.items():
                arrs[arm]=(v.probabilities,v.a_probabilities)
                same=v.a_probabilities==bank.a_probabilities
                assert np.array_equal(v.probabilities[same],bank.probabilities[same]),(arm,t,'unchanged joint')
            sig={a:stream_hash(*arrs[a]) for a in selected}
            if expected:
                for a in selected:assert sig[a]==expected['issued'][c][t][a],(site,c,t,a)
            if ledgers:
                meta={a:metadata(p) for a,p in outputs.items()}
                ledgers.issue(c,t,inputs,arrs,outputs,meta,sig)
        for t in range(BLOCKS-delay,BLOCKS):release(t,True)
        tape.exhausted()
    work=dict(shared_bank=live.accounting(),arms={a:h.accounting() for a,h in heads.items()})
    if expected:
        official=expected['work'][c]
        assert packed(work['shared_bank'])==packed(official['shared_bank'])
        for a in heads:assert packed(work['arms'][a])==packed(official['arms'][a])
    return work,meter

def operational(site,source,out):
    clocks={};runtime={}
    with ExitStack() as stack:
        ledgers=Ledgers(stack,out)
        for c in CLOCKS:
            inputs=PackedInput(source/(c+'.npz'),site)
            clocks[c],meter=replay(site,c,source/'feedback.csv.gz',inputs,ARMS,ledgers)
            runtime[c]=dict(measured_wall_ns=meter.elapsed,measured_cpu_ns=meter.cpu)
    write_json(out/'work.json',json.loads(packed(dict(site=site,clocks=clocks))))
    peak=resource.getrusage(resource.RUSAGE_SELF).ru_maxrss
    runtime['process_peak_rss_bytes']=int(peak if sys.platform=='darwin' else peak*1024)
    write_json(out/'timing.json',runtime)
    write_json(out/'worker_receipt.json',dict(site=site,sha256={n:sha(out/n) for n in DETERMINISTIC}))

def prices(site,source,out,expected):
    result={}
    for c in CLOCKS:
        inputs=PackedInput(source/(c+'.npz'),site)
        records={a:dict(passes_ns=[],passes_cpu_ns=[]) for a in ARMS}
        for rep in range(4):
            for arm in ARMS[rep:]+ARMS[:rep]:
                if rep==3:
                    gc.collect();tracemalloc.start()
                try:
                    work,meter=replay(site,c,source/'feedback.csv.gz',inputs,[arm],expected=expected,trace=rep==3)
                finally:
                    if rep==3:tracemalloc.stop()
                rec=records[arm]
                def total(table):
                    result=Counter(table['bank']);result.update(table.get('residual',{}))
                    return dict(**table,standalone=result)
                if rep<3:
                    rec['passes_ns'].append(total(meter.elapsed));rec['passes_cpu_ns'].append(total(meter.cpu))
                else:
                    rec['trace']=dict(meter.peaks)
                    rec['medians']={comp:{phase:median(r[comp][phase] for r in rec['passes_ns']) for phase in vals}
                                    for comp,vals in rec['passes_ns'][0].items()}
                    def per(comp,stages):
                        samples=[sum(r.get(comp,{}).get(s,0) for s in stages) for r in rec['passes_ns']]
                        return median(samples)/(17540*1000)
                    rec['median_scored_issue_us_per_hour']=per('standalone',('cut_issue','scored_issue'))
                    rec['median_scored_release_us_per_hour']=per('standalone',('scored_release','terminal_release'))
                    rec['incremental_issue_us_per_hour']=per('residual',('cut_issue','scored_issue'))
                    rec['incremental_release_us_per_hour']=per('residual',('scored_release','terminal_release'))
                    rec['calendar_peak_numeric_bytes']=work['shared_bank']['calendar']['peak_numeric_bytes']
                    rec['head_peak_numeric_bytes']=work['shared_bank']['bank']['peak_state_array_bytes']
                    rec['residual_peak_numeric_bytes']=residual_bytes(work['arms'][arm]) if arm!='bank' else 0
        result[c]=records
    write_json(out/'standalone_costs.json',dict(site=site,clocks=result,scope='Each standalone replay times calls to construct, issue and release the shared calendar and bank and the selected residual. Standalone phase costs sum bank and residual calls inside that actual replay. Three reordered timed passes and one separate Python allocation trace reproduce all original issue commitments and final model counters. Input loading and output-hash checking excluded from timing; allocator scope includes the checks inside replay.'))

if __name__=='__main__':
    parser=argparse.ArgumentParser(description=__doc__)
    parser.add_argument('--site',required=True,choices=SITES)
    parser.add_argument('--source',required=True,type=Path)
    parser.add_argument('--output-dir',required=True,type=Path)
    parser.add_argument('--expectations',type=Path)
    a=parser.parse_args()
    if a.expectations:prices(a.site,a.source,a.output_dir,json.loads(a.expectations.read_bytes()))
    else:operational(a.site,a.source,a.output_dir)
