"""Independent accounting, retained-state inspection and matched serial timings."""

from array import array
from collections import Counter
from dataclasses import fields, is_dataclass
import gc
import hashlib
from itertools import combinations
import json
import math
from pathlib import Path
import platform
import statistics
import struct
import sys
from time import get_clock_info, perf_counter_ns
import types

import numpy as np


HERE = Path(__file__).resolve().parent
ROOT = HERE.parents[3]
ROUND7_CHECKS = HERE.parents[1] / "round_07/checks"
sys.path.insert(0, str(ROUND7_CHECKS))
from all_bits_model import AllBits


BLOCK = 64
MODES = ("growing", "fixed4", "full", "linear")
ROUTES = (3, 7)
SEED = 881707


def fixture(width, length):
    """Nonregistered two-route probe fixture with an early saturation opportunity."""
    pairs = list(combinations(range(width), 2))
    rng = np.random.default_rng(SEED + width)
    visits = Counter()
    warm, deployed = [], []
    for step in range(384 + length):
        route = ROUTES[(step // 7) % 2]
        bits = tuple(map(int, rng.integers(0, 2, size=width)))
        base = .35 if rng.integers(2) else .65
        if step < 384:
            p = 1 / (1 + math.exp(-(math.log(base / (1-base)) + .6 * (2*bits[-1]-1))))
            y = int(rng.random() < p)
            warm.append((route, base, bits, y))
        else:
            local = visits[route]
            if route == ROUTES[0]:
                # The first four probes each see a strong association. Later
                # visits exercise the stopped-search path after capacity fills.
                chosen = min(local // BLOCK, 3)
            else:
                # One persistent pair. A second sweep may skip its paid slot.
                chosen = 0
            i, j = pairs[chosen]
            y = int(bits[i] == bits[j]) ^ int(rng.random() < .02)
            visits[route] += 1
            deployed.append((route, base, bits, y))
    return warm, deployed


def retained(head):
    """Walk data reachable from this instance, excluding globals and executable code."""
    seen = set()
    numeric = reachable = arrays = 0

    def visit(obj):
        nonlocal numeric, reachable, arrays
        if id(obj) in seen or isinstance(obj, (types.FunctionType, types.MethodType, types.ModuleType, type)):
            return
        seen.add(id(obj))
        reachable += sys.getsizeof(obj)
        if isinstance(obj, np.ndarray):
            if obj.base is None:
                numeric += obj.nbytes
                arrays += 1
            else:
                visit(obj.base)
        elif isinstance(obj, array):
            numeric += len(obj) * obj.itemsize
            arrays += 1
        elif isinstance(obj, dict):
            for k, v in obj.items():
                visit(k)
                visit(v)
        elif isinstance(obj, (list, tuple, set, frozenset)):
            for v in obj:
                visit(v)
        elif hasattr(obj, "__dict__"):
            visit(vars(obj))
        elif is_dataclass(obj):
            for f in fields(obj):
                visit(getattr(obj, f.name))
        elif hasattr(type(obj), "__slots__"):
            slots = type(obj).__slots__
            for k in ((slots,) if isinstance(slots, str) else slots):
                if hasattr(obj, k):
                    visit(getattr(obj, k))

    visit(head)
    return dict(owned_numeric_bytes=numeric, owned_numeric_arrays=arrays, reachable_python_and_payload_bytes=reachable)


class CountReads:
    """Observe a real external input fetch, including conversion and validation."""

    def __init__(self, bits):
        self.bits = bits
        self.reads = 0

    def __len__(self):
        return len(self.bits)

    def __getitem__(self, i):
        answer = self.bits[i]
        self.reads += len(answer) if isinstance(i, slice) else 1
        return answer

    def __iter__(self):
        for j in range(len(self.bits)):
            yield self[j]


def rows_hash(rows):
    h = hashlib.sha256()
    for route, base, bits, label in rows:
        h.update(struct.pack(">Id", route, base))
        h.update(bytes(bits))
        h.update(bytes([label]))
    return h.hexdigest()


def source_hash(path):
    return hashlib.sha256(path.read_bytes()).hexdigest()


def legacy_commission(width, warm_rows):
    model = AllBits(width, ROUTES)
    for route, base, bits, y in warm_rows:
        _, ticket = model.forecast(route, base, bits)
        model.update(route, base, bits, y, ticket)
    return model


def summary_ns(values, denominator):
    us = [n / 1000 / denominator for n in values]
    return dict(samples_ns=values, median_us=statistics.median(us), range_us=[min(us), max(us)])


def serial_clocks(width, warm, deployed):
    from pair_head import commission

    arms = MODES + ("round7_linear",)
    timings = {arm: {stage: [] for stage in ("commission", "forecast", "update")} for arm in arms}
    fingerprints = {}
    for rotation in range(len(arms)):
        for mode in arms[rotation:] + arms[:rotation]:
            gc.collect()
            start = perf_counter_ns()
            model = (legacy_commission(width, warm) if mode == "round7_linear"
                     else commission(width, ROUTES, warm, mode, block=BLOCK))
            elapsed = perf_counter_ns() - start
            times = timings[mode]
            times["commission"].append(elapsed)
            issued = hashlib.sha256()
            forecast_ns = update_ns = 0
            for route, base, bits, y in deployed:
                start = perf_counter_ns()
                p, ticket = model.forecast(route, base, bits)
                middle = perf_counter_ns()
                model.update(route, base, bits, y, ticket)
                end = perf_counter_ns()
                forecast_ns += middle - start
                update_ns += end - middle
                issued.update(struct.pack(">d", p))
            times["forecast"].append(forecast_ns)
            times["update"].append(update_ns)
            key = issued.hexdigest()
            if mode in fingerprints:
                assert fingerprints[mode] == key
            fingerprints[mode] = key
    return {m: {k: summary_ns(v, 1 if k == "commission" else len(deployed))
                for k,v in stages.items()} for m,stages in timings.items()}, fingerprints


def traced_warm(width, warm, mode):
    """Time warm acquisition and roster fit inside the ordinary constructor."""
    from unittest.mock import patch
    import pair_head

    stages = Counter()
    call_counts = Counter()

    def wrap(fn, stage):
        def timed(*args, **kwargs):
            t = perf_counter_ns()
            result = fn(*args, **kwargs)
            stages[stage] += perf_counter_ns() - t
            call_counts[stage] += 1
            return result
        return timed

    # Any temporary selection backbone fit is included in its enclosing selection.
    # Count only a _fit_rows call outside selection as the final roster's warm fit.
    in_selection = False
    original_selection = pair_head._warm_selection
    original_fit = pair_head._fit_rows

    def selection(*args, **kwargs):
        nonlocal in_selection
        in_selection = True
        try:
            return wrap(original_selection, "selection")(*args, **kwargs)
        finally:
            in_selection = False

    def fit(*args, **kwargs):
        if in_selection:
            return original_fit(*args, **kwargs)
        return wrap(original_fit, "final_fit")(*args, **kwargs)

    with patch.object(pair_head, "_warm_selection", selection), patch.object(pair_head, "_fit_rows", fit):
        t = perf_counter_ns()
        head = pair_head.commission(width, ROUTES, warm, mode, block=BLOCK)
        total = perf_counter_ns() - t
    assert call_counts["selection"] == int(mode == "fixed4")
    assert call_counts["final_fit"] == 1
    return head, dict(selection_ns=stages["selection"], final_fit_ns=stages["final_fit"],
                      constructor_including_phases_ns=total, other_ns=total-sum(stages.values()))


def check_mode(width, warm, rows, mode):
    head, warm_timing = traced_warm(width, warm, mode)
    before = head.accounting()
    initial = {int(r): list(map(tuple, pairs)) for r, pairs in before["selected"].items()}
    acquired = before["warm"]
    expected_fit = sum(len(initial[route]) for route,*_ in warm)
    assert acquired["fit_main_slope_updates"] == acquired["fit_main_bit_reads"] == width*len(warm)
    assert acquired["fit_visits"] == acquired["fit_predictions"] == acquired["fit_accumulator_updates"] == len(warm)
    assert acquired["fit_pair_products"] == acquired["fit_pair_coefficient_updates"] == expected_fit
    j_pairs = width*(width-1)//2
    if mode == "fixed4":
        assert acquired["selection_visits"] == acquired["buffered_warm_rows"] == len(warm)
        assert acquired["selection_main_bit_reads"] == width*len(warm)
        assert acquired["selection_pair_products"] == j_pairs*len(warm)
        assert acquired["selection_pair_offset_evidence_additions"] == 5*j_pairs*len(warm)
        assert acquired["selection_offset_likelihoods_evaluated"] == 5*len(warm)
        assert acquired["selection_ranked_pairs"] == j_pairs*len(ROUTES)
        int_size = np.dtype(np.intp).itemsize
        assert acquired["selection_evidence_and_id_bytes"] == j_pairs*(2*int_size + len(ROUTES)*5*8)
        assert acquired["selection_backbone_bytes"] == len(ROUTES)*8*(width+2)
        assert acquired["buffered_warm_feature_bytes"] == sum(np.asarray(z).nbytes for _,_,z,_ in warm)
    else:
        assert acquired.get("selection_pair_offset_evidence_additions",0) == 0
    served = {r: list(pairs) for r, pairs in initial.items()}
    pairs = list(combinations(range(width), 2))
    visits, count, closes = Counter(), Counter(), Counter()
    admissions = []
    initial_memory = retained(head)
    memory_peak = dict(initial_memory)
    source = hashlib.sha256()
    linear = legacy_commission(width, warm) if mode == "linear" else None
    baseline_error = 0.
    for t, (route, base, bits, y) in enumerate(rows, 1):
        visit = visits[route]
        candidate = pairs[(visit // BLOCK) % len(pairs)]
        roster = served[route]
        below_cap = len(roster) < min(len(pairs), 4)
        probing = mode == "growing" and below_cap and candidate not in roster
        reads = CountReads(bits)
        p, ticket = head.forecast(route, base, reads)
        count["observed_external_forecast_reads"] += reads.reads
        assert ticket.candidate_pair == (candidate if probing else None)
        count["served_products"] += len(roster)
        count["parameter_updates"] += 1 + width + len(roster)
        count["accumulator_updates"] += 1
        count["probe_rows"] += int(probing)
        count["served_slot_skipped_rows"] += int(mode == "growing" and below_cap and candidate in roster)
        count["search_stopped_rows"] += int(mode == "growing" and not below_cap)
        reads.reads = 0
        head.update(route, base, reads, y, ticket)
        count["observed_external_update_reads"] += reads.reads
        visits[route] += 1
        source.update(struct.pack(">d", p))
        if linear is not None:
            saved, old_ticket = linear.forecast(route, base, bits)
            baseline_error = max(baseline_error, abs(p-saved))
            linear.update(route, base, bits, y, old_ticket)
        if probing and visits[route] % BLOCK == 0:
            closes[route] += 1
            review = head.last_review
            assert review["step"] == t and tuple(review["pair"]) == candidate
        event = head.last_event
        if event and event["step"] == t:
            assert mode == "growing" and probing and visits[route] % BLOCK == 0
            assert tuple(event["pair"]) == candidate and event["route"] == route
            roster.append(candidate)
            admissions.append(dict(event))
        if visits[route] % BLOCK in (0, 1) or t == len(rows):
            seen = retained(head)
            for key,value in seen.items():
                memory_peak[key] = max(memory_peak[key],value)
            assert seen["owned_numeric_bytes"] == head.accounting()["state_array_bytes"], (mode, seen, head.accounting()["state_array_bytes"])
    work = head.accounting()
    assert work["forecast_calls"] == work["update_calls"] == len(rows)
    assert work["served_pair_products"] == work["served_pair_coefficient_updates"] == count["served_products"]
    assert work["shadow_pair_products"] == count["probe_rows"]
    assert work["shadow_component_forecasts"] == work["shadow_evidence_updates"] == 5*count["probe_rows"]
    assert work["reviews"] == sum(closes.values()) and work["admissions"] == len(admissions)
    assert work["route_visits"] == {str(k): v for k,v in visits.items()}
    assert work["peak_state_array_bytes"] == memory_peak["owned_numeric_bytes"]
    assert count["observed_external_forecast_reads"] == count["observed_external_update_reads"] == width*len(rows)
    assert work["forecast_bit_reads"] == count["observed_external_forecast_reads"]
    assert work["validation_bit_reads"] == count["observed_external_update_reads"]
    assert work["served_product_operand_reads"] == 2*count["served_products"]
    assert work["shadow_product_operand_reads"] == 2*count["probe_rows"]
    assert work["stopped_capacity_visits"] == count["search_stopped_rows"]
    assert work["skipped_resident_visits"] == count["served_slot_skipped_rows"]
    assert work["main_slope_updates"]+work["served_pair_coefficient_updates"]+work["intercept_updates"]==count["parameter_updates"]
    assert work["accumulator_updates"]==count["accumulator_updates"]
    assert work["parameter_count"]==sum(1+width+len(roster) for roster in served.values())
    assert all(set(served[int(k)]) == set(map(tuple,v)) for k,v in work["selected"].items())
    assert baseline_error < 1e-12
    out = dict(source_forecast_sha256=source.hexdigest(), commission=before, after=work,
               warm_instrumented=warm_timing, independent_counts=dict(count), closed_blocks_by_route=dict(closes),
               events=admissions, retained_after_warm=initial_memory, retained_endpoint=retained(head),
               peak_sampled_retained=memory_peak)
    if mode == "linear":
        out["maximum_forecast_difference_from_original_round_seven"] = baseline_error
    return out


def quantify(width, length, timed_length):
    warm, rows = fixture(width,length)
    audit = {m: check_mode(width,warm,rows,m) for m in MODES}
    if width == 12:
        growing = audit["growing"]
        assert growing["independent_counts"]["search_stopped_rows"] > 0
        assert growing["independent_counts"]["served_slot_skipped_rows"] > 0
    samples, fingerprints = serial_clocks(width, warm, rows[:timed_length])
    return dict(width=width, dictionary_pairs=width*(width-1)//2, routes=ROUTES, block=BLOCK,
                warm_rows=len(warm), audited_rows=length, timed_rows=timed_length, fixture_sha256=rows_hash(warm+rows),
                timed_inputs_sha256=rows_hash(rows[:timed_length]), arms=audit,
                clock_by_arm=samples, timed_forecast_sha256=fingerprints)


def main():
    import pair_head
    paths = [Path(__file__),Path(pair_head.__file__),ROUND7_CHECKS/"all_bits_model.py"]
    result = dict(status="PASS", source_sha256={str(p.resolve().relative_to(ROOT)):source_hash(p) for p in paths},
                  clock="perf_counter_ns", clock_resolution_s=get_clock_info("perf_counter").resolution,
                  versions=dict(python=platform.python_version(),numpy=np.__version__,platform=platform.platform()),
                  fixture="Two scheduled routes over seeded synthetic fair bits. One route's true "
                          "interaction follows the first four lexicographic probes and then persists; "
                          "the other's first pair stays predictive. This deliberately exercises allocation paths.",
                  timing_scope="Five rotated serial passes on precomputed, identical binary tuples and supplied "
                               "routes/baselines, one call to forecast and update around each label. Public "
                               "calls include input validation, component computation, ticket handling and "
                               "work counters. Original round-seven AllBits is separately identified. "
                               "Paired policies have identical rows. Clock overhead is included. Data generation, "
                               "hashing, state auditing, input materialization and shared baseline are excluded.",
                  memory_scope="NumPy owner buffers and array.array payloads reachable from one head are "
                               "counted once, as are total reachable Python and payload bytes. Static class/module "
                               "globals, external observations, tickets after the step, temporary workspace and "
                               "allocator/RSS are excluded. Measurements are taken after commissioning, "
                               "at each local block boundary, its next visit and the horizon.",
                  warm_scope="Ordinary commission is timed separately in each timing pass. A diagnostic wrapping "
                             "of its selection and final warm-fitting functions also isolates selector elapsed "
                             "time (including the temporary backbone), final fit, and residual construction.",
                  time_units="forecast/update are microseconds per deployment visit; commission is microseconds "
                             "per model construction including all warm work; phase measurements are nanoseconds.",
                  cases=[quantify(12, 9216, 1536), quantify(45, 1024, 1024)])
    (HERE/"resources.json").write_text(json.dumps(result,indent=2,allow_nan=False)+"\n")
    print("Verified actual component counts, retained state and rotated public-call timings on two widths.")


if __name__ == "__main__":
    main()
