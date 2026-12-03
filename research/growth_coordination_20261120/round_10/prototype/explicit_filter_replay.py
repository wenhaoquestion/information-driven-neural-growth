"""Supplemental native replay of both inherited schedules on the explicit full dictionary."""
import argparse
from concurrent.futures import ProcessPoolExecutor
from datetime import datetime, timezone
import hashlib
import importlib.util
from itertools import combinations
import json
import os
from pathlib import Path
import platform
from statistics import mean
from time import perf_counter_ns

import numpy as np

from nomination_head import commission


HERE = Path(__file__).resolve().parent
ROOT = HERE.parents[3]
RESULTS = HERE / "results"
RECEIPT = RESULTS / "explicit_filter_replay.json"
MODES = ("lex64", "early")
TARGET_BYTES = 1056
BYTE_FIELDS = ("dictionary_id_bytes", "state_array_bytes", "peak_state_array_bytes")
spec = importlib.util.spec_from_file_location("round9_scorer_for_replay", HERE.parents[1] / "round_09/prototype/study.py")
legacy = importlib.util.module_from_spec(spec)
spec.loader.exec_module(legacy)


def sha_file(path):
    with path.open("rb") as f:
        return hashlib.file_digest(f, "sha256").hexdigest()


def sha_array(values, dtype):
    return hashlib.sha256(values.astype(dtype, copy=False).tobytes()).hexdigest()


def native(value):
    return json.loads(json.dumps(value, allow_nan=False))


def pin(controlled):
    for filename in ("freeze.json", "model_lock.json"):
        for path, expected in json.loads((HERE / filename).read_text())["sha256"].items():
            assert sha_file(ROOT / path) == expected, f"changed frozen source {path}"
    assert controlled["freeze_sha256"] == sha_file(HERE / "freeze.json")
    assert tuple(controlled["seeds"]) == tuple(range(91000, 91024))
    assert len(controlled["laws"]) == 5 and controlled["width"] == 12
    ledgers = {name: sha_file(RESULTS / name) for name in controlled["ledgers"]}
    assert ledgers == controlled["ledgers"]
    return dict(
        scope="Supplement after original controlled results. Re-execute the two inherited native heads with "
              "an explicitly materialized lexicographic list of all 66 Walsh-eligible pairs, on every saved "
              "input path. Compare pre-label forecast, logit, active nominee, shadow forecast, complete test "
              "events, final window, and initial/final work to the original implicit-schedule records.",
        script_sha256=sha_file(Path(__file__).resolve()), model_lock_sha256=sha_file(HERE / "model_lock.json"),
        study_freeze_sha256=controlled["freeze_sha256"], controlled_sha256=sha_file(RESULTS / "controlled.json"),
        ledger_sha256=ledgers, allowed_differences=list(BYTE_FIELDS), expected_delta_bytes=TARGET_BYTES,
    )


def compare_work(actual, reference):
    actual = native(actual)
    assert actual.keys() == reference.keys()
    delta = {key: actual[key] - reference[key] for key in BYTE_FIELDS}
    assert delta == dict.fromkeys(BYTE_FIELDS, TARGET_BYTES), delta
    for key, original in reference.items():
        if key not in BYTE_FIELDS:
            assert actual[key] == original, key
    return actual


