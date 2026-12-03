"""Frozen, deterministic payload tests of isolated E15 stdlib surfaces only."""
from pathlib import Path
import hashlib
import importlib
import importlib.abc
import importlib.util
import json
import os
import sys
import time
import traceback
from types import SimpleNamespace, ModuleType

BASE=Path(__file__).absolute().parents[1]
REV=BASE/'revisions/nonlearning_tests_r1'
PLAN=REV/'PLAN.json'
OUT=BASE/'tests/nonlearning_bytes_r1_run01'
FORBIDDEN={'numpy','object_pool','durability','engine','numerics','observation','relation_audit','real_data','real_worker','real_driver','real_audit','attempts','journal_bridge','tiny_synthetic','fixture_batch'}

class NoNumerical(importlib.abc.MetaPathFinder):
    def find_spec(self, fullname, path=None, target=None):
        if fullname.split('.')[0] in FORBIDDEN:raise ImportError('forbidden test import: '+fullname)
        return None

sys.meta_path.insert(0,NoNumerical())

def encode(v):return (json.dumps(v,sort_keys=True,indent=2,allow_nan=False)+'\n').encode()
def sha(p):return hashlib.sha256(Path(p).read_bytes()).hexdigest()
def require(ok,msg):
    if not ok:raise AssertionError(msg)
def write(path,raw):
    require(len(raw)<=262144,'test write cap')
    with Path(path).open('xb') as f:f.write(raw);f.flush();os.fsync(f.fileno())
def module(name):
    path=BASE/(name+'.py');spec=importlib.util.spec_from_file_location(name,path)
    m=importlib.util.module_from_spec(spec);sys.modules[name]=m;spec.loader.exec_module(m);return m

def expected_error(kind,fn,text=None):
    try:fn()
    except kind as exc:
        if text is not None:require(text in str(exc),'wrong rejection reason: '+str(exc))
        return {'type':type(exc).__name__,'message':str(exc)[:2048]}
    raise AssertionError('expected '+kind.__name__+' was not raised')

def view():return SimpleNamespace(_failed=False,_pack_size=3,_log_size=4,_chain='a'*64,
    _new_ids=['one'],_log_tail=bytearray(b'abc'),_entry_pack_size=0,_entry_log_size=0,_entry_chain='0'*64)

def small_tree(root):
    root.mkdir();(root/'nested').mkdir();(root/'a.bin').write_bytes(b'abc');(root/'nested/b.bin').write_bytes(b'defg')
    return root

started=time.monotonic_ns();plan=json.loads(PLAN.read_text())
require(sys.flags.isolated and sys.flags.no_site and sys.dont_write_bytecode,'-I -S -B required')
require(str(Path(sys.executable).absolute())==plan['runtime']['path'] and sha(sys.executable)==plan['runtime']['sha256'],'runtime differs')
require(sha(__file__)==plan['harness_sha256'],'harness changed')
for path,expected in plan['source_files'].items():require(sha(path)==expected,'source changed before test: '+path)
require(not any(n.split('.')[0] in FORBIDDEN for n in sys.modules),'forbidden preloaded module')
OUT.mkdir(exist_ok=False)
write(OUT/'START.json',encode(dict(schema='E15-nonlearning-test-start-v1',plan_sha256=sha(PLAN),started_ns=started,
    physical_slot=False,real_admission=False,one_execution=True)))
resource=module('resource_limits');inc=module('incremental_bytes');io=module('io_bounds');bounded=module('bounded_io');verified=module('verified_imports')
LIMITS=dict(max_bytes=4096,max_files=16,max_dirs=8)
results=[]

def case(name,fn):
    require(name in plan['cases'],'case not frozen')
    require(time.monotonic_ns()-started<25_000_000_000,'internal total test cutoff')
    root=OUT/name;root.mkdir();began=time.monotonic_ns()
    try:
        detail=fn(root);record=dict(id=name,passed=True,detail=detail)
    except BaseException as exc:
        record=dict(id=name,passed=False,error_type=type(exc).__name__,error=str(exc)[:4096],traceback=traceback.format_exc()[-8192:])
    record['elapsed_seconds']=(time.monotonic_ns()-began)/1e9
    write(OUT/(name+'.json'),encode(record));results.append(record)
    total=sum(p.lstat().st_size for p in BASE.joinpath('tests').rglob('*') if p.is_file() or p.is_symlink())+sum(p.stat().st_size for p in REV.rglob('*') if p.is_file())
    require(total<plan['retained_and_temporary_bytes_cap'],'test artifact cap')

