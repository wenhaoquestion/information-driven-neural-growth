"""Reissue menu and allocator on original forecast slices. This entry point cannot read assessment arrays."""
import argparse
from collections import defaultdict
from concurrent.futures import ProcessPoolExecutor
import hashlib
import importlib.util
import json
import math
from pathlib import Path
import resource
import sys
import time
import zipfile

import numpy as np

HERE=Path(__file__).resolve().parent
ROOT=HERE.parents[3];R26=HERE.parents[1]/'round_26/prototype';R25=HERE.parents[1]/'round_25/prototype/results';OUT=HERE/'results'
# This prior module does not import the outcome assessor.
spec=importlib.util.spec_from_file_location('r26_forecast_reader',R26/'study.py')
prior=importlib.util.module_from_spec(spec);spec.loader.exec_module(prior)
sys.path.append(str(R26))
from transform import EPSILON,issue_arm
OLD=prior.ARMS
NEW=('menu','allocator');ISSUED=(*OLD,*NEW);BOUNDED=(*ISSUED,'oracle')
ALL=(*prior.NATIVE,*BOUNDED)
COHORT=prior.COHORT;SEEDS=prior.SEEDS;STOP=prior.STOP;WARM=prior.WARM;N=prior.N;WINDOWS=prior.WINDOWS
sha=prior.sha;cpu_times=prior.cpu_times;rss=prior.rss;commit=prior.commit;digest=prior.digest
INTS=('k','native_changed','retained_full','retained_partial','retained_none','diff_casewise_exact','diff_casewise_1e12','diff_menu_exact','diff_menu_1e12')
FLOATS=('objective','gap_bound','top_k_cost','max_cost','total_cost','source_predicted_gain')
KEYS=('forecast_hash','detail_hash','schedule_hash','excess_zero','excess_one','worst_order',*INTS,*FLOATS,'path','menu_choice','certificate_json','work_json')


def check_freeze():
    f=HERE/'freeze.json';pins=json.loads(f.read_text())['sha256']
    mandatory=[HERE/n for n in ('study.py','assess.py','allocator.py','STUDY_API.md')]+[R26/'study.py',R26/'transform.py',R26/'results/issuance.json',R25/'controlled.json']
    assert all(x.relative_to(ROOT).as_posix() in pins for x in mandatory)
    for n,h in pins.items():assert sha(ROOT/n)==h,n
    return sha(f)


def serialable(obj):
    if isinstance(obj,dict):return {str(k):serialable(v) for k,v in obj.items()}
    if isinstance(obj,(list,tuple)):return [serialable(v) for v in obj]
    if isinstance(obj,np.ndarray):return serialable(obj.tolist())
    return obj.item() if isinstance(obj,np.generic) else obj


def canonical(v):
    return json.dumps(serialable(v),allow_nan=False,sort_keys=True,separators=(',',':'))


def flatten(work,prefix=''):
    out={}
    for k,v in work.items():
        key=prefix+k
        if isinstance(v,dict):out.update(flatten(v,key+'/'))
        else:
            if not isinstance(v,(int,np.integer)):raise ValueError((key,v))
            out[key]=int(v)
    return out


def selection(p,k):
    order=np.argsort(-p,kind='stable')[:k]
    return np.uint64(sum(1<<int(i) for i in order))


def xentropy(t,p):return -(t*np.log(p)+(1-t)*np.log1p(-p))


def timed(fn,*a,**kw):
    wall=time.perf_counter_ns();cpu=time.process_time_ns();v=fn(*a,**kw)
    return v,time.perf_counter_ns()-wall,time.process_time_ns()-cpu


