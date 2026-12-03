"""FAIR01 HB03 shared local command leases; not an execution admission.

All roles use this same lock root. Static commands acquire one of two slots.
Target phases acquire both before launch. No automatic stale-lock recovery.
"""
import argparse
import datetime
import json
import os
from pathlib import Path
import signal
import subprocess
import time

ROOT = Path('/private/tmp/fair01-hb03-project-command-leases')
PROJECT = Path(__file__).resolve().parents[3]


def gate():
    base = PROJECT / 'research/continuous_20261012'
    if (base/'STOP.json').exists() or json.loads((base/'CONTROL.json').read_text())['mode'] != 'active':
        raise RuntimeError('human STOP / inactive control')


def main():
    ap = argparse.ArgumentParser(description=__doc__)
    ap.add_argument('--role', required=True, choices=['theory', 'experiments', 'formal'])
    ap.add_argument('--phase', required=True, choices=['static', 'target'])
    ap.add_argument('--timeout', type=float, default=30)
    ap.add_argument('--ledger', type=Path, required=True)
    ap.add_argument('command', nargs=argparse.REMAINDER)
    a = ap.parse_args()
    if a.command[:1] == ['--']: a.command = a.command[1:]
    if not a.command: raise ValueError('command required')
    if a.phase == 'target' and a.role != 'experiments': raise ValueError('target owned by experiments')
    gate(); ROOT.mkdir(exist_ok=True)
    held = []; began = time.monotonic(); proc = None; outcome = 'not_started'
    token = str(os.getpid()) + '-' + str(time.time_ns())
    record = {'token': token, 'role': a.role, 'phase': a.phase,
              'pid': os.getpid(), 'started_at_utc': datetime.datetime.now(datetime.timezone.utc).isoformat()}
    try:
        slots = range(2)
        for slot in slots:
            lock = ROOT / ('slot' + str(slot))
            try: lock.mkdir()
            except FileExistsError:
                if a.phase == 'target': raise RuntimeError('target needs both slots; busy, no launch')
                continue
            (lock/'holder.json').write_text(json.dumps(record))
            held.append(lock)
            if a.phase == 'static': break
        if len(held) != (2 if a.phase == 'target' else 1): raise RuntimeError('no lease capacity; no command started')
        gate()
        # Project target cannot overlap any cooperating static command; target
        # code must independently enforce its reviewed deadline/STOP/cleanup.
        env = os.environ.copy()
        if a.phase == 'static':
            for key in ['OMP_NUM_THREADS','OPENBLAS_NUM_THREADS','MKL_NUM_THREADS','VECLIB_MAXIMUM_THREADS','NUMEXPR_NUM_THREADS']:
                env[key] = '1'
        proc = subprocess.Popen(a.command, cwd=PROJECT, env=env, start_new_session=True)
        try:
            rc = proc.wait(timeout=a.timeout); outcome = 'exit_' + str(rc)
        except subprocess.TimeoutExpired:
            os.killpg(proc.pid, signal.SIGTERM)
            try: proc.wait(timeout=2)
            except subprocess.TimeoutExpired: os.killpg(proc.pid, signal.SIGKILL); proc.wait()
            outcome = 'timeout'; rc = 124
        return rc
    finally:
        record.update(elapsed_seconds=time.monotonic()-began, outcome=outcome,
                      acquired_slots=[x.name for x in held], child_started=proc is not None)
        a.ledger.parent.mkdir(parents=True, exist_ok=True)
        with a.ledger.open('a') as out: out.write(json.dumps(record)+'\n')
        for lock in reversed(held):
            saved=json.loads((lock/'holder.json').read_text())
            if saved['token'] != token: raise RuntimeError('lease ownership changed; preserve lock')
            (lock/'holder.json').unlink();lock.rmdir()


if __name__ == '__main__': raise SystemExit(main())