def marker_success(root):
    v=view();inc.mark_verified(v);inc.advance_verified(v)
    require((v._entry_pack_size,v._entry_log_size,v._entry_chain)==(3,4,'a'*64),'entry watermark')
    require(not v._new_ids and not v._log_tail and v._tail_verified_at is None,'tail reset')
    return {'committed_watermarks':[3,4],'cleared_tail':True}
case('marker_success',marker_success)
case('marker_unverified_rejected',lambda r:expected_error(inc.IntegrityError,lambda:inc.advance_verified(view()),'lacks an exact'))
def marker_mutated(root):
    v=view();inc.mark_verified(v);v._pack_size+=1
    err=expected_error(inc.IntegrityError,lambda:inc.advance_verified(v),'lacks an exact')
    require(v._entry_pack_size==0,'failed commit advanced');return err
case('marker_mutated_rejected',marker_mutated)
def marker_failed(root):
    v=view();v._failed=True
    return expected_error(inc.IntegrityError,lambda:inc.mark_verified(v),'failed tail')
case('marker_failed_rejected',marker_failed)
def seal_success(root):
    tree=small_tree(root/'tree');seal=inc.full_seal(tree,**LIMITS)
    expected={'files':{'a.bin':hashlib.sha256(b'abc').hexdigest(),'nested/b.bin':hashlib.sha256(b'defg').hexdigest()},'bytes':7,'directories':['nested']}
    require(seal==expected,'full exact seal mismatch');require(inc.verify_seal(tree,expected,**LIMITS)==expected,'verify mismatch')
    write(root/'EXPECTED_SEAL.json',encode(expected));return seal
case('seal_success',seal_success)
def seal_changed(root,kind):
    tree=small_tree(root/'tree');before=inc.full_seal(tree,**LIMITS);write(root/'BEFORE.json',encode(before))
    if kind=='rewrite':(tree/'a.bin').write_bytes(b'abd')
    elif kind=='missing':(tree/'a.bin').unlink()
    elif kind=='orphan':(tree/'orphan.bin').write_bytes(b'z')
    return expected_error(inc.IntegrityError,lambda:inc.verify_seal(tree,before,**LIMITS),'final full')
for kind in ('rewrite','missing','orphan'):case('seal_'+kind+'_rejected',lambda root,k=kind:seal_changed(root,k))
def seal_link(root,kind):
    tree=small_tree(root/'tree')
    if kind=='symlink':(tree/'link').symlink_to('a.bin')
    elif kind=='dir_symlink':(tree/'linked_dir').symlink_to('nested',target_is_directory=True)
    else:os.link(tree/'a.bin',tree/'hardlink')
    return expected_error(inc.IntegrityError,lambda:inc.full_seal(tree,**LIMITS))
for kind in ('symlink','dir_symlink','hardlink'):case('seal_'+kind+'_rejected',lambda root,k=kind:seal_link(root,k))
def seal_quota(root):
    tree=small_tree(root/'tree');errors=[]
    for limits in (dict(max_bytes=6,max_files=16,max_dirs=8),dict(max_bytes=4096,max_files=1,max_dirs=8),dict(max_bytes=4096,max_files=16,max_dirs=0)):
        errors.append(expected_error(inc.IntegrityError,lambda l=limits:inc.full_seal(tree,**l)))
    errors.append(expected_error(inc.IntegrityError,lambda:inc.stream_digest(tree/'a.bin',2),'stream envelope'))
    return errors
case('seal_quotas_rejected',seal_quota)
def aggregate_success(root):
    budget=io.AggregateBudget(root/'aggregate');p=budget.root/'value.bin'
    budget.write_bytes(p,b'abcdefgh');budget.write_bytes(p,b'abc');budget.append_bytes(p,b'de')
    record=budget.reconcile();counter=record['counter']
    require(p.read_bytes()==b'abcde' and counter['retained']==5 and counter['reserved']==0,'settled aggregate differs')
    require(counter['reserve_calls']==3 and counter['commit_calls']==3 and counter['admitted_write_bytes']==13,'full old/new reservations')
    return record
case('aggregate_success',aggregate_success)
def aggregate_oversize(root):
    budget=io.AggregateBudget(root/'aggregate');p=budget.root/'oversize.bin'
    err=expected_error(io.AggregateQuotaExceeded,lambda:budget.before_write(p,io.ORDINARY_WRITE_MAX+1),'ordinary write')
    require(not p.exists(),'oversize write created');counter=json.loads(budget.path.read_text());require(counter['reserved']==0,'failed quota persisted reservation')
    return {'rejection':err,'physical_payload_bytes':0,'local_pending_bytes':budget._pending[str(p)]}
