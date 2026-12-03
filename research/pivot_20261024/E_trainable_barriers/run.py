#!/usr/bin/env python3
"""Deterministic geometry pilot. No training, random seeds, or old data."""
from __future__ import annotations

import os
for _key in ("OPENBLAS_NUM_THREADS", "OMP_NUM_THREADS", "MKL_NUM_THREADS",
             "VECLIB_MAXIMUM_THREADS", "NUMEXPR_NUM_THREADS", "BLIS_NUM_THREADS"):
    os.environ[_key] = "1"
import csv
import fcntl
import hashlib
import heapq
import io
import json
import math
from pathlib import Path
import platform
import resource
import signal
import sys
import time
import traceback
from contextlib import redirect_stdout
from datetime import datetime, timezone
from fractions import Fraction

HERE = Path(__file__).resolve().parent
PIVOT = HERE.parent
ROOT = PIVOT.parent.parent
START = time.perf_counter()
CPU_START = time.process_time()
COMMAND = " ".join(sys.argv)


def control_check():
    for p in (ROOT / "STOP.json", ROOT / "research/continuous_20261012/STOP.json",
              PIVOT / "STOP.json"):
        if p.exists():
            raise RuntimeError(f"Current STOP marker exists: {p}")
    threads = json.loads((PIVOT / "THREADS.json").read_text())
    worker = next(x for x in threads["workers"] if x["role"] == HERE.name)
    for state in (threads.get("state", ""), worker.get("state", "")):
        if any(x in state.lower() for x in ("stop", "paus", "cancel")):
            raise RuntimeError(f"Current thread state forbids batch: {state}")
    return {"round": threads["round"], "worker_state": worker["state"],
            "thread_id": worker["thread_id"]}


def deadline(signum, frame):
    raise TimeoutError("30 second pilot deadline")


def risk_fraction(m, n, a, p):
    if a == m or p == n:
        return Fraction(0)
    return Fraction(m * (m-a) * (n-p), m*n-a*p)


def minimax(m, n, width):
    initial = (m, 0)
    dist = {initial: Fraction(0)}
    heap = [(Fraction(0), initial)]
    while heap:
        value, (a, p) = heapq.heappop(heap)
        if value != dist[(a, p)]:
            continue
        if (a, p) == (0, n):
            return value
        for aa, pp in ((a-1, p), (a+1, p), (a, p-1), (a, p+1)):
            if not (0 <= aa <= m and 0 <= pp <= n and aa+pp <= width):
                continue
            candidate = max(value, risk_fraction(m, n, aa, pp))
            if (aa, pp) not in dist or candidate < dist[(aa, pp)]:
                dist[(aa, pp)] = candidate
                heapq.heappush(heap, (candidate, (aa, pp)))
    raise AssertionError("No fixed-dictionary path")


