"""Mask archived complete Elliott Bay pairs on the actually used R19 grow/root shadows."""

from collections import Counter, defaultdict
import csv
from functools import lru_cache
import gzip
import hashlib
from itertools import groupby
import json
import math
from pathlib import Path

HERE = Path(__file__).resolve().parent
BASE = HERE.parents[1] / "round_19/evaluation"
ARMS = ("grow", "root")
CLOCKS = ("delayed", "prompt")
SCORES = ("full", "observed", "complete_only")
STATES = ("00", "10", "01", "11")
T = math.log(10)
TOL = 1.0e-12


def sha(p):
    with p.open("rb") as f:
        return hashlib.file_digest(f, "sha256").hexdigest()


@lru_cache(maxsize=None)
def mask(day):
    byte = hashlib.sha256(("R20-public-outage|" + day).encode()).digest()[0]
    return "both" if byte < 64 else "north" if byte < 160 else "south"


def signed(x):
    return "positive" if x > TOL else "negative" if x < -TOL else "zero"


def barrier(x):
    return "upper" if x >= T else "lower" if x <= -T else "inside"


def history_outcome(stages, which, original):
    for i, x in enumerate(stages, 1):
        b = barrier(x["cumulative"][which])
        if b != "inside":
            return dict(stage=i, reason=b, terminal=x["terminal"])
    last = stages[-1]
    if len(stages) == 4:
        return dict(stage=4, reason="horizon", terminal=last["terminal"])
    if last["terminal"] and not original["discarded_issue_ids"]:
        return dict(stage=len(stages), reason="terminal_censored", terminal=True)
    return dict(
        stage=len(stages),
        reason="unresolved_after_original_stop",
        terminal=last["terminal"],
    )


def stats(values):
    # Each item is a pair of log likelihood ratio gains on the same artificially hidden row.
    n = len(values)
    known = math.fsum(a for a, b in values)
    measured = math.fsum(b for a, b in values)
    residual = math.fsum(a - b for a, b in values)
    return dict(
        rows=n,
        full_gain=known,
        one_meter_gain=measured,
        missing_conditional_gain=residual,
        mean_missing_conditional_gain=residual / n if n else None,
        opposite_nonzero_row_sign=sum(
            {signed(a), signed(b)} == {"positive", "negative"} for a, b in values
        ),
        different_row_sign_including_zero=sum(
            signed(a) != signed(b) for a, b in values
        ),
        full_signs=dict(Counter(signed(a) for a, b in values)),
        one_meter_signs=dict(Counter(signed(b) for a, b in values)),
        conditional_signs=dict(Counter(signed(a - b) for a, b in values)),
    )


def compare_prefix(stages, a, b):
    counts = Counter(prefixes=len(stages))
    both_open = True
    for x in stages:
        u, v = (x["cumulative"][k] for k in (a, b))
        su, sv = signed(u), signed(v)
        bu, bv = barrier(u), barrier(v)
        counts["different_sign"] += su != sv
        counts["opposite_nonzero_sign"] += {su, sv} == {"positive", "negative"}
        counts["different_barrier_status"] += bu != bv
        if both_open:
            counts["prefixes_while_both_open"] += 1
            counts["different_barrier_while_both_open"] += bu != bv
            if bu != "inside" or bv != "inside":
                both_open = False
    return counts


