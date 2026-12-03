"""Independent numerical contract for route-local ranking and prospective confirmation.

The reference forms the full off-diagonal covariance matrix of residuals even for
the compressed arm. Thus it never uses the learner's streaming sketch update.
Only technical streams are used by this script.
"""
from collections import Counter
from itertools import combinations
import hashlib
import json
import math
from pathlib import Path
import random
import sys
import unittest

import numpy as np


HERE = Path(__file__).resolve().parent
NEW = ("compressed", "exact", "permutation")
SEED = 773053
WIDTH = 7
ALL = list(combinations(range(WIDTH), 2))
DICT = {0: ALL, 3: [(0, 2), (0, 5), (1, 2), (1, 6), (2, 6)], 8: []}
CHECKS = (1, 63, 64, 65, 66, 128, 192, 256, 320, 384)
REPORT = {}


def sigmoid(logit):
    return 1 / (1 + math.exp(-logit))


def sign_matrix(width, route):
    generator = random.Random(910271 + route)
    return np.array([[2 * generator.getrandbits(1) - 1 for _ in range(4)]
                     for _ in range(width)], dtype=float)


class Reference:
    def __init__(self, width, route, allowed, mode):
        self.width, self.route, self.mode = width, route, mode
        self.allowed = sorted(allowed)
        self.signs = sign_matrix(width, route)
        self.gram = np.zeros((width, width))
        self.perm = self.allowed.copy()
        random.Random(912271 + route).shuffle(self.perm)
        self.cursor = self.age = self.visits = 0
        self.acc = 1.
        self.main = np.zeros(width + 1)
        self.coef = {}
        self.mass = np.ones(5)
        self.candidate = self.allowed[0] if self.allowed else None
        self.stats = Counter()
        self.events = []

    def forecast(self, base, bits):
        z = 2 * np.asarray(bits, dtype=float) - 1
        v = np.r_[1., z]
        eta = math.log(base / (1-base)) + self.main @ v
        eta += sum(w * z[i] * z[j] for (i, j), w in self.coef.items())
        p = sigmoid(eta)
        if self.candidate is None:
            return p, None, None
        i, j = self.candidate
        alt = np.array([sigmoid(eta + d * z[i] * z[j]) for d in range(-2, 3)])
        return p, (self.mass @ alt) / sum(self.mass), alt

    def choose(self, previous):
        pool = [q for q in self.allowed if q not in self.coef]
        if len(self.coef) == 4 or not pool:
            return None
        if len(pool) > 1 and previous in pool:
            pool.remove(previous)
        if self.mode == "permutation":
            while True:
                proposal = self.perm[self.cursor]
                self.cursor = (self.cursor + 1) % len(self.perm)
                self.stats["permutation_scans"] += 1
                if proposal in pool:
                    return proposal
        if self.mode == "compressed":
            projected = self.gram @ self.signs @ self.signs.T
            scores = np.abs((projected + projected.T) / 8)
        else:
            scores = np.abs(self.gram)
        return min(pool, key=lambda pair: (-float(np.round(scores[pair], 12)), pair))

    def learn(self, bits, label, p, alt, *, warm=False):
        z = 2 * np.asarray(bits, dtype=float) - 1
        residual = label - p
        self.acc += residual ** 2
        rate = .2 * residual / math.sqrt(self.acc)
        self.main += rate * np.r_[1., z]
        for i, j in self.coef:
            self.coef[i, j] += rate * z[i] * z[j]
        if warm:
            return
        self.visits += 1
        self.stats["served"] += len(self.coef)
        if self.candidate is None:
            self.stats["stopped"] += 1
            return
        self.stats["live"] += 1
        self.age += 1
        if self.mode != "permutation":
            retain = 2 ** (-1 / 256)
            self.gram *= retain
            self.gram += (1-retain) * residual * np.outer(z, z)
            np.fill_diagonal(self.gram, 0.)
        self.mass *= alt / p if label else (1-alt) / (1-p)
        if self.age < 64:
            return
        e5 = sum(self.mass) / 5
        pair = self.candidate
        status = "admitted" if e5 >= 10 else "rejected"
        if status == "admitted":
            self.coef[pair] = 0.
        self.events.append((self.visits, pair, status, math.log(e5)))
        self.candidate = self.choose(pair)
        self.mass = np.ones(5)
        self.age = 0


