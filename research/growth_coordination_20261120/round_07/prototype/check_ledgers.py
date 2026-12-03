"""Verify saved probabilities, source streams and policy accounting without running a model."""

from contextlib import ExitStack
import hashlib
import json
import math
from pathlib import Path
import random
from statistics import mean

import numpy as np


HERE = Path(__file__).resolve().parent
PROJECT = HERE.parents[3]
CHECKS = HERE.parent / "checks"
SEEDS = range(90700, 90732)
CONDITIONS = ("lasting", "recurring", "stationary", "recurring_phase")
J, WARM, T, B = 16, 384, 16384, 64
STARTS = np.array([2701, 5438, 8175, 10912, 13649])
PHASE_NAMES = ("warm_law", "A", "B", "C", "D", "A_return")
MAIN = ("dense_share", "square_share")


def digest(path):
    with path.open("rb") as stream:
        return hashlib.file_digest(stream, "sha256").hexdigest()


def read(path):
    return json.loads(path.read_text())


def require_close(actual, recorded, tolerance=1e-8):
    error = abs(actual-recorded)
    if not error <= tolerance:
        raise AssertionError((actual, recorded, error))
    return error


def raw_source(seed):
    """Independent raw draws, performed once per seed for all four saved conditions."""
    rng = random.Random(seed)
    ids = list(range(J))
    random.Random(seed+1_000_000).shuffle(ids)
    raw = np.empty((WARM+T, J), np.uint8)
    logits = np.empty(WARM+T)
    uniforms = np.empty(WARM+T)
    for t in range(WARM+T):
        raw[t] = [rng.getrandbits(1) for _ in range(J)]
        logits[t] = (.4 if rng.getrandbits(1) else -.4)
        uniforms[t] = rng.random()
    masks = raw.astype(np.uint32) @ (1 << np.arange(J))
    q = np.array([1/(1+math.exp(-x)) for x in logits])
    calm = logits + .65*(2*raw[:, ids[0]].astype(int)-1)
    return ids[:5], raw, masks, q, calm, uniforms


def spells(condition, phase_shift):
    """Evaluate each visit's circular index, then find contiguous labeled intervals."""
    t = np.arange(T)
    clock = 1 + ((t + phase_shift) % T)
    regimes = np.searchsorted(STARTS, clock, side="right")
    if condition == "lasting":
        regimes = np.minimum(1, regimes)
    if condition == "stationary":
        regimes.fill(0)
    edges = np.r_[0, np.flatnonzero(np.diff(regimes))+1, T]
    rows = [(int(a+1), int(b), int(regimes[a])) for a,b in zip(edges[:-1],edges[1:])]
    return regimes, rows


def verify_inputs(ledger, row, source, condition, reference, independent_additive):
    ids, bits, mask, q, calm, uniforms = source
    seed = row["seed"]
    prefix = f"seed_{seed}_"
    phase = 512*(seed-90700) if condition == "recurring_phase" else 0
    assert row["phase_offset"] == phase
    assert ids == [row["anchor"], *row["A_B_C_D"]] == reference["warm_A_B_C_D"]
    assert np.array_equal(ledger[prefix+"feature_masks"], mask)
    assert np.array_equal(ledger[prefix+"bases"], q)
    phases, runs = spells(condition, phase)
    feature_ids = np.asarray([-1, *ids[1:], ids[1]])
    current = feature_ids[phases]
    eta = calm.copy()
    active = np.flatnonzero(current >= 0)
    eta[WARM+active] += 1.8*(2*bits[WARM+active, current[active]].astype(int)-1)
    target = (uniforms < (1 / (1+np.exp(-eta)))).astype(np.uint8)
    assert np.array_equal(target, ledger[prefix+"labels"])
    stream = np.column_stack((q.astype(">f8").view(np.uint8).reshape(-1, 8), bits, target))
    h = hashlib.sha256(stream.tobytes()).hexdigest()
    warm_h = hashlib.sha256(stream[:WARM].tobytes()).hexdigest()
    assert warm_h == row["warm_sha256"] == reference["warm_sha256"]
    assert h == row["input_sha256"]
    if independent_additive:
        assert h == reference["conditions"][condition]["input_sha256"]
    assert row["input_dictionary_bits_materialized"] == J*(T+WARM)
    assert row["warm_bank"]["candidate_updates"] == J*WARM
    return target[WARM:], runs, current


