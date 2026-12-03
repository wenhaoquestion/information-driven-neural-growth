"""Frozen isolated E16 changed-guard fixtures; never imports numerical code."""
import ast
import copy
import hashlib
import importlib.abc
import json
import os
import re
import stat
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
be=load('bounded_events');codec=load('codec_bounds');resource=load('resource_limits');bio=load('bounded_io');verified=load('verified_imports');policy=load('admission_policy');diagnostics=load('diagnostics')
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
        calls=[ast.unparse(n) for n in ast.walk(tree) if isinstance(n,ast.Call) and ((isinstance(n.func,ast.Attribute) and n.func.attr in {'take','poll_step'}) or (isinstance(n.func,ast.Name) and n.func.id in {'bounded_read','poll_step'}))]
        wiring[name]=calls
    require(wiring['verified_imports.py'] and wiring['runtime_dependencies.py'],'import event wiring absent')
    for name in ['real_driver.py','launcher.py','observer.py','outer.py']:require(any('poll_' in c for c in wiring[name]),'poll event wiring absent: '+name)
    return {'journal_method_sha256':hashlib.sha256(text.encode()).hexdigest(),'event_calls':wiring,'scope':'AST composition evidence only; no numerical Journal, supervisor topology, or OS session executed'}
case('changed_callsite_source_wiring',source_wiring)

def extracted_functions(filename, names, globals_extra):
    tree=ast.parse((BASE/filename).read_text());nodes=[x for x in tree.body if isinstance(x,ast.FunctionDef) and x.name in names]
    require({x.name for x in nodes}==set(names),'extracted helper missing')
    module_ast=ast.Module(body=nodes,type_ignores=[]);ast.fix_missing_locations(module_ast)
    env={'Path':Path,'os':os,'stat':stat,'hashlib':hashlib,'json':json,'EventBudget':be.EventBudget,'sys':sys,'policy':policy,'codec_bounds':codec};env.update(globals_extra)
    exec(compile(module_ast,str(BASE/filename),'exec',dont_inherit=True),env)
    return env,hashlib.sha256(ast.dump(module_ast,include_attributes=False).encode()).hexdigest()

