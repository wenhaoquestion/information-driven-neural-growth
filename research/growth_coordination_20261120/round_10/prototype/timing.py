"""Profile the frozen public heads on one unregistered two-route fixture."""

import gc
from hashlib import sha256
from itertools import product
import json
from pathlib import Path
import platform
import statistics
from time import perf_counter_ns
import tracemalloc

import numpy as np

from factor_head import commission_factor  # Resolve the factor dependency outside all timers.
from nomination_head import MODES, commission
from pair_dictionary import build_dictionary


HERE = Path(__file__).resolve().parent
ROOT = HERE.parents[3]
WIDTH, WARM, SCORED = 12, 384, 1536
ROUTES = (0, 1)
SEED = 841971
SEARCH = ("compressed", "exact", "permutation", "lex64", "early")
ARMS = (*MODES, "base")


def digest(path):
    return sha256(path.read_bytes()).hexdigest()


def verify_lock():
    path = HERE / "model_lock.json"
    pinned = json.loads(path.read_text())["sha256"]
    for name in ("nomination_head.py", "factor_head.py"):
        artifact = HERE / name
        assert pinned[str(artifact.relative_to(ROOT))] == digest(artifact)
    for name, expected in pinned.items():
        assert digest(ROOT / name) == expected, f"changed model lock entry {name}"
    return digest(path)


def fixture():
    # Same public geometry and first 1920 observations as the round-nine timing fixture.
    grid = np.array([(*x, x[1], x[2], 1 - x[3], x[4] * x[5], x[0] * x[6])
                     for x in product((0, 1), repeat=7)], dtype=np.int8)
    feasible = {r: grid[grid[:, 0] == r] for r in ROUTES}
    rng = np.random.default_rng(SEED)
    rows = []
    for i in range(WARM + SCORED):
        bits = grid[int(rng.integers(len(grid)))]
        base = .4 if rng.integers(2) else .6
        signs = 2 * bits - 1
        addition = 1.5 * signs[5] * signs[6] if i >= WARM + 768 else 0.
        eta = np.log(base / (1 - base)) + .65 * signs[2] + addition
        y = int(rng.random() < 1 / (1 + np.exp(-eta)))
        rows.append((int(bits[0]), base, bits, y))
    return feasible, rows[:WARM], rows[WARM:]


def construct(mode, warm, allowed):
    return commission(WIDTH, ROUTES, warm, mode, allowed_pairs=allowed if mode in SEARCH else None)


def fingerprint(predictions):
    return sha256(predictions.astype(">f8").tobytes()).hexdigest()


def timed(mode, warm, rows, allowed):
    predictions = np.empty(len(rows))
    forecast_ns = update_ns = warm_ns = 0
    if mode == "base":
        for i, row in enumerate(rows):
            t0 = perf_counter_ns()
            p = row[1]
            forecast_ns += perf_counter_ns() - t0
            predictions[i] = p
        work = dict(issued_predictions=len(rows), supplied_probability_reads=len(rows),
                    parameter_count=0, state_array_bytes=0, peak_state_array_bytes=0, warm={})
    else:
        t0 = perf_counter_ns()
        head = construct(mode, warm, allowed)
        warm_ns = perf_counter_ns() - t0
        for i, (r, b, bits, y) in enumerate(rows):
            t0 = perf_counter_ns()
            p, ticket = head.forecast(r, b, bits)
            t1 = perf_counter_ns()
            head.update(r, b, bits, y, ticket)
            t2 = perf_counter_ns()
            forecast_ns += t1 - t0
            update_ns += t2 - t1
            predictions[i] = p
            del ticket
        work = head.accounting()
    measurements = dict(commission_ms=warm_ns / 1e6, forecast_us_per_visit=forecast_ns / (1e3 * len(rows)),
                        update_us_per_visit=update_ns / (1e3 * len(rows)))
    return measurements, dict(predictions_sha256=fingerprint(predictions), work=work)


def observe_call(bank, entry, end, peak):
    bank["count"] += 1
    bank["max_peak_minus_entry_bytes"] = max(bank["max_peak_minus_entry_bytes"], peak - entry)
    bank["max_peak_over_both_endpoints_bytes"] = max(bank["max_peak_over_both_endpoints_bytes"],
                                                     peak - max(entry, end))


