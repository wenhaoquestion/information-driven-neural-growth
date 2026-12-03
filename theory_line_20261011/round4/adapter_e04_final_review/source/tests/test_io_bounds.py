"""Scalar/resource checks only. Root's single launch lease is mandatory."""
import json
import os
from pathlib import Path
import tempfile
import unittest
from unittest.mock import patch

from io_bounds import (AggregateBudget, AggregateQuotaExceeded, COUNTER_ALLOWANCE,
                       full_state_bytes, future_call_envelope, future_storage_envelope,
                       main_shape_admission_pair_bytes, inventory,
                       trace_object_model)
from run_checks import source_files, prior_spent


class IOBoundsTests(unittest.TestCase):
    def setUp(self):
        output = os.environ.get('ADAPTER_TEST_OUTPUT')
        if not output:
            raise RuntimeError('checks require parent lease')
        self.root = Path(tempfile.mkdtemp(prefix=self._testMethodName + '_', dir=output))
        self.outer = AggregateBudget.from_environment()
        self.subtree_reservation = self.root / '.fixture-reservation'
        # Tests deliberately exercise their own counter failures. Admit the
        # whole bounded nested fixture once to avoid double accounting.
        self.outer.before_write(self.subtree_reservation, 256 * 1024)

    def tearDown(self):
        observed = inventory(self.root, exclude_counter=False)['bytes']
        self.assertLessEqual(observed, 256 * 1024)
        self.outer.after_write(self.subtree_reservation, observed)

    def test_atomic_peak_at_exact_ceiling_and_one_byte_over(self):
        budget = AggregateBudget(self.root, limit=COUNTER_ALLOWANCE + 12)
        target = self.root / 'target'
        budget.write_bytes(target, b'a' * 4)
        budget.write_bytes(target, b'b' * 8)
        self.assertEqual(target.read_bytes(), b'b' * 8)
        self.assertEqual(budget.snapshot()['retained'], 8)
        with self.assertRaises(AggregateQuotaExceeded):
            budget.write_bytes(target, b'c' * 5)
        self.assertEqual(target.read_bytes(), b'b' * 8)
        self.assertEqual(budget.snapshot()['peak'], COUNTER_ALLOWANCE + 12)

    def test_failed_write_keeps_unknown_allocation_reserved(self):
        budget = AggregateBudget(self.root, limit=COUNTER_ALLOWANCE + 30)
        path = self.root / 'partial'
        budget.before_write(path, 20)
        path.write_bytes(b'x' * 7)
        report = budget.reconcile()
        self.assertEqual(report['counter']['reserved'], 20)
        self.assertEqual(report['physical']['bytes'], 7)
        with self.assertRaises(AggregateQuotaExceeded):
            budget.before_write(self.root / 'later', 11)

    def test_external_growth_is_detected_not_credited(self):
        budget = AggregateBudget(self.root)
        (self.root / 'untracked').write_bytes(b'not admitted')
        with self.assertRaises(AggregateQuotaExceeded):
            budget.reconcile()

    def test_append_and_replacement_across_two_instances(self):
        left = AggregateBudget(self.root)
        right = AggregateBudget(self.root)
        path = self.root / 'append'
        left.append_bytes(path, b'1234')
        right.append_bytes(path, b'56')
        right.write_bytes(path, b'7')
        self.assertEqual(left.snapshot()['retained'], 1)
        self.assertEqual(left.reconcile()['physical']['bytes'], 1)

    def test_symlink_and_outside_writes_rejected(self):
        budget = AggregateBudget(self.root)
        with self.assertRaises(AggregateQuotaExceeded):
            budget.write_bytes(self.root.parent / 'escape', b'x')
        with self.assertRaises(AggregateQuotaExceeded):
            budget.write_bytes(self.root / '..' / 'escape', b'x')
        (self.root / 'link').symlink_to(self.root.parent)
        link_report = inventory(self.root)
        self.assertEqual(link_report['symlinks_not_followed'], 1)
        self.assertEqual(link_report['bytes'], (self.root / 'link').lstat().st_size)
        with self.assertRaises(AggregateQuotaExceeded):
            budget.write_bytes(self.root / 'link' / 'escape', b'x')
        (self.root / 'link').unlink()

    def test_source_walk_prunes_before_descent(self):
        (self.root / 'good.py').write_text('good')
        skipped = self.root / 'check_runs' / 'old' / 'deep'
        skipped.mkdir(parents=True)
        (skipped / 'bad.py').write_text('not source')
        visited = []
        original = os.scandir
        def scan(path):
            visited.append(str(path))
            return original(path)
        with patch('os.scandir', scan):
            found = list(source_files(self.root))
        self.assertEqual(found, [self.root / 'good.py'])
        self.assertFalse(any('check_runs' in Path(p).relative_to(self.root).parts for p in visited))

    def test_unresolved_attempt_charged_and_unreaped_blocks(self):
        runs = self.root / 'check_runs'
        attempt = runs / 'attempt_1'
        attempt.mkdir(parents=True)
        (attempt / 'admission.json').write_text(json.dumps({'reserved_seconds': 19}))
        with self.assertRaisesRegex(RuntimeError, 'reserved seconds=19'):
            prior_spent(runs)
        (attempt / 'resource_receipt.json').write_text(json.dumps({'charged_seconds': 5, 'child_reaped': False}))
        with self.assertRaises(RuntimeError):
            prior_spent(runs)

    def test_geometry_and_frozen_future_call_topology(self):
        self.assertEqual(full_state_bytes(), 67024)
        self.assertEqual(full_state_bytes(h=20), 28048)
        self.assertEqual(future_call_envelope()['total_calls'], 6312)
        self.assertEqual(future_call_envelope()['stage_control_record_slack'], 88)
        self.assertEqual(trace_object_model(128, 'unchanged')['unique_objects'], 18)
        self.assertEqual(trace_object_model(128, 'one_array')['unique_objects'], 146)
        self.assertEqual(trace_object_model(128, 'all_new')['unique_objects'], 2322)
        self.assertLessEqual(main_shape_admission_pair_bytes(), 1024)
        forecast = future_storage_envelope()
        self.assertGreater(forecast['generic_default_format_ceiling_bytes'], 1024 ** 3)
        self.assertGreater(forecast['all_new_conditional_unique_objects'], forecast['default_objects'])
        self.outer.write_json(Path(os.environ['ADAPTER_TEST_OUTPUT']) / 'IO_SOURCE_BOUNDS.json',
            {'future': forecast, 'admission_pair_field_width_bytes': main_shape_admission_pair_bytes(),
             'trace_models': [trace_object_model(n, m) for n in (32, 128)
                              for m in ('unchanged', 'one_array', 'all_new')]})
        with self.assertRaises(ValueError):
            trace_object_model(129, 'all_new')
