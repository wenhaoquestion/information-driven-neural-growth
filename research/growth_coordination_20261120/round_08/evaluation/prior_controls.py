"""Reuse issued round-seven forecasts and reconstruct the original common-clock control."""

import csv
from collections import Counter, defaultdict
from functools import lru_cache
import gzip
import hashlib
import importlib.util
import json
import math
from pathlib import Path
import struct
import sys
from time import perf_counter_ns


COORD = Path(__file__).resolve().parents[2]
R7 = COORD / "round_07"
RESULTS = "round_07/evaluation/results.json"
TIMES = "round_07/evaluation/timing.json"
COMMON = "round_07/checks/common_clock.json"
FTRL = "round_06/evaluation/results.json"
RECEIPTS = {
    RESULTS: "c04cd512393725c46c32335cf02352ec35d73dd508e93a491387a1e2b41ae8da",
    TIMES: "144eeade914ee22a1f9315d5af86c5027be2c8be13c7c08e0b3dd39e2ddcff30",
    COMMON: "b382082ed009e3787702cef5f13777a3d2a3e7461c32d2b8c54103cc468fe4d4",
    FTRL: "a257ccf6bc4d925586eca8776fa5d3747a151987afe51ecd971efab4ee670031",
}
# The names in the results JSON correspond to the original implementation.
# The search arms use a different forecast column convention in the R7 ledger.
ARCHIVED = {
    "prior_ftrl": ("ftrl", "p_ftrl"),
    "prior_additive4": ("additive", "p_additive"),
    "prior_fixed3": ("fixed3", "p_fixed3"),
    "prior_fixed4": ("fixed4", "p_fixed4"),
    "prior_full": ("full", "p_full"),
    "prior_fixed3_share": ("fixed3_share", "p_fixed3_share"),
    "prior_fixed4_share": ("fixed4_share", "p_fixed4_share"),
    "prior_full_share": ("full_share", "p_full_share"),
    "prior_dense_share": ("dense_share", "dense_share_p"),
    "prior_square_share": ("square_share", "square_share_p"),
}
DENSE = "prior_dense_common_clock"
PRIOR_ARMS = (*ARCHIVED, DENSE)
BEST_ARM = {"i94": "prior_additive4", "beijing": DENSE,
            "jc": "prior_full_share", "air": "prior_full_share"}
DOUBLE = struct.Struct(">d")


def _sha(path):
    with path.open("rb") as file:
        return hashlib.file_digest(file, "sha256").hexdigest()


@lru_cache(maxsize=len(RECEIPTS))
def _archive(name):
    content = (COORD / name).read_bytes()
    if hashlib.sha256(content).hexdigest() != RECEIPTS[name]:
        raise ValueError(f"historical control digest disagrees for {name}")
    return json.loads(content)


@lru_cache(maxsize=1)
def _common_model():
    paths = {"common_clock.py": R7 / "checks/common_clock.py",
             "common_clock_protocol.md": R7 / "checks/common_clock_protocol.md",
             "search_bank.py": R7 / "prototype/search_bank.py"}
    for filename, expected in _archive(COMMON)["sha256"].items():
        if _sha(paths[filename]) != expected:
            raise ValueError(f"historical common-clock source disagrees for {filename}")
    # The historical script modifies sys.path for its own imports. Preserve the
    # round-eight driver's module resolution once that script has loaded.
    original = sys.path[:]
    try:
        spec = importlib.util.spec_from_file_location("r7_control_common_clock", paths["common_clock.py"])
        module = importlib.util.module_from_spec(spec)
        spec.loader.exec_module(module)
        bank_source = Path(sys.modules[module.SearchBank.__module__].__file__).resolve()
        if bank_source != paths["search_bank.py"]:
            raise ValueError(f"incorrect historical SearchBank import: {bank_source}")
        return module.ShareEveryBlock
    finally:
        sys.path[:] = original


