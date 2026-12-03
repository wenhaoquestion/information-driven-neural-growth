"""Serial supervisor for the frozen R31 reference checks. No science runs at import."""
import fcntl
import hashlib
import json
import os
from pathlib import Path
import resource
import signal
import sys
import time


ROUND = Path(__file__).resolve().parent
PIVOT = ROUND.parents[1]
CONTROL = PIVOT.parent / "continuous_20261012"
MIB = 1 << 20
SECOND = 1_000_000_000
LIMIT = 128 * MIB
PARENT_LIMIT = (32 if sys.platform == "linux" else 28) * MIB
WORKER_LIMIT = 96 * MIB
FILE_LIMIT = MIB
COMMANDS = {"planner.py", "controls.py", "verify.py"}
REQUIRED = COMMANDS | {
    "shared.py", "emitter.py", "run_batch.py", "resource_worker.py", "A.json", "B.json", "C.json",
    "QUESTION.md", "OPERATION_PROTOCOL.md", "QUALITY_ADDENDUM.md", "DISPATCH.json",
}
if sys.platform == "darwin":
    REQUIRED |= {"resource_pool", "resource_pool.c"}
clock = time.monotonic_ns


class Guard(Exception):
    pass


def check(condition, reason):
    if not condition:
        raise Guard(reason)


def under(base, relative):
    p = Path(relative)
    check(relative and not p.is_absolute() and ".." not in p.parts and p.parts,
          "expected a nonempty relative path")
    target = (base / p).resolve()
    check(base in target.parents and target == base / p, "path escapes or uses a symlink")
    return target


class Stop:
    control_stamp = None

    def check(self):
        check(not os.path.lexists(CONTROL / "STOP.json"), "STOP.json is present")
        path = CONTROL / "CONTROL.json"
        st = path.stat()
        stamp = (st.st_ino, st.st_mtime_ns, st.st_size)
        if self.control_stamp != stamp:
            state = json.loads(path.read_bytes())
            check(state["research_paused"] is False and state["pause_request"]["active"] is False,
                  "project pause is active")
            self.control_stamp = stamp


def read_small(path, limit=MIB):
    check(path.stat().st_size <= limit, "file too large for supervisor: " + str(path))
    return json.loads(path.read_bytes())


def check_file(p, record):
    check(p.is_file() and p.stat().st_size == record["bytes"], "frozen length mismatch: " + str(p))
    with p.open("rb") as stream:
        h = hashlib.sha256()
        for part in iter(lambda: stream.read(65536), b""):
            h.update(part)
    check(h.hexdigest() == record["sha256"], "frozen digest mismatch: " + str(p))


def bind(freeze):
    paths = set()
    for f in freeze["files"]:
        p = under(ROUND, f["path"])
        check(f["path"] not in paths and p.is_file(), "duplicate/missing frozen file: " + str(p))
        check_file(p, f)
        paths.add(f["path"])
    check(REQUIRED <= paths, "missing frozen executables or specifications: " + str(REQUIRED - paths))
    roles = []
    for f in freeze["external_files"]:
        role = f["role"]
        p = Path(f["path"])
        check(role in {"python", "budget"} and p.is_absolute(), "invalid external file binding")
        if role == "python":
            check(p.resolve(strict=True) == Path(sys.executable).resolve(strict=True),
                  "frozen Python differs from running supervisor")
        check_file(p, f)
        roles.append(role)
    check(roles.count("python") == 1 and "budget" in roles, "missing runtime or budget evidence")
    return paths


def linux_parent_gate():
    # The enforcing soft limit is 32 MiB. A fixed inherited hard ceiling of at
    # most 96 MiB allows only the worker branch to raise its own soft limit.
    soft, hard = resource.getrlimit(resource.RLIMIT_AS)
    finite = [n for n in (soft, hard) if n != resource.RLIM_INFINITY]
    ceiling = min(WORKER_LIMIT, *finite) if finite else WORKER_LIMIT
    soft_cap = min(PARENT_LIMIT, ceiling)
    resource.setrlimit(resource.RLIMIT_AS, (soft_cap, ceiling))
    check(resource.getrlimit(resource.RLIMIT_AS) == (soft_cap, ceiling), "Linux parent AS gate failed")
    with open("/proc/self/status", encoding="ascii") as status:
        vm = next(line.split() for line in status if line.startswith("VmSize:"))
    check(vm[2] == "kB" and int(vm[1]) * 1024 <= soft_cap, "preexisting parent VmSize exceeds cap")
    return {"parent_soft_as_bytes": soft_cap, "inherited_hard_as_bytes": ceiling,
            "parent_initial_vm_bytes": int(vm[1]) * 1024}