case('aggregate_oversize_rejected',aggregate_oversize)
def aggregate_unreserved_delta(root):
    budget=io.AggregateBudget(root/'aggregate');p=budget.root/'value.bin';budget.before_write(p,8)
    err=expected_error(io.AggregateQuotaExceeded,lambda:budget.after_write(p,9),'exceeds prior')
    require(budget.snapshot()['reserved']==8 and budget._pending[str(p)]==8,'unsettled charge lost');return err
case('aggregate_excess_delta_rejected',aggregate_unreserved_delta)
def aggregate_protection(root):
    budget=io.AggregateBudget(root/'aggregate');p=budget.root/'session/exit.json';budget.write_bytes(p,b'exitdata')
    first=budget.snapshot();require(first['protected_debits']['actual_exit']==8 and first['remaining_protection']==io.PROTECTED_BYTES-8,'protection transfer')
    err=expected_error(io.AggregateQuotaExceeded,lambda:budget.write_bytes(p,b'again'),'single-use')
    fresh=io.AggregateBudget(budget.root);require(fresh.snapshot()['protected_debits']['actual_exit']==8,'protected debit refunded')
    return {'first':first,'duplicate_rejection':err,'fresh_debit':8}
case('aggregate_protection_single_use',aggregate_protection)
def aggregate_payload_failure(root):
    budget=io.AggregateBudget(root/'aggregate');p=budget.root/'value.bin';original=io._durable_replace
    def fail(path,payload):
        if Path(path)==p:(p.parent/'retained_failure.tmp').write_bytes(payload[:2]);raise OSError('injected payload publication failure')
        return original(path,payload)
    io._durable_replace=fail
    try:err=expected_error(OSError,lambda:budget.write_bytes(p,b'abcdefgh'),'injected payload')
    finally:io._durable_replace=original
    counter=json.loads(budget.path.read_text());require(counter['reserved']==8 and counter['retained']==0,'failed payload charge lost')
    expected_error(io.AggregateQuotaExceeded,lambda:budget.before_write(budget.root/'next',1),'unresolved')
    fresh=io.AggregateBudget(budget.root);report=fresh.reconcile();require(report['counter']['reserved']==8 and report['physical']['bytes']==2,'fresh construction erased unresolved bytes')
    return {'failure':err,'conservative_reservation':8,'actual_retained_partial_bytes':2,'fresh_reconciliation':report}
case('aggregate_payload_failure_retained',aggregate_payload_failure)
def aggregate_counter_failure(root):
    budget=io.AggregateBudget(root/'aggregate');original=io._durable_replace;temp=budget.root/('..aggregate_counter.json.retained_test')
    def fail(path,payload):
        if Path(path)==budget.path:temp.write_bytes(payload[:2]);raise OSError('injected counter publication failure')
        return original(path,payload)
    io._durable_replace=fail
    try:err=expected_error(OSError,lambda:budget.before_write(budget.root/'value.bin',8),'injected counter')
    finally:io._durable_replace=original
    fresh=expected_error(io.AggregateQuotaExceeded,lambda:io.AggregateBudget(budget.root),'retained counter temporary')
    require(temp.read_bytes()==b'{"','failed temporary was lost');return {'failure':err,'fresh_rejected':fresh,'partial_bytes':2}
case('aggregate_counter_failure_retained',aggregate_counter_failure)
def bounded_success(root):
    tree=bounded.BoundedTree(root/'tree',limit=128,closure_reserve=32,create=True,max_files=20)
    tree.write_bytes('value',b'abcdefgh');tree.write_bytes('value',b'abc');tree.append_bytes('value',b'de')
    require(tree._used==5 and tree.census()['bytes']==5,'bounded final debit differs');return tree.census()
case('bounded_success',bounded_success)
def bounded_protected(root):
    tree=bounded.BoundedTree(root/'tree',limit=128,closure_reserve=32,create=True,max_files=20)
    tree.write_bytes('normal',b'a'*64)
    err=expected_error(bounded.BoundsError,lambda:tree.write_bytes('normal',b'b'*40),'pre-write')
    require((tree.root/'normal').read_bytes()==b'a'*64 and tree._used==64,'rejected temp charged or original changed')
    expected_error(bounded.BoundsError,lambda:tree.write_bytes('later',b'x'),'pre-write')
    tree.write_bytes('closure',b'c'*32,closure=True)
    require(tree._used==96 and tree.census()['bytes']==96,'closure reserve unavailable')
    return {'rejected_atomic_old_plus_new':104,'normal_ceiling':96,'closure_success':32,'rejection':err}
