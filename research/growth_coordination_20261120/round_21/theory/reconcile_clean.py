"""Reconcile R21's saved replay receipts and rerun its sealed read-only theory checks."""

import argparse
from concurrent.futures import ThreadPoolExecutor
import gzip
import hashlib
import json
import os
from pathlib import Path
import platform
import shutil
import subprocess
import sys
import tempfile
import zipfile


HERE = Path(__file__).resolve().parent
ROUND = HERE.parent
PROTO = ROUND / "prototype"
PUBLIC = ROUND / "evaluation"
ROOT = ROUND.parents[1]
DELIVERY = "6d9ebfe904d6ea00fc5e3e4c54a663b086c764c35d82c9d4c4be63a42cf72699"
TIMERS = {"construct_ns", "warm_issue_ns", "warm_release_ns", "scored_issue_ns",
          "scored_release_ns", "terminal_release_ns", "first_scored_issue_ns", "native_commission_ns"}
SCRIPTS = {"check_bank_service.py", "check_calendar.py", "check_capacity.py", "check_clock.py",
           "check_identification.py", "check_learning.py", "check_lift.py", "check_west_rank.py"}


def sha(path):
    with path.open("rb") as stream:
        return hashlib.file_digest(stream, "sha256").hexdigest()


def read(path):
    return json.loads(path.read_bytes())


def canonical(obj):
    return json.dumps(obj, sort_keys=True, separators=(",", ":"), allow_nan=False).encode()


def public():
    rec = read(PUBLIC/"reproduction.json")
    old = read(PUBLIC/"execution_receipt.json")
    new = rec["second_execution_receipt"]
    assert rec["verified"] and old["status"] == new["status"] == "passed"
    assert sha(PUBLIC/"execution_receipt.json") == rec["original_execution_receipt_sha256"]
    assert sha(PUBLIC/"service_analysis_lock.json") == rec["service_analysis_lock_sha256"]
    for key in ("implementation_lock_sha256", "protocol_lock_sha256", "scenario_receipts",
                "forecast_fingerprints", "deterministic", "identical_passes"):
        assert old[key] == new[key], key
    assert old["identical_passes"] == 3
    for f in ("implementation_lock", "protocol_lock"):
        assert sha(PUBLIC/(f+".json")) == old[f+"_sha256"]
    assert set(old["scenario_receipts"]) == {"permanent","natural"}
    for scenario, r in old["scenario_receipts"].items():
        assert r["identical_passes"] == 3 and r["scenario"] == scenario
        assert set(r["forecast_fingerprints"]) == {"delayed","prompt"}
        assert r["forecast_fingerprints"] == old["forecast_fingerprints"][scenario]
        assert sha(PUBLIC/"source"/f"feedback_{scenario}.csv.gz") == r["feedback_sha256"]
    equal = rec["byte_identical_sha256"]
    assert len(equal) == 33 and len(old["deterministic"]) == 12
    assert set(old["deterministic"]) <= set(equal)
    assert set(read(PUBLIC/"service_analysis_lock.json")["outputs"]) <= set(equal)
    for name, digest in {**old["sha256"], **equal}.items():
        assert sha(PUBLIC/name) == digest, name
    for name in old["deterministic"]:
        assert old["sha256"][name] == new["sha256"][name] == equal[name], name
    return dict(original_receipt_sha256=rec["original_execution_receipt_sha256"],
                clean_receipt_sha256=sha(PUBLIC/"reproduction.json"),
                forecast_fingerprints=old["forecast_fingerprints"], identical_passes_per_worker=3,
                matched_issued_files=12, matched_issued_and_analysis_files=len(equal),
                file_digest_map_sha256=hashlib.sha256(canonical(equal)).hexdigest())