def fixture_rows():
    rng = random.Random(SEED)
    local = Counter()
    warm, scored = [], []
    for i in range(83 + 1080):
        r = (3, 0, 8, 0, 3, 0, 8, 0, 3)[i % 9]
        x = tuple(rng.getrandbits(1) for _ in range(WIDTH))
        q = (.34, .49, .62, .71)[rng.randrange(4)]
        noise = rng.random()
        if i < 83:
            warm.append((r, q, x, int(noise < (.72 if x[-1] else .28))))
            continue
        local[r] += 1
        target = ((0, 1) if local[r] <= 64 else (3, 6)) if r == 0 else (1, 6)
        if local[r] > 192 and r == 0:
            target = (2, 5)
        y = int((x[target[0]] == x[target[1]]) != (noise < .06))
        scored.append((r, q, x, y))
    return warm, scored


def references(mode, warm, dictionaries=DICT):
    ref = {r: Reference(WIDTH, r, d, mode) for r, d in dictionaries.items()}
    for r, q, x, y in warm:
        p, _, alt = ref[r].forecast(q, x)
        ref[r].learn(x, y, p, alt, warm=True)
    return ref


def fixture():
    warm, rows = fixture_rows()
    doc = dict(version=1, technical_seed=SEED, width=WIDTH, routes=list(DICT),
               allowed_pairs={str(r): d for r,d in DICT.items()},
               inputs={"function": "test_nomination.fixture_rows", "warm": len(warm),
                       "scored": len(rows), "first_warm": warm[0], "first_scored": rows[0],
                       "rows_sha256": hashlib.sha256(json.dumps([warm,rows], separators=(",", ":")).encode()).hexdigest()},
               probes={})
    for mode in NEW:
        ref = references(mode, warm)
        sample, ends = [], []
        for t, (r, q, x, y) in enumerate(rows, 1):
            o = ref[r]
            pair = o.candidate
            p, shadow, alt = o.forecast(q, x)
            o.learn(x, y, p, alt)
            if r != 8 and o.visits in CHECKS:
                sample.append(dict(global_visit=t, route=r, route_visit=o.visits,
                                   pair=pair, p=p, shadow=shadow, next_candidate=o.candidate,
                                   next_age=o.age, log_e5=math.log(sum(o.mass)/5) if o.candidate is not None else None))
            if o.events and o.events[-1][0] == o.visits:
                n, tested, status, e5 = o.events[-1]
                ends.append(dict(global_visit=t, route=r, route_visit=n, pair=tested,
                                 status=status, log_e5=e5, next_candidate=o.candidate))
        doc["probes"][mode] = dict(checkpoints=sample, closures=ends,
                                   rosters={str(r): list(o.coef) for r, o in ref.items()})
    return doc


def as_json(data):
    return json.dumps(data, indent=2, allow_nan=False) + "\n"


def app():
    from nomination_head import commission
    return commission


