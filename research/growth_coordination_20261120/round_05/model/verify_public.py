"""Offline audit on synthetic 39/40-count labels and an independently built calendar."""

from collections import Counter
import copy
from datetime import datetime, timedelta, timezone
import hashlib
import json
import math
from pathlib import Path
import random
import sys
from zoneinfo import ZoneInfo


HERE = Path(__file__).resolve().parent
COORD = HERE.parents[1]
APP = COORD.parent / "continuation_20261120/application"
sys.path[:0] = [str(COORD / "round_04/prototype"), str(APP)]
from bank_growth import BankGrowth
from benchmark import OnlineLogistic, location_tags
from branch import CalibratedGrowth
from features import feature_bits
from fixed_bank import FixedBank


NY = ZoneInfo("America/New_York")
UTC = timezone.utc
ARMS = ("ftrl", "frozen", "fixed", "hard", "global", "local")
SEED = 50815


def calendar(year, month):
    """Walk physical UTC hours, then remove every duplicated local hour."""
    start = datetime(year, month, 1, tzinfo=NY)
    end = datetime(year + (month == 12), month % 12 + 1, 1, tzinfo=NY)
    first, stop = start.astimezone(UTC), end.astimezone(UTC)
    physical = [(first + timedelta(hours=k)).astimezone(NY)
                for k in range((stop-first) // timedelta(hours=1))]
    multiplicity = Counter(t.replace(tzinfo=None) for t in physical)
    return [t for t in physical if multiplicity[t.replace(tzinfo=None)] == 1]


def features(t):
    h, m, d = t.hour, t.month, t.weekday()
    work = int(d < 5)
    dtype = 0 if work else 1 if d == 5 else 2
    # Prior counts are unavailable on consecutive hours, too. Seven threshold
    # predicates are false, the missing indicator is true, and the bucket is 8.
    bits = tuple([int(h >= i) for i in range(1, 24)] +
                 [int(m >= i) for i in range(2, 13)] +
                 [work, int(d == 5), int(d == 6)] + [0]*7 + [1])
    tags = ((0,), (1,h), (2,m), (3,dtype), (4,8), (5,h,work), (6,h,8), (7,m,8))
    assert bits == feature_bits(t, bool(work), None)
    assert tags == location_tags(t, bool(work), None)
    return bits, tags


def dates():
    months = [calendar(2024 + (10+k)//12, (10+k)%12 + 1) for k in range(24)]
    return [d for month in months[:12] for d in month], [d for month in months[12:] for d in month]


def synthetic_rows():
    warm, deployed = dates()
    rng = random.Random(SEED)
    rows = []
    for k, t in enumerate(warm + deployed):
        # Synthetic changes stress opening and continuation of banks. Counts
        # straddle the exact threshold by one start.
        if k < 576:
            probability = .98 if t.hour >= 12 else .02
        elif k < len(warm):
            probability = .5
        else:
            after = k - len(warm)
            morning = t.hour < 12
            in_half = (t.hour % 12) >= 6
            target = in_half ^ (morning and after >= 360)
            probability = .97 if target else .03
        rows.append((t, 40 if rng.random() < probability else 39))
    return rows, len(warm)


class OriginalReplay:
    """Train original components directly, including a stand-alone fixed bank."""

    def __init__(self, warm):
        self.base = OnlineLogistic()
        tree = CalibratedGrowth(45, cap=32, alpha=.05)
        for t, count in warm:
            bits, tags = features(t)
            q = self.base.forecast(tags)
            y = int(count >= 40)
            _, node = tree.forecast(q, bits)
            tree.update(q, bits, y, node)
            self.base.update(tags, q, y)
        self.warm_width = len(tree.events) + 1
        self.frozen = copy.deepcopy(tree)
        self.frozen.cap = self.warm_width
        self.fixed = FixedBank(tree)
        self.growth = BankGrowth(tree)
        self.odds = 0.

    def forecast(self, t):
        bits, tags = features(t)
        q = self.base.forecast(tags)
        fs, fnode = self.frozen.forecast(q, bits)
        fx, fixed_ticket = self.fixed.forecast(q, bits)
        lp, visit = self.growth.forecast(q, bits)
        assert fx == visit.fixed_probability
        m = max(0., self.odds)
        wf, wh = math.exp(-m), math.exp(self.odds - m)
        gp = (wf*fx + wh*visit.hard_probability)/(wf+wh)
        assert abs(gp - visit.global_probability) < 5e-15
        probabilities = dict(zip(ARMS, (q, fs, fx, visit.hard_probability, gp, lp)))
        return probabilities, (bits, tags, fnode, fixed_ticket, visit)

    def learn(self, t, count):
        p, (bits, tags, fnode, fixed_ticket, visit) = self.forecast(t)
        q, y = p["ftrl"], int(count >= 40)
        logp = math.log if y else lambda x: math.log1p(-x)
        self.odds += logp(p["hard"]) - logp(p["fixed"])
        self.growth.update(q, bits, y, visit)
        self.fixed.update(q, y, fixed_ticket)
        self.frozen.update(q, bits, y, fnode)
        self.base.update(tags, q, y)


def main():
    from public_model import eligible_hours, fit_history

    rows, cut = synthetic_rows()
    warm, deployment = rows[:cut], rows[cut:]
    model = fit_history(warm)
    independent = OriginalReplay(warm)
    errors = dict.fromkeys(ARMS, 0.)
    max_basic_divergence = 0.
    comparisons = 0

    def compare(t, prediction):
        nonlocal comparisons, max_basic_divergence
        reference, _ = independent.forecast(t)
        assert tuple(prediction) == ARMS
        for arm in ARMS:
            e = abs(prediction[arm] - reference[arm])
            assert e < 1e-12, (t, arm, e)
            errors[arm] = max(errors[arm], e)
        max_basic_divergence = max(max_basic_divergence, abs(reference["fixed"] - reference["hard"]))
        comparisons += 1

    # Before learning the first label after commissioning the four matched
    # bank forecasts must agree; compare all six to original component calls.
    first = deployment[0][0]
    p = model.predict(first)
    assert len({p[a] for a in ("fixed", "hard", "local", "global")}) == 1
    compare(first, p)
    for k, (t, count) in enumerate(deployment):
        # Compare to the pre-label replay at monthly receipt boundaries.
        if t.day == 1 and t.hour == 0:
            if k:
                compare(t, model.predict(t))
            start = k
        independent.learn(t, count)
        if k + 1 == len(deployment) or deployment[k+1][0].month != t.month:
            model.update_settled(deployment[start:k+1])

    for year, month in ((2024, 11), (2025, 3), (2025, 11), (2026, 3), (2026, 11)):
        observed = [x.isoformat() for x in eligible_hours(year, month)]
        assert observed == [x.isoformat() for x in calendar(year, month)]
    before = model.training_info()
    history_hash = hashlib.sha256()
    for stamp, count in rows:
        history_hash.update(f"{stamp.isoformat()},{count}\n".encode("ascii"))
    assert before["history_sha256"] == history_hash.hexdigest()
    assert before["previous_count_always_missing"] is True and before["commissioned"] is True
    assert before["target_starts"] == 40 and before["features"] == 45
    assert before["n_hours"] == len(rows) and before["last_timestamp"] == deployment[-1][0].isoformat()
    assert before["warm_width"] == independent.warm_width and before["warm_hours"] == cut
    width = len(independent.growth.tree.events) + 1
    assert before["current_width"] == width and before["deployed_hours"] == len(deployment)
    panel = model.forecast_month(2026, 12)
    targets = calendar(2026, 12)
    assert [x["timestamp"] for x in panel] == [t.isoformat() for t in targets]
    for t, row in zip(targets, panel, strict=True):
        compare(t, {a: row[a] for a in ARMS})
    # Spot-check eligible future calendar inputs across both a spring and a
    # fall clock change without feeding a single intervening label.
    arbitrary = [datetime(2027, 3, 14, 3, tzinfo=NY), datetime(2027, 11, 7, 2, tzinfo=NY),
                 datetime(2026, 11, 1, 2, tzinfo=NY)]
    for t in arbitrary:
        compare(t, model.predict(t))
    for t, row in zip(reversed(targets), reversed(panel), strict=True):
        assert model.predict(t) == {a: row[a] for a in ARMS}
    assert model.forecast_month(2026, 12) == panel
    assert model.training_info() == before
    assert width > independent.warm_width and max_basic_divergence > 1e-6
    report = {
        "status": "PASS", "fixture": "synthetic counts only; no archive or trial forecast",
        "seed": SEED, "warm_hours": cut, "deployed_training_hours": len(deployment),
        "warm_width": independent.warm_width, "final_width": width,
        "future_month_hours": len(panel), "future_dst_probes": len(arbitrary),
        "direct_forecast_comparisons": comparisons,
        "maximum_absolute_error_by_arm": errors,
        "max_fixed_hard_probability_gap": max_basic_divergence,
        "canonical_synthetic_history_sha256": history_hash.hexdigest(),
        "unchanged_metadata_and_repeated_forecasts": True,
        "independent_calendar": "enumerate physical UTC hours and omit duplicate New York wall labels",
        "synthetic_panel_sha256": hashlib.sha256(json.dumps(panel, separators=(",", ":")).encode()).hexdigest(),
        "sha256": {f: hashlib.sha256((HERE/f).read_bytes()).hexdigest()
                   for f in ("verify_public.py", "public_model.py", "market_hours.py")},
    }
    (HERE/"verification.json").write_text(json.dumps(report, indent=2, allow_nan=False) + "\n")
    print(f"Passed {comparisons} independent comparisons; maximum discrepancy {max(errors.values()):g}.")


if __name__ == "__main__":
    main()