def controlled():
    replay = read(PROTO/"reproduction.json")
    manifest = read(PROTO/"results/controlled.json")
    runtime = read(PROTO/"results/runtime.json")
    assert sha(PROTO/"delivery.json") == DELIVERY
    pins = [read(p)["sha256"] for p in (ROUND.parent/"round_20/prototype/delivery.json",
            PROTO/"model_lock.json", PROTO/"freeze.json", PROTO/"delivery.json")]
    assert len(pins[-1]) == 99 and len(set().union(*pins)) == 207
    assert replay["status"] == "PASS" and runtime["exit_code"] == 0
    assert sha(PROTO/"replay_study.py") == replay["driver_sha256"]
    assert runtime["controlled_sha256"] == replay["controlled_sha256"] == sha(PROTO/"results/controlled.json")
    assert runtime["freeze_sha256"] == replay["freeze_sha256"] == sha(PROTO/"freeze.json")
    assert replay["sources_staged"] == len(pins[2])+1 == 24
    assert manifest["seeds"] == list(range(92100,92124)) and manifest["delays"] == [2,1]
    stems = {f"{law}_{scenario}" for law in manifest["laws"] for scenario in manifest["scenarios"]}
    assert len(stems) == 15 and stems == set(manifest["conditions"]) == set(replay["conditions"])
    rows = {}
    for stem in sorted(stems):
        original, rerun = manifest["conditions"][stem], replay["conditions"][stem]
        arr, events = (PROTO/"results"/original[key] for key in ("archive","events"))
        assert sha(arr) == manifest["ledgers"][arr.name] == rerun["case_archive_sha256"]
        assert sha(events) == manifest["event_ledgers"][events.name] == rerun["original_event_sha256"]
        with zipfile.ZipFile(arr) as z:
            expected = {f"seed_{s}_{field}.npy" for s in manifest["seeds"] for field in original["fields"]}
            assert set(z.namelist()) == expected and len(z.namelist()) == len(expected), stem
        digest = hashlib.sha256()
        count = 0
        with gzip.open(events, "rt") as f:
            for s, m, line in zip(manifest["seeds"], original["seeds"], f, strict=True):
                v = json.loads(line)
                assert v["seed"] == m["seed"] == s and f'{v["law"]}_{v["scenario"]}' == stem
                assert v["array_sha256"] == m["array_sha256"] and set(v["clocks"]) == {"2","1"}
                clock = v.pop("timing")
                assert set(clock) == {"2","1"}
                for arms in clock.values():
                    assert set(arms) == set(manifest["native_policies"])
                    for timers in arms.values():
                        assert set(timers) == TIMERS
                        count += len(timers)
                digest.update(canonical(v)+b"\n")
        assert count == rerun["excluded_timing_values"] == 3456
        assert digest.hexdigest() == rerun["deterministic_event_sha256"], stem
        rows[stem] = dict(npz_sha256=rerun["case_archive_sha256"],
                          normalized_events_sha256=digest.hexdigest())
    return dict(delivery_sha256=DELIVERY, delivery_files=99, distinct_delivery_and_dependency_paths=207,
                replay_receipt_sha256=sha(PROTO/"reproduction.json"), manifest_sha256=replay["controlled_sha256"],
                conditions=rows, seed_records=15*24, seed_clock_paths=15*24*2,
                normalized_timing_values_excluded=15*3456, native_policies=len(manifest["native_policies"]))


def theory():
    receipt = read(HERE/"verification.json")
    checks = receipt["checks"]
    assert {c["check"] for c in checks} == SCRIPTS and len(checks) == len(SCRIPTS)
    assert platform.python_version() == receipt["python"], "Use the archived project Python version."
    env = dict(os.environ, PYTHONHASHSEED="0", PYTHONDONTWRITEBYTECODE="1", OMP_NUM_THREADS="1",
               VECLIB_MAXIMUM_THREADS="1", OPENBLAS_NUM_THREADS="1")
    env.pop("PYTHONPATH", None)
    with tempfile.TemporaryDirectory() as folder:
        base = Path(folder)
        stage = base/"round_21/theory"
        stage.mkdir(parents=True)
        for c in checks:
            source = HERE/c["check"]
            assert sha(source) == c["script_sha256"] and c["exit_code"] == 0
            shutil.copyfile(source,stage/source.name)
        # The copied checkers read the retained historical outputs; their code creates no forecasts.
        for name in ("evaluation","prototype"):
            (stage.parent/name).symlink_to(ROUND/name, target_is_directory=True)
        helper = Path("round_19/theory/check_scores.py")
        (base/helper).parent.mkdir(parents=True)
        shutil.copyfile(ROUND.parent/helper,base/helper)
        def repeat(c):
            result = subprocess.run([sys.executable,"-B",str(stage/c["check"]),*c["arguments"]],
                                    cwd=base,env=env,stdout=subprocess.PIPE,check=True)
            got = hashlib.sha256(result.stdout).hexdigest()
            assert got == c["stdout_sha256"], (c["check"], got, c["stdout_sha256"])
            return c["check"],got
        with ThreadPoolExecutor(max_workers=3) as pool:
            stdout = dict(pool.map(repeat,checks))
    return dict(original_verification_sha256=sha(HERE/"verification.json"), python=receipt["python"],
                reused_round19_helper_sha256=sha(ROUND.parent/helper), stdout_sha256=stdout)


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--write-new", action="store_true", help="Create the receipt instead of comparing it.")
    args = parser.parse_args()
    with ThreadPoolExecutor(max_workers=3) as pool:
        tasks = {k:pool.submit(fn) for k,fn in (("public",public),("controlled",controlled),("theory",theory))}
        result = {k:work.result() for k,work in tasks.items()}
    result.update(status="PASS",checker_sha256=sha(Path(__file__)),
                  scope="Archived public and controlled replay receipts reconciled with retained originals. Eight copied historical theory checkers reran in fresh processes.")
    destination = HERE/"clean_reproduction.json"
    if args.write_new:
        with destination.open("x") as f:
            f.write(json.dumps(result,indent=2,sort_keys=True)+"\n")
    else:
        assert read(destination) == result, "Receipt differs from recomputed results."
    print("Verified 33 public artifacts, 15 controlled archive/event pairs and 8 theory stdout digests.")


if __name__ == "__main__":
    main()
