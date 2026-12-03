"""Single-worker resource entry. No scientific module is imported by --probe.

Linux: python3 -I -S -B resource_worker.py --probe|SCRIPT [ARGS...]
Darwin: ./resource_pool /path/python3 /path/resource_worker.py --probe|SCRIPT [ARGS...]
An outer serial supervisor must cap its own budget at 32 MiB, time and files,
and collect child wait4 usage even on abnormal exit. All measurements to stderr.
"""
import os
import resource
import sys

MIB = 1024 * 1024
WORKER_MIB = 96
PARENT_MIB = 32


def peak_bytes():
    peak = resource.getrusage(resource.RUSAGE_SELF).ru_maxrss
    return peak if sys.platform == "darwin" else peak * 1024


def cap_resource(which, maximum):
    _, hard = resource.getrlimit(which)
    cap = maximum if hard == resource.RLIM_INFINITY else min(maximum, hard)
    resource.setrlimit(which, (cap, cap))
    return resource.getrlimit(which) == (cap, cap)


def main():
    if not sys.flags.isolated or not sys.flags.no_site or not sys.dont_write_bytecode:
        raise SystemExit("requires isolated CPython without site or bytecode writes")
    baseline = peak_bytes()
    args = sys.argv[1:]
    probe = args == ["--probe"]
    if sys.platform == "linux":
        admitted = cap_resource(resource.RLIMIT_AS, WORKER_MIB * MIB)
        admitted &= cap_resource(resource.RLIMIT_STACK, 8 * MIB)
        # Setting AS below an already existing mapping cannot unmap that mapping.
        with open("/proc/self/status", encoding="ascii") as handle:
            vm = next(line for line in handle if line.startswith("VmSize:"))
        admitted &= int(vm.split()[1]) * 1024 <= WORKER_MIB * MIB
        gate = "linux_RLIMIT_AS"
        pool = None
    elif sys.platform == "darwin":
        try:
            import _r31_caps
        except ImportError:
            raise SystemExit("Darwin requires the embedded resource_pool launcher") from None
        kr, hard_mib, pool_mib, used = _r31_caps.get_caps()
        admitted = kr == 0 and hard_mib == WORKER_MIB and 0 < used <= pool_mib * MIB
        gate = f"darwin_task_footprint_kr_{kr}"
        pool = [pool_mib * MIB, used]
    else:
        raise SystemExit("unsupported resource gate platform")
    admitted &= baseline <= WORKER_MIB * MIB
    print("r31_gate", gate, "admitted", int(admitted), "baseline_peak_bytes", baseline,
          "worker_cap_mib", WORKER_MIB, "required_parent_cap_mib", PARENT_MIB,
          "pool_limit_and_used_bytes", pool, file=sys.stderr, flush=True)
    if probe:
        return 0 if admitted else 78
    if not admitted:
        return 78
    if not args or args[0] not in {"planner.py", "verify.py", "controls.py"}:
        raise SystemExit("expected planner.py, verify.py or controls.py")
    from pathlib import Path
    import runpy

    root = Path(__file__).resolve().parent
    program = root / args[0]
    sys.path.insert(0, str(root))
    sys.argv = [str(program), *args[1:]]
    try:
        runpy.run_path(str(program), run_name="__main__")
    finally:
        final_peak = peak_bytes()
        pool_peak = _r31_caps.get_caps()[3] if sys.platform == "darwin" else None
        print("r31_finish", "peak_bytes", final_peak, "pool_high_bytes", pool_peak,
              file=sys.stderr, flush=True)
        if final_peak > WORKER_MIB * MIB:
            os._exit(75)
    return 0


if __name__ == "__main__":
    sys.exit(main())
