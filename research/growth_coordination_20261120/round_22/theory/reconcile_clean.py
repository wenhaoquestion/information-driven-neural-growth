"""Check original Round 22 artifacts against completed public and controlled clean replays."""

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

import numpy as np


HERE = Path(__file__).resolve().parent
ROUND = HERE.parent
PROTO = ROUND / "prototype"
PUBLIC = ROUND / "evaluation"
ROOT = ROUND.parents[2]
TIMERS = {"construct_ns", "warm_issue_ns", "warm_release_ns", "scored_issue_ns",
          "scored_release_ns", "terminal_release_ns", "first_scored_issue_ns", "native_commission_ns"}


def sha(file):
    with file.open("rb") as inp:
        return hashlib.file_digest(inp, "sha256").hexdigest()


def read(file):
    return json.loads(file.read_bytes())


def canonical(obj):
    return json.dumps(obj, sort_keys=True, separators=(",", ":"), allow_nan=False).encode()


def public():
    original = read(PUBLIC / "execution_receipt.json")
    replica = read(PUBLIC / "reproduction.json")
    repeat = replica["second_execution_receipt"]
    assert replica["verified"] and original["status"] == repeat["status"] == "passed"
    for key in ("implementation_lock_sha256", "protocol_lock_sha256", "identical_passes",
                "scenario_receipts", "forecast_fingerprints", "deterministic"):
        assert original[key] == repeat[key], key
    for stem in ("implementation_lock", "protocol_lock"):
        assert sha(PUBLIC / (stem + ".json")) == original[stem + "_sha256"]
    assert sha(PUBLIC / "execution_receipt.json") == replica["original_execution_receipt_sha256"]
    assert sha(PUBLIC / "service_analysis_lock.json") == replica["service_analysis_lock_sha256"]
    assert set(original["scenario_receipts"]) == {"permanent"}
    scenario = original["scenario_receipts"]["permanent"]
    assert scenario["identical_passes"] == original["identical_passes"] == 3
    assert scenario["feedback_sha256"] == sha(PUBLIC / "source/feedback_permanent.csv.gz")
    prints = original["forecast_fingerprints"]
    assert prints == read(PUBLIC / "verification.json")["independent_fingerprints"]
    assert set(prints["permanent"]) == {"prompt","delayed"} and prints["permanent"] == scenario["forecast_fingerprints"]
    equal = replica["byte_identical_sha256"]
    assert len(equal) == 36 and len(original["deterministic"]) == 12
    for name, expected in original["sha256"].items():
        assert sha(PUBLIC / name) == expected, name
    for name in original["deterministic"]:
        assert original["sha256"][name] == repeat["sha256"][name] == equal[name], name
    for name, expected in equal.items():
        assert sha(PUBLIC / name) == expected, name
    assert set(read(PUBLIC / "service_analysis_lock.json")["outputs"]) <= set(equal)
    return dict(execution_receipt_sha256=sha(PUBLIC / "execution_receipt.json"),
                reproduction_receipt_sha256=sha(PUBLIC / "reproduction.json"),
                verified_forecast_fingerprints=prints, identical_passes_per_worker=3,
                byte_identical_issued_files=12, byte_identical_issued_and_analysis_files=len(equal),
                matched_file_map_sha256=hashlib.sha256(canonical(equal)).hexdigest())


def original_arrays(archive, original, fields, seed_meta):
    hashes = seed_meta["array_sha256"]
    assert set(hashes) == set(original["fields"]) == set(fields)
    for field, expected in hashes.items():
        spec = fields[field]
        name = f"seed_{seed_meta['seed']}_{field}.npy"
        with archive.open(name) as fp:
            assert np.lib.format.read_magic(fp) == (1,0)
            shape, order, dtype = np.lib.format.read_array_header_1_0(fp)
            assert not order and list(shape) == spec["shape"] and dtype.str == spec["dtype"], name
            assert archive.getinfo(name).file_size - fp.tell() == spec["bytes"], name
            assert hashlib.file_digest(fp, "sha256").hexdigest() == expected, name
    return len(hashes)


