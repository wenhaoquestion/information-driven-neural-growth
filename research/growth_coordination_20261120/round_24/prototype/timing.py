"""Measure complete standalone bank-plus-residual calls on an unregistered calibration tape."""
from collections import Counter
import hashlib
import json
from pathlib import Path
import resource
from statistics import median
import subprocess
import sys
from time import perf_counter_ns,process_time_ns

import numpy as np

HERE=Path(__file__).resolve().parent
sys.path.insert(0,str(HERE.parents[1]/'round_22/prototype'))
from gate_head import GateHead
from residual_head import ResidualHead

MODES=('bank','global','staged','direct','immediate_stump','immediate_pair')
WARM=24
LENGTH=72


def fixture():
    rng=np.random.default_rng(896240)
    tape=[]
    for t in range(LENGTH):
        x=rng.integers(0,2,size=(64,12),dtype='u1')
        a=np.full(64,.5) if t<36 else 1/(1+np.exp(-(.5*(2*x[:,0].astype(float)-1)+(2*x[:,0].astype(float)-1)*(2*x[:,1].astype(float)-1))))
        y=np.column_stack((rng.random(64)<a,rng.random(64)<.5)).astype('i1')
        if t>=WARM:
            y[rng.random(64)<.25,0]=-1;y[:,1]=-1
        tape.append((np.full((64,4),.25),x,y))
    return tape


def run(mode,delay,tape):
    times=Counter();calls=Counter()
    def call(arm,stage,fn,*args,**kw):
        key=arm+'_'+stage;tic=perf_counter_ns()
        out=fn(*args,**kw)
        times[key]+=perf_counter_ns()-tic;calls[key]+=1
        return out
    bank=call('bank','construct',GateHead,12,'bank',delay,WARM)
    residual=None if mode=='bank' else call('residual','construct',ResidualHead,12,mode,delay,WARM)
    h=hashlib.sha256()
    def release(t,phase):
        y=tape[t][2]
        call('bank',phase,bank.release,t,y,terminal=phase=='terminal_release')
        if residual is not None:call('residual',phase,residual.release,t,y,terminal=phase=='terminal_release')
    for t,(q,x,_) in enumerate(tape):
        if t>=delay:release(t-delay,'warm_release' if t-delay<WARM else 'scored_release')
        stage='warm_issue' if t<WARM else 'opening_issue' if (t-WARM)%(3+delay)==0 else 'other_scored_issue'
        bank_panel=call('bank',stage,bank.issue,t,q,x)
        panel=bank_panel
        if residual is not None:panel=call('residual',stage,residual.issue,t,bank_panel.a_probabilities,x,joint=bank_panel.probabilities)
        for prices in (panel.a_probabilities,panel.probabilities):
            h.update(np.ascontiguousarray(prices,dtype='<f8').view('u1'))
    for t in range(len(tape)-delay,len(tape)):release(t,'terminal_release')
    return h.hexdigest(),counts_dict(calls),counts_dict(times)


def counts_dict(values):
    return dict(sorted(values.items()))


def one(mode,d):
    tape=fixture();samples=[]
    wall=perf_counter_ns();cpu=process_time_ns()
    for _ in range(3):
        h,n,elapsed=run(mode,d,tape)
        if samples:assert h==want and n==counts
        want,counts=h,n
        samples.append(elapsed)
    stages={}
    for stage in ('construct','warm_issue','warm_release','opening_issue','other_scored_issue','scored_release','terminal_release'):
        key='bank_'+stage;nn=n[key];rb='residual_'+stage
        values=[(z[key]+z.get(rb,0))/nn/1e3 for z in samples]
        stages[stage]=dict(calls_per_pass=nn,median_full_us=median(values),samples_full_us=values,
                           median_bank_us=median(z[key]/nn/1e3 for z in samples),
                           median_residual_us=median(z.get(rb,0)/nn/1e3 for z in samples))
    rss=resource.getrusage(resource.RUSAGE_SELF).ru_maxrss
    return dict(mode=mode,delay=d,sha256=want,stages=stages,wall_ns=perf_counter_ns()-wall,
                cpu_ns=process_time_ns()-cpu,process_peak_rss_bytes=rss*(1 if sys.platform=='darwin' else 1024))


def main():
    if len(sys.argv)>1:
        print(json.dumps(one(sys.argv[1],int(sys.argv[2]))));return
    result=[]
    for d in (2,1):
        for m in MODES:
            out=subprocess.run([sys.executable,'-B',str(Path(__file__)),m,str(d)],check=True,capture_output=True,text=True)
            result.append(json.loads(out.stdout))
    source=Path(__file__)
    receipt=dict(status='PASS',sha256=hashlib.sha256(source.read_bytes()).hexdigest(),fixture_seed=896240,
                 fixture_blocks=LENGTH,fixture_warm=WARM,rows=64,features=12,arms=result,
                 scope='Three serial repeated complete deployments in a separate process per arm and clock. Every standalone residual runs its own actual R22 bank. Per-stage times include native call work and exclude generation, assessment, serialization and digest work. RSS is the process lifetime peak including interpreter and tape. Timings are machine-specific.')
    (HERE/'timing.json').write_text(json.dumps(receipt,indent=2)+'\n')

if __name__=='__main__':main()