def main():
    files = ("issues.jsonl.gz", "bounds_inputs.csv.gz", "shadows.csv.gz")
    receipt = json.loads((BASE / "execution_receipt.json").read_bytes())
    assert receipt["identical_passes"] == 3
    hashes = {f: sha(BASE / f) for f in files}
    assert all(receipt["sha256"][n] == v for n, v in hashes.items())
    hashes.update(
        execution_receipt=sha(BASE / "execution_receipt.json"),
        code=sha(Path(__file__)),
        outage_definition=sha(HERE.parent / "BRIEF.md"),
    )
    labels = {}
    with gzip.open(BASE / "bounds_inputs.csv.gz", "rt", newline="") as fp:
        for r in csv.DictReader(fp):
            t = r["timestamp"]
            assert "2023-01" <= t[:7] <= "2025-12" and t not in labels
            labels[t] = tuple(
                int(r[n]) if r[n] else None for n in ("y_north", "y_south")
            )
    assert len(labels) == 26298
    active = {}
    closures = {}
    discarded = {}
    with gzip.open(BASE / "issues.jsonl.gz", "rt") as fp:
        for line in fp:
            event = json.loads(line)
            for a in ARMS:
                rel = event["release"][a]
                if not rel or not rel["progress"]:
                    continue
                v = rel["progress"]
                o = v["origin"]
                i = v["block_id"]
                c = event["clock"]
                if o < 60:
                    continue
                key = (c, a, o, i)
                target = active if v["used"] else discarded
                assert key not in target and i == event["due"]
                target[key] = dict(
                    **v,
                    release_month=event["month"] if event["kind"] == "issue" else None,
                )
                w = rel["review"]
                if w:
                    assert w["origin"] == o
                    closures[c, a, o] = w
    groups = defaultdict(list)
    sides = defaultdict(list)
    distinct_hidden = defaultdict(set)
    distinct_complete = defaultdict(set)
    counts_by_stream = defaultdict(Counter)
    visited = set()
    peak_err = 0.0
    n_discarded = 0
    with gzip.open(BASE / "shadows.csv.gz", "rt", newline="") as fp:
        keep = (
            r for r in csv.DictReader(fp) if r["arm"] in ARMS and int(r["origin"]) >= 60
        )
        for key, rows in groupby(
            keep,
            key=lambda r: (r["clock"], r["arm"], int(r["origin"]), int(r["block"])),
        ):
            c, a, o, t = key
            if key in discarded:
                n_discarded += sum(1 for _ in rows)
                continue
            assert key in active and key not in visited
            visited.add(key)
            v = active[key]
            raw = {k: [] for k in SCORES}
            n = Counter()
            for r in rows:
                stamp = r["timestamp"]
                yy = labels[stamp]
                n["intended"] += 1
                if None in yy:
                    nat = (
                        "neither"
                        if yy == (None, None)
                        else "north_only"
                        if yy[1] is None
                        else "south_only"
                    )
                    n["excluded_natural_" + nat] += 1
                    continue
                side = mask(stamp[:10])
                n["complete"] += 1
                n[side] += 1
                distinct_complete["all"].add(stamp)
                distinct_complete[c, a].add(stamp)
                z = yy[0] + 2 * yy[1]
                inc = [float(r["inc_" + s]) for s in STATES]
                nom = [float(r["nom_" + s]) for s in STATES]
                full = math.log(nom[z]) - math.log(inc[z])
                n["full_discordant"] += yy[0] != yy[1]
                if side == "both":
                    obs = full
                    comp = full
                    n["kept_discordant"] += yy[0] != yy[1]
                else:
                    ix = 0 if side == "north" else 1
                    bit = yy[ix]
                    legal = tuple(i for i in range(4) if ((i >> ix) & 1) == bit)
                    mi = math.fsum(inc[i] for i in legal)
                    mt = math.fsum(nom[i] for i in legal)
                    obs = math.log(mt) - math.log(mi)
                    comp = 0.0
                    # Independently obtain the held-meter log ratio, conditional on what was visible.
                    hidden = math.log(nom[z] / mt) - math.log(inc[z] / mi)
                    assert abs(hidden - (full - obs)) < 1e-12
                    for sub in ((c, a, side, bit), ("all", "all", side, bit)):
                        sides[sub].append((full, obs))
                    distinct_hidden["all"].add(stamp)
                    distinct_hidden[c, a].add(stamp)
                    n["hidden_discordant"] += yy[0] != yy[1]
                    n["informative_singletons"] += abs(obs) > TOL
                for who, value in zip(SCORES, (full, obs, comp), strict=True):
                    raw[who].append(value)
            assert (
                n["complete"] == v["complete_count"]
                and n["full_discordant"] == v["discordant_count"]
            )
            scores = {k: math.fsum(x) for k, x in raw.items()}
            err = abs(v["gain"] - scores["full"])
            peak_err = max(peak_err, err)
            assert err < 1e-8
            counts_by_stream[c, a].update(n)
            groups[c, a, o].append(
                dict(
                    original_block=t,
                    month=r["month"],
                    index=v["shadow_index"],
                    release_month=v["release_month"],
                    terminal=v["terminal"],
                    counts=dict(n),
                    gain=scores,
                    original_cumulative_gain=v["cumulative_gain"],
                )
            )
    assert visited == set(active) and set(groups) == set(closures)
    summaries = {}
    paired = (
        ("full", "observed"),
        ("complete_only", "observed"),
        ("full", "complete_only"),
    )
    for c in CLOCKS:
        for a in ARMS:
            counts = counts_by_stream[c, a]
            keys = sorted(k for k in groups if k[:2] == (c, a))
            stages = [s for k in keys for s in groups[k]]
            records = []
            prefixes = defaultdict(Counter)
            crosscounts = defaultdict(Counter)
            for k in keys:
                seq = sorted(groups[k], key=lambda s: s["index"])
                for i, s in enumerate(seq):
                    assert s["index"] == i + 1
                    s["cumulative"] = {
                        who: math.fsum(x["gain"][who] for x in seq[: i + 1])
                        for who in SCORES
                    }
                    err = abs(s["cumulative"]["full"] - s["original_cumulative_gain"])
                    peak_err = max(peak_err, err)
                    assert err < 1e-8
                    s["signs"] = {who: signed(x) for who, x in s["cumulative"].items()}
                    s["barriers"] = {
                        who: barrier(x) for who, x in s["cumulative"].items()
                    }
                orig = closures[k]
                decisions = {who: history_outcome(seq, who, orig) for who in SCORES}
                assert (
                    decisions["full"]["reason"] == orig["reason"]
                    and decisions["full"]["stage"] == orig["panels_used"]
                )
                for first, second in paired:
                    key = first + "_vs_" + second
                    prefixes[key].update(compare_prefix(seq, first, second))
                    left, right = decisions[first], decisions[second]
                    crosscounts[key]["same_first_result_and_stage"] += left == right
                    crosscounts[key]["different_first_result_or_stage"] += left != right
                    crosscounts[key]["opposite_upper_lower"] += {
                        left["reason"],
                        right["reason"],
                    } == {"upper", "lower"}
                    crosscounts[key]["right_truncated"] += (
                        right["reason"] == "unresolved_after_original_stop"
                    )
                records.append(
                    dict(
                        origin=k[2],
                        nomination=seq[0]["month"],
                        edit=orig["edit"],
                        original_installed=orig["installed"],
                        original_terminal=orig["terminal"],
                        decisions=decisions,
                        stages=seq,
                    )
                )
            summaries[c + "_" + a] = dict(
                reviews=len(keys),
                used_panels=len(stages),
                counts=dict(counts),
                unique_complete_hours=len(distinct_complete[c, a]),
                unique_hidden_hours=len(distinct_hidden[c, a]),
                total_gain={w: math.fsum(s["gain"][w] for s in stages) for w in SCORES},
                side_and_bit={
                    side + "_" + str(bit): stats(sides[c, a, side, bit])
                    for side in ("north", "south")
                    for bit in (0, 1)
                },
                prefix_comparisons=prefixes,
                first_decision_comparisons=crosscounts,
                reviews_chronological=records,
            )
    result = dict(
        scope="R19 originally used H4 growing/root confirmation rows, 2023–25 scored windows, fixed functions and paths. Natural partials excluded.",
        mask="local-date SHA-256 R20-public-outage|YYYY-MM-DD; first byte <64 both, <160 north, otherwise south",
        gain_sign="positive favors challenger",
        residual_sign="full gain minus one-meter gain on artificially hidden rows",
        sign_zero_tolerance=TOL,
        source_hashes=hashes,
        inputs=dict(
            used_panels=len(active),
            skipped_discarded_panels=len(discarded),
            skipped_discarded_hour_visits=n_discarded,
            unique_naturally_complete_used_hours=len(distinct_complete["all"]),
            unique_artificially_hidden_used_hours=len(distinct_hidden["all"]),
            unique_hidden_local_days=len({s[:10] for s in distinct_hidden["all"]}),
        ),
        maximum_original_evidence_error=peak_err,
        streams=summaries,
        pooled_side_and_bit={
            side + "_" + str(bit): stats(sides["all", "all", side, bit])
            for side in ("north", "south")
            for bit in (0, 1)
        },
    )
    (HERE / "historical_shadow.json").write_text(
        json.dumps(result, indent=2, allow_nan=False) + "\n"
    )
    for k, stream in summaries.items():
        print(
            k,
            stream["reviews"],
            stream["used_panels"],
            stream["total_gain"],
            stream["first_decision_comparisons"]["full_vs_observed"],
        )


if __name__ == "__main__":
    main()
