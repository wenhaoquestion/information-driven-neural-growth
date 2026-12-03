"""E18 approved pure-byte fixture. No real initialization/admission or child creation."""
import ast
import hashlib
import importlib
import importlib.machinery
import json
import os
from pathlib import Path
import sys
import time
import types

BASE = Path(__file__).resolve().parent
PLAN_PATH = BASE / 'FIXTURE_PLAN_v1.json'
MODE, PLAN_SHA, COMMANDS_SHA = sys.argv[1:]
assert MODE in ('baseline01', 'patched01')
raw_plan = PLAN_PATH.read_bytes()
assert hashlib.sha256(raw_plan).hexdigest() == PLAN_SHA
plan = json.loads(raw_plan)
raw_commands = (BASE / 'RUN_COMMANDS_v1.json').read_bytes()
assert hashlib.sha256(raw_commands).hexdigest() == COMMANDS_SHA
commands = json.loads(raw_commands)
assert commands['plan_sha256'] == PLAN_SHA
review = json.loads((BASE / 'review/PRE_REVIEW_v1.json').read_text())
assert review['decision'] == 'approve_fixture_only'
assert review['plan_sha256'] == PLAN_SHA and review['commands_sha256'] == COMMANDS_SHA
assert review['harness_sha256'] == hashlib.sha256(Path(__file__).read_bytes()).hexdigest()
run = BASE / 'fixtures' / MODE
run.mkdir(exist_ok=False)
report = {'mode': MODE, 'plan_sha256': PLAN_SHA, 'commands_sha256': COMMANDS_SHA,
          'review_sha256': hashlib.sha256((BASE / 'review/PRE_REVIEW_v1.json').read_bytes()).hexdigest(),
          'checks': [], 'status': 'started', 'pid': os.getpid()}
start = time.monotonic()
sys_path_before = list(sys.path)

def digest(path):
    return hashlib.sha256(path.read_bytes()).hexdigest()

def boundary():
    assert time.monotonic() - start < plan['internal_deadline_seconds']
    control = json.loads(Path(plan['control_path']).read_text())
    assert control['mode'] == 'active'
    assert any(w['role'] == 'experiments' and w['task_id'] == plan['task'] for w in control['workers'])
    assert not Path(plan['stop_path']).exists()
    assert digest(Path(plan['phase']['path'])) == plan['phase']['sha256']
    paths = list((BASE / 'fixtures').rglob('*'))
    assert len(paths) <= 200 and not any(p.is_symlink() for p in paths)
    assert sum(p.stat().st_size for p in paths if p.is_file()) < plan['fixture_artifact_cap_bytes'] - 65536
    assert sum(p.stat().st_size for p in BASE.rglob('*') if p.is_file()) < plan['artifact_cap_bytes'] - 65536

def passed(case, detail=None):
    boundary()
    report['checks'].append({'id': case, 'pass': True, 'detail': detail})

def rejected(case, action, exception_type, fragment=None):
    boundary()
    try:
        action()
    except exception_type as exc:
        assert fragment is None or fragment in str(exc), (case, str(exc))
        passed(case, {'exception': type(exc).__name__, 'message': str(exc)})
    else:
        raise AssertionError(case + ': expected rejection absent')