def trace(mode, warm, rows, allowed, expected):
    # Caller-owned row objects, output buffer and accounting banks predate this session.
    predictions = np.empty(len(rows))
    groups = ("commission", "forecast", "update", "review_update", "nomination_update")
    banks = {g: dict(count=0, max_peak_minus_entry_bytes=0, max_peak_over_both_endpoints_bytes=0)
             for g in groups}
    gc.collect()
    tracemalloc.start()
    try:
        if mode != "base":
            before = tracemalloc.get_traced_memory()[0]
            head = construct(mode, warm, allowed)
            after, peak = tracemalloc.get_traced_memory()
            observe_call(banks["commission"], before, after, peak)
        for i, row in enumerate(rows):
            r, b, bits, y = row
            tracemalloc.reset_peak()
            before = tracemalloc.get_traced_memory()[0]
            if mode == "base":
                p = row[1]
            else:
                p, ticket = head.forecast(r, b, bits)
            after, peak = tracemalloc.get_traced_memory()
            observe_call(banks["forecast"], before, after, peak)
            predictions[i] = p
            if mode == "base":
                continue
            tracemalloc.reset_peak()
            before = tracemalloc.get_traced_memory()[0]
            head.update(r, b, bits, y, ticket)
            after, peak = tracemalloc.get_traced_memory()
            observe_call(banks["update"], before, after, peak)
            close = getattr(head, "last_test", None)
            nomination = getattr(head, "last_nomination", None)
            if close is not None and close["step"] == i + 1:
                observe_call(banks["review_update"], before, after, peak)
            if nomination is not None and nomination["step"] == i + 1:
                observe_call(banks["nomination_update"], before, after, peak)
            del ticket
    finally:
        tracemalloc.stop()
    assert fingerprint(predictions) == expected["predictions_sha256"]
    if mode != "base":
        assert head.accounting() == expected["work"]
    return banks


def measure():
    lock = verify_lock()
    feasible, warm, rows = fixture()
    start = perf_counter_ns()
    allowed, _ = build_dictionary(WIDTH, feasible)
    geometry_ns = perf_counter_ns() - start
    checked, geometry = build_dictionary(WIDTH, feasible, profile=True)
    assert checked == allowed
    samples = {m: {} for m in ARMS}
    outcomes = {}
    rotations = [list(ARMS[i:] + ARMS[:i]) for i in (0, 3, 6)]
    for order in rotations:
        for mode in order:
            values, output = timed(mode, warm, rows, allowed)
            for key, value in values.items():
                samples[mode].setdefault(key, []).append(value)
            if mode in outcomes:
                assert output == outcomes[mode]
            else:
                outcomes[mode] = output
    memory = {m: trace(m, warm, rows, allowed, outcomes[m]) for m in ARMS}
    for mode in ("compressed", "exact", "permutation"):
        assert memory[mode]["nomination_update"]["count"] > 0
    return {
        "status": "PASS", "fixture_seed": SEED, "warm_rows": WARM, "scored_rows": SCORED,
        "width": WIDTH, "routes": list(ROUTES), "model_lock_sha256": lock,
        "timing_py_sha256": digest(Path(__file__).resolve()), "python": platform.python_version(),
        "numpy": np.__version__, "platform": platform.platform(), "serial_orders": rotations,
        "timing_scope": "Three rotated serial passes through precomputed rows in one process. "
                        "Commission includes native warm selection, copying, replay and initialization. "
                        "Forecast and update bracket each public call and include its ticket and validation work. "
                        "Base reads the supplied row probability and has zero commissioning or updating. "
                        "Caller feature construction, output writes, accounting and geometry are outside timers. "
                        "Timings include clock overhead and ambient system load.",
        "memory_scope": "One separate pass per arm, with identical forecast fingerprints and accounting. "
                        "tracemalloc is active for commissioning and deployment. The peak counter resets before "
                        "each public call. Peak minus entry includes allocations retained on exit. Peak over both "
                        "endpoints measures the high-water excursion above the larger of call-entry and call-exit "
                        "live bytes. Review and nomination subsets include the whole closing update. "
                        "Caller inputs, output buffers and model imports predate tracing. Tracer readings have "
                        "small Python overhead. Native allocations invisible to tracemalloc and RSS are excluded.",
        "dictionary_construction_ns_untraced": geometry_ns, "dictionary_geometry": geometry,
        "outcomes": outcomes, "timing_samples": samples,
        "median": {m: {k: statistics.median(s) for k, s in stats.items()} for m, stats in samples.items()},
        "traced_memory": memory,
    }


if __name__ == "__main__":
    receipt = measure()
    (HERE / "timing.json").write_text(json.dumps(receipt, indent=2, allow_nan=False) + "\n")
    print("Verified three timing passes and a separate allocation profile for ten policies.")
