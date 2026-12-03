"""One E15 original candidate attempt; supervisor only, no numerical imports."""
from pathlib import Path
import hashlib
import json
import os
import selectors
import time

BASE = Path(__file__).resolve().parent
SLOT = 'FAIR01/main/20114300/candidate/attempt01'

def main(output_root, admission_path, admission_sha256):
    poll_budgets={}
    from runtime_contract import load_admission, control, read, parse, need, canonical, command as resolved_command, poll_step, poll_snapshot
    from startup_env import base_environment, verify_environment
    from verified_imports import install
    a = load_admission(admission_path, admission_sha256)
    install(a['source_files'])
    expected = dict(base_environment(), E08_OWNED_PGID=str(os.getpgrp()))
    startup = verify_environment(expected, 'E15.W.before_numeric_supervisor')
    root = Path(output_root)
    need(root == Path(a['paths']['output_root']) and os.getpid() != os.getpgrp(), 'worker root/group differs')
    timing = parse(read(Path(a['paths']['outer_root'])/'RUNTIME_CLAIM.json',65536))
    need(timing['admission_sha256'] == admission_sha256 and timing['slot'] == SLOT, 'outside timing identity')
    deadline = timing['work_deadline_ns']
    def check():
        control()
        need(time.monotonic_ns() < deadline, 'E15 work deadline reached')
    check()
    from bounded_io import BoundedTree, configure_worker
    from resource_limits import WORKER_BYTES, AGGREGATE_BYTES, MAX_FILES, MAX_DIRECTORIES
    from io_bounds import AggregateBudget
    from attempts import Supervisor
    need(a['resources']['worker_bytes'] == WORKER_BYTES, 'worker partition differs from exact sources')
    tree = BoundedTree(root, limit=WORKER_BYTES, closure_reserve=1048576,
        legacy_reservations={'attempt':AGGREGATE_BYTES}, allow_existing=False,
        max_files=MAX_FILES, max_dirs=MAX_DIRECTORIES)
    aggregate = root/'attempt'
    environment = dict(expected, ADAPTER_AGGREGATE_ROOT=str(aggregate))
    command = resolved_command(a,'numeric',admission_path,admission_sha256,'')
    numeric_cwd = str(aggregate/'session')
    configure_worker(tree, allowed_subprocess=dict(argv=command,cwd=numeric_cwd,environment=environment))
    os.environ['ADAPTER_AGGREGATE_ROOT'] = str(aggregate)
    verify_environment(environment, 'E15.W.before_numeric_spawn')
    budget = AggregateBudget(aggregate)
    spec_pin = a['runtime_admission']['spec']
    sources = a['effective_sources']
    spec = dict(attempt_id=SLOT, mode='scientific', sources=sources,
        config=dict(task=a['task'],scope='incomplete_real_development_cohort',arm='candidate',seed=20114300),
        plan_path=spec_pin['path'],plan_sha256=spec_pin['sha256'],
        resource_limits=dict(seconds=a['resources']['work_seconds'],aggregate_bytes=AGGREGATE_BYTES,threads=1),
        resource_receipt_path=str(aggregate/'RESOURCE_CLOSURE.json'),output_root=str(aggregate/'outputs'),
        command=command, validator=dict(path=str(BASE/'real_audit.py'),entrypoint='run',sha256=sources[str(BASE/'real_audit.py')]),
        source_freeze_path=spec_pin['path'],source_freeze_sha256=spec_pin['sha256'],aggregate_root=str(aggregate),
        runtime_admission_path=str(admission_path),runtime_admission_sha256=admission_sha256)
    supervisor = Supervisor.reserve(aggregate/'session',spec,budget,check=check)
    process = supervisor.spawn(command, cwd=numeric_cwd)
    began = time.monotonic_ns(); selector = selectors.DefaultSelector(); console = 0
    failure = None
    try:
        os.set_blocking(process.stdout.fileno(),False)
        selector.register(process.stdout,selectors.EVENT_READ)
        while selector.get_map():
            poll_step(poll_budgets,'work',262144)
            check()
            for key,_ in selector.select(.05):
                try: raw = os.read(key.fileobj.fileno(),4096)
                except BlockingIOError: continue
                if not raw: selector.unregister(key.fileobj); continue
                console += len(raw)
                need(console <= a['resources']['console_bytes'], 'numeric console cap')
                tree.append_bytes('NUMERIC_CONSOLE.log',raw)
        process.wait(timeout=max(.001,(deadline-time.monotonic_ns())/1e9))
    except BaseException as exc:
        failure = exc
        if process.poll() is None:
            process.terminate()
            try: process.wait(timeout=a['resources']['term_grace_seconds'])
            except Exception: process.kill();process.wait(timeout=a['resources']['term_grace_seconds'])
    finally:
        selector.close()
        if process.stdout is not None:process.stdout.close()
    observed = supervisor.observe_exit()
    if failure is not None: raise failure
    need(observed['exit_code']==0 and observed['reaped'] is True,'numeric worker failed/unresolved')
    context = supervisor._context()
    report = context['child_report']; result = report['result']
    need(len(report['trials'])==1 and report['trials'][0]['fixture'] is False and
         report['trials'][0]['poisoned'] is False and result.get('success') is True and
         result.get('slot')==SLOT and result.get('scientific_acceptance') is False,
         'real worker result/trial identity')
    need(result['kind']=='E15-real-candidate-fit-worker' and result['seed']==20114300 and
         Path(result['trial_root']).is_relative_to(aggregate) and
         report['trials'][0]['root']==result['journal_root'], 'real worker root/result differs')
    result.update(poll_events=poll_snapshot(poll_budgets),numeric_exit=observed, numeric_exit_sha256=context['process_receipt_sha256'],
        child_report_sha256=context['child_report_sha256'],startup_environment=startup,
        numeric_supervision_seconds=(time.monotonic_ns()-began)/1e9,
        attempt_spec_sha256=hashlib.sha256(canonical(spec)).hexdigest())
    check()
    tree.write_bytes('WORKER_RESULT.json',canonical(result))
    return result
