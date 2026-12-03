"""Original Round 25 controlled deployments. The bank issues once per stream and clock."""
import argparse
from collections import Counter, deque
from concurrent.futures import ProcessPoolExecutor
from contextlib import ExitStack
from copy import deepcopy
import gzip
import hashlib
import json
import math
from pathlib import Path
import platform
import random
import resource
import struct
import sys
import tempfile
import time
import zipfile

import numpy as np


HERE=Path(__file__).resolve().parent
ROOT=HERE.parents[3]
ORIG=HERE.parents[1]/'round_22/prototype'
PREVIOUS=HERE.parents[1]/'round_24/prototype'
SEEDS=tuple(range(92500,92524))
COHORT=(('band',2),('band',1),('threshold',2),('stationary',2))
WARM,STOP,ROWS,WIDTH=24,216,64,12
MODES=('base','root','immediate','guarded','unguarded','bank','pooled','rolling','global','staged','direct','fixed_stump','fixed_pair','domain_staged','domain_direct','domain_pair','band','truth')
NATIVE=('root','immediate','guarded','unguarded','base')
RESIDUAL=('global','staged','direct','fixed_stump','fixed_pair','domain_staged','domain_direct','domain_pair','band')
R_MODES=('global','staged','direct','immediate_stump','immediate_pair')
CERTIFIED={'domain_staged':'staged','domain_direct':'direct','domain_pair':'immediate_pair','band':'immediate_band'}
GATED=('global','staged','direct','domain_staged','domain_direct')
IMMEDIATE=('fixed_stump','fixed_pair','domain_pair','band')
ROLES=('I','R','T','S0','S1')
GRID=(-1.5,-1.,-.5,-.25,-.125,0.,.125,.25,.5,1.,1.5)
PHASES={'warm':(0,24),'stable':(24,56),'early':(56,72),'late':(72,216)}
SINGLE_THREADS=('OPENBLAS_NUM_THREADS','VECLIB_MAXIMUM_THREADS','OMP_NUM_THREADS')


def sha(path):
    with path.open('rb') as f:
        return hashlib.file_digest(f,'sha256').hexdigest()


def as_json(x):
    if isinstance(x,np.ndarray):
        return x.tolist()
    if isinstance(x,np.generic):
        return x.item()
    raise TypeError(type(x).__name__)


def packed(v):
    return json.dumps(v,default=as_json,sort_keys=True,separators=(',',':'),allow_nan=False).encode()


def digest(v):
    return hashlib.sha256(np.ascontiguousarray(v).view('u1')).hexdigest()


def commit(tag,t,*arrays):
    h=hashlib.sha256(tag.encode('ascii')+b'\0'+struct.pack('<i',t))
    for v in arrays:
        a=np.asarray(v)
        h.update(np.ascontiguousarray(a,dtype=a.dtype.newbyteorder('<')).view('u1'))
    return np.frombuffer(h.digest(),dtype='u1')


def lock():
    p=HERE/'freeze.json'
    pins=json.loads(p.read_text())['sha256']
    for src in (HERE/'study.py',HERE/'STUDY_API.md',HERE/'domain_head.py',PREVIOUS/'residual_head.py',ORIG/'gate_head.py'):
        if src.relative_to(ROOT).as_posix() not in pins:
            raise RuntimeError(f'Missing frozen source {src}')
    for name,want in pins.items():
        if sha(ROOT/name)!=want:
            raise RuntimeError(f'Changed frozen source {name}')
    return sha(p)


