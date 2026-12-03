"""Synthetic-only resource/lineage regression checks; no data or training API import."""
import ast
import copy
import hashlib
import json
import os
from pathlib import Path
import resource
import signal
import tempfile
import time
import io

HERE=Path(__file__).resolve().parent
SOURCE=HERE/'study.py'
PROGRAM=ast.parse(SOURCE.read_text())
PURE={n.name:n for n in PROGRAM.body if isinstance(n,ast.FunctionDef)}
NAMES={'read','sha','json_bytes','stage_for','size_bytes','resource_check','write_blob','write',
       'checked_project_path','sources','signature','validate_lineage','validate_stage','finish','ident',
       'receipt_metadata','all_work','require_resolved_work'}
ENV=dict(Path=Path,hashlib=hashlib,json=json,os=os,resource=resource,signal=signal,tempfile=tempfile,time=time,io=io,copy=copy)
exec(compile(ast.Module(body=[PURE[n] for n in NAMES],type_ignores=[]),str(SOURCE),'exec'),ENV)
CHECKS=[]
def dump(p,v):p.parent.mkdir(parents=True,exist_ok=True);p.write_text(json.dumps(v,indent=2))
def digest(p):return hashlib.sha256(p.read_bytes()).hexdigest()
def check(name,fn):fn();CHECKS.append({'name':name,'passed':True})
def rejected(fn):
    try:fn()
    except (AssertionError,FileNotFoundError):return
    raise AssertionError('Expected rejection')
def fixture(base):
    root=base/'experiment_line_20261011/round4';control=base/'research/continuous_20261012'
    ENV.update(ROOT=root,PROJECT=base,CONTROL=control,LINEAGE_NAME='PRETEST_LINEAGE_v4.json',_RECEIPT_METADATA_CACHE={},
        CUMULATIVE_BYTES=2*1024**3,STAGE_BYTES=1024**3,FAILURE_HEADROOM_BYTES=32*1024**2,TOTAL_CAP=1_500_000_000_000,
        PRETEST_STAGES=['tune_cached','tune_screened','tune_grow_only','tune_fixed','select_dynamic','pilot_dynamic','tune_conditional','select_fixed','pilot_fixed'],
        LEGACY_STAGES={'tune_cached','tune_screened','tune_grow_only','tune_fixed'})
    paths=[root/'code/kernel.py',root/'code/study.py',root/'code/analyze.py',root.parent/'round2/code/controller.py',
           root.parent/'round2/stage_a/code/cached_rank.py',root.parent/'round2/stage_a/code/adaptive_original.py',root/'PROTOCOL.md',root/'configs/satellite_split.json']
    for p in paths:p.parent.mkdir(parents=True,exist_ok=True);p.write_text('synthetic original '+p.name)
    legacy={'sources':ENV['sources'](),'protocol_sha256':digest(root/'PROTOCOL.md'),'split_sha256':digest(root/'configs/satellite_split.json'),
        'declared_test_sha256':'4b9167b8a92baafafed7c8809aef86d0683a5e685c19d98d119fa6974f0f2479'}
    files={str(p.relative_to(base)):digest(p) for p in paths}
    snapshot=root/'pretest_snapshot_v3/MANIFEST.json'
    for p in paths:q=snapshot.parent/'files'/p.relative_to(base);q.parent.mkdir(parents=True,exist_ok=True);q.write_bytes(p.read_bytes())
    dump(snapshot,{'signature':legacy,'files':files})
    review=base/'theory/v3.md';review.parent.mkdir();review.write_text('synthetic original review')
    old={'decision':'cleared','reviewer_role':'theory','signature':legacy,'review_artifact':str(review.relative_to(base)),
        'review_sha256':digest(review),'reviewed_manifest_path':str(snapshot.relative_to(base)),'reviewed_manifest_sha256':digest(snapshot)}
    oldpath=root/'resource_amendment_v4/original_v3/REVIEW_CLEARANCE.json';dump(oldpath,old)
    decision=control/'reviews/HB02_STORAGE_DECISION.json'
    dump(decision,{'decision':'approved_resource_only_pending_exact_lineage_review','cumulative_artifact_limit_bytes':ENV['CUMULATIVE_BYTES'],
        'new_artifact_limit_per_stage_bytes':ENV['STAGE_BYTES'],'training_search_proxy_ceiling':ENV['TOTAL_CAP'],
        'stage_wall_time_limit_seconds':1800,'numerical_or_scientific_changes_authorized':False})
    ENV.update(V3_CLEARANCE_SHA256=digest(oldpath),RESOURCE_DECISION_SHA256=digest(decision))
    stages={}
    for stage in sorted(ENV['LEGACY_STAGES']):
        dest=root/'results'/stage;dump(dest/'freeze.json',{'stage':stage,'signature':legacy,'metadata':{}})
        dump(dest/'summary.json',[])
        dump(dest/'completion.json',{'files':{p.name:digest(p) for p in dest.iterdir()},'trials':0,'failures':[],'selection_work':0,'executed_work':0})
        stages[stage]={'freeze_sha256':digest(dest/'freeze.json'),'completion_sha256':digest(dest/'completion.json')}
    lineage={'schema_version':1,'amendment':'resource-only-v4','legacy_signature':legacy,
        'legacy_clearance':{'path':str(oldpath.relative_to(base)),'sha256':digest(oldpath)},
        'legacy_snapshot':{'path':str(snapshot.relative_to(base)),'sha256':digest(snapshot)},
        'resource_decision':{'path':str(decision.relative_to(base)),'sha256':digest(decision)},'completed_stages':stages}
    dump(root/'PRETEST_LINEAGE_v4.json',lineage)
    (root/'code/study.py').write_text('synthetic new runner');(root/'PROTOCOL.md').write_text('synthetic new resource protocol')
    v4review=base/'theory/v4.md';v4review.write_text('synthetic exact v4 review')
    def review_current():dump(root/'REVIEW_CLEARANCE.json',{'decision':'cleared','reviewer_role':'theory','signature':ENV['signature'](),
        'review_artifact':str(v4review.relative_to(base)),'review_sha256':digest(v4review)})
    review_current()
    return root,lineage,review_current

