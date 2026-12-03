"""Exercise issue, release and settlement with fabricated counts in a disposable ledger."""

from datetime import datetime, timedelta, timezone
import hashlib
import math
from pathlib import Path
from tempfile import TemporaryDirectory
import unittest
from unittest.mock import patch

import run
import source
from scoring import settlement_result
from store import ARMS, LA, NY, TARGETS, TrialStore


UTC = timezone.utc


class FakeArchives:
    """Return source-compatible records without consulting any publisher or trial data."""

    def __init__(self):
        self.calls = []
        self.absent = set()
        self.versions = {}

    def __call__(self, month, cache, store, *, refresh=False):
        self.calls.append((month, refresh))
        if month in self.absent:
            return {"status": "absent", "month": month, "reason": "omitted in fixture",
                    "observed_utc": None, "raw_sha256": None, "aggregate_sha256": None,
                    "aggregate_path": None, "receipt_path": None, "rows": []}
        pinned = store.read_first_observation(month)
        if not refresh and pinned:
            return source.available(store, pinned)
        version = self.versions.get(month, 1)
        digest = hashlib.sha256(f"fabricated version {version} of {month}".encode()).hexdigest()
        prior = store.read_observation(month, digest)
        if prior:
            return source.available(store, prior)
        rel = Path("synthetic") / month / digest / "counts.csv.gz"
        dest = store.root / rel
        dest.parent.mkdir(parents=True, exist_ok=True)
        rows = [(hour, 40 if version == 2 or i % 2 == 0 else 39)
                for i, hour in enumerate(source.eligible_hours(month))]
        source.write_counts(dest, rows)
        metadata = {"filename": "generated-fixture", "url": "generated-fixture",
                    "aggregate_relative": str(rel), "aggregate_sha256": source.sha(dest),
                    "etag": "synthetic", "retained_starts": sum(n for _, n in rows),
                    "raw_bytes": 0, "raw_received_utc": store.now_utc().isoformat(),
                    "publisher_modified_utc": None}
        return source.available(store, store.observe(month, digest, metadata))