def inputs(seed,law):
    if law not in dict(COHORT):
        raise ValueError(law)
    rng=random.Random(seed)
    x=np.empty((STOP,ROWS,WIDTH),np.uint8)
    a_uniforms=np.empty((STOP,ROWS));b_uniforms=np.empty_like(a_uniforms)
    true=np.empty_like(a_uniforms);held=np.zeros_like(true,dtype=bool)
    for t in range(STOP):
        cells=[0]*16+[2]*32+[3]*16
        rng.shuffle(cells)
        for i,cell in enumerate(cells):
            ix,iz=cell>>1,cell&1
            x[t,i,:2]=(ix,iz)
            for j in range(2,WIDTH):
                x[t,i,j]=rng.randrange(2)
            a_uniforms[t,i]=rng.random()
            b_uniforms[t,i]=rng.random()
            eta=0.
            if t>=56 and law=='band':
                eta=1.5 if cell==2 else -1.5
            elif t>=56 and law=='threshold':
                eta=1. if ix else -1.
            true[t,i]=1./(1.+math.exp(-eta))
            if t>=WARM:
                held[t,i]=hashlib.sha256(f'R25-A|{seed}|{t}|{i}'.encode()).digest()[0]<64
    q=np.full((STOP,ROWS,4),.25)
    m=np.full((STOP,ROWS),.5)
    theta=np.stack((.5*(1.-true),.5*true,.5*(1.-true),.5*true),axis=-1)
    labels=np.stack((a_uniforms<true,b_uniforms<.5),axis=-1).astype(np.int8)
    native_valid=np.ones_like(labels,dtype=bool);visible=native_valid.copy()
    visible[...,0]=~held;visible[WARM:,:,1]=False
    feedback=np.where(visible,labels,np.int8(-1)).astype(np.int8)
    assert not np.shares_memory(feedback,labels)
    masks=np.packbits(x,axis=-1,bitorder='little').view('<u2').reshape(true.shape)
    arr=dict(bases=q,base_a=m,true_probabilities=theta,true_a=true,feature_masks=masks,
             a_uniforms=a_uniforms,b_uniforms=b_uniforms,assessment_mask=held,labels=labels,native_valid=native_valid,
             experiment_mask=visible,released_labels=feedback)
    for field,tag,parts in [('input_hash','input',(q,m,x)),('release_hash','release',(feedback,)),
                            ('latent_hash','latent',(labels,true,theta,a_uniforms,b_uniforms,held))]:
        arr[field]=np.stack([commit(tag,t,*(v[t] for v in parts)) for t in range(STOP)])
    return arr,x


def certificate():
    codes=np.arange(1<<WIDTH,dtype=np.uint16)
    codes=codes[((codes&1)!=0)|((codes&2)==0)]
    return ((codes[:,None]>>np.arange(WIDTH,dtype=np.uint16))&1).astype(np.uint8)


def role_joint(a):
    return np.stack((.5*(1.-a),.5*a,.5*(1.-a),.5*a),axis=-1)


def allocate(delay):
    n=len(MODES);g=len(GATED);r=len(ROLES)
    f=(STOP,ROWS);role=(g,r,STOP)
    history=np.full((STOP,4),-1,np.int16)
    for t in range(delay,STOP):
        ids=np.arange(max(0,t-delay-3),t-delay+1)
        history[t,-len(ids):]=ids
    return dict(a_probabilities=np.empty((n,*f)),probabilities=np.empty((n,*f,4)),
                forecast_hash=np.empty((n,STOP,32),np.uint8),bank_a=np.empty(f),
                bank_weights=np.empty((STOP-WARM,1331)),bank_weight_hash=np.empty((STOP-WARM,32),np.uint8),
                residual_state_ids=np.full((len(RESIDUAL),STOP),-1,'i2'),
                native_tree_ids=np.full((len(NATIVE),STOP),-1,'i2'),role_state_ids=np.full(role,-1,'i2'),
                role_a_probabilities=np.full((*role,ROWS),np.nan),
                role_hash=np.zeros((*role,32),np.uint8),history_block_ids=history,
                release_before_issue=np.where(np.arange(STOP)+delay<STOP,np.arange(STOP)+delay,-1).astype('i2'))


class CountRate:
    def __init__(self,rolling):
        self.rolling=rolling
        self.window=deque(maxlen=4)
        self.total=(0,0)
        self.work=Counter()
        self.peak_array_bytes=0

    def release(self,t,feedback):
        y=feedback[:,0];mask=y>=0
        self.work.update(releases=1,released_rows=len(y),known_a_rows=int(mask.sum()))
        ones,known=int(y[mask].sum()),int(mask.sum())
        if self.rolling:
            self.window.append((t,ones,known))
        else:
            self.total=(self.total[0]+ones,self.total[1]+known)
        self.peak_array_bytes=max(self.peak_array_bytes,24*len(self.window) if self.rolling else 16)

    def issue(self,q):
        self.work.update(issues=1,issued_rows=len(q))
        if self.rolling:
            ones=sum(p for _,p,_ in self.window);known=sum(n for _,_,n in self.window)
            self.work['blocks_read']+=len(self.window)
        else:
            ones,known=self.total
        a=np.full(len(q),(ones+1.)/(known+2.))
        return np.stack((.5*(1.-a),.5*a,.5*(1.-a),.5*a),axis=-1),a

    def accounting(self):
        return dict(work=dict(self.work),peak_numeric_payload_bytes=self.peak_array_bytes,
                    final_counts=self.total if not self.rolling else list(self.window))


