"""Frozen isolated E16 changed-guard fixtures; never imports numerical code."""
import ast
import hashlib
import importlib.abc
import json
import os
from pathlib import Path
import sys
import time
import traceback
from types import ModuleType, SimpleNamespace

BASE=Path(__file__).absolute().parents[1]
REV=BASE/'revisions/tests_r1'
FORBIDDEN={'numpy','random','object_pool','durability','engine','numerics','observation','relation_audit','real_data','real_worker','real_driver','real_audit','attempts','journal_bridge','tiny_synthetic','fixture_batch'}
class NoNumerical(importlib.abc.MetaPathFinder):
    def find_spec(self, fullname, path=None, target=None):
        if fullname.split('.')[0] in FORBIDDEN:raise ImportError('forbidden fixture import: '+fullname)
        return None
sys.meta_path.insert(0,NoNumerical())

def require(ok, message):
    if not ok:raise AssertionError(message)
def encode(value):return (json.dumps(value,sort_keys=True,indent=2,allow_nan=False)+'\n').encode()
def digest(path):return hashlib.sha256(Path(path).read_bytes()).hexdigest()
def write(path, raw):
    require(type(raw) is bytes and len(raw)<=262144,'fixture write bound')
    with Path(path).open('xb') as handle:handle.write(raw);handle.flush();os.fsync(handle.fileno())
def expected(kind, fn, message=None):
    try:fn()
    except kind as exc:
        if message is not None:require(message in str(exc),'wrong rejection reason: '+str(exc))
        return {'type':type(exc).__name__,'message':str(exc)[:1024]}
    raise AssertionError('expected rejection '+kind.__name__)
def load(name):
    path=BASE/(name+'.py');raw=path.read_bytes()
    require(hashlib.sha256(raw).hexdigest()==plan['source_files'][str(path)],'module pin changed')
    result=ModuleType(name);result.__file__=str(path);result.__package__='';sys.modules[name]=result
    exec(compile(raw,str(path),'exec',dont_inherit=True),result.__dict__);return result

def callbacks():
    count={'opens':0,'stats':0,'reads':0,'bytes':0}
    def opened():count['opens']+=1
    def stated():count['stats']+=1
    def read(n):count['reads']+=1;count['bytes']+=n
    return count,dict(on_open=opened,on_stat=stated,on_read=read)

started=time.monotonic_ns()
require(len(sys.argv)==2,'one frozen plan path argument required')
plan_path=Path(sys.argv[1]).absolute();plan=json.loads(plan_path.read_text());OUT=BASE/plan['run_relative_path']
require(sys.flags.isolated and sys.flags.no_site and sys.dont_write_bytecode,'isolated -I -S -B required')
require(digest(__file__)==plan['harness_sha256'],'harness pin changed')
require(str(Path(sys.executable).absolute())==plan['runtime']['path'] and digest(sys.executable)==plan['runtime']['sha256'],'runtime pin changed')
for source,sha in plan['source_files'].items():require(digest(source)==sha,'source changed: '+source)
require(not any(n.split('.')[0] in FORBIDDEN-{'random'} for n in sys.modules),'forbidden preloaded module')
OUT.mkdir(exist_ok=False)
write(OUT/'START.json',encode({'schema':'E16-changed-guard-test-start-v1','plan_sha256':digest(plan_path),'no_target':True,'no_physical_slot':True,'no_numerical_import':True,'started_ns':started}))
be=load('bounded_events');resource=load('resource_limits');bio=load('bounded_io');verified=load('verified_imports')
results=[]

