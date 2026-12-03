"""Synthetic regression tests for the public-only training and read-only issue API."""

import calendar
from concurrent.futures import ThreadPoolExecutor
from datetime import datetime, timedelta, timezone
import hashlib
import json
from pathlib import Path
import pickle
import sys
from threading import Barrier
import unittest
from unittest.mock import patch
from zoneinfo import ZoneInfo

import numpy as np

from public_model import ARMS, PublicDemandModel, code_hashes, eligible_hours, fit_history
from benchmark import OnlineLogistic, location_tags


HERE = Path(__file__).resolve().parent
EASTERN = ZoneInfo("America/New_York")
HOUR = timedelta(hours=1)
EXPECTED_ARMS = ("ftrl", "frozen", "fixed", "hard", "global", "local")


def physical_calendar(year, month):
    """Walk real UTC instants, dropping both instances of a repeated wall hour."""
    start = datetime(year, month, 1, tzinfo=EASTERN).astimezone(timezone.utc)
    stop = datetime(year + (month == 12), month % 12 + 1, 1, tzinfo=EASTERN).astimezone(timezone.utc)
    stamps = []
    instant = start
    while instant < stop:
        wall = instant.astimezone(EASTERN)
        if wall.replace(fold=0).utcoffset() == wall.replace(fold=1).utcoffset():
            stamps.append(wall)
        instant += HOUR
    return stamps


def counts(year, month):
    """The only fixture inputs are local calendar values and a synthetic count rule."""
    rows = []
    for stamp in physical_calendar(year, month):
        event = (stamp.hour < 12) ^ (stamp.month % 2 == 0) ^ (stamp.weekday() == 6)
        # Repeated exact boundary labels and different magnitudes within each class.
        count = (40 if stamp.day % 2 else 201) if event else (39 if stamp.day % 2 else 0)
        rows.append((stamp, count))
    return rows


def state_digest(obj):
    """Fingerprint nested learner arrays, weights, counters, histories and metadata."""
    def freeze(item):
        if isinstance(item, np.ndarray):
            return ("ndarray", item.dtype.str, item.shape, item.tobytes())
        if isinstance(item, dict):
            return ("dict", tuple((freeze(k), freeze(v)) for k, v in item.items()))
        if isinstance(item, (tuple, list)):
            return (type(item).__name__, tuple(freeze(x) for x in item))
        if isinstance(item, datetime):
            return ("datetime", item.isoformat(), item.fold)
        if isinstance(item, (type(None), str, int, float, bool, bytes)):
            return item
        if hasattr(item, "hexdigest") and hasattr(item, "copy"):
            return ("hash", item.copy().hexdigest())
        if type(item) is object:
            return "ticket owner token"
        return (type(item).__qualname__, freeze(vars(item)))

    return hashlib.sha256(pickle.dumps(freeze(obj), protocol=5)).hexdigest()


