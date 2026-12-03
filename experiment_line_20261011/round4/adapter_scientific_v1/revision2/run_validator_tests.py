"""One-process bounded synthetic software test runner; never a scientific lease."""
from __future__ import annotations

import datetime
import hashlib
import io
import json
import os
from pathlib import Path
import resource
import signal
import sys
import time
import traceback
import unittest


ROOT = Path(__file__).resolve().parent
PROJECT = ROOT.parents[3]


class RetainedResultRunner(unittest.TextTestRunner):
    """Keep partial counts if the one-shot timer interrupts unittest.run."""
    last_result = None

    def _makeResult(self):
        self.last_result = super()._makeResult()
        return self.last_result


def digest(path):
    return hashlib.sha256(path.read_bytes()).hexdigest()


def main():
    started = time.monotonic()
    control = PROJECT / 'research/continuous_20261012'
    if (control / 'STOP.json').exists() or json.loads((control / 'CONTROL.json').read_text())['mode'] != 'active':
        raise RuntimeError('Research stopped before synthetic tests')
    if len(sys.argv) != 2:
        raise RuntimeError('Supply one frozen batch manifest')
    manifest_path = Path(sys.argv[1]).resolve()
    if manifest_path.parent != ROOT:
        raise RuntimeError('Batch manifest must be in this new package')
    manifest = json.loads(manifest_path.read_text())
    if manifest['scope'] != 'synthetic-validator-only' or manifest['seconds_cap'] > 120:
        raise RuntimeError('Invalid synthetic scope or cap')
    if manifest['output_bytes_cap'] > 16 * 1024**2 or manifest['processes'] != 1 or manifest['numeric_threads'] != 1:
        raise RuntimeError('Invalid resource contract')
    mandatory = {'scientific_validator.py', 'frozen_costs.py', 'synthetic_fixtures.py',
                 'test_scientific_validator.py', 'run_validator_tests.py', 'TEST_PLAN.md'}
    if not mandatory.issubset(manifest['source_hashes']):
        raise RuntimeError('Incomplete actual-source freeze')
    for name in ('OMP_NUM_THREADS', 'OPENBLAS_NUM_THREADS', 'MKL_NUM_THREADS', 'VECLIB_MAXIMUM_THREADS', 'NUMEXPR_NUM_THREADS'):
        if os.environ.get(name) != '1':
            raise RuntimeError('Single-thread environment missing: ' + name)
    if sys.flags.optimize != 0 or not sys.dont_write_bytecode:
        raise RuntimeError('Bytecode/optimization flags differ from plan')
    for rel, sha in manifest['source_hashes'].items():
        path = ROOT / rel
        if path.resolve().parent != ROOT and ROOT not in path.resolve().parents:
            raise RuntimeError('Escaping manifest path')
        if digest(path) != sha:
            raise RuntimeError('Frozen source changed: ' + rel)
    review_path = ROOT / manifest['review_path']
    if digest(review_path) != manifest['review_sha256']:
        raise RuntimeError('Independent review changed')
    review = json.loads(review_path.read_text())
    if review['decision'] != 'approved_for_synthetic_tests':
        raise RuntimeError('No independent implementation clearance')
    for rel, sha in manifest['source_hashes'].items():
        if review['source_hashes'].get(rel) != sha:
            raise RuntimeError('Source was not independently cleared: ' + rel)
    output = ROOT / manifest['output_directory']
    if output.parent != ROOT or output.exists():
        raise RuntimeError('Output root already exists or is outside package; no unchanged rerun')
    output.mkdir()
    transcript = io.StringIO()
    resource.setrlimit(resource.RLIMIT_FSIZE, (manifest['output_bytes_cap'], manifest['output_bytes_cap']))
    if not 0 < manifest['inner_seconds_cap'] <= manifest['seconds_cap'] - 5:
        raise RuntimeError('No command/reporting overhead reserve')
    remaining = manifest['inner_seconds_cap'] - (time.monotonic() - started)
    if remaining <= 0:
        raise RuntimeError('Budget exhausted before imports')
    def timed_out(signum, frame):
        # unittest catches Exception per test and would keep going after a
        # one-shot TimeoutError. KeyboardInterrupt propagates out of the suite.
        raise KeyboardInterrupt('Frozen synthetic command wall budget exhausted')
    signal.signal(signal.SIGALRM, timed_out)
    signal.setitimer(signal.ITIMER_REAL, remaining)
    result = None
    failure = None
    runner = RetainedResultRunner(stream=transcript, verbosity=2)
    try:
        suite = unittest.defaultTestLoader.loadTestsFromName('test_scientific_validator')
        result = runner.run(suite)
        forbidden = {'engine', 'numerics', 'synthetic', 'durability', 'attempts', 'evidence', 'object_pool'}
        if forbidden.intersection(sys.modules):
            raise RuntimeError('Forbidden model/runtime module imported')
    except BaseException as exc:
        result = runner.last_result
        failure = {'type': type(exc).__name__, 'message': str(exc), 'traceback': traceback.format_exc()}
    finally:
        signal.setitimer(signal.ITIMER_REAL, 0)
    elapsed = time.monotonic() - started
    text = transcript.getvalue()
    if len(text.encode()) > 128 * 1024:
        failure = {'type': 'OutputCap', 'message': 'Transcript exceeded prospective 128 KiB bound'}
        text = text[:64 * 1024] + '\n[TRUNCATED; BATCH FAILED]\n'
    if (control / 'STOP.json').exists() or json.loads((control / 'CONTROL.json').read_text())['mode'] != 'active':
        failure = {'type': 'ResearchStopped', 'message': 'STOP/CONTROL changed during synthetic batch'}
    successful = result is not None and result.wasSuccessful() and failure is None and elapsed <= manifest['inner_seconds_cap']
    report = {
        'schema': 'R04-E06-synthetic-validator-test-result-v1',
        'scope': 'synthetic software validation only',
        'batch_sha256': digest(manifest_path),
        'created_at_utc': datetime.datetime.now(datetime.timezone.utc).isoformat(),
        'successful': successful,
        'tests_run': None if result is None else result.testsRun,
        'failures': None if result is None else len(result.failures),
        'errors': None if result is None else len(result.errors),
        'failure': failure,
        'elapsed_seconds_in_runner': elapsed,
        'process_pid': os.getpid(),
        'one_process': True,
        'numeric_threads': 1,
        'python_version': sys.version,
        'numpy_version': getattr(sys.modules.get('numpy'), '__version__', None),
        'no_model_execution': True,
        'no_real_data': True,
        'scientific_acceptance': False,
        'validated_trial_roots': [],
    }
    (output / 'transcript.txt').write_text(text)
    (output / 'result.json').write_text(json.dumps(report, indent=2) + '\n')
    retained = sum(p.stat().st_size for p in output.iterdir() if p.is_file())
    if retained > manifest['output_bytes_cap']:
        raise RuntimeError('Test output bound exceeded')
    print(json.dumps({'successful': successful, 'tests_run': report['tests_run'], 'runner_seconds': elapsed,
                      'output_bytes': retained, 'scientific_acceptance': False}))
    return 0 if successful else 1


if __name__ == '__main__':
    raise SystemExit(main())