class TrialDriverTests(unittest.TestCase):
    def setUp(self):
        work = TemporaryDirectory()
        self.addCleanup(work.cleanup)
        self.clock = datetime(2026, 11, 22, tzinfo=LA)
        self.db = TrialStore.for_test(Path(work.name)/"ledger", now=lambda: self.clock)
        self.cache = Path(work.name)/"cache"
        self.obtain = FakeArchives()
        for name in ("curl", "list_month", "training_entries"):
            blocker = patch.object(source, name, side_effect=AssertionError("external source forbidden"))
            blocker.start()
            self.addCleanup(blocker.stop)

    def seal(self, month):
        year, m = map(int, month.split("-"))
        last = datetime(year, m, 1, tzinfo=NY) - timedelta(days=1)
        self.clock = datetime(last.year, last.month, 22, tzinfo=LA)
        # Hard and global stay at .5. Fixed alarms at .5 and local alarms at .8.
        rows = [{"timestamp": t.isoformat(),
                 **{"p_"+arm: .8 if arm == "local" else .5 for arm in ARMS}}
                for t in source.eligible_hours(month)]
        return self.db.issue(month, {"rows": rows})

    def test_deadline_miss_and_no_unclosed_source_access(self):
        self.clock = datetime(2026, 12, 1, tzinfo=NY)
        run.issue_month("2026-12", self.db, self.cache, self.clock, obtain=self.obtain)
        self.assertIsNotNone(self.db.read_miss("2026-12"))
        self.assertIsNone(self.db.read_issue("2026-12"))
        self.assertEqual(self.obtain.calls, [])
        run.settle_month("2026-12", self.db, self.cache, self.clock, obtain=self.obtain)
        self.assertEqual(self.obtain.calls, [])
        self.clock = datetime(2026, 12, 21, tzinfo=LA)
        self.obtain.absent.add("2024-11")
        run.check_all(self.db, self.cache, self.clock, obtain=self.obtain)
        self.assertTrue(self.obtain.calls)
        self.assertFalse(any(month in TARGETS for month, _ in self.obtain.calls))
        self.assertIsNone(self.db.read_issue("2027-01"))

    def test_settlement_uses_presealed_probabilities_and_preserves_first_version(self):
        month = "2026-12"
        issue = self.seal(month)
        issue_hash = self.db.issue_sha256(month)
        self.clock = datetime(2027, 1, 7, tzinfo=UTC)
        run.settle_month(month, self.db, self.cache, self.clock, obtain=self.obtain)
        primary = self.db.read_primary(month)
        result = primary["result"]
        self.assertEqual(primary["issue_sha256"], issue_hash)
        self.assertEqual((result["scored_hours"], result["positive_hours"]), (744, 372))
        self.assertAlmostEqual(result["local_minus_fixed_nats"], 744*math.log(1.25), places=9)
        at_eight = result["threshold_actions"]["local"]["0.8"]
        self.assertEqual((at_eight["alarms"], at_eight["false_alarms"], at_eight["misses"]),
                         (744, 372, 0))
        self.assertEqual(at_eight["disagreements_with_fixed"], 744)
        self.assertAlmostEqual(at_eight["weighted_cost_per_hour"], .4)
        fixed = result["threshold_actions"]["fixed"]["0.8"]
        self.assertEqual((fixed["alarms"], fixed["false_alarms"], fixed["misses"]), (0, 0, 372))
        self.assertAlmostEqual(fixed["weighted_cost_per_hour"], .1)
        self.obtain.versions[month] = 2  # Every revised hour is a success.
        run.settle_month(month, self.db, self.cache, self.clock, obtain=self.obtain)
        raw = hashlib.sha256(f"fabricated version 2 of {month}".encode()).hexdigest()
        revision = self.db.read_settlement(month, raw)
        self.assertFalse(revision["is_primary"])
        self.assertEqual(revision["result"]["positive_hours"], 744)
        self.assertAlmostEqual(revision["result"]["local_minus_fixed_nats"],
                               744*math.log(.5/.8), places=9)
        self.assertEqual(self.db.read_primary(month), primary)
        self.assertEqual(self.db.read_issue(month), issue)
        self.assertEqual(self.db.issue_sha256(month), issue_hash)
        partial = run.summary(self.db)
        self.assertFalse(partial["complete"])
        self.assertIsNone(partial["complete_window_local_minus_fixed_nats"])
        self.assertEqual((partial["expected_hours"], partial["observed"]["scored_hours"]), (2160, 744))
        self.assertAlmostEqual(partial["observed"]["local_minus_fixed_nats"], 744*math.log(1.25))

    def test_missed_issue_preserves_labels_without_primary_score(self):
        self.clock = datetime(2027, 3, 12, tzinfo=UTC)
        month = "2027-02"
        run.issue_month(month, self.db, self.cache, self.clock, obtain=self.obtain)
        run.settle_month(month, self.db, self.cache, self.clock, obtain=self.obtain)
        end = self.db.read_primary(month)
        self.assertIsNone(end["issue_sha256"])
        self.assertEqual(end["result"]["expected_hours"], 672)
        self.assertEqual(end["result"]["labelled_hours"], 672)
        self.assertEqual(end["result"]["scored_hours"], 0)
        self.assertIsNone(end["result"]["local_minus_fixed_nats"])
        summary = run.summary(self.db)
        self.assertEqual((summary["labelled_hours"], summary["missed_issue_hours"]), (672, 672))
        self.assertIsNone(summary["complete_window_local_minus_fixed_nats"])

    def test_complete_coverage_combines_only_first_settlements(self):
        for month in TARGETS:
            self.seal(month)
        self.clock = datetime(2027, 3, 15, tzinfo=UTC)
        actions = run.check_all(self.db, self.cache, self.clock, obtain=self.obtain)
        self.assertEqual(actions["scored_hours"], 2160)
        self.assertEqual({m for m, _ in self.obtain.calls}, set(TARGETS))
        summary = run.summary(self.db)
        self.assertTrue(summary["complete"])
        self.assertEqual((summary["expected_hours"], summary["issued_hours"], summary["labelled_hours"],
                          summary["unscored_hours"], summary["missed_issue_hours"]), (2160, 2160, 2160, 0, 0))
        self.assertAlmostEqual(summary["complete_window_local_minus_fixed_nats"], 2160*math.log(1.25))
        actions = summary["observed"]["threshold_actions"]["local"]["0.8"]
        self.assertEqual((actions["alarms"], actions["false_alarms"], actions["misses"]), (2160, 1080, 0))
        self.assertAlmostEqual(actions["weighted_cost_per_hour"], .4)

    def test_incomplete_warmup_and_contiguous_fallback(self):
        month = "2026-12"
        self.obtain.absent.add("2025-09")
        status = run.issue_month(month, self.db, self.cache, self.clock, obtain=self.obtain)
        self.assertEqual(status["status"], "incomplete_warmup")
        self.assertEqual(status["last_valid_month"], "2025-08")
        self.assertIsNone(self.db.read_issue(month))
        self.assertEqual(self.obtain.calls[-1][0], "2025-09")
        self.obtain.absent = {"2025-11"}
        self.clock = datetime(2026, 11, 23, tzinfo=LA)
        self.obtain.calls.clear()
        status = run.issue_month(month, self.db, self.cache, self.clock, obtain=self.obtain)
        self.assertEqual(status["status"], "issued")
        panel = self.db.read_issue(month)["panel"]
        self.assertEqual((panel["actual_cutoff"], panel["intended_cutoff"]), ("2025-10", "2026-10"))
        self.assertEqual(panel["shortfall"]["month"], "2025-11")
        self.assertEqual([m for m, _ in self.obtain.calls], [s["month"] for s in panel["sources"]]+["2025-11"])
        self.assertEqual(len(panel["sources"]), 12)
        self.assertEqual(len(panel["rows"]), 744)
        self.obtain.calls.clear()
        repeat = run.issue_month(month, self.db, self.cache, self.clock, obtain=self.obtain)
        self.assertEqual(repeat, status)
        self.assertEqual(self.obtain.calls, [])

    def test_partial_or_misordered_target_rows_are_rejected(self):
        issue = self.seal("2026-12")
        rows = [(t, 39) for t in source.eligible_hours("2026-12")]
        with self.assertRaises(ValueError):
            settlement_result("2026-12", issue, rows[:-1])
        rows[20], rows[21] = rows[21], rows[20]
        with self.assertRaises(ValueError):
            settlement_result("2026-12", issue, rows)


if __name__ == "__main__":
    unittest.main()
