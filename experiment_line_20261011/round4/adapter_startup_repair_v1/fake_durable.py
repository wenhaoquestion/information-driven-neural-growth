"""UNEXECUTED fake-byte fixture writer. Never runs a model or mints authority.

It writes the actual v2 Journal/Pool formats independently of their runtime.
Rehashed semantic corruptions use a fresh fake root; no frozen root is repaired.
"""
from pathlib import Path
import copy
import hashlib
import json
import struct

_BUDGET=None
GENERATED={"calls":0,"snapshots":0}
def configure_budget(tree):
    global _BUDGET
    if _BUDGET is not None: raise RuntimeError("budget already bound")
    _BUDGET=tree

def mkdir(path,*,parents=False,exist_ok=False):
    if _BUDGET is None: raise RuntimeError("pre-write budget absent")
    path=Path(path).absolute();rel=path.relative_to(_BUDGET.root)
    current=_BUDGET.root
    parts=rel.parts
    for index,part in enumerate(parts):
        current=current/part
        if current.exists():
            if index==len(parts)-1 and not exist_ok:raise FileExistsError(str(current))
            if not current.is_dir() or current.is_symlink():raise RuntimeError("directory path invalid")
        elif parents or index==len(parts)-1:_BUDGET.mkdir(str(current.relative_to(_BUDGET.root)))
        else:raise FileNotFoundError(str(current))
    return path

def write_bytes(path,payload,*,closure=False):
    if _BUDGET is None: raise RuntimeError("pre-write budget absent")
    mkdir(Path(path).parent,parents=True,exist_ok=True)
    return _BUDGET.write_bytes(str(Path(path).absolute().relative_to(_BUDGET.root)),payload,closure=closure)



def j(x):return json.dumps(x,sort_keys=True,separators=(',',':'),allow_nan=False).encode()
def p(x):return json.dumps(x,sort_keys=True,separators=(',',':'),ensure_ascii=False,allow_nan=False).encode()
def h(x):return hashlib.sha256(x).hexdigest()
def name(seq,s):return '%08d_%s'%(seq,h(s.encode())[:16])
DOMAIN=b'R04-E04-TYPED-ARRAY-v2\0'
LIMITS=dict(max_objects=8192,max_array_bytes=8*1024**2,max_blob_bytes=96*1024**2,max_admission_bytes=16*1024**2,max_record_bytes=16384,max_tree_bytes=1024**2,max_metadata_bytes=512*1024,max_members=4096,max_nodes=32768,max_depth=32,max_key_utf8_bytes=256,max_string_utf8_bytes=16384,max_path_bytes=4096,max_dtype_bytes=16,max_ndim=8,max_dim=2**31-1,max_guard_references=1048576,max_int_bits=256)


class Array:
    def __init__(self,values,dtype,shape):self.values=list(values);self.dtype=dtype;self.shape=shape
    def raw(self):return b''.join(struct.pack({'<f8':'<d','<i8':'<q','|b1':'B'}[self.dtype],x) for x in self.values)


def state(ids=tuple(range(8)),born=None,step=3,next_id=8):
    h0=len(ids);s=dict(ids=Array(ids,'<i8',[h0]),born=Array(born or [0]*h0,'<i8',[h0]),step=step,next_id=next_id)
    for g in ('p','m','v','age'):
        s[g]={}
        for k,shape in dict(w=[2,h0],b=[h0],v=[h0,6],c=[6]).items():
            n=1
            for d in shape:n*=d
            s[g][k]=Array([step if g=='age' else (i+1)/100 for i in range(n)],'<i8' if g=='age' else '<f8',shape)
    return s


def grow(s):
    t=copy.deepcopy(s);old=len(s['ids'].values);new=old+4
    for g in ('p','m','v','age'):
        for k in ('w','b','v'):
            a=t[g][k];extra=4*(6 if k=='v' else 1)
            if k=='w':a.values=[q for r in range(2) for q in a.values[r*old:(r+1)*old]+[0]*4];a.shape=[2,new]
            else:a.values += [.2 if g=='p' and k=='v' else 0]*extra;a.shape=[new,6] if k=='v' else [new]
    t['ids']=Array(s['ids'].values+list(range(s['next_id'],s['next_id']+4)),'<i8',[new]);t['born']=Array(s['born'].values+[4]*4,'<i8',[new]);t['next_id']+=4
    return t


