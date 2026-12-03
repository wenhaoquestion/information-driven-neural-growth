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
    path=BASE/'resource_envelope.py'
    module=types.ModuleType('_e19_resource_equations');module.__file__=str(path)
    source_raw=path.read_bytes()
    expected=next(p['sha256'] for p in PLAN['source_pins'] if p['path']==str(path))
    assert hashlib.sha256(source_raw).hexdigest()==expected
    exec(compile(source_raw,str(path),'exec',dont_inherit=True),module.__dict__)
    boundary()
    result=module.derive()
    assert result['task']==PLAN['task'] and result['slot']==PLAN['slot']
    assert result['execution_admission'] is False and result['target_executed'] is False
    assert result['scientific_acceptance'] is False and result['complete'] is False
    assert result['own_equation_source_sha256']==sha(path)
    assert result['inequality_checks'] and all(v is True for v in result['inequality_checks'].values())
    passed('actual_resource_equations_and_inequalities',result['inequality_checks'])
    geometry=result['candidate_delta']['geometry'];returned=result['candidate_delta']['full_checkpoint']
    assert geometry['calls']==322 and geometry['epochs']==132 and geometry['width']==20
    assert returned['returned_json_upper']==113293 and returned['parameter_coordinates']==866
    assert result['storage']['batch_limit']==1073741824 and result['storage']['protected_reserve']>=67108864
    for p,digest in result['source_pins'].items(): assert sha(Path(p))==digest
    passed('candidate_geometry_return_and_source_binding',{'geometry':geometry,'full_checkpoint':returned})
    raw=(json.dumps(result,indent=2,sort_keys=True,ensure_ascii=False)+'\n').encode()
    assert len(raw)<=2*1024**2
    (OUT/'RESOURCE_ENVELOPE.json').write_bytes(raw)
    REPORT['resource_output']={'path':str(OUT/'RESOURCE_ENVELOPE.json'),'bytes':len(raw),'sha256':hashlib.sha256(raw).hexdigest()}
    passed('bounded_resource_artifact_only',REPORT['resource_output'])
    finish()
except BaseException as exc:
    REPORT['status']='fail';REPORT['error']={'type':type(exc).__name__,'message':str(exc)};raise
finally:publish()