def case(name, fn):
    require(name in plan['cases'],'case absent from frozen plan')
    require(time.monotonic_ns()-started<plan['internal_test_seconds_cap']*10**9,'internal fixture deadline')
    root=OUT/name;root.mkdir();begin=time.monotonic_ns()
    try:detail=fn(root);record={'id':name,'passed':True,'detail':detail}
    except BaseException as exc:record={'id':name,'passed':False,'error_type':type(exc).__name__,'error':str(exc)[:2048],'traceback':traceback.format_exc()[-8192:]}
    record['elapsed_seconds']=(time.monotonic_ns()-begin)/1e9
    write(OUT/(name+'.json'),encode(record));results.append(record)
    retained=sum(p.stat().st_size for base in (BASE/'tests',REV) for p in base.rglob('*') if p.is_file())
    require(retained<plan['retained_and_temporary_bytes_cap'],'fixture artifact bound')

def read_normal(root):
    detail=[]
    for label,cap,exact,data in [('below',4,None,b'abc'),('exact',3,3,b'abc'),('empty',0,0,b'')]:
        p=root/label;p.write_bytes(data);count,cb=callbacks();out=be.bounded_read(p,cap,expected_size=exact,**cb)
        require(out==data,'read changed payload');require(count=={'opens':1,'stats':2,'reads':1,'bytes':len(data)},'read callbacks differ');detail.append({'id':label,'counts':count})
    return detail
case('read_normal_and_exact',read_normal)

def read_prechecks(root):
    p=root/'value';p.write_bytes(b'abcd');detail=[]
    for label,cap,exact in [('over_cap',3,None),('fixed_short',8,3),('fixed_long',8,5)]:
        count,cb=callbacks();err=expected(be.BoundExceeded,lambda:be.bounded_read(p,cap,expected_size=exact,**cb),'pre-read')
        require(count=={'opens':1,'stats':1,'reads':0,'bytes':0},'precheck read payload');detail.append({'id':label,'counts':count,'rejection':err})
    return detail
case('read_preallocation_rejection',read_prechecks)

def read_growth(root):
    p=root/'value';p.write_bytes(b'abc');original=be.os.fdopen;requests=[];count,cb=callbacks()
    class GrowAfterRead:
        def __init__(self,f):self.f=f
        def __enter__(self):self.f.__enter__();return self
        def __exit__(self,*args):return self.f.__exit__(*args)
        def close(self):return self.f.close()
        def read(self,n):
            requests.append(n);out=self.f.read(n)
            with p.open('ab') as handle:handle.write(b'x');handle.flush()
            return out
    be.os.fdopen=lambda *a,**k:GrowAfterRead(original(*a,**k))
    try:err=expected(be.BoundExceeded,lambda:be.bounded_read(p,3,expected_size=3,**cb),'growth/change')
    finally:be.os.fdopen=original
    require(requests==[4] and count=={'opens':1,'stats':2,'reads':1,'bytes':3},'growth lost bounded read count')
    require(p.read_bytes()==b'abcx','growth evidence lost');return {'request_sizes':requests,'counts':count,'rejection':err}
case('read_growth_accounted',read_growth)

def read_error(root):
    p=root/'value';p.write_bytes(b'abc');original=be.os.fdopen;count,cb=callbacks();fd_seen=[]
    class FailedRead:
        def __init__(self,f):self.f=f;fd_seen.append(f.fileno())
        def __enter__(self):self.f.__enter__();return self
        def __exit__(self,*args):return self.f.__exit__(*args)
        def close(self):return self.f.close()
        def read(self,n):raise OSError('injected metadata read failure')
    be.os.fdopen=lambda *a,**k:FailedRead(original(*a,**k))
    try:err=expected(OSError,lambda:be.bounded_read(p,3,**cb),'injected metadata')
    finally:be.os.fdopen=original
    require(count=={'opens':1,'stats':1,'reads':0,'bytes':0},'successful costs lost or failed read called success')
    for fd in fd_seen:expected(OSError,lambda fd=fd:os.fstat(fd))
    return {'completed':count,'failed_read_count':1,'failed_read_byte_residual':'unknown','descriptor_closed':True,'rejection':err,'scope':'unknown marker is explicit fixture caller evidence; helper does not publish it'}
case('read_failure_accounting_and_close',read_error)