def register(catalog,value):
    if value not in catalog:
        catalog[value]=len(catalog)
    return catalog[value]


def blank_events():
    return dict(openings=[],stages=[],reviews=[],first_service=[],release_receipts=[],work_snapshots={})


def stored_service(s,t):
    # The actual as-issued comparator probability commitments suffice for native R22 types.
    out={k:v for k,v in s.items() if not k.endswith('probabilities')}
    for role in ('incumbent','parent','nominee'):
        j=s.get(role+'_probabilities');a=s.get(role+'_a_probabilities')
        if j is not None:
            out[role+'_forecast_sha256']=commit('forecast',t,j,a).tobytes().hex()
    return out


def terminal_rss():
    r=resource.getrusage(resource.RUSAGE_SELF)
    return int(r.ru_maxrss if sys.platform=='darwin' else r.ru_maxrss*1024)


def deploy(raw,x,delay):
    from domain_head import DomainHead, audit_opening
    sys.path.insert(0,str(PREVIOUS))
    from residual_head import ResidualHead
    sys.path.insert(0,str(ORIG))
    from gate_head import GateHead
    # Only these supplied inputs are visible to any of the deployment instances.
    q=raw['bases'].copy();m=raw['base_a'].copy();features=x.copy();feedback=raw['released_labels'].copy()
    assert not np.shares_memory(feedback,raw['labels'])
    out=allocate(delay)
    times={mode:dict(construct_ns=0,warm_issue_ns=0,scored_issue_ns=0,warm_release_ns=0,scored_release_ns=0,
                     terminal_release_ns=0,first_scored_issue_ns=0,native_commission_ns=0,opening_issue_ns=0,
                     stage_release_ns=0,closure_release_ns=0) for mode in MODES if mode!='truth'}
    heads={}
    domain=certificate()
    for nm in ('bank',*NATIVE,*RESIDUAL,'pooled','rolling'):
        tic=time.perf_counter_ns()
        if nm in CERTIFIED:
            bands=((0,1),) if nm=='band' else ()
            heads[nm]=DomainHead(WIDTH,CERTIFIED[nm],delay,WARM,domain=domain,band_pairs=bands)
        elif nm in RESIDUAL:
            heads[nm]=ResidualHead(WIDTH,R_MODES[RESIDUAL.index(nm)],delay,WARM)
        elif nm in ('pooled','rolling'):
            heads[nm]=CountRate(nm=='rolling')
        else:
            heads[nm]=GateHead(WIDTH,nm,delay,WARM)
        times[nm]['construct_ns']=time.perf_counter_ns()-tic
    events={nm:blank_events() for nm in heads}
    state_ids={};tree_ids={};next_service={}
    audit_arms={'staged':'domain_staged','direct':'domain_direct','fixed_pair':'domain_pair'}
    for nm in RESIDUAL:
        events[nm]['milestone_work']=[]
        times[nm]['milestone_times']=[]
        times[nm]['detached_audit_ns']=0
    def milestone(nm,kind,t,at):
        head=heads[nm]
        def summed(h):
            data=h.accounting()
            counts=Counter()
            for name in ('warm','cut_work','scored'):
                counts.update(data.get(name,{}))
            return dict(counts)
        rec=dict(kind=kind,calendar_issue=t,opening=at,own=summed(head),shared_bank=summed(heads['bank']))
        events[nm]['milestone_work'].append(rec)
        def elapsed(name):
            return sum(times[name].get(k,0) for k in ('construct_ns','warm_issue_ns','scored_issue_ns','warm_release_ns','scored_release_ns','terminal_release_ns'))
        times[nm]['milestone_times'].append(dict(kind=kind,calendar_issue=t,opening=at,
            own_call_ns=elapsed(nm),bank_call_ns=elapsed('bank')))
    boundary={0:'before_warm',24:'before_first_scored',56:'before_change',72:'before_post_early',120:'before_late'}
    def snapshot(k):
        for nm,head in heads.items():
            events[nm]['work_snapshots'][k]=deepcopy(head.accounting())

    def native_issue(nm,p,t):
        ev=events[nm]
        if p.ranking is not None:
            ev['openings'].append(p.ranking)
        if p.immediate_edit is not None:
            ev.setdefault('immediate_edits',[]).append(p.immediate_edit)
        if p.service_comparisons:
            ev['first_service'].extend(stored_service(s,t) for s in p.service_comparisons)
        if nm in NATIVE:
            out['native_tree_ids'][NATIVE.index(nm),t]=register(tree_ids,p.tree)
        if t==WARM:
            ev['commission']=deepcopy(heads[nm].commission_receipt)
        if p.shadow_tree is not None:
            rec=dict(block_id=t,review_origin=p.review_origin,index=p.shadow_index,
                     incumbent_tree=p.tree,nominee_tree=p.shadow_tree,parent_tree=p.parent_tree,
                     nominee_hash=commit('forecast',t,p.shadow_probabilities,p.shadow_a_probabilities).tobytes().hex())
            if p.parent_tree is not None:
                rec['parent_hash']=commit('forecast',t,p.parent_probabilities,p.parent_a_probabilities).tobytes().hex()
            ev.setdefault('shadow_issues',[]).append(rec)

    def residual_issue(nm,p,t):
        ev=events[nm];ri=RESIDUAL.index(nm)
        out['residual_state_ids'][ri,t]=register(state_ids,p.state)
        if p.ranking is not None:
            ev['openings'].append(dict(p.ranking))
            milestone(nm,'opening',t,t)
            if nm in IMMEDIATE:
                ev['first_service'].append(dict(review_origin=t,effective_issue=t,source='immediate',
                    state=p.state,state_id=register(state_ids,p.state),forecast_hash=out['forecast_hash'][MODES.index(nm),t].tobytes().hex()))
        if nm in next_service:
            r=next_service.pop(nm)
            assert p.state==r['post_state'] and r['effective_issue']==t
            milestone(nm,'first_service',t,r['review_origin'])
            ev['first_service'].append(dict(review_origin=r['review_origin'],effective_issue=t,source='closure',
                decision_role=r['decision_role'],installed_role=r['installed_role'],state=p.state,state_id=register(state_ids,p.state),
                forecast_hash=out['forecast_hash'][MODES.index(nm),t].tobytes().hex()))
        if nm not in GATED:
            return
        g=GATED.index(nm)
        for role,st in p.role_states.items():
            if st is None:
                continue
            j=ROLES.index(role);part=g,j,t
            a=p.role_a_probabilities[role];joint=p.role_probabilities[role]
            out['role_state_ids'][part]=register(state_ids,st)
            assert np.array_equal(role_joint(a),joint)
            out['role_a_probabilities'][part]=a
            out['role_hash'][part]=commit('forecast',t,joint,a)
        assert p.role_states['I']==p.state
        assert np.array_equal(p.role_a_probabilities['I'],p.a_probabilities)
        assert np.array_equal(p.role_probabilities['I'],p.probabilities)
        if p.review_origin is not None:
            ev.setdefault('shadow_issues',[]).append(dict(block_id=t,review_origin=p.review_origin,
                shadow_index=p.shadow_index,pending_review_block=p.pending_review_block,role_state_ids=out['role_state_ids'][g,:,t].tolist()))

    def release(orig,service):
        terminal=service is None
        phase='terminal' if terminal else 'warm' if service<WARM else 'scored'
        for nm,head in heads.items():
            y=feedback[orig].copy()
            expected=(int((y[:,0]>=0).sum()),int((y[:,0]==0).sum()),int((y[:,0]==1).sum()))
            tic=time.perf_counter_ns()
            if nm in ('pooled','rolling'):
                head.release(orig,y);receipt=None
            else:
                receipt=head.release(orig,y,terminal=terminal)
            el=time.perf_counter_ns()-tic
            times[nm][phase+'_release_ns']+=el
            ev=events[nm]
            base=dict(block_id=orig,release_before_issue=service,terminal=terminal,
                      known_a_count=expected[0],a_zero_count=expected[1],a_one_count=expected[2],
                      feedback_hash=raw['release_hash'][orig].tobytes().hex())
            if receipt is not None:
                prog=receipt.get('progress');rev=receipt.get('review')
                assert receipt['block_id']==orig and receipt['known_a_count']==expected[0]
                if prog is not None:
                    ev['stages'].append(dict(prog,release_before_issue=service))
                    times[nm]['stage_release_ns']+=el
                if rev is not None:
                    record=dict(rev,review_origin=rev['origin'],effective_issue=service,terminal=terminal)
                    ev['reviews'].append(record)
                    times[nm]['closure_release_ns']+=el
                    if nm in GATED:
                        milestone(nm,'closure',service,record['review_origin'])
                    if nm in GATED and not terminal:
                        assert nm not in next_service
                        next_service[nm]=record
                if receipt.get('split_service'):
                    ev.setdefault('native_service_releases',[]).extend(receipt['split_service'])
                for k in ('served_scores','known_a_loss','feedback_sha256'):
                    if k in receipt:
                        base[k]=receipt[k]
            ev['release_receipts'].append(base)

    for t in range(STOP):
        if t in boundary:
            snapshot(boundary[t])
        if t>=delay:
            release(t-delay,t)
        for nm,head in heads.items():
            if nm in audit_arms and t>=WARM and (t-WARM)%(3+delay)==0:
                tic=time.perf_counter_ns()
                witness=audit_opening(head,heads[audit_arms[nm]])
                times[nm]['detached_audit_ns']+=time.perf_counter_ns()-tic
                assert witness['ranking']['block_id']==t
                events[nm].setdefault('same_history_audits',[]).append(witness)
            tic=time.perf_counter_ns()
            if nm in ('pooled','rolling'):
                j,a=head.issue(q[t]);p=None
            elif nm in RESIDUAL:
                p=head.issue(t,bank.a_probabilities,features[t],joint=bank.probabilities)
                j,a=p.probabilities,p.a_probabilities
            else:
                p=head.issue(t,q[t],features[t],m=m[t])
                j,a=p.probabilities,p.a_probabilities
            el=time.perf_counter_ns()-tic
            times[nm][('warm' if t<WARM else 'scored')+'_issue_ns']+=el
            if t==WARM:
                times[nm]['first_scored_issue_ns']=el
                times[nm]['native_commission_ns']=getattr(head,'commission_elapsed_ns',0)
            if p is not None and p.ranking is not None:
                times[nm]['opening_issue_ns']+=el
            idx=MODES.index(nm),t
            out['a_probabilities'][idx]=a;out['probabilities'][idx]=j
            out['forecast_hash'][idx]=commit('forecast',t,j,a)
            if nm=='bank':
                bank=p;out['bank_a'][t]=a
                if t>=WARM:
                    w=p.bank_weights
                    assert w.shape==(1331,) and np.all(w>=0) and abs(w.sum()-1.)<1e-12
                    out['bank_weights'][t-WARM]=w;out['bank_weight_hash'][t-WARM]=np.frombuffer(
                        hashlib.sha256(np.asarray(w,dtype='<f8').tobytes()).digest(),'u1')
            if nm in RESIDUAL:
                residual_issue(nm,p,t)
            elif p is not None:
                native_issue(nm,p,t)
        if t==WARM:
            snapshot('after_first_scored')
    assert not next_service
    snapshot('before_terminal')
    for orig in range(STOP-delay,STOP):
        release(orig,None)
    for nm,head in heads.items():
        events[nm]['work']=deepcopy(head.accounting())
        if nm in CERTIFIED:
            assert events[nm]['work']['domain_errors']==0
    # This evaluator access is deliberately after every native tail has been settled.
    for t in range(STOP):
        idx=MODES.index('truth'),t
        true,theta=raw['true_a'][t],raw['true_probabilities'][t]
        out['a_probabilities'][idx]=true;out['probabilities'][idx]=theta
        out['forecast_hash'][idx]=commit('forecast',t,theta,true)
    a=out['a_probabilities'];p=out['probabilities']
    assert np.all((a>0)&(a<1)) and np.all(p>0) and np.max(abs(p.sum(axis=-1)-1.))<1e-12
    np.testing.assert_allclose(a,p[...,1]+p[...,3],rtol=0,atol=2e-15)
    assert np.array_equal(out['bank_a'],a[MODES.index('bank')])
    for nm in RESIDUAL:
        assert np.array_equal(a[MODES.index(nm),:WARM],out['bank_a'][:WARM])
    cert_info=[dict(features=k,**{name:v for name,v in entry.items() if name!='features'})
               for k,entry in heads['domain_direct'].catalog.items()]
    return out,dict(policies=events,residual_states=list(state_ids),native_trees=list(tree_ids),
                    domain_catalog=cert_info,domain_sha256=digest(domain)),times


