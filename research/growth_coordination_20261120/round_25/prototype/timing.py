"""Isolated standalone timing and allocation scopes on outcome-independent technical fixtures."""
from collections import Counter, defaultdict
import hashlib
import json
import os
from pathlib import Path
import platform
import resource
from statistics import median
import subprocess
import sys
from time import perf_counter_ns, process_time_ns
import tracemalloc

import numpy as np
import study
from domain_head import DomainHead, r24

HERE = Path(__file__).resolve().parent
sys.path.insert(0, str(study.ORIG))
from gate_head import GateHead

ROWS, WIDTH, WARM, END, CHANGE = 64, 12, 24, 72, 36
TECHNICAL_SEED = 731861
REPEATS = 3
FIXED = {'global':'global','staged':'staged','direct':'direct','fixed_stump':'immediate_stump','fixed_pair':'immediate_pair'}


def fixture(law):
    rng = np.random.default_rng(TECHNICAL_SEED)
    tape = []
    for t in range(END):
        x = rng.integers(0, 2, size=(ROWS, WIDTH), dtype='u1')
        cells = rng.permutation(np.repeat((0,2,3), (16,32,16)))
        x[:,0], x[:,1] = cells // 2, cells % 2
        eta = np.zeros(ROWS)
        if t >= CHANGE:
            if law == 'band':
                eta = np.where(cells == 2, 1.5, -1.5)
            elif law == 'threshold':
                eta = np.where(x[:,0], 1., -1.)
        truth = 1. / (1. + np.exp(-eta))
        y = np.column_stack((rng.random(ROWS) < truth, rng.random(ROWS) < .5)).astype('i1')
        hidden = rng.random(ROWS) < .25
        if t >= WARM:
            y[hidden,0], y[:,1] = -1, -1
        tape.append((np.full((ROWS,4), .25), np.full(ROWS,.5), x, y, truth))
    return tape


def digest_arrays(h, *arrays):
    for a in arrays:
        h.update(np.ascontiguousarray(a, dtype='<f8').view('u1'))


def brief(account):
    if 'state_array_bytes' not in account:
        return dict(numeric_bytes=account.get('peak_numeric_payload_bytes',0), pending=[], history=[])
    return dict(numeric_bytes=account['state_array_bytes'], pending=account['pending_blocks'],
                history=account['history_block_ids'], pending_bytes=account['pending_payload_bytes'],
                history_bytes=account['history_bytes'], certificate_bytes=account.get('certificate_array_bytes',0),
                certificate_lookup_bytes=account.get('certificate_lookup_metadata_bytes',0),
                catalog_metadata_bytes=account.get('catalog_metadata_bytes',0),
                bank_metadata_bytes=account.get('bank_metadata_bytes',0))


