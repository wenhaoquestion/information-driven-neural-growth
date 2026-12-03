import hashlib
import importlib
import json
import os
from pathlib import Path
import sys
import time
import types
BASE = Path(__file__).resolve().parents[1]
MODE = Path(__file__).stem.replace('_fixture_v2', '')
PLAN_SHA = sys.argv[1]
PLAN_PATH = BASE / 'preparation/FIXTURE_PLAN_v2.json'
PLAN_RAW = PLAN_PATH.read_bytes()
assert hashlib.sha256(PLAN_RAW).hexdigest() == PLAN_SHA
PLAN = json.loads(PLAN_RAW)
REVIEW_PATH = BASE / 'review/FIXTURE_PRE_REVIEW_v2.json'
REVIEW = json.loads(REVIEW_PATH.read_bytes())
assert REVIEW['decision'] == 'approve_fixture_only' and REVIEW['plan_sha256'] == PLAN_SHA
assert REVIEW['harness_hashes'][str(Path(__file__).resolve())] == hashlib.sha256(Path(__file__).read_bytes()).hexdigest()
OUT = BASE / 'fixtures' / (MODE + '01')
OUT.mkdir(exist_ok=False)
START = time.monotonic()
BEFORE_PATH = list(sys.path)
REPORT = {'mode': MODE, 'plan_sha256': PLAN_SHA, 'review_sha256': hashlib.sha256(REVIEW_PATH.read_bytes()).hexdigest(), 'pid': os.getpid(), 'checks': [], 'status': 'started'}
def sha(p): return hashlib.sha256(p.read_bytes()).hexdigest()
def boundary():
    assert time.monotonic() - START < PLAN['internal_seconds'][MODE]
    r = Path(PLAN['control_root'])
    assert not any((r / x).exists() for x in ('STOP', 'STOP.json'))
    control = json.loads((r / 'CONTROL.json').read_bytes())
    assert control['mode'] == 'active'
    assert any(w['role']=='experiments' and w['task_id']==PLAN['task'] for w in control['workers'])
    assert sha(Path(PLAN['historical_phase']['path'])) == PLAN['historical_phase']['sha256']
    assert not Path(PLAN['future_activity_path']).exists()
    assert all(not (BASE/n).exists() for n in ['admissions','runs','outer_runs','overhead'])
    assert sum(p.stat().st_size for p in (BASE/'fixtures').rglob('*') if p.is_file()) < 8*1024**2-65536
    assert sum(p.stat().st_size for p in BASE.rglob('*') if p.is_file()) < 128*1024**2-65536
    assert not any(n=='numpy' or n.startswith('numpy.') for n in sys.modules)
def passed(name, detail=None):
    boundary();REPORT['checks'].append({'id':name,'pass':True,'detail':detail})
def preflight():
    boundary()
    assert dict(os.environ)==PLAN['environment']
    assert str(Path.cwd())==PLAN['cwd']
    assert sys.flags.isolated and sys.flags.no_site and sys.dont_write_bytecode
    assert sys.version_info[:3]==tuple(PLAN['python_version'])
    assert Path(sys.executable).resolve()==Path(PLAN['interpreter']['path']).resolve()
    assert sha(Path(PLAN['interpreter']['path']))==PLAN['interpreter']['sha256']
    project=Path(PLAN['cwd'])
    assert all(p and Path(p).resolve()!=project and project not in Path(p).resolve().parents for p in sys.path)
    for item in PLAN['source_pins']+PLAN['harnesses']:
        p=Path(item['path']);assert p.stat().st_size==item['bytes'] and sha(p)==item['sha256']
    passed('frozen_sources_runtime_environment', {'sys_path':list(sys.path)})
def finish():
    assert list(sys.path)==BEFORE_PATH
    assert not list(BASE.rglob('*.pyc')) and not list(BASE.rglob('__pycache__'))
    assert not any(n in sys.modules for n in ['outer','launcher','observer','real_worker','real_audit','real_driver','engine','numerics'])
    for item in PLAN['source_pins']: assert sha(Path(item['path']))==item['sha256']
    passed('no_source_path_bytecode_or_target_change')
    assert [c['id'] for c in REPORT['checks']]==PLAN['expected_checks'][MODE]
    REPORT['status']='pass'
