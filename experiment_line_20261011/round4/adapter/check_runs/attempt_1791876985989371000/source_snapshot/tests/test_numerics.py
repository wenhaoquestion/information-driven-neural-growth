"""Synthetic-only retained-transition tests; run only under a root batch lease."""
from __future__ import annotations

import ast
import copy
import importlib.util
import math
from pathlib import Path
import sys
import unittest
from unittest import mock

import numpy as np

sys.path.insert(0, str(Path(__file__).resolve().parents[1]))
import numerics as num


def load_original():
    num.verify_source_bindings()
    project = Path(__file__).resolve().parents[4]
    source = project / "experiment_line_20261011/round2/code/controller.py"
    spec = importlib.util.spec_from_file_location("e03_synthetic_reference_controller", source)
    module = importlib.util.module_from_spec(spec)
    sys.modules[spec.name] = module
    old_bytecode = sys.dont_write_bytecode
    sys.dont_write_bytecode = True
    try:
        spec.loader.exec_module(module)
    finally:
        sys.dont_write_bytecode = old_bytecode
    return module


class NumericalSemantics(unittest.TestCase):
    @classmethod
    def setUpClass(cls):
        cls.old = load_original()

    def data(self, n=9, d=6, seed=101):
        rng = np.random.default_rng(seed)
        return rng.normal(size=(n, d)), rng.integers(0, 6, size=n, dtype=np.int64)

    def state_equal(self, a, b):
        for group in num.GROUPS:
            for key in num.KEYS:
                np.testing.assert_array_equal(a[group][key], b[group][key])
        for key in ("ids", "born"):
            np.testing.assert_array_equal(a[key], b[key])
        self.assertEqual(a["step"], b["step"])
        self.assertEqual(a["next_id"], b["next_id"])

    def row(self, losses, width, kind, order, ce=None):
        vec = np.asarray(losses, dtype=np.float64)
        return dict(losses=vec, ce=float(vec.mean()) if ce is None else ce,
                    width=width, kind=kind, order=order,
                    state=num.init(19, width, 6))

    def test_init_and_absolute_streams_match_source(self):
        for seed in (0, 11, 73):
            for h in (3, 4, 8):
                self.state_equal(num.init(seed, h, 6), self.old.init(seed, h, 6, 6))
            for epoch in (0, 4, 18, 120, 121):
                actual = num.batches(seed, epoch, 11, 4)
                expected = self.old.batches(seed, epoch, 11, 4)
                for a, b in zip(actual, expected):
                    np.testing.assert_array_equal(a, b)
                self.assertEqual([len(v) for v in actual], [4, 4, 3])
        with self.assertRaises(ValueError):
            num.batches(0, -1, 11, 4)

    def test_complete_adam_transition_matches_source(self):
        x, y = self.data()
        for clip in (5., .001):
            a = num.init(11, 4, 6)
            b = self.old.init(11, 4, 6, 6)
            visits = []
            for epoch in (0, 1):
                bs = num.batches(11, epoch, len(y), 4)
                actual = num.train_epoch(a, x, y, bs, clip=clip, progress=visits.append)
                expected = self.old.train(b, x, y, bs, .003, {"clip": clip}, self.old.Ledger())
                self.assertEqual(actual, expected)
                self.state_equal(a, b)
            self.assertEqual(visits, [4, 4, 1] * 2)

    def test_birth_deletion_full_state_and_branch_isolation(self):
        x, y = self.data()
        parent = num.init(23, 4, 6)
        num.train_epoch(parent, x, y, num.batches(23, 0, len(y), 4))
        before = copy.deepcopy(parent)
        outgoing = np.arange(12, dtype=np.float64).reshape(2, 6) / 10
        grown = num.grow(parent, outgoing, 4)
        expected = self.old.grow(parent, outgoing, 4)
        self.state_equal(grown, expected)
        self.state_equal(parent, before)
        self.assertEqual(grown["step"], parent["step"])
        np.testing.assert_array_equal(grown["ids"], np.arange(6))
        np.testing.assert_array_equal(grown["born"], [0, 0, 0, 0, 4, 4])
        for group in num.GROUPS:
            np.testing.assert_array_equal(grown[group]["c"], parent[group]["c"])
            np.testing.assert_array_equal(grown[group]["w"][:, :4], parent[group]["w"])
        np.testing.assert_array_equal(grown["p"]["w"][:, 4:], 0)
        np.testing.assert_array_equal(grown["p"]["b"][4:], 0)
        np.testing.assert_array_equal(grown["age"]["v"][4:], 0)
        # Mathematical function preservation permits last-bit BLAS-shape effects.
        np.testing.assert_allclose(self.old.forward(grown, x)[0], self.old.forward(parent, x)[0], rtol=0, atol=2e-15)
        stream = num.batches(23, 19, len(y), 4)
        num.train_epoch(grown, x, y, stream)
        self.old.train(expected, x, y, stream, .003, {"clip": 5.}, self.old.Ledger())
        self.state_equal(grown, expected)
        np.testing.assert_array_equal(grown["age"]["w"][:, 4:], 3)
        np.testing.assert_array_equal(grown["age"]["w"][:, :4], 6)
        removed = num.remove(grown, [1, 4])
        self.state_equal(removed, self.old.remove(grown, [1, 4]))
        np.testing.assert_array_equal(removed["ids"], [0, 2, 3, 5])
        self.assertEqual(removed["next_id"], 6)
        clone = num.clone(parent)
        for group in num.GROUPS:
            clone[group]["w"][0, 0] += 1
        clone["ids"][0] = 91
        self.state_equal(parent, before)
        self.state_equal(num.clone(before), before)  # Full-state rollback image.
        self.assertEqual(len(num.remove(parent, [0])["ids"]), 3)

    def test_newborn_gradient_changes_global_clip_of_old_blocks(self):
        x = np.ones((3, 6), dtype=np.float64)
        y = np.zeros(3, dtype=np.int64)
        parent = num.init(5, 4, 6)
        for a in parent["p"].values():
            a.fill(0)
        grown = num.grow(parent, np.array([[1e6, -1e6, 0, 0, 0, 0]], dtype=np.float64), 4)
        g0 = self.old.gradients(parent, x, y)
        g1 = self.old.gradients(grown, x, y)
        norm0 = float(np.sqrt(sum(np.sum(v * v) for v in g0.values())))
        norm1 = float(np.sqrt(sum(np.sum(v * v) for v in g1.values())))
        self.assertLess(norm0, 5)
        self.assertGreater(norm1, 5)
        np.testing.assert_array_equal(g0["c"], g1["c"])
        reference = copy.deepcopy(grown)
        self.old.adam(reference, g1, .003, 5.)
        bs = [np.arange(3, dtype=np.int64)]
        self.assertEqual(num.train_epoch(parent, x, y, bs), (1, 0))
        self.assertEqual(num.train_epoch(grown, x, y, bs), (1, 1))
        self.state_equal(grown, reference)
        self.assertLess(np.linalg.norm(grown["m"]["c"]), np.linalg.norm(parent["m"]["c"]))

    def test_shared_forward_and_gate_exact_source_values(self):
        x, y = self.data()
        s = num.init(7, 5, 6)
        expected = self.old.metrics(s, x, y)
        with mock.patch.object(num, "_forward", wraps=num._forward) as forward:
            actual = num.shared_metrics(s, x, y)
            self.assertEqual(forward.call_count, 1)
        np.testing.assert_array_equal(actual["losses"], self.old.losses(s, x, y))
        self.assertEqual(actual["ce"], expected["ce"])
        self.assertEqual(actual["accuracy"], expected["accuracy"])
        with mock.patch.object(num, "_forward", wraps=num._forward) as forward:
            queried = num.gate(s, x, y)
            self.assertEqual(forward.call_count, 1)
        self.assertEqual(set(queried), {"losses", "ce"})
        self.assertEqual(queried["ce"], actual["ce"])
        np.testing.assert_array_equal(queried["losses"], actual["losses"])

    def test_growth_proposal_matches_source_and_keeps_qr(self):
        x, y = self.data(n=11)
        s = num.init(13, 4, 6)
        expected, em = self.old.proposal(s, x, y, 4, 4, 13, False, self.old.Ledger())
        with mock.patch.object(num.np.linalg, "qr", wraps=np.linalg.qr) as qr:
            actual, am = num.proposal(s, x, y, 4, 4, 13)
            self.assertEqual(qr.call_count, 1)
        np.testing.assert_array_equal(actual, expected)
        for key in ("singular_values", "scale", "matrix_sha256", "randomized"):
            self.assertEqual(am[key], em[key])
        self.assertTrue(am["qr_executed"])

    def test_two_value_paired_boundary_and_legacy_v1_witness(self):
        base = self.row([.1, .1], 8, "continue", 0)
        alt = self.row([.08, .10400000000000001], 12, "grow", 1)
        self.assertIs(num.select_pair(base, alt), base)
        self.assertEqual(alt["mean_gain"], .008)
        self.assertEqual(alt["empirical_se"], .012000000000000004)
        original_rows = copy.deepcopy([base, alt])
        self.assertIs(self.old.select_candidate(original_rows, self.old.DEFAULT), original_rows[0])
        source = Path(__file__).resolve().parents[2] / "cost_contract/contract.py"
        tree = ast.parse(source.read_text())
        fn = next(n for n in tree.body if isinstance(n, ast.FunctionDef) and n.name == "accept_challenger")
        namespace = {"math": math}
        exec(compile(ast.Module(body=[fn], type_ignores=[]), str(source), "exec"), namespace)
        self.assertTrue(namespace["accept_challenger"]("grow", 8, 12, base["ce"], alt["ce"], alt["empirical_se"]))

    def test_strict_growth_inclusive_deletion_and_independent_scores(self):
        for gain, expected in ((.002, False), (np.nextafter(.002, math.inf), True)):
            base = self.row([gain, gain], 8, "continue", 0)
            alt = self.row([0., 0.], 12, "grow", 1)
            num.select_pair(base, alt)
            self.assertEqual(alt["eligible"], expected)
        for loss, expected in ((.002, True), (np.nextafter(.002, math.inf), False)):
            base = self.row([0., 0.], 8, "continue", 0)
            alt = self.row([loss, loss], 7, "delete", 1)
            num.select_pair(base, alt)
            self.assertEqual(alt["eligible"], expected)
        # Eligibility and score inputs are distinct: better paired losses cannot
        # override an inferior supplied independent CE score.
        base = self.row([.1, .1], 8, "continue", 0, ce=0.)
        alt = self.row([.09, .09], 12, "grow", 1, ce=.2)
        self.assertIs(num.select_pair(base, alt), base)
        self.assertTrue(alt["eligible"])
        for alt_width in (7, 8, 9):
            base = self.row([0., 0.], 8, "continue", 0, ce=-.001 * 8)
            alt = self.row([0., 0.], alt_width, "delete", 1, ce=-.001 * alt_width)
            chosen = num.select_pair(base, alt)
            self.assertEqual(base["score"], alt["score"])
            self.assertIs(chosen, alt if alt_width < 8 else base)

    def test_screened_selector_retains_self_statistics_and_means(self):
        rows = [self.row([.3, .31, .29], 8, "continue", 0),
                self.row([.28, .29, .27], 12, "grow", 1),
                self.row([.301, .311, .291], 7, "delete", 2)]
        expected = copy.deepcopy(rows)
        old_selected = self.old.select_candidate(expected, self.old.DEFAULT)
        with mock.patch.object(num, "_paired", wraps=num._paired) as paired:
            selected = num.select_screened(rows)
            self.assertEqual(paired.call_count, 3)
        self.assertEqual(selected["order"], old_selected["order"])
        for actual, reference in zip(rows, expected):
            for key in ("mean_gain", "empirical_se", "eligible", "score"):
                self.assertEqual(actual[key], reference[key])

    def test_cached_and_near_tie_fallback_match_original(self):
        x, y = self.data(n=13)
        for force_tie in (False, True):
            s = num.init(17, 4, 6)
            if force_tie:
                s["p"]["v"].fill(0)
                s["ids"] = s["ids"][::-1].copy()
            cfg = dict(self.old.DEFAULT)
            diagnostics = []
            old_rank, old_base = self.old.rank_units_cached(s, x, y, 4, cfg, self.old.Ledger(), diagnostics)
            actual, base, meta = num.rank_cached(s, x, y, 4, cfg)
            self.assertEqual(actual, old_rank)
            np.testing.assert_array_equal(base, old_base)
            self.assertEqual(meta["path"], diagnostics[0]["path"])
            self.assertEqual(meta["fallback"], force_tie)
            if force_tie:
                self.assertEqual([r[1] for r in actual], [0, 1, 2, 3])
                self.assertEqual([r[2] for r in actual], [3, 2, 1, 0])
        s = num.init(17, 4, 6)
        s["born"][:] = 4
        actual, base, meta = num.rank_cached(s, x, y, 4, {"probation": 2})
        self.assertEqual(actual, [])
        self.assertEqual(meta["eligible"], 0)
        self.assertFalse(meta["fallback"])

    def test_all_computed_norms_checked_and_identity_order_preserved(self):
        s = num.init(9, 4, 6)
        s["p"]["v"][:] = np.arange(24, dtype=np.float64).reshape(4, 6)
        np.testing.assert_array_equal(num.norms(s), (s["p"]["v"] * s["p"]["v"]).sum(1))
        s["born"][-1] = 24  # Invalid computed norm may belong to a young unit.
        s["p"]["v"][-1] = 1e308
        with np.errstate(over="ignore"), self.assertRaises(FloatingPointError):
            num.norms(s)

    def test_nonfinite_intermediate_and_state_fail_whole_call(self):
        x, y = self.data()
        for group in ("p", "m", "v"):
            s = num.init(3, 4, 6)
            s[group]["w"][0, 0] = math.nan
            with self.assertRaises(FloatingPointError):
                num.gate(s, x, y)
        s = num.init(3, 4, 6)
        s["v"]["w"][0, 0] = -1
        with self.assertRaises(FloatingPointError):
            num.validate_state(s)
        s = num.init(3, 4, 6)
        s["age"]["w"][0, 0] = 1
        with self.assertRaises(ValueError):
            num.validate_state(s)
        s = num.init(3, 4, 6)
        s["p"]["w"].fill(1e308)
        with np.errstate(over="ignore", invalid="ignore"), self.assertRaises(FloatingPointError):
            num.gate(s, np.full((2, 6), 2.), np.zeros(2, dtype=np.int64))
        # Inf preactivation would be concealed by tanh without its explicit check.
        s = num.init(3, 4, 6)
        with mock.patch.object(num.np.linalg, "svd", return_value=(np.full((6, 6), np.nan), np.ones(6), np.eye(6))):
            with self.assertRaises(FloatingPointError):
                num.proposal(s, x, y, 4, 4, 3)
        with self.assertRaises(ValueError):
            num.rank_cached(s, x.astype(np.float32), y, 4, {"probation": 2})

    def test_invalid_selection_statistics_are_not_rejections(self):
        for key in ("continuation", "challenger"):
            for value in (math.nan, math.inf, -math.inf):
                base = self.row([.1, .1], 8, "continue", 0)
                alt = self.row([.09, .09], 12, "grow", 1)
                (base if key == "continuation" else alt)["ce"] = value
                with self.assertRaises(FloatingPointError):
                    num.select_pair(base, alt)
        for vector in ([math.nan, 0.], [math.inf, 0.]):
            base = self.row([.1, .1], 8, "continue", 0)
            alt = self.row(vector, 12, "grow", 1, ce=0.)
            with self.assertRaises(FloatingPointError):
                num.select_pair(base, alt)
        base = self.row([1e200, -1e200], 8, "continue", 0, ce=0.)
        alt = self.row([0., 0.], 12, "grow", 1)
        with np.errstate(over="ignore", invalid="ignore"), self.assertRaises(FloatingPointError):
            num.select_pair(base, alt)  # Finite gain vector, nonfinite ddof=1 SE.

    def test_progress_callback_sees_completed_mutable_state(self):
        x, y = self.data()
        s = num.init(31, 4, 6)
        observations = []
        def stop_after_first(n):
            observations.append((n, s["step"]))
            raise RuntimeError("synthetic post-batch interruption")
        with self.assertRaisesRegex(RuntimeError, "post-batch"):
            num.train_epoch(s, x, y, num.batches(31, 0, len(y), 4), progress=stop_after_first)
        self.assertEqual(observations, [(4, 1)])
        self.assertEqual(s["step"], 1)
        expected = self.old.init(31, 4, 6, 6)
        first = self.old.batches(31, 0, len(y), 4)[:1]
        self.old.train(expected, x, y, first, .003, {"clip": 5.}, self.old.Ledger())
        self.state_equal(s, expected)

    def test_partial_growth_allocation_is_exposed_on_original_exception(self):
        s = num.init(41, 4, 6)
        before = copy.deepcopy(s)
        outgoing = np.ones((1, 6), dtype=np.float64)
        concatenate = np.concatenate
        call_count = 0
        fault = MemoryError("synthetic second concatenation failure")
        def fail_second(*args, **kwargs):
            nonlocal call_count
            call_count += 1
            if call_count == 2:
                raise fault
            return concatenate(*args, **kwargs)
        with mock.patch.object(num.np, "concatenate", side_effect=fail_second):
            with self.assertRaises(MemoryError) as caught:
                num.grow(s, outgoing, 4)
        self.assertIs(caught.exception, fault)
        record = caught.exception.numerical_partial_states[-1]
        self.assertEqual(record["operation"], "grow")
        partial = record["state"]
        self.assertEqual(partial["p"]["w"].shape, (6, 5))
        self.assertEqual(partial["p"]["b"].shape, (4,))
        self.assertEqual(record["available_partial_arrays"]["pending_extra"].shape, (1,))
        self.state_equal(s, before)

    def test_partial_deepcopy_and_completed_deletion_are_retained(self):
        s = num.init(43, 4, 6)
        copied_array = s["p"]["w"].copy()
        copied_root = {"p": {"w": copied_array}}
        spare = np.ones(2, dtype=np.float64)
        fault = MemoryError("synthetic deepcopy failure")
        def partial_deepcopy(value, memo):
            memo[id(value)] = copied_root
            memo[id(value["p"]["w"])] = copied_array
            memo[123] = spare
            raise fault
        with mock.patch.object(num.copy, "deepcopy", side_effect=partial_deepcopy):
            with self.assertRaises(MemoryError) as caught:
                num.clone(s)
        record = caught.exception.numerical_partial_states[0]
        self.assertIs(caught.exception, fault)
        self.assertIs(record["state"], copied_root)
        self.assertEqual(list(record["available_partial_arrays"]), ["123"])
        self.assertIs(record["available_partial_arrays"]["123"], spare)
        validate = num.validate_state
        targets = []
        def fail_deleted(state, *args, **kwargs):
            if len(state["ids"]) == 3:
                targets.append(state)
                raise FloatingPointError("synthetic target validation failure")
            return validate(state, *args, **kwargs)
        with mock.patch.object(num, "validate_state", side_effect=fail_deleted):
            with self.assertRaises(FloatingPointError) as caught:
                num.remove(s, [1])
        record = caught.exception.numerical_partial_states[0]
        self.assertIs(record["state"], targets[0])
        np.testing.assert_array_equal(record["state"]["ids"], [0, 2, 3])
        self.assertEqual(record["indices"], [1])

    def test_failed_rank_fallback_retains_current_edited_state(self):
        x, y = self.data()
        s = num.init(47, 4, 6)
        s["p"]["v"].fill(0)  # Force the inherited near-tie fallback.
        original_gate = num.gate
        fault = FloatingPointError("synthetic deleted fallback gate failure")
        def fail_deleted(state, *args):
            if len(state["ids"]) == 3:
                raise fault
            return original_gate(state, *args)
        with mock.patch.object(num, "gate", side_effect=fail_deleted):
            with self.assertRaises(FloatingPointError) as caught:
                num.rank_cached(s, x, y, 4, {"probation": 2})
        self.assertIs(caught.exception, fault)
        record = caught.exception.numerical_partial_states[-1]
        self.assertEqual(record["operation"], "rank_cached.physical_deletion_fallback")
        self.assertEqual(record["physical_index"], 0)
        np.testing.assert_array_equal(record["state"]["ids"], [1, 2, 3])
        self.assertEqual(record["available_partial_arrays"]["base"].shape, (len(y),))


if __name__ == "__main__":
    unittest.main()
