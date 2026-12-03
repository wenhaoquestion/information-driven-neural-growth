"""Issue four protections on committed original forecast slices, without opening assessor members."""
import argparse
from concurrent.futures import ProcessPoolExecutor
from contextlib import contextmanager
import hashlib
import json
import math
from pathlib import Path
import resource
import struct
import sys
import time
import zipfile
import numpy as np

HERE=Path(__file__).resolve().parent
ROOT=HERE.parents[3]
ORIG=HERE.parents[1]/'round_25/prototype/results'
OUT=HERE/'results'
COHORT=(('band',2),('band',1),('threshold',2),('stationary',2))
SEEDS=tuple(range(92500,92524))
ARMS=('uniform','casewise','common_hour','common_subset')
NATIVE=('base','root','immediate','guarded','unguarded','bank','pooled','rolling','global','staged','direct','fixed_stump','fixed_pair','domain_staged','domain_direct','domain_pair','band','truth')
ALL=(*NATIVE,*ARMS)
ENDPOINTS=('bank','domain_direct')
WARM,STOP,N=24,216,64
INTS=('k','binding','guard_steps_total','changed_native','retained_full','retained_partial','retained_none','unchanged_native')
FLOATS=('common_weight','lower','upper','residual','top_k_cost','max_cost','total_cost','max_severity','total_raw_movement','total_issued_movement')
VECTORS=('weights','effective_weights','excess_zero','excess_one')
HASHES=('forecast_hash','detail_hash','order_hash')
WORK=tuple(sorted('''validated_direct_values validated_joint_values input_rows ranked_severity_rows ranked_emitted_rows
scored_binary_label_cases unchanged_input_rows joint_copy_rows order_commitment_bytes_hashed identity_issue_fast_path
post_issue_state_bytes exact_input_group_estimate_bytes joint_lift_rows no_growth_despite_disagreement_rows
partial_growth_rows full_growth_rows near_endpoint_guarded_rows exact_interpolations shared_input_array_bytes
returned_array_bytes distinct_input_pairs rounded_cap_check_rank_rows emitted_subset_guard_passes exact_product_evaluations
exact_product_group_factors peak_product_integer_bits floating_root_steps floating_root_group_logs exact_fallback_steps'''.split()))
WORK_PHASES={'warm':(0,24),'full':(24,216),'stable':(24,56),'changed':(56,216),'early_changed':(56,72),'post_early':(72,216),'late':(120,216)}
WINDOWS={k:v for k,v in WORK_PHASES.items() if k!='warm'}


def sha(path):
    with path.open('rb') as f:return hashlib.file_digest(f,'sha256').hexdigest()


def digest(x):
    return hashlib.sha256(np.ascontiguousarray(x).view('u1')).hexdigest()


def commit(tag,t,*arrays):
    h=hashlib.sha256(tag.encode()+b'\0'+struct.pack('<i',t))
    for x in arrays:
        a=np.asarray(x);h.update(np.ascontiguousarray(a,dtype=a.dtype.newbyteorder('<')).view('u1'))
    return np.frombuffer(h.digest(),np.uint8)


def detail(t,v):
    real=[np.asarray(getattr(v,k),dtype='<f8') for k in ('weights','effective_weights','excess_zero','excess_one','worst_cost','severity')]
    integer=[np.asarray(getattr(v,k),dtype='<i8') for k in ('guard_steps','severity_order','worst_order')]
    return commit('protection',t,*real,*integer)


def seal():
    path=HERE/'freeze.json'
    frozen=json.loads(path.read_text())['sha256']
    for k in (HERE/'study.py',HERE/'assess.py',HERE/'STUDY_API.md',HERE/'transform.py',ORIG/'controlled.json'):
        if k.relative_to(ROOT).as_posix() not in frozen:raise RuntimeError(f'Unsealed dependency {k}')
    for name,want in frozen.items():
        if sha(ROOT/name)!=want:raise RuntimeError(f'Frozen source changed {name}')
    return sha(path)


def rss():
    return int(resource.getrusage(resource.RUSAGE_SELF).ru_maxrss*(1 if sys.platform=='darwin' else 1024))


def cpu_times():
    v=[resource.getrusage(k) for k in (resource.RUSAGE_SELF,resource.RUSAGE_CHILDREN)]
    return sum(x.ru_utime for x in v),sum(x.ru_stime for x in v)