case('bounded_atomic_peak_and_closure',bounded_protected)
def bounded_partial(root):
    tree=bounded.BoundedTree(root/'tree',limit=128,closure_reserve=32,create=True,max_files=20);original=os.write;calls=[0]
    def fail(fd,data):
        calls[0]+=1
        if calls[0]==1:return original(fd,data[:2])
        raise OSError('injected bounded partial write')
    os.write=fail
    try:err=expected_error(OSError,lambda:tree.write_bytes('value',b'abcdefgh'),'injected bounded')
    finally:os.write=original
    inv=tree.census();require(tree._used==8 and inv['bytes']==2 and len(inv['files'])==1,'partial write reservation lost')
    require('.part-' in inv['files'][0]['path'],'partial temp not retained')
    return {'failure':err,'debited_bytes':tree._used,'physical_bytes':2,'inventory':inv,'normal_continuation_policy_not_asserted':True}
case('bounded_partial_write_retained',bounded_partial)
def bounded_links(root):
    tree=bounded.BoundedTree(root/'tree',limit=128,closure_reserve=32,create=True,max_files=20);target=root/'external';target.write_bytes(b'x');(tree.root/'link').symlink_to(target)
    return [expected_error(bounded.BoundsError,lambda:tree.write_bytes('link',b'z'),'symlink'),expected_error(bounded.BoundsError,tree.census,'linked census')]
case('bounded_link_rejected',bounded_links)
def import_good(root):
    path=root/'e15_metadata_good.py';path.write_bytes(b"VALUE = 7\nLABEL = 'metadata-only'\n")
    m=ModuleType('e15_metadata_good');loader=verified.VerifiedLoader(m.__name__,str(path),sha(path),False);loader.exec_module(m)
    require((m.VALUE,m.LABEL)==(7,'metadata-only'),'metadata module changed');return {'value':7,'source_sha256':sha(path)}
case('verified_import_exact_bytes',import_good)
def import_changed(root):
    path=root/'e15_metadata_changed.py';path.write_bytes(b'VALUE = 7\n');before=sha(path);path.write_bytes(b'VALUE = 8\n')
    m=ModuleType('e15_metadata_changed');loader=verified.VerifiedLoader(m.__name__,str(path),before,False)
    err=expected_error(ImportError,lambda:loader.exec_module(m),'source changed before actual import')
    require(not hasattr(m,'VALUE'),'unverified code executed');return err
case('verified_import_changed_rejected',import_changed)
def import_link(root):
    path=root/'actual.py';path.write_bytes(b'VALUE = 7\n');link=root/'link.py';link.symlink_to(path)
    return expected_error(ImportError,lambda:verified.VerifiedLoader('x',str(link),sha(path),False).exec_module(ModuleType('x')),'symlink')
case('verified_import_link_rejected',import_link)
def import_finder(root):
    path=root/'e15_metadata_unbound.py';path.write_bytes(b'VALUE = 7\n')
    sys.path.insert(0,str(root))
    try:
        err=expected_error(ImportError,lambda:verified.VerifiedFinder({}).find_spec('e15_metadata_unbound'),'unbound project module')
        found=verified.VerifiedFinder({str(path):sha(path)}).find_spec('e15_metadata_unbound')
        require(isinstance(found.loader,verified.VerifiedLoader),'bound loader missing')
    finally:sys.path.remove(str(root))
    return err
case('verified_finder_bound_and_unbound',import_finder)
require({x['id'] for x in results}==set(plan['cases']),'frozen case missing')
for path,expected in plan['source_files'].items():require(sha(path)==expected,'source changed during test: '+path)
require(not any(n.split('.')[0] in FORBIDDEN for n in sys.modules),'forbidden import occurred')
final=dict(schema='E15-nonlearning-test-results-v1',plan_sha256=sha(PLAN),source_files=plan['source_files'],
 elapsed_seconds=(time.monotonic_ns()-started)/1e9,results=results,passed=sum(x['passed'] for x in results),failed=sum(not x['passed'] for x in results),
 complete=True,model_runs=0,data_reads=0,numerical_imports=0,subprocesses=0,actual_slots=0,
 untested=plan['untested'],not_execution_admission=True)
write(OUT/'RESULTS.json',encode(final))
print(json.dumps({'passed':final['passed'],'failed':final['failed'],'elapsed_seconds':final['elapsed_seconds'],'result_path':str(OUT/'RESULTS.json')}))
raise SystemExit(0 if final['failed']==0 else 1)