def read_cleanup_failures(root):
    p=root/'value';p.write_bytes(b'abc');original_fdopen=be.os.fdopen;original_close=be.os.close;fd_seen=[];count,cb=callbacks()
    class DoubleFailure:
        def __init__(self,f):self.f=f;fd_seen.append(f.fileno())
        def read(self,n):raise OSError('primary injected metadata read failure')
        def close(self):self.f.close();raise OSError('secondary injected handle close failure')
    def close_then_fail(fd):
        original_close(fd);raise OSError('secondary injected descriptor close failure')
    be.os.fdopen=lambda *a,**k:DoubleFailure(original_fdopen(*a,**k));be.os.close=close_then_fail
    captured=None
    try:
        try:be.bounded_read(p,3,**cb)
        except OSError as exc:captured=exc
    finally:be.os.fdopen=original_fdopen;be.os.close=original_close
    require(captured is not None and str(captured)=='primary injected metadata read failure','cleanup replaced primary failure')
    require(len(getattr(captured,'__notes__',[]))==2,'finite cleanup notes missing')
    for fd in fd_seen:expected(OSError,lambda fd=fd:os.fstat(fd))
    require(count=={'opens':1,'stats':1,'reads':0,'bytes':0},'cleanup lost completed prefix')
    return {'primary':str(captured),'notes':captured.__notes__,'completed':count,'failed_read_count':1,'failed_close_calls':2,'unobserved_failed_operation_residual':'unknown','fixture_descriptor_closed_before_injected_close_error':True}
case('read_primary_preserved_across_cleanup_failures',read_cleanup_failures)

def event_boundary(root):
    b=be.EventBudget({'poll':2});require(b.take('poll')==1 and b.take('poll')==2,'event exact boundary')
    err=expected(be.BoundExceeded,lambda:b.take('poll'),'event ceiling');snap=b.snapshot()
    require(snap['used']=={'poll':2} and snap['failure']['attempted_amount']==1,'overflow attempted count lost')
    expected(be.BoundExceeded,lambda:b.take('poll',0),'already failed');require(b.snapshot()==snap,'failed guard mutated diagnostic')
    return {'snapshot':snap,'rejection':err}
case('event_exact_limit_and_latched_overflow',event_boundary)

def event_schema(root):
    rows=[]
    for amount in (-1,True,1.5,be.MAX_COUNTER+1):
        b=be.EventBudget({'poll':2});err=expected(be.BoundExceeded,lambda:b.take('poll',amount),'event schema');require(b.snapshot()['used']['poll']==0,'invalid event debited');rows.append({'value_type':type(amount).__name__,'rejection':err,'snapshot':b.snapshot()})
    return rows
case('event_invalid_increment',event_schema)

def counter_values(root):
    c=be.CheckedCounters({'bytes':0,'seconds':0.0});c['bytes']+=2;c['bytes']=be.MAX_COUNTER;c['seconds']=1.25
    snap=c.checked_snapshot();require(len(str(snap['bytes']))==78 and snap['bytes']==2**256-1,'integer token bound')
    require(all(len(json.dumps(v,allow_nan=False))<=129 for v in snap.values()),'scalar token width')
    return {'snapshot':snap,'integer_digits':78}
case('counter_plain_scalar_boundary',counter_values)

def counter_overflow(root):
    c=be.CheckedCounters({'bytes':be.MAX_COUNTER});err=expected(be.BoundExceeded,lambda:c.__setitem__('bytes',c['bytes']+1),'integer token')
    snapshot=c.failure_snapshot();require(c['bytes']==be.MAX_COUNTER and c.failed,'overflow changed completed counter')
    require(snapshot['failure']['unknown_rejected_residual'] is True and snapshot['failure']['attempted_value'] is None,'overflow residual lost')
    expected(be.BoundExceeded,c.checked_snapshot,'previously rejected');expected(be.BoundExceeded,lambda:c.__setitem__('bytes',0),'failed or unknown')
    require(c.failure_snapshot()==snapshot,'failure evidence changed');return {'rejection':err,'snapshot':snapshot}
