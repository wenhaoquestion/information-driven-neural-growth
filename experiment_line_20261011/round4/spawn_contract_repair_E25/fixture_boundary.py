"""E25 exact spawn/guard boundary in fake stdlib context; no production activation."""
import ast
import hashlib
import json
import os
from pathlib import Path
import stat
import subprocess
import sys
import threading
import time
from types import SimpleNamespace

HERE = Path(__file__).resolve().parent
MODE = sys.argv[1]
assert MODE in ("baseline", "patched")
PLAN = json.loads((HERE / "FIXTURE_PLAN.json").read_text())
assert sys.executable == PLAN["runtime"]["path"]
assert list(sys.version_info[:3]) == PLAN["runtime"]["version"]
assert sys.flags.isolated and sys.flags.no_site and sys.flags.dont_write_bytecode
assert dict(os.environ) == PLAN["base_environment"]
START = time.monotonic()
def read_bound(pin):
    p = Path(pin["path"])
    assert not p.is_symlink() and p.stat().st_size == pin["bytes"] <= 131072
    raw = p.read_bytes()
    assert hashlib.sha256(raw).hexdigest() == pin["sha256"]
    return raw.decode()
sources = PLAN["cases"][MODE]["sources"]
texts = {name: read_bound(pin) for name, pin in sources.items()}
trees = {name: ast.parse(text, filename=sources[name]["path"]) for name, text in texts.items()}
fake = HERE / "fixtures" / MODE
fake.mkdir(mode=0o700)
aggregate = fake / "attempt"
aggregate.mkdir(mode=0o700)
session = aggregate / "session"
session.mkdir(mode=0o700)
(session / "trials").mkdir(mode=0o700)
assert not any(q.is_symlink() for q in (fake, aggregate, session))
environment = dict(PLAN["base_environment"], E08_OWNED_PGID=str(os.getpgrp()),
                   ADAPTER_AGGREGATE_ROOT=str(aggregate))
os.environ.clear()
os.environ.update(environment)
command = [sys.executable, "-I", "-S", "-B", str(HERE / "literal_child.py"), str(session)]
assert command == PLAN["cases"][MODE]["child_argv"]
read_bound(PLAN["literal_child"])
writes = []
audit_events = []
hooks = []
codec_counts = {}
def codec_take(name):
    codec_counts[name] = codec_counts.get(name, 0) + 1
    assert codec_counts[name] <= 4
def fake_write(path, value, budget):
    assert path == session / "start.json" and not writes
    raw = json.dumps(value, sort_keys=True, separators=(",", ":"), ensure_ascii=False, allow_nan=False).encode()
    assert len(raw) <= 4096
    writes.append({"path": str(path), "value": value, "bytes": len(raw), "storage": "in_memory_fake_only"})
    return hashlib.sha256(raw).hexdigest()
namespace = {"__builtins__": __builtins__, "os": os, "sys": sys, "Path": Path,
             "stat": stat, "subprocess": subprocess, "json": json, "hashlib": hashlib,
             "threading": threading, "AGGREGATE_BYTES": 1048576,
             "_local": threading.local(), "_tree": None, "_SCHEMA": "E25-fake-spawn-fixture-v1",
             "codec_bounds": SimpleNamespace(take=codec_take),
             "secrets": SimpleNamespace(token_hex=lambda n: "a" * (2*n)),
             "_write": fake_write}
selected = []
for node in trees["attempts.py"].body:
    if isinstance(node, ast.ClassDef) and node.name in {"AttemptError", "AttemptBlocked", "AttemptUnresolved"}:
        selected.append(node)
    elif isinstance(node, ast.FunctionDef) and node.name in {"_json", "_hash", "_close"}:
        selected.append(node)
    elif isinstance(node, ast.ClassDef) and node.name == "Supervisor":
        selected.append(ast.ClassDef(name=node.name, bases=[], keywords=[],
            body=[n for n in node.body if isinstance(n, ast.FunctionDef) and n.name in {"spawn", "_spawn_once", "_hook", "process"}],
            decorator_list=[]))
exec(compile(ast.fix_missing_locations(ast.Module(body=selected, type_ignores=[])),
             sources["attempts.py"]["path"], "exec"), namespace)
selected = [n for n in trees["bounded_io.py"].body if
            isinstance(n, (ast.FunctionDef, ast.ClassDef)) and n.name in
            {"BoundsError", "nofollow", "BoundedTree", "configure_worker"}]
exec(compile(ast.fix_missing_locations(ast.Module(body=selected, type_ignores=[])),
             sources["bounded_io.py"]["path"], "exec"), namespace)
tree = namespace["BoundedTree"].__new__(namespace["BoundedTree"])
tree.root, tree.legacy = fake, {"attempt": 1048576}
sup = namespace["Supervisor"].__new__(namespace["Supervisor"])
sup.root, sup.spec = session, {"command": command, "resource_limits": {"threads": 1}}
sup.claim, sup.claim_sha256 = {"spec_sha256": "c"*64}, "b"*64
sup._pid, sup._mock, sup._fault, sup._budget = os.getpid(), False, None, object()
sup._proc, sup._spawn_attempted, sup._start_failed = None, False, False
sup._start, sup._start_sha = None, None
def fake_live():
    assert os.getpid() == sup._pid and session.is_dir() and not session.is_symlink()
    hooks.append("fake_live_not_production_authority")