def replay_law(job):
    law, seeds, policies, search, cut = job
    per_seed = {}
    with np.load(RESULTS / (law + ".npz"), allow_pickle=False) as ledger:
        for golden in seeds:
            seed = golden["seed"]
            prefix = f"seed_{seed}_"
            masks = ledger[prefix + "feature_masks"]
            features = ((masks[:, None] >> np.arange(12, dtype=np.uint16)) & 1).astype(np.uint8)
            base = ledger[prefix + "bases"]
            y = ledger[prefix + "labels"]
            serialized = np.empty(len(y), dtype=[("base", ">f8"), ("bits", "u1", (12,)), ("label", "u1")])
            serialized["base"], serialized["bits"], serialized["label"] = base, features, y
            assert sha_array(serialized, serialized.dtype) == golden["input_sha256"]
            warm = list(zip([0] * cut, base[:cut].tolist(), features[:cut], y[:cut].tolist(), strict=True))
            rows = list(zip(base[cut:].tolist(), features[cut:], y[cut:].tolist(), strict=True))
            n = len(rows)
            assert len(warm) == 384 and n == 12288
            stored = {key: ledger[prefix + key] for key in ("probabilities", "parent_logits", "probe_ids",
                                                             "shadow_probabilities", "log_e4", "log_e5")}
            by_mode = {}
            for mode in MODES:
                t0 = perf_counter_ns()
                dictionary = {0: list(combinations(range(12), 2))}
                t1 = perf_counter_ns()
                head = commission(12, (0,), warm, mode, allowed_pairs=dictionary)
                t2 = perf_counter_ns()
                dictionary_ns, warm_ns = t1 - t0, t2 - t1
                assert head._tables[0].nbytes == TARGET_BYTES
                assert np.array_equal(head._tables[0], dictionary[0])
                ids = {pair: k for k, pair in enumerate(dictionary[0])}
                initial = compare_work(head.accounting(), golden["policies"][mode]["initial_work"])
                forecasts, logits = np.empty(n), np.empty(n)
                shadows, probes = np.full(n, np.nan), np.full(n, -1, dtype=np.int16)
                events = []
                forecast_ns = update_ns = 0
                for i, (q, bits, label) in enumerate(rows):
                    t0 = perf_counter_ns()
                    p, ticket = head.forecast(0, q, bits)
                    forecast_ns += perf_counter_ns() - t0
                    forecasts[i], logits[i] = p, ticket.eta
                    if ticket.candidate_pair is not None:
                        shadows[i], probes[i] = ticket.shadow_probability, ids[ticket.candidate_pair]
                    t0 = perf_counter_ns()
                    head.update(0, q, bits, label, ticket)
                    update_ns += perf_counter_ns() - t0
                    event = head.last_test
                    if event is not None and event["step"] == i + 1:
                        events.append(dict(start=event["start_route_visit"], end=event["route_visit"],
                                           age=event["age"], pair=list(event["pair"]), outcome=event["status"],
                                           log_e4=event["log_e4"], log_e5=event["log_e5"]))
                k = search.index(mode)
                # The frozen scorer enriches abandoned events with a 64-visit counterfactual on the
                # saved serving path. Reconstruct these diagnostics from the replayed path as well.
                window = head.window(0)
                partial, log4, log5 = legacy.score_search_tests(mode, events, probes, shadows, forecasts,
                    logits, y[cut:], features[cut:], window)
                paths = {"probabilities": (forecasts, policies.index(mode), ">f8"),
                         "parent_logits": (logits, k, ">f8"), "shadow_probabilities": (shadows, k, ">f8"),
                         "probe_ids": (probes, k, ">i2"), "log_e4": (log4, k, ">f8"),
                         "log_e5": (log5, k, ">f8")}
                fingerprints = {}
                for field, (actual, idx, dtype) in paths.items():
                    assert actual.astype(dtype).tobytes() == stored[field][idx].astype(dtype).tobytes(), field
                    fingerprints[field] = sha_array(actual, dtype)
                assert fingerprints["probabilities"] == golden["policies"][mode]["forecast_sha256"]
                assert events == golden["search"][mode]["tests"]
                assert partial == golden["search"][mode]["partial"]
                assert native(window) == golden["search"][mode]["final_window"]
                work = compare_work(head.accounting(), golden["policies"][mode]["work"])
                events_hash = hashlib.sha256(json.dumps(events, sort_keys=True,
                                                         separators=(",", ":")).encode()).hexdigest()
                by_mode[mode] = dict(input_sha256=golden["input_sha256"], paths_sha256=fingerprints,
                                     closed_test_events=len(events), events_sha256=events_hash,
                                     final_window=native(head.window(0)), initial_work=initial, work=work,
                                     native_elapsed_ns=dict(caller_dictionary=dictionary_ns, commission=warm_ns,
                                                            forecast=forecast_ns, update=update_ns))
            per_seed[str(seed)] = by_mode
    metrics = {}
    for mode in MODES:
        runs = [row[mode] for row in per_seed.values()]
        timings = [r["native_elapsed_ns"] for r in runs]
        metrics[mode] = dict(
            pairs=66, rows_verified=sum(r["work"]["forecast_calls"] for r in runs),
            events_verified=sum(r["closed_test_events"] for r in runs),
            mean_caller_dictionary_us=mean(t["caller_dictionary"] for t in timings) / 1000,
            mean_native_commission_ms=mean(t["commission"] for t in timings) / 1e6,
            mean_native_forecast_us_per_visit=mean(t["forecast"] for t in timings) / (n * 1000),
            mean_native_update_us_per_visit=mean(t["update"] for t in timings) / (n * 1000),
            mean_final_state_array_bytes=mean(r["work"]["state_array_bytes"] for r in runs),
            mean_peak_state_array_bytes=mean(r["work"]["peak_state_array_bytes"] for r in runs),
        )
    print(f"Verified both explicit schedules on {len(per_seed)} {law} paths.", flush=True)
    return law, dict(seeds=per_seed, summary=metrics)