case('counter_overflow_preserved_failure',counter_overflow)

def counter_reject(root):
    rows=[]
    for key,value in [('x',float('inf')),('x',float('nan')),('x',-1),('x',True),('unbound',1)]:
        c=be.CheckedCounters({'x':0});err=expected(be.BoundExceeded,lambda:c.__setitem__(key,value));require(c['x']==0 and c.failed,'invalid counter mutation accepted');rows.append({'key':key,'kind':type(value).__name__,'rejection':err,'snapshot':c.failure_snapshot()})
    return rows
case('counter_invalid_values_and_key',counter_reject)

def counter_read_overflow(root):
    p=root/'value';p.write_bytes(b'abc');c=be.CheckedCounters({'bytes':be.MAX_COUNTER,'opens':0,'stats':0,'reads':0})
    def opened():c['opens']+=1
    def stated():c['stats']+=1
    def read(n):c['reads']+=1;c['bytes']+=n
    err=expected(be.BoundExceeded,lambda:be.bounded_read(p,3,on_open=opened,on_stat=stated,on_read=read),'integer token')
    snap=c.failure_snapshot();require(snap['completed']['reads']==1 and snap['completed']['opens']==1 and snap['completed']['stats']==1,'completed read/open/stat counts lost')
    require(snap['failure']['unknown_rejected_residual'] and snap['completed']['bytes']==be.MAX_COUNTER,'overflow became successful read');return {'snapshot':snap,'actual_fixture_bytes_read':3,'rejection':err}
case('read_counter_overflow_preserves_completed_costs',counter_read_overflow)

def project_event_gate(root):
    p=root/'metadata_guard.py';p.write_bytes(b'VALUE = 7\n');raw_sha=digest(p)
    # The pure project loader is exercised with metadata code only, never a finder-installed numerical module.
    original=be.EVENTS
    try:
        be.EVENTS=be.EventBudget({'project_create':1,'project_exec':1})
        # Preserve compatibility with an explicit imported EVENTS alias while exercising the same production guard.
        prior=getattr(verified,'EVENTS',None)
        if hasattr(verified,'EVENTS'):verified.EVENTS=be.EVENTS
        loader=verified.VerifiedLoader('metadata_guard',str(p),raw_sha,False);m=ModuleType('metadata_guard');loader.exec_module(m)
        require(m.VALUE==7 and be.EVENTS.snapshot()['used']['project_exec']==1,'exact event source failed')
        p.rename(root/'metadata_guard_retained.py');m2=ModuleType('metadata_guard_rejected')
        err=expected(be.BoundExceeded,lambda:loader.exec_module(m2),'event ceiling')
        require(not hasattr(m2,'VALUE'),'rejected source executed');snap=be.EVENTS.snapshot();require(snap['failure']['attempted_amount']==1,'import overflow lacks attempted event')
    finally:
        be.EVENTS=original
        if hasattr(verified,'EVENTS'):verified.EVENTS=prior
    return {'snapshot':snap,'rejection':err,'moved_source_proves_event_rejects_before_read':True}
case('project_import_event_before_read',project_event_gate)