def stream_job(args):
    seed,law,delay,folder=args
    started=time.perf_counter_ns();cpu=time.process_time_ns()
    data,x=inputs(seed,law)
    cases_time=time.perf_counter_ns()-started
    arrays,record,timing=deploy(data,x,delay)
    for cell,count in enumerate((16,0,32,16)):
        assert np.all((2*x[...,0]+x[...,1]==cell).sum(axis=1)==count)
    arrays={**data,**arrays}
    stamp={name:digest(value) for name,value in arrays.items()}
    info={name:dict(shape=list(value.shape),dtype=value.dtype.str) for name,value in arrays.items()}
    record.update(seed=seed,law=law,delay=delay,assessed=int(data['assessment_mask'].sum()),
                  released_a=int((data['released_labels'][WARM:,:,0]>=0).sum()),array_sha256=stamp)
    folder=Path(folder)
    stem=f'{law}_{delay}_{seed}'
    fp=folder/(stem+'.npz')
    with zipfile.ZipFile(fp,'w',compression=zipfile.ZIP_DEFLATED,compresslevel=2) as z:
        for name,v in arrays.items():
            with z.open(f'seed_{seed}_{name}.npy','w',force_zip64=True) as part:
                np.lib.format.write_array(part,v,allow_pickle=False)
    ep=folder/(stem+'.json.gz')
    with gzip.open(ep,'wb',compresslevel=2) as ev:
        ev.write(packed(record)+b'\n')
    timed=dict(seed=seed,law=law,delay=delay,wall_ns=time.perf_counter_ns()-started,
               process_cpu_ns=time.process_time_ns()-cpu,generator_ns=cases_time,
               peak_worker_rss_bytes=terminal_rss(),policies=timing)
    return str(fp),str(ep),info,stamp,timed