def original_forecasts(seed,law,delay):
    """Seek only to the two allowed policy slices in each whitelisted NPY member."""
    def read_pair(z,key):
        assert key in ('a_probabilities','probabilities','forecast_hash')
        with z.open(f'seed_{seed}_{key}.npy') as member:
            major,minor=np.lib.format.read_magic(member)
            if (major,minor)==(1,0):shape,f_order,dtype=np.lib.format.read_array_header_1_0(member)
            elif (major,minor)==(2,0):shape,f_order,dtype=np.lib.format.read_array_header_2_0(member)
            else:raise ValueError((major,minor))
            assert shape[:2]==(len(NATIVE),STOP) and not f_order
            header=member.tell();size=math.prod(shape[1:])*dtype.itemsize
            values=[]
            for name in ENDPOINTS:
                member.seek(header+NATIVE.index(name)*size)
                data=member.read(size);assert len(data)==size
                values.append(np.frombuffer(data,dtype).reshape(shape[1:]))
            return values
    with zipfile.ZipFile(ORIG/f'{law}_d{delay}.npz') as z:
        direct=read_pair(z,'a_probabilities');joints=read_pair(z,'probabilities');hashes=read_pair(z,'forecast_hash')
    for a,p,h in zip(direct,joints,hashes):
        assert np.all((a>0)&(a<1)) and np.all(p>0)
        for t in range(STOP):assert np.array_equal(h[t],commit('forecast',t,p[t],a[t]))
    return direct,joints,np.stack(hashes)


def issue_values(q,g,j,t):
    from transform import issue_arm
    changed=q!=g;nm=int(changed.sum());raw=float(np.abs(q-g).sum())
    for arm in ARMS:
        n0=time.perf_counter_ns();c0=time.process_time_ns()
        v=issue_arm(arm,q,g,joint=j)
        cn=time.process_time_ns()-c0;wn=time.perf_counter_ns()-n0
        a=v.a_probabilities;full=changed&(a==g);none=changed&(a==q);part=changed&~full&~none
        assert np.all(a[~changed]==q[~changed]) and sum(int(w.sum()) for w in (full,none,part))==nm
        scalars=dict(k=v.k,binding=int(v.binding),guard_steps_total=int(np.sum(v.guard_steps)),changed_native=nm,unchanged_native=len(q)-nm,
            retained_full=int(full.sum()),retained_partial=int(part.sum()),retained_none=int(none.sum()),
            common_weight=v.common_weight,lower=v.lower,upper=v.upper,residual=v.residual,top_k_cost=v.top_k_cost,max_cost=v.max_cost,
            total_cost=math.fsum(v.worst_cost),max_severity=float(np.max(v.severity,initial=0)),total_raw_movement=raw,
            total_issued_movement=float(np.abs(a-q).sum()))
        hashes=dict(forecast_hash=commit('forecast',t,v.probabilities,a),detail_hash=detail(t,v),
                    order_hash=np.frombuffer(bytes.fromhex(v.order_sha256),np.uint8))
        yield arm,v,scalars,hashes,wn,cn


def issue_seed(args):
    l,d,s=args
    tic=time.perf_counter_ns();cpu=time.process_time_ns()
    (q,g),(joint,g_joint),src=original_forecasts(s,l,d)
    shape=(len(ARMS),STOP)
    data={k:np.empty(shape,dtype='<i4') for k in INTS}
    data.update({k:np.empty(shape,dtype='<f8') for k in FLOATS})
    data.update({k:np.empty((*shape,32),np.uint8) for k in HASHES})
    data.update({k:np.empty((*shape,N),dtype='<f8') for k in VECTORS})
    times={p:dict(issue_time_ns=[],cpu_time_ns=[]) for p in ARMS};work={k:np.zeros(shape,'<i8') for k in WORK}
    for t in range(STOP):
        for i,(arm,v,sc,hh,wn,cn) in enumerate(issue_values(q[t],g[t],joint[t],t)):
            times[arm]['issue_time_ns'].append(wn);times[arm]['cpu_time_ns'].append(cn)
            for k,n in sc.items():data[k][i,t]=np.nan if n is None else n
            for k,n in hh.items():data[k][i,t]=n
            for k in VECTORS:data[k][i,t]=getattr(v,k)
            for k,val in v.work.items():
                if not isinstance(val,(np.integer,int)):raise TypeError((k,val))
                if k not in work:raise KeyError(f'Unregistered resource counter {k}')
                work[k][i,t]=int(val)
    fields=tuple(sorted(work))
    data['work']=np.stack([work[k] for k in fields],axis=-1);data['source_hash']=src
    measured=dict(law=l,delay=d,seed=s,wall_ns=time.perf_counter_ns()-tic,cpu_ns=time.process_time_ns()-cpu,
                  peak_rss_bytes=rss(),policies=times)
    return s,data,fields,measured