def policy_pins(root):
    digest_value='a'*64;rows=[]
    for kind,path in policy.FIXED_PATHS.items():
        pin={'path':str(path),'sha256':digest_value};require(policy.validate_pin(pin,kind)==pin,'fixed pin rejected')
        err=expected(RuntimeError,lambda pin=pin,kind=kind:policy.validate_pin(dict(pin,path=pin['path']+'.alias'),kind),'fixed future')
        rows.append({'kind':kind,'path_bytes':len(str(path).encode()),'alias_rejection':err})
    path='/'+'x'*(policy.PATH_BYTES-1);require(len(path.encode())==policy.PATH_BYTES,'path fixture boundary');policy.validate_pin({'path':path,'sha256':digest_value})
    expected(RuntimeError,lambda:policy.validate_pin({'path':path+'x','sha256':digest_value}),'path envelope')
    utf8='/'+'é'*((policy.PATH_BYTES-1)//2)+'x';require(len(utf8.encode())==policy.PATH_BYTES,'utf8 path boundary');policy.validate_pin({'path':utf8,'sha256':digest_value})
    expected(RuntimeError,lambda:policy.validate_pin({'path':utf8+'x','sha256':digest_value}),'path envelope')
    for digest_value in ('a'*63,'a'*65,'A'*64,'g'*64):expected(RuntimeError,lambda d=digest_value:policy.validate_pin({'path':'/fixture','sha256':d}),'digest envelope')
    for path in ('relative','/fixture/../other'):expected(RuntimeError,lambda p=path:policy.validate_pin({'path':p,'sha256':'a'*64}),'path envelope')
    expected(RuntimeError,lambda:policy.validate_pin({'path':'/fixture','sha256':'a'*64,'extra':False}),'exact prospective')
    return {'fixed_paths':rows,'path_exact_bytes':policy.PATH_BYTES,'synthetic_in_memory_only':True,'approval_created':False}
case('future_pin_exact_path_and_digest_limits',policy_pins)

def policy_sources(root):
    count={f'/fixture/source_{i}':'a'*64 for i in range(policy.SOURCE_COUNT)};require(policy.validate_sources(count)==count,'exact source count rejected')
    expected(RuntimeError,lambda:policy.validate_sources(dict(count,**{'/fixture/extra':'a'*64})),'source count')
    encoded=lambda d:json.dumps(d,sort_keys=True,separators=(',',':'),ensure_ascii=False).encode()
    maximum={('/'+str(i).zfill(3)+'x'*(policy.PATH_BYTES-4)):'b'*64 for i in range(15)}
    last='/last';maximum[last]='b'*64;delta=policy.SOURCE_MAP_BYTES-len(encoded(maximum));require(0<=delta<=policy.PATH_BYTES-len(last),'source map construction')
    del maximum[last];last+='x'*delta;maximum[last]='b'*64
    require(len(encoded(maximum))==policy.SOURCE_MAP_BYTES,'source map exact fixture');policy.validate_sources(maximum)
    overflow=dict(maximum);del overflow[last];overflow[last+'x']='b'*64
    require(len(encoded(overflow))==policy.SOURCE_MAP_BYTES+1,'source map overflow fixture');expected(RuntimeError,lambda:policy.validate_sources(overflow),'source-map byte')
    return {'exact_source_count':len(count),'exact_map_bytes':len(encoded(maximum)),'overflow_map_bytes':len(encoded(overflow)),'synthetic_in_memory_only':True}
case('future_source_count_and_map_byte_limits',policy_sources)

def review_fixture():
    row={key:'a'*64 for key in ['design_manifest_sha256','protocol_sha256','F19_approval_sha256','operational_addendum_sha256','resource_envelope_sha256']}
    row.update(schema='E15-executable-admission-review-v1',reviewer_role='formal',reviewer='fixture-nonauthority',review_task='R04-F22-RESOURCE-DELTA-REVIEW01',task=policy.TASK,slot=policy.SLOT,decision='accepted_exact_e16_execution',acceptance_id='fixture-format-only-not-an-approval',execution_admission_granted=True,bindings={'/fixture/only':'a'*64},conditions={})
    return row

def policy_review(root):
    row=review_fixture()
    # Populate exact condition names only when the standalone policy exposes them; values remain synthetic in memory.
    conditions=getattr(policy,'CONDITION_KEYS',getattr(policy,'CONDITIONS',None))
    if conditions is not None:row['conditions']={k:True for k in conditions}
    require(policy.validate_review(row)==row,'structural review fixture rejected')
    rejected=[]
    for key,value in [('extra',False),('task','R04-E15-REAL-RUNNER-SCREENED01'),('review_task','not-F22'),('execution_admission_granted',False),('resource_envelope_sha256','A'*64),('reviewer','x'*129)]:
        bad=dict(row);bad[key]=value;rejected.append({'field':key,'error':expected(RuntimeError,lambda bad=bad:policy.validate_review(bad))})
    identity=dict(row,reviewer='x'*128);policy.validate_review(identity)
    missing=dict(row);del missing['acceptance_id'];expected(RuntimeError,lambda:policy.validate_review(missing),'exact F22')
    if row['conditions']:
        for kind in ('missing','extra','false'):
            bad=dict(row);bad['conditions']=dict(row['conditions']);first=next(iter(bad['conditions']))
            if kind=='missing':del bad['conditions'][first]
            elif kind=='extra':bad['conditions']['unexpected']=True
            else:bad['conditions'][first]=False
            expected(RuntimeError,lambda bad=bad:policy.validate_review(bad))
    return {'identity_exact_bytes':128,'rejected':rejected,'condition_count':len(row['conditions']),'synthetic_in_memory_only':True,'approval_created':False}
case('future_review_exact_schema_and_authority_fields',policy_review)

def policy_coordinator(root):
    spec={'path':str(policy.FIXED_PATHS['runtime_spec']),'sha256':'a'*64};review={'path':str(policy.FIXED_PATHS['review']),'sha256':'b'*64}
    row={'schema':'E16-stage2-acceptance-v1','task':policy.TASK,'slot':policy.SLOT,'decision':'accepted_for_original_once','stage2_authorized':True,'runtime_spec':spec,'execution_review':review}
    policy.validate_coordinator(row,spec,review);errors=[]
    for key,value in [('stage2_authorized',False),('task','R04-E15-REAL-RUNNER-SCREENED01'),('execution_review',dict(review,sha256='c'*64)),('extra',0)]:
        bad=dict(row);bad[key]=value;errors.append({'field':key,'rejection':expected(RuntimeError,lambda bad=bad:policy.validate_coordinator(bad,spec,review))})
    return {'rejections':errors,'synthetic_in_memory_only':True,'coordinator_acceptance_created':False}
case('future_coordinator_exact_schema_and_matching_pins',policy_coordinator)

def runtime_poll(root):
    env,ast_sha=extracted_functions('runtime_contract.py',{'need','poll_step','poll_snapshot'},{})
    budgets={};work=0
    for _ in range(2):env['poll_step'](budgets,'work',2);work+=1
    err=expected(be.BoundExceeded,lambda:env['poll_step'](budgets,'work',2),'event ceiling')
    snap=env['poll_snapshot'](budgets);require(work==2 and snap['work']['used']['iterations']==2,'poll performed excess work')
    require(snap['work']['failure']['attempted_amount']==1,'poll overflow attempt lost');expected(be.BoundExceeded,lambda:env['poll_step'](budgets,'work',2),'already failed')
    changed={};env['poll_step'](changed,'fixed',2);expected(RuntimeError,lambda:env['poll_step'](changed,'fixed',3),'poll limit changed')
    families={}
    for i in range(8):env['poll_step'](families,str(i),1)
    expected(RuntimeError,lambda:env['poll_step'](families,'ninth',1),'poll family count')
    zero={};expected(be.BoundExceeded,lambda:env['poll_step'](zero,'zero',0),'event ceiling')
    return {'extracted_ast_sha256':ast_sha,'snapshot':snap,'work_after_two_admissions':work,'overflow_rejection':err,'no_process_or_wait_executed':True}
case('actual_poll_helper_exhaustion_before_work',runtime_poll)

def runtime_doc_read(root):
    events=be.EventBudget({'runtime_read':3});env,ast_sha=extracted_functions('runtime_contract.py',{'need','safe_path','read'},{'READ_EVENTS':events})
    cap=policy.DOC_CAPS['grant'];normal=root/'exact-cap-not-an-approval.bin';normal.write_bytes(b'x'*cap)
    out=env['read'](normal.absolute(),cap);require(len(out)==cap,'document cap exact read differs')
    large=root/'over-cap-not-an-approval.bin';large.write_bytes(b'x'*(cap+1))
    err=expected(RuntimeError,lambda:env['read'](large.absolute(),cap),'read envelope')
    require(events.snapshot()['used']['runtime_read']==2,'failed doc read event omitted')
    env['read'](normal.absolute(),cap);normal.rename(root/'exact-cap-retained.bin')
    expected(be.BoundExceeded,lambda:env['read'](normal.absolute(),cap),'event ceiling')
    return {'extracted_ast_sha256':ast_sha,'cap_bytes':cap,'overflow_bytes':cap+1,'events':events.snapshot(),'rejection':err,'approval_created':False}
case('actual_document_reader_cap_and_event_exhaustion',runtime_doc_read)

def origin_helpers(root):
    manifest_pin={'path':'/fixture/not-a-real-runtime-manifest.json','sha256':'a'*64}
    source='/fixture/runtime/numpy/source.py';manifest={'files':{source:{'sha256':'b'*64}}}
    def need(ok,message):
        if not ok:raise RuntimeError(message)
    def canonical(value):return (json.dumps(value,sort_keys=True,separators=(',',':'),allow_nan=False)+'\n').encode()
    def read(path,cap):
        raw=Path(path).read_bytes();need(len(raw)<=cap,'fixture capped read');return raw
    def pin(value):need(value==manifest_pin,'fixture manifest pin');return manifest
    env,ast_sha=extracted_functions('origin_records.py',{'_path','_rows','save_origins','verify_origins'},{'re':re,'need':need,'canonical':canonical,'read':read,'pin':pin,'ORIGIN_BYTES':2*1024**2,'MAX_ROWS':2048})
    class FixtureBudget:
        def __init__(self):self.writes=[]
        def write_bytes(self,path,raw):
            need(len(raw)<=262144,'fixture write ceiling');Path(path).write_bytes(raw);self.writes.append({'path':str(path),'bytes':len(raw)})
    return env,ast_sha,manifest_pin,source,FixtureBudget()

def origin_roundtrip(root):
    env,ast_sha,pin,source,budget=origin_helpers(root)
    rows=[{'module':'numpy','path':source,'sha256':'b'*64},{'module':'numpy.fixture_alias','path':source,'sha256':'b'*64}]
    receipt=env['save_origins'](budget,root,'LEARNER',rows,pin);verified_receipt=env['verify_origins'](receipt,root,'LEARNER',pin)
    retained=json.loads(Path(receipt['path']).read_bytes())
    require(retained['rows']==rows and receipt==verified_receipt and receipt['count']==2,'origin complete aliases not retained')
    require(set(receipt)=={'path','sha256','bytes','count'} and 'rows' not in receipt,'summary embeds full rows')
    require(len(budget.writes)==1 and budget.writes[0]['bytes']==receipt['bytes'],'origin fixture writes disagree')
    return {'extracted_ast_sha256':ast_sha,'receipt':receipt,'complete_retained_rows':2,'summary_has_hash_and_count_without_rows':True,'fixture_budget_and_manifest_only':True,'no_numpy_import':True}
case('origin_complete_alias_records_roundtrip',origin_roundtrip)

def origin_rejections(root):
    env,ast_sha,pin,source,budget=origin_helpers(root);row={'module':'numpy','path':source,'sha256':'b'*64}
    receipt=env['save_origins'](budget,root,'AUDIT',[row],pin);bad=dict(receipt,sha256='0'*64)
    wrong_digest=expected(RuntimeError,lambda:env['verify_origins'](bad,root,'AUDIT',pin),'origin receipt bytes')
    duplicate=expected(RuntimeError,lambda:env['save_origins'](budget,root,'AUDIT',[row,dict(row)],pin),'duplicate origin')
    too_many=expected(RuntimeError,lambda:env['save_origins'](budget,root,'AUDIT',[row]*2049,pin),'origin row count')
    require(len(budget.writes)==1 and env['verify_origins'](receipt,root,'AUDIT',pin)==receipt,'rejected origins rewrote retained rows')
    return {'extracted_ast_sha256':ast_sha,'rejections':[wrong_digest,duplicate,too_many],'writes_after_three_rejections':len(budget.writes),'original_retained_record_preserved':True,'fixture_budget_and_manifest_only':True}
case('origin_wrong_digest_duplicate_and_row_overflow',origin_rejections)

def policy_entry(root):
    pin={'path':'/fixture/metadata-only','sha256':'a'*64}
    row={'schema':'E15-data-entry-approval-v1','task':policy.TASK,'seed':20114300,'arms':['screened'],'decision':'pass_independent_execution_admission','conditions':{key:True for key in policy.CONDITIONS},'reviewer':'fixture-independent-nonauthority','acceptance_id':'fixture-only-no-grant','design_manifest':dict(pin),'design_approval':dict(pin),'execution_review':{'path':str(policy.FIXED_PATHS['review']),'sha256':'a'*64},'theory_addendum':dict(pin),'runtime_spec':{'path':str(policy.FIXED_PATHS['runtime_spec']),'sha256':'b'*64},'raw_read_allowlist':{'/fixture/never-opened-a':'a'*64,'/fixture/never-opened-b':'b'*64},'source_bindings':{'/fixture/metadata-source':'a'*64}}
    policy.validate_entry(row);rejections=[]
    for key,value in [('task','R04-E15-REAL-RUNNER-SCREENED01'),('seed',20114301),('seed',True),('arms',['fixed']),('reviewer','/root'),('acceptance_id','x'*129),('extra',True),('raw_read_allowlist',{'/fixture/one':'a'*64})]:
        bad=dict(row);bad[key]=value;rejections.append({'field':key,'error':expected(RuntimeError,lambda bad=bad:policy.validate_entry(bad))})
    for label in ('missing','extra','false'):
        bad=dict(row);bad['conditions']=dict(row['conditions']);key=next(iter(bad['conditions']))
        if label=='missing':del bad['conditions'][key]
        elif label=='extra':bad['conditions']['unexpected']=True
        else:bad['conditions'][key]=False
        expected(RuntimeError,lambda bad=bad:policy.validate_entry(bad))
    wrong=dict(row);wrong['execution_review']=dict(row['execution_review'],path='/fixture/wrong-review.json');expected(RuntimeError,lambda:policy.validate_entry(wrong),'fixed future')
    return {'required_condition_count':len(row['conditions']),'field_rejections':rejections,'synthetic_in_memory_only':True,'raw_allowlist_paths_never_opened':True,'approval_created':False}
case('future_entry_exact_identity_conditions_and_allowlist',policy_entry)

def attempt_helpers():
    class FixtureAttemptBlocked(RuntimeError):pass
    cap_events=be.EventBudget({'capability_reads':8});bound_events=be.EventBudget({'bound_file_hash':2,'spec_verify':8,'bound_file_set':16})
    env,ast_sha=extracted_functions('attempts.py',{'_read','_file_hash','_path','_close','_pairs','_json','_hash'},{'sys':sys,'policy':policy,'EVENTS':cap_events,'BOUND_EVENTS':bound_events,'AttemptBlocked':FixtureAttemptBlocked,'_MAX_JSON':1048576,'_BOUND_FILE_BYTES':16777216})
    # Freeze the production limits alongside the intentionally reduced per-fixture hash-event limit.
    tree=ast.parse((BASE/'attempts.py').read_text());literal_assignments={}
    for node in tree.body:
        if isinstance(node,ast.Assign) and len(node.targets)==1 and isinstance(node.targets[0],ast.Name) and node.targets[0].id in {'_MAX_JSON','_BOUND_FILE_BYTES','BOUND_EVENTS'}:literal_assignments[node.targets[0].id]=node
    needed={'_MAX_JSON','_BOUND_FILE_BYTES','BOUND_EVENTS'};require(set(literal_assignments)==needed,'production event/size assignments missing')
    constants={'EventBudget':be.EventBudget,'policy':policy};exec(compile(ast.Module(body=list(literal_assignments.values()),type_ignores=[]),str(BASE/'attempts.py'),'exec',dont_inherit=True),constants)
    require(constants['_MAX_JSON']==1048576 and constants['_BOUND_FILE_BYTES']==16777216 and constants['BOUND_EVENTS'].limits=={'bound_file_hash':4096,'spec_verify':8,'bound_file_set':16},'production constants differ from fixture plan')
    return env,ast_sha,FixtureAttemptBlocked,cap_events,bound_events

def attempt_reads(root):
    env,ast_sha,error,events,_=attempt_helpers();normal=root/'normal.json';normal.write_bytes(b'{"n":1}')
    value,sha=env['_read'](normal);require(value=={'n':1} and sha==digest(normal),'attempt read normal differs')
    exact=root/'exact.json';raw=b'{"x":"'+b'a'*(1048576-8)+b'"}';require(len(raw)==1048576,'exact read fixture');exact.write_bytes(raw)
    value,sha=env['_read'](exact);require(len(value['x'])==1048576-8 and sha==digest(exact),'exact metadata boundary')
    too_large=root/'oversize.bin';too_large.write_bytes(b'x'*1048577);expected(error,lambda:env['_read'](too_large),'invalid outer metadata')
    growing=root/'growing.json';growing.write_bytes(b'{"n":1}');original=os.read;seen=[]
    def append_after_read(fd,n):
        out=original(fd,n)
        if not seen:
            seen.append(n)
            with growing.open('ab') as f:f.write(b' ');f.flush()
        return out
    os.read=append_after_read
    try:growth=expected(error,lambda:env['_read'](growing),'quota/growth/identity')
    finally:os.read=original
    require(events.snapshot()['used']['capability_reads']==4,'attempt read event count omitted failure')
    return {'extracted_ast_sha256':ast_sha,'exact_boundary_bytes':1048576,'oversize_rejected_bytes':1048577,'growth_rejection':growth,'read_events':events.snapshot(),'retained_fixture_bytes':sum(x.stat().st_size for x in root.iterdir())}
case('actual_attempt_metadata_read_bound_and_growth',attempt_reads)

def attempt_hashes(root):
    env,ast_sha,error,_,events=attempt_helpers();p=root/'tiny.bin';p.write_bytes(b'abc');require(env['_file_hash'](p)==digest(p),'normal bound hash')
    require(env['_file_hash'](p)==digest(p),'second bound hash');p.rename(root/'tiny-retained.bin')
    exhaustion=expected(be.BoundExceeded,lambda:env['_file_hash'](p),'event ceiling');require(events.snapshot()['used']['bound_file_hash']==2,'hash overflow admitted')
    over=root/'over-stat.bin';over.write_bytes(b'abc');env2,_,error2,_,ev2=attempt_helpers();original_stat=os.fstat;original_read=os.read;read_calls=[]
    def oversize_stat(fd):
        st=original_stat(fd);return SimpleNamespace(st_mode=st.st_mode,st_nlink=st.st_nlink,st_size=16777217)
    def counted_read(fd,n):read_calls.append(n);return original_read(fd,n)
    os.fstat=oversize_stat;os.read=counted_read
    try:over_error=expected(error2,lambda:env2['_file_hash'](over),'pre-read envelope')
    finally:os.fstat=original_stat;os.read=original_read
    require(not read_calls and ev2.snapshot()['used']['bound_file_hash']==1,'over-cap hash read bytes or omitted event')
    growing=root/'growing.bin';growing.write_bytes(b'abc');env3,_,error3,_,ev3=attempt_helpers();seen=[]
    def growth_read(fd,n):
        data=original_read(fd,n)
        if not seen:
            seen.append(n)
            with growing.open('ab') as f:f.write(b'x');f.flush()
        return data
    os.read=growth_read
    try:growth=expected(error3,lambda:env3['_file_hash'](growing),'grew')
    finally:os.read=original_read
    require(growing.read_bytes()==b'abcx','hash growth evidence lost')
    return {'extracted_ast_sha256':ast_sha,'production_hash_event_cap':4096,'fixture_hash_event_cap':2,'event_exhaustion':exhaustion,'overflow_events':events.snapshot(),'oversize_metadata_injection':{'actual_file_bytes':3,'injected_stat_bytes':16777217,'payload_reads':len(read_calls),'rejection':over_error},'growth_rejection':growth,'no_16MiB_file_allocated':True}
case('actual_bound_file_hash_limit_growth_and_exhaustion',attempt_hashes)

def actual_call_failure_diagnostic(root):
    tree=ast.parse((BASE/'durability.py').read_text());raises=[n for n in ast.walk(tree) if isinstance(n,ast.Raise) and n.exc is not None and 'CallFailed' in ast.unparse(n.exc) and 'exception_summary' in ast.unparse(n.exc)]
    require(len(raises)==1,'exact changed CallFailed wrapper missing');statement=raises[0]
    require(not any(isinstance(n,ast.FormattedValue) and isinstance(n.value,ast.Name) and n.value.id=='exc' for n in ast.walk(statement)),'unbounded exception format retained')
    calls=[]
    class Unprintable(Exception):
        def __str__(self):calls.append('str');raise AssertionError('exception __str__ must not run')
        def __repr__(self):calls.append('repr');raise AssertionError('exception __repr__ must not run')
    exc=Unprintable('bounded fixture failure');CallFailed=type('FixtureCallFailed',(RuntimeError,),{})
    env={'name':'fixture','exc':exc,'CallFailed':CallFailed,'exception_summary':diagnostics.exception_summary};module=ast.Module(body=[statement],type_ignores=[]);ast.fix_missing_locations(module)
    try:exec(compile(module,str(BASE/'durability.py'),'exec',dont_inherit=True),env)
    except CallFailed as raised:
        require(raised.__cause__ is exc and len(str(raised).encode())<=2100,'bounded wrapper changed cause or size');summary=str(raised)
    else:raise AssertionError('actual failure raise did not run')
    require(not calls,'custom formatting invoked');return {'exact_raise_ast_sha256':hashlib.sha256(ast.dump(statement,include_attributes=False).encode()).hexdigest(),'summary':summary,'custom_str_repr_calls':calls,'original_cause_preserved':True}
case('actual_call_failure_wrapper_uses_bounded_diagnostic',actual_call_failure_diagnostic)

def codec_boundaries(root):
    require(codec.LIMITS=={'codec':2**38,'array_hash':2**30,'member_read':2**28},'production codec limit changed')
    original=codec._EVENTS;rows=[]
    try:
        for family in codec.LIMITS:
            codec._EVENTS=be.EventBudget({family:2});work=0
            for _ in range(2):codec.take(family);work+=1
            err=expected(be.BoundExceeded,lambda:codec.take(family),'event ceiling');snap=codec.snapshot()
            require(work==2 and snap['used'][family]==2 and snap['failure']['attempted_amount']==1,'codec event prefix lost')
            expected(be.BoundExceeded,lambda:codec.take(family),'already failed');require(codec.snapshot()==snap,'failed codec guard changed evidence')
            rows.append({'family':family,'test_local_limit':2,'completed_work':work,'snapshot':snap,'rejection':err})
    finally:codec._EVENTS=original
    return {'production_limits':codec.LIMITS,'rows':rows,'original_process_budget_restored':True}
case('codec_real_helper_boundaries_and_failure_prefix',codec_boundaries)

def codec_source_wiring(root):
    files=['attempts.py','durability.py','journal_bridge.py','journal_reader.py','object_pool.py','runtime_contract.py'];observed=[]
    def functions(tree):
        found={}
        def visit(nodes,prefix=''):
            for node in nodes:
                if isinstance(node,(ast.ClassDef,ast.FunctionDef,ast.AsyncFunctionDef)):
                    name=prefix+node.name
                    if isinstance(node,(ast.FunctionDef,ast.AsyncFunctionDef)):found[name]=node
                    visit(node.body,name+'.')
        visit(tree.body);return found
    def is_guard(node):
        return isinstance(node,ast.Expr) and isinstance(node.value,ast.Call) and isinstance(node.value.func,ast.Attribute) and isinstance(node.value.func.value,ast.Name) and node.value.func.value.id=='codec_bounds' and node.value.func.attr=='take'
    for filename in files:
        current=functions(ast.parse((BASE/filename).read_text()));before=functions(ast.parse((BASE/'revisions/codec_r1/before'/filename).read_text()))
        for name,node in current.items():
            guards=[x for x in node.body if is_guard(x)]
            if not guards:continue
            require(len(guards)==1 and node.body[0] is guards[0],'codec guard not first before original work')
            require(name in before,'guarded helper absent from preserved before source')
            stripped=copy.deepcopy(node);stripped.body=stripped.body[1:]
            require(ast.dump(stripped,include_attributes=False)==ast.dump(before[name],include_attributes=False),'guard changed helper body: '+filename+':'+name)
            call=guards[0].value;require(len(call.args)==1 and isinstance(call.args[0],ast.Constant),'codec guard family not literal')
            observed.append({'file':filename,'function':name,'family':call.args[0].value,'before_original_work':True,'body_equal_after_guard_removal':True})
    require(len(observed)==16,'exact codec insertion count');counts={f:sum(x['family']==f for x in observed) for f in codec.LIMITS}
    require(counts=={'codec':9,'array_hash':5,'member_read':2},'codec insertion families')
    tree=ast.parse((BASE/'runtime_contract.py').read_text());snapshot=next(x for x in tree.body if isinstance(x,ast.FunctionDef) and x.name=='guard_snapshot')
    require('codec_bounds' in ast.unparse(snapshot) and '.snapshot()' in ast.unparse(snapshot),'loaded codec snapshot missing')
    return {'guard_count':len(observed),'family_counts':counts,'sites':observed,'full_module_before_after_AST_evidence':'revisions/codec_r1/SOURCE_IMPLEMENTATION.json','scope':'numeric helper bodies compared as AST only; none imported or executed'}
case('codec_sixteen_prework_sites_preserve_original_bodies',codec_source_wiring)

def codec_actual_hash_prework(root):
    original=codec._EVENTS;calls=[]
    def counted_sha(raw):calls.append(len(raw));return hashlib.sha256(raw)
    codec._EVENTS=be.EventBudget({'array_hash':1})
    try:
        env,ast_sha=extracted_functions('attempts.py',{'_hash'},{'hashlib':SimpleNamespace(sha256=counted_sha)})
        require(env['_hash'](b'abc')==hashlib.sha256(b'abc').hexdigest(),'actual instrumented hash normal')
        rejection=expected(be.BoundExceeded,lambda:env['_hash'](b'abcdef'),'event ceiling')
        snap=codec.snapshot();require(calls==[3] and snap['used']['array_hash']==1,'rejected codec performed hash work')
    finally:codec._EVENTS=original
    return {'extracted_ast_sha256':ast_sha,'actual_hash_call_sizes':calls,'rejection':rejection,'failure_snapshot':snap,'original_process_budget_restored':True}
case('codec_actual_instrumented_hash_rejects_before_work',codec_actual_hash_prework)

def outer_claim_bound(root):
    tree=ast.parse((BASE/'outer.py').read_text());run=next(x for x in tree.body if isinstance(x,ast.FunctionDef) and x.name=='run')
    matches=[(i,x) for i,x in enumerate(run.body) if isinstance(x,ast.If) and ast.unparse(x.test)=='len(raw) > 4096']
    require(len(matches)==1,'exact outer claim cap missing');index,node=matches[0]
    mkdir=[i for i,x in enumerate(run.body) if isinstance(x,ast.Expr) and isinstance(x.value,ast.Call) and isinstance(x.value.func,ast.Attribute) and isinstance(x.value.func.value,ast.Name) and x.value.func.value.id=='ROOT' and x.value.func.attr=='mkdir']
    opens=[i for i,x in enumerate(run.body) if isinstance(x,ast.Assign) and isinstance(x.value,ast.Call) and ast.unparse(x.value.func)=='os.open' and 'CLAIM.json' in ast.unparse(x.value)]
    require(len(mkdir)==1 and len(opens)==1 and mkdir[0]<index<opens[0] and 'O_EXCL' in ast.unparse(run.body[opens[0]]),'claim cap consumption/publication order differs')
    module=ast.Module(body=[node],type_ignores=[]);ast.fix_missing_locations(module);code=compile(module,str(BASE/'outer.py'),'exec',dont_inherit=True)
    exec(code,{'raw':b'x'*4096});error=expected(RuntimeError,lambda:exec(code,{'raw':b'x'*4097}),'outer claim byte envelope')
    require(not any(root.iterdir()),'claim fixture created files')
    return {'exact_if_ast_sha256':hashlib.sha256(ast.dump(node,include_attributes=False).encode()).hexdigest(),'exact_boundary_bytes':4096,'rejected_bytes':4097,'rejection':error,'order':'ROOT.mkdir then cap then firstO_EXCLCLAIMopen','target_root_or_claim_created':False,'only_isolated_if_node_executed':True}
case('outer_claim_exact_cap_before_first_publication',outer_claim_bound)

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