def darwin_parent_gate():
    import ctypes

    lib = ctypes.CDLL(None)
    port = ctypes.c_uint.in_dll(lib, "mach_task_self_").value
    previous = ctypes.c_int()
    set_limit = lib.task_set_phys_footprint_limit
    set_limit.argtypes = [ctypes.c_uint, ctypes.c_int, ctypes.POINTER(ctypes.c_int)]
    code = set_limit(port, PARENT_LIMIT // MIB, ctypes.byref(previous))
    check(code == 0, f"Darwin parent footprint gate refused: kern_return={code}")
    return {"parent_footprint_bytes": PARENT_LIMIT, "worker": "darwin_native_pool"}


def usage_bytes(usage):
    return usage.ru_maxrss if sys.platform == "darwin" else 1024 * usage.ru_maxrss


def parent_rss():
    rss = usage_bytes(resource.getrusage(resource.RUSAGE_SELF))
    check(rss <= PARENT_LIMIT, "parent ru_maxrss exceeds platform allowance")
    return rss


def retained():
    total = 0
    def fail(exc):
        raise exc
    for root, dirs, files in os.walk(ROUND, onerror=fail, followlinks=False):
        for name in files:
            st = os.lstat(os.path.join(root, name))
            total += st.st_size
        for name in dirs:
            p = os.path.join(root, name)
            if os.path.islink(p):
                total += os.lstat(p).st_size
    return total


def write_new(path, obj):
    # A crash before the receipt link is published leaves the entire reservation charged.
    tmp = path.with_name(path.name + ".partial")
    with tmp.open("x", encoding="utf-8") as fp:
        json.dump(obj, fp, ensure_ascii=False, sort_keys=True, indent=2)
        fp.write("\n")
        fp.flush()
        os.fsync(fp.fileno())
    os.link(tmp, path)
    tmp.unlink()


def remaining_ns(freeze):
    value = freeze["project_remaining_seconds_before_r31"]
    check(type(value) in (float, int) and 0 < value <= 300, "invalid original project remainder")
    return int(value * SECOND)


def batch_charge(elapsed, allowance):
    # Keep the full known wall time if teardown or host scheduling overran the
    # allowance. Within budget, allow up to the next second for bookkeeping.
    if elapsed > allowance:
        return elapsed
    return min(allowance, (elapsed // SECOND + 1) * SECOND)


def prior_charge(receipt, reserved):
    elapsed = receipt["elapsed_ns"]
    charged = receipt["charged_ns"]
    check(type(elapsed) is int and elapsed >= 0 and type(charged) is int,
          "invalid previous batch timing")
    check(not receipt.get("wall_limit_breached", False) and elapsed <= reserved,
          "previous batch exceeded its hard wall limit; no further attempt is allowed")
    check(elapsed <= charged <= reserved, "invalid or undercharged previous receipt")
    return charged


def reserve(runs, project_ns):
    runs.mkdir(exist_ok=True)
    previous = sorted(runs.iterdir())
    check(len(previous) < 3, "three batches already reserved")
    used = 0
    for number, directory in enumerate(previous, 1):
        check(directory.name == f"attempt{number:03d}" and directory.is_dir()
              and not directory.is_symlink(), "invalid previous attempt directory")
        reservation = directory / "reservation.json"
        reserved = 30 * SECOND
        if reservation.exists():
            record = read_small(reservation)
            reserved = record["reserved_ns"]
            check(type(reserved) is int and 0 < reserved <= 30 * SECOND, "invalid prior reservation")
            project_ns = min(project_ns, record["project_remaining_ns_before_r31"])
        receipt = directory / "receipt.json"
        if receipt.exists():
            used += prior_charge(read_small(receipt), reserved)
        else:
            used += reserved
    reserved = min(30 * SECOND, min(90 * SECOND, project_ns) - used)
    check(reserved >= 3 * SECOND, "insufficient remaining batch budget")
    return runs / f"attempt{len(previous) + 1:03d}", used, reserved, project_ns


def command_plan(freeze, run, paths):
    plan = []
    streams = set()
    reserved = {"receipt.json", "reservation.json", "receipt.json.partial", "reservation.json.partial"}
    for item in freeze["commands"]:
        name = item["name"]
        check(isinstance(name, str) and name and all(c.isalnum() or c in "._-" for c in name),
              "invalid command name")
        raw = item["argv"]
        check(type(raw) is list and raw and raw[0] in COMMANDS, "unrecognized command")
        args = [raw[0]]
        for token in raw[1:]:
            if token.startswith("{round}/"):
                relative = token[len("{round}/"):]
                check(relative in paths, "unbound round input: " + relative)
                args.append(str(under(ROUND, relative)))
            elif token.startswith("{run}/"):
                rel = token[len("{run}/"):]
                check(rel.split("/")[0] not in reserved, "argument collides with accounting")
                args.append(str(under(run, rel)))
            else:
                check(token in {"compare", "c-log", "faults"}, "unbound command argument")
                args.append(token)
        # Restrict all science input reads and every output to the frozen command shape.
        if raw[0] == "controls.py":
            check(len(raw) >= 2 and raw[1] in {"compare", "c-log", "faults"}, "bad control")
            mode, source_at = raw[1], 2
            length = 4 if mode == "c-log" else 5
        else:
            source_at, length = 1, 3
        check(len(raw) == length and raw[source_at].startswith("{round}/")
              and all(t.startswith("{run}/") for t in raw[source_at + 1:]), "bad command shape")
        out = under(run, item["stdout"])
        err = under(run, item.get("stderr", name + ".stderr"))
        for p in (out, err):
            check(p not in streams and p.relative_to(run).parts[0] not in reserved,
                  "colliding output stream")
            streams.add(p)
        expected = item["expected_exit"]
        needle = item.get("stderr_contains")
        check(type(expected) is int and 0 <= expected <= 255, "bad expected exit")
        check(needle is None or type(needle) is str, "bad expected diagnostic")
        plan.append((name, args, out, err, expected, needle))
    check(len(plan) == 13, "exactly thirteen frozen checks are required")
    validate_coverage(plan, streams)
    return plan


def validate_coverage(plan, streams):
    # The manifest chooses paths and a topological order. The only admitted
    # calls are one producer, clean replay and comparison for each fixture,
    # plus creation and separate replay of the three single-field C faults.
    inputs = {str(ROUND / (key + ".json")): key for key in "ABC"}
    produced = {}
    seen = set()

    def produce(path, label):
        check(path not in produced and Path(path) not in streams, "artifact path is reused: " + path)
        produced[path] = label

    for _, cmd, out, _, expected, needle in plan:
        controls = cmd[0] == "controls.py"
        mode = cmd[1] if controls else cmd[0]
        source = cmd[2] if controls else cmd[1]
        key = inputs.get(source)
        check(key is not None, "command must use the frozen A, B or C path")
        tail = cmd[3:] if controls else cmd[2:]
        required_exit = 0
        if mode in {"planner.py", "c-log"}:
            check((mode == "c-log") == (key == "C"), "wrong producer for fixture")
            produce(tail[0], (key, "certificate"))
            step = "produce"
        elif mode == "verify.py":
            origin = produced.get(tail[0])
            check(origin and origin[0] == key, "verifier must read this fixture's produced certificate")
            step = origin[1]
            if step == "certificate":
                produced[str(out)] = (key, "clean_report")
            else:
                fields = {"token": "token", "clock": "den", "return": "charge"}
                check(key == "C" and step in fields and needle and fields[step] in needle,
                      "fault verification must bind its own field diagnostic")
                required_exit = 1
        elif mode == "compare":
            check([produced.get(p) for p in tail] == [(key, "certificate"), (key, "clean_report")],
                  "unrestricted comparison needs the clean certificate and its verified report")
            step = "compare"
        else:
            check(mode == "faults" and key == "C" and produced.get(tail[0]) == ("C", "certificate")
                  and ("C", "certificate") in seen, "only an accepted C certificate may be corrupted")
            for fault in ("token", "clock", "return"):
                produce(str(Path(tail[1]) / (fault + ".json")), (key, fault))
            step = "faults"
        observation = (key, step)
        check(expected == required_exit and observation not in seen, "duplicate or wrong expected status")
        seen.add(observation)
    required = {(key, step) for key in "ABC" for step in ("produce", "certificate", "compare")}
    required.update(("C", step) for step in ("faults", "token", "clock", "return"))
    check(seen == required, "incomplete frozen control coverage")


def environment():
    env = dict(os.environ)
    env.update(PYTHONMALLOC="malloc", PYTHONDONTWRITEBYTECODE="1", PYTHONNOUSERSITE="1")
    for k in ("OMP_NUM_THREADS", "OPENBLAS_NUM_THREADS", "MKL_NUM_THREADS",
              "VECLIB_MAXIMUM_THREADS", "NUMEXPR_NUM_THREADS", "BLIS_NUM_THREADS"):
        env[k] = "1"
    return env


def spawn(cmd, run, out, err, lock, deadline):
    pid = os.fork()
    if pid:
        return pid
    try:
        signal.signal(signal.SIGALRM, signal.SIG_DFL)
        signal.signal(signal.SIGINT, signal.SIG_DFL)
        signal.signal(signal.SIGTERM, signal.SIG_DFL)
        left = deadline - clock()
        if left <= 0:
            os._exit(124)
        signal.setitimer(signal.ITIMER_REAL, left / SECOND)
        os.set_inheritable(lock.fileno(), True)
        os.dup2(out.fileno(), 1)
        os.dup2(err.fileno(), 2)
        with open(os.devnull, "rb") as null:
            os.dup2(null.fileno(), 0)
        os.chdir(run)
        resource.setrlimit(resource.RLIMIT_FSIZE, (FILE_LIMIT, FILE_LIMIT))
        cpu = max(1, (left + SECOND - 1) // SECOND)
        resource.setrlimit(resource.RLIMIT_CPU, (cpu, cpu))
        worker = str(ROUND / "resource_worker.py")
        if sys.platform == "linux":
            _, ceiling = resource.getrlimit(resource.RLIMIT_AS)
            check(0 < ceiling <= WORKER_LIMIT, "Linux worker lacks inherited AS ceiling")
            resource.setrlimit(resource.RLIMIT_AS, (ceiling, ceiling))
            launcher = sys.executable
            argv = [launcher, "-I", "-S", "-B", worker, *cmd]
        else:
            check(sys.platform == "darwin", "unsupported worker platform")
            launcher = str(ROUND / "resource_pool")
            argv = [launcher, sys.executable, worker, *cmd]
        os.execve(launcher, argv, environment())
    except BaseException as exc:
        os.write(2, ("launcher: " + str(exc) + "\n").encode())
        os._exit(126)


def observe(pid, stop, deadline):
    # Poll the single child directly to obtain its own wait4 high-water mark.
    issue = None
    try:
        while True:
            got, status, usage = os.wait4(pid, os.WNOHANG)
            if got:
                return status, usage, issue
            stop.check()
            parent_rss()
            check(clock() < deadline, "batch deadline")
            time.sleep(0.004)
    except BaseException as exc:
        issue = type(exc).__name__ + ": " + str(exc)
        try:
            os.kill(pid, signal.SIGKILL)
        except ProcessLookupError:
            pass
        _, status, usage = os.wait4(pid, 0)
        return status, usage, issue


def run_one(entry, run, lock, stop, deadline):
    name, cmd, out, err, expected, needle = entry
    stop.check()
    check(clock() < deadline, "batch deadline")
    parent_rss()
    # The fixed APIs write at most three certificate files plus two redirected streams.
    check(retained() + 8 * FILE_LIMIT + MIB <= LIMIT, "insufficient R31 artifact headroom")
    out.parent.mkdir(parents=True, exist_ok=True)
    err.parent.mkdir(parents=True, exist_ok=True)
    begin = clock()
    with out.open("xb") as stdout, err.open("xb") as stderr:
        pid = spawn(cmd, run, stdout, stderr, lock, deadline)
        status, usage, issue = observe(pid, stop, deadline)
    elapsed = clock() - begin
    code = os.waitstatus_to_exitcode(status) if hasattr(os, "waitstatus_to_exitcode") else (
        os.WEXITSTATUS(status) if os.WIFEXITED(status) else -os.WTERMSIG(status))
    child = usage_bytes(usage)
    parent = usage_bytes(resource.getrusage(resource.RUSAGE_SELF))
    found = True
    if needle is not None:
        with err.open("rb") as stream:
            found = needle.encode() in stream.read(FILE_LIMIT)
    ok = (issue is None and code == expected and found and parent <= PARENT_LIMIT
          and child <= WORKER_LIMIT and parent + child <= LIMIT and clock() < deadline)
    return {"name": name, "argv": cmd, "stdout": str(out.relative_to(run)),
            "stderr": str(err.relative_to(run)), "expected_exit": expected, "exit_code": code,
            "stderr_contains": needle, "stderr_matched": found, "elapsed_ns": elapsed,
            "wait4_ru_maxrss_bytes": child, "parent_ru_maxrss_bytes": parent,
            "peak_sum_bytes": parent + child, "guard_error": issue, "passed": ok}


def execute(freeze_path):
    check(sys.platform in {"darwin", "linux"}, "unsupported platform")
    platform_gate = linux_parent_gate() if sys.platform == "linux" else darwin_parent_gate()
    stop = Stop()
    stop.check()
    parent_rss()
    with (PIVOT / "TRAINING.lock").open("rb") as lock:
        fcntl.flock(lock, fcntl.LOCK_EX | fcntl.LOCK_NB)
        stop.check()
        freeze = read_small(freeze_path)
        paths = bind(freeze)
        runs = under(ROUND, "runs")
        check(retained() + 9 * MIB <= LIMIT, "insufficient retained output headroom")
        run, used, allowance, project_ns = reserve(runs, remaining_ns(freeze))
        plan = command_plan(freeze, run, paths)
        stop.check()
        start = clock()
        deadline = start + min(25 * SECOND, allowance - 2 * SECOND)
        run.mkdir()
        reservation = {"reserved_ns": allowance, "previously_charged_ns": used,
                       "project_remaining_ns_before_r31": project_ns, "start_monotonic_ns": start,
                       "utc_epoch_ns": time.time_ns(), "freeze": str(freeze_path),
                       "freeze_sha256": hashlib.sha256(freeze_path.read_bytes()).hexdigest(),
                       "python": sys.executable, "python_version": sys.version,
                       "platform": sys.platform, "resource_gate": platform_gate}
        write_new(run / "reservation.json", reservation)
        records = []
        error = None
        try:
            for entry in plan:
                row = run_one(entry, run, lock, stop, deadline)
                records.append(row)
                if not row["passed"]:
                    raise Guard("command did not meet frozen expectation: " + row["name"])
            stop.check()
            parent_rss()
            check(clock() < deadline, "batch deadline")
        except BaseException as exc:
            error = type(exc).__name__ + ": " + str(exc)
        retained_bytes = retained()
        elapsed = clock() - start
        peak = usage_bytes(resource.getrusage(resource.RUSAGE_SELF))
        child_peak = max((r["wait4_ru_maxrss_bytes"] for r in records), default=0)
        ok = (error is None and elapsed <= allowance and retained_bytes + MIB <= LIMIT
              and peak <= PARENT_LIMIT and child_peak <= WORKER_LIMIT and peak + child_peak <= LIMIT)
        # Round upward by up to one second for receipt publication/unlock. A missing final
        # receipt charges the complete reservation. No command can run after this point.
        breached = elapsed > allowance
        if breached:
            error = (error + " | " if error else "") + "hard batch wall limit exceeded; round closed"
        charged = batch_charge(elapsed, allowance)
        result = {"passed": ok, "error": error, "commands": records, "elapsed_ns": elapsed,
                  "wall_limit_breached": breached,
                  "charged_ns": charged, "cumulative_charged_ns": used + charged,
                  "artifact_bytes_before_receipt": retained_bytes, "parent_ru_maxrss_bytes": peak,
                  "max_worker_ru_maxrss_bytes": child_peak, "peak_sum_bytes": peak + child_peak}
        write_new(run / "receipt.json", result)
        print(json.dumps({"run": str(run), "passed": ok, "commands": len(records), "error": error}))
        return 0 if ok else 1


if __name__ == "__main__":
    try:
        check(len(sys.argv) == 2, "usage: python3 -I -B run_batch.py FREEZE.json")
        check(sys.flags.isolated and sys.dont_write_bytecode, "supervisor requires -I -B")
        arg = Path(sys.argv[1])
        if not arg.is_absolute() and not arg.exists():
            arg = ROUND / arg
        sys.exit(execute(arg.resolve(strict=True)))
    except BlockingIOError as exc:
        print("shared lock busy: " + str(exc), file=sys.stderr)
        sys.exit(75)
    except (Guard, OSError, ValueError, KeyError, TypeError) as exc:
        print("batch refused: " + str(exc), file=sys.stderr)
        sys.exit(2)