def primary_work(policy, mode):
    """Reconstruct a pre-forecast roster trace from the recorded admissions alone."""
    ranks = list(policy["initial_served"])
    assert len(set(ranks)) == len(ranks) == 3
    entered = {i: 1-WARM for i in ranks}
    # Matrix rows are the label counts incorporated in each resident BEFORE forecasting.
    ages = np.full((T,J), -1, dtype=np.int32)
    probes = np.full(T, -1, dtype=np.intp)
    events = iter(policy["admissions"])
    after = next(events, None)
    reviews = promotions = 0
    row_numbers = np.arange(1, T+1)
    for blk in range(T//B):
        first = blk*B + 1
        stop = first+B-1
        for i in ranks:
            ages[first-1:stop, i] = row_numbers[first-1:stop] - entered[i]
        sweep_no, candidate = divmod(blk, J)
        active = mode == "dense_share" or math.isqrt(sweep_no)**2 == sweep_no
        if active and candidate not in ranks:
            reviews += 1
            probes[first-1:stop] = candidate
        if after is not None and after["step"] <= stop:
            assert active and candidate not in ranks
            assert after["step"] == stop == after["route_visit"]
            assert after["route"] == 0 and after["incoming"] == candidate
            removed = after["outgoing"]
            ranks[ranks.index(removed)] = candidate
            del entered[removed]
            entered[candidate] = stop + 1 - B
            promotions += 1
            after = next(events, None)
    assert after is None and ranks == policy["final_served"]
    w = policy["work"]
    nprobes = int((probes>=0).sum())
    assert reviews == w["proposal_reviews"] == w["share_transitions"]
    assert promotions == w["promotions"]
    assert nprobes == B*reviews == w["proposal_forecasts"] == w["proposal_updates"]
    assert 3*T == int((ages>=0).sum()) == policy["resident_feature_visits"]
    assert 3*T+nprobes == w["candidate_forecasts"] == w["candidate_updates"]
    assert w["forecast_candidate_bit_reads"] == w["update_candidate_bit_reads"] == 3*T+nprobes
    assert 3*T+nprobes == policy["batch_source_feature_gathers"]
    return ages, probes, 3*T+nprobes


def verify_spells(policy, mode, condition, row, runs, current, losses, ages, probes):
    recorded = policy["episodes"]
    assert len(runs) == len(recorded)
    max_error = 0.
    spell_counts = dict(active=0, missed=0, returned=0)
    for (lo, hi, code), ep in zip(runs, recorded, strict=True):
        assert (lo,hi,PHASE_NAMES[code]) == (ep["start"],ep["end"],ep["name"])
        sl = slice(lo-1, hi)
        difference = require_close(math.fsum(losses[sl]), ep["loss_nats"])
        max_error = max(max_error,difference)
        if condition == "recurring_phase":
            offset = row["phase_offset"]
            clock = 1+((lo-1+offset)%T)
            clock_end = 1+((hi-1+offset)%T)
            assert ep["left_censored"] == (lo==1 and clock not in [1,*STARTS])
            assert ep["right_censored"] == (hi==T and clock_end not in [*(STARTS-1),T])
        if code == 0:
            assert ep["feature"] is None
            continue
        j = int(current[lo-1])
        assert ep["feature"] == j and np.all(current[sl]==j)
        vs = np.flatnonzero(ages[sl,j]>=0)
        missed = len(vs)==0
        first = None if missed else lo+int(vs[0])
        assert (ep["missed"], ep["first_served_visit"], ep["served_at_onset"]) == (missed,first,first==lo)
        assert ep["delay_labels"] == (None if missed else first-lo)
        assert ep["model_observations_at_first_service"] == (None if missed else int(ages[first-1,j]))
        spell_counts["active"] += 1
        spell_counts["missed"] += missed
        if condition == "recurring" and ep["name"] == "A_return":
            end_A = STARTS[1]-1
            assert ep["served_at_first_A_last_forecast"] == (ages[end_A-1,j]>=0)
            continuous = bool(np.all(ages[end_A-1:lo,j]>=0))
            assert ep["continuous_from_first_A_last_forecast"] == continuous
            assert ep["age_at_return_if_already_served"] == (None if first!=lo else int(ages[lo-1,j]))
            spell_counts["returned"] += continuous
        if "true_feature_window_overlaps" in ep:
            windows = ep["true_feature_window_overlaps"]
            expected = [start for s in range(T//(B*J))
                        if mode=="dense_share" or math.isqrt(s)**2==s
                        for start in [s*J*B+j*B+1] if start <= hi and start+B-1 >= lo]
            assert expected == [w["slot_start"] for w in windows]
            for start, w in zip(expected,windows,strict=True):
                end = start+B-1
                inside = slice(max(start,lo)-1,min(end,hi))
                assert w["slot_end"] == end and w["overlap_visits"] == inside.stop-inside.start
                assert w["skipped_resident"] == (ages[start-1,j]>=0)
                assert w["charged_probe_visits"] == int((probes[inside]==j).sum())
    return max_error, spell_counts


def main():
    results = read(HERE/"results.json")
    freeze = read(HERE/"freeze.json")
    assert digest(HERE/"freeze.json") == results["freeze_sha256"]
    for f,h in freeze["sha256"].items():
        assert digest(PROJECT/f)==h, f
    control = read(CHECKS/"additive_results.json")
    external = {seed["seed"]:seed for seed in control["seeds"]}
    control_files = (CHECKS/"additive_control.py", CHECKS/"additive_protocol.md",
                     HERE.parents[1]/"round_06/checks/fixed_additive.py")
    assert {p.name:digest(p) for p in control_files} == control["source_sha256"]
    assert set(external) == set(results["seeds"]) == set(SEEDS)
    assert set(results["conditions"]) == set(CONDITIONS)
    fields = ("bases", "feature_masks", "labels", "probabilities")
    expected_members = {f"seed_{s}_{k}" for s in SEEDS for k in fields}
    joined = totals = preg = 0
    loss_error = phase_error = joined_error = 0.
    debug = {c:dict(losses=[],work=[],active_spells=0,missed_active_spells=0) for c in CONDITIONS}
    with ExitStack() as handles:
        lod = {}
        for c in CONDITIONS:
            path = HERE/f"{c}_ledger.npz"
            assert digest(path)==results["ledgers"][path.name]
            lod[c] = handles.enter_context(np.load(path,allow_pickle=False))
            assert set(lod[c].files)==expected_members
        for idx, seed in enumerate(SEEDS):
            src = raw_source(seed)
            for c in CONDITIONS:
                ref = external[seed]
                d = results["conditions"][c]
                row = d["seeds"][idx]
                assert row["seed"]==seed and row["condition"]==c
                y,runs,current = verify_inputs(lod[c],row,src,c,ref,c!="recurring_phase")
                issued = lod[c][f"seed_{seed}_probabilities"]
                arms = d["policies"]
                assert list(row["policies"])==arms and issued.shape==(len(arms),T)
                assert np.all((issued>0)&(issued<1))
                pair = {}; work = {}
                for name,p in zip(arms,issued,strict=True):
                    block = row["policies"][name]
                    forecast_hash = hashlib.sha256(p.astype(">f8").tobytes()).hexdigest()
                    assert forecast_hash==block["forecast_sha256"]
                    loss = -np.log(np.where(y==1,p,1-p))
                    actual = math.fsum(loss)
                    loss_error = max(loss_error,require_close(actual,block["loss_nats"]))
                    if name=="base":
                        assert np.array_equal(p,src[3][WARM:])
                    if name=="additive":
                        other = ref["conditions"][c]
                        assert block["initial_served"]==block["final_served"]==ref["selected"]
                        assert forecast_hash==other["forecast_sha256"]
                        joined_error = max(joined_error,require_close(actual,other["loss_nats"]))
                        joined += 1
                    if name in MAIN:
                        ages,probes,work[name] = primary_work(block,name)
                        e,cs = verify_spells(block,name,c,row,runs,current,loss,ages,probes)
                        phase_error = max(phase_error,e)
                        debug[c]["active_spells"] += cs["active"]
                        debug[c]["missed_active_spells"] += cs["missed"]
                        pair[name]=actual
                        preg += 1
                    totals += 1
                difference = pair["square_share"]-pair["dense_share"]
                saved = work["dense_share"]-work["square_share"]
                primary = d["summary"]["contrasts"]["square_share_minus_dense_share"]["seeds"][idx]
                assert primary["seed"]==seed and primary["avoided_pairs"]==saved>0
                require_close(primary["delta_nats"],difference)
                require_close(primary["extra_nats_per_saved_pair"],difference/saved,1e-11)
                debug[c]["losses"].append(difference)
                debug[c]["work"].append(saved)
    for c,s in debug.items():
        reference = results["conditions"][c]["summary"]["contrasts"]["square_share_minus_dense_share"]
        s["mean_square_minus_dense_nats"] = mean(s.pop("losses"))
        s["mean_pairs_saved"] = mean(s.pop("work"))
        require_close(s["mean_square_minus_dense_nats"], reference["mean_nats"])
        assert s["mean_pairs_saved"]==reference["mean_avoided_pairs"]
        require_close(s["mean_square_minus_dense_nats"]/s["mean_pairs_saved"],
                      reference["nats_per_saved_pair_pooled"],1e-11)
    audit = dict(status="PASS", seeds=len(SEEDS), scenarios_per_seed=4, full_input_reconstructions=128,
                 policy_forecast_vectors=totals, scored_probabilities=T*totals,
                 primary_roster_and_accounting_reconstructions=preg, independently_joined_additive_streams=joined,
                 max_absolute_total_loss_difference_nats=loss_error,
                 max_absolute_primary_episode_loss_difference_nats=phase_error,
                 max_absolute_independent_additive_loss_difference_nats=joined_error,
                 primary=debug, verified_frozen_sources=freeze["sha256"],
                 ledger_sha256=results["ledgers"], results_sha256=digest(HERE/"results.json"),
                 freeze_sha256=digest(HERE/"freeze.json"), verifier_sha256=digest(Path(__file__)),
                 independent_additive_receipt_sha256=digest(CHECKS/"additive_results.json"))
    (HERE/"ledger_verification.json").write_text(json.dumps(audit,indent=2,allow_nan=False)+"\n")
    print(f"Verified {totals*T:,} probabilities, {preg} primary work/episode traces and {joined} additive runs.")


if __name__ == "__main__":
    main()