def publish():
    REPORT['elapsed_seconds']=time.monotonic()-START
    REPORT['sys_path_unchanged']=list(sys.path)==BEFORE_PATH
    (OUT/'RESULT.json').write_text(json.dumps(REPORT,indent=2,sort_keys=True)+'\n')
    print(json.dumps({'mode':MODE,'status':REPORT['status'],'checks':len(REPORT['checks']),'result':str(OUT/'RESULT.json')}))
try:
    preflight()
    assert all(n not in sys.modules for n in ['codec_bounds','admission_policy','runtime_dependencies'])
    bindings={p['path']:p['sha256'] for p in PLAN['source_pins']}
    helper_path=BASE/'bootstrap_verified.py'
    helper=types.ModuleType('bootstrap_verified');helper.__file__=str(helper_path)
    helper._E15_CHECKED_SOURCE_SHA256=bindings[str(helper_path)]
    sys.modules['bootstrap_verified']=helper
    source_raw=helper_path.read_bytes()
    assert hashlib.sha256(source_raw).hexdigest()==bindings[str(helper_path)]
    exec(compile(source_raw,str(helper_path),'exec',dont_inherit=True),helper.__dict__)
    events=helper._load('bounded_events',bindings)
    guard=helper._load('verified_imports',bindings);guard.install(bindings)
    startup=helper._load('startup_env',bindings)
    runtime=helper._load('runtime_contract',bindings)
    assert 'runtime_dependencies' not in sys.modules
    assert runtime.TASK==PLAN['task'] and runtime.SLOT==PLAN['slot']
    assert startup.base_environment()==PLAN['environment']
    passed('actual_checked_bootstrap_runtime_prefix')
    # This later pure-helper import is separate from initialize/load_admission.
    deps=importlib.import_module('runtime_dependencies')
    assert deps._INSTALLED is None
    passed('later_actual_dependency_helper_import')
    expected={'bootstrap_verified','bounded_events','verified_imports','startup_env','runtime_contract','codec_bounds','admission_policy','runtime_dependencies'}
    actual={name for name,m in sys.modules.items() if name!='__main__' and getattr(m,'__file__',None) and BASE in Path(m.__file__).resolve().parents}
    assert actual==expected,(actual,expected)
    origins=[]
    for name in sorted(expected):
        module=sys.modules[name];path=BASE/(name+'.py')
        assert module.__file__==str(path) and sha(path)==bindings[str(path)]
        if name in ('codec_bounds','admission_policy','runtime_dependencies'):
            assert type(module.__loader__) is guard.VerifiedLoader
            assert module.__spec__.origin==str(path) and module.__cached__ is None
        origins.append({'module':name,'path':str(path),'sha256':bindings[str(path)]})
    assert guard.MODULE_ROOT==BASE and guard.PROJECT==Path(PLAN['cwd'])
    assert len(guard._INSTALLED.flat_modules)==PLAN['flat_module_count']
    assert events.EVENTS.failure is None and events.EVENTS.used['project_find']>=3
    passed('real_topology_authenticated_origins',origins)
    policy=sys.modules['admission_policy']
    assert policy.TASK==runtime.TASK and policy.SLOT==runtime.SLOT
    assert str(policy.FIXED_PATHS['review'])==str(BASE/'review/CANDIDATE_EXECUTABLE_RESOURCE_REVIEW.json')
    assert str(policy.FIXED_PATHS['coordinator'])==str(BASE/'review/COORDINATOR_ACCEPTANCE.json')
    assert all(not p.exists() for p in policy.FIXED_PATHS.values())
    assert helper._CONTEXT is None and helper._INITIALIZATIONS==0
    assert runtime.READ_EVENTS.used['runtime_read']==0
    passed('candidate_constants_no_admission_or_initialization')
    finish()
except BaseException as exc:
    REPORT['status']='fail';REPORT['error']={'type':type(exc).__name__,'message':str(exc)};raise
finally:publish()