class Contract(unittest.TestCase):
    def test_reference_trajectory_and_replay(self):
        warm, rows = fixture_rows()
        for mode in NEW:
            with self.subTest(mode=mode):
                refs = references(mode, warm)
                heads = [app()(WIDTH, list(DICT), iter(warm), mode, allowed_pairs=DICT) for _ in range(2)]
                max_err = Counter()
                events = []
                partials = 0
                for t, (r, q, x, y) in enumerate(rows, 1):
                    o = refs[r]
                    p, s, alt = o.forecast(q, x)
                    pair = o.candidate
                    for head in heads:
                        prob, ticket = head.forecast(r, q, x)
                        self.assertEqual(pair, ticket.candidate_pair)
                        max_err["p"] = max(max_err["p"], abs(p-prob))
                        if s is None:
                            self.assertIsNone(ticket.shadow_probability)
                        else:
                            max_err["shadow"] = max(max_err["shadow"], abs(s-ticket.shadow_probability))
                        head.update(r, q, x, y, ticket)
                    o.learn(x, y, p, alt)
                    for head in heads:
                        state = head.window(r)
                        self.assertEqual((o.visits, o.age, o.candidate), (state["route_visit"], state["age"], state["candidate_pair"]))
                        if o.candidate is not None:
                            max_err["e5"] = max(max_err["e5"], abs(math.log(sum(o.mass)/5)-state["log_e5"]))
                            max_err["e4"] = max(max_err["e4"], abs(math.log(sum(o.mass[[0,1,3,4]])/4)-state["log_e4"]))
                        real = head.last_test
                        now = real is not None and real["step"] == t
                        self.assertEqual(now, bool(o.events and o.events[-1][0] == o.visits))
                        if now:
                            n, tested, status, e5 = o.events[-1]
                            self.assertEqual((r, n, tested, status, 64), (real["route"], real["route_visit"], real["pair"], real["status"], real["age"]))
                            max_err["event"] = max(max_err["event"], abs(real["log_e5"]-e5))
                        fitted = head.states[r]
                        np.testing.assert_allclose(fitted.main, o.main, atol=2e-14, rtol=0)
                        np.testing.assert_allclose(fitted.pair_weights, list(o.coef.values()), atol=2e-14, rtol=0)
                        if mode == "compressed":
                            np.testing.assert_array_equal(fitted.S, o.signs)
                            np.testing.assert_allclose(fitted.H, o.gram @ o.signs, atol=2e-14, rtol=0)
                        if mode == "exact":
                            direct = [o.gram[pair] for pair in o.allowed]
                            np.testing.assert_allclose(fitted.scores, direct, atol=2e-14, rtol=0)
                        if now and o.candidate is not None:
                            nom = head.last_nomination
                            remaining = set(o.allowed)-o.coef.keys()
                            count = len(remaining)-int(len(remaining)>1 and tested in remaining)
                            self.assertEqual((t,r,o.visits,o.candidate,len(remaining),count),
                                             (nom["step"],nom["route"],nom["route_visit"],nom["pair"],
                                              nom["unserved_count"],nom["eligible_count"]))
                    self.assertEqual(heads[0].last_test, heads[1].last_test)
                    if o.events and o.events[-1][0] == o.visits:
                        events.append(o.events[-1][2])
                for r in DICT:
                    partials += int(refs[r].age > 0)
                self.assertEqual(heads[0].accounting(), heads[1].accounting())
                a = heads[0].accounting()
                self.assertEqual(a["skipped_resident_visits"], 0)
                self.assertEqual(a["stop_checks"], 0)
                self.assertEqual(a["shadow_pair_products"], sum(o.stats["live"] for o in refs.values()))
                self.assertEqual(a["stopped_capacity_visits"], sum(o.stats["stopped"] for o in refs.values()))
                self.assertEqual(a["served_pair_products"], sum(o.stats["served"] for o in refs.values()))
                if mode == "permutation":
                    self.assertEqual(a["permutation_ids_scanned"],sum(o.stats["permutation_scans"] for o in refs.values()))
                else:
                    self.assertEqual(a["statistic_live_labels"], a["shadow_pair_products"])
                self.assertGreater(events.count("admitted"), 0)
                self.assertGreater(events.count("rejected"), 0)
                self.assertGreater(partials, 0)
                self.assertLess(max(max_err.values()), 2e-11)
                REPORT[mode] = dict(oracle_maximum_errors=max_err, route_visits={r:o.visits for r,o in refs.items()},
                                    decisions=dict(Counter(events)), final_partial=partials, identical_replay=True)

    def test_capacity_singleton_cold_shadow_and_snapshots(self):
        rng = random.Random(773771)
        for mode in NEW:
            for allowed in (ALL, [(0, 3)], []):
                h = app()(WIDTH, [1], [], mode, allowed_pairs={1:allowed})
                o = Reference(WIDTH, 1, allowed, mode)
                for t in range(1, 301):
                    x = np.array([rng.randrange(2) for _ in range(WIDTH)], dtype=np.uint8)
                    original = x.copy()
                    p, s, alt = o.forecast(.5, x)
                    actual, ticket = h.forecast(1, .5, x)
                    self.assertAlmostEqual(actual, p, places=13)
                    self.assertEqual(ticket.candidate_pair, o.candidate)
                    if o.candidate and o.age == 0:
                        self.assertAlmostEqual(ticket.shadow_probability, sum(alt)/5, places=13)
                    y = int(x[o.candidate[0]] == x[o.candidate[1]]) if o.candidate else t%2
                    if t == 1:
                        x[:] = 1-x
                        self.assertFalse(np.shares_memory(x, ticket.signs))
                        with self.assertRaises(ValueError):
                            h.update(1,.5,x,y,ticket)
                        with self.assertRaises(ValueError):
                            ticket.signs[0] = 1
                    h.update(1,.5,original,y,ticket)
                    with self.assertRaises(ValueError):
                        h.update(1,.5,original,y,ticket)
                    o.learn(original,y,p,alt)
                self.assertEqual(len(h.states[1].ids), min(4, len(allowed)))
                self.assertEqual(h.window(1)["kind"], "stopped")
                a = h.accounting()
                self.assertEqual(a["shadow_pair_products"], 64*min(4,len(allowed)))
                self.assertEqual(a["stopped_capacity_visits"], 300-64*min(4,len(allowed)))
        REPORT["capacity_singleton_empty"] = {"live_labels": [256,64,0], "route_visits_each":300,
                                             "cold_each_open":True, "ticket_isolated":True}

    def test_single_unserved_retry_and_cold_tie(self):
        for mode in NEW:
            h = app()(WIDTH, [0], [], mode, allowed_pairs={0:[(1,3)]})
            for k in range(177):
                x = ((k//2)%2,)*WIDTH
                p, tk = h.forecast(0,.5,x)
                self.assertEqual(tk.candidate_pair, (1,3))
                h.update(0,.5,x,k%2,tk)
            self.assertEqual(h.accounting()["terminal_rejections"], 2)
            self.assertEqual(h.window(0)["age"], 49)
        # All features agree, so all exact scores tie. Identical columns of the
        # filtered sub-dictionary also tie in the compressed decoder.
        for mode in ("exact","compressed"):
            dictionary = ALL
            r = 0
            if mode == "compressed":
                s = sign_matrix(WIDTH, r)
                repeated = next((i,j) for i,j in ALL if np.array_equal(s[i],s[j]))
                k = next(k for k in range(WIDTH) if k not in repeated)
                dictionary = sorted(tuple(sorted((j,k))) for j in repeated)
            h = app()(WIDTH, [r], [], mode, allowed_pairs={r:dictionary})
            for t in range(64):
                x = (1,)*WIDTH
                _,tk = h.forecast(r,.5,x)
                h.update(r,.5,x,t%2,tk)
            self.assertEqual(h.window(r)["candidate_pair"],dictionary[1])
        REPORT["retry_sole_candidate_and_lex_tie"] = True

    def test_inherited_calendars(self):
        path = HERE.parents[1]/"round_09/prototype"
        sys.path.insert(0,str(path))
        import stop_head
        for name, old in (("lex64","fixed64"),("early","early")):
            for filtered in (False, True):
                allowed = {0:[(0,1),(0,2),(1,2)]} if filtered else None
                h = app()(3,[0],[],name,allowed_pairs=allowed)
                prev = stop_head.commission(3,[0],[],old,allowed_pairs=allowed)
                rng = random.Random(777531)
                for t in range(700):
                    x = [rng.getrandbits(1) for _ in range(3)]
                    y = int(x[0] == x[1]) if t < 64 else rng.randrange(2)
                    p,a = h.forecast(0,.5,x)
                    q,b = prev.forecast(0,.5,x)
                    self.assertEqual((p,a.candidate_pair,a.shadow_probability),(q,b.candidate_pair,b.shadow_probability))
                    h.update(0,.5,x,y,a)
                    prev.update(0,.5,x,y,b)
                    self.assertEqual(h.window(0), prev.window(0))
                    self.assertEqual(h.last_test, prev.last_test)
                acc = h.accounting()
                self.assertGreater(acc["skipped_resident_visits"], 0)
                if name == "early":
                    self.assertGreater(acc["abandoned"], 0)
                else:
                    self.assertEqual(acc["abandoned"], 0)
                REPORT[f"{name}_{'filter' if filtered else 'raw'}"] = {"visits":700, "skips":acc["skipped_resident_visits"],
                                                                        "abandoned":acc["abandoned"],"bit_exact":True}


if __name__ == "__main__":
    if sys.argv[1:] == ["--emit-contract"]:
        (HERE/"nomination_fixture.json").write_text(as_json(fixture()))
    else:
        assert json.loads((HERE/"nomination_fixture.json").read_text()) == json.loads(as_json(fixture()))
        report = unittest.TextTestRunner(verbosity=2).run(unittest.defaultTestLoader.loadTestsFromTestCase(Contract))
        if not report.wasSuccessful():
            sys.exit(1)
        sources = [Path(__file__), HERE/"nomination_fixture.json", HERE/"nomination_head.py"]
        result = dict(status="PASS", tests=report.testsRun, details=REPORT,
                      sha256={p.name: hashlib.sha256(p.read_bytes()).hexdigest() for p in sources})
        (HERE/"verification.json").write_text(as_json(result))