def trial(mode, law, delay, tape, certificate, detailed):
    times = Counter()
    cpu = Counter()
    counts = Counter()
    comps = {}
    ledgers = {}
    ages = Counter()
    h = hashlib.sha256()
    def call(component, stage, fn, *args, **kw):
        key = f'{component}/{stage}'
        if not detailed:
            return fn(*args, **kw)
        t0, c0 = perf_counter_ns(), process_time_ns()
        value = fn(*args, **kw)
        cpu[key] += process_time_ns() - c0
        times[key] += perf_counter_ns() - t0
        counts[key] += 1
        return value

    if mode in (*FIXED, *study.CERTIFIED):
        comps['bank'] = call('bank','construct',GateHead,WIDTH,'bank',delay,WARM)
        if mode in FIXED:
            comps['residual'] = call('residual','construct',r24.ResidualHead,WIDTH,FIXED[mode],delay,WARM)
        else:
            comps['residual'] = call('residual','construct',DomainHead,WIDTH,study.CERTIFIED[mode],delay,WARM,
                                     domain=certificate,band_pairs=((0,1),) if mode=='band' else ())
    elif mode in ('rolling','pooled'):
        comps['rate'] = call('rate','construct',study.CountRate,mode=='rolling')
    elif mode != 'truth':
        comps['native'] = call('native','construct',GateHead,WIDTH,mode,delay,WARM)

    def snapshot(label):
        if detailed:
            ledgers[label] = {k:brief(head.accounting()) for k, head in comps.items()}

    def release(i, terminal):
        stage = 'terminal_release' if terminal else 'warm_release' if i < WARM else 'scored_release'
        for k, head in comps.items():
            if k == 'rate':
                call(k,stage,head.release,i,tape[i][3])
            else:
                call(k,stage,head.release,i,tape[i][3],terminal=terminal)

    for t,(base,m,x,y,truth) in enumerate(tape):
        if t >= delay:
            release(t-delay,False)
        stage = ('warm_issue' if t<WARM else 'cut_issue' if t==WARM else
                 'opening_issue' if (t-WARM)%(3+delay)==0 else 'other_scored_issue')
        if 'residual' in comps:
            bank = call('bank',stage,comps['bank'].issue,t,base,x,m=m)
            panel = call('residual',stage,comps['residual'].issue,t,bank.a_probabilities,x,joint=bank.probabilities)
            a, q = panel.a_probabilities, panel.probabilities
            if detailed and panel.ranking is not None:
                for orig in panel.ranking['history_block_ids']:
                    ages[t-orig] += 1
        elif 'rate' in comps:
            q, a = call('rate',stage,comps['rate'].issue,base)
        elif 'native' in comps:
            p=call('native',stage,comps['native'].issue,t,base,x,m=m)
            a,q=p.a_probabilities,p.probabilities
        else:
            a = truth
            q = call('assessment',stage,study.role_joint,truth)
        digest_arrays(h,a,q)
        if t in (WARM-1,WARM,END-1):
            snapshot({WARM-1:'end_warm',WARM:'after_cut',END-1:'before_terminal'}[t])
    for i in range(END-delay,END):
        release(i,True)
        snapshot(f'after_terminal_{i}')
    work = {k:v.accounting() for k,v in comps.items()} if detailed else {}
    return h.hexdigest(),times,cpu,counts,ledgers,ages,work


def plain(a):
    return json.loads(json.dumps(a,default=lambda x:x.item() if isinstance(x,np.generic) else x.tolist()))


def run(mode, law, delay):
    tape, certificate = fixture(law), study.certificate()
    wall0, cpu0 = perf_counter_ns(), process_time_ns()
    traces = [trial(mode,law,delay,tape,certificate,True) for _ in range(REPEATS)]
    h,_,_,calls,state,age,work = traces[0]
    for v in traces[1:]:
        assert v[0]==h and v[3]==calls and v[4]==state and v[5]==age
    components = {}
    for k,n in calls.items():
        components[k] = dict(calls=n, median_ns_per_call=median(v[1][k]/n for v in traces),
                             median_cpu_ns_per_call=median(v[2][k]/n for v in traces))
    stages = {}
    for stage in sorted({k.split('/')[1] for k in calls}):
        keys = [k for k in calls if k.endswith('/'+stage)]
        n = calls[keys[0]]
        assert all(calls[key]==n for key in keys)
        samples = [sum(v[1][k] for k in keys) for v in traces]
        stages[stage] = dict(calls=n, median_full_us=median(samples)/n/1000., sample_total_ns=samples,
            sample_cpu_ns=[sum(v[2][k] for k in keys) for v in traces])
    before_trace_rss=resource.getrusage(resource.RUSAGE_SELF).ru_maxrss*(1 if sys.platform=='darwin' else 1024)
    tracemalloc.start()
    traced=trial(mode,law,delay,tape,certificate,False)[0]
    _, trace_peak=tracemalloc.get_traced_memory()
    tracemalloc.stop()
    assert traced==h
    rss=resource.getrusage(resource.RUSAGE_SELF).ru_maxrss*(1 if sys.platform=='darwin' else 1024)
    counts={}
    for k,c in work.items():
        counts[k]={key:c[key] for key in (
            'warm','scored','cut_work','work','catalog_work','diagnostic_work','peak_history_bytes',
            'peak_pending_rows','peak_pending_payload_bytes','peak_state_array_bytes','peak_group_workspace_bytes',
            'peak_numeric_payload_bytes','peak_state_with_certificate_bytes','peak_returned_ranking_metadata_bytes',
            'peak_validation_workspace_estimate_bytes','peak_catalog_build_workspace_estimate_bytes','peak_returned_forecast_array_bytes',
            'bank_metadata_bytes','catalog_metadata_bytes','certificate_array_bytes','certificate_lookup_metadata_bytes',
            'terminal','domain_errors') if key in c}
    total=[sum(v[1].values()) for v in traces]
    return dict(mode=mode,law=law,delay=delay,issue_sha256=h,complete_native_pass_ns=total,
        median_native_milliseconds=median(total)/1e6,component_stages=components,stages=stages,
        original_history_ages_in_blocks=dict(sorted(age.items())),boundary_state=state,work=counts,
        allocation_trace_peak_bytes=trace_peak,untraced_process_peak_rss_bytes=before_trace_rss,
        process_peak_rss_with_trace_bytes=rss,process_instrumentation_wall_ns=perf_counter_ns()-wall0,
        process_instrumentation_cpu_ns=process_time_ns()-cpu0)


