"""Time matched public forecast and update calls on one constrained two-route fixture."""

from hashlib import sha256
from itertools import product
import json
from pathlib import Path
import platform
import statistics
from time import perf_counter_ns

import numpy as np

from pair_dictionary import build_dictionary, incremental_rank
from stop_head import commission


HERE = Path(__file__).resolve().parent
ROUTES = (0, 1)
MODES = ("raw_fixed64", "raw_early", "filtered_fixed64", "filtered_early", "fixed4", "full", "linear")


def fixture():
    # 7 free bits, two aliases, a complement, and two Boolean conjunctions.
    # Enumerate both route grids before sampling any outcomes.
    grid = np.asarray([(*x, x[1], x[2], 1-x[3], x[4]*x[5], x[0]*x[6])
                       for x in product((0, 1), repeat=7)], dtype=np.int8)
    feasible = {route: grid[grid[:, 0] == route] for route in ROUTES}
    rng = np.random.default_rng(841971)
    data = []
    for i in range(384+4096):
        bits = grid[int(rng.integers(len(grid)))]
        q = .4 if rng.integers(2) else .6
        z = 2*bits-1
        addition = 1.5*z[5]*z[6] if i >= 384+768 else 0.
        eta = np.log(q/(1-q)) + .65*z[2] + addition
        data.append((int(bits[0]), q, bits, int(rng.random() < 1/(1+np.exp(-eta)))))
    return feasible, data[:384], data[384:]


def measure():
    grid, warm, rows = fixture()
    start = perf_counter_ns()
    allowed, _ = build_dictionary(12, grid)
    construction_ns = perf_counter_ns() - start
    checked, geometry = build_dictionary(12, grid, profile=True)
    assert allowed == checked
    measurements = {m: {"commission_ms": [], "forecast_us_per_visit": [], "update_us_per_visit": []}
                    for m in MODES}
    outcomes = {}
    for rotation in range(len(MODES)):
        for name in MODES[rotation:]+MODES[:rotation]:
            mode = name.rsplit("_", 1)[-1]
            start = perf_counter_ns()
            head = commission(12, ROUTES, warm, mode, allowed_pairs=allowed if name.startswith("filtered") else None)
            construction = perf_counter_ns() - start
            uf = uu = 0
            predictions = np.empty(len(rows))
            for i, (r, q, x, y) in enumerate(rows):
                t0 = perf_counter_ns()
                p, ticket = head.forecast(r, q, x)
                t1 = perf_counter_ns()
                head.update(r, q, x, y, ticket)
                t2 = perf_counter_ns()
                uf += t1-t0
                uu += t2-t1
                predictions[i] = p
            times = measurements[name]
            times["commission_ms"].append(construction/1e6)
            times["forecast_us_per_visit"].append(uf/(1e3*len(rows)))
            times["update_us_per_visit"].append(uu/(1e3*len(rows)))
            fingerprint = sha256(predictions.astype(">f8").tobytes()).hexdigest()
            work = head.accounting()
            if name in outcomes:
                assert fingerprint == outcomes[name]["predictions_sha256"]
                assert work == outcomes[name]["work"]
            else:
                ranks = {str(r): incremental_rank(grid[r], work["selected"][str(r)])
                         for r in ROUTES} if mode in ("early", "fixed64") else {}
                outcomes[name] = dict(work=work, predictions_sha256=fingerprint,
                                      final_incremental_rank=ranks)
    return {
        "status": "PASS", "fixture_seed": 841971, "width": 12, "free_bits": 7, "routes": list(ROUTES),
        "warm_rows": len(warm), "deployment_rows": len(rows), "passes": len(MODES),
        "python": platform.python_version(), "numpy": np.__version__, "platform": platform.platform(),
        "timing_scope": "Seven rotated single-process repetitions on identical precomputed arrays. "
                        "Separately measured actual public forecast/update including validation, tickets and "
                        "instrumentation. Excludes caller construction of features, logging, geometry and I/O.",
        "geometry_ns_without_tracing": construction_ns, "geometry": geometry, "outcomes": outcomes,
        "timing_samples": measurements,
        "median": {k: {name: statistics.median(samples) for name,samples in fields.items()}
                   for k,fields in measurements.items()},
        "sha256": {f: sha256((HERE/f).read_bytes()).hexdigest()
                   for f in ("timing.py", "stop_head.py", "pair_dictionary.py")},
    }


if __name__ == "__main__":
    report = measure()
    (HERE/"timing.json").write_text(json.dumps(report, indent=2, allow_nan=False)+"\n")
    print("Verified seven matched timing passes for all seven policy/dictionary configurations.")
