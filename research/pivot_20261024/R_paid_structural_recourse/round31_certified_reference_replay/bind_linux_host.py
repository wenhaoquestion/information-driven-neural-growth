"""Rebind only local runtime paths; no scientific module is imported or executed."""
import argparse
import hashlib
import json
from pathlib import Path
import sys


def identity(path):
    with path.open("rb") as stream:
        return {"bytes": path.stat().st_size, "sha256": hashlib.file_digest(stream, "sha256").hexdigest()}


def main():
    ap = argparse.ArgumentParser(description=__doc__)
    ap.add_argument("output", help="new file name in this round on the same shared project")
    args = ap.parse_args()
    folder = Path(__file__).resolve().parent
    workspace = folder.parents[3]
    if sys.platform != "linux" or sys.version_info < (3, 11):
        raise SystemExit("requires local Linux CPython >=3.11")
    if Path(args.output).name != args.output or not args.output.endswith(".json"):
        raise SystemExit("expected a new JSON filename")
    controls = workspace / "research" / "continuous_20261012"
    if (controls / "STOP.json").is_symlink() or (controls / "STOP.json").exists():
        raise SystemExit("live STOP")
    state = json.loads((controls / "CONTROL.json").read_bytes())
    if state["research_paused"] is not False or state["pause_request"]["active"] is not False:
        raise SystemExit("live pause")
    original = folder / "BATCH_FREEZE_v2.json"
    freeze = json.loads(original.read_bytes())
    for f in freeze["files"]:
        current = identity(folder / f["path"])
        if any(f[k] != v for k, v in current.items()):
            raise SystemExit("frozen bytes differ: " + f["path"])
    for f in freeze["external_files"]:
        if f["role"] == "python":
            path = Path(sys.executable).resolve()
            f.update(identity(path))
        else:
            path = workspace / f["workspace_relative_path"]
            current = identity(path)
            if any(f[k] != v for k, v in current.items()):
                raise SystemExit("budget source differs: " + str(path))
        f["path"] = str(path)
    freeze["original_mac_binding_sha256"] = identity(original)["sha256"]
    freeze["original_host_paths"] = {k: freeze[k] for k in ("launch", "lock", "live_stop")}
    freeze["launch"] = f"python3 -I -S -B run_batch.py {args.output}"
    freeze["lock"] = str(workspace / "research" / "pivot_20261024" / "TRAINING.lock")
    freeze["live_stop"] = str(controls / "STOP.json")
    freeze["bound_runtime"] = {"path": sys.executable, "version": sys.version, "platform": sys.platform}
    with (folder / args.output).open("x", encoding="utf-8") as out:
        json.dump(freeze, out, indent=2, ensure_ascii=False)
        out.write("\n")


if __name__ == "__main__":
    main()