def main():
    if len(sys.argv)==4:
        print(json.dumps(plain(run(sys.argv[1],sys.argv[2],int(sys.argv[3]))),allow_nan=False))
        return
    t0=perf_counter_ns()
    result=[]
    env=dict(os.environ,OPENBLAS_NUM_THREADS='1',VECLIB_MAXIMUM_THREADS='1',OMP_NUM_THREADS='1')
    for law,delay in study.COHORT:
        for mode in study.MODES:
            p=subprocess.run([sys.executable,'-B',str(Path(__file__).resolve()),mode,law,str(delay)],
                             check=True,capture_output=True,text=True,env=env)
            result.append(json.loads(p.stdout))
        print(f'{law} d{delay}: 18 standalone paths completed',flush=True)
    sources={'timing.py':__file__,'domain_head.py':sys.modules['domain_head'].__file__,'study.py':study.__file__,
             'r24_residual_head.py':r24.__file__,'r22_gate_head.py':sys.modules['gate_head'].__file__,
             'r21_a_head.py':study.ORIG.parents[1]/'round_21/prototype/a_head.py',
             'r19_tree_head.py':study.ORIG.parents[1]/'round_19/prototype/tree_head.py'}
    receipt=dict(status='PASS',paths=len(result),seed=TECHNICAL_SEED,warm=WARM,blocks=END,rows=ROWS,width=WIDTH,
                 change=CHANGE,repetitions=REPEATS,machine=platform.machine(),platform=platform.platform(),
                 python=platform.python_version(),numpy=np.__version__,elapsed_ns=perf_counter_ns()-t0,
                 hashes={k:hashlib.sha256(Path(v).read_bytes()).hexdigest() for k,v in sources.items()},
                 scope='One fresh process per technical cohort/arm with 3 untraced serial passes and a fourth separate allocation trace; all original forecasts byte-identical across four passes. Every residual runs an independent full native bank with its own construction, warm, scored and terminal charges. Times sum calls, excluding synthetic tape/declaration input generation, output hashing, external accounting snapshots, detached counterfactual audits, serialization and process startup. Native certificate construction and internal rank comparison included. Opening-stage labels follow the common residual clock for nonresidual arms; native cut on first scored issue. A traced peak includes native construction and deployment, original outputs and digest bookkeeping, excludes prebuilt fixture, and is not added to logical retained arrays. RSS includes Python and inputs. Known-law truth is a post hoc joint expansion benchmark with no training or settlement. For count controls numeric byte scope tracks fixed-width sufficient counts. History ages are original t minus each block actually read at residual openings. Terminal tail snapshots report actual pending and retained history even after the final release. Values are machine- and load-specific.',arms=result)
    (HERE/'timing.json').write_text(json.dumps(receipt,indent=2,allow_nan=False)+'\n')


if __name__=='__main__':
    main()