def captured_account(v,q,g,t,casewise,menu):
    p=v.a_probabilities;select=selection(p,v.k);sch=commit('schedule',t,np.array([select],dtype='<u8'))
    cf=canonical(v.certificate);work=canonical(v.work)
    changed=g!=q;full=changed&(p==g);none=changed&(p==q)
    assert np.all(p>=np.minimum(q,g)) and np.all(p<=np.maximum(q,g)) and np.all(p[~changed]==q[~changed])
    v0=np.asarray(v.excess_zero,'<f8');v1=np.asarray(v.excess_one,'<f8');order=np.asarray(v.worst_order,'u1')
    # SHA-256 over signed binary64 prices, native order, fixed schedule mask, canonical certificate and canonical work.
    parts=(v0,v1,np.asarray(v.worst_cost,'<f8'),order,np.array([select],dtype='<u8'),
           np.frombuffer((cf+'\0'+work).encode(),np.uint8))
    return dict(forecast_hash=commit('forecast',t,v.probabilities,p),detail_hash=commit('allocation',t,*parts),
        schedule_hash=sch,excess_zero=v0,excess_one=v1,worst_order=order,k=v.k,native_changed=int(changed.sum()),
        retained_full=int(full.sum()),retained_partial=int(np.sum(changed&~full&~none)),retained_none=int(none.sum()),
        diff_casewise_exact=int(np.sum(p!=casewise)),diff_casewise_1e12=int(np.sum(abs(p-casewise)>1e-12)),
        diff_menu_exact=int(np.sum(p!=menu)),diff_menu_1e12=int(np.sum(abs(p-menu)>1e-12)),
        objective=v.objective,gap_bound=np.nan if v.gap_bound is None else v.gap_bound,
        top_k_cost=v.top_k_cost,max_cost=v.max_cost,total_cost=math.fsum(v.worst_cost),
        source_predicted_gain=math.fsum(xentropy(g,q)-xentropy(g,p)),path=v.path,menu_choice=v.menu_choice or '',
        certificate_json=cf,work_json=work)


def input_forecasts(law,delay,seed):
    (q,g),(j,_),src=prior.original_forecasts(seed,law,delay);ix=SEEDS.index(seed)
    oldfile=R26/'results'/f'{law}_d{delay}_issues.npz'
    with np.load(oldfile) as old:
        original=old['forecast_hash'][ix];assert np.array_equal(old['source_hash'][ix],src)
    return q,g,j,src,original


def one_issue(q,g,j,t,stamps):
    from allocator import allocate,menu
    older={}
    w=time.perf_counter_ns();cpu=time.process_time_ns()
    for i,k in enumerate(OLD):
        re=issue_arm(k,q,g,joint=j);older[k]=re
        assert np.array_equal(stamps[i],commit('forecast',t,re.probabilities,re.a_probabilities)),(k,t)
    times={'prior_reconstruction':(time.perf_counter_ns()-w,time.process_time_ns()-cpu)};modes={}
    for k,fn in zip(NEW,(menu,allocate)):
        res,w,c=timed(fn,q,g,joint=j);modes[k]=res;times[k]=(w,c)
    chosen=modes['menu'];assert np.array_equal(chosen.a_probabilities,older[chosen.menu_choice].a_probabilities)
    assert np.array_equal(chosen.probabilities,older[chosen.menu_choice].probabilities)
    modes={**older,**modes}
    records=[captured_account(modes[m],q,g,t,older['casewise'].a_probabilities,chosen.a_probabilities) for m in NEW]
    return modes,records,times


def as_arrays(data,keys):
    return {k:np.asarray([[v[k] for v in mode] for mode in data]) for k in keys}


def add_work(data):
    matrices=[np.asarray(a['work_json']) for a in data];fields=set()
    flat=[]
    for m in matrices:
        cells=[flatten(json.loads(str(v))) for v in m.flat];flat.append(cells)
        for v in cells:fields.update(v)
    names=sorted(fields);cidx={nm:i for i,nm in enumerate(names)}
    ops=np.zeros((len(data),*matrices[0].shape,len(names)),dtype='<i8')
    for i,cells in enumerate(flat):
        arr=ops[i].reshape(-1,len(names))
        for j,x in enumerate(cells):
            for nm,v in x.items():arr[j,cidx[nm]]=v
    return ops,names


def issue_seed(args):
    law,d,s=args
    start=time.perf_counter_ns();cpu=time.process_time_ns()
    q,g,j,srch,old=input_forecasts(law,d,s)
    records=[[] for _ in NEW];masks=np.empty((len(ISSUED),STOP),'<u8')
    tm={k:dict(issue_time_ns=[],cpu_time_ns=[]) for k in (*NEW,'prior_reconstruction')}
    for t in range(STOP):
        all_values,vs,per=one_issue(q[t],g[t],j[t],t,old[:,t])
        for i,row in enumerate(vs):records[i].append(row)
        for i,mode in enumerate(ISSUED):masks[i,t]=selection(all_values[mode].a_probabilities,all_values[mode].k)
        for k,(wall,c) in per.items():tm[k]['issue_time_ns'].append(wall);tm[k]['cpu_time_ns'].append(c)
    packet=as_arrays(records,KEYS);packet.update(source_hash=srch,prior_hash=old,schedule_mask=masks)
    return packet,dict(law=law,delay=d,seed=s,wall_ns=time.perf_counter_ns()-start,cpu_ns=time.process_time_ns()-cpu,peak_rss_bytes=rss(),policies=tm)