def delete(s,index):
    t=copy.deepcopy(s);n=len(s['ids'].values);keep=[i for i in range(n) if i!=index]
    for g in ('p','m','v','age'):
        for k in ('w','b','v'):
            a=t[g][k]
            if k=='w':a.values=[a.values[r*n+i] for r in range(2) for i in keep];a.shape=[2,n-1]
            elif k=='v':a.values=[a.values[i*6+c] for i in keep for c in range(6)];a.shape=[n-1,6]
            else:a.values=[a.values[i] for i in keep];a.shape=[n-1]
    for k in ('ids','born'):t[k]=Array([s[k].values[i] for i in keep],'<i8',[n-1])
    return t


def train(s):
    t=copy.deepcopy(s);t['step']+=1
    for a in t['age'].values():a.values=[x+1 for x in a.values]
    return t


class Writer:
    def __init__(self,root,sources,config):
        self.root=Path(root).absolute();mkdir(self.root,parents=True,exist_ok=False)
        self.other_written=0
        self.objects={};self.pack=b'';self.log=b'';self.calls=[];self.stages=[];self.total=0
        self.identity=dict(schema=2,root=str(self.root),sources=sources,config=config,cap=10**15,storage_limit=16*1024**2,deadline_seconds=60.0,control_dir=str(self.root.parent),metadata_limit=512*1024,index_limit=8*1024**2,max_calls=6400,max_stages=32,snapshot_limits=LIMITS)
        self.write('cohort.json',dict(identity=self.identity,created_epoch=0.,deadline_epoch=60.));self.cohort=h((self.root/'cohort.json').read_bytes())
        self.write('plan.json',dict(cohort_sha256=self.cohort,plan={'kind':'fake-software-only','no_numerical_claim':True}));self.plan=h((self.root/'plan.json').read_bytes())
        self.fmt=p(dict(version=2,directory=str(self.root/'objects'),limits=LIMITS,domain='R04-E04-TYPED-ARRAY-v2-NUL'));self.chain=h(self.fmt)
        self.previous=self.cohort;self.previous_stage=self.cohort
    def write(self,path,value,raw=False):
        payload=value if raw else j(value)
        if path.startswith('calls/'):
            cap=24576 if path.endswith(('before.json','output.json')) else 8192
            if len(payload)>cap:raise RuntimeError('fixed fake call burst exceeds bound')
        elif path.startswith('objects/'):
            if len(self.pack)+len(self.log)+len(self.fmt)>131072:raise RuntimeError('fake pool bound exceeded')
        else:
            self.other_written+=len(payload)
            if self.other_written>131072:raise RuntimeError('fake root metadata bound exceeded')
        pth=self.root/path;write_bytes(pth,payload)
    def encode(self,x):
        if isinstance(x,Array):
            raw=x.raw();header=dict(dtype=x.dtype,shape=x.shape,order='C',nbytes=len(raw));hb=p(header);identifier=h(DOMAIN+struct.pack('>Q',len(hb))+hb+raw)
            if identifier not in self.objects:
                seq=len(self.objects)+1;op=dict(version=2,event='open',seq=seq,id=identifier,offset=len(self.pack),header=header,previous_record_sha256=self.chain);line=p(op)+b'\n';self.log+=line;self.chain=h(line)
                cl=dict(version=2,event='close',seq=seq,id=identifier,open_record_sha256=self.chain,previous_record_sha256=self.chain);line=p(cl)+b'\n';self.log+=line;self.chain=h(line);self.pack+=raw;self.objects[identifier]=header
            return dict(t='array',ref=dict(id=identifier,dtype=x.dtype,shape=x.shape,nbytes=len(raw)))
        if type(x) is dict:return dict(t='dict',v=[[k,self.encode(v)] for k,v in sorted(x.items())])
        if type(x) in (list,tuple):return dict(t='tuple' if type(x)is tuple else 'list',v=[self.encode(v) for v in x])
        return dict(t='atom',v=x)
    def envelope(self,x):return dict(version=2,tree=self.encode(x))
    def begin(self,name,request):
        self.stage=name;self.stage_begin=len(self.calls);self.stage_total=self.total
        seq=len(self.stages)+1;core=dict(schema=2,sequence=seq,name=name,request=request,request_sha256=h(j(request)),cohort_sha256=self.cohort,plan_sha256=self.plan,sources_sha256=h(j(self.identity['sources'])),config_sha256=h(j(self.identity['config'])),committed_before=self.total,first_call_sequence=len(self.calls)+1,previous_closed_stage_sha256=self.previous_stage)
        self.stage_core=core
    def call(self,label,request,cost,before,value,after):
        seq=len(self.calls)+1;nm=self.stage+'/'+label;stem='calls/'+name(seq,nm)+'/'
        self.write(stem+'before.json',self.envelope(before));self.write(stem+'output.json',self.envelope(dict(state=after,value=value)))
        core=dict(schema=2,sequence=seq,name=nm,request=request,stage=self.stage,request_sha256=h(j(request)),reserved=cost,committed_before=self.total,cohort_sha256=self.cohort,plan_sha256=self.plan,sources_sha256=h(j(self.identity['sources'])),config_sha256=h(j(self.identity['config'])),previous_closed_intent_sha256=self.previous,before={'json':h((self.root/(stem+'before.json')).read_bytes())})
        receipt=dict(schema=2,core_sha256=h(j(core)),name=nm,sequence=seq,actual_charge=cost,completed_before=self.total,completed_after=self.total+cost,output={'json':h((self.root/(stem+'output.json')).read_bytes())},io_call_delta_through_before_receipt={'validation_seconds':0.0},io_observed_through_before_receipt={'validation_seconds':0.0},io_scope='cumulative this process; excludes this receipt and subsequent close/fsync/validation; not numerical proxy work')
        self.write(stem+'receipt.json',receipt);rh=h((self.root/(stem+'receipt.json')).read_bytes());intent=dict(core=core,core_sha256=h(j(core)),phase='closed',completed_lower_bound=cost,receipt_sha256=rh);self.write(stem+'intent.json',intent)
        self.previous=h((self.root/(stem+'intent.json')).read_bytes());self.calls.append(dict(sequence=seq,name=nm,core_sha256=h(j(core)),receipt_sha256=rh));self.total+=cost
        GENERATED['calls']+=1;GENERATED['snapshots']+=2
    def end(self):
        seq=len(self.stages)+1;nm=self.stage;core=self.stage_core;group=self.calls[self.stage_begin:];stem='stages/'+name(seq,nm)+'/'
        receipt=dict(schema=2,name=nm,core_sha256=h(j(core)),terminal_call=group[-1]['name'],terminal_receipt_sha256=group[-1]['receipt_sha256'],call_names=[r['name'] for r in group],actual_charge=self.total-self.stage_total,completed_before=self.stage_total,completed_after=self.total)
        self.write(stem+'receipt.json',receipt);intent=dict(core=core,core_sha256=h(j(core)),phase='closed',receipt_sha256=h((self.root/(stem+'receipt.json')).read_bytes()));self.write(stem+'intent.json',intent);self.previous_stage=h((self.root/(stem+'intent.json')).read_bytes());self.stages.append(dict(sequence=seq,name=nm,core_sha256=h(j(core)),terminal=group[-1]['name']))
    def finish(self):
        self.write('.journal.lock',b'',True);self.write('objects/FORMAT.json',self.fmt,True);self.write('objects/objects.pack',self.pack,True);self.write('objects/admissions.jsonl',self.log,True)
        self.write('registry.json',dict(schema=2,entries=[{k:r[k] for k in ('sequence','name','core_sha256')} for r in self.calls]));self.write('stage_registry.json',dict(schema=2,entries=[{k:r[k] for k in ('sequence','name','core_sha256')} for r in self.stages]))
        self.write('completion.json',dict(schema=2,cohort_sha256=self.cohort,plan_sha256=self.plan,last_closed_intent_sha256=self.previous,registry_sha256=h((self.root/'registry.json').read_bytes()),stage_registry_sha256=h((self.root/'stage_registry.json').read_bytes()),receipts={r['name']:r['receipt_sha256'] for r in self.calls},required_calls=[r['terminal'] for r in self.stages],total=self.total,io_observed_before_completion={}))
        return {str(p.relative_to(self.root)):h(p.read_bytes()) for p in self.root.rglob('*') if p.is_file()}
