"""Replay independent FixedBanks and enumerate prunings on deterministic trees."""
import copy
from hashlib import sha256
from itertools import product
import json
import math
from pathlib import Path
import sys
from types import SimpleNamespace
import unittest

import numpy as np

HERE = Path(__file__).resolve().parent
COORD = HERE.parents[1]
FIXED = COORD / "round_03/checks/fixed_bank.py"
BRANCH = COORD.parent / "continuation_20261120/application/shared_offset/branch.py"
sys.path.insert(0, str(FIXED.parent))
sys.path.insert(0, str(BRANCH.parent))
from fixed_bank import FixedBank
from branch import CalibratedGrowth, Leaf
from bank_growth import BankGrowth


def fixture():
    for k in range(240):
        a, b = k % 2, (k // 2) % 2
        yield (.35, .45, .55, .65, .5)[k % 5], (a, b), a if k < 64 else b


def route(tree, bits):
    node_id = 0
    path = []
    while isinstance(tree.nodes[node_id], tuple):
        feature, left = tree.nodes[node_id]
        path.append(node_id)
        node_id = left + bits[feature]
    return path, node_id


def warm_tree(rows, cap):
    tree = CalibratedGrowth(2, cap=cap)
    for base, bits, y in rows:
        leaf_id = route(tree, bits)[1]
        tree.update(base, bits, y, leaf_id)
    return tree


def isolated_bank(leaf):
    # Round three's actual FixedBank sees a single trained leaf.
    return FixedBank(SimpleNamespace(j=2, nodes=[leaf]))


def log_likelihood(p, y):
    return math.log(p) if y else math.log1p(-p)


def logmeanexp(logs):
    peak = max(logs)
    return peak + math.log(math.fsum(math.exp(x - peak) for x in logs) / len(logs))


def posterior_forecast(logs, probs):
    peak = max(logs)
    weights = [math.exp(ell - peak) for ell in logs]
    return math.fsum(w*p for w, p in zip(weights, probs)) / math.fsum(weights)


def compare_bank(actual, expected):
    for field in ("incumbent", "sides", "log_odds"):
        np.testing.assert_allclose(getattr(actual, field), getattr(expected, field), rtol=0, atol=1e-12)


RECEIPTS = []


class BankGrowthTests(unittest.TestCase):
    def verify_fixture(self, cut, cap, postcut_nodes):
        rows = list(fixture())
        source = warm_tree(rows[:cut], cap)
        source_snapshot = copy.deepcopy(source)
        model = BankGrowth(source)
        hard_ref = copy.deepcopy(source)
        fixed_ref = FixedBank(source)
        bank_refs = {i: isolated_bank(leaf) for i, leaf in enumerate(source.nodes)
                     if isinstance(leaf, Leaf)}
        coins = [dict(zip(postcut_nodes, assignment))
                 for assignment in product((False, True), repeat=len(postcut_nodes))]
        logs = [0.] * len(coins)
        log_local = log_global = 0.
        endpoint_logs = [0., 0.]  # always stop = cut-time fixed, always continue = hard
        newly_open = set()
        candidate_work = visits_to_banks = visits_to_nested = one_gate_visits = 0
        max_identity_error = max_probability_error = 0.
        self.assertEqual(set(model.banks), set(bank_refs))
        for (base, bits, y) in rows[cut:]:
            path, leaf = route(hard_ref, bits)
            post_path = [i for i in path if i in newly_open]
            warm_leaf = route(source, bits)[1]
            self.assertEqual(warm_leaf, post_path[0] if post_path else leaf)
            active = post_path + [leaf]
            tickets = {node: bank_refs[node].forecast(base, bits) for node in active}
            hard = tickets[leaf][0]
            fixed, fixed_ticket = fixed_ref.forecast(base, bits)
            self.assertEqual(fixed, tickets[warm_leaf][0])
            local, visit = model.forecast(base, bits)
            self.assertEqual((visit.deployment_leaf, visit.leaf_id), (warm_leaf, leaf))
            self.assertEqual([s.node_id for s in visit.steps], post_path)
            self.assertEqual(visit.fixed_probability, fixed)
            self.assertEqual(visit.hard_probability, hard)
            if not post_path:
                self.assertEqual((local, visit.global_probability), (fixed, fixed))
            for step in visit.steps:
                self.assertEqual(step.parent_probability, tickets[step.node_id][0])
            # Each independent depth-wise coin makes a permanent stop or
            # continue decision. Integrating even currently unexposed coins
            # gives exactly the prior over the realized tree's prunings.
            expert_p = []
            for choice in coins:
                use = next((i for i in post_path if not choice[i]), leaf)
                expert_p.append(tickets[use][0])
            q_local = posterior_forecast(logs, expert_p)
            q_global = posterior_forecast(endpoint_logs, [fixed, hard])
            max_probability_error = max(max_probability_error, abs(local - q_local),
                                        abs(visit.global_probability - q_global))
            if len(newly_open) <= 1:
                self.assertAlmostEqual(local, visit.global_probability, places=13)
                one_gate_visits += int(bool(newly_open))
            for j, p in enumerate(expert_p):
                logs[j] += log_likelihood(p, y)
            log_local += log_likelihood(local, y)
            log_global += log_likelihood(visit.global_probability, y)
            endpoint_logs[0] += log_likelihood(fixed, y)
            endpoint_logs[1] += log_likelihood(hard, y)
            max_identity_error = max(max_identity_error, abs(log_local - logmeanexp(logs)),
                                     abs(log_global - logmeanexp(endpoint_logs)))
            fixed_ref.update(base, y, fixed_ticket)
            for i, (_, ticket) in tickets.items():
                bank_refs[i].update(base, y, ticket)
            visits_to_banks += len(tickets)
            visits_to_nested += int(len(post_path) >= 2)
            candidate_work += 2 * int(1 + len(hard_ref.events) < cap)
            old_leaf = hard_ref.nodes[leaf]
            hard_ref.update(base, bits, y, leaf)
            model.update(base, bits, y, visit)
            self.assertEqual(candidate_work, model.candidate_side_updates)
            self.assertAlmostEqual(model.global_log_odds, endpoint_logs[1] - endpoint_logs[0], places=11)
            if hard_ref.nodes[leaf] is not old_leaf:
                self.assertIn(leaf, postcut_nodes)
                newly_open.add(leaf)
                self.assertEqual(model.gate_odds[leaf], 0.)
                _, left = hard_ref.nodes[leaf]
                for child in (left, left + 1):
                    split_leaf = hard_ref.nodes[child]
                    bank_refs[child] = isolated_bank(split_leaf)
                    got = model.banks[child]
                    np.testing.assert_array_equal(got.incumbent, split_leaf.weights)
                    np.testing.assert_array_equal(got.sides, np.zeros((2, 2, 5)))
                    np.testing.assert_array_equal(got.log_odds, np.log([.5, .25, .25]))
            self.assertEqual(set(model.gate_odds), newly_open)
            self.assertEqual(set(model.banks), set(bank_refs))
            for i in active:
                compare_bank(model.banks[i], bank_refs[i].banks[0])
        self.assertEqual(newly_open, set(postcut_nodes))
        for event, reference in zip(model.tree.events, hard_ref.events, strict=True):
            self.assertEqual({field: event[field] for field in reference}, reference)
        if cap == 4:
            self.assertEqual([e["sample"] for e in hard_ref.events], [32, 114, 115])
        self.assertLess(max_probability_error, 1e-12)
        self.assertLess(max_identity_error, 1e-10)
        self.assertEqual(len(model.banks), len([n for n in source.nodes if isinstance(n, Leaf)])
                         + 2 * len(postcut_nodes))
        self.assertEqual(source.events, source_snapshot.events)
        self.assertEqual(source.seen, cut)
        for i, node in enumerate(source.nodes):
            if isinstance(node, Leaf):
                for field in ("weights", "searches", "branch_counts", "null_grid"):
                    np.testing.assert_array_equal(getattr(node, field), getattr(source_snapshot.nodes[i], field))
                    for bank in model.banks.values():
                        self.assertFalse(np.shares_memory(bank.sides, getattr(node, field)))
                        self.assertFalse(np.shares_memory(bank.incumbent, getattr(node, field)))
        for i, ref in bank_refs.items():
            compare_bank(model.banks[i], ref.banks[0])
        payload = sum(a.nbytes for bank in model.banks.values()
                      for a in (bank.sides, bank.incumbent, bank.log_odds))
        self.assertEqual(payload, len(model.banks) * (5 + 2*2*5 + 1 + 2) * 8)
        RECEIPTS.append({"cut": cut, "cap": cap, "scored_visits": len(rows)-cut,
                         "postcut_promoted_ids": sorted(newly_open),
                         "rows_after_exactly_one_postcut_promotion": one_gate_visits,
                         "nested_gate_visits": visits_to_nested, "visited_bank_evaluations": visits_to_banks,
                         "bank_payload_bytes": payload, "candidate_side_updates": candidate_work,
                         "max_probability_error": max_probability_error, "max_joint_error_nats": max_identity_error})
        return visits_to_nested

    def test_nested_branch_prunings_against_every_fixed_policy(self):
        self.assertGreater(self.verify_fixture(16, 4, (0, 1, 2)), 0)

    def test_disjoint_cut_routes_against_every_fixed_policy(self):
        self.assertEqual(self.verify_fixture(48, 4, (1, 2)), 0)

    def test_fully_capped_warm_tree_matches_fixed_bank(self):
        self.assertEqual(self.verify_fixture(48, 2, ()), 0)

    def test_ticket_checks_before_mutation_and_separate_banks(self):
        warm = warm_tree(list(fixture())[:48], 4)
        first, second = BankGrowth(warm), BankGrowth(warm)
        q = .42
        bits = np.array([1, 0])
        p, ticket = first.forecast(q, bits)
        bits[0] = 0  # Caller side array may change after the prediction.
        for model, base, flags, outcome in (
                (first, q, bits, 1), (second, q, (1, 0), 1),
                (first, .6, (1, 0), 1), (first, q, (1, 0), 2)):
            with self.assertRaises(ValueError):
                model.update(base, flags, outcome, ticket)
            self.assertEqual(model.tree.seen, 48)
            self.assertEqual(model.forecast(q, (1, 0))[0], p)
        first.update(q, (1, 0), 1, ticket)
        with self.assertRaises(ValueError):
            first.update(q, (1, 0), 1, ticket)
        self.assertEqual(first.tree.seen, 49)
        for node in (1, 2):
            b = first.banks[node]
            self.assertFalse(np.shares_memory(b.sides, first.tree.nodes[node].searches))
            self.assertFalse(np.shares_memory(b.incumbent, first.tree.nodes[node].weights))
            for key in ("sides", "incumbent", "log_odds"):
                self.assertFalse(np.shares_memory(getattr(b, key), getattr(second.banks[node], key)))


if __name__ == "__main__":
    record = "--receipt" in sys.argv
    if record:
        sys.argv.remove("--receipt")
    tests = unittest.main(exit=False).result
    if record and tests.wasSuccessful():
        files = (Path(__file__), HERE / "bank_growth.py", FIXED, BRANCH)
        receipt = {"status": "PASS", "tests": tests.testsRun, "fixtures": RECEIPTS,
                   "sha256": {p.name: sha256(p.read_bytes()).hexdigest() for p in files}}
        (HERE / "unit_checks.json").write_text(json.dumps(receipt, indent=2) + "\n")
    sys.exit(int(not tests.wasSuccessful()))