def publish_archive(path,seeds):
    ops,names=add_work(seeds)
    all_arrays={k:np.stack([a[k] for a in seeds]) for k in seeds[0]};all_arrays['work']=ops
    temp=path.with_suffix('.work')
    prior.save_npz(temp,all_arrays)
    with np.load(temp) as file:
        stamps={k:digest(a) for k,a in all_arrays.items()}
        for k,h in stamps.items():assert digest(file[k])==h
    temp.replace(path)
    return dict(file=path.name,sha256=sha(path),work_fields=names,array_sha256=stamps,
        arrays={k:dict(shape=list(a.shape),dtype=a.dtype.str) for k,a in all_arrays.items()})


def run(out,workers):
    start=time.perf_counter_ns();u0,s0=cpu_times();frozen=check_freeze()
    if (out/'issuance.json').exists():raise FileExistsError('First-issuance receipt already exists here')
    out.mkdir(parents=True,exist_ok=True)
    r26=json.loads((R26/'results/issuance.json').read_text());assert tuple(r26['arms'])==OLD and tuple(r26['seeds'])==SEEDS
    manifest=dict(status='ISSUED',freeze_sha256=frozen,prior_issuance_sha256=sha(R26/'results/issuance.json'),seeds=SEEDS,
        cohort=[dict(law=l,delay=d) for l,d in COHORT],arms=NEW,prior_arms=OLD,schedule_modes=ISSUED,native=prior.NATIVE,
        warm_blocks=WARM,scored_blocks=STOP-WARM,rows=N,k=N//10,epsilon=EPSILON,stems={})
    times=[]
    with ProcessPoolExecutor(max_workers=workers,max_tasks_per_child=1) as pool:
        for l,d in COHORT:
            name=f'{l}_d{d}';base=r26['stems'][name]
            assert sha(R26/'results'/base['file'])==base['sha256'] and sha(R25/(name+'.npz'))==base['source_file_sha256']
            cubes=[]
            for s,(v,tm) in zip(SEEDS,pool.map(issue_seed,[(l,d,s) for s in SEEDS]),strict=True):
                assert tm['seed']==s;cubes.append(v);times.append(tm)
            archive=publish_archive(out/(name+'_issues.npz'),cubes)
            manifest['stems'][name]=dict(law=l,delay=d,prior_file_sha256=base['sha256'],source_file_sha256=base['source_file_sha256'],**archive)
            print(name,'issued and committed',flush=True)
    (out/'issuance.json').write_text(json.dumps(manifest,indent=2)+'\n');u1,s1=cpu_times()
    runtime=dict(freeze_sha256=frozen,issuance_sha256=sha(out/'issuance.json'),wall_ns=time.perf_counter_ns()-start,user_cpu_seconds=u1-u0,
        system_cpu_seconds=s1-s0,workers=workers,peak_worker_rss_bytes=max(r['peak_rss_bytes'] for r in times),streams=times)
    (out/'issue_runtime.json').write_text(json.dumps(runtime,separators=(',',':'))+'\n')


def verify_issuance(out):
    m=json.loads((out/'issuance.json').read_text());assert m['status']=='ISSUED' and tuple(m['seeds'])==SEEDS
    assert tuple(m['arms'])==NEW and tuple(m['schedule_modes'])==ISSUED and set(m['stems'])=={f'{l}_d{d}' for l,d in COHORT}
    assert m['freeze_sha256']==check_freeze() and m['prior_issuance_sha256']==sha(R26/'results/issuance.json')
    for k,r in m['stems'].items():
        assert sha(out/r['file'])==r['sha256'] and sha(R25/(k+'.npz'))==r['source_file_sha256']
        assert sha(R26/'results'/(k+'_issues.npz'))==r['prior_file_sha256']
    return m


if __name__=='__main__':
    parser=argparse.ArgumentParser();parser.add_argument('action',choices=('issue',));parser.add_argument('workers',nargs='?',type=int,default=6,choices=range(1,7))
    parser.add_argument('--output-dir',type=Path,default=OUT);a=parser.parse_args();run(a.output_dir,a.workers)
