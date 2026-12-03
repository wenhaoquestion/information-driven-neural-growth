"""Independent stdlib-only process-supervisor checks; never calls Lean."""
import hashlib
import importlib.util
import json
import os
from pathlib import Path
import sys
import time

sys.dont_write_bytecode = True
F = Path(__file__).resolve().parents[1]
R = F.parents[2]
SRC = F / "source/supervisor.py"
DEST = F / "review/SUPERVISOR_TESTS"
spec = importlib.util.spec_from_file_location("reviewed_f14_supervisor", SRC)
supervisor = importlib.util.module_from_spec(spec)
spec.loader.exec_module(supervisor)

def check_control():
    control = R / "research/continuous_20261012"
    assert json.loads((control / "CONTROL.json").read_text())["mode"] == "active"
    assert not any((control / name).exists() for name in ("STOP", "STOP.json"))

env = {"PATH": "/usr/bin:/bin", "LC_ALL": "C", "LEAN_NUM_THREADS": "2"}
results = []
started = time.monotonic()

def run(name, source, timeout=2, cap=8, control=check_control):
    check_control()
    before = time.monotonic()
    result = supervisor.execute(DEST / name, [sys.executable, "-c", source], str(DEST), env, control, cap, timeout)
    results.append({"name": name, "elapsed": time.monotonic() - before, "receipt": str((DEST / name / "RECEIPT.json").relative_to(F)), "checks_passed": False})
    return result

def passed():
    results[-1]["checks_passed"] = True

error = None
try:
    check_control()
    DEST.mkdir(exist_ok=False)
    r = run("normal", "import time; print('normal'); time.sleep(.1)")
    assert r["success"] and r["returncode"] == 0 and r["cleanup_known"]
    assert (DEST / "normal/stdout.log").read_text().strip() == "normal"
    passed()

    r = run("timeout", "import time; time.sleep(60)", timeout=.25)
    assert not r["success"] and r["termination"] == "timeout" and r["cleanup_known"]
    passed()

    r = run("leader_exit_descendant", "import os,time; pid=os.fork(); os._exit(0) if pid else time.sleep(60)")
    assert not r["success"] and r["cleanup_known"] and r["group_absent"]
    passed()

    real_wait4 = os.wait4
    wait_faults = [0]
    def transient_wait(pid, options):
        if wait_faults[0] == 0:
            wait_faults[0] += 1
            raise PermissionError(1, "injected wait4 permission denial")
        return real_wait4(pid, options)
    os.wait4 = transient_wait
    try:
        r = run("wait_permission", "import time; time.sleep(.15)")
        assert wait_faults[0] == 1 and r["process_reaped"] and r["cleanup_known"] and not r["success"]
        assert any("reap" in e and "PermissionError" in e for e in r["observation_errors"])
        passed()
    finally:
        os.wait4 = real_wait4

    real_snapshot = supervisor.snapshot
    snapshots = [0]
    def transient_group():
        snapshots[0] += 1
        if snapshots[0] == 2:
            raise PermissionError(1, "injected group observation denial")
        return real_snapshot()
    supervisor.snapshot = transient_group
    try:
        r = run("group_permission", "import time; time.sleep(.15)")
        assert snapshots[0] >= 2 and r["process_reaped"] and r["cleanup_known"] and not r["success"]
        assert any("group" in e and "PermissionError" in e for e in r["observation_errors"])
        passed()
    finally:
        supervisor.snapshot = real_snapshot

    real_kill, real_killpg = os.kill, os.killpg
    signal_calls = []
    def missing_wait(pid, options):
        raise ChildProcessError(10, "injected lost wait ownership")
    os.wait4 = missing_wait
    os.kill = lambda *args: signal_calls.append(["pid", *args])
    os.killpg = lambda *args: signal_calls.append(["pgid", *args])
    try:
        r = run("lost_wait_ownership", "import time; time.sleep(.1)", timeout=.3, cap=6)
        assert not signal_calls, signal_calls
        assert not r["success"] and not r["process_reaped"] and not r["cleanup_known"]
        passed()
    finally:
        os.wait4, os.kill, os.killpg = real_wait4, real_kill, real_killpg
        # The injected ECHILD was artificial: recover this test's real direct child status.
        pid = json.loads((DEST / "lost_wait_ownership/RECEIPT.json").read_text())["pid"]
        observed_pid, status, usage = real_wait4(pid, os.WNOHANG)
        assert observed_pid == pid, "Synthetic short child must already have exited"
        (DEST / "lost_wait_ownership/TEST_REAP.json").write_text(json.dumps({"pid": pid, "exitcode": os.waitstatus_to_exitcode(status), "simulation_only": True}) + "\n")

    r = run("output_limit", "import os; b=b'x'*65536; [os.write(1,b) for _ in range(160)]")
    assert not r["success"] and r["termination"] == "log_limit" and r["cleanup_known"]
    assert r["output_bytes"] <= 8 * 1024**2
    assert sum((DEST / "output_limit" / n).stat().st_size for n in ("stdout.log", "stderr.log")) <= 8 * 1024**2
    passed()

    control_calls = [0]
    def injected_stop():
        check_control()
        control_calls[0] += 1
        if control_calls[0] >= 3:
            raise RuntimeError("injected human STOP")
    r = run("stop", "import time; time.sleep(60)", control=injected_stop)
    assert not r["success"] and r["cleanup_known"] and "injected human STOP" in r["error"]
    passed()
except BaseException as exc:
    error = repr(exc)
    raise
finally:
    report = {"source_sha256": hashlib.sha256(SRC.read_bytes()).hexdigest(), "harness_sha256": hashlib.sha256(Path(__file__).read_bytes()).hexdigest(), "elapsed_seconds": time.monotonic() - started, "tests": results, "passed": error is None and len(results) == 8 and all(r["checks_passed"] for r in results), "error": error, "lean_executions": 0, "fresh_attempts": 0}
    (F / "review/SUPERVISOR_TEST_RESULTS.json").write_text(json.dumps(report, indent=2) + "\n")
    print(json.dumps(report, indent=2), flush=True)
