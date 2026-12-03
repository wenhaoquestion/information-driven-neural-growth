"""Metadata-only N: validate actual FIFO/environment before consuming handoff.

Import-path order matches numerical N, but no numerical/fixture target is loaded.
No trial capability, Journal, engine operation or certificate is requested.
"""
import json
import os
from pathlib import Path
import stat
import sys
import time

HERE = Path(__file__).resolve().parent
E07 = HERE.with_name('adapter_witness_bridge_v1')
TRACE = HERE.with_name('adapter_trace_v1')
SITE = Path('/Users/question/.cache/codex-runtimes/codex-primary-runtime/dependencies/python/lib/python3.12/site-packages')
CONTROL = HERE.parents[2] / 'research/continuous_20261012'
AGGREGATE = HERE / 'check_runs/R04_E10_METADATA01/attempt'
ATTEMPT = 'R04-E10-METADATA01'


def bootstrap():
    if not (sys.flags.isolated and sys.flags.no_site and sys.dont_write_bytecode):
        raise RuntimeError('metadata child requires -I -S -B')
    sys.path[:0] = [str(HERE), str(E07), str(TRACE), str(SITE)]


def _check_control(deadline):
    from bounded_io import read_file
    if time.monotonic() >= deadline:
        raise RuntimeError('metadata child absolute 90-second deadline')
    if any(os.path.lexists(CONTROL / name) for name in ('STOP', 'STOP.json')):
        raise RuntimeError('metadata child STOP')
    control = json.loads(read_file(CONTROL / 'CONTROL.json', 1048576))
    if control.get('mode') != 'active' or not any(
            w.get('role') == 'experiments' and
            w.get('thread_id') == '01a162e0-7b20-7833-96d1-9d90d0579895'
            for w in control.get('workers', [])):
        raise RuntimeError('metadata child CONTROL/owner differs')


def run():
    bootstrap()
    from startup_env import child_environment, verify_environment, assert_metadata_only
    expected = child_environment(AGGREGATE)
    environment = verify_environment(expected, 'metadata.N.before_handoff')
    assert_metadata_only()
    descriptor = int(os.environ['ADAPTER_ATTEMPT_FD'])
    fifo = stat.S_ISFIFO(os.fstat(descriptor).st_mode)
    if not fifo or os.getpid() == os.getpgrp():
        raise RuntimeError('metadata child FIFO/owned-group identity')
    parent_pid = os.getppid()

    from attempts import WorkerSession
    from io_bounds import AggregateBudget

    deadline = time.monotonic() + 90
    check = lambda: _check_control(deadline)
    check()
    budget = AggregateBudget.from_environment()
    if budget is None or budget.root != AGGREGATE:
        raise RuntimeError('metadata child fixed aggregate absent')
    session = WorkerSession.from_handoff(budget=budget, check=check)
    if (session.claim['spec']['attempt_id'] != ATTEMPT
            or session.claim['spec']['mode'] != 'engineering'
            or session.claim['spec']['config'] != {'task': 'E10-startup-topology-metadata'}
            or session.claim['spec']['aggregate_root'] != str(AGGREGATE)
            or session.root != AGGREGATE / 'session'
            or os.getppid() != parent_pid or session.claim['reserved_by_pid'] != parent_pid
            or 'ADAPTER_ATTEMPT_FD' in os.environ):
        raise RuntimeError('metadata child consumed-handoff/spec identity differs')
    after_handoff = dict(expected)
    del after_handoff['ADAPTER_ATTEMPT_FD']
    verify_environment(after_handoff, 'metadata.N.after_handoff')
    state = session.status()
    if state['trials'] != [] or state['scientific_poison'] is not False or state['finished'] is not False:
        raise RuntimeError('metadata child unexpectedly allocated trial state')
    assert_metadata_only()
    check()
    session.finish(dict(success=True, kind='startup-topology-metadata', no_target_imports=True,
        environment=environment, import_paths=[str(HERE), str(E07), str(TRACE), str(SITE)],
        pid=os.getpid(), ppid=parent_pid, pgid=os.getpgrp(), sid=os.getsid(0),
        fifo_validated_before_handoff=fifo, inherited_descriptor=descriptor,
        handoff_environment_consumed=True, trial_inventory_empty=True,
        actual_counts=dict(trials=0, calls=0, snapshots=0, model_initializations=0,
                           training_epochs=0, unit_deletions=0, recovery_epochs=0),
        scientific_acceptance=False, validated_trial_roots=[], full_fit_covered=False,
        full_cohort=False))
    assert_metadata_only()
    check()


if __name__ == '__main__':
    run()
