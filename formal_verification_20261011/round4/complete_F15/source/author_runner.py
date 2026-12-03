"""Bounded author-only strict compile; preserves every attempt, with one Lean worker."""
import datetime, hashlib, json, os, signal, subprocess, sys, time
from pathlib import Path

W = Path(__file__).resolve().parents[1]
B = W.parents[1]
R = B.parent
read = lambda p: json.loads(p.read_text())
sha = lambda p: hashlib.sha256(p.read_bytes()).hexdigest()

def control():
    c = R / 'research/continuous_20261012'
    data = read(c / 'CONTROL.json')
    assert data['mode'] == 'active'
    assert not any((c / n).exists() for n in ['STOP', 'STOP.json'])
    assert any(w['role'] == 'formal' and w['task_id'] == 'R04-F15-DG4-AND-CORPUS01'
               for w in data['workers'])

tag = sys.argv[1]
assert tag.isalnum()
control()
d = W / 'source/author_runs' / tag
d.mkdir(parents=True, exist_ok=False)
source = B / 'lean/Project/CenteredRowGauge.lean'
(d / 'CenteredRowGauge.lean').write_bytes(source.read_bytes())
prior = sum(read(p)['elapsed_seconds'] for p in (W / 'source/author_runs').glob('*/RECEIPT.json'))
cap = min(60, 175 - prior)
assert cap >= 5, 'Keep author allocation finalization reserve; no new compile admitted'
policy = B / 'round4/replay_F08/env_recovery03/ENVIRONMENT_POLICY.json'
env = read(policy)['effective_environment'].copy()
env['LEAN_NUM_THREADS'] = '1'
lean = B / 'toolchain/lean-4.34.1-darwin_aarch64/bin/lean'
obj = d / 'CenteredRowGauge.olean'
cmd = [str(lean), '-DwarningAsError=true', '-DautoImplicit=false', '-o', str(obj),
       'Project/CenteredRowGauge.lean']
start = time.monotonic()
proc = None
code = None
reason = None
absent = None
try:
    with (d / 'stdout.log').open('xb') as out, (d / 'stderr.log').open('xb') as err:
        proc = subprocess.Popen(cmd, cwd=B / 'lean', env=env, stdout=out, stderr=err,
                                start_new_session=True)
        (d / 'RUNNING.json').write_text(json.dumps({'pid': proc.pid, 'argv': cmd,
                                                  'source_sha256': sha(source)}) + '\n')
        while proc.poll() is None:
            control()
            if time.monotonic() - start > cap - 2:
                reason = 'timeout'
                break
            if sum((d / n).stat().st_size for n in ['stdout.log', 'stderr.log']) > 1024 * 1024:
                reason = 'log_limit'
                break
            time.sleep(.05)
except BaseException as exc:
    reason = repr(exc)
finally:
    if proc is not None:
        if proc.poll() is None:
            try:
                os.killpg(proc.pid, signal.SIGKILL)
            except ProcessLookupError:
                pass
            except OSError as exc:
                reason = 'signal_unknown:' + repr(exc)
        try:
            code = proc.wait(timeout=1)
        except (OSError, subprocess.TimeoutExpired) as exc:
            reason = 'reap_unknown:' + repr(exc)
        try:
            ps = subprocess.run(['/bin/ps', '-axo', 'pgid='], capture_output=True,
                                text=True, timeout=1, env={'PATH': '/usr/bin:/bin', 'LC_ALL': 'C'})
            absent = ps.returncode == 0 and str(proc.pid) not in ps.stdout.split()
        except (OSError, subprocess.SubprocessError) as exc:
            reason = 'group_observation_unknown:' + repr(exc)
    elapsed = time.monotonic() - start
    receipt = {'task_id': 'R04-F15-DG4-AND-CORPUS01', 'tag': tag,
               'command': cmd, 'cwd': str(B / 'lean'), 'source_sha256': sha(source),
               'lean_sha256': sha(lean), 'environment_policy_sha256': sha(policy),
               'effective_environment': env, 'elapsed_seconds': elapsed, 'cap_seconds': cap,
               'returncode': code, 'reason': reason, 'process_reaped': code is not None,
               'group_absent': absent, 'success': code == 0 and reason is None and absent is True,
               'fresh_checker': False, 'dependency_build': False, 'Lean_workers': 1,
               'completed_at_utc': datetime.datetime.now(datetime.timezone.utc).isoformat()}
    if obj.exists():
        receipt['object_sha256'] = sha(obj)
        receipt['object_path'] = str(obj.relative_to(R))
    (d / 'RECEIPT.json').write_text(json.dumps(receipt, indent=2) + '\n')
    print(json.dumps({k: v for k, v in receipt.items() if k != 'effective_environment'}))
    for n in ['stdout.log', 'stderr.log']:
        if (d / n).exists():
            print((d / n).read_text()[-10000:])
raise SystemExit(0 if receipt['success'] else 1)