def publish(content):
    temp = RECEIPT.with_suffix(".tmp")
    temp.write_text(json.dumps(content, separators=(",", ":"), allow_nan=False) + "\n")
    os.replace(temp, RECEIPT)


def main():
    parser = argparse.ArgumentParser()
    parser.add_argument("stage", choices=("pin", "amend", "run"))
    parser.add_argument("--workers", type=int, default=5)
    args = parser.parse_args()
    controlled = json.loads((RESULTS / "controlled.json").read_text())
    identity = pin(controlled)
    if args.stage == "pin":
        if RECEIPT.exists():
            assert json.loads(RECEIPT.read_text())["pin"] == identity
            return
        publish(dict(status="PINNED", pinned_utc=datetime.now(timezone.utc).isoformat(), pin=identity))
        print("Pinned supplemental script and all original ledgers before replay.")
        return
    prior = json.loads(RECEIPT.read_text())
    if args.stage == "amend":
        assert prior["status"] == "PINNED" and "amendment" not in prior
        first = prior["pin"]
        assert first["script_sha256"] == "dd12095499707ffdde1a289ffe2a33185803ef9e59eb43f72c3f4a343655f971"
        assert {key for key in identity if identity[key] != first[key]} == {"script_sha256"}
        reason = ("Initial replay stopped while comparing native closure records to registered early records "
                  "enriched with two counterfactual fields. The revised verifier calls the frozen Round 9 "
                  "event scorer, compares the enriched records and partial windows, and checks both complete "
                  "log-evidence arrays bit for bit. The two numerical heads, inputs and work comparisons are unchanged.")
        publish(dict(status="PINNED", pinned_utc=datetime.now(timezone.utc).isoformat(), pin=identity,
                     amendment=dict(first_pinned_utc=prior["pinned_utc"], first_pin=first, reason=reason)))
        print("Pinned verifier amendment before restarting the supplemental replay.")
        return
    assert prior["pin"] == identity and args.workers >= 1
    jobs = [(law, controlled["conditions"][law]["seeds"], controlled["policies"],
             controlled["search_policies"], controlled["warm"]) for law in controlled["laws"]]
    with ProcessPoolExecutor(max_workers=args.workers) as pool:
        conditions = dict(pool.map(replay_law, jobs))
    assert pin(controlled) == identity
    publish(dict(status="PASS", pinned_utc=prior["pinned_utc"], finished_utc=datetime.now(timezone.utc).isoformat(),
                 amendment=prior.get("amendment"),
                 pin=identity, supplemental=True, workers=args.workers, python=platform.python_version(),
                 numpy=np.__version__, platform=platform.platform(), conditions=conditions,
                 timing_scope="Per path, native warm commission, forecast and update calls timed separately with "
                              "perf_counter_ns. Caller full-dictionary construction is timed separately. Each "
                              "worker processes one law at a time; elapsed calls include clock overhead and "
                              "concurrent load. Reference comparisons, ledger decoding and output I/O are untimed."))
    print(f"Verified both explicit schedules on {sum(len(x['seeds']) for x in conditions.values())} paths.")


if __name__ == "__main__":
    main()