sup._live, sup._process_factory = fake_live, subprocess.Popen
def record_audit(event, args):
    if event == "subprocess.Popen":
        executable, argv, cwd, env = args
        assert len(audit_events) < 1
        audit_events.append({"executable": executable, "argv": list(argv), "cwd": cwd,
                             "environment": dict(env), "fd_is_fifo": stat.S_ISFIFO(os.fstat(int(env["ADAPTER_ATTEMPT_FD"])).st_mode)})
sys.addaudithook(record_audit)
# Exact original caller AST statements only; main()/load_admission() are never executed.
main = next(n for n in trees["real_driver.py"].body if isinstance(n, ast.FunctionDef) and n.name == "main")
caller_context = dict(namespace, tree=tree, aggregate=aggregate, environment=environment,
                      command=command, supervisor=sup)
setup = [n for n in main.body if
         (isinstance(n, ast.Assign) and any(isinstance(t, ast.Name) and t.id == "numeric_cwd" for t in n.targets)) or
         (isinstance(n, ast.Expr) and isinstance(n.value, ast.Call) and isinstance(n.value.func, ast.Name) and n.value.func.id == "configure_worker")]
spawn = [n for n in main.body if isinstance(n, ast.Assign) and
         any(isinstance(t, ast.Name) and t.id == "process" for t in n.targets)]
assert len(setup) == (1 if MODE == "baseline" else 2) and len(spawn) == 1
exec(compile(ast.fix_missing_locations(ast.Module(body=setup, type_ignores=[])),
             sources["real_driver.py"]["path"], "exec"), caller_context)
outcome = {"schema": "E25-nonlearning-boundary-result-v1", "case": MODE,
           "source_pins": sources, "production_authority_executed": False,
           "raw_model_numpy_rng_accesses": 0, "physical_child_attempts": 0,
           "cleanup": {"signals": [], "direct_child_reaped": False, "global_clearance_claim": False}}
failure = None
try:
    exec(compile(ast.fix_missing_locations(ast.Module(body=spawn, type_ignores=[])),
                 sources["real_driver.py"]["path"], "exec"), caller_context)
    assert MODE == "patched", "baseline unexpectedly allowed numeric-boundary child"
    proc = sup.process
    outcome["physical_child_attempts"] = 1
    stdout, _ = proc.communicate(timeout=2)
    assert len(stdout) <= 8192 and proc.returncode == 0
    outcome["child_stdout_exact"] = stdout.decode()
    child = json.loads(stdout)
    assert child["marker"] == "E25 harmless literal child" and child["cwd"] == str(session)
    assert child["pgid"] == os.getpgrp() and child["parent_pid"] == os.getpid()
    assert child["handoff_root"] == str(session) and child["nonce"] == "a"*64
    assert child["fd_is_fifo"] and child["handoff_eof"] and child["isolated"] and child["no_site"]
    outcome["cleanup"]["direct_child_reaped"] = True
except namespace["BoundsError"] as exc:
    if MODE != "baseline" or str(exc) != "child argv/cwd mismatch":
        failure = type(exc).__name__ + ": " + str(exc)
    else:
        assert sup.process is None and sup._start_failed and len(audit_events) == 1
        assert audit_events[0]["cwd"] is None
        outcome["expected_baseline_rejection"] = str(exc)
except BaseException as exc:
    failure = type(exc).__name__ + ": " + str(exc)
finally:
    proc = sup.process
    if proc is not None and proc.poll() is None:
        outcome["cleanup"]["signals"].append("TERM_owned_direct_child")
        proc.terminate()
        try: proc.wait(timeout=0.25)
        except subprocess.TimeoutExpired:
            outcome["cleanup"]["signals"].append("KILL_owned_direct_child")
            proc.kill()
            try: proc.wait(timeout=0.25)
            except subprocess.TimeoutExpired: failure = (failure or "") + "; direct child unreaped"
    if proc is not None:
        outcome["cleanup"]["direct_child_reaped"] = proc.poll() is not None
        if proc.stdout is not None: proc.stdout.close()
outcome["audit_events"], outcome["fake_start_writes"] = audit_events, writes
outcome["fake_liveness_calls"], outcome["codec_counts"] = hooks, codec_counts
try:
    if MODE == "patched": sup.spawn(command, cwd=str(session))
    else: sup.spawn(command)
    failure = (failure or "") + "; second spawn was not rejected"
except namespace["AttemptBlocked"] as exc:
    assert str(exc) == "single child start already used"
    outcome["second_fake_spawn_rejected"] = str(exc)
outcome["exception"] = failure
outcome["passed"] = failure is None
outcome["elapsed_seconds"] = time.monotonic() - START
assert outcome["elapsed_seconds"] < 7
encoded = json.dumps(outcome, sort_keys=True, separators=(",", ":"), ensure_ascii=False, allow_nan=False)
assert len(encoded.encode()) <= 16384
print(encoded, flush=True)
raise SystemExit(0 if outcome["passed"] else 1)