def controlled():
    folder = PROTO / "results"
    m = read(folder / "controlled.json")
    rt = read(folder / "runtime.json")
    rep = read(PROTO / "reproduction.json")
    assert rep["status"] == "PASS" and rt["exit_code"] == 0
    assert sha(PROTO / "replay_study.py") == rep["driver_sha256"]
    assert sha(PROTO / "freeze.json") == rt["freeze_sha256"] == rep["freeze_sha256"] == m["freeze_sha256"]
    assert sha(folder / "controlled.json") == rt["controlled_sha256"] == rep["controlled_sha256"]
    frozen = read(PROTO / "freeze.json")["sha256"]
    assert rep["sources_staged"] == len(frozen) + 1 == 26
    for name, expected in frozen.items():
        assert sha(ROOT / name) == expected, name
    delivery = sha(PROTO / "delivery.json")
    proc = subprocess.run([sys.executable,"-B",str(PROTO / "check_delivery.py")], cwd=ROOT,
                          check=True, capture_output=True, timeout=200)
    assert proc.stdout.decode().splitlines() == [
        "Verified 80 delivered files and 185 distinct pinned files.", "Round 22 delivery SHA-256 " + delivery]
    seeds, delays, policies = m["seeds"], m["delays"], m["native_policies"]
    assert seeds == list(range(92200,92224)) and delays == [2,1] and len(policies) == 12
    assert m["scenarios"] == ["permanent"] and set(m["laws"]) == {"stationary","persistent","transient","common","common_subgroup"}
    stems = {law + "_permanent" for law in m["laws"]}
    assert set(m["conditions"]) == set(rep["conditions"]) == stems

    def check_stem(stem):
        original, repeat = m["conditions"][stem], rep["conditions"][stem]
        array, event = (folder / original[k] for k in ("archive","events"))
        assert sha(array) == repeat["case_archive_sha256"] == m["ledgers"][array.name]
        assert sha(event) == repeat["original_event_sha256"] == m["event_ledgers"][event.name]
        digest = hashlib.sha256()
        timers = arrays = 0
        with zipfile.ZipFile(array) as z, gzip.open(event, "rt") as f:
            expected = {f"seed_{s}_{field}.npy" for s in seeds for field in original["fields"]}
            assert set(z.namelist()) == expected and len(z.namelist()) == len(expected)
            for seed, meta, line in zip(seeds, original["seeds"], f, strict=True):
                row = json.loads(line)
                assert row["seed"] == meta["seed"] == seed
                assert f"{row['law']}_{row['scenario']}" == stem
                for key in meta:
                    assert row[key] == meta[key], (stem,seed,key)
                arrays += original_arrays(z, original, m["fields"], meta)
                times = row.pop("timing")
                assert set(times) == set(row["clocks"]) == {"1","2"}
                for clock, arms in times.items():
                    assert set(row["clocks"][clock]["policies"]) == set(arms) == set(policies)
                    for vals in arms.values():
                        assert set(vals) == TIMERS and all(isinstance(v,int) and v>=0 for v in vals.values())
                        timers += len(vals)
                digest.update(canonical(row) + b"\n")
        assert digest.hexdigest() == repeat["deterministic_event_sha256"]
        assert timers == repeat["excluded_timing_values"] == 4608
        assert arrays == 49 * 24
        return stem, dict(archive_sha256=repeat["case_archive_sha256"], original_event_sha256=repeat["original_event_sha256"],
                          deterministic_event_sha256=digest.hexdigest(), payload_arrays=arrays, excluded_clock_readings=timers)

    with ThreadPoolExecutor(max_workers=2) as pool:
        cases = dict(pool.map(check_stem, sorted(stems)))
    return dict(reproduction_receipt_sha256=sha(PROTO / "reproduction.json"), delivery_sha256=delivery,
                delivery_files=80, distinct_delivery_and_dependency_paths=185,
                controlled_sha256=rep["controlled_sha256"], staged_files=rep["sources_staged"], cases=cases,
                seed_law_records=len(stems)*len(seeds), seed_law_clock_paths=len(stems)*len(seeds)*len(delays),
                native_policy_trajectories=len(stems)*len(seeds)*len(delays)*len(policies),
                array_payloads=sum(v["payload_arrays"] for v in cases.values()),
                elapsed_values_excluded=sum(v["excluded_clock_readings"] for v in cases.values()))


def theory():
    receipt = read(HERE / "verification.json")
    assert receipt["status"] == "PASS" and platform.python_version() == receipt["python"]
    pins = dict(receipt["files_sha256"])
    extra = "../checks/primary_controlled.json"
    assert extra not in pins
    pins[extra] = sha(HERE / extra)
    pins["verification.json"] = sha(HERE / "verification.json")
    env = dict(os.environ, PYTHONDONTWRITEBYTECODE="1", PYTHONHASHSEED="0", OMP_NUM_THREADS="1",
               VECLIB_MAXIMUM_THREADS="1", OPENBLAS_NUM_THREADS="1")
    env.pop("PYTHONPATH", None)
    with tempfile.TemporaryDirectory() as tmp:
        base = Path(tmp)
        for name, expected in pins.items():
            src = (HERE / name).resolve()
            assert sha(src) == expected, name
            target = base / src.relative_to(ROUND.parent)
            target.parent.mkdir(parents=True, exist_ok=True)
            if src.stat().st_size < 2_000_000:
                shutil.copyfile(src, target)
            else:
                target.symlink_to(src)
        proc = subprocess.run([sys.executable, "-B", str(base / "round_22/theory/verify.py")],
                              env=env, cwd=base, check=True, capture_output=True, timeout=300)
    checks = receipt["checks"]
    assert len(checks) == 6 and len(receipt["files_sha256"]) == 36
    expected = [f"PASS {item['script']}" for item in checks]+["Verified 36 files and 6 outputs."]
    assert proc.stdout.decode().splitlines() == expected
    return dict(original_verification_sha256=pins["verification.json"], sealed_pinned_files=36,
                additional_runtime_input={extra:pins[extra]}, python=receipt["python"],
                stdout_sha256={i["script"]:i["stdout_sha256"] for i in checks},
                staged_verifier_stdout_sha256=hashlib.sha256(proc.stdout).hexdigest())


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--write-new", action="store_true", help="Create the initial receipt using exclusive access.")
    args = parser.parse_args()
    with ThreadPoolExecutor(max_workers=3) as pool:
        jobs = {key:pool.submit(fun) for key,fun in (("public",public),("controlled",controlled),("theory",theory))}
        result = {name:job.result() for name,job in jobs.items()}
    result.update(status="PASS", checker_sha256=sha(Path(__file__)))
    target = HERE / "clean_reproduction.json"
    if args.write_new:
        with target.open("x") as fp:
            fp.write(json.dumps(result,indent=2,sort_keys=True)+"\n")
    else:
        assert read(target) == result
    print(f"PASS 36 public files, 5 controlled archives, 5,880 raw array hashes, 120 event records, 6 theory outputs. Receipt SHA-256 {sha(target)}")


if __name__ == "__main__":
    main()