def with_fixture(fn):
    with tempfile.TemporaryDirectory(prefix='resource-v4-synthetic-') as tmp:
        return fn(*fixture(Path(tmp)))

def valid(root,lineage,refresh):
    for stage in ENV['LEGACY_STAGES']:ENV['validate_stage'](stage)
check('four exact legacy stages accepted',lambda:with_fixture(valid))
check('unexpected stage rejected',lambda:with_fixture(lambda *_:rejected(lambda:ENV['validate_stage']('alien_stage'))))
def modified_freeze(root,*_):
    p=root/'results/tune_cached/freeze.json';p.write_text(p.read_text()+' ')
    rejected(lambda:ENV['validate_stage']('tune_cached'))
check('modified original freeze rejected',lambda:with_fixture(modified_freeze))
def modified_completion(root,*_):
    p=root/'results/tune_cached/completion.json';p.write_text(p.read_text()+' ')
    rejected(lambda:ENV['validate_stage']('tune_cached'))
check('modified completion rejected',lambda:with_fixture(modified_completion))
def unlisted(root,lineage,_):
    dump(root/'results/select_dynamic/freeze.json',{'stage':'select_dynamic','signature':lineage['legacy_signature'],'metadata':{}})
    rejected(lambda:ENV['validate_stage']('tune_cached'))
check('unlisted legacy stage rejected globally',lambda:with_fixture(unlisted))
def wrong_source(root,lineage,refresh):
    p=root/'results/tune_cached/freeze.json';v=json.loads(p.read_text());v['signature']['sources']['unexpected.py']='0'*64;dump(p,v)
    lineage['completed_stages']['tune_cached']['freeze_sha256']=digest(p)
    dump(root/'PRETEST_LINEAGE_v4.json',lineage);refresh()
    rejected(lambda:ENV['validate_stage']('tune_cached'))
check('wrong original source rejected despite updated lineage receipt',lambda:with_fixture(wrong_source))
def mutated_lineage(root,lineage,_):
    p=root/'PRETEST_LINEAGE_v4.json';p.write_text(p.read_text()+' ')
    rejected(lambda:ENV['validate_stage']('tune_cached'))