try:
    boundary()
    assert dict(os.environ) == plan['environment'], dict(os.environ)
    assert Path.cwd() == Path(plan['cwd'])
    assert sys.flags.isolated and sys.flags.no_site and sys.dont_write_bytecode
    assert sys.version_info[:3] == tuple(plan['python_version'])
    assert Path(sys.executable).resolve() == Path(plan['interpreter']['path']).resolve()
    assert digest(Path(plan['interpreter']['path'])) == plan['interpreter']['sha256']
    project = Path(plan['cwd'])
    assert all(p and Path(p).resolve() != project and project not in Path(p).resolve().parents for p in sys.path)
    for pin in plan['pins']:
        assert digest(Path(pin['path'])) == pin['sha256'], pin['path']
    passed('frozen_inputs_and_clean_isolation', {'sys_path': list(sys.path), 'environment': dict(os.environ)})
    source_dir = BASE / 'baseline' if MODE == 'baseline01' else BASE
    for name in ('bounded_events.py', 'verified_imports.py', 'bootstrap_verified.py'):
        (run / name).write_bytes((source_dir / name).read_bytes())
    for name, body in plan['synthetic_sources'].items():
        target = run / name
        target.parent.mkdir(parents=True, exist_ok=True)
        target.write_text(body)
    bindings = {str(run / name): digest(run / name) for name in plan['bound_filenames']}
    assert '_e18_probe_codec' not in sys.modules
    # Only helper definitions execute here. initialize/_origins are never called.
    bootstrap = types.ModuleType('_e18_checked_bootstrap')
    bootstrap.__file__ = str(run / 'bootstrap_verified.py')
    code = (run / 'bootstrap_verified.py').read_bytes()
    assert hashlib.sha256(code).hexdigest() == bindings[str(run / 'bootstrap_verified.py')]
    exec(compile(code, bootstrap.__file__, 'exec', dont_inherit=True), bootstrap.__dict__)
    events = bootstrap._load('bounded_events', bindings)
    guard = bootstrap._load('verified_imports', bindings)
    guard.install(bindings)
    startup = bootstrap._load('_e18_probe_startup', bindings)
    assert startup.VALUE == 'synthetic-startup'
    passed('checked_bootstrap_order')
    if MODE == 'baseline01':
        try:
            bootstrap._load('_e18_probe_runtime', bindings)
        except ModuleNotFoundError as exc:
            assert exc.name == '_e18_probe_codec', exc.name
            passed('baseline_isolated_discovery_regression', {'exception': type(exc).__name__, 'missing': exc.name})
        else:
            raise AssertionError('baseline unexpectedly discovers sibling')
        assert '_e18_probe_runtime' not in sys.modules
        passed('failed_bootstrap_cache_entry_removed')
    else:
        runtime = bootstrap._load('_e18_probe_runtime', bindings)
        assert runtime.VALUE == ('codec', 'policy', 'dependency')
        passed('patched_dependency_graph')
        for name in ('_e18_probe_codec', '_e18_probe_policy', '_e18_probe_dependency'):
            module = sys.modules[name]
            assert type(module.__loader__) is guard.VerifiedLoader
            assert module.__spec__.origin == module.__file__ == str(run / (name + '.py'))
            assert module.__cached__ is None and module.__package__ == ''
            assert module.__spec__.submodule_search_locations is None
        passed('verified_loader_origin_metadata')
        original_later_pin = bindings[str(run / '_e18_probe_later.py')]
        bindings[str(run / '_e18_probe_later.py')] = '0' * 64
        later = importlib.import_module('_e18_probe_later')
        assert later.VALUE == 'later' and later.__loader__.expected == original_later_pin
        passed('binding_snapshot_and_later_import')
        rejected('unbound_existing_sibling', lambda: importlib.import_module('_e18_unbound'), ModuleNotFoundError)
        rejected('unbound_pathfinder_fallback', lambda: guard._INSTALLED.find_spec('_e18_unbound', [str(run)]), ImportError, 'unbound project module origin')
        changed = run / '_e18_changed.py'
        (run / '_e18_changed.original.txt').write_bytes(changed.read_bytes())
        changed.write_text("raise AssertionError('UNAUTHENTICATED_BODY_EXECUTED')\n")
        rejected('changed_bytes_before_exec', lambda: importlib.import_module('_e18_changed'), ImportError, 'source changed before actual import')
        assert '_e18_changed' not in sys.modules
        passed('changed_bytes_cache_absent')
        missing = run / '_e18_missing.py'
        missing.rename(run / '_e18_missing.retained.txt')
        rejected('missing_bound_file_no_fallback', lambda: importlib.import_module('_e18_missing'), FileNotFoundError)
        assert '_e18_missing' not in sys.modules
        passed('missing_bound_cache_absent')
        for case, name in [('stdlib_shadow', 'json.py'), ('builtin_shadow', 'sys.py'), ('package_init_rejected', '__init__.py'), ('invalid_flat_name', 'not-a-name.py')]:
            rejected(case, lambda name=name: guard.VerifiedFinder({str(run / name): '0' * 64}), ImportError)
        alias = str(run) + '//' + '_e18_probe_later.py'
        rejected('noncanonical_binding_alias', lambda: guard.VerifiedFinder({alias: original_later_pin}), ImportError)
        rejected('duplicate_alias_not_collapsed', lambda: guard.VerifiedFinder({str(run / '_e18_probe_later.py'): original_later_pin, alias: '0' * 64}), ImportError)
        rejected('package_not_newly_discovered', lambda: importlib.import_module('_e18_pkg'), ModuleNotFoundError)
        assert guard._INSTALLED.find_spec('_e18_pkg.child') is None
        passed('dotted_module_not_newly_discovered')
        before = importlib.machinery.PathFinder.find_spec('json')
        assert before is not None and guard._INSTALLED.find_spec('json') is None
        assert sys.modules['json'].__spec__.origin == before.origin
        passed('stdlib_resolution_deferred')
    assert list(sys.path) == sys_path_before
    assert not list(run.rglob('*.pyc')) and not list(run.rglob('__pycache__'))
    assert not any(n == 'numpy' or n.startswith('numpy.') for n in sys.modules)
    assert not any(n in sys.modules for n in ('outer', 'runtime_contract', 'admission_policy', 'runtime_dependencies'))
    assert events.EVENTS.failure is None
    passed('no_path_mutation_no_bytecode_no_real_application')
    assert [c['id'] for c in report['checks']] == plan['expected_checks'][MODE]
    report['event_budget'] = events.EVENTS.snapshot()
    report['status'] = 'pass'
except BaseException as exc:
    report['status'] = 'fail'
    report['error'] = {'type': type(exc).__name__, 'message': str(exc)}
    raise
finally:
    report['elapsed_seconds'] = time.monotonic() - start
    report['sys_path_unchanged'] = list(sys.path) == sys_path_before
    report['files'] = [{'path': str(p.relative_to(run)), 'bytes': p.stat().st_size, 'sha256': digest(p)} for p in sorted(run.rglob('*')) if p.is_file()]
    (run / 'RESULT.json').write_text(json.dumps(report, indent=2, sort_keys=True) + '\n')
    print(json.dumps({'mode': MODE, 'status': report['status'], 'checks': len(report['checks']), 'result': str(run / 'RESULT.json')}))
