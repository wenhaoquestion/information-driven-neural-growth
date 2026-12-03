"""Check every issued and settled row prefix from the published Round 18 public ledgers."""

import csv
import gzip
import hashlib
import json
from collections import Counter, defaultdict
from decimal import Decimal, getcontext
from functools import cache
from pathlib import Path

HERE = Path(__file__).resolve().parents[1] / "evaluation"
RECEIPT = "cc626fb2593e22ae796c5772589c8442b3d37a43af1b3f08447a4838e6552355"
ARMS = {"protect01": 14.88, "protect05": 74.4, "protect20": 297.6, "no_reinvest": 74.4}
CLOCKS = {"delayed": 2, "prompt": 1}
ZERO = Decimal(0)
ONE = Decimal(1)
TOL = Decimal("2e-9")
MATERIAL = Decimal("1e-12")


def sha(name):
    with (HERE / name).open("rb") as stream:
        return hashlib.file_digest(stream, "sha256").hexdigest()


@cache
def binary(value):
    return Decimal.from_float(float(value))


@cache
def log_gains(r, m):
    if r == m:
        return ZERO, ZERO
    return ((ONE - m) / (ONE - r)).ln(), (m / r).ln()


def near(left, right):
    assert abs(left - binary(right)) <= TOL, (left, right)


def inputs():
    assert sha("execution_receipt.json") == RECEIPT
    receipt = json.loads((HERE / "execution_receipt.json").read_text())
    for lock in ("protocol_lock", "implementation_lock"):
        assert sha(lock + ".json") == receipt[lock + "_sha256"]
    for name in ("panels.csv.gz", "row_liabilities.csv.gz", "issues.jsonl.gz"):
        assert sha(name) == receipt["sha256"][name]
    records = defaultdict(list)
    with gzip.open(HERE / "issues.jsonl.gz", "rt") as f:
        for line in f:
            rec = json.loads(line)
            records[rec["clock"]].append(rec)
    panels = defaultdict(list)
    warm = Counter()
    with (
        gzip.open(HERE / "panels.csv.gz", "rt") as f,
        gzip.open(HERE / "row_liabilities.csv.gz", "rt") as h,
    ):
        liabilities = csv.DictReader(h)
        for row in csv.DictReader(f):
            clock, block = row["clock"], int(row["block"])
            if row["phase"] == "warm":
                assert block < 48 and all(
                    row["p_" + a] == row["p_reference"] for a in ("proposal", *ARMS)
                )
                warm[clock] += 1
                continue
            assert row["phase"] == "scored" and 48 <= block < 56
            liability = next(liabilities)
            key = ("clock", "block", "month", "timestamp", "direction")
            assert all(row[k] == liability[k] for k in key)
            r, p = (binary(row["p_" + a]) for a in ("reference", "proposal"))
            assert r == binary(liability["reference"]) and p == binary(liability["proposal"])
            outcome = None if row["y"] == "" else int(row["y"])
            values = {}
            for arm in ARMS:
                m = binary(row["p_" + arm])
                assert ZERO < min(r, p) <= m <= max(r, p) < ONE
                gains = log_gains(r, m)
                values[arm] = (
                    m,
                    -min(gains),
                    binary(liability["w_" + arm]),
                    None if outcome is None else gains[outcome],
                )
            panels[clock, block].append((r, p, values))
        assert next(liabilities, None) is None
    assert warm == {clock: 70112 for clock in CLOCKS}
    assert set(records) == set(CLOCKS)
    return records, panels