check('lineage not bound by current clearance rejected',lambda:with_fixture(mutated_lineage))
def changed_snapshot(root,*_):
    p=root/'pretest_snapshot_v3/files/experiment_line_20261011/round4/code/kernel.py';p.write_text('changed')
    rejected(lambda:ENV['validate_stage']('tune_cached'))
check('modified original snapshot rejected',lambda:with_fixture(changed_snapshot))
def changed_kernel(root,*_):
    (root/'code/kernel.py').write_text('changed')
    rejected(lambda:ENV['validate_stage']('tune_cached'))
check('changed numerical kernel rejected',lambda:with_fixture(changed_kernel))
def resource_boundaries(root,*_):
    dest=root/'results/select_dynamic';dest.mkdir()
    current=ENV['size_bytes']();ENV.update(FAILURE_HEADROOM_BYTES=0,CUMULATIVE_BYTES=current+10,STAGE_BYTES=10)
    ENV['resource_check'](dest,10)
    rejected(lambda:ENV['resource_check'](dest,11))
    ENV['CUMULATIVE_BYTES']=current+100
    rejected(lambda:ENV['resource_check'](dest,11))
    target=dest/'a';target.write_bytes(b'12345')
    rejected(lambda:ENV['write_blob'](target,b'123456'))
    assert target.read_bytes()==b'12345' and not list(dest.glob('*.tmp'))
check('cumulative/stage boundaries and atomic old-target peak',lambda:with_fixture(resource_boundaries))
def summary_projection(root,*_):
    dest=root/'results/select_dynamic';dest.mkdir();rows=[{'segment_work':1,'payload':'x'*8000}]
    full=ENV['json_bytes'](rows);ENV.update(FAILURE_HEADROOM_BYTES=0,STAGE_BYTES=len(full)+1)
    rejected(lambda:ENV['finish'](dest,time.perf_counter(),rows))
    assert not (dest/'summary.json').exists() and not (dest/'completion.json').exists()
check('summary plus completion preflight rejects before first write',lambda:with_fixture(summary_projection))
def emergency_caps(root,*_):
    dest=root/'results/select_dynamic';dest.mkdir();ENV.update(FAILURE_HEADROOM_BYTES=10,STAGE_BYTES=12)
    rejected(lambda:ENV['write_blob'](dest/'a',b'123'))
    ENV['write_blob'](dest/'a',b'123',emergency=True)
    rejected(lambda:ENV['write_blob'](dest/'b',b'1234567890',emergency=True))
check('failure headroom available without bypassing hard cap',lambda:with_fixture(emergency_caps))
def guard_receipt(root):
    dest=root/'results/pilot_dynamic';dest.mkdir()
    stem='fixed_h8_lr0.01_constant_s1';path=dest/(stem+'.json')
    model=path.with_suffix('.npz');model.write_bytes(b'synthetic model bytes')
    checkpoints=dest/(stem+'_checkpoints.npz');checkpoints.write_bytes(b'synthetic checkpoint bytes')
    record={'stem':stem,'request':{'arm':'fixed','width':8,'lr':.01,'schedule':'constant'},'seed':1,
        'state_file_sha256':digest(model),'checkpoint_file_sha256':digest(checkpoints),'segment_work':7,
        'result':{'loss_arrays':[float(i) for i in range(1000)]}}
    dump(path,record)
    dump(dest/'budget_reservations.json',[{'affordable':True,'stem':stem,'request':record['request'],'seed':1,'reserved_upper_work':9}])
    return path,record,model,checkpoints

def baseline_guards():
    old_tree=ast.parse((HERE/'original_v3/study.py').read_text())
    env=dict(ENV)
    exec(compile(ast.Module(body=[node for node in old_tree.body if isinstance(node,ast.FunctionDef) and node.name in {'all_work','require_resolved_work'}],type_ignores=[]),'baseline-guards','exec'),env)
    return env

def receipt_equivalence(root,*_):
    path,record,model,checkpoints=guard_receipt(root);baseline=baseline_guards()
    for _ in range(2):
        assert ENV['all_work']()==baseline['all_work']()==7
        assert ENV['require_resolved_work']()==baseline['require_resolved_work']() is None
    cached=ENV['_RECEIPT_METADATA_CACHE'][str(path.resolve())][1]
    assert set(cached)=={'stem','request','seed','state_file_sha256','checkpoint_file_sha256','segment_work'}
    metadata=ENV['receipt_metadata'](path);metadata['request']['width']=100
    assert ENV['receipt_metadata'](path)['request']['width']==8