def save_npz(path,arrays):
    with zipfile.ZipFile(path,'w',compression=zipfile.ZIP_DEFLATED,compresslevel=5) as z:
        for k,a in sorted(arrays.items()):
            with z.open(k+'.npy','w',force_zip64=True) as f:np.lib.format.write_array(f,a,allow_pickle=False)


def run(out,workers):
    from transform import EPSILON
    started=time.perf_counter_ns();u0,s0=cpu_times();freeze=seal()
    if (out/'issuance.json').exists():raise FileExistsError('An original issuance manifest already exists in this output directory')
    out.mkdir(parents=True,exist_ok=True)
    source=json.loads((ORIG/'controlled.json').read_text());assert tuple(source['policies'])==NATIVE
    record=dict(status='ISSUED',freeze_sha256=freeze,source_manifest_sha256=sha(ORIG/'controlled.json'),
        seeds=SEEDS,cohort=[dict(law=l,delay=d) for l,d in COHORT],arms=ARMS,native=NATIVE,source_modes=ENDPOINTS,
        warm_blocks=WARM,scored_blocks=STOP-WARM,rows=N,epsilon=EPSILON,arrays={},work_fields=[],stems={})
    times=[]
    with ProcessPoolExecutor(max_workers=workers,max_tasks_per_child=1) as pool:
        for law,delay in COHORT:
            stem=f'{law}_d{delay}';name=stem+'_issues.npz'
            assert sha(ORIG/(stem+'.npz'))==source['ledgers'][stem+'.npz']
            common={};digests={}
            for idx,(seed,data,cols,tm) in enumerate(pool.map(issue_seed,[(law,delay,s) for s in SEEDS])):
                assert seed==SEEDS[idx]
                if record['work_fields']:assert tuple(record['work_fields'])==cols
                else:record['work_fields']=list(cols)
                for k,a in data.items():
                    if k not in common:common[k]=np.empty((len(SEEDS),*a.shape),dtype=a.dtype)
                    common[k][idx]=a
                times.append(tm)
            stage=out/('.'+name+'.work');save_npz(stage,common)
            with np.load(stage) as z:
                for k,a in common.items():
                    row=dict(shape=list(a.shape),dtype=a.dtype.str)
                    assert record['arrays'].setdefault(k,row)==row
                    digests[k]=digest(a);assert digest(z[k])==digests[k]
            stage.replace(out/name)
            record['stems'][stem]=dict(law=law,delay=delay,file=name,sha256=sha(out/name),source_file_sha256=source['ledgers'][stem+'.npz'],array_sha256=digests)
            print(stem,'all original issues authenticated',flush=True)
    assert len(times)==96
    (out/'issuance.json').write_text(json.dumps(record,indent=2)+'\n')
    u1,s1=cpu_times()
    runtime=dict(freeze_sha256=freeze,issuance_sha256=sha(out/'issuance.json'),workers=workers,wall_ns=time.perf_counter_ns()-started,
                 user_cpu_seconds=u1-u0,system_cpu_seconds=s1-s0,peak_worker_rss_bytes=max(t['peak_rss_bytes'] for t in times),streams=times)
    (out/'issue_runtime.json').write_text(json.dumps(runtime,separators=(',',':'))+'\n')


def verify_issuance(out):
    """Check every stratum and all complete seed axes before this process opens any assessment member."""
    m=json.loads((out/'issuance.json').read_text())
    assert m['status']=='ISSUED' and tuple(m['seeds'])==SEEDS and tuple(m['arms'])==ARMS
    assert set(m['stems'])=={f'{l}_d{d}' for l,d in COHORT}
    assert m['freeze_sha256']==seal() and m['source_manifest_sha256']==sha(ORIG/'controlled.json')
    for stem,v in m['stems'].items():
        assert v['sha256']==sha(out/v['file']) and v['source_file_sha256']==sha(ORIG/(stem+'.npz'))
    return m


if __name__=='__main__':
    p=argparse.ArgumentParser();p.add_argument('action',choices=('issue',));p.add_argument('workers',nargs='?',type=int,default=6)
    p.add_argument('--output-dir',type=Path,default=OUT);a=p.parse_args()
    if not 1<=a.workers<=6:p.error('Choose one to six workers')
    run(a.output_dir,a.workers)