def protected_failure(root):
    c=be.CheckedCounters({'read_bytes':be.MAX_COUNTER});expected(be.BoundExceeded,lambda:c.__setitem__('read_bytes',be.MAX_COUNTER+1))
    event=be.EventBudget({'poll':1});event.take('poll');expected(be.BoundExceeded,lambda:event.take('poll'))
    record={'schema':'E16-fixture-guard-failure-v1','success':False,'counters':c.failure_snapshot(),'events':event.snapshot(),'failed_operation_byte_residual':'unknown'}
    raw=encode(record);tree=bio.BoundedTree(root/'protected',limit=16384,closure_reserve=8192,create=True,max_files=12,max_dirs=4)
    # Only temporary-name generation is deterministic. Actual production reserve/write/fsync/replace/close run unchanged.
    original=bio.uuid.uuid4;bio.uuid.uuid4=lambda:SimpleNamespace(hex='0'*31+'1')
    try:tree.write_bytes('FAILURE.json',raw,closure=True)
    finally:bio.uuid.uuid4=original
    require(json.loads((tree.root/'FAILURE.json').read_bytes())==record,'failure evidence readback mismatch')
    require(tree.census()['bytes']==len(raw) and tree._used==len(raw),'failure artifact debit differs')
    expected(be.BoundExceeded,c.checked_snapshot);expected(be.BoundExceeded,lambda:event.take('poll',0))
    return {'retained_bytes':len(raw),'protected_budget':8192,'failure_sha256':digest(tree.root/'FAILURE.json'),'guard_continuation_rejected':True,'atomic_writer_not_modified':True}
case('changed_guard_protected_failure_publication',protected_failure)

def source_wiring(root):
    trees={n:ast.parse((BASE/n).read_text()) for n in ['durability.py','verified_imports.py','runtime_dependencies.py','real_driver.py','launcher.py','observer.py','outer.py']}
    journal=next(x for x in trees['durability.py'].body if isinstance(x,ast.ClassDef) and x.name=='Journal')
    method=next(x for x in journal.body if isinstance(x,ast.FunctionDef) and x.name=='_bytes')
    text=ast.unparse(method);require('bounded_read' in text and ('expected_size' in text),'Journal no bounded fixed-length delegate')
    require(not any(isinstance(x,ast.Call) and isinstance(x.func,ast.Attribute) and x.func.attr=='read' for x in ast.walk(method)),'Journal retains unbounded direct read')
    wiring={}
    for name,tree in trees.items():
        if name=='durability.py':continue
        calls=[ast.unparse(n) for n in ast.walk(tree) if isinstance(n,ast.Call) and ((isinstance(n.func,ast.Attribute) and n.func.attr=='take') or (isinstance(n.func,ast.Name) and n.func.id=='bounded_read'))]
        wiring[name]=calls
    require(wiring['verified_imports.py'] and wiring['runtime_dependencies.py'],'import event wiring absent')
    for name in ['real_driver.py','launcher.py','observer.py','outer.py']:require(any('poll_' in c for c in wiring[name]),'poll event wiring absent: '+name)
    return {'journal_method_sha256':hashlib.sha256(text.encode()).hexdigest(),'event_calls':wiring,'scope':'AST composition evidence only; no numerical Journal, supervisor topology, or OS session executed'}
case('changed_callsite_source_wiring',source_wiring)

require([x['id'] for x in results]==plan['cases'],'case order differs')
for source,sha in plan['source_files'].items():require(digest(source)==sha,'source changed during run: '+source)
for base in (BASE/'tests',REV):
    for p in base.rglob('*'):
        require(not p.is_symlink(),'fixture left symlink')
        if p.is_file():require(p.stat().st_nlink==1,'fixture left hardlink')
require(not any(n.split('.')[0] in FORBIDDEN-{'random'} for n in sys.modules),'forbidden module imported')
summary={'schema':'E16-changed-guard-test-results-v1','plan_sha256':digest(plan_path),'source_files':plan['source_files'],'case_count':len(results),'passed_count':sum(x['passed'] for x in results),'all_cases_passed':all(x['passed'] for x in results),'elapsed_seconds':(time.monotonic_ns()-started)/1e9,'no_numeric_import':True,'no_raw_data_read':True,'no_model_or_rng_call':True,'no_slot_consumed':True,'no_execution_admission':True,'failure_paths_pass':False,'untested':plan['untested']}
write(OUT/'RESULTS.json',encode(summary));print(json.dumps({k:summary[k] for k in ('case_count','passed_count','all_cases_passed','elapsed_seconds','failure_paths_pass')},sort_keys=True))
raise SystemExit(0 if summary['all_cases_passed'] else 1)