check('receipt cache matches original guard/work behavior and excludes large arrays',lambda:with_fixture(receipt_equivalence))

def changed_same_stat(root,*_):
    path,record,_,_=guard_receipt(root);assert ENV['all_work']()==7
    before=path.stat();record['segment_work']=8;dump(path,record)
    os.utime(path,ns=(before.st_atime_ns,before.st_mtime_ns))
    assert path.stat().st_size==before.st_size and path.stat().st_mtime_ns==before.st_mtime_ns
    assert ENV['all_work']()==baseline_guards()['all_work']()==8
    ENV['require_resolved_work']()
check('fresh full-byte digest invalidates same-length same-mtime receipt',lambda:with_fixture(changed_same_stat))

def mutated_npz(root,*_):
    _,_,model,checkpoints=guard_receipt(root);ENV['require_resolved_work']()
    old=model.read_bytes();model.write_bytes(b'changed model')
    rejected(ENV['require_resolved_work']);rejected(baseline_guards()['require_resolved_work'])
    model.write_bytes(old);checkpoints.write_bytes(b'changed checkpoints')
    rejected(ENV['require_resolved_work']);rejected(baseline_guards()['require_resolved_work'])
check('cached receipt still triggers fresh model and checkpoint hash checks',lambda:with_fixture(mutated_npz))

def invalid_work(root,*_):
    path,record,_,_=guard_receipt(root);ENV['require_resolved_work']()
    for work in [0,10]:
        record['segment_work']=work;dump(path,record)
        rejected(ENV['require_resolved_work']);rejected(baseline_guards()['require_resolved_work'])
check('zero and above-reservation work remain rejected after cache warmup',lambda:with_fixture(invalid_work))

def missing_receipt(root,*_):
    path,_,_,_=guard_receipt(root);ENV['require_resolved_work']();path.unlink()
    rejected(ENV['require_resolved_work']);rejected(baseline_guards()['require_resolved_work'])
check('missing terminal receipt remains unresolved after cache warmup',lambda:with_fixture(missing_receipt))

def malformed_receipt(root,*_):
    path,_,_,_=guard_receipt(root);ENV['require_resolved_work']();path.write_text('{bad JSON')
    for fn in [ENV['require_resolved_work'],baseline_guards()['require_resolved_work']]:
        try:fn()
        except json.JSONDecodeError:pass
        else:raise AssertionError('malformed receipt accepted')
check('malformed changed bytes cannot reuse cached metadata',lambda:with_fixture(malformed_receipt))

def encoded_receipt(root,*_):
    path,record,_,_=guard_receipt(root);ENV['require_resolved_work']()
    path.write_bytes(json.dumps(record).encode('utf-16'))
    for fn in [ENV['require_resolved_work'],baseline_guards()['require_resolved_work']]:
        try:fn()
        except UnicodeDecodeError:pass
        else:raise AssertionError('non-UTF8 receipt accepted')
check('metadata parsing retains original UTF8 reader rejection',lambda:with_fixture(encoded_receipt))

# Compare unchanged orchestration/scientific functions structurally, with no import.
old=ast.parse((HERE/'original_v3/study.py').read_text());olddefs={n.name:n for n in old.body if isinstance(n,ast.FunctionDef)}
allowed={'write','signature','reviewed','size_bytes','begin','trial','finish','execute','validate_stage','freeze','evaluate','all_work','require_resolved_work'}
for name,node in olddefs.items():
    if name not in allowed:assert ast.dump(node)==ast.dump(PURE[name]),name+' unexpectedly changed'
CHECKS.append({'name':'all original functions outside resource/lineage delta AST-identical','passed':True})
out={'scope':'synthetic file/JSON fixtures only; no model import, forward pass, training, or test access',
     'study_sha256':digest(SOURCE),'checks':CHECKS,'passed':len(CHECKS)}
(HERE/'SELFCHECK.json').write_text(json.dumps(out,indent=2)+'\n')
print(json.dumps(out,indent=2))
