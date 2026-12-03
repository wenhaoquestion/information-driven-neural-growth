"""Fixture checks for prior-control joins and the route-ordered common-clock receipt."""

from collections import Counter, defaultdict
import csv
from datetime import datetime, timedelta
import gzip
import hashlib
from pathlib import Path
import tempfile
from types import SimpleNamespace
import unittest

import numpy as np

import prior_controls as controls


class ArchivedForecasts(unittest.TestCase):
    def setUp(self):
        self.tmp = tempfile.TemporaryDirectory()
        self.addCleanup(self.tmp.cleanup)
        self.path = Path(self.tmp.name) / "prior.csv.gz"
        self.cases = [(datetime(2020, 1, 1), .4, [0, 1], 0, 0, 1),
                      (datetime(2020, 1, 1, 1), .6, [1, 0], 1, 0, 2)]
        self.rows = []
        for i, (stamp, base, _, y, route, local) in enumerate(self.cases, 1):
            row = {"sample": 7+i, "timestamp": stamp.isoformat(), "y": y, "route": route, "local_visit": local}
            row.update({column: base if key == "prior_ftrl" else .7
                        for key, (_, column) in controls.ARCHIVED.items()})
            self.rows.append(row)

    def write(self):
        with gzip.open(self.path, "wt", newline="") as file:
            writer = csv.DictWriter(file, fieldnames=list(self.rows[0]))
            writer.writeheader()
            writer.writerows(self.rows)
        return controls._sha(self.path)

    def test_alignment_and_all_columns(self):
        digest = self.write()
        probs = controls._ledger(self.path, digest, 7, self.cases)
        self.assertEqual(list(probs[1]), list(controls.ARCHIVED))
        self.assertEqual(probs[0]["prior_ftrl"], .4)
        self.assertEqual(probs[1]["prior_dense_share"], .7)
        with self.assertRaisesRegex(ValueError, "digest"):
            controls._ledger(self.path, "0"*64, 7, self.cases)
        with self.assertRaises(ValueError):
            controls._ledger(self.path, digest, 7, self.cases[:1])

    def test_disagreements_and_non_interior_forecasts(self):
        for column, changed in (("y", 0), ("route", 1), ("sample", 100), ("local_visit", 1),
                                ("timestamp", "2019-12-31T23:00:00"), ("p_ftrl", .5),
                                ("dense_share_p", float("nan")), ("p_fixed3", 1.)):
            with self.subTest(column=column):
                previous = self.rows[1][column]
                self.rows[1][column] = changed
                with self.assertRaises(ValueError):
                    controls._ledger(self.path, self.write(), 7, self.cases)
                self.rows[1][column] = previous


class CommonClock(unittest.TestCase):
    def test_chronological_replay_matches_route_order_and_idle_sharing(self):
        j = 6
        leaf = lambda: SimpleNamespace(searches=np.zeros((j, 2, 5)), weights=np.zeros(5))
        warm = SimpleNamespace(nodes=((0, 1), leaf(), leaf()), j=j)
        cases = []
        visit = Counter()
        for i in range(528):
            x = [i % 2, i % 3 == 0, i % 5 == 0, i % 7 == 0, i % 11 == 0, i % 13 == 0]
            route = 1+x[0]
            visit[route] += 1
            cases.append((datetime(2020, 1, 1)+timedelta(hours=i), .38, x, int(x[3]), route, visit[route]))

        # Generate the previous check's serialization, visiting all rows of a
        # route before moving to the next. The tested replay must interleave them.
        bank = controls._common_model()(warm, "dense_share")
        digest = hashlib.sha256()
        expected = {}
        admissions = defaultdict(list)
        for stamp, base, x, y, route, local in sorted(cases, key=lambda row: (row[4], row[5])):
            p, ticket = bank.forecast(base, x)
            digest.update(controls.DOUBLE.pack(p))
            expected[stamp] = p
            bank.update(base, x, y, ticket)
            e = bank.last_event
            if e and e["route"] == route and e["route_visit"] == local:
                admissions[str(route)].append({"t": local, "timestamp": stamp.isoformat(),
                                               "incoming": e["incoming"], "outgoing": e["outgoing"]})
        a = bank.accounting()
        ref = {"probability_digest_in_route_order": digest.hexdigest(),
               "candidate_forecasts": a["candidate_forecasts"], "candidate_updates": a["candidate_updates"],
               "shadow_pairs": a["proposal_updates"], "reviews": a["proposal_reviews"],
               "share_transitions": a["share_transitions"],
               "extra_idle_transitions": a["share_transitions"]-a["proposal_reviews"], "admissions": dict(admissions)}
        self.assertGreater(ref["extra_idle_transitions"], 0)
        self.assertGreater(ref["shadow_pairs"], 0)
        issued = [{} for _ in cases]
        initial, final, timing = controls._replay_dense(warm, cases, issued, ref)
        self.assertEqual([r[controls.DENSE] for r in issued], [expected[case[0]] for case in cases])
        self.assertEqual(initial["forecast_calls"], 0)
        self.assertEqual(final["share_transitions"], sum(v//64 for v in visit.values()))
        self.assertGreater(timing["forecast_us_per_case"]["median"], 0.)
        wrong = dict(ref, probability_digest_in_route_order="0"*64)
        with self.assertRaisesRegex(ValueError, "digest"):
            controls._replay_dense(warm, cases, [{} for _ in cases], wrong)


if __name__ == "__main__":
    unittest.main()