def replay(clock, arm, records, panels):
    delay = CLOCKS[clock]
    budget = binary(ARMS[arm])
    count = Counter()
    pending = {}
    material_exposures = []
    floor = minimum = known = missing = missing_quote = discarded = ZERO
    peak_pending = quote_error = min_completed = completed = ZERO
    at_min = ("initial", 0, 0.0, 0.0, 0.0)
    for rec in records:
        block, due = rec["block"], rec["due"]
        if rec["kind"] == "issue":
            assert due == (block - delay if block >= delay else None)
        else:
            assert rec["kind"] == "terminal" and block == due and 56 - delay <= due < 56
        events = []
        if due is not None:
            events.append(("release", due, rec["mix_release"][arm]))
        if rec["kind"] == "issue":
            events.append(("issue", block, rec["wrappers"][arm]))
        for stage, origin, note in events:
            assert note["stage"] == stage and note["block_id"] == origin
            if origin < 48:
                assert note["reservation"] == 0
                continue
            rows = panels[clock, origin]
            assert note["row_count"] == len(rows) and binary(note["budget"]) == budget
            if stage == "issue":
                lam = note["exposure"]
                assert 0 <= lam <= 1
                exposure_group = "full" if lam == 1 else "zero" if lam == 0 else "partial"
                count[exposure_group] += 1
                emitted = paid = ZERO
                materially_changed = False
                for r, p, values in rows:
                    m, adverse, quote, gain = values[arm]
                    quote_error = max(quote_error, adverse - quote)
                    emitted += adverse
                    paid += quote
                    floor -= adverse
                    assert floor >= -budget
                    count["issue_prefixes"] += 1
                    count["identical_positive"] += int(m == r and lam > 0)
                    count["structural_ties"] += int(r == p)
                    distance = abs(m - r)
                    size = (
                        "equal" if distance == 0 else "material" if distance > MATERIAL else "tiny"
                    )
                    count[exposure_group + "_" + size + "_rows"] += 1
                    materially_changed |= distance > MATERIAL
                    count["material"] += int(distance > MATERIAL)
                    count["tiny"] += int(ZERO < distance <= MATERIAL)
                    count["full_ties"] += int(lam == 1 and m == r)
                    # Independent finished-history check in the original issue order.
                    completed += gain if gain is not None else -adverse
                    min_completed = min(min_completed, completed)
                    assert completed >= -budget
                assert origin not in pending
                pending[origin] = emitted, paid
                count["full_identical_months"] += int(lam == 1 and emitted == ZERO)
                count["positive_material_months"] += int(lam > 0 and materially_changed)
                if materially_changed:
                    material_exposures.append((rec["month"], lam))
                near(paid, note["reservation"])
            else:
                emitted, paid = pending.pop(origin)
                near(paid, note["reservation"])
                settled_gain = short = short_quote = ZERO
                for _, _, values in rows:
                    _, adverse, quote, gain = values[arm]
                    if gain is None:
                        short += adverse
                        short_quote += quote
                        count["missing"] += 1
                    else:
                        assert gain >= -adverse
                        floor += gain + adverse
                        settled_gain += gain
                    assert floor >= -budget
                    count["release_prefixes"] += 1
                known += settled_gain
                missing += short
                missing_quote += short_quote
                near(short_quote, note["missing_charge"])
                near(settled_gain, note["realized_gain"])
                near(settled_gain - short_quote, note["pessimistic_gain"])
                if arm == "no_reinvest":
                    discarded += max(ZERO, settled_gain - short_quote)
            unresolved = sum((w for w, _ in pending.values()), ZERO)
            unpaid = sum((q for _, q in pending.values()), ZERO)
            peak_pending = max(peak_pending, unresolved)
            assert abs(floor - (known - missing - unresolved)) <= Decimal("1e-45")
            near(unpaid, note["outstanding_after"])
            near(budget + known - missing_quote - discarded - unpaid, note["free_after"])
            if floor < minimum:
                minimum = floor
                at_min = (stage, origin, float(known), float(missing), float(unresolved))
    assert not pending and abs(completed - floor) < Decimal("1e-45")
    assert count["issue_prefixes"] == count["release_prefixes"] == 11662
    assert count["full"] + count["zero"] + count["partial"] == 8
    assert quote_error < Decimal("1e-12")
    return (
        clock,
        arm,
        float(budget),
        float(minimum),
        at_min,
        float(floor),
        float(missing),
        float(peak_pending),
        float(min_completed),
        float(discarded),
        float(quote_error),
        material_exposures,
        dict(count),
    )


if __name__ == "__main__":
    getcontext().prec = 60
    events, original = inputs()
    print(
        "clock, arm, budget, minimum gain floor, event, terminal floor, missing charge, peak pending charge,"
        " minimum eventual prefix gain, clipped gains, greatest row underquote, material-issue weights, counts"
    )
    for clock in CLOCKS:
        for arm in ARMS:
            print(*replay(clock, arm, events[clock], original), sep=" | ")
    print("execution receipt SHA-256", sha("execution_receipt.json"))