def compute(np):
    rows, baseline, fronts, summaries, arrays = [], [], [], [], {}
    max_ls_error = 0.0
    cases = [(3, 2), (4, 2), (5, 3), (12, 4)]

    def check_path(kind, m, k, E, target, coefficient, expected_angle):
        nonlocal rows, summaries, arrays
        control_check()
        d = E.shape[0]
        y = E.sum(axis=1)
        ts = np.linspace(0.0, 1.0, 1001 if (m, k) == (3, 2) else 257)
        ws, coeffs, risks, trisk, angles, dsquares = [], [], [], [], [], []
        max_norm_error, max_coefficient, max_tanh_weight_motion = 0.0, 0.0, 0.0
        u0 = np.arctanh(0.5 * E)
        for index, t in enumerate(ts):
            if index % 128 == 0:
                control_check()
            W = E.copy()
            g = (1-t)*E[:, :k] + t*coefficient*target
            a = np.full(m, 1-t)
            a[:k] = np.linalg.norm(g, axis=0)
            W[:, :k] = g / a[:k]
            residual = W @ a-y
            risk = float(residual @ residual)
            U = np.arctanh(0.5*W)
            pred = np.tanh(U) @ (2*math.sqrt(d)*a)
            tanh_risk = float(np.mean((pred-math.sqrt(d)*y)**2))
            norms = np.linalg.norm(W, axis=0)
            norm_error = float(np.max(np.abs(norms-1)))
            dots = np.sum(W*E, axis=0)
            angle = float(np.max(np.arccos(np.clip(dots, -1, 1))))
            displacement2 = float(np.sum((W-E)**2))
            tanh_motion = float(np.max(np.linalg.norm(U-u0, axis=0)))
            max_norm_error = max(max_norm_error, norm_error)
            max_coefficient = max(max_coefficient, float(np.max(a)))
            max_tanh_weight_motion = max(max_tanh_weight_motion, tanh_motion)
            rows.append(dict(path=kind, m=m, k=k, t=float(t), stage="move",
                             resident_width=m, risk=risk, tanh_risk=tanh_risk,
                             max_angle=angle, sum_squared_chord=displacement2,
                             norm_error=norm_error, max_coefficient=float(np.max(a)),
                             max_tanh_weight_motion=tanh_motion))
            ws.append(W.copy()); coeffs.append(a.copy())
            risks.append(risk); trisk.append(tanh_risk)
            angles.append(angle); dsquares.append(displacement2)
        for deleted in range(1, m-k+1):
            count = m-deleted
            residual = W[:, :count] @ a[:count]-y
            deletion_risk = float(residual @ residual)
            assert deletion_risk < 1e-24
            row = dict(rows[-1])
            row.update(stage=f"delete_{deleted}", resident_width=count,
                       risk=deletion_risk)
            rows.append(row)
        assert max(risks) < 1e-24 and max(trisk) < 1e-24
        assert max_norm_error < 2e-14
        assert abs(angles[-1]-expected_angle) < 2e-14
        assert min(np.diff(angles)) > -1e-12
        endpoint_error = float(np.max(np.abs(W[:, :k]-target)))
        assert endpoint_error < 2e-14
        assert max_tanh_weight_motion <= (2/3)*math.sqrt(2-2*math.cos(expected_angle))+1e-12
        ident = f"{kind}_m{m}_k{k}"
        arrays[ident+"_t"] = ts
        arrays[ident+"_features"] = np.asarray(ws)
        arrays[ident+"_coefficients"] = np.asarray(coeffs)
        summaries.append(dict(path=kind, m=m, k=k, dimension=d, grid_points=len(ts),
            peak_width=m, final_width=k, max_risk=max(risks),
            max_tanh_risk=max(trisk), max_norm_error=max_norm_error,
            endpoint_feature_error=endpoint_error, max_angle=angles[-1],
            max_squared_chord=max(dsquares), max_coefficient=max_coefficient,
            max_tanh_weight_motion=max_tanh_weight_motion,
            analytic_total_angular_length=k*expected_angle))

    for m, n in cases:
        d = m+n-1
        E = np.eye(d, m)
        Q = np.zeros((n, n-1))
        for j in range(1, n):
            Q[:j, j-1] = 1/math.sqrt(j*(j+1))
            Q[j, j-1] = -j/math.sqrt(j*(j+1))
        V = np.vstack((np.full((m, n), 1/math.sqrt(m*n)), Q.T))
        y = E.sum(axis=1)
        assert np.max(np.abs(V.T@V-np.eye(n))) < 1e-14
        assert np.max(np.abs(E.T@V-1/math.sqrt(m*n))) < 1e-14
        for a in range(m+1):
            for p in range(n+1):
                X = np.column_stack((E[:, :a], V[:, :p]))
                residual = y-X@np.linalg.lstsq(X, y, rcond=None)[0]
                risk = float(residual@residual)
                exact = risk_fraction(m, n, a, p)
                error = abs(risk-float(exact))
                max_ls_error = max(max_ls_error, error)
                assert error < 2e-12
        for width in range(m, m+n+1):
            formula = max((risk_fraction(m, n, a, width-1-a)
                           for a in range(width-n, m)), default=Fraction(0))
            oracle = minimax(m, n, width)
            assert oracle == formula
            baseline.append(dict(m=m, n=n, width=width, exact_barrier=str(formula),
                                 barrier=float(formula), dijkstra=str(oracle)))
        check_path("original_new_group", m, n, E, V,
                   math.sqrt(m/n), math.acos(1/math.sqrt(m*n)))

    for m, k in [(3, 2), (4, 2), (5, 3), (12, 11), (12, 4)]:
        E = np.eye(m)
        y = E.sum(axis=1)
        p = E[:, :k].sum(axis=1)
        q = math.sqrt(1-(m-k)/(m*k))
        target = (E[:, :k]-p[:, None]/k+y[:, None]/m)/q
        check_path("sharp_compression", m, k, E, target,
                   m*q/k, math.asin(math.sqrt((m-k)/(m*k))))
        expected_d2 = 2*k*(1-q)
        assert abs(summaries[-1]["max_squared_chord"]-expected_d2) < 3e-14

    m, k = 3, 2
    E = np.eye(m)
    y = E.sum(axis=1)
    p = E[:, :k].sum(axis=1)
    u = p/math.sqrt(k)
    v = (y-p)/math.sqrt(m-k)
    theta = math.acos(math.sqrt(k/m))
    for gamma in np.linspace(0, theta, 101):
        b = math.cos(gamma)*u+math.sin(gamma)*v
        Z = E[:, :k]-p[:, None]/k+math.cos(gamma)/math.sqrt(k)*b[:, None]
        F = Z/np.linalg.norm(Z, axis=0)
        residual = y-F@np.linalg.lstsq(F, y, rcond=None)[0]
        risk = float(residual@residual)
        expected = (math.sqrt(m-k)*math.cos(gamma)-math.sqrt(k)*math.sin(gamma))**2
        d2 = float(np.sum((F-E[:, :k])**2))
        d2_formula = 2*k*(1-math.sqrt(1-math.sin(gamma)**2/k))
        assert abs(risk-expected) < 2e-14 and abs(d2-d2_formula) < 2e-14
        fronts.append(dict(m=m, k=k, collective_angle=float(gamma),
            per_feature_angle=math.asin(math.sin(gamma)/math.sqrt(k)),
            risk=risk, formula_risk=expected, squared_chord=d2,
            formula_squared_chord=d2_formula))

    increments = [risk_fraction(3, 2, 3-q, p)+Fraction(p-q, 2)
                  for q in range(4) for p in range(2) if q or p]
    assert min(increments) == Fraction(1, 2)
    return rows, baseline, fronts, summaries, arrays, max_ls_error