def cpu_now():
    u=[resource.getrusage(who) for who in (resource.RUSAGE_SELF,resource.RUSAGE_CHILDREN)]
    return sum(x.ru_utime for x in u),sum(x.ru_stime for x in u)


def main():
    import shutil
    p=argparse.ArgumentParser()
    p.add_argument('workers',type=int,nargs='?',default=6)
    p.add_argument('--stem',choices=[f'{law}_d{d}' for law,d in COHORT]);p.add_argument('--seed',type=int,choices=SEEDS)
    p.add_argument('--output-dir',type=Path,default=HERE/'results')
    args=p.parse_args()
    if not 1<=args.workers<=6:
        p.error('Choose one to six workers')
    if (args.stem or args.seed is not None) and args.output_dir.resolve()==(HERE/'results').resolve():
        p.error('Use a separate output directory for a partial replay')
    tic=time.perf_counter_ns();u0,s0=cpu_now()
    frozen=lock();out=args.output_dir;out.mkdir(exist_ok=True,parents=True)
    cohorts=[(l,d) for l,d in COHORT if args.stem in (None,f'{l}_d{d}')]
    seeds=[s for s in SEEDS if args.seed in (None,s)]
    controlled=dict(freeze_sha256=frozen,seeds=seeds,policies=MODES,native_tree_policies=NATIVE,
        residual_policies=RESIDUAL,role_policies=GATED,roles=ROLES,grid=GRID,warm_blocks=WARM,scored_blocks=STOP-WARM,
        domain_sha256=digest(certificate()),domain_rows=3072,domain_feature_count=12,band_pairs=[[0,1]],
        raw_order='00,10,01,11',conditions={},ledgers={},event_ledgers={},fields={})
    timings=[];common={};source_laws={};before_shift={}
    with tempfile.TemporaryDirectory(dir=out) as temp, ProcessPoolExecutor(max_workers=args.workers,
            max_tasks_per_child=1) as pool:
        tmp=Path(temp)
        for law,delay in cohorts:
            stem=f'{law}_d{delay}';ledger=stem+'.npz';event_file=stem+'.jsonl.gz';samples=[]
            with zipfile.ZipFile(tmp/ledger,'w',compression=zipfile.ZIP_DEFLATED,compresslevel=4) as dest:
                with (tmp/event_file).open('wb') as raw,gzip.GzipFile(filename='',fileobj=raw,mode='wb',mtime=0,compresslevel=4) as ev:
                    jobs=[(s,law,delay,temp) for s in seeds]
                    batches=(jobs[i:i+args.workers] for i in range(0,len(jobs),args.workers))
                    for fp,ep,fields,checks,timed in (rec for batch in batches for rec in pool.map(stream_job,batch)):
                        seed=timed['seed'];timings.append(timed)
                        if controlled['fields']:
                            assert fields==controlled['fields']
                        else:
                            controlled['fields']=fields
                        crn=[checks[k] for k in ('feature_masks','bases','a_uniforms','b_uniforms','assessment_mask')]
                        assert common.setdefault(seed,crn)==crn
                        source=[checks[k] for k in ('latent_hash','release_hash','labels','true_a')]
                        assert source_laws.setdefault((law,seed),source)==source
                        with np.load(fp) as a: # same warm and pre-change forecasts for a given release clock across laws
                            pre=digest(a[f'seed_{seed}_forecast_hash'][:,:56])
                            assert before_shift.setdefault((seed,delay),pre)==pre
                        with zipfile.ZipFile(fp,'r') as z:
                            for name in z.namelist():
                                with z.open(name) as inp,dest.open(name,'w',force_zip64=True) as target:
                                    shutil.copyfileobj(inp,target,1024*1024)
                        with gzip.open(ep,'rb') as source_file:
                            shutil.copyfileobj(source_file,ev)
                        samples.append(dict(seed=seed,array_sha256=checks))
                        Path(fp).unlink();Path(ep).unlink()
                        print(stem,seed,'issued and archived',flush=True)
            with np.load(tmp/ledger,allow_pickle=False) as verify:
                assert len(verify.files)==len(samples)*len(fields)
                for sample in samples:
                    for k,h in sample['array_sha256'].items():
                        assert digest(verify[f"seed_{sample['seed']}_{k}"])==h
            with gzip.open(tmp/event_file,'rt') as source_file:
                for sample,row in zip(samples,source_file,strict=True):
                    receipt=json.loads(row);assert receipt['array_sha256']==sample['array_sha256']
                    assert (receipt['seed'],receipt['law'],receipt['delay'])==(sample['seed'],law,delay)
            controlled['conditions'][stem]=dict(law=law,delay=delay,archive=ledger,events=event_file,seeds=samples)
            controlled['ledgers'][ledger]=sha(tmp/ledger);controlled['event_ledgers'][event_file]=sha(tmp/event_file)
            (tmp/ledger).replace(out/ledger);(tmp/event_file).replace(out/event_file)
            print(stem,'verified',flush=True)
    (out/'controlled.json').write_text(json.dumps(controlled,indent=2)+'\n')
    u1,s1=cpu_now()
    runtime=dict(freeze_sha256=frozen,controlled_sha256=sha(out/'controlled.json'),wall_ns=time.perf_counter_ns()-tic,
                 user_cpu_seconds=u1-u0,system_cpu_seconds=s1-s0,workers=args.workers,platform=platform.platform(),
                 peak_worker_rss_bytes=max(i['peak_worker_rss_bytes'] for i in timings),
                 coordinator_peak_rss_bytes=terminal_rss(),streams=timings)
    (out/'runtime.json').write_text(json.dumps(runtime,indent=2)+'\n')


if __name__=='__main__':
    main()
