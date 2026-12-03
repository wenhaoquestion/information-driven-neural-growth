"""Single-batch, retained-evidence launcher for the authorized synthetic checks."""
import argparse
import datetime
import fcntl
import hashlib
import json
import os
from pathlib import Path
import shutil
import signal
import subprocess
import sys
import time

ROOT = Path(__file__).resolve().parent
PROJECT = ROOT.parents[2]
CONTROL = PROJECT / 'research/continuous_20261012'
LIMIT_SECONDS = 600
LIMIT_BYTES = 256 * 1024**2


def write(p, value):
    p.write_text(json.dumps(value, indent=2, sort_keys=True))


def tree_bytes():
    return sum(p.stat().st_size for p in ROOT.rglob('*') if p.is_file())


def active():
    c = json.loads((CONTROL / 'CONTROL.json').read_text())
    if c.get('mode') != 'active' or c.get('round') != 'round04' or list(CONTROL.glob('STOP*')):
        raise RuntimeError('Coordinator STOP/round guard blocks synthetic batch')


def worker(suite):
    import unittest
    def terminate(signum, frame):
        raise TimeoutError("Parent synthetic batch resource deadline")
    signal.signal(signal.SIGTERM, terminate)
    sys.dont_write_bytecode = True
    sys.path.insert(0, str(ROOT))
    loader = unittest.TestLoader()
    if suite == 'integration':
        tests = loader.discover(str(ROOT / 'tests'), pattern='test_engine.py')
    else:
        tests = unittest.TestSuite()
        patterns = ['test_costs.py', 'test_durability.py', 'test_numerics.py']
        if suite == 'all':
            patterns.append('test_engine.py')
        for pattern in patterns:
            tests.addTests(loader.discover(str(ROOT / 'tests'), pattern=pattern))
        if suite == 'focused':
            sys.path.insert(0, str(ROOT / 'tests'))
            import test_engine
            names = [n for n in loader.getTestCaseNames(test_engine.EngineTests) if not n.startswith('test_01_')]
            tests.addTests(test_engine.EngineTests(n) for n in names)
    result = unittest.TextTestRunner(verbosity=2, failfast=True).run(tests)
    write(Path(os.environ['ADAPTER_TEST_OUTPUT']) / 'test_result.json',
          {'tests_run': result.testsRun, 'errors': len(result.errors), 'failures': len(result.failures),
           'skipped': len(result.skipped), 'success': result.wasSuccessful()})
    return 0 if result.wasSuccessful() else 1


def main():
    parser = argparse.ArgumentParser()
    parser.add_argument('--suite', choices=['unit', 'integration', 'all', 'focused'], default='unit')
    parser.add_argument('--worker', action='store_true')
    parser.add_argument('--seconds', type=int, default=300)
    args = parser.parse_args()
    if args.worker:
        return worker(args.suite)
    active()
    runs = ROOT / 'check_runs'; runs.mkdir(exist_ok=True)
    with (runs / '.batch.lock').open('a') as lock:
        fcntl.flock(lock, fcntl.LOCK_EX | fcntl.LOCK_NB)
        spent = 0.0
        for p in runs.glob('attempt_*/admission.json'):
            end = p.parent / 'resource_receipt.json'
            spent += json.loads(end.read_text())['elapsed_seconds'] if end.exists() else json.loads(p.read_text())['reserved_seconds']
        allowance = min(args.seconds, LIMIT_SECONDS - spent)
        if allowance <= 0 or tree_bytes() >= LIMIT_BYTES - 1024**2:
            raise RuntimeError('Cumulative synthetic budget exhausted')
        attempt = runs / ('attempt_' + str(time.time_ns())); attempt.mkdir()
        snapshot = attempt / 'source_snapshot'; snapshot.mkdir()
        source_map = {}
        for p in sorted(ROOT.rglob('*')):
            if p.is_file() and 'check_runs' not in p.parts and p.suffix in ('.py', '.md'):
                rel = p.relative_to(ROOT); target = snapshot / rel; target.parent.mkdir(parents=True, exist_ok=True)
                shutil.copyfile(p, target); source_map[str(rel)] = hashlib.sha256(p.read_bytes()).hexdigest()
        write(attempt / 'admission.json', {'suite': args.suite, 'reserved_seconds': allowance,
              'prior_measured_or_conservatively_reserved_seconds': spent, 'source_sha256': source_map,
              'time_utc': datetime.datetime.now(datetime.timezone.utc).isoformat(),
              'fixture_scope': 'generated tiny arrays only; no real-data/official-test/model/prediction reads',
              'threads': 1, 'real_data_execution_authorized': False})
        env = dict(os.environ, ADAPTER_TEST_OUTPUT=str(attempt), PYTHONDONTWRITEBYTECODE='1')
        for key in ('OPENBLAS_NUM_THREADS','MKL_NUM_THREADS','OMP_NUM_THREADS','VECLIB_MAXIMUM_THREADS','NUMEXPR_NUM_THREADS'):
            env[key] = '1'
        start = time.perf_counter(); reason = None
        with (attempt / 'console.log').open('w') as log:
            proc = subprocess.Popen([sys.executable, '-B', str(Path(__file__).resolve()), '--worker', '--suite', args.suite],
                                    env=env, stdout=log, stderr=subprocess.STDOUT)
            while proc.poll() is None:
                try:
                    active()
                    if time.perf_counter() - start >= allowance:
                        reason = 'cumulative wall budget reached'
                    if tree_bytes() >= LIMIT_BYTES - 1024**2:
                        reason = 'aggregate storage guard reached'
                except Exception as exc:
                    reason = str(exc)
                if reason:
                    proc.terminate()
                    try: proc.wait(timeout=2)
                    except subprocess.TimeoutExpired: proc.kill(); proc.wait()
                    break
                time.sleep(.5)
        elapsed = time.perf_counter() - start
        receipt = {'elapsed_seconds': elapsed, 'prior_seconds': spent, 'cumulative_seconds': spent + elapsed,
                   'exit_code': proc.returncode, 'interruption_reason': reason, 'artifact_bytes_before_receipt': tree_bytes(),
                   'end_utc': datetime.datetime.now(datetime.timezone.utc).isoformat(),
                   'overhead_scope': 'whole child lifetime including IO; source packaging/orchestration outside timer unknown, not zero'}
        write(attempt / 'resource_receipt.json', receipt)
        print(json.dumps({'attempt': str(attempt), **receipt}, indent=2))
        print((attempt / 'console.log').read_text()[-16000:])
        return proc.returncode if not reason else 2


if __name__ == '__main__':
    raise SystemExit(main())