def write_csv(path, data):
    with path.open("x", newline="") as f:
        writer = csv.DictWriter(f, fieldnames=list(data[0]))
        writer.writeheader(); writer.writerows(data)


def main():
    initial_control = control_check()
    out = HERE / "pilot_01"
    out.mkdir(exist_ok=False)
    status = {"at_utc": datetime.now(timezone.utc).isoformat(), "command": COMMAND,
              "status": "started", "control": initial_control, "randomness": "none",
              "seed_namespace": "PIVOT09_E_trainable_barriers_dev (unused)",
              "wall_deadline_seconds": 30, "compute_seconds": None,
              "source_sha256": hashlib.sha256(Path(__file__).read_bytes()).hexdigest(),
              "protocol_sha256": hashlib.sha256((HERE/"protocol.md").read_bytes()).hexdigest(),
              "environment": {"python": sys.version, "executable": sys.executable,
                  "platform": platform.platform(),
                  "threads": {k: os.environ[k] for k in ("OPENBLAS_NUM_THREADS", "OMP_NUM_THREADS",
                      "MKL_NUM_THREADS", "VECLIB_MAXIMUM_THREADS", "NUMEXPR_NUM_THREADS", "BLIS_NUM_THREADS")}}}
    (out / "results.json").write_text(json.dumps(status, indent=2))
    signal.signal(signal.SIGALRM, deadline)
    signal.setitimer(signal.ITIMER_REAL, 30)
    try:
        with (PIVOT / "TRAINING.lock").open("a+b") as lock:
            try:
                fcntl.flock(lock.fileno(), fcntl.LOCK_EX | fcntl.LOCK_NB)
            except BlockingIOError:
                status["status"] = "lock_busy_no_computation"
                return
            compute_start = time.perf_counter()
            try:
                control_check()
                import numpy as np
                status["environment"]["numpy"] = np.__version__
                config = io.StringIO()
                with redirect_stdout(config):
                    np.show_config()
                status["environment"]["numpy_config"] = config.getvalue()
                rows, baseline, fronts, summaries, arrays, ls_error = compute(np)
            finally:
                status["compute_seconds"] = time.perf_counter()-compute_start
                fcntl.flock(lock.fileno(), fcntl.LOCK_UN)
        # Serialization does not hold the shared compute lock.
        write_csv(out/"paths.csv", rows)
        write_csv(out/"fixed_dictionary.csv", baseline)
        write_csv(out/"low_risk_frontier.csv", fronts)
        np.savez_compressed(out/"raw_path_parameters.npz", **arrays)
        status.update(status="passed", path_summaries=summaries,
                      path_rows=len(rows), baseline_rows=len(baseline),
                      frontier_rows=len(fronts), max_fixed_dictionary_ls_error=ls_error,
                      minimal_case_joint_action_min_increment="1/2",
                      interpretation="Deterministic implementation checks, not statistical confirmation or optimizer training.")
    except BaseException as exc:
        status.update(status="failed", exception=repr(exc), traceback=traceback.format_exc())
        raise
    finally:
        signal.setitimer(signal.ITIMER_REAL, 0)
        status["wall_seconds_before_final_json"] = time.perf_counter()-START
        status["process_cpu_seconds_before_final_json"] = time.process_time()-CPU_START
        status["max_rss_native_units"] = resource.getrusage(resource.RUSAGE_SELF).ru_maxrss
        status["max_rss_unit"] = "bytes" if sys.platform == "darwin" else "KiB"
        status["artifact_bytes_excluding_final_json"] = sum(p.stat().st_size for p in out.iterdir() if p.name != "results.json")
        (out/"results.json").write_text(json.dumps(status, indent=2))
        print(json.dumps({k: status.get(k) for k in ("status", "compute_seconds", "wall_seconds_before_final_json", "path_rows", "artifact_bytes_excluding_final_json")}))


if __name__ == "__main__":
    main()