def _ledger(path, expected_sha, warm_n, cases):
    if _sha(path) != expected_sha:
        raise ValueError(f"historical forecast ledger digest disagrees for {path.name}")
    result = []
    visits = Counter()
    last = None
    with gzip.open(path, "rt", newline="") as file:
        for i, (row, case) in enumerate(zip(csv.DictReader(file), cases, strict=True), 1):
            stamp, base, _, label, route, local = case
            visits[route] += 1
            if (stamp.isoformat(), label, route, local, warm_n+i) != (
                    row["timestamp"], int(row["y"]), int(row["route"]), int(row["local_visit"]), int(row["sample"])):
                raise ValueError(f"historical sample, timestamp, label or route disagrees at row {i}")
            if (last is not None and stamp <= last) or local != visits[route] or label not in (0, 1):
                raise ValueError(f"chronology, label or local-visit sequence disagrees at row {i}")
            last = stamp
            issued = {arm: float(row[column]) for arm, (_, column) in ARCHIVED.items()}
            if issued["prior_ftrl"] != base or not all(0. < p < 1. for p in issued.values()):
                raise ValueError(f"historical baseline disagrees or invalid probability at row {i}")
            result.append(issued)
    return result


def _single_timing(source, forecast_ns, update_ns, n, commission_ns=None):
    # 'median' of a single pass means the single per-case average, never a
    # per-row latency percentile. Keep the one-pass origin alongside each arm.
    total = forecast_ns + update_ns
    out = {"source": source, "passes": 1}
    for key, value in (("forecast", forecast_ns), ("update", update_ns), ("total", total)):
        average = value / (n*1000.)
        out[key+"_us_per_case"] = {"median": average, "range": [average, average]}
    if commission_ns is not None:
        duration = commission_ns / 1000.
        out["commission_us"] = {"median": duration, "range": [duration, duration]}
    return out


def _replay_dense(warm_tree, cases, forecasts, reference):
    model_type = _common_model()
    start = perf_counter_ns()
    model = model_type(warm_tree, "dense_share")
    commission = perf_counter_ns()-start
    initial = model.accounting()
    ordered = defaultdict(bytearray)
    events = defaultdict(list)
    forecast_ns = update_ns = 0
    for issued, (stamp, base, bits, label, route, local) in zip(forecasts, cases, strict=True):
        if model.routes[route].visits+1 != local:
            raise ValueError("common-clock route visit counter disagrees")
        start = perf_counter_ns()
        probability, ticket = model.forecast(base, bits)
        forecast_ns += perf_counter_ns()-start
        if ticket.route != route or not 0. < probability < 1.:
            raise ValueError("common-clock issued forecast or route is invalid")
        issued[DENSE] = float(probability)
        ordered[route].extend(DOUBLE.pack(probability))
        start = perf_counter_ns()
        model.update(base, bits, label, ticket)
        update_ns += perf_counter_ns()-start
        event = model.last_event
        if event and event["route"] == route and event["route_visit"] == local:
            events[str(route)].append({"t": local, "timestamp": stamp.isoformat(),
                                       "incoming": int(event["incoming"]), "outgoing": int(event["outgoing"])})
    digest = hashlib.sha256()
    for route in sorted(ordered):
        digest.update(ordered[route])
    final = model.accounting()
    evidence = {
        "probability_digest_in_route_order": digest.hexdigest(),
        "candidate_forecasts": final["candidate_forecasts"],
        "candidate_updates": final["candidate_updates"],
        "shadow_pairs": final["proposal_updates"],
        "reviews": final["proposal_reviews"],
        "share_transitions": final["share_transitions"],
        "extra_idle_transitions": final["share_transitions"]-final["proposal_reviews"],
        "admissions": dict(events),
    }
    for key, value in evidence.items():
        if reference[key] != value:
            raise ValueError(f"common-clock archival {key} disagrees")
    timing = _single_timing("current chronological R7 dense common-clock reconstruction",
                            forecast_ns, update_ns, len(cases), commission)
    return initial, final, timing