class PublicOnlyTests(unittest.TestCase):
    @classmethod
    def setUpClass(cls):
        cls.warm = [r for y, m in [(2024, 11), (2024, 12)] + [(2025, m) for m in range(1, 11)]
                    for r in counts(y, m)]
        cls.nov = counts(2025, 11)
        cls.reference = fit_history(iter(cls.warm + cls.nov))
        cls.reference_info = cls.reference.training_info()

    def test_local_calendar_and_ineligible_inputs(self):
        for y, m in ((2024, 11), (2025, 3), (2025, 11), (2026, 12), (2027, 1), (2027, 2)):
            actual = eligible_hours(y, m)
            expected = physical_calendar(y, m)
            self.assertEqual([h.isoformat() for h in actual], [h.isoformat() for h in expected])
            want = calendar.monthrange(y, m)[1] * 24 - (m in (3, 11))
            self.assertEqual(len(actual), want)
        for bad in ("2026-01-01T00:00:00", "2026-03-08T02:00:00-05:00",
                    "2026-11-01T01:00:00-04:00", "2026-11-01T01:00:00-05:00",
                    "2026-12-01T03:30:00-05:00", self.nov[-1][0]):
            with self.subTest(bad=bad), self.assertRaises(ValueError):
                self.reference.predict(bad)
        # November 2025 is too recent to issue December 2025 (cutoff October).
        with self.assertRaises(ValueError):
            self.reference.forecast_month(2025, 12)

    def test_commissioning_and_repeated_batch_entry(self):
        self.assertEqual(len(self.warm), 8758)
        split = PublicDemandModel()
        split.update_settled(self.warm[:-1])
        self.assertFalse(split.training_info()["commissioned"])
        with self.assertRaises(ValueError):
            split.predict(self.nov[0][0])
        split.update_settled(self.warm[-1:])
        cut = split.training_info()
        self.assertTrue(cut["commissioned"])
        self.assertEqual((cut["warm_hours"], cut["deployed_hours"]), (8758, 0))
        first = split.predict(self.nov[0][0])
        self.assertEqual(len({first[a] for a in ("fixed", "hard", "global", "local")}), 1)
        split.update_settled([(self.nov[0][0].isoformat(), self.nov[0][1])])
        with self.assertRaises(ValueError):
            split.forecast_month(2026, 12)  # partially observed November
        split.update_settled((t.astimezone(timezone.utc), n) for t, n in self.nov[1:])
        self.assertEqual(split.training_info(), self.reference_info)
        self.assertEqual(split.forecast_month(2026, 1), self.reference.forecast_month(2026, 1))
        self.assertEqual(self.reference_info["deployed_hours"], len(self.nov))
        self.assertEqual(self.reference_info["n_hours"], len(self.nov) + 8758)
        trained = state_digest(split)
        split.update_settled([])
        self.assertEqual(trained, state_digest(split))

    def test_bulk_issue_is_reproducible_and_read_only(self):
        model = self.reference
        pre_issue = state_digest(model)
        self.assertEqual(tuple(ARMS), EXPECTED_ARMS)
        for year, month in ((2026, 12), (2027, 1), (2027, 2)):
            hour_list = physical_calendar(year, month)
            panel = model.forecast_month(year, month)
            self.assertEqual([r["timestamp"] for r in panel], [t.isoformat() for t in hour_list])
            self.assertEqual(len(panel), len(hour_list))
            self.assertEqual(panel, model.forecast_month(year, month))
            for i in (len(panel)-1, 0, 1, len(panel)//2, 0):
                stamp = hour_list[i]
                single = model.predict(stamp.astimezone(timezone.utc).isoformat())
                self.assertEqual(tuple(single), EXPECTED_ARMS)
                self.assertEqual(single, {arm: panel[i][arm] for arm in ARMS})
                self.assertTrue(all(0.0 < p < 1.0 for p in single.values()))
            self.assertEqual(pre_issue, state_digest(model))
        self.assertEqual(model.training_info(), self.reference_info)

    def test_rejected_batches_are_atomic(self):
        model = self.reference
        first, second, third = counts(2025, 12)[:3]
        before = state_digest(model)
        for batch in ((self.nov[-1], first), (first, first), (first, third), (second,),
                      (first, (second[0], -1)), (first, (second[0], 0.5)),
                      (first, (second[0], True)),
                      (first, (second[0].replace(tzinfo=None), second[1]))):
            with self.subTest(batch=batch), self.assertRaises(ValueError):
                model.update_settled(iter(batch))
            self.assertEqual(state_digest(model), before)

    def test_receipt_mid_panel_preserves_issue_snapshot(self):
        prefix = self.warm + self.nov
        live = fit_history(prefix)
        january = live.forecast_month(2026, 1)
        february = live.forecast_month(2026, 2)
        december = counts(2025, 12)
        issued = []
        predict_hour = PublicDemandModel._predict_hour

        def append_after_first_hour(snapshot, stamp):
            result = predict_hour(snapshot, stamp)
            issued.append(stamp.isoformat())
            if len(issued) == 1:
                live.update_settled(december)
            return result

        with patch.object(PublicDemandModel, "_predict_hour", new=append_after_first_hour):
            observed = live.forecast_month(2026, 1)
        self.assertEqual(issued, [row["timestamp"] for row in january])
        self.assertEqual(observed, january)
        with self.assertRaisesRegex(ValueError, "minus two"):
            live.forecast_month(2026, 1)
        rebuilt = fit_history(prefix + december)
        self.assertEqual(live.training_info(), rebuilt.training_info())
        updated = live.forecast_month(2026, 2)
        self.assertEqual(updated, rebuilt.forecast_month(2026, 2))
        self.assertNotEqual(updated, february)

    def test_competing_receipts_commit_only_one_writer(self):
        prefix = self.warm + self.nov
        live = fit_history(prefix)
        hours = physical_calendar(2025, 12)[:3]
        receipts = [[(stamp, count) for stamp in hours] for count in (39, 40)]
        both_staged = Barrier(2, timeout=10)
        learn = PublicDemandModel._learn

        def synchronize_first_update(staged, stamp, count):
            if stamp == hours[0]:
                both_staged.wait()
            learn(staged, stamp, count)

        with patch.object(PublicDemandModel, "_learn", new=synchronize_first_update):
            with ThreadPoolExecutor(max_workers=2) as pool:
                futures = [pool.submit(live.update_settled, rows) for rows in receipts]
        winners = [i for i, future in enumerate(futures) if future.exception() is None]
        self.assertEqual(len(winners), 1)
        winner = winners[0]
        with self.assertRaisesRegex(ValueError, "another settled batch advanced"):
            futures[1 - winner].result()
        rebuilt = fit_history(prefix + receipts[winner])
        self.assertEqual(live.training_info(), rebuilt.training_info())
        self.assertEqual(live.training_info()["n_hours"], len(prefix) + len(hours))
        for stamp in physical_calendar(2026, 2)[::43]:
            self.assertEqual(live.predict(stamp), rebuilt.predict(stamp))

    def test_learning_failure_rolls_back_staged_batch(self):
        model = self.reference
        new = counts(2025, 12)[:3]
        before = state_digest(model)
        learn = PublicDemandModel._learn

        def fail_during_replay(staged, stamp, count):
            learn(staged, stamp, count)
            if stamp == new[1][0]:
                raise RuntimeError("synthetic second-update failure")

        with patch.object(PublicDemandModel, "_learn", new=fail_during_replay):
            with self.assertRaisesRegex(RuntimeError, "synthetic second-update failure"):
                model.update_settled(new)
        self.assertEqual(before, state_digest(model))

    def test_new_receipt_after_issue_and_versioned_reconstruction(self):
        # In this fixture November is the last settled historical month. No
        # issued probabilities are fed back as training labels.
        prefix = self.warm + self.nov
        appended = fit_history(prefix)
        jan = appended.forecast_month(2026, 1)
        sealed_copy = json.dumps(jan, sort_keys=True)
        dec = counts(2025, 12)
        appended.update_settled(dec)
        full = fit_history(prefix + dec)
        self.assertEqual(appended.training_info(), full.training_info())
        self.assertEqual(appended.forecast_month(2026, 2), full.forecast_month(2026, 2))
        self.assertEqual(json.dumps(jan, sort_keys=True), sealed_copy)
        self.assertNotEqual(appended.training_info()["history_sha256"], self.reference_info["history_sha256"])
        with self.assertRaises(ValueError):
            appended.update_settled(dec)
        # A revised binary label must affect the replay. The older panel
        # remains an ordinary detached value with unchanged contents.
        revised = list(dec)
        revised[-1] = (dec[-1][0], 39 if dec[-1][1] >= 40 else 40)
        alternative = fit_history(prefix + revised)
        self.assertNotEqual(alternative.training_info()["history_sha256"], full.training_info()["history_sha256"])
        self.assertNotEqual(alternative.predict("2026-02-01T00:00:00-05:00"),
                            full.predict("2026-02-01T00:00:00-05:00"))
        self.assertEqual(json.dumps(jan, sort_keys=True), sealed_copy)

    def test_missing_lag_and_target_against_independent_ftrl(self):
        direct = OnlineLogistic()
        rows = self.warm + self.nov
        digest = hashlib.sha256()
        for stamp, count in rows:
            tags = location_tags(stamp, stamp.weekday() < 5, None)
            q = direct.forecast(tags)
            direct.update(tags, q, int(count >= 40))
            digest.update(f"{stamp.isoformat()},{count}\n".encode("ascii"))
        self.assertEqual(digest.hexdigest(), self.reference_info["history_sha256"])
        self.assertEqual(direct.state, self.reference.base.state)
        self.assertEqual(direct.work, self.reference.base.work)
        # All labels match. Lagged counts and receipt identities differ.
        # All six predictors should give identical outputs on every held hour.
        recoded = fit_history((stamp, 999 if n >= 40 else 3) for stamp, n in rows)
        self.assertNotEqual(recoded.training_info()["history_sha256"], digest.hexdigest())
        self.assertEqual(recoded.forecast_month(2027, 2), self.reference.forecast_month(2027, 2))
        for stamp in physical_calendar(2027, 2)[::43]:
            expected = direct.forecast(location_tags(stamp, stamp.weekday() < 5, None))
            self.assertEqual(self.reference.predict(stamp)["ftrl"], expected)


if __name__ == "__main__":
    receipt = "--receipt" in sys.argv
    if receipt:
        sys.argv.remove("--receipt")
    result = unittest.main(exit=False).result
    if receipt and result.wasSuccessful():
        doc = {
            "status": "PASS", "tests": result.testsRun, "source": "synthetic calendar/count fixtures only",
            "synthetic_warm_hours": 8758, "synthetic_postcut_november_hours": len(PublicOnlyTests.nov),
            "read_only_panel_hour_counts": {"2026-12": 744, "2027-01": 744, "2027-02": 672},
            "overlapping_receipts": {"mid_panel_kept_issue_snapshot": True, "competing_writers_committed": 1},
            "code_sha256": code_hashes(), "test_sha256": hashlib.sha256(Path(__file__).read_bytes()).hexdigest(),
        }
        (HERE / "unit_checks.json").write_text(json.dumps(doc, indent=2, allow_nan=False) + "\n")
    sys.exit(int(not result.wasSuccessful()))