def _ftrl_state(keys, calls, reads, updates):
    # The original stores (n,z,w) as Python floats in a dictionary by tag.
    # Keys only accumulate, so the current lower bound also bounds peak from below.
    return {"forecast_calls": calls, "update_calls": calls, "forecast_tag_reads": reads,
            "update_tags": updates, "state_keys": keys, "state_numeric_values": 3*keys,
            "state_numeric_payload_lower_bound_bytes": 3*8*keys,
            "bytes_scope": "float64 values only; dictionary, keys, tuples and Python object overhead excluded"}


def load_controls(stream, warm_tree, cases):
    """Return per-case issued control probabilities and separate costs, timings, receipts.

    cases is a sequence of (datetime, base, bits, label, warm route, 1-based
    local visit) from the round-seven chronological source adapter.
    """
    if stream not in BEST_ARM:
        raise ValueError(f"unknown stream: {stream}")
    prior = _archive(RESULTS)["streams"][stream]
    timing_archive = _archive(TIMES)
    clocks = timing_archive["streams"][stream]
    common = _archive(COMMON)["streams"][stream]
    ftrl = _archive(FTRL)["streams"][stream]
    n = len(cases)
    if n != prior["n"] or n != common["cases"] or n != ftrl["deployment"]["n"]:
        raise ValueError("historical control deployment length disagrees")
    path = R7 / "evaluation/ledgers" / (stream+".csv.gz")
    issued = _ledger(path, prior["ledger_sha256"], prior["warm_n"], cases)
    initial, final, timing = {}, {}, {}
    for arm, (original, _) in ARCHIVED.items():
        if original != "ftrl":
            initial[arm] = prior["initial"][original]
            final[arm] = prior["final"][original]
            timing[arm] = {"source": "archived round-seven three rotated passes", "passes": 3,
                           **clocks["calls"][original]}
    shared = prior["shared_work"]
    initial["prior_ftrl"] = _ftrl_state(ftrl["warmup"]["ftrl_keys"], 0, 0, 0)
    final["prior_ftrl"] = _ftrl_state(ftrl["deployment"]["ftrl_final_keys"], n,
                                      shared["deployment_ftrl_tag_reads"], shared["deployment_ftrl_tag_updates"])
    ft = clocks["shared_ftrl_and_warm_ns"]
    timing["prior_ftrl"] = _single_timing("archived round-seven shared FTRL pass",
                                          ft["deployment_ftrl_forecast"], ft["deployment_ftrl_update"], n,
                                          ft["warm_ftrl_forecast"]+ft["warm_ftrl_update"])
    ref = common["arms"]["dense"]
    initial[DENSE], final[DENSE], timing[DENSE] = _replay_dense(warm_tree, cases, issued, ref)
    totals = {}
    for arm in PRIOR_ARMS:
        total = math.fsum(-math.log(row[arm]) if case[3] else -math.log1p(-row[arm])
                          for case, row in zip(cases, issued, strict=True))
        expected = ref["loss_nats"] if arm == DENSE else prior["loss_nats"][ARCHIVED[arm][0]]
        if not math.isclose(total, expected, rel_tol=0., abs_tol=1e-8):
            raise ValueError(f"{arm} loss disagrees with historical sum: {total} vs {expected}")
        totals[arm] = total
    return issued, {
        "best_arm": BEST_ARM[stream], "n": n, "loss_nats": totals, "initial": initial, "final": final,
        "timing": timing, "timing_platform_r7": timing_archive["platform"],
        "shared_work": shared,
        "receipts": {**RECEIPTS, str(path.relative_to(COORD)): prior["ledger_sha256"],
                     "dense_probability_digest_in_route_order": ref["probability_digest_in_route_order"],
                     "round7_common_clock_source_hashes": _archive(COMMON)["sha256"]},
    }
